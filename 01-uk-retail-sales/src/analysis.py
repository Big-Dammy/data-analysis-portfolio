#!/usr/bin/env python3
"""
UK Online Retail Sales Analysis
Dataset: Online Retail II (UCI Machine Learning Repository)
https://archive.ics.uci.edu/dataset/502/online+retail+ii

Analyses two years of transactions from a UK-based online retailer:
revenue trends, top products/countries, customer behaviour (RFM),
returns, and seasonality. Charts are saved to outputs/.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_XLSX = os.path.join(BASE, "data", "online_retail_II.xlsx")
DATA_SAMPLE = os.path.join(BASE, "data", "online_retail_sample.csv")
OUT = os.path.join(BASE, "outputs")
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"figure.dpi": 140, "axes.titlesize": 12, "axes.labelsize": 10})
TEAL, NAVY, GOLD = "#0e7c7b", "#14335f", "#c99700"


def load() -> pd.DataFrame:
    csv_gz = os.path.join(BASE, "data", "online_retail_ii.csv.gz")
    if os.path.exists(csv_gz):
        df = pd.read_csv(csv_gz)
    elif os.path.exists(DATA_XLSX):
        sheets = pd.read_excel(DATA_XLSX, sheet_name=None)
        df = pd.concat(sheets.values(), ignore_index=True)
    else:  # repo ships a sample; full dataset linked in README
        df = pd.read_csv(DATA_SAMPLE)
    df.columns = [c.strip() for c in df.columns]
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["Revenue"] = df["Quantity"] * df["Price"]
    df["IsReturn"] = df["Invoice"].astype(str).str.startswith("C") | (df["Quantity"] < 0)
    return df


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


def main():
    df = load()
    sales = df[~df["IsReturn"] & (df["Price"] > 0)].copy()
    returns = df[df["IsReturn"]].copy()

    summary = {
        "transactions_rows": len(df),
        "sales_rows": len(sales),
        "return_rows": len(returns),
        "date_from": str(df["InvoiceDate"].min().date()),
        "date_to": str(df["InvoiceDate"].max().date()),
        "total_revenue_gbp": round(sales["Revenue"].sum(), 2),
        "returns_value_gbp": round(returns["Revenue"].sum(), 2),
        "unique_invoices": int(sales["Invoice"].nunique()),
        "unique_customers": int(sales["Customer ID"].nunique()),
        "unique_products": int(sales["StockCode"].nunique()),
        "countries": int(sales["Country"].nunique()),
        "avg_order_value_gbp": round(sales.groupby("Invoice")["Revenue"].sum().mean(), 2),
        "uk_revenue_share_pct": round(
            100 * sales.loc[sales["Country"] == "United Kingdom", "Revenue"].sum()
            / sales["Revenue"].sum(), 1),
    }
    pd.Series(summary, name="value").to_csv(os.path.join(OUT, "summary_metrics.csv"))
    print(summary)

    # Monthly revenue trend
    monthly = sales.set_index("InvoiceDate").resample("M")["Revenue"].sum()
    monthly.to_csv(os.path.join(OUT, "monthly_revenue.csv"), header=["revenue_gbp"])
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.plot(monthly.index, monthly.values / 1000, color=TEAL, lw=2.2, marker="o", ms=3)
    ax.fill_between(monthly.index, monthly.values / 1000, alpha=0.12, color=TEAL)
    ax.set(title="Monthly revenue (GBP thousands)", ylabel="£000s")
    ax.grid(alpha=0.25)
    save(fig, "01_monthly_revenue.png")

    # Top products
    top_products = (sales.groupby("Description")["Revenue"].sum()
                    .sort_values(ascending=False).head(10))
    top_products.to_csv(os.path.join(OUT, "top_products.csv"), header=["revenue_gbp"])
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.barh(top_products.index[::-1], top_products.values[::-1] / 1000, color=NAVY)
    ax.set(title="Top 10 products by revenue (GBP thousands)", xlabel="£000s")
    save(fig, "02_top_products.png")

    # Top countries (excl. UK dominance shown separately)
    countries = (sales.groupby("Country")["Revenue"].sum()
                 .sort_values(ascending=False).head(11))
    countries.to_csv(os.path.join(OUT, "revenue_by_country.csv"), header=["revenue_gbp"])
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.barh(countries.index[::-1], countries.values[::-1] / 1000, color=GOLD)
    ax.set(title="Revenue by country (GBP thousands)", xlabel="£000s")
    save(fig, "03_revenue_by_country.png")

    # Day-of-week / hour patterns
    sales["Weekday"] = sales["InvoiceDate"].dt.day_name()
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    dow = sales.groupby("Weekday")["Revenue"].sum().reindex(order)
    dow.to_csv(os.path.join(OUT, "revenue_by_weekday.csv"), header=["revenue_gbp"])
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(dow.index, dow.values / 1000, color=TEAL)
    ax.set(title="Revenue by day of week (GBP thousands)", ylabel="£000s")
    plt.setp(ax.get_xticklabels(), rotation=25, ha="right")
    save(fig, "04_revenue_by_weekday.png")

    # RFM customer segmentation
    cust = sales.dropna(subset=["Customer ID"]).copy()
    snapshot = cust["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = cust.groupby("Customer ID").agg(
        recency_days=("InvoiceDate", lambda s: (snapshot - s.max()).days),
        frequency=("Invoice", "nunique"),
        monetary_gbp=("Revenue", "sum"),
    )
    rfm["R"] = pd.qcut(rfm["recency_days"].rank(method="first"), 4, labels=[4, 3, 2, 1]).astype(int)
    rfm["F"] = pd.qcut(rfm["frequency"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    rfm["M"] = pd.qcut(rfm["monetary_gbp"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    rfm["segment"] = np.select(
        [(rfm.R >= 3) & (rfm.F >= 3) & (rfm.M >= 3),
         (rfm.R <= 2) & (rfm.F >= 3),
         (rfm.R >= 3) & (rfm.F <= 2)],
        ["Champions", "At risk (were frequent)", "New / promising"],
        default="Regular")
    rfm.to_csv(os.path.join(OUT, "customer_rfm_segments.csv"))
    seg = rfm.groupby("segment").agg(customers=("monetary_gbp", "size"),
                                     revenue=("monetary_gbp", "sum"))
    seg.to_csv(os.path.join(OUT, "segment_summary.csv"))
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.bar(seg.index, seg["revenue"] / 1000, color=[TEAL, "#b23a48", GOLD, NAVY][:len(seg)])
    ax.set(title="Revenue by RFM customer segment (GBP thousands)", ylabel="£000s")
    plt.setp(ax.get_xticklabels(), rotation=18, ha="right")
    save(fig, "05_rfm_segments.png")

    # Returns analysis
    ret_by_country = returns.groupby("Country")["Revenue"].agg(["count", "sum"])
    ret_by_country.to_csv(os.path.join(OUT, "returns_by_country.csv"))
    print("\nDone. Outputs in", OUT)


if __name__ == "__main__":
    main()
