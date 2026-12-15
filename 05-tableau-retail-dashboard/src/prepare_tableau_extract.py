#!/usr/bin/env python3
"""
Build Tableau-ready extracts for the UK Online Retail dashboard.

Source dataset: Online Retail II (UCI Machine Learning Repository)
https://archive.ics.uci.edu/dataset/502/online+retail+ii

Input (first found wins):
  1. ../../uk-retail-sales-analysis/data/online_retail_ii.csv.gz  (full, local)
  2. data/online_retail_ii.csv.gz / .xlsx placed in this project
  3. ../01-uk-retail-sales/data/online_retail_sample.csv          (20k sample)

Outputs (data/): small aggregated CSVs Tableau Public handles easily.
Aggregating in Python keeps the workbook fast and the repo light, while
the dashboard still supports filtering by month, country and segment.
"""
import os
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "data")
os.makedirs(OUT, exist_ok=True)

CANDIDATES = [
    os.path.join(BASE, "..", "..", "uk-retail-sales-analysis", "data", "online_retail_ii.csv.gz"),
    os.path.join(OUT, "online_retail_ii.csv.gz"),
    os.path.join(OUT, "online_retail_II.xlsx"),
    os.path.join(BASE, "..", "01-uk-retail-sales", "data", "online_retail_sample.csv"),
]


def load() -> pd.DataFrame:
    for path in CANDIDATES:
        if os.path.exists(path):
            print("Loading", os.path.normpath(path))
            if path.endswith(".xlsx"):
                sheets = pd.read_excel(path, sheet_name=None)
                df = pd.concat(sheets.values(), ignore_index=True)
            else:
                df = pd.read_csv(path)
            break
    else:
        raise FileNotFoundError(
            "No dataset found. Download Online Retail II from "
            "https://archive.ics.uci.edu/dataset/502/online+retail+ii "
            "and place online_retail_II.xlsx in data/.")
    df.columns = [c.strip() for c in df.columns]
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["Revenue"] = df["Quantity"] * df["Price"]
    df["IsReturn"] = df["Invoice"].astype(str).str.startswith("C") | (df["Quantity"] < 0)
    return df


def main():
    df = load()
    sales = df[~df["IsReturn"] & (df["Price"] > 0)].copy()
    returns = df[df["IsReturn"]].copy()
    sales["Month"] = sales["InvoiceDate"].dt.to_period("M").dt.to_timestamp()
    sales["Date"] = sales["InvoiceDate"].dt.normalize()
    returns["Month"] = returns["InvoiceDate"].dt.to_period("M").dt.to_timestamp()

    # 1) Monthly sales by country — trend + country filter/map source
    monthly = sales.groupby(["Month", "Country"]).agg(
        revenue_gbp=("Revenue", "sum"),
        orders=("Invoice", "nunique"),
        units_sold=("Quantity", "sum"),
        customers=("Customer ID", "nunique"),
    ).reset_index()
    ret_m = returns.groupby(["Month", "Country"])["Revenue"].sum().rename("returns_value_gbp").reset_index()
    monthly = monthly.merge(ret_m, on=["Month", "Country"], how="left").fillna({"returns_value_gbp": 0})
    monthly["avg_order_value_gbp"] = monthly["revenue_gbp"] / monthly["orders"]
    monthly["Month"] = monthly["Month"].dt.strftime("%Y-%m-%d")
    monthly.to_csv(os.path.join(OUT, "monthly_sales_by_country.csv"), index=False)

    # 2) Daily sales — seasonality / weekday analysis
    daily = sales.groupby("Date").agg(
        revenue_gbp=("Revenue", "sum"), orders=("Invoice", "nunique"),
        units_sold=("Quantity", "sum")).reset_index()
    daily["weekday"] = daily["Date"].dt.day_name()
    daily["Date"] = daily["Date"].dt.strftime("%Y-%m-%d")
    daily.to_csv(os.path.join(OUT, "daily_sales.csv"), index=False)

    # 3) Product sales — top-products sheet (fee/manual lines flagged)
    products = sales.groupby(["StockCode", "Description"]).agg(
        revenue_gbp=("Revenue", "sum"), units_sold=("Quantity", "sum"),
        orders=("Invoice", "nunique"), avg_price_gbp=("Price", "mean")).reset_index()
    products["is_fee_or_manual"] = products["Description"].str.upper().isin(
        ["MANUAL", "POSTAGE", "DOTCOM POSTAGE"])
    products = products.sort_values("revenue_gbp", ascending=False)
    products.to_csv(os.path.join(OUT, "product_sales.csv"), index=False)

    # 4) Country summary — map / bar sheet
    country = sales.groupby("Country").agg(
        revenue_gbp=("Revenue", "sum"), orders=("Invoice", "nunique"),
        units_sold=("Quantity", "sum"), customers=("Customer ID", "nunique")).reset_index()
    country["revenue_share_pct"] = 100 * country["revenue_gbp"] / country["revenue_gbp"].sum()
    country["avg_order_value_gbp"] = country["revenue_gbp"] / country["orders"]
    country = country.sort_values("revenue_gbp", ascending=False)
    country.to_csv(os.path.join(OUT, "country_sales.csv"), index=False)

    # 5) Customer RFM — segmentation sheet (same method as project 01)
    cust = sales.dropna(subset=["Customer ID"]).copy()
    snapshot = cust["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = cust.groupby("Customer ID").agg(
        country=("Country", lambda s: s.mode().iat[0]),
        recency_days=("InvoiceDate", lambda s: (snapshot - s.max()).days),
        frequency_orders=("Invoice", "nunique"),
        monetary_gbp=("Revenue", "sum")).reset_index()
    rfm["r_score"] = pd.qcut(rfm["recency_days"].rank(method="first"), 4, labels=[4, 3, 2, 1]).astype(int)
    rfm["f_score"] = pd.qcut(rfm["frequency_orders"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    rfm["m_score"] = pd.qcut(rfm["monetary_gbp"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    rfm["segment"] = np.select(
        [(rfm.r_score >= 3) & (rfm.f_score >= 3) & (rfm.m_score >= 3),
         (rfm.r_score <= 2) & (rfm.f_score >= 3),
         (rfm.r_score >= 3) & (rfm.f_score <= 2)],
        ["Champions", "At risk (were frequent)", "New / promising"], default="Regular")
    rfm.to_csv(os.path.join(OUT, "customer_rfm.csv"), index=False)

    # Headline metrics — printed and saved so README numbers are traceable
    seg = rfm.groupby("segment").agg(customers=("Customer ID", "size"),
                                     revenue_gbp=("monetary_gbp", "sum"))
    metrics = {
        "rows_total": len(df), "sales_rows": len(sales), "return_rows": len(returns),
        "date_from": str(df["InvoiceDate"].min().date()),
        "date_to": str(df["InvoiceDate"].max().date()),
        "total_revenue_gbp": round(sales["Revenue"].sum(), 2),
        "returns_value_gbp": round(returns["Revenue"].sum(), 2),
        "orders": int(sales["Invoice"].nunique()),
        "avg_order_value_gbp": round(sales.groupby("Invoice")["Revenue"].sum().mean(), 2),
        "customers": int(sales["Customer ID"].nunique()),
        "countries": int(sales["Country"].nunique()),
        "uk_revenue_share_pct": round(100 * sales.loc[
            sales["Country"] == "United Kingdom", "Revenue"].sum() / sales["Revenue"].sum(), 1),
        "champions_customers": int(seg.loc["Champions", "customers"]),
        "champions_revenue_gbp": round(seg.loc["Champions", "revenue_gbp"], 2),
        "champions_revenue_share_pct": round(
            100 * seg.loc["Champions", "revenue_gbp"] / sales["Revenue"].sum(), 1),
        "at_risk_customers": int(seg.loc["At risk (were frequent)", "customers"]),
    }
    pd.Series(metrics, name="value").to_csv(os.path.join(OUT, "headline_metrics.csv"))
    for k, v in metrics.items():
        print(f"{k}: {v}")
    print("\nExtracts written to", OUT)
    for f in sorted(os.listdir(OUT)):
        if f.endswith(".csv"):
            print(f, os.path.getsize(os.path.join(OUT, f)), "bytes")


if __name__ == "__main__":
    main()
