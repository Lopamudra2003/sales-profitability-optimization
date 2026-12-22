"""Build a GitHub-preview PNG and a standalone, filterable HTML dashboard."""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from analyze import summarize

ROOT = Path(__file__).resolve().parents[1]
BG, INK, MUTED, BLUE, TEAL, ORANGE = "#f1f5f9","#152638","#526578","#2161b2","#168c87","#db7a38"

def preview(d,s):
    m, r, c = [summarize(d,x) for x in [["month"],["region"],["category"]]]
    fig = plt.figure(figsize=(15,9),facecolor=BG)
    fig.text(.045,.94,"Sales & profitability optimization",fontsize=25,fontweight="bold",color=INK)
    fig.text(.045,.905,"Executive overview  |  2024–2025  |  Synthetic retail scenario",fontsize=12,color=MUTED)
    labels = ["Net revenue","Gross profit","Profit margin","Modeled revenue gap"]
    vals = [f"${s['net_revenue_usd']/1e6:.2f}M",f"${s['gross_profit_usd']/1e6:.2f}M",f"{s['profit_margin_pct']:.1f}%",f"{s['revenue_leakage_pct']:.1f}%"]
    subs = ["60,000 sales lines","Before operating expenses","Revenue-weighted","Vs. discount-policy scenario"]
    for i,(lab,val,sub) in enumerate(zip(labels,vals,subs)):
        a=fig.add_axes([.045+i*.234,.74,.22,.135],facecolor="white")
        a.set_xticks([]);a.set_yticks([])
        for spine in a.spines.values():spine.set_visible(False)
        a.text(.065,.72,lab,transform=a.transAxes,color=MUTED,fontsize=11)
        a.text(.065,.38,val,transform=a.transAxes,color=ORANGE if i==3 else INK,fontsize=26,fontweight="bold")
        a.text(.065,.12,sub,transform=a.transAxes,color=MUTED,fontsize=9)
    def style(a,title):
        a.set_facecolor("white")
        a.set_title(title,loc="left",fontsize=14,fontweight="bold",color=INK,pad=14)
        a.spines[["top","right","left"]].set_visible(False)
        a.spines["bottom"].set_color("#d8e2eb")
        a.grid(axis="y",color="#e6edf4",zorder=0)
        a.tick_params(length=0,colors=MUTED,labelsize=10)
        a.set_axisbelow(True)
    a = fig.add_axes([.095,.39,.55,.25])
    style(a,"Monthly actual vs. policy-capped revenue")
    x=range(len(m))
    a.plot(x,m.policy_revenue_usd/1e3,color=TEAL,lw=2.5,label="Policy scenario",marker="o",markersize=3)
    a.plot(x,m.net_revenue_usd/1e3,color=BLUE,lw=2.5,label="Actual revenue",marker="o",markersize=3)
    a.fill_between(x,m.net_revenue_usd/1e3,m.policy_revenue_usd/1e3,color=ORANGE,alpha=.13)
    a.set_xticks(list(x)[::3],m.month.iloc[::3],rotation=25,ha="right")
    a.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f"${v:,.0f}k"))
    a.legend(loc="upper left",frameon=False,ncol=2,fontsize=9)
    a=fig.add_axes([.73,.39,.22,.25])
    style(a,"Revenue gap by region")
    bars=a.bar(r.region,r.revenue_leakage_pct,color=[BLUE if v<12 else ORANGE for v in r.revenue_leakage_pct],width=.58)
    a.bar_label(bars,labels=[f"{v:.1f}%" for v in r.revenue_leakage_pct],padding=3,fontsize=10,color=INK)
    a.set_ylim(0,20);a.set_yticks([0,5,10,15,20]);a.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f"{v:.0f}%"))
    a=fig.add_axes([.095,.11,.39,.17])
    style(a,"Gross profit margin by category")
    bars=a.bar(c.category,c.profit_margin_pct,color=TEAL,width=.55)
    a.bar_label(bars,labels=[f"{v:.1f}%" for v in c.profit_margin_pct],padding=3,fontsize=10,color=INK)
    a.set_ylim(0,29);a.tick_params(axis="x",labelrotation=12);a.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f"{v:.0f}%"))
    a=fig.add_axes([.55,.11,.4,.17],facecolor="white")
    a.set_xticks([]);a.set_yticks([])
    for spine in a.spines.values():spine.set_visible(False)
    a.text(.045,.8,"Priority recommendations",fontsize=14,color=INK,fontweight="bold",transform=a.transAxes)
    for i,t in enumerate(["Audit West region discounts: 15.6% revenue gap.",
                         "Review furniture offers: highest dollar leakage.",
                         "Pilot approval rules, then measure actual demand response."]):
        a.text(.045,.56-i*.18,"•  "+t,fontsize=10.4,color=MUTED,transform=a.transAxes)
    fig.text(.045,.025,"Scenario assumes unchanged quantities and list prices. Figures are illustrative, not company results.",fontsize=10,color=MUTED)
    fig.savefig(ROOT/"output"/"dashboard_preview.png",dpi=160,facecolor=BG)
    plt.close(fig)

def main():
    d=pd.read_csv(ROOT/"data"/"processed"/"tableau_sales.csv",low_memory=False)
    s=summarize(d).iloc[0].to_dict()
    preview(d,s)
    dims=["month","region","category","product_name"]
    records=summarize(d,dims)[dims+["net_revenue_usd","gross_profit_usd","policy_revenue_usd","revenue_leakage_usd","sales_lines"]]
    data=records.to_json(orient="values")
    template=(ROOT/"src"/"dashboard_template.html").read_text()
    (ROOT/"docs"/"index.html").write_text(template.replace("__DATA__",data))
    print("Created output/dashboard_preview.png and docs/index.html")

if __name__=="__main__":
    main()
