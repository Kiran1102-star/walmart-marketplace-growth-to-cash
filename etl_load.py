"""
Auditable, idempotent CSV loader for the Walmart Marketplace Finance schema.

Expected input files are stored in ./data relative to this script. The CSV
headers must match the source columns documented in FILE_SPECS below and the
tables created by "Walmart Finance Project.sql".
"""

import argparse
import csv
import hashlib
import os
import time
import zlib
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pandas as pd
from sqlalchemy import bindparam, create_engine, text
from sqlalchemy.engine import URL


# ---------------------------------------------------------------------------
# Configuration
# Set MYSQL_PASSWORD in the environment, or replace the placeholder below.
# The mysql+mysqlconnector URL requires the mysql-connector-python package.
# ---------------------------------------------------------------------------
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "YOUR_PASSWORD")
MYSQL_DATABASE = "walmart_marketplace_finance"
DATA_DIR = "./data"
QUARANTINE_DIR = DATA_DIR
CSV_ENCODING = "utf-8-sig"
INSERT_CHUNK_SIZE = 500
DB_LOOKUP_CHUNK_SIZE = 1000


# Each source file maps to a table in the user's SQL schema. All listed source
# columns are required and map 1:1, except batch_id, which is ETL-stamped on
# fact tables.
FILE_SPECS = [
    {
        "file": "dim_sellers.csv",
        "table": "dim_sellers",
        "key": "seller_id",
        "columns": [
            "seller_id", "seller_name", "seller_tier", "join_date", "state",
        ],
        "dates": ["join_date"],
        "decimals": {},
        "integers": {},
    },
    {
        "file": "dim_products.csv",
        "table": "dim_products",
        "key": "sku_id",
        "columns": [
            "sku_id", "seller_id", "product_name", "contract_category",
            "retail_price", "unit_cogs", "weight_lbs", "length_in", "width_in",
            "height_in",
        ],
        "dates": [],
        "decimals": {
            "retail_price", "unit_cogs", "weight_lbs", "length_in", "width_in",
            "height_in",
        },
        "integers": {},
    },
    {
        "file": "ref_fee_rules.csv",
        "table": "ref_fee_rules",
        "key": "rule_id",
        "columns": [
            "rule_id", "contract_category", "min_price", "max_price",
            "referral_fee_pct", "effective_start_date", "effective_end_date",
        ],
        "dates": ["effective_start_date", "effective_end_date"],
        "decimals": {
            "min_price", "max_price", "referral_fee_pct",
        },
        "integers": {"rule_id"},
    },
    {
        "file": "ref_wfs_rates.csv",
        "table": "ref_wfs_rates",
        "key": "tier_id",
        "columns": [
            "tier_id", "tier_name", "max_weight_lbs", "base_fulfillment_fee",
            "std_storage_cuft", "q4_storage_cuft",
        ],
        "dates": [],
        "decimals": {
            "max_weight_lbs", "base_fulfillment_fee", "std_storage_cuft",
            "q4_storage_cuft",
        },
        "integers": {"tier_id"},
    },
    {
        "file": "raw_orders.csv",
        "table": "fact_orders",
        "key": "order_id",
        "columns": [
            "order_id", "order_date", "seller_id", "sku_id", "quantity",
            "gross_item_price", "promo_discount", "fulfillment_channel",
            "recorded_referral_fee", "recorded_wfs_fee", "recorded_ad_fee",
        ],
        "dates": ["order_date"],
        "decimals": {
            "gross_item_price", "promo_discount", "recorded_referral_fee",
            "recorded_wfs_fee", "recorded_ad_fee",
        },
        "integers": {"quantity"},
        "fact": True,
    },
    {
        "file": "raw_returns.csv",
        "table": "fact_returns",
        "key": "return_id",
        "columns": [
            "return_id", "order_id", "return_date", "refund_amount",
            "fee_credit_amount",
        ],
        "dates": ["return_date"],
        "decimals": {"refund_amount", "fee_credit_amount"},
        "integers": {},
        "fact": True,
    },
    {
        "file": "raw_settlements.csv",
        "table": "fact_settlements",
        "key": "settlement_id",
        "columns": [
            "settlement_id", "seller_id", "cycle_start_date", "cycle_end_date",
            "payout_date", "payout_amount", "reserve_adjustment",
        ],
        "dates": ["cycle_start_date", "cycle_end_date", "payout_date"],
        "decimals": {"payout_amount", "reserve_adjustment"},
        "integers": {},
        "fact": True,
    },
]


def parse_args():
    parser = argparse.ArgumentParser(
        description="Validate and load Marketplace Finance CSVs into MySQL."
    )
    parser.add_argument(
        "--batch_id",
        default="Batch_101",
        help="Batch identifier stamped on fact rows (default: Batch_101).",
    )
    parser.add_argument(
        "--combined_csv",
        default="marketplace_case_study_30000.csv",
        help="Combined source CSV in the project folder.",
    )
    parser.add_argument(
        "--separate_files",
        action="store_true",
        help="Use the legacy seven-file ./data loader instead of the combined CSV.",
    )
    return parser.parse_args()


def sha256_file(path):
    """Hash the exact source bytes before parsing or transforming the file."""
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def combined_source_hash(file_hashes):
    """Return a stable hash representing the names and hashes of this batch."""
    digest = hashlib.sha256()
    for file_name in sorted(file_hashes):
        digest.update(file_name.encode("utf-8"))
        digest.update(b"\0")
        digest.update(file_hashes[file_name].encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()


def add_reason(reasons, row_index, reason):
    if reasons[row_index]:
        reasons[row_index] += "; " + reason
    else:
        reasons[row_index] = reason


def convert_decimal(value):
    try:
        result = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        return None
    if not result.is_finite():
        return None
    return result


def load_source(spec, path, source_hash):
    """Read one CSV, validate its required schema, and normalize safe values."""
    raw = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        encoding=CSV_ENCODING,
        on_bad_lines="error",
    )
    rows_read = len(raw)
    reasons = [""] * rows_read
    missing_columns = [column for column in spec["columns"] if column not in raw.columns]
    with path.open("r", newline="", encoding=CSV_ENCODING) as source:
        raw_header = next(csv.reader(source), [])
    duplicate_headers = sorted({
        column for column in raw_header if raw_header.count(column) > 1
    })

    if missing_columns or duplicate_headers:
        schema_reasons = []
        if missing_columns:
            schema_reasons.append("missing_required_columns:" + ",".join(missing_columns))
        if duplicate_headers:
            schema_reasons.append("duplicate_header_columns:" + ",".join(duplicate_headers))
        reason = "; ".join(schema_reasons)
        rejected = raw.copy()
        rejected["source_file"] = spec["file"]
        rejected["source_row_number"] = range(2, rows_read + 2)
        rejected["rejection_reason"] = reason
        return {
            "spec": spec,
            "source_hash": source_hash,
            "rows_read": rows_read,
            "valid": pd.DataFrame(columns=spec["columns"]),
            "rejected": rejected,
        }

    working = raw.loc[:, spec["columns"]].copy()
    for column in spec["columns"]:
        working[column] = working[column].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )

    for row_index, row in working.iterrows():
        for column in spec["columns"]:
            if not str(row[column]).strip():
                add_reason(reasons, row_index, "missing_required_value:" + column)

    for column in spec["dates"]:
        parsed = pd.to_datetime(working[column], format="%Y-%m-%d", errors="coerce")
        invalid = parsed.isna()
        for row_index in working.index[invalid]:
            add_reason(reasons, row_index, "invalid_date:" + column)
        working[column] = [
            value.date() if not pd.isna(value) else None for value in parsed
        ]

    for column in spec["decimals"]:
        converted = []
        for row_index, value in working[column].items():
            number = convert_decimal(value)
            if number is None:
                add_reason(reasons, row_index, "invalid_numeric_value:" + column)
            converted.append(number)
        working[column] = converted

    for column in spec["integers"]:
        converted = []
        for row_index, value in working[column].items():
            number = convert_decimal(value)
            if number is None or number != number.to_integral_value():
                add_reason(reasons, row_index, "invalid_integer_value:" + column)
                converted.append(None)
            else:
                converted.append(int(number))
        working[column] = converted

    # Domain and accounting input checks. Reserve adjustments may be signed.
    nonnegative_columns = (
        spec["decimals"]
        - {"reserve_adjustment"}
    )
    for column in nonnegative_columns:
        for row_index, value in working[column].items():
            if value is not None and value < 0:
                add_reason(reasons, row_index, "negative_value:" + column)

    if spec["table"] == "dim_products":
        for column in ("retail_price", "weight_lbs", "length_in", "width_in", "height_in"):
            for row_index, value in working[column].items():
                if value is not None and value <= 0:
                    add_reason(reasons, row_index, "must_be_positive:" + column)
    elif spec["table"] == "ref_fee_rules":
        for row_index, row in working.iterrows():
            if row["max_price"] is not None and row["min_price"] is not None:
                if row["max_price"] <= row["min_price"]:
                    add_reason(reasons, row_index, "max_price_must_exceed_min_price")
            rate = row["referral_fee_pct"]
            if rate is not None and rate > 1:
                add_reason(reasons, row_index, "referral_fee_pct_must_not_exceed_1")
            if row["effective_start_date"] and row["effective_end_date"]:
                if row["effective_end_date"] < row["effective_start_date"]:
                    add_reason(reasons, row_index, "effective_end_before_start")
    elif spec["table"] == "ref_wfs_rates":
        for row_index, value in working["max_weight_lbs"].items():
            if value is not None and value <= 0:
                add_reason(reasons, row_index, "must_be_positive:max_weight_lbs")
    elif spec["table"] == "fact_orders":
        for row_index, row in working.iterrows():
            if row["quantity"] is not None and row["quantity"] <= 0:
                add_reason(reasons, row_index, "quantity_must_be_greater_than_zero")
            if row["gross_item_price"] is not None and row["gross_item_price"] <= 0:
                add_reason(reasons, row_index, "gross_item_price_must_be_greater_than_zero")
            if (
                row["gross_item_price"] is not None
                and row["promo_discount"] is not None
                and row["promo_discount"] > row["gross_item_price"]
            ):
                add_reason(reasons, row_index, "promo_discount_exceeds_gross_item_price")
            if row["fulfillment_channel"] not in {"WFS", "SELLER"}:
                add_reason(reasons, row_index, "invalid_fulfillment_channel")
    elif spec["table"] == "fact_settlements":
        for row_index, row in working.iterrows():
            if row["cycle_end_date"] and row["cycle_start_date"]:
                if row["cycle_end_date"] < row["cycle_start_date"]:
                    add_reason(reasons, row_index, "cycle_end_before_start")
            if row["payout_date"] and row["cycle_end_date"]:
                if row["payout_date"] < row["cycle_end_date"]:
                    add_reason(reasons, row_index, "payout_before_cycle_end")

    validate_string_lengths(spec, working, reasons)
    validate_decimal_storage(spec, working, reasons)

    duplicate_keys = working[spec["key"]].astype(str).duplicated(keep=False)
    for row_index in working.index[duplicate_keys]:
        add_reason(reasons, row_index, "duplicate_primary_key_in_source:" + spec["key"])

    rejected_mask = pd.Series([bool(reason) for reason in reasons], index=working.index)
    rejected = raw.loc[rejected_mask].copy()
    rejected["source_file"] = spec["file"]
    rejected["source_row_number"] = [index + 2 for index in rejected.index]
    rejected["rejection_reason"] = [
        reasons[index] for index in rejected.index
    ]

    valid = working.loc[~rejected_mask].copy()
    return {
        "spec": spec,
        "source_hash": source_hash,
        "rows_read": rows_read,
        "valid": valid,
        "rejected": rejected,
    }


def validate_string_lengths(spec, working, reasons):
    """Reject values that would exceed the VARCHAR/CHAR widths in the SQL DDL."""
    limits = {
        "dim_sellers": {
            "seller_id": 20, "seller_name": 150, "seller_tier": 30, "state": 10,
        },
        "dim_products": {
            "sku_id": 25, "seller_id": 20, "product_name": 150,
            "contract_category": 50,
        },
        "ref_fee_rules": {"contract_category": 50},
        "ref_wfs_rates": {"tier_name": 50},
        "fact_orders": {
            "order_id": 25, "seller_id": 20, "sku_id": 25, "fulfillment_channel": 10,
        },
        "fact_returns": {"return_id": 25, "order_id": 25},
        "fact_settlements": {"settlement_id": 25, "seller_id": 20},
    }.get(spec["table"], {})
    for column, maximum in limits.items():
        for row_index, value in working[column].items():
            if value is not None and len(str(value)) > maximum:
                add_reason(reasons, row_index, "value_exceeds_column_length:" + column)


def validate_decimal_storage(spec, working, reasons):
    """Guard against values MySQL DECIMAL columns would round or overflow."""
    limits = {
        "dim_products": {
            "retail_price": (10, 2), "unit_cogs": (10, 2), "weight_lbs": (6, 2),
            "length_in": (5, 2), "width_in": (5, 2), "height_in": (5, 2),
        },
        "ref_fee_rules": {
            "min_price": (10, 2), "max_price": (10, 2), "referral_fee_pct": (5, 4),
        },
        "ref_wfs_rates": {
            "max_weight_lbs": (6, 2), "base_fulfillment_fee": (10, 2),
            "std_storage_cuft": (6, 2), "q4_storage_cuft": (6, 2),
        },
        "fact_orders": {
            "gross_item_price": (10, 2), "promo_discount": (10, 2),
            "recorded_referral_fee": (10, 2), "recorded_wfs_fee": (10, 2),
            "recorded_ad_fee": (10, 2),
        },
        "fact_returns": {"refund_amount": (10, 2), "fee_credit_amount": (10, 2)},
        "fact_settlements": {"payout_amount": (12, 2), "reserve_adjustment": (10, 2)},
    }.get(spec["table"], {})
    for column, (precision, scale) in limits.items():
        quantum = Decimal(1).scaleb(-scale)
        maximum_absolute_value = Decimal(10) ** (precision - scale)
        for row_index, value in working[column].items():
            if value is None:
                continue
            if value.copy_abs() >= maximum_absolute_value:
                add_reason(reasons, row_index, "decimal_precision_overflow:" + column)
                continue
            try:
                if value != value.quantize(quantum):
                    add_reason(reasons, row_index, "decimal_scale_exceeded:" + column)
            except InvalidOperation:
                add_reason(reasons, row_index, "decimal_scale_exceeded:" + column)


def lookup_existing_ids(connection, table, column, values):
    """Fetch existing primary/foreign keys in bounded parameter batches."""
    distinct_values = list(dict.fromkeys(str(value) for value in values if value is not None))
    found = set()
    statement = text(
        "SELECT `{column}` FROM `{table}` WHERE `{column}` IN :values".format(
            column=column, table=table
        )
    ).bindparams(bindparam("values", expanding=True))
    for offset in range(0, len(distinct_values), DB_LOOKUP_CHUNK_SIZE):
        chunk = distinct_values[offset:offset + DB_LOOKUP_CHUNK_SIZE]
        rows = connection.execute(statement, {"values": chunk})
        found.update(str(row[0]) for row in rows)
    return found


def reject_existing_keys(connection, result):
    """Reject candidate PKs already present, and enforce input foreign keys."""
    spec = result["spec"]
    valid = result["valid"]
    if valid.empty:
        return

    existing = lookup_existing_ids(
        connection, spec["table"], spec["key"], valid[spec["key"]].tolist()
    )
    duplicate_mask = valid[spec["key"]].astype(str).isin(existing)
    if duplicate_mask.any():
        rejected = valid.loc[duplicate_mask, spec["columns"]].copy()
        rejected["source_file"] = spec["file"]
        rejected["source_row_number"] = [
            index + 2 for index in rejected.index
        ]
        rejected["rejection_reason"] = "primary_key_already_exists_in_database:" + spec["key"]
        result["rejected"] = pd.concat(
            [result["rejected"], rejected], ignore_index=True, sort=False
        )
        valid = valid.loc[~duplicate_mask].copy()

    result["valid"] = valid


def apply_referential_checks(connection, results):
    by_table = {item["spec"]["table"]: item for item in results}

    seller_candidate_ids = set()
    seller_result = by_table["dim_sellers"]
    seller_candidate_ids.update(seller_result["valid"]["seller_id"].astype(str))
    seller_ids = seller_candidate_ids | lookup_existing_ids(
        connection, "dim_sellers", "seller_id", seller_candidate_ids
    )

    product_result = by_table["dim_products"]
    product_valid = product_result["valid"]
    existing_seller_ids = lookup_existing_ids(
        connection,
        "dim_sellers",
        "seller_id",
        product_valid["seller_id"].tolist() if not product_valid.empty else [],
    )
    accepted_seller_ids = seller_ids | existing_seller_ids
    if not product_valid.empty:
        invalid = ~product_valid["seller_id"].astype(str).isin(accepted_seller_ids)
        append_rejections(product_result, invalid, "seller_id_not_found")

    order_result = by_table["fact_orders"]
    order_valid = order_result["valid"]
    order_seller_ids = lookup_existing_ids(
        connection,
        "dim_sellers",
        "seller_id",
        order_valid["seller_id"].tolist() if not order_valid.empty else [],
    )
    order_product_ids = lookup_existing_ids(
        connection,
        "dim_products",
        "sku_id",
        order_valid["sku_id"].tolist() if not order_valid.empty else [],
    )
    accepted_product_ids = set(product_result["valid"]["sku_id"].astype(str)) | order_product_ids
    accepted_seller_ids |= order_seller_ids
    if not order_valid.empty:
        bad_seller = ~order_valid["seller_id"].astype(str).isin(accepted_seller_ids)
        bad_product = ~order_valid["sku_id"].astype(str).isin(accepted_product_ids)
        append_rejections(order_result, bad_seller, "seller_id_not_found")
        append_rejections(order_result, bad_product, "sku_id_not_found")

    return_result = by_table["fact_returns"]
    return_valid = return_result["valid"]
    existing_order_ids = lookup_existing_ids(
        connection,
        "fact_orders",
        "order_id",
        return_valid["order_id"].tolist() if not return_valid.empty else [],
    )
    accepted_order_ids = set(order_result["valid"]["order_id"].astype(str)) | existing_order_ids
    if not return_valid.empty:
        invalid = ~return_valid["order_id"].astype(str).isin(accepted_order_ids)
        append_rejections(return_result, invalid, "order_id_not_found")

    settlement_result = by_table["fact_settlements"]
    settlement_valid = settlement_result["valid"]
    settlement_seller_ids = lookup_existing_ids(
        connection,
        "dim_sellers",
        "seller_id",
        settlement_valid["seller_id"].tolist() if not settlement_valid.empty else [],
    )
    accepted_seller_ids |= settlement_seller_ids
    if not settlement_valid.empty:
        invalid = ~settlement_valid["seller_id"].astype(str).isin(accepted_seller_ids)
        append_rejections(settlement_result, invalid, "seller_id_not_found")


def append_rejections(result, mask, reason):
    if not mask.any():
        return
    spec = result["spec"]
    rejected = result["valid"].loc[mask, spec["columns"]].copy()
    rejected["source_file"] = spec["file"]
    rejected["source_row_number"] = [index + 2 for index in rejected.index]
    rejected["rejection_reason"] = reason
    result["rejected"] = pd.concat(
        [result["rejected"], rejected], ignore_index=True, sort=False
    )
    result["valid"] = result["valid"].loc[~mask].copy()


def export_quarantine(results, batch_id):
    quarantine_path = Path(__file__).resolve().parent / QUARANTINE_DIR
    quarantine_path.mkdir(parents=True, exist_ok=True)
    output_path = quarantine_path / ("rejected_records_" + batch_id + ".csv")
    rejected_frames = [item["rejected"] for item in results if not item["rejected"].empty]
    if rejected_frames:
        rejected = pd.concat(rejected_frames, ignore_index=True, sort=False)
    else:
        rejected = pd.DataFrame(
            columns=["source_file", "source_row_number", "rejection_reason"]
        )
    rejected.to_csv(output_path, index=False, encoding="utf-8")
    return output_path, len(rejected)


def insert_frame(connection, result, batch_id):
    spec = result["spec"]
    frame = result["valid"].loc[:, spec["columns"]].copy()
    if spec.get("fact"):
        frame.insert(1, "batch_id", batch_id)
    if frame.empty:
        return 0
    frame.to_sql(
        name=spec["table"],
        con=connection,
        if_exists="append",
        index=False,
        chunksize=INSERT_CHUNK_SIZE,
        method="multi",
    )
    return len(frame)


def insert_audit_log(connection, batch_id, source_hash, rows_read,
                     rows_loaded, rows_rejected, execution_seconds, status):
    connection.execute(
        text(
            """
            INSERT INTO etl_pipeline_logs
                (batch_id, run_timestamp, source_file_hash, rows_read,
                 rows_loaded, rows_rejected, execution_seconds, status)
            VALUES
                (:batch_id, :run_timestamp, :source_file_hash, :rows_read,
                 :rows_loaded, :rows_rejected, :execution_seconds, :status)
            """
        ),
        {
            "batch_id": batch_id,
            "run_timestamp": datetime.now(timezone.utc).replace(tzinfo=None),
            "source_file_hash": source_hash,
            "rows_read": rows_read,
            "rows_loaded": rows_loaded,
            "rows_rejected": rows_rejected,
            "execution_seconds": round(execution_seconds, 2),
            "status": status,
        },
    )


def print_report(results, batch_id, rows_read, rows_loaded, rows_rejected,
                 execution_seconds, status, quarantine_path):
    print("\n" + "=" * 78)
    print(" WALMART MARKETPLACE FINANCE - ETL CONTROL REPORT")
    print("=" * 78)
    print("Batch ID: {0}    Status: {1}".format(batch_id, status))
    print("-" * 78)
    print("{:<25} {:>12} {:>12} {:>12}".format(
        "Source file", "Read", "Loaded", "Rejected"
    ))
    for result in results:
        print("{:<25} {:>12,} {:>12,} {:>12,}".format(
            result["spec"]["file"],
            result["rows_read"],
            len(result["valid"]) if status == "SUCCESS" else 0,
            len(result["rejected"]) if status == "SUCCESS" else result["rows_read"],
        ))
    print("-" * 78)
    print("TOTAL rows read:       {0:,}".format(rows_read))
    print("TOTAL rows loaded:     {0:,}".format(rows_loaded))
    print("TOTAL rows rejected:   {0:,}".format(rows_rejected))
    print(
        "Tie-out: {0:,} = {1:,} + {2:,}  [{3}]".format(
            rows_read, rows_loaded, rows_rejected,
            "PASS" if rows_read == rows_loaded + rows_rejected else "FAIL",
        )
    )
    print("Execution time: {0:.2f} seconds".format(execution_seconds))
    print("Quarantine: {0}".format(quarantine_path))
    print("=" * 78 + "\n")


def build_combined_results(source_path):
    required = [
        "order_id", "order_date", "seller_id", "seller_name", "seller_tier",
        "seller_region", "seller_start_date", "product_id", "category",
        "unit_list_price", "length_in", "width_in", "height_in",
        "actual_weight_lb", "quantity", "discount_amount",
        "merchandise_amount", "fulfillment_method", "scheduled_payout_date",
        "recorded_referral_fee", "recorded_fulfillment_charge",
        "recorded_advertising_fee", "recorded_storage_charge",
        "return_id", "return_initiated_date", "refund_amount",
    ]
    raw = pd.read_csv(source_path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    missing = [column for column in required if column not in raw.columns]
    if missing:
        raise SystemExit("ERROR: Combined CSV is missing columns: " + ", ".join(missing))

    reject_frames = []

    def add_rejected(frame, reason):
        if frame.empty:
            return
        rejected = frame.copy()
        rejected["source_file"] = source_path.name
        rejected["source_row_number"] = rejected.index.to_numpy(dtype=int) + 2
        rejected["rejection_reason"] = reason
        reject_frames.append(rejected)

    # Dimensions
    sellers = raw[
        ["seller_id", "seller_name", "seller_tier", "seller_start_date", "seller_region"]
    ].drop_duplicates(subset=["seller_id"]).rename(columns={
        "seller_name": "seller_name",
        "seller_tier": "seller_tier",
        "seller_start_date": "join_date",
        "seller_region": "state",
    })

    products = raw[
        ["product_id", "seller_id", "category", "unit_list_price", "length_in",
         "width_in", "height_in", "actual_weight_lb"]
    ].drop_duplicates(subset=["product_id"]).rename(columns={
        "product_id": "sku_id",
        "category": "contract_category",
        "unit_list_price": "retail_price",
        "actual_weight_lb": "weight_lbs",
    })
    products.insert(2, "product_name", products["sku_id"])
    # The combined source does not contain COGS. Keep the SQL NOT NULL field
    # auditable with a zero placeholder rather than fabricating an inferred cost.
    products["unit_cogs"] = 0.00
    products = products[
        ["sku_id", "seller_id", "product_name", "contract_category", "retail_price",
         "unit_cogs", "weight_lbs", "length_in", "width_in", "height_in"]
    ]

    # Effective-dated referral schedule rules
    fee_source = raw[
        ["referral_fee_schedule_id", "category", "referral_percent_rate"]
    ].replace("", pd.NA).dropna(subset=["referral_fee_schedule_id"])
    fee_source = fee_source.drop_duplicates(
        subset=["referral_fee_schedule_id", "category"]
    )
    fee_source = fee_source.sort_values(["category", "referral_fee_schedule_id"])
    fee_rules = pd.DataFrame({
        "rule_id": [
            zlib.crc32(row["referral_fee_schedule_id"].encode("utf-8")) & 0x7FFFFFFF
            for _, row in fee_source.iterrows()
        ],
        "contract_category": fee_source["category"].tolist(),
        "min_price": 0.00,
        "max_price": 999999.99,
        "referral_fee_pct": pd.to_numeric(
            fee_source["referral_percent_rate"], errors="coerce"
        ).fillna(0.00).tolist(),
        "effective_start_date": "2025-01-01",
        "effective_end_date": "2025-12-31",
    })

    # WFS weight tiers derived only as source-backed bucket aggregates
    weights = pd.to_numeric(raw["actual_weight_lb"], errors="coerce").fillna(0)
    tier_bounds = [(5.00, "Under 5 lb"), (20.00, "5 to 20 lb"), (999.99, "Over 20 lb")]
    wfs_rows = []
    for tier_id, (upper, name) in enumerate(tier_bounds, start=1):
        if tier_id == 1:
            tier_source = raw[weights <= upper]
        elif tier_id == 2:
            tier_source = raw[(weights > 5) & (weights <= upper)]
        else:
            tier_source = raw[weights > 20]
        if tier_source.empty:
            continue
        wfs_rows.append({
            "tier_id": tier_id,
            "tier_name": name,
            "max_weight_lbs": upper,
            "base_fulfillment_fee": pd.to_numeric(
                tier_source["recorded_fulfillment_charge"], errors="coerce"
            ).fillna(0).mean(),
            "std_storage_cuft": pd.to_numeric(
                tier_source["storage_cubic_feet"], errors="coerce"
            ).fillna(0).mean(),
            "q4_storage_cuft": pd.to_numeric(
                tier_source["storage_cubic_feet"], errors="coerce"
            ).fillna(0).mean(),
        })
    ref_wfs_rates = pd.DataFrame(wfs_rows)

    # Fact orders
    fact_orders = raw.rename(columns={
        "product_id": "sku_id",
        "quantity": "quantity",
        "discount_amount": "promo_discount",
        "merchandise_amount": "gross_item_price",
        "fulfillment_method": "fulfillment_channel",
        "recorded_referral_fee": "recorded_referral_fee",
        "recorded_fulfillment_charge": "recorded_wfs_fee",
        "recorded_advertising_fee": "recorded_ad_fee",
    })[
        ["order_id", "order_date", "seller_id", "sku_id", "quantity",
         "gross_item_price", "promo_discount", "fulfillment_channel",
         "recorded_referral_fee", "recorded_wfs_fee", "recorded_ad_fee"]
    ].drop_duplicates(subset=["order_id"], keep="first")

    # Returns
    has_return = raw["return_id"].str.strip().ne("")
    fact_returns = raw.loc[has_return].rename(columns={
        "return_initiated_date": "return_date",
        "refund_amount": "refund_amount",
    })[
        ["return_id", "order_id", "return_date", "refund_amount"]
    ].drop_duplicates(subset=["return_id"], keep="first")
    fact_returns["fee_credit_amount"] = 0.00

    # 14-day settlements: group by seller and scheduled payout date
    settlement_source = raw.copy()
    numeric_columns = [
        "merchandise_amount", "discount_amount", "recorded_referral_fee",
        "recorded_fulfillment_charge", "recorded_storage_charge",
        "recorded_advertising_fee", "refund_amount",
    ]
    for column in numeric_columns:
        settlement_source[column] = pd.to_numeric(
            settlement_source[column], errors="coerce"
        ).fillna(0)
    settlement_source["return_amount"] = settlement_source["refund_amount"].where(
        settlement_source["return_id"].str.strip().ne(""), 0
    )
    settlement_source["net_payout"] = (
        settlement_source["merchandise_amount"]
        - settlement_source["discount_amount"]
        - settlement_source["recorded_referral_fee"]
        - settlement_source["recorded_fulfillment_charge"]
        - settlement_source["recorded_storage_charge"]
        - settlement_source["recorded_advertising_fee"]
        - settlement_source["return_amount"]
    )
    settlement_groups = settlement_source[
        settlement_source["scheduled_payout_date"].str.strip().ne("")
    ].groupby(
        ["seller_id", "scheduled_payout_date"], as_index=False
    )["net_payout"].sum()
    settlement_rows = []
    for _, row in settlement_groups.iterrows():
        payout = pd.Timestamp(row["scheduled_payout_date"])
        settlement_rows.append({
            "settlement_id": "STT-{0}-{1}".format(
                row["seller_id"], payout.strftime("%Y%m%d")
            ),
            "seller_id": row["seller_id"],
            "cycle_start_date": (payout - pd.Timedelta(days=13)).strftime("%Y-%m-%d"),
            "cycle_end_date": (payout - pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
            "payout_date": payout.strftime("%Y-%m-%d"),
            "payout_amount": round(row["net_payout"], 2),
            "reserve_adjustment": 0.00,
        })
    fact_settlements = pd.DataFrame(settlement_rows)

    # Basic row validation and referential filtering
    invalid_sellers = sellers[
        sellers["seller_id"].str.strip().eq("") |
        sellers["seller_name"].str.strip().eq("") |
        sellers["seller_tier"].str.strip().eq("")
    ]
    add_rejected(invalid_sellers, "invalid_seller")
    sellers = sellers.drop(invalid_sellers.index)

    invalid_products = products[
        products["sku_id"].str.strip().eq("") |
        ~products["seller_id"].isin(sellers["seller_id"])
    ]
    add_rejected(invalid_products, "invalid_product_or_missing_seller")
    products = products.drop(invalid_products.index)

    invalid_orders = fact_orders[
        fact_orders["order_id"].str.strip().eq("") |
        (pd.to_numeric(fact_orders["quantity"], errors="coerce") <= 0) |
        ~fact_orders["seller_id"].isin(sellers["seller_id"]) |
        ~fact_orders["sku_id"].isin(products["sku_id"])
    ]
    add_rejected(invalid_orders, "invalid_order_quantity_or_foreign_key")
    fact_orders = fact_orders.drop(invalid_orders.index)

    invalid_returns = fact_returns[
        fact_returns["return_id"].str.strip().eq("") |
        ~fact_returns["order_id"].isin(fact_orders["order_id"])
    ]
    add_rejected(invalid_returns, "invalid_return_or_missing_order")
    fact_returns = fact_returns.drop(invalid_returns.index)

    invalid_settlements = fact_settlements[
        ~fact_settlements["seller_id"].isin(sellers["seller_id"])
    ]
    add_rejected(invalid_settlements, "invalid_settlement_missing_seller")
    fact_settlements = fact_settlements.drop(invalid_settlements.index)

    rejected = pd.concat(reject_frames, ignore_index=True, sort=False) if reject_frames else pd.DataFrame(
        columns=["source_file", "source_row_number", "rejection_reason"]
    )
    frames = {
        "dim_sellers": sellers,
        "dim_products": products,
        "ref_fee_rules": fee_rules,
        "ref_wfs_rates": ref_wfs_rates,
        "fact_orders": fact_orders,
        "fact_returns": fact_returns,
        "fact_settlements": fact_settlements,
    }
    return frames, rejected


def main():
    started = time.monotonic()
    args = parse_args()
    batch_id = args.batch_id.strip()
    if not batch_id or len(batch_id) > 30:
        raise SystemExit("ERROR: --batch_id must contain 1-30 characters.")
    project_dir = Path(__file__).resolve().parent
    data_dir = (project_dir / DATA_DIR).resolve()

    if not args.separate_files:
        source_path = (project_dir / args.combined_csv).resolve()
        if not source_path.is_file():
            raise SystemExit("ERROR: Combined CSV not found: " + str(source_path))
        if MYSQL_PASSWORD == "YOUR_PASSWORD":
            raise SystemExit(
                "ERROR: Set MYSQL_PASSWORD in the environment or update MYSQL_PASSWORD "
                "in etl_load.py before connecting."
            )

        frames, rejected = build_combined_results(source_path)
        source_hash = sha256_file(source_path)
        url = URL.create(
            "mysql+mysqlconnector",
            username=MYSQL_USER,
            password=MYSQL_PASSWORD,
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            database=MYSQL_DATABASE,
        )
        engine = create_engine(url, pool_pre_ping=True, future=True)
        rows_loaded = 0
        status = "FAILED"
        quarantine_path = project_dir / ("rejected_records_" + batch_id + ".csv")
        rejected.to_csv(quarantine_path, index=False, encoding="utf-8-sig")

        try:
            with engine.begin() as connection:
                load_order = [
                    "dim_sellers", "dim_products", "ref_fee_rules",
                    "ref_wfs_rates", "fact_orders", "fact_returns",
                    "fact_settlements",
                ]
                for table in load_order:
                    frame = frames[table]
                    if table in ("fact_orders", "fact_returns", "fact_settlements"):
                        frame = frame.copy()
                        frame.insert(1, "batch_id", batch_id)
                    if not frame.empty:
                        frame.to_sql(
                            table,
                            con=connection,
                            if_exists="append",
                            index=False,
                            chunksize=INSERT_CHUNK_SIZE,
                            method="multi",
                        )
                        rows_loaded += len(frame)
                insert_audit_log(
                    connection,
                    batch_id,
                    source_hash,
                    len(pd.read_csv(source_path, encoding="utf-8-sig")),
                    rows_loaded,
                    len(rejected),
                    time.monotonic() - started,
                    "SUCCESS",
                )
            status = "SUCCESS"
        except Exception as exc:
            rows_loaded = 0
            with engine.begin() as connection:
                insert_audit_log(
                    connection,
                    batch_id,
                    source_hash,
                    len(pd.read_csv(source_path, encoding="utf-8-sig")),
                    0,
                    len(rejected),
                    time.monotonic() - started,
                    "FAILED",
                )
            raise SystemExit(
                "ERROR: Combined CSV load failed and was rolled back: " + str(exc)
            )
        finally:
            engine.dispose()

        print("\n" + "=" * 78)
        print(" WALMART MARKETPLACE FINANCE - COMBINED CSV LOAD REPORT")
        print("=" * 78)
        print("Batch ID: {0}    Status: {1}".format(batch_id, status))
        print("Source: {0}".format(source_path.name))
        print("Rows read: {0:,}".format(len(pd.read_csv(source_path, encoding="utf-8-sig"))))
        print("Target rows loaded: {0:,}".format(rows_loaded))
        print("Quarantined source rows: {0:,}".format(len(rejected)))
        print("Quarantine: {0}".format(quarantine_path))
        print("=" * 78 + "\n")
        return

    missing_files = [
        spec["file"] for spec in FILE_SPECS
        if not (data_dir / spec["file"]).is_file()
    ]
    if missing_files:
        raise SystemExit(
            "ERROR: Required CSV file(s) missing from {0}: {1}".format(
                data_dir, ", ".join(missing_files)
            )
        )

    if MYSQL_PASSWORD == "YOUR_PASSWORD":
        raise SystemExit(
            "ERROR: Set MYSQL_PASSWORD in the environment or update MYSQL_PASSWORD "
            "in etl_load.py before connecting."
        )

    file_hashes = {
        spec["file"]: sha256_file(data_dir / spec["file"])
        for spec in FILE_SPECS
    }
    results = [
        load_source(spec, data_dir / spec["file"], file_hashes[spec["file"]])
        for spec in FILE_SPECS
    ]
    rows_read = sum(item["rows_read"] for item in results)
    source_hash = combined_source_hash(file_hashes)

    url = URL.create(
        "mysql+mysqlconnector",
        username=MYSQL_USER,
        password=MYSQL_PASSWORD,
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        database=MYSQL_DATABASE,
    )
    engine = create_engine(url, pool_pre_ping=True, future=True)
    rows_loaded = 0
    status = "FAILED"
    failure_reason = None

    try:
        with engine.connect() as connection:
            for result in results:
                reject_existing_keys(connection, result)
            apply_referential_checks(connection, results)

        quarantine_path, rows_rejected = export_quarantine(results, batch_id)
        if rows_read != sum(len(item["valid"]) + len(item["rejected"]) for item in results):
            raise RuntimeError("Pre-load row accounting does not tie out.")

        try:
            with engine.begin() as connection:
                for result in results:
                    rows_loaded += insert_frame(connection, result, batch_id)
                rows_rejected = sum(len(item["rejected"]) for item in results)
                if rows_read != rows_loaded + rows_rejected:
                    raise RuntimeError(
                        "Control total failed: rows_read != rows_loaded + rows_rejected."
                    )
                insert_audit_log(
                    connection, batch_id, source_hash, rows_read, rows_loaded,
                    rows_rejected, time.monotonic() - started, "SUCCESS",
                )
            status = "SUCCESS"
        except Exception as exc:
            # The transaction rolled back: none of its candidate rows persisted.
            failure_reason = str(exc)
            rows_loaded = 0
            for result in results:
                valid = result["valid"]
                if not valid.empty:
                    rejected = valid.loc[:, result["spec"]["columns"]].copy()
                    rejected["source_file"] = result["spec"]["file"]
                    rejected["source_row_number"] = [
                        index + 2 for index in rejected.index
                    ]
                    rejected["rejection_reason"] = (
                        "batch_transaction_rolled_back:" + failure_reason
                    )
                    result["rejected"] = pd.concat(
                        [result["rejected"], rejected],
                        ignore_index=True,
                        sort=False,
                    )
                    result["valid"] = valid.iloc[0:0].copy()
            quarantine_path, rows_rejected = export_quarantine(results, batch_id)
            rows_rejected = sum(len(item["rejected"]) for item in results)
            if rows_read != rows_loaded + rows_rejected:
                raise RuntimeError(
                    "Failure control total did not tie out after transaction rollback."
                ) from exc
            with engine.begin() as connection:
                insert_audit_log(
                    connection, batch_id, source_hash, rows_read, rows_loaded,
                    rows_rejected, time.monotonic() - started, "FAILED",
                )

        execution_seconds = time.monotonic() - started
        print_report(
            results, batch_id, rows_read, rows_loaded, rows_rejected,
            execution_seconds, status, quarantine_path,
        )
        if failure_reason:
            raise RuntimeError("ETL transaction failed and was rolled back: " + failure_reason)
        if rows_read != rows_loaded + rows_rejected:
            raise RuntimeError("Final control total did not tie out.")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
