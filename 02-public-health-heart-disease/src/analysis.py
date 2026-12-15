#!/usr/bin/env python3
"""
Public Health: Heart Disease Risk Analysis (Cleveland cohort)
Dataset: UCI Heart Disease — https://archive.ics.uci.edu/dataset/45/heart+disease
File: data/processed.cleveland.data (303 patients, 14 attributes)

Questions: How does heart-disease prevalence vary by age, sex, chest-pain
type, cholesterol, blood pressure and exercise-induced angina? Which
factors best predict disease in a simple logistic-regression model, and
what would that imply for screening?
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

COLS = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", "thalach",
        "exang", "oldpeak", "slope", "ca", "thal", "num"]


def load():
    df = pd.read_csv(os.path.join(BASE, "data", "processed.cleveland.data"),
                     header=None, names=COLS, na_values="?")
    df["disease"] = (df["num"] > 0).astype(int)  # 0 = no disease, 1-4 = disease
    return df


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


def rate_table(df, col, labels=None):
    t = df.groupby(col)["disease"].agg(["count", "mean"])
    t.columns = ["patients", "prevalence_pct"]
    t["prevalence_pct"] = (t["prevalence_pct"] * 100).round(1)
    if labels:
        t.index = [labels.get(i, i) for i in t.index]
    return t


def logistic_regression(X, y, lr=0.1, iters=3000):
    """Simple logistic regression by gradient descent (NumPy only)."""
    Xb = np.hstack([np.ones((len(X), 1)), X])
    w = np.zeros(Xb.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-Xb @ w))
        w -= lr * (Xb.T @ (p - y)) / len(y)
    return w


def auc_score(y, p):
    order = np.argsort(p)
    ranks = np.empty(len(p)); ranks[order] = np.arange(1, len(p) + 1)
    # average ranks for ties
    s = pd.Series(p)
    ranks = s.rank().values
    pos, neg = y == 1, y == 0
    return (ranks[pos].sum() - pos.sum() * (pos.sum() + 1) / 2) / (pos.sum() * neg.sum())


def main():
    df = load()
    print(df.shape, "missing per column:\n", df.isna().sum()[df.isna().sum() > 0])

    summary = {
        "patients": len(df),
        "with_disease": int(df["disease"].sum()),
        "prevalence_pct": round(100 * df["disease"].mean(), 1),
        "age_mean": round(df["age"].mean(), 1),
        "age_min": int(df["age"].min()), "age_max": int(df["age"].max()),
        "male_patients": int((df["sex"] == 1).sum()),
        "female_patients": int((df["sex"] == 0).sum()),
        "male_prevalence_pct": round(100 * df.loc[df.sex == 1, "disease"].mean(), 1),
        "female_prevalence_pct": round(100 * df.loc[df.sex == 0, "disease"].mean(), 1),
        "chol_mean_disease": round(df.loc[df.disease == 1, "chol"].mean(), 1),
        "chol_mean_no_disease": round(df.loc[df.disease == 0, "chol"].mean(), 1),
        "bp_mean_disease": round(df.loc[df.disease == 1, "trestbps"].mean(), 1),
        "bp_mean_no_disease": round(df.loc[df.disease == 0, "trestbps"].mean(), 1),
        "thalach_mean_disease": round(df.loc[df.disease == 1, "thalach"].mean(), 1),
        "thalach_mean_no_disease": round(df.loc[df.disease == 0, "thalach"].mean(), 1),
    }

    # Prevalence by age band and sex
    df["age_band"] = pd.cut(df["age"], [0, 44, 54, 64, 120],
                            labels=["<45", "45-54", "55-64", "65+"])
    age_t = rate_table(df, "age_band")
    age_t.to_csv(os.path.join(OUT, "prevalence_by_age_band.csv"))
    sex_age = df.groupby(["age_band", "sex"], observed=True)["disease"].mean().unstack() * 100
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    x = np.arange(len(sex_age))
    ax.bar(x - 0.2, sex_age[0], 0.4, label="Female", color=TEAL)
    ax.bar(x + 0.2, sex_age[1], 0.4, label="Male", color=NAVY)
    ax.set_xticks(x); ax.set_xticklabels(sex_age.index)
    ax.set(title="Heart-disease prevalence by age band and sex (%)", ylabel="% with disease")
    ax.legend(frameon=False, fontsize=8); ax.grid(axis="y", alpha=0.25)
    save(fig, "01_prevalence_by_age_sex.png")

    # Chest pain type
    cp_labels = {1: "Typical angina", 2: "Atypical angina",
                 3: "Non-anginal pain", 4: "Asymptomatic"}
    cp_t = rate_table(df, "cp", cp_labels)
    cp_t.to_csv(os.path.join(OUT, "prevalence_by_chest_pain.csv"))
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ax.barh(cp_t.index, cp_t["prevalence_pct"], color=RED)
    for i, v in enumerate(cp_t["prevalence_pct"]):
        ax.text(v + 1, i, f"{v:.0f}%", va="center", fontsize=8)
    ax.set(title="Prevalence by chest-pain type (%)", xlabel="% with disease", xlim=(0, 88))
    ax.grid(axis="x", alpha=0.25)
    save(fig, "02_prevalence_by_chest_pain.png")

    # Cholesterol and blood pressure distributions
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.6))
    for ax, col, title in [(axes[0], "chol", "Serum cholesterol (mg/dl)"),
                           (axes[1], "trestbps", "Resting blood pressure (mm Hg)")]:
        for d, label, colour in [(0, "No disease", TEAL), (1, "Disease", RED)]:
            ax.hist(df.loc[df.disease == d, col].dropna(), bins=18, alpha=0.55,
                    label=label, color=colour)
        ax.set(title=title, ylabel="Patients"); ax.legend(frameon=False, fontsize=8)
    save(fig, "03_cholesterol_blood_pressure.png")

    # Exercise-induced angina + max heart rate
    ex_t = rate_table(df, "exang", {0: "No exercise angina", 1: "Exercise angina"})
    ex_t.to_csv(os.path.join(OUT, "prevalence_by_exercise_angina.csv"))
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.6))
    axes[0].bar(ex_t.index, ex_t["prevalence_pct"], color=[TEAL, RED])
    axes[0].set(title="Prevalence by exercise-induced angina (%)", ylabel="% with disease")
    plt.setp(axes[0].get_xticklabels(), rotation=12, ha="right")
    for d, label, colour in [(0, "No disease", TEAL), (1, "Disease", RED)]:
        axes[1].hist(df.loc[df.disease == d, "thalach"], bins=18, alpha=0.55,
                     label=label, color=colour)
    axes[1].set(title="Max heart rate achieved (exercise test)", ylabel="Patients")
    axes[1].legend(frameon=False, fontsize=8)
    save(fig, "04_exercise_angina_heart_rate.png")

    # Logistic regression (standardised features, 5-fold CV by hand)
    feats = ["age", "sex", "cp", "trestbps", "chol", "fbs", "thalach", "exang", "oldpeak"]
    d = df.dropna(subset=feats).copy()
    X = d[feats].values.astype(float)
    y = d["disease"].values.astype(float)
    mu, sd = X.mean(0), X.std(0)
    Xs = (X - mu) / sd
    rng = np.random.RandomState(42)
    idx = rng.permutation(len(y))
    folds = np.array_split(idx, 5)
    probs = np.zeros(len(y))
    for f in folds:
        tr = np.setdiff1d(idx, f)
        w = logistic_regression(Xs[tr], y[tr])
        probs[f] = 1 / (1 + np.exp(-(np.hstack([np.ones((len(f), 1)), Xs[f]]) @ w)))
    acc = ((probs >= 0.5).astype(int) == y).mean()
    auc = auc_score(y, probs)
    w_full = logistic_regression(Xs, y)
    coef = pd.Series(w_full[1:], index=feats).sort_values(key=abs, ascending=False)
    coef.to_csv(os.path.join(OUT, "logistic_coefficients.csv"), header=["standardised_coefficient"])
    summary["model_patients"] = len(d)
    summary["model_cv_accuracy_pct"] = round(100 * acc, 1)
    summary["model_cv_auc"] = round(auc, 3)
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    colours = [RED if v > 0 else TEAL for v in coef.values]
    ax.barh(coef.index[::-1], coef.values[::-1], color=colours[::-1])
    ax.axvline(0, color="black", lw=0.8)
    ax.set(title="Logistic regression: standardised coefficients\n(red = higher risk, teal = lower risk)",
           xlabel="Coefficient (per 1 SD)")
    save(fig, "05_model_coefficients.png")

    pd.Series(summary, name="value").to_csv(os.path.join(OUT, "summary_metrics.csv"))
    print(summary)
    print(coef.round(3))


if __name__ == "__main__":
    main()
