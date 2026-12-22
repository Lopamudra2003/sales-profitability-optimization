# Build the executive dashboard in Tableau

The repository contains a complete Python analysis and an interactive HTML dashboard. This guide helps you recreate the executive view in Tableau Desktop or Tableau Public using the included CSV. A native Tableau workbook is not supplied; save the workbook after building it in Tableau.

## 1. Connect the data

1. Open Tableau and select **Text file** on the Connect pane.
2. Choose `data/processed/tableau_sales.csv`.
3. In the Data Source tab, confirm that `order_date` is Date; `year` and `quantity` are whole numbers; monetary and rate fields are decimal numbers; and IDs, region, category and product name are strings.
4. Create a worksheet. Tableau may display field names in title case with spaces. Use the actual names in your Data pane when creating calculations.

## 2. Create key measures

The CSV already includes the line-level amounts. Create the following aggregate calculations. In the examples, the field names are Tableau's commonly inferred display names; select the corresponding actual field from the Data pane if naming differs.

**Net Revenue**
```
SUM([Net Revenue Usd])
```

**Gross Profit**
```
SUM([Gross Profit Usd])
```

**Gross Profit Margin**
```
IF SUM([Net Revenue Usd]) != 0 THEN
    SUM([Gross Profit Usd]) / SUM([Net Revenue Usd])
END
```

**Revenue Gap %**
```
IF SUM([Policy Revenue Usd]) != 0 THEN
    SUM([Revenue Leakage Usd]) / SUM([Policy Revenue Usd])
END
```

Format the margin and revenue gap as percentages with 1–2 decimal places (do not multiply these calculations by 100). Format revenue and gross profit in USD.

## 3. Create the worksheets

| Sheet name | Columns | Rows | Marks and labels |
| --- | --- | --- | --- |
| KPI – Revenue | — | — | Text: Net Revenue |
| KPI – Profit | — | — | Text: Gross Profit |
| KPI – Margin | — | — | Text: Gross Profit Margin |
| KPI – Gap | — | — | Text: Revenue Gap % |
| Monthly revenue | continuous MONTH(order_date) | Measure Values | Line; Measure Names on Color; keep only SUM(Net Revenue Usd) and SUM(Policy Revenue Usd) |
| Gap by region | region | Revenue Gap % | Bar; show labels; color by gap |
| Category margin | category | Gross Profit Margin | Bar; show labels |
| Product leakage | product_name | SUM(Revenue Leakage Usd) | Bar; sort descending; add Gross Profit Margin to Tooltip |

For the product view, use a descending sort on total leakage. For a global Top 5, filter Product Name to the Top 5 by SUM(Revenue Leakage Usd). If you need Top 5 within selected region/year/category values, make those filters context filters.

## 4. Assemble the dashboard

Create a new Dashboard and choose an approximate 1300 × 800 size.

- Title: Sales & Profitability Optimization.
- Place KPI sheets across the top in a horizontal container.
- Place the monthly revenue trend on the left and regional revenue gap on the right.
- Place category margin and product leakage below.
- Use blue for actual net revenue, teal for policy revenue and orange for excessive discounting.
- Show year, region and category filters from the worksheets. Apply each filter to all worksheets using the same data source.
- Add a visible caption: **Fictional dataset | Policy revenue assumes unchanged unit volume and list price.**

## 5. Verify and export

With all filters cleared, verify:

- Net revenue: $10,797,247.18.
- Gross profit: $1,374,180.72.
- Gross margin: 12.73%.
- Modeled revenue gap: 12.00% ($1,472,351.13).
- West has a 15.64% gap and Furniture an 8.02% gross margin.

Compare to `output/dashboard_preview.png` as a layout reference. Save your Tableau workbook as a packaged workbook (.twbx) and add it to the GitHub repository. If publishing to Tableau Public, remember that a published workbook and its synthetic data will be publicly accessible.
