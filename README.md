# Sales & Profitability Optimization

A reproducible retail analytics portfolio project that combines sales exports and reference data, measures revenue and product profitability, and evaluates how excessive discounting could affect gross margins.

**Python · Pandas · NumPy · Matplotlib · Tableau-ready data · Interactive HTML**

> **Data disclosure:** This is a fictional retail case study, not actual company data. The generator intentionally calibrates a discount-policy scenario to approximately 12% revenue leakage for demonstration. The findings are computed from the included data; they are not verified business losses or guaranteed recoverable revenue.

![Executive dashboard preview](output/dashboard_preview.png)

## Business objective

The fictional retailer wants to understand why revenue does not always translate into gross profit. The analysis answers four questions:

- Which products and categories are most and least profitable?
- How do sales and margins vary by region and month?
- How much revenue is below a simulated discount-policy benchmark?
- Which discounts should be reviewed first?

## Executive summary

| Metric | Result |
| --- | ---: |
| Raw sales lines | 60,112 |
| Clean sales lines | 60,000 |
| Regions | 4 |
| Net revenue | $10,797,247.18 |
| Gross profit | $1,374,180.72 |
| Gross profit margin | 12.73% |
| Policy-capped revenue | $12,269,598.31 |
| Modeled revenue gap | $1,472,351.13 |
| Modeled gap as % of policy revenue | 12.00% |

### Findings and recommendations

- **West** has the largest modeled regional gap (15.64%, about $527,539) and the lowest regional gross margin (7.76%). Prioritize discount approval reviews there.
- **Furniture** generates the most revenue ($6.64M) but has the lowest category margin (8.02%) and the largest modeled dollar gap (about $920,392). Review large promotions and product-level unit economics.
- Sales lines beyond policy caps have a combined **−4.00% gross margin**, compared with 26.58% for within-policy lines. This is a descriptive comparison, not a causal estimate.
- The generated data show year-end seasonal peaks. Plan campaigns with margin guardrails and evaluate whether stricter discounting changes conversion or volume.

## Analytical workflow

1. Generate two annual sales exports and three reference datasets using a fixed random seed.
2. Normalize column names, region codes, dates and percentage strings; remove duplicate lines; fill missing sales channels; reject invalid quantities, rates and unmatched keys.
3. Merge sales with product costs, regions and category discount caps using validated many-to-one joins.
4. Calculate line-level revenue, gross profit and counterfactual discount-policy metrics.
5. Aggregate monthly, regional, category, product and discount performance; export clean data for Tableau.
6. Visualize KPIs and findings with Matplotlib and an interactive dashboard.

### Data quality audit

| Action | Records |
| --- | ---: |
| Raw records | 60,112 |
| Duplicate lines removed | 100 |
| Invalid sales rows removed | 8 |
| Unmatched reference rows removed | 4 |
| Retained clean records | 60,000 |

321 missing sales-channel values are filled with `Unknown` during cleaning (before invalid or unmatched rows are removed).

## Key metric definitions

- **Gross sales** = quantity × list price.
- **Net revenue** = gross sales × (1 − actual discount).
- **Cost of goods sold** = quantity × unit cost.
- **Gross profit** = net revenue − cost of goods sold.
- **Gross profit margin** = sum(gross profit) ÷ sum(net revenue).
- **Policy-capped discount** = minimum(actual discount, policy cap).
- **Policy revenue** = gross sales × (1 − policy-capped discount).
- **Modeled revenue gap** = policy revenue − net revenue.
- **Revenue gap %** = sum(modeled revenue gap) ÷ sum(policy revenue).

All monetary values are USD and line amounts are rounded to cents. Ratios use sums rather than averaging line percentages. The counterfactual holds units sold, list prices and costs constant; real-world changes in demand may produce different results. Gross profit excludes operating expenses, shipping, tax and returns.

## Run the project

Install Python 3.10+ and open a terminal in the project folder.

```bash
python -m venv .venv
```

Activate on Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

On macOS/Linux: `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python src/generate_data.py
python src/analyze.py
python src/build_dashboard.py
python -m unittest discover -s tests -v
```

The input and output files are also committed for viewing without running Python.

### Dashboard

- Open [the interactive HTML dashboard](docs/index.html) locally in any modern web browser. Use year, region and category filters to recalculate charts and KPIs. No server or network connection is required.
- To host the HTML dashboard on GitHub Pages, enable Pages in the repository settings with the main branch and `/docs` folder as the publishing source.
- For Tableau, use [the step-by-step dashboard guide](docs/TABLEAU_GUIDE.md) and [the clean sales export](data/processed/tableau_sales.csv). A native Tableau workbook is not included; the guide explains how to create one from the supplied data.

### Analysis notebook

Open [the analysis notebook](notebooks/sales_profitability_analysis.ipynb) on GitHub or use Jupyter after installing it (`python -m pip install notebook`). The notebook imports the same reusable cleaning and analysis code and explains the results.

## Repository structure

```text
sales-profitability-optimization/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/                     # Two sales exports + three lookup CSVs
│   └── processed/tableau_sales.csv
├── src/
│   ├── generate_data.py
│   ├── analyze.py
│   ├── build_dashboard.py
│   └── dashboard_template.html
├── notebooks/
│   └── sales_profitability_analysis.ipynb
├── output/
│   ├── dashboard_preview.png
│   ├── cleaning_audit.json
│   ├── kpi_summary.json
│   └── performance_summary CSVs
├── docs/
│   ├── index.html
│   ├── TABLEAU_GUIDE.md
│   └── DATA_DICTIONARY.md
└── tests/test_analysis.py
```

## Next steps

Validate the discount policy against actual transaction history; incorporate returns, fulfillment expenses and promotion timing; estimate discount elasticity using an A/B test or an appropriately controlled study; then optimize offers subject to a minimum contribution margin.
