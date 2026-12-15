#!/usr/bin/env python3
"""
Air Quality Analysis (Italian city, hourly sensor data, Mar 2004 - Apr 2005)
Dataset: UCI Air Quality — https://archive.ics.uci.edu/dataset/360/air+quality
File: data/AirQualityUCI.csv (semicolon-separated, decimal commas, -200 = missing)

Questions: How do CO, NOx, NO2 and benzene vary by hour and month? How well do
the low-cost metal-oxide sensors track the reference analysers? How much data
is missing and how should it be handled?
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "outputs")
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"figure.dpi": 140, "axes.titlesize": 11, "axes.labelsize": 9,
                     "xtick.labelsize": 8, "ytick.labelsize": 8})
TEAL, NAVY, GOLD, RED = "#0e7c7b", "#14335f", "#c99700", "#b23a48"

POLLUTANTS = ["CO(GT)", "NOx(GT)", "NO2(GT)", "C6H6(GT)"]
SENSORS = ["PT08.S1(CO)", "PT08.S2(NMHC)", "PT08.S3(NOx)", "PT08.S4(NO2)", "PT08.S5(O3)"]


def load():
    df = pd.read_csv(os.path.join(BASE, "data", "AirQualityUCI.csv"),
                     sep=";", decimal=",", na_values=-200)
    df = df.dropna(axis=1, how="all")
    df["datetime"] = pd.to_datetime(df["Date"] + " " + df["Time"],
                                    format="%d/%m/%Y %H.%M.%S", errors="coerce")
    df = df.dropna(subset=["datetime"]).set_index("datetime").sort_index()
    return df


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


def main():
    df = load()
    numeric = df.select_dtypes(include=[float, int])
    missing = (numeric.isna().mean() * 100).round(1).sort_values(ascending=False)
    missing.to_csv(os.path.join(OUT, "missing_data_pct.csv"), header=["missing_pct"])

    summary = {
        "hourly_records": len(df),
        "from": str(df.index.min()), "to": str(df.index.max()),
        "co_mean_mg_m3": round(df["CO(GT)"].mean(), 2),
        "co_max_mg_m3": round(df["CO(GT)"].max(), 1),
        "nox_mean_ppb": round(df["NOx(GT)"].mean(), 1),
        "no2_mean_ug_m3": round(df["NO2(GT)"].mean(), 1),
        "benzene_mean_ug_m3": round(df["C6H6(GT)"].mean(), 1),
        "nmhc_missing_pct": float(missing.get("NMHC(GT)", np.nan)),
        "co_missing_pct": float(missing.get("CO(GT)", np.nan)),
        "corr_sensorS1_vs_CO": round(df["PT08.S1(CO)"].corr(df["CO(GT)"]), 3),
        "corr_sensorS3_vs_NOx": round(df["PT08.S3(NOx)"].corr(df["NOx(GT)"]), 3),
        "corr_sensorS4_vs_NO2": round(df["PT08.S4(NO2)"].corr(df["NO2(GT)"]), 3),
        "corr_CO_vs_NOx": round(df["CO(GT)"].corr(df["NOx(GT)"]), 3),
        "corr_CO_vs_benzene": round(df["CO(GT)"].corr(df["C6H6(GT)"]), 3),
    }

    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.barh(missing.index[::-1], missing.values[::-1], color=RED)
    ax.set(title="Missing data by column (% of hours, -200 treated as missing)",
           xlabel="% missing")
    ax.grid(axis="x", alpha=0.25)
    save(fig, "01_missing_data.png")

    # Diurnal pattern
    hourly = df.groupby(df.index.hour)[["CO(GT)", "NOx(GT)", "NO2(GT)"]].mean()
    hourly.to_csv(os.path.join(OUT, "mean_by_hour.csv"))
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.plot(hourly.index, hourly["CO(GT)"], color=TEAL, lw=2, label="CO (mg/m³)")
    ax.set_xlabel("Hour of day"); ax.set_ylabel("CO (mg/m³)", color=TEAL)
    ax2 = ax.twinx()
    ax2.plot(hourly.index, hourly["NOx(GT)"], color=RED, lw=2, label="NOx (ppb)")
    ax2.plot(hourly.index, hourly["NO2(GT)"], color=GOLD, lw=2, label="NO2 (µg/m³)")
    ax2.set_ylabel("NOx (ppb) / NO2 (µg/m³)")
    ax.set_title("Average pollution by hour of day — rush-hour peaks")
    ax.set_xticks(range(0, 24, 2)); ax.grid(alpha=0.25)
    lines, labels = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines + lines2, labels + labels2, frameon=False, fontsize=8, loc="upper left")
    save(fig, "02_hourly_pattern.png")
    summary["co_peak_hour"] = int(hourly["CO(GT)"].idxmax())
    summary["co_peak_hour_mean"] = round(float(hourly["CO(GT)"].max()), 2)
    summary["co_quiet_hour"] = int(hourly["CO(GT)"].idxmin())
    summary["co_quiet_hour_mean"] = round(float(hourly["CO(GT)"].min()), 2)

    # Monthly pattern
    monthly = df[POLLUTANTS].resample("M").mean()
    monthly.to_csv(os.path.join(OUT, "monthly_means.csv"))
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    ax.plot(monthly.index, monthly["NOx(GT)"], color=RED, lw=2, marker="o", ms=3, label="NOx (ppb)")
    ax.plot(monthly.index, monthly["NO2(GT)"], color=GOLD, lw=2, marker="o", ms=3, label="NO2 (µg/m³)")
    ax.set_title("Monthly mean NOx and NO2 — winter peaks")
    ax.grid(alpha=0.25); ax.legend(frameon=False, fontsize=8)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    save(fig, "03_monthly_pattern.png")
    summary["nox_worst_month"] = str(monthly["NOx(GT)"].idxmax().date())
    summary["nox_worst_month_mean"] = round(float(monthly["NOx(GT)"].max()), 1)
    summary["nox_best_month"] = str(monthly["NOx(GT)"].idxmin().date())
    summary["nox_best_month_mean"] = round(float(monthly["NOx(GT)"].min()), 1)

    # Correlation heatmap (pollutants + sensors + weather)
    cols = POLLUTANTS + SENSORS + ["T", "RH"]
    corr = df[cols].corr()
    corr.round(3).to_csv(os.path.join(OUT, "correlation_matrix.csv"))
    fig, ax = plt.subplots(figsize=(8, 6.5))
    im = ax.imshow(corr.values, cmap="RdYlGn", vmin=-1, vmax=1)
    ax.set_xticks(range(len(cols))); ax.set_xticklabels(cols, rotation=45, ha="left", fontsize=7)
    ax.set_yticks(range(len(cols))); ax.set_yticklabels(cols, fontsize=7)
    for i in range(len(cols)):
        for j in range(len(cols)):
            ax.text(j, i, f"{corr.values[i, j]:.2f}", ha="center", va="center", fontsize=6)
    ax.set_title("Correlation matrix: reference pollutants, sensors, weather")
    fig.colorbar(im, shrink=0.85)
    save(fig, "04_correlation_heatmap.png")

    # Sensor vs reference scatter (CO)
    d = df[["PT08.S1(CO)", "CO(GT)"]].dropna()
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.scatter(d["PT08.S1(CO)"], d["CO(GT)"], s=4, alpha=0.25, color=TEAL)
    ax.set(title=f"Low-cost sensor S1 vs reference CO (r = {summary['corr_sensorS1_vs_CO']:.2f})",
           xlabel="PT08.S1(CO) sensor response", ylabel="CO(GT) mg/m³")
    ax.grid(alpha=0.25)
    save(fig, "05_sensor_vs_reference_co.png")

    # Weekday vs weekend
    df["weekend"] = df.index.dayofweek >= 5
    wk = df.groupby("weekend")[POLLUTANTS].mean()
    wk.index = ["Weekday", "Weekend"]
    wk.round(2).to_csv(os.path.join(OUT, "weekday_vs_weekend.csv"))
    summary["co_weekday_mean"] = round(float(wk.loc["Weekday", "CO(GT)"]), 2)
    summary["co_weekend_mean"] = round(float(wk.loc["Weekend", "CO(GT)"]), 2)

    pd.Series(summary, name="value").to_csv(os.path.join(OUT, "summary_metrics.csv"))
    print(summary)


if __name__ == "__main__":
    main()
