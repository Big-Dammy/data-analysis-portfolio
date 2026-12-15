# Public Health Analysis: Heart Disease Risk Factors

**Author:** Damilola Eniolorunda, MSc Data Science

## Question
Which patient characteristics are most strongly associated with heart disease, and what would that imply for targeted screening and prevention?

## Dataset
- **Source:** UCI Machine Learning Repository — [Heart Disease](https://archive.ics.uci.edu/dataset/45/heart+disease) (Cleveland Clinic Foundation cohort)
- **File included:** [`data/processed.cleveland.data`](data/processed.cleveland.data) — 303 patients, 14 attributes
- **Target:** angiographic disease status (`num` 0 = no disease, 1–4 = disease present), binarised for analysis
- **Key fields:** age, sex, chest-pain type, resting blood pressure, serum cholesterol, fasting blood sugar, maximum heart rate on exercise test, exercise-induced angina, ST depression (`oldpeak`)

## Methods
Python (pandas, NumPy, matplotlib). Prevalence rates by age band, sex, chest-pain type and exercise angina; distribution comparisons for cholesterol, blood pressure and maximum heart rate; and a logistic-regression model implemented in NumPy (standardised features, gradient descent, 5-fold cross-validation) reporting accuracy, AUC and standardised coefficients. Missing values (`?` in the source file) affect only `ca` (4 patients) and `thal` (2), neither used in the model.

## Key findings
- **139 of 303 patients (45.9%)** had heart disease — this is a referred clinical cohort, not a general-population prevalence.
- **Sex gap is large:** 55.3% of male patients had disease vs 25.8% of female patients.
- **Prevalence rises with age** to a peak at 55–64: 25.5% under 45, 34.1% at 45–54, **63.0% at 55–64**, 48.8% at 65+ (the 65+ dip likely reflects referral/survivor effects in a small cohort).

![Prevalence by age and sex](outputs/01_prevalence_by_age_sex.png)

- **"Asymptomatic" chest pain is the red flag, not classic angina:** 72.9% of asymptomatic patients had disease, vs 30.4% typical angina, 20.9% non-anginal pain and 18.0% atypical angina. In a referred population, absence of pain does not mean absence of disease.

![Prevalence by chest pain type](outputs/02_prevalence_by_chest_pain.png)

- **Exercise testing separates the groups clearly:** 76.8% of patients with exercise-induced angina had disease vs 30.9% without; mean maximum heart rate achieved was 139 bpm with disease vs 158 bpm without.
- **Cholesterol and blood pressure differ only modestly** in this cohort (mean cholesterol 251.5 vs 242.6 mg/dl; mean resting BP 134.6 vs 129.2 mm Hg) — both groups are already high-risk, which compresses the contrast.

![Cholesterol and blood pressure](outputs/03_cholesterol_blood_pressure.png)
![Exercise angina and heart rate](outputs/04_exercise_angina_heart_rate.png)

- **Model:** logistic regression on 9 routine features achieved **77.2% cross-validated accuracy and AUC 0.867**. Strongest standardised predictors: sex (+0.90), chest-pain type (+0.76), ST depression (+0.69), maximum heart rate (−0.60, protective), exercise-induced angina (+0.47). Fasting blood sugar contributed almost nothing (−0.06).

![Model coefficients](outputs/05_model_coefficients.png)

## Public-health implications
1. **Prioritise men aged 55–64** in opportunistic screening — the highest-yield group in this cohort.
2. **Do not use chest pain as a gatekeeper:** asymptomatic presentation carried the highest disease rate here, so risk-factor-based assessment (age, sex, BP, cholesterol, exercise tolerance) should trigger investigation even without classic symptoms.
3. **Exercise-tolerance measures are cheap and discriminating** (max heart rate, exercise angina, ST depression) and could triage referrals before costly imaging.
4. A simple 9-feature model already reaches AUC 0.87, suggesting a transparent risk score built from routine measurements could support — not replace — clinical judgement.

## Limitations
- 1980s Cleveland (USA) referred cohort, n=303 — **not** a UK general population; prevalence figures do not transfer directly to NHS screening.
- No smoking, BMI, diabetes history, medication or ethnicity data; residual confounding is likely.
- Cross-sectional design: associations are not causal.
- Small subgroups (e.g. 41 patients aged 65+) give unstable rates.

## How to run
```bash
pip install pandas numpy matplotlib
python src/analysis.py
```
Charts and summary CSVs are written to `outputs/` (`summary_metrics.csv`, prevalence tables, `logistic_coefficients.csv`).
