# Data dictionary

## Raw files

| File | Grain | Key |
| --- | --- | --- |
| sales_2024.csv | One sales line (including intentional duplicates and invalid rows) | line_id |
| sales_2025.csv | One sales line; alternative export column names and percentage-formatted discounts | Line ID |
| products.csv | One product | product_id |
| regions.csv | One sales region | region_id |
| discount_policy.csv | One category-specific cap | category |

The synthetic catalog has 24 products in four categories and four geographic regions (North, South, East, West). All prices and costs are in USD.

## Clean sales export

| Field | Type | Meaning |
| --- | --- | --- |
| line_id | Text | Unique sale line identifier |
| order_date | Date | Transaction date |
| product_id | Text | Catalog key |
| region_id | Text | Region code |
| quantity | Integer | Units sold |
| discount_rate | Decimal | Actual discount fraction (0.20 = 20%) |
| channel | Text | Online, Store, Partner or Unknown |
| product_name | Text | Product label |
| category | Text | Product category |
| list_price_usd | Decimal | Unit list price before discount |
| unit_cost_usd | Decimal | Cost per unit |
| region | Text | Region name |
| max_discount_rate | Decimal | Policy cap by category |
| year | Integer | Calendar year |
| month | Text | Calendar month (YYYY-MM) |
| gross_sales_usd | Decimal | Units × list price |
| net_revenue_usd | Decimal | Gross sales after actual discount |
| cost_usd | Decimal | Units × unit cost |
| gross_profit_usd | Decimal | Net revenue minus cost |
| policy_discount_rate | Decimal | Lower of actual discount and policy cap |
| policy_revenue_usd | Decimal | Modeled revenue using policy-capped discount |
| revenue_leakage_usd | Decimal | Modeled policy revenue minus actual net revenue |
| over_discount_flag | Integer | 1 if discount exceeds category cap; otherwise 0 |

Summary tables also include sales_lines (number of unique clean lines), profit_margin_pct and revenue_leakage_pct (percentage points from 0–100 rather than a decimal fraction).
