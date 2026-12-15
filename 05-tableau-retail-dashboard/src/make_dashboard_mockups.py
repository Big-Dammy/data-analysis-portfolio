#!/usr/bin/env python3
"""Design mock-ups of the intended Tableau dashboard (matplotlib).

These are layout mock-ups with real numbers from data/*.csv — NOT
screenshots of Tableau. They show the design to build/publish in
Tableau Public. Run after prepare_tableau_extract.py.
"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA, OUT = os.path.join(BASE, "data"), os.path.join(BASE, "screenshots")
os.makedirs(OUT, exist_ok=True)
NAVY, TEAL, GOLD, RED, GREY = "#14335f", "#0e7c7b", "#c99700", "#b23a48", "#6b7280"
plt.rcParams.update({"figure.dpi": 130, "font.size": 9})


def main():
    monthly = pd.read_csv(os.path.join(DATA, "monthly_sales_by_country.csv"), parse_dates=["Month"])
    products = pd.read_csv(os.path.join(DATA, "product_sales.csv"))
    country = pd.read_csv(os.path.join(DATA, "country_sales.csv"))
    rfm = pd.read_csv(os.path.join(DATA, "customer_rfm.csv"))
    m = pd.read_csv(os.path.join(DATA, "headline_metrics.csv"), index_col=0)["value"]

    trend = monthly.groupby("Month")["revenue_gbp"].sum()
    top = products[~products["is_fee_or_manual"]].head(8)
    seg = rfm.groupby("segment")["monetary_gbp"].sum().sort_values(ascending=False)

    # ---- Mock-up 1: executive dashboard ----
    fig = plt.figure(figsize=(13.3, 7.5))
    gs = GridSpec(3, 3, figure=fig, height_ratios=[0.55, 1.4, 1.4], hspace=0.55, wspace=0.32)
    fig.suptitle("UK Online Retail — Sales Dashboard  (design mock-up, real data)",
                 fontsize=15, fontweight="bold", color=NAVY, y=0.98)
    kpis = [("Revenue", f"£{float(m['total_revenue_gbp'])/1e6:.2f}m"),
            ("Orders", f"{int(float(m['orders'])):,}"),
            ("Avg order value", f"£{float(m['avg_order_value_gbp']):,.2f}")]
    for i, (label, val) in enumerate(kpis):
        ax = fig.add_subplot(gs[0, i]); ax.axis("off")
        ax.text(0.5, 0.68, val, ha="center", fontsize=19, fontweight="bold", color=TEAL)
        ax.text(0.5, 0.22, label, ha="center", fontsize=10, color=GREY)

    ax = fig.add_subplot(gs[1, :2])
    ax.plot(trend.index, trend.values / 1000, color=TEAL, lw=2.2, marker="o", ms=3)
    ax.fill_between(trend.index, trend.values / 1000, alpha=0.12, color=TEAL)
    ax.set(title="Revenue trend by month (£000s) — filter: Country", ylabel="£000s")
    ax.grid(alpha=0.25)

    ax = fig.add_subplot(gs[1, 2])
    c = country.head(6)
    ax.barh(c["Country"][::-1], c["revenue_gbp"][::-1] / 1e6, color=GOLD)
    ax.set(title="Revenue by country (£m)", xlabel="£m")

    ax = fig.add_subplot(gs[2, :2])
    ax.barh(top["Description"][::-1], top["revenue_gbp"][::-1] / 1000, color=NAVY)
    ax.set(title="Top products by revenue (£000s, fee lines excluded)", xlabel="£000s")

    ax = fig.add_subplot(gs[2, 2])
    ax.bar(seg.index, seg.values / 1e6, color=[TEAL, NAVY, RED, GOLD][:len(seg)])
    ax.set(title="Revenue by RFM segment (£m)", ylabel="£m")
    plt.setp(ax.get_xticklabels(), rotation=22, ha="right", fontsize=8)

    fig.text(0.01, 0.01, "Source: UCI Online Retail II · Dec 2009–Dec 2011 · "
             "Mock-up generated in Python; build/publish in Tableau Public.",
             fontsize=8, color=GREY)
    fig.savefig(os.path.join(OUT, "01_dashboard_overview_mockup.png"), bbox_inches="tight")
    plt.close(fig)

    # ---- Mock-up 2: customer / RFM detail sheet ----
    fig, axes = plt.subplots(1, 2, figsize=(13.3, 5.2))
    fig.suptitle("Customer sheet — RFM segments  (design mock-up, real data)",
                 fontsize=14, fontweight="bold", color=NAVY)
    colours = {"Champions": TEAL, "Regular": NAVY,
               "At risk (were frequent)": RED, "New / promising": GOLD}
    for name, g in rfm.groupby("segment"):
        axes[0].scatter(g["recency_days"], g["monetary_gbp"], s=7, alpha=0.45,
                        label=name, color=colours.get(name, GREY))
    axes[0].set(title="Recency vs lifetime spend (log scale)",
                xlabel="Days since last order", ylabel="Lifetime spend (£)")
    axes[0].set_yscale("log"); axes[0].legend(fontsize=8); axes[0].grid(alpha=0.25)
    counts = rfm["segment"].value_counts()
    axes[1].bar(counts.index, counts.values,
                color=[colours.get(s, GREY) for s in counts.index])
    axes[1].set(title="Customers per segment", ylabel="Customers")
    plt.setp(axes[1].get_xticklabels(), rotation=22, ha="right", fontsize=8)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(os.path.join(OUT, "02_customer_rfm_sheet_mockup.png"), bbox_inches="tight")
    plt.close(fig)
    print("Mock-ups written to", OUT)


if __name__ == "__main__":
    main()
