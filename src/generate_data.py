"""Generate deterministic, fictional retail sales data for a portfolio demo."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

def main():
    RAW.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(2026)
    groups = {
        "Technology": [("Monitor", 249), ("Keyboard", 59), ("Mouse", 35), ("Headphones", 89), ("Webcam", 69), ("SSD", 119)],
        "Furniture": [("Desk", 310), ("Office Chair", 225), ("Bookcase", 165), ("Cabinet", 195), ("Table", 280), ("Standing Desk", 480)],
        "Office Supplies": [("Notebook Pack", 18), ("Printer Paper", 24), ("Pen Set", 12), ("Binder Set", 16), ("Desk Organizer", 32), ("Labels", 14)],
        "Accessories": [("Laptop Bag", 65), ("USB Hub", 49), ("Power Bank", 55), ("Cable Kit", 20), ("Tablet Case", 29), ("Travel Adapter", 38)]
    }
    products = []
    for category, items in groups.items():
        for name, price in items:
            products.append(dict(product_id=f"P{len(products)+1:03}", product_name=name, category=category,
                                 list_price_usd=price, unit_cost_usd=round(price*rng.uniform(.52,.79),2)))
    products = pd.DataFrame(products)
    regions = pd.DataFrame({"region_id":["N","S","E","W"], "region":["North","South","East","West"]})
    policy = pd.DataFrame({"category":list(groups),"max_discount_rate":[.15,.15,.10,.12]})
    products.to_csv(RAW/"products.csv", index=False)
    regions.to_csv(RAW/"regions.csv", index=False)
    policy.to_csv(RAW/"discount_policy.csv", index=False)

    n = 60_000
    dates = pd.date_range("2024-01-01","2025-12-31")
    weights = np.select([dates.month == 11, dates.month == 12, dates.month == 10], [1.6,1.9,1.2], default=1.)
    d = rng.choice(dates.to_numpy(), n, p=weights/weights.sum())
    p = rng.choice(products.product_id, n)
    r = rng.choice(regions.region_id, n, p=[.25,.24,.23,.28])
    q = rng.choice([1,2,3,4,5,6], n, p=[.43,.27,.15,.09,.04,.02])
    channel = rng.choice(["Online","Store","Partner"], n, p=[.49,.34,.17]).astype(object)
    pl = products.set_index("product_id")
    cats = pl.loc[p,"category"].to_numpy()
    caps = policy.set_index("category").loc[cats,"max_discount_rate"].to_numpy()
    gross = pl.loc[p,"list_price_usd"].to_numpy()*q

    # This intentionally constructed scenario targets a 12% revenue gap versus
    # a policy-capped counterfactual, assuming the same quantities and prices.
    over_prob = pd.Series(r).map({"N":.48,"S":.58,"E":.36,"W":.68}).to_numpy()
    over = rng.random(n) < over_prob
    base = rng.uniform(0,1,n)*caps
    excess = rng.uniform(.5,1.5,n)
    lo, hi = 0., .5
    for _ in range(50):
        level = (lo+hi)/2
        rate = np.where(over, np.minimum(caps+level*excess,.60),base)
        benchmark = np.round(gross*(1-np.minimum(rate,caps)),2).sum()
        actual = np.round(gross*(1-rate),2).sum()
        if (benchmark-actual)/benchmark < .12: lo = level
        else: hi = level
    rate = np.round(np.where(over,np.minimum(caps+(lo+hi)/2*excess,.60),base),4)
    channel[rng.choice(n, 320, replace=False)] = None
    orders = pd.DataFrame({"line_id":[f"L{i:06}" for i in range(1,n+1)],
                           "order_date":pd.to_datetime(d).strftime("%Y-%m-%d"),
                           "product_id":p,"region_id":r,"quantity":q,
                           "discount_rate":rate,"channel":channel})
    orders.loc[rng.choice(n, 350, replace=False),"region_id"] = orders.loc[rng.choice(n, 350, replace=False),"region_id"] if False else orders["region_id"]
    messy = rng.choice(n,350,replace=False)
    orders.loc[messy,"region_id"] = orders.loc[messy,"region_id"].str.lower().map(lambda x:f" {x} ")
    messy_dates = rng.choice(n,180,replace=False)
    orders.loc[messy_dates,"order_date"] = orders.loc[messy_dates,"order_date"].str.replace("-","/",regex=False)
    # Intentionally add duplicate lines plus-invalid records for cleaning audit.
    orders = pd.concat([orders, orders.sample(100,random_state=7)],ignore_index=True)
    bad = orders.iloc[:12].copy()
    bad["line_id"] = [f"BAD{i:03}" for i in range(12)]
    bad.loc[bad.index[:4],"quantity"] = -1
    bad.loc[bad.index[4:8],"product_id"] = "UNKNOWN"
    bad.loc[bad.index[8:],"discount_rate"] = 1.5
    orders = pd.concat([orders,bad],ignore_index=True)
    earlier = orders[orders.order_date.str.startswith("2024")].copy()
    later = orders[orders.order_date.str.startswith("2025")].copy()
    earlier.to_csv(RAW/"sales_2024.csv",index=False)
    # Simulate an export with a different schema and percentage-formatted rates.
    later["discount_rate"] = later["discount_rate"].map(lambda x:f"{x*100:.2f}%")
    later.rename(columns={"line_id":"Line ID","order_date":"Date","product_id":"SKU",
                          "region_id":"Region Code","quantity":"Units","discount_rate":"Discount %","channel":"Sales Channel"}).to_csv(RAW/"sales_2025.csv",index=False)
    print(f"Generated {len(orders):,} raw sales rows, including intentional quality issues.")

if __name__ == "__main__":
    main()
