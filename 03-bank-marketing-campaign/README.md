# Bank Marketing Campaign Analysis

**Author:** Damilola Eniolorunda, MSc Data Science

## Question
Which customers, contact methods and timings convert to term-deposit subscriptions, and how should the next phone-marketing campaign be targeted to waste fewer calls?

## Dataset
- **Source:** UCI Machine Learning Repository — [Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing) (Portuguese bank, phone campaigns)
- **Full file:** `bank-additional-full.csv` — 41,188 contacts, 20 input variables + target `y` (subscribed to a term deposit: yes/no). Download from the UCI link above and place it in `data/` to reproduce the exact figures below.
- **Included in repo:** [`data/bank-additional-sample.csv`](data/bank-additional-sample.csv) — a 5,000-row random sample (seed 42) so the code runs out of the box; the script automatically prefers the full file when present.

## Methods
Python (pandas, matplotlib). Conversion-rate analysis by age band, job, education, contact type, month, previous campaign outcome and number of contacts in the current campaign, with group sizes checked before interpreting any rate.

## Key findings
- **Overall conversion: 11.27%** (4,640 subscriptions from 41,188 contacts).
- **Previous success is the single strongest signal:** customers who subscribed in a previous campaign converted at **65.11%**, vs 14.23% after a previous failure and 8.83% with no previous campaign.
- **Mobile beats landline nearly 3-to-1:** cellular contacts converted at 14.74% vs 5.23% for telephone.
- **Age is U-shaped:** under-25s converted at 23.97% and over-65s at **47.21%**, while the core 35–54 working-age bands converted at only 8.65%.

![Conversion by age](outputs/01_conversion_by_age.png)

- **Students (31.43%) and retired customers (25.23%)** are the best jobs; blue-collar (6.89%) and services (8.14%) the worst — consistent with the age pattern.

![Conversion by job](outputs/02_conversion_by_job.png)

- **Timing matters, but volume confounds it:** March (50.55%), December (48.9%), September (44.91%) and October (43.87%) show the highest rates but on small contact volumes (182–718), while May — the biggest push, 13,769 contacts — converted at just 6.43%. The bank appears to call its best prospects in small, selective waves and blast everyone in May.

![Conversion by month](outputs/03_conversion_by_month.png)
![Contact type and previous outcome](outputs/04_contact_and_previous_outcome.png)

- **Campaign fatigue is real:** conversion falls monotonically from 13.04% on the first contact in a campaign to 5.49% by the sixth-or-more contact. Repeated calling burns goodwill and agent time.

![Campaign fatigue](outputs/05_campaign_fatigue.png)

- **⚠️ Call-duration caveat:** subscribers' calls lasted a median 449s vs 163s for non-subscribers — but duration is only known *after* the call ends. Using it in a targeting model is target leakage; it describes a good conversation, it cannot select who to call.

![Call duration caveat](outputs/06_call_duration_caveat.png)

## Recommendations
1. **Prioritise previous subscribers** (65% conversion) and previous-failure customers (14%) before cold contacts (8.8%).
2. **Default to mobile numbers**; treat landline-only customers as low priority.
3. **Cap contacts at 2–3 per campaign** — beyond that, marginal conversion halves.
4. **Target students and retirees** with tailored messaging rather than mass May-style blasts; spread selective waves across the year.
5. Exclude `duration` from any predictive targeting model (leakage).

## Limitations
- Observational campaign data: month effects are confounded by who was selected for each wave.
- Economic indicators in the dataset (Euribor, employment variation) were not modelled here.
- One Portuguese bank, 2008–2010 era campaigns — behaviour may differ in today's UK market and under current consent rules.

## How to run
```bash
pip install pandas matplotlib
python src/analysis.py
```
Outputs (charts + conversion tables + `summary_metrics.csv`) are written to `outputs/`.
