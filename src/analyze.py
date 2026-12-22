"""Clean, merge, analyze and export retail profitability data."""
from pathlib import Path
import json
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW, PROCESSED, OUTPUT = ROOT/"data"/"raw", ROOT/"data"/"processed", ROOT/"output"
RENAME = {"Line ID":"line_id","Date":"order_date","SKU":"product_id",
          "Region Code":"region_id","Units":"quantity","Discount %":"discount_rate","Sales Channel":"channel"}

def clean_and_merge(raw=RAW):
    frames = []
    for f in sorted(raw.glob("sales_*.csv")):
        df = pd.read_csv(f).rename(columns=RENAME)
        s = df["discount_rate"].astype("string").str.strip()
        df["discount_rate"] = pd.to_numeric(s.str.rstrip("%"),errors="coerce").where(~s.str.endswith("%"),pd.to_numeric(s.str.rstrip("%"),errors="coerce")/100)
        frames.append(df)
    sales = pd.concat(frames,ignore_index=True)
    audit = {"raw_sales_rows":len(sales)}
    sales["line_id"] = sales.line_id.astype("string").str.strip()
    sales["order_date"] = pd.to_datetime(sales.order_date.astype("string").str.replace("/","-",regex=False),format="%Y-%m-%d",errors="coerce")
    sales["region_id"] = sales.region_id.astype("string").str.strip().str.upper()
    sales["product_id"] = sales.product_id.astype("string").str.strip().str.upper()
    sales["quantity"] = pd.to_numeric(sales.quantity,errors="coerce")
    audit["duplicate_line_ids_removed"] = int(sales.duplicated("line_id",keep="first").sum())
    sales = sales.drop_duplicates("line_id",keep="first").copy()
    audit["missing_channels_filled"] = int(sales.channel.isna().sum())
    sales["channel"] = sales.channel.fillna("Unknown")
    valid = (sales.line_id.notna() & sales.order_date.notna() & sales.product_id.notna() &
             sales.region_id.notna() & sales.quantity.gt(0) & sales.quantity.mod(1).eq(0) &
             sales.discount_rate.between(0,1)).fillna(False)
    audit["invalid_sales_rows_removed"] = int((~valid).sum())
    sales = sales.loc[valid].copy()
    sales["quantity"] = sales.quantity.astype(int)
    products = pd.read_csv(raw/"products.csv")
    regions = pd.read_csv(raw/"regions.csv")
    policy = pd.read_csv(raw/"discount_policy.csv")
    sales = sales.merge(products,on="product_id",how="left",validate="many_to_one",indicator="_product")
    sales = sales.merge(regions,on="region_id",how="left",validate="many_to_one",indicator="_region")
    sales = sales.merge(policy,on="category",how="left",validate="many_to_one",indicator="_policy")
    valid_lookup = (sales["_product"].eq("both") & sales["_region"].eq("both") &
                    sales["_policy"].eq("both"))
    audit["unmatched_lookup_rows_removed"] = int((~valid_lookup).sum())
    sales = sales.loc[valid_lookup].drop(columns=["_product","_region","_policy"]).copy()
    audit["clean_rows"] = len(sales)
    assert audit["raw_sales_rows"] == sum(audit[k] for k in ["duplicate_line_ids_removed","invalid_sales_rows_removed","unmatched_lookup_rows_removed","clean_rows"])
    return sales,audit

def calculate_metrics(sales):
    d = sales.copy()
    d["year"] = d.order_date.dt.year
    d["month"] = d.order_date.dt.to_period("M").astype(str)
    d["gross_sales_usd"] = (d.quantity*d.list_price_usd).round(2)
    d["net_revenue_usd"] = (d.gross_sales_usd*(1-d.discount_rate)).round(2)
    d["cost_usd"] = (d.quantity*d.unit_cost_usd).round(2)
    d["gross_profit_usd"] = (d.net_revenue_usd-d.cost_usd).round(2)
    d["policy_discount_rate"] = d[["discount_rate","max_discount_rate"]].min(axis=1)
    d["policy_revenue_usd"] = (d.gross_sales_usd*(1-d.policy_discount_rate)).round(2)
    d["revenue_leakage_usd"] = (d.policy_revenue_usd-d.net_revenue_usd).round(2)
    d["over_discount_flag"] = d.discount_rate.gt(d.max_discount_rate).astype(int)
    return d.sort_values(["order_date","line_id"]).reset_index(drop=True)

MEASURES = ["quantity","gross_sales_usd","net_revenue_usd","cost_usd","gross_profit_usd","policy_revenue_usd","revenue_leakage_usd","over_discount_flag"]

def summarize(d, by=None):
    if by:
        sums = d.groupby(by,as_index=False)[MEASURES].sum()
        sums["sales_lines"] = d.groupby(by).size().to_numpy()
    else:
        sums = pd.DataFrame([d[MEASURES].sum()])
        sums["sales_lines"] = len(d)
    sums["profit_margin_pct"] = (100*sums.gross_profit_usd/sums.net_revenue_usd.replace(0,np.nan))
    sums["revenue_leakage_pct"] = (100*sums.revenue_leakage_usd/sums.policy_revenue_usd.replace(0,np.nan))
    return sums.round(4)

def run():
    PROCESSED.mkdir(parents=True,exist_ok=True)
    OUTPUT.mkdir(parents=True,exist_ok=True)
    sales,audit = clean_and_merge()
    d = calculate_metrics(sales)
    d.to_csv(PROCESSED/"tableau_sales.csv",index=False,date_format="%Y-%m-%d")
    tables = {
        "monthly_performance":["month"],
        "regional_performance":["region"],
        "category_performance":["category"],
        "product_performance":["category","product_name"],
        "discount_performance":["over_discount_flag"]
    }
    for name, dimensions in tables.items():
        summarize(d,dimensions).to_csv(OUTPUT/f"{name}.csv",index=False)
    summary = summarize(d).iloc[0].to_dict()
    summary["sales_lines"] = int(summary["sales_lines"])
    (OUTPUT/"kpi_summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    (OUTPUT/"cleaning_audit.json").write_text(json.dumps(audit,indent=2)+"\n")
    print(json.dumps({"audit":audit,"kpis":summary},indent=2))
    return d,summary

if __name__ == "__main__":
    run()
