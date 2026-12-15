#!/usr/bin/env python3
"""
Bank Marketing Campaign Analysis
Dataset: UCI Bank Marketing — https://archive.ics.uci.edu/dataset/222/bank+marketing
File: data/bank-additional-full.csv (41,188 phone-marketing contacts, Portuguese bank)
      A 5,000-row sample (bank-additional-sample.csv) is included in the repo;
      download the full file from UCI to reproduce the exact figures.

Question: Which customers, contact methods and timings convert to term-deposit
subscriptions, and how should the next campaign be targeted?
"""
import os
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


def load():
    full = os.path.join(BASE, "data", "bank-additional-full.csv")
    sample = os.path.join(BASE, "data", "bank-additional-sample.csv")
    path = full if os.path.exists(full) else sample
    print("using", path)
    df = pd.read_csv(path, sep=";")
    df["subscribed"] = (df["y"] == "yes").astype(int)
    return df


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


def conversion(df, col, min_n=100):
    t = df.groupby(col)["subscribed"].agg(["count", "mean"])
    t.columns = ["contacts", "conversion_pct"]
    t["conversion_pct"] = (t["conversion_pct"] * 100).round(2)
    return t[t["contacts"] >= min_n].sort_values("conversion_pct", ascending=False)


def barh(t, title, name, colour=TEAL):
    fig, ax = plt.subplots(figsize=(7.5, max(3.2, 0.42 * len(t) + 1)))
    ax.barh(t.index[::-1].astype(str), t["conversion_pct"].values[::-1], color=colour)
    for i, v in enumerate(t["conversion_pct"].values[::-1]):
        ax.text(v + 0.2, i, f"{v:.1f}%", va="center", fontsize=8)
    ax.set(title=title, xlabel="Conversion rate (%)",
           xlim=(0, t["conversion_pct"].max() * 1.18))
    ax.grid(axis="x", alpha=0.25)
    save(fig, name)


def main():
    df = load()
    summary = {
        "contacts": len(df),
        "subscriptions": int(df["subscribed"].sum()),
        "overall_conversion_pct": round(100 * df["subscribed"].mean(), 2),
        "age_mean": round(df["age"].mean(), 1),
        "cellular_share_pct": round(100 * (df["contact"] == "cellular").mean(), 1),
        "cellular_conversion_pct": round(100 * df.loc[df.contact == "cellular", "subscribed"].mean(), 2),
        "telephone_conversion_pct": round(100 * df.loc[df.contact == "telephone", "subscribed"].mean(), 2),
        "prev_success_conversion_pct": round(100 * df.loc[df.poutcome == "success", "subscribed"].mean(), 2),
        "prev_failure_conversion_pct": round(100 * df.loc[df.poutcome == "failure", "subscribed"].mean(), 2),
        "no_prev_campaign_conversion_pct": round(100 * df.loc[df.poutcome == "nonexistent", "subscribed"].mean(), 2),
        "median_duration_yes_sec": int(df.loc[df.subscribed == 1, "duration"].median()),
        "median_duration_no_sec": int(df.loc[df.subscribed == 0, "duration"].median()),
    }

    # Age bands
    df["age_band"] = pd.cut(df["age"], [0, 24, 34, 44, 54, 64, 120],
                            labels=["<25", "25-34", "35-44", "45-54", "55-64", "65+"])
    age_t = conversion(df, "age_band").reindex(["<25", "25-34", "35-44", "45-54", "55-64", "65+"])
    age_t.to_csv(os.path.join(OUT, "conversion_by_age_band.csv"))
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ax.bar(age_t.index, age_t["conversion_pct"], color=TEAL)
    for i, v in enumerate(age_t["conversion_pct"]):
        ax.text(i, v + 0.3, f"{v:.1f}%", ha="center", fontsize=8)
    ax.axhline(summary["overall_conversion_pct"], color=RED, ls="--", lw=1,
               label=f"Overall {summary['overall_conversion_pct']:.1f}%")
    ax.set(title="Conversion rate by age band", ylabel="% subscribed")
    ax.legend(frameon=False, fontsize=8); ax.grid(axis="y", alpha=0.25)
    save(fig, "01_conversion_by_age.png")

    job_t = conversion(df, "job")
    job_t.to_csv(os.path.join(OUT, "conversion_by_job.csv"))
    barh(job_t, "Conversion rate by job", "02_conversion_by_job.png", NAVY)

    month_order = ["mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
    month_t = conversion(df, "month").reindex([m for m in month_order if m in df["month"].unique()])
    month_t.to_csv(os.path.join(OUT, "conversion_by_month.csv"))
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ax.bar(month_t.index, month_t["conversion_pct"], color=GOLD)
    ax.set(title="Conversion rate by contact month", ylabel="% subscribed")
    ax.grid(axis="y", alpha=0.25)
    save(fig, "03_conversion_by_month.png")

    contact_t = conversion(df, "contact")
    prev_t = conversion(df, "poutcome")
    contact_t.to_csv(os.path.join(OUT, "conversion_by_contact.csv"))
    prev_t.to_csv(os.path.join(OUT, "conversion_by_previous_outcome.csv"))
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.6))
    axes[0].bar(contact_t.index, contact_t["conversion_pct"], color=[TEAL, NAVY][:len(contact_t)])
    axes[0].set(title="By contact type", ylabel="% subscribed")
    axes[1].bar(prev_t.index, prev_t["conversion_pct"], color=[TEAL, GOLD, RED][:len(prev_t)])
    axes[1].set(title="By previous campaign outcome", ylabel="% subscribed")
    plt.setp(axes[1].get_xticklabels(), rotation=15, ha="right")
    for ax in axes:
        ax.grid(axis="y", alpha=0.25)
    save(fig, "04_contact_and_previous_outcome.png")

    # Campaign fatigue: contacts in this campaign vs conversion
    df["campaign_capped"] = df["campaign"].clip(upper=6)
    camp_t = conversion(df, "campaign_capped")
    camp_t.to_csv(os.path.join(OUT, "conversion_by_contacts_in_campaign.csv"))
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ax.plot(camp_t.index, camp_t["conversion_pct"], color=RED, marker="o", lw=2)
    ax.set(title="Conversion falls as contacts in this campaign rise (6 = 6+)",
           xlabel="Contacts in this campaign", ylabel="% subscribed")
    ax.grid(alpha=0.25)
    save(fig, "05_campaign_fatigue.png")

    # Duration caveat chart (known only after the call — leakage if used for targeting)
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    for s, label, colour in [(0, "Did not subscribe", NAVY), (1, "Subscribed", TEAL)]:
        ax.hist(df.loc[df.subscribed == s, "duration"].clip(upper=1200), bins=40,
                alpha=0.55, label=label, color=colour)
    ax.set(title="Last-call duration by outcome (seconds, capped at 1,200)",
           xlabel="Duration (s)", ylabel="Contacts")
    ax.legend(frameon=False, fontsize=8)
    save(fig, "06_call_duration_caveat.png")

    edu_t = conversion(df, "education")
    edu_t.to_csv(os.path.join(OUT, "conversion_by_education.csv"))
    summary["best_job"] = job_t.index[0]
    summary["best_job_conversion_pct"] = float(job_t["conversion_pct"].iloc[0])
    summary["best_month"] = month_t["conversion_pct"].idxmax()
    summary["best_month_conversion_pct"] = float(month_t["conversion_pct"].max())
    summary["worst_month"] = month_t["conversion_pct"].idxmin()
    summary["worst_month_conversion_pct"] = float(month_t["conversion_pct"].min())
    pd.Series(summary, name="value").to_csv(os.path.join(OUT, "summary_metrics.csv"))
    print(summary)


if __name__ == "__main__":
    main()
