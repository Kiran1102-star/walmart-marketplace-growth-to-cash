-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: walmart_marketplace_finance
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Temporary view structure for view `vw_mkt_excel_baseline`
--

DROP TABLE IF EXISTS `vw_mkt_excel_baseline`;
/*!50001 DROP VIEW IF EXISTS `vw_mkt_excel_baseline`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_mkt_excel_baseline` AS SELECT 
 1 AS `governed_batch_id`,
 1 AS `total_orders`,
 1 AS `y0_fulfilled_gmv`,
 1 AS `y0_net_merchandise_sales`,
 1 AS `y0_return_rate_pct`,
 1 AS `y0_wfs_adoption_pct`,
 1 AS `y0_referral_fee_revenue`,
 1 AS `y0_wfs_fee_revenue`,
 1 AS `y0_ad_fee_revenue`,
 1 AS `y0_total_monetization_revenue`,
 1 AS `y0_direct_wfs_opex`,
 1 AS `y0_contribution_profit`,
 1 AS `y0_potential_undercharge_flagged`,
 1 AS `y0_ending_seller_payable`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_mkt_seller_rollforward`
--

DROP TABLE IF EXISTS `vw_mkt_seller_rollforward`;
/*!50001 DROP VIEW IF EXISTS `vw_mkt_seller_rollforward`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_mkt_seller_rollforward` AS SELECT 
 1 AS `seller_id`,
 1 AS `seller_name`,
 1 AS `seller_tier`,
 1 AS `seller_credits`,
 1 AS `fees_charged`,
 1 AS `return_clawbacks`,
 1 AS `payouts_disbursed`,
 1 AS `reserve_adjustments`,
 1 AS `ending_modeled_seller_payable`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_order_economics_and_variances`
--

DROP TABLE IF EXISTS `vw_order_economics_and_variances`;
/*!50001 DROP VIEW IF EXISTS `vw_order_economics_and_variances`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_order_economics_and_variances` AS SELECT 
 1 AS `order_id`,
 1 AS `batch_id`,
 1 AS `order_date`,
 1 AS `order_month`,
 1 AS `order_quarter`,
 1 AS `seller_id`,
 1 AS `seller_name`,
 1 AS `seller_tier`,
 1 AS `sku_id`,
 1 AS `product_name`,
 1 AS `contract_category`,
 1 AS `quantity`,
 1 AS `fulfillment_channel`,
 1 AS `fulfilled_gmv`,
 1 AS `refund_amount`,
 1 AS `fee_credit_amount`,
 1 AS `is_returned`,
 1 AS `net_merchandise_sales`,
 1 AS `billable_weight_lbs`,
 1 AS `recorded_referral_fee`,
 1 AS `recorded_wfs_fee`,
 1 AS `recorded_ad_fee`,
 1 AS `expected_referral_fee`,
 1 AS `expected_wfs_fee`,
 1 AS `direct_wfs_cost`,
 1 AS `net_modeled_monetization`,
 1 AS `contribution_profit`,
 1 AS `fee_variance`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_mkt_order_economics`
--

DROP TABLE IF EXISTS `vw_mkt_order_economics`;
/*!50001 DROP VIEW IF EXISTS `vw_mkt_order_economics`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_mkt_order_economics` AS SELECT 
 1 AS `order_id`,
 1 AS `batch_id`,
 1 AS `order_date`,
 1 AS `order_month`,
 1 AS `order_quarter`,
 1 AS `seller_id`,
 1 AS `seller_name`,
 1 AS `seller_tier`,
 1 AS `sku_id`,
 1 AS `product_name`,
 1 AS `contract_category`,
 1 AS `quantity`,
 1 AS `fulfillment_channel`,
 1 AS `fulfilled_gmv`,
 1 AS `refund_amount`,
 1 AS `fee_credit_amount`,
 1 AS `is_returned`,
 1 AS `billable_weight_lbs`,
 1 AS `recorded_referral_fee`,
 1 AS `recorded_wfs_fee`,
 1 AS `recorded_ad_fee`,
 1 AS `expected_referral_fee`,
 1 AS `expected_wfs_fee`,
 1 AS `direct_wfs_cost`,
 1 AS `net_merchandise_sales`,
 1 AS `net_modeled_monetization`,
 1 AS `contribution_profit`,
 1 AS `fee_variance`,
 1 AS `variance_root_cause`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_order_base_fees`
--

DROP TABLE IF EXISTS `vw_order_base_fees`;
/*!50001 DROP VIEW IF EXISTS `vw_order_base_fees`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_order_base_fees` AS SELECT 
 1 AS `order_id`,
 1 AS `batch_id`,
 1 AS `order_date`,
 1 AS `order_month`,
 1 AS `order_quarter`,
 1 AS `seller_id`,
 1 AS `seller_name`,
 1 AS `seller_tier`,
 1 AS `sku_id`,
 1 AS `product_name`,
 1 AS `contract_category`,
 1 AS `quantity`,
 1 AS `fulfillment_channel`,
 1 AS `fulfilled_gmv`,
 1 AS `refund_amount`,
 1 AS `fee_credit_amount`,
 1 AS `is_returned`,
 1 AS `billable_weight_lbs`,
 1 AS `recorded_referral_fee`,
 1 AS `recorded_wfs_fee`,
 1 AS `recorded_ad_fee`,
 1 AS `expected_referral_fee`,
 1 AS `expected_wfs_fee`,
 1 AS `direct_wfs_cost`*/;
SET character_set_client = @saved_cs_client;

--
-- Final view structure for view `vw_mkt_excel_baseline`
--

/*!50001 DROP VIEW IF EXISTS `vw_mkt_excel_baseline`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `vw_mkt_excel_baseline` AS select max(`o`.`batch_id`) AS `governed_batch_id`,count(`o`.`order_id`) AS `total_orders`,sum(`o`.`fulfilled_gmv`) AS `y0_fulfilled_gmv`,sum(`o`.`net_merchandise_sales`) AS `y0_net_merchandise_sales`,round((sum(`o`.`refund_amount`) / nullif(sum(`o`.`fulfilled_gmv`),0)),4) AS `y0_return_rate_pct`,round((sum((case when (upper(`o`.`fulfillment_channel`) = 'WFS') then `o`.`fulfilled_gmv` else 0 end)) / nullif(sum(`o`.`fulfilled_gmv`),0)),4) AS `y0_wfs_adoption_pct`,sum(`o`.`recorded_referral_fee`) AS `y0_referral_fee_revenue`,sum(`o`.`recorded_wfs_fee`) AS `y0_wfs_fee_revenue`,sum(`o`.`recorded_ad_fee`) AS `y0_ad_fee_revenue`,sum(`o`.`net_modeled_monetization`) AS `y0_total_monetization_revenue`,sum(`o`.`direct_wfs_cost`) AS `y0_direct_wfs_opex`,sum(`o`.`contribution_profit`) AS `y0_contribution_profit`,sum((case when (`o`.`fee_variance` > 0) then `o`.`fee_variance` else 0 end)) AS `y0_potential_undercharge_flagged`,max(`sp`.`total_seller_payable`) AS `y0_ending_seller_payable` from (`vw_mkt_order_economics` `o` join (select sum(`vw_mkt_seller_rollforward`.`ending_modeled_seller_payable`) AS `total_seller_payable` from `vw_mkt_seller_rollforward`) `sp`) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_mkt_seller_rollforward`
--

/*!50001 DROP VIEW IF EXISTS `vw_mkt_seller_rollforward`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `vw_mkt_seller_rollforward` AS select `s`.`seller_id` AS `seller_id`,`s`.`seller_name` AS `seller_name`,`s`.`seller_tier` AS `seller_tier`,coalesce(`so`.`gross_seller_credits`,0.00) AS `seller_credits`,coalesce(`so`.`gross_fees_deducted`,0.00) AS `fees_charged`,coalesce(`so`.`net_return_deductions`,0.00) AS `return_clawbacks`,coalesce(`sp`.`total_cash_payouts`,0.00) AS `payouts_disbursed`,coalesce(`sp`.`total_reserve_adjustments`,0.00) AS `reserve_adjustments`,round(((((coalesce(`so`.`gross_seller_credits`,0.00) - coalesce(`so`.`gross_fees_deducted`,0.00)) - coalesce(`so`.`net_return_deductions`,0.00)) - coalesce(`sp`.`total_cash_payouts`,0.00)) + coalesce(`sp`.`total_reserve_adjustments`,0.00)),2) AS `ending_modeled_seller_payable` from ((`dim_sellers` `s` left join (select `vw_mkt_order_economics`.`seller_id` AS `seller_id`,sum(`vw_mkt_order_economics`.`fulfilled_gmv`) AS `gross_seller_credits`,sum(((`vw_mkt_order_economics`.`recorded_referral_fee` + `vw_mkt_order_economics`.`recorded_wfs_fee`) + `vw_mkt_order_economics`.`recorded_ad_fee`)) AS `gross_fees_deducted`,sum((`vw_mkt_order_economics`.`refund_amount` - `vw_mkt_order_economics`.`fee_credit_amount`)) AS `net_return_deductions` from `vw_mkt_order_economics` group by `vw_mkt_order_economics`.`seller_id`) `so` on((`s`.`seller_id` = `so`.`seller_id`))) left join (select `fact_settlements`.`seller_id` AS `seller_id`,sum(`fact_settlements`.`payout_amount`) AS `total_cash_payouts`,sum(`fact_settlements`.`reserve_adjustment`) AS `total_reserve_adjustments` from `fact_settlements` group by `fact_settlements`.`seller_id`) `sp` on((`s`.`seller_id` = `sp`.`seller_id`))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_order_economics_and_variances`
--

/*!50001 DROP VIEW IF EXISTS `vw_order_economics_and_variances`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `vw_order_economics_and_variances` AS select `o`.`order_id` AS `order_id`,`o`.`batch_id` AS `batch_id`,`o`.`order_date` AS `order_date`,date_format(`o`.`order_date`,'%Y-%m-01') AS `order_month`,quarter(`o`.`order_date`) AS `order_quarter`,`o`.`seller_id` AS `seller_id`,`s`.`seller_name` AS `seller_name`,`s`.`seller_tier` AS `seller_tier`,`o`.`sku_id` AS `sku_id`,`p`.`product_name` AS `product_name`,`p`.`contract_category` AS `contract_category`,`o`.`quantity` AS `quantity`,`o`.`fulfillment_channel` AS `fulfillment_channel`,round(((`o`.`gross_item_price` * `o`.`quantity`) - `o`.`promo_discount`),2) AS `fulfilled_gmv`,coalesce(`r`.`refund_amount`,0.00) AS `refund_amount`,coalesce(`r`.`fee_credit_amount`,0.00) AS `fee_credit_amount`,(case when (`r`.`return_id` is not null) then 1 else 0 end) AS `is_returned`,round((((`o`.`gross_item_price` * `o`.`quantity`) - `o`.`promo_discount`) - coalesce(`r`.`refund_amount`,0.00)),2) AS `net_merchandise_sales`,greatest(`p`.`weight_lbs`,round((((`p`.`length_in` * `p`.`width_in`) * `p`.`height_in`) / 139.0),2)) AS `billable_weight_lbs`,`o`.`recorded_referral_fee` AS `recorded_referral_fee`,`o`.`recorded_wfs_fee` AS `recorded_wfs_fee`,`o`.`recorded_ad_fee` AS `recorded_ad_fee`,round((((`o`.`gross_item_price` * `o`.`quantity`) - `o`.`promo_discount`) * coalesce(`fr`.`referral_fee_pct`,0.15)),2) AS `expected_referral_fee`,(case when (`o`.`fulfillment_channel` = 'FBM') then 0.00 else coalesce((min(`wr`.`base_fulfillment_fee`) * `o`.`quantity`),(16.50 * `o`.`quantity`)) end) AS `expected_wfs_fee`,(case when (`o`.`fulfillment_channel` = 'FBM') then 0.00 else round((`o`.`recorded_wfs_fee` * 0.68),2) end) AS `direct_wfs_cost`,round((((`o`.`recorded_referral_fee` + `o`.`recorded_wfs_fee`) + `o`.`recorded_ad_fee`) - coalesce(`r`.`fee_credit_amount`,0.00)),2) AS `net_modeled_monetization`,round(((((`o`.`recorded_referral_fee` + `o`.`recorded_wfs_fee`) + `o`.`recorded_ad_fee`) - coalesce(`r`.`fee_credit_amount`,0.00)) - (case when (`o`.`fulfillment_channel` = 'FBM') then 0.00 else round((`o`.`recorded_wfs_fee` * 0.68),2) end)),2) AS `contribution_profit`,round(((round((((`o`.`gross_item_price` * `o`.`quantity`) - `o`.`promo_discount`) * coalesce(`fr`.`referral_fee_pct`,0.15)),2) - `o`.`recorded_referral_fee`) + ((case when (`o`.`fulfillment_channel` = 'FBM') then 0.00 else coalesce((min(`wr`.`base_fulfillment_fee`) * `o`.`quantity`),(16.50 * `o`.`quantity`)) end) - `o`.`recorded_wfs_fee`)),2) AS `fee_variance` from (((((`fact_orders` `o` join `dim_sellers` `s` on((`o`.`seller_id` = `s`.`seller_id`))) join `dim_products` `p` on((`o`.`sku_id` = `p`.`sku_id`))) left join `fact_returns` `r` on((`o`.`order_id` = `r`.`order_id`))) left join `ref_fee_rules` `fr` on(((`p`.`contract_category` = `fr`.`contract_category`) and (`o`.`gross_item_price` between `fr`.`min_price` and `fr`.`max_price`) and (`o`.`order_date` between `fr`.`effective_start_date` and `fr`.`effective_end_date`)))) left join `ref_wfs_rates` `wr` on((greatest(`p`.`weight_lbs`,round((((`p`.`length_in` * `p`.`width_in`) * `p`.`height_in`) / 139.0),2)) <= `wr`.`max_weight_lbs`))) group by `o`.`order_id`,`o`.`batch_id`,`o`.`order_date`,`s`.`seller_id`,`s`.`seller_name`,`s`.`seller_tier`,`o`.`sku_id`,`p`.`product_name`,`p`.`contract_category`,`o`.`quantity`,`o`.`fulfillment_channel`,`o`.`gross_item_price`,`o`.`promo_discount`,`r`.`refund_amount`,`r`.`fee_credit_amount`,`r`.`return_id`,`p`.`weight_lbs`,`p`.`length_in`,`p`.`width_in`,`p`.`height_in`,`o`.`recorded_referral_fee`,`o`.`recorded_wfs_fee`,`o`.`recorded_ad_fee`,`fr`.`referral_fee_pct` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_mkt_order_economics`
--

/*!50001 DROP VIEW IF EXISTS `vw_mkt_order_economics`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `vw_mkt_order_economics` AS select `vw_order_base_fees`.`order_id` AS `order_id`,`vw_order_base_fees`.`batch_id` AS `batch_id`,`vw_order_base_fees`.`order_date` AS `order_date`,`vw_order_base_fees`.`order_month` AS `order_month`,`vw_order_base_fees`.`order_quarter` AS `order_quarter`,`vw_order_base_fees`.`seller_id` AS `seller_id`,`vw_order_base_fees`.`seller_name` AS `seller_name`,`vw_order_base_fees`.`seller_tier` AS `seller_tier`,`vw_order_base_fees`.`sku_id` AS `sku_id`,`vw_order_base_fees`.`product_name` AS `product_name`,`vw_order_base_fees`.`contract_category` AS `contract_category`,`vw_order_base_fees`.`quantity` AS `quantity`,`vw_order_base_fees`.`fulfillment_channel` AS `fulfillment_channel`,`vw_order_base_fees`.`fulfilled_gmv` AS `fulfilled_gmv`,`vw_order_base_fees`.`refund_amount` AS `refund_amount`,`vw_order_base_fees`.`fee_credit_amount` AS `fee_credit_amount`,`vw_order_base_fees`.`is_returned` AS `is_returned`,`vw_order_base_fees`.`billable_weight_lbs` AS `billable_weight_lbs`,`vw_order_base_fees`.`recorded_referral_fee` AS `recorded_referral_fee`,`vw_order_base_fees`.`recorded_wfs_fee` AS `recorded_wfs_fee`,`vw_order_base_fees`.`recorded_ad_fee` AS `recorded_ad_fee`,`vw_order_base_fees`.`expected_referral_fee` AS `expected_referral_fee`,`vw_order_base_fees`.`expected_wfs_fee` AS `expected_wfs_fee`,`vw_order_base_fees`.`direct_wfs_cost` AS `direct_wfs_cost`,round((`vw_order_base_fees`.`fulfilled_gmv` - `vw_order_base_fees`.`refund_amount`),2) AS `net_merchandise_sales`,round((((`vw_order_base_fees`.`recorded_referral_fee` + `vw_order_base_fees`.`recorded_wfs_fee`) + `vw_order_base_fees`.`recorded_ad_fee`) - `vw_order_base_fees`.`fee_credit_amount`),2) AS `net_modeled_monetization`,round(((((`vw_order_base_fees`.`recorded_referral_fee` + `vw_order_base_fees`.`recorded_wfs_fee`) + `vw_order_base_fees`.`recorded_ad_fee`) - `vw_order_base_fees`.`fee_credit_amount`) - `vw_order_base_fees`.`direct_wfs_cost`),2) AS `contribution_profit`,round(((`vw_order_base_fees`.`expected_referral_fee` - `vw_order_base_fees`.`recorded_referral_fee`) + (`vw_order_base_fees`.`expected_wfs_fee` - `vw_order_base_fees`.`recorded_wfs_fee`)),2) AS `fee_variance`,(case when (abs(((`vw_order_base_fees`.`expected_referral_fee` - `vw_order_base_fees`.`recorded_referral_fee`) + (`vw_order_base_fees`.`expected_wfs_fee` - `vw_order_base_fees`.`recorded_wfs_fee`))) < 0.05) then 'No Variance' when (abs((`vw_order_base_fees`.`expected_wfs_fee` - `vw_order_base_fees`.`recorded_wfs_fee`)) > abs((`vw_order_base_fees`.`expected_referral_fee` - `vw_order_base_fees`.`recorded_referral_fee`))) then 'Dim-Weight Tier Mismatch' else 'Category Rate Misclassification' end) AS `variance_root_cause` from `vw_order_base_fees` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_order_base_fees`
--

/*!50001 DROP VIEW IF EXISTS `vw_order_base_fees`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `vw_order_base_fees` AS select `o`.`order_id` AS `order_id`,`o`.`batch_id` AS `batch_id`,`o`.`order_date` AS `order_date`,date_format(`o`.`order_date`,'%Y-%m-01') AS `order_month`,quarter(`o`.`order_date`) AS `order_quarter`,`o`.`seller_id` AS `seller_id`,`s`.`seller_name` AS `seller_name`,`s`.`seller_tier` AS `seller_tier`,`o`.`sku_id` AS `sku_id`,`p`.`product_name` AS `product_name`,`p`.`contract_category` AS `contract_category`,`o`.`quantity` AS `quantity`,`o`.`fulfillment_channel` AS `fulfillment_channel`,round(((`o`.`gross_item_price` * `o`.`quantity`) - `o`.`promo_discount`),2) AS `fulfilled_gmv`,coalesce(`r`.`refund_amount`,0.00) AS `refund_amount`,coalesce(`r`.`fee_credit_amount`,0.00) AS `fee_credit_amount`,(case when (`r`.`return_id` is not null) then 1 else 0 end) AS `is_returned`,greatest(`p`.`weight_lbs`,round((((`p`.`length_in` * `p`.`width_in`) * `p`.`height_in`) / 139.0),2)) AS `billable_weight_lbs`,`o`.`recorded_referral_fee` AS `recorded_referral_fee`,`o`.`recorded_wfs_fee` AS `recorded_wfs_fee`,`o`.`recorded_ad_fee` AS `recorded_ad_fee`,round((((`o`.`gross_item_price` * `o`.`quantity`) - `o`.`promo_discount`) * coalesce(max(`fr`.`referral_fee_pct`),0.15)),2) AS `expected_referral_fee`,(case when (upper(`o`.`fulfillment_channel`) <> 'WFS') then 0.00 else coalesce((min(`wr`.`base_fulfillment_fee`) * `o`.`quantity`),(16.50 * `o`.`quantity`)) end) AS `expected_wfs_fee`,(case when (upper(`o`.`fulfillment_channel`) <> 'WFS') then 0.00 else round((`o`.`recorded_wfs_fee` * 0.68),2) end) AS `direct_wfs_cost` from (((((`fact_orders` `o` join `dim_sellers` `s` on((`o`.`seller_id` = `s`.`seller_id`))) join `dim_products` `p` on((`o`.`sku_id` = `p`.`sku_id`))) left join `fact_returns` `r` on((`o`.`order_id` = `r`.`order_id`))) left join `ref_fee_rules` `fr` on(((`p`.`contract_category` = `fr`.`contract_category`) and (`o`.`gross_item_price` between `fr`.`min_price` and `fr`.`max_price`) and (`o`.`order_date` between `fr`.`effective_start_date` and `fr`.`effective_end_date`)))) left join `ref_wfs_rates` `wr` on((greatest(`p`.`weight_lbs`,round((((`p`.`length_in` * `p`.`width_in`) * `p`.`height_in`) / 139.0),2)) <= `wr`.`max_weight_lbs`))) group by `o`.`order_id`,`o`.`batch_id`,`o`.`order_date`,`s`.`seller_id`,`s`.`seller_name`,`s`.`seller_tier`,`o`.`sku_id`,`p`.`product_name`,`p`.`contract_category`,`o`.`quantity`,`o`.`fulfillment_channel`,`o`.`gross_item_price`,`o`.`promo_discount`,`r`.`refund_amount`,`r`.`fee_credit_amount`,`r`.`return_id`,`p`.`weight_lbs`,`p`.`length_in`,`p`.`width_in`,`p`.`height_in`,`o`.`recorded_referral_fee`,`o`.`recorded_wfs_fee`,`o`.`recorded_ad_fee` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-17 12:22:20
