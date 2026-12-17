# Walmart Marketplace Growth-to-Cash & WFS Capital Allocation Model

**End-to-End Financial Analytics, Revenue Assurance & Corporate Finance Prototype**  
*Tech Stack: Python (ETL & Data Validation) • MySQL (Governed Accounting Views) • Power BI (Star Schema & Scenario Simulator) • Microsoft Excel (5-Year 3-Statement & Incremental NPV/IRR Model)*

---

## Executive Summary & Capital Allocation Recommendation

This repository contains an end-to-end **Marketplace Growth-to-Cash** financial analytics and corporate decision system modeled on **Walmart Marketplace** and **Walmart Fulfillment Services (WFS)** unit economics.

* **Core Business Recommendation (`APPROVE WFS PILOT`):** Evaluating a **$350,000** automated WFS slotting and fulfillment pilot (scaled to a **$3.81M** governed GMV cohort across **30,000** orders) generates positive incremental Net Present Value (**NPV**) and an Internal Rate of Return (**IRR**) exceeding a **9.5% WACC** hurdle rate over a 5-year horizon.
* **Revenue Assurance & Margin Recovery:** Automated SQL contract-rule auditing identified **$171,366** in potential fee undercharges (driven primarily by *Category Rate Misclassification*) alongside **-$37,687** in dimensional-weight overcharges—highlighting immediate margin recovery opportunities without raising seller fee rates.
* **Strict Controllership Safeguards:** Modeled Seller Payables (**$1,327,387**) are reconciled via an automated clearing roll-forward and isolated on the Balance Sheet as merchant obligations—strictly excluded from Corporate Working Capital and CapEx Free Cash Flow.

---

## Interactive Live Deliverables

* **Live Interactive Power BI Dashboard (Zero Login Required):** [Open 3-Page Power BI Dashboard](https://app.powerbi.com/view?r=eyJrIjoiYTgxYmYwNWItNzRjYS00NmQ3LTk4MjAtNmMzZTUxMDVhMmUwIiwidCI6Ijg3N2I0NDAxLTNjMGMtNGI0ZS05YjAyLTg2NjAyMjFjZmU1YyJ9)
* **5-Year 3-Statement & Incremental DCF Model:** [`excel/Walmart_WFS_Investment_DCF_Model.xlsx`](excel/Walmart_WFS_Investment_DCF_Model.xlsx)

---

## End-to-End Data & Financial Architecture

```text
[Raw Marketplace CSVs] 
       │  (Python ETL Gatekeeper: Schema validation, deduplication, quarantine logging)
       ▼
[MySQL Database: walmart_marketplace_finance]
       ├── Base Tables (dim_sellers, dim_products, fact_orders, fact_returns, fact_settlements, fee schedules)
       ├── Control Log (etl_pipeline_logs: Batch_101 | 30,000 Orders | 58,461 Total Records | 0 Quarantined)
       └── Governed Accounting Views:
             ├── vw_mkt_order_economics    ──► Power BI Pages 1, 2 & 3 (Unit Economics & Fee Variances)
             ├── vw_mkt_seller_rollforward ──► Power BI Page 2 (Seller Clearing & Payable Controls)
             └── vw_mkt_excel_baseline     ──► Excel Tab 1 (Year 0 Historical Actuals Anchor)
```

---

## Key Governed Baseline Metrics (`Batch_101`)

| Metric | Governed Value | Accounting & Business Definition |
| :--- | :---: | :--- |
| **Validated Order Count** | `30,000` | Unique fulfilled orders verified via `etl_pipeline_logs` (`58,461` total database records) |
| **Fulfilled GMV** | `$3,813,429` | `(Gross Item Price × Quantity) − Promo Discounts` prior to customer returns |
| **Net Merchandise Sales** | `$3,665,646` | Fulfilled GMV net of `$147,784` in customer refunds (`3.88%` return rate) |
| **WFS Adoption Rate** | `41.26%` | Share of Fulfilled GMV fulfilled via Walmart Fulfillment Services (`WFS`) |
| **Modeled Monetization Revenue** | `$462,014` | Referral Fees (`$354.2K`) + WFS Fees (`$103.0K`) + Connect Ads (`$4.8K`), net of fee credits (`12.1%` Net Take Rate) |
| **Contribution Profit** | `$391,972` | Modeled Monetization less direct WFS fulfillment OpEx (`$70.0K`), yielding an `84.8%` contribution margin |
| **Net Fee Variance (Audit)** | `$133,679` | `$171,366` potential undercharges vs. `-$37,687` potential overcharges (`Expected − Recorded` fees) |
| **Ending Seller Payable** | `$1,327,387` | Reconciled merchant clearing liability (`Credits − Fees − Return Clawbacks − 14-Day Payouts`) |

---

## Repository Structure

```text
walmart-marketplace-growth-to-cash/
├── README.md                                         # Executive overview, architecture & key findings
├── python/
│   ├── etl_generate.py                               # Synthetic marketplace & contract-rule dataset generator
│   ├── etl_load.py                                   # Idempotent MySQL ETL loader with quarantine & audit logging
│   └── ETL_Loader_Technical_Architecture_Brief.pdf   # Pipeline control & SOX traceability documentation
├── sql/
│   ├── 01_create_schema_mysql.sql                    # Normalized 8-table MySQL relational schema
│   ├── 02_governed_views_and_controls.sql            # Order economics, dim-weight fee audit & seller roll-forward views
│   └── Governed_SQL_Views_Logic_and_Calculations.pdf # Line-by-line SQL accounting logic documentation
├── powerbi/
│   └── Walmart_Marketplace_Dashboard.pbix            # 3-page Star Schema report + 4-lever What-If simulator
└── excel/
    └── Walmart_WFS_Investment_DCF_Model.xlsx         # 5-tab With vs. Without Investment 3-Statement & NPV/IRR model
```

---

## Dashboard & Financial Model Walkthrough

### 1. Power BI Interactive Report (3 Pages)
* **Page 1 — Executive Overview & Unit Economics:** Tracks the GMV-to-Contribution Profit bridge, monthly GMV vs. Net Take Rate trends, monetization mix (Referral vs. WFS vs. Ads), and segment profitability across product categories and seller tiers.
* **Page 2 — Revenue Assurance & Seller Controls:** Isolates fee discrepancies by root cause (*Category Rate Misclassification* vs. *Dim-Weight Tier Mismatch* via `L × W × H ÷ 139`), reconciles the Seller Payable roll-forward across tiers, and provides a prioritized order-level exception investigation queue.
* **Page 3 — FCF & Scenario Simulator:** Features four live What-If parameters (**Target WFS Adoption %**, **Referral Fee Discount %**, **Return Rate Shock %**, and **Q4 Peak Storage Multiplier**) paired with a **25-cell Contribution Profit sensitivity matrix** and monthly peak-quarter impact chart.

### 2. Excel 5-Year 3-Statement & Incremental NPV Model (`5 Tabs`)
* **`01_SQL_Baseline_Feed` & `Assumptions_&_Drivers`:** Anchors Year 0 actuals directly to `vw_mkt_excel_baseline` with color-coded editable assumptions (`WACC = 9.5%`, `Tax Rate = 24.0%`, `Terminal Growth = 3.0%`).
* **`3_Stmt_Baseline` vs. `3_Stmt_Investment`:** Parallel 5-year Income Statements, Balance Sheets (verified `$0.00` Balance Check across all periods), and Cash Flow Statements comparing status-quo operations against the `$350,000` WFS automation pilot (`$70,000/yr` straight-line depreciation).
* **`Incremental_FCF_&_NPV`:** Isolates incremental unlevered free cash flow, computes `=NPV()`, `=IRR()`, Discounted Payback Period, and Profitability Index, and stress-tests project value across a **25-cell WACC × Year 5 WFS Adoption sensitivity matrix**.

---

## Controllership & Synthetic Data Methodology Notes

* **Exclusion of Audit Exceptions from Baseline Cash:** Flagged fee undercharges (`$171,366`) are disclosed as controllership audit findings and excluded from Year 0 revenue and DCF cash flows until seller contract mappings are formally remediated.
* **Merchant Funds Segregation:** Modeled Seller Payables (`$1.33M`) are tracked separately on the Balance Sheet with an explicit non-cash control offset so merchant clearing balances never distort corporate CapEx Free Cash Flow.
* **Category Return Rate Modeling:** While the synthetic data generator initialized a uniform `~3.9%` return baseline across categories, real-world Apparel sizing returns typically skew `3–4x` higher than Grocery; Page 3 explicitly addresses this operational risk via the **Return Rate Shock** slider (`up to +800 bps`) and **25-cell sensitivity grid**.
