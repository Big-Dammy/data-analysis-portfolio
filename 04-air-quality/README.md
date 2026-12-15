# Air Quality Analysis: Pollution Patterns and Low-Cost Sensors

**Author:** Damilola Eniolorunda, MSc Data Science

## Question
How do carbon monoxide (CO), nitrogen oxides (NOx, NO₂) and benzene vary by hour, month and weekday in a polluted Italian city — and how well do cheap metal-oxide sensors track the certified reference analysers?

## Dataset
- **Source:** UCI Machine Learning Repository — [Air Quality](https://archive.ics.uci.edu/dataset/360/air+quality)
- **File included:** [`data/AirQualityUCI.csv`](data/AirQualityUCI.csv) — hourly averages, 10 Mar 2004 – 4 Apr 2005, 9,357 valid hourly records after parsing
- **Format quirks handled in code:** semicolon-separated, decimal commas, `-200` coded as missing, trailing empty columns
- **Fields:** reference CO (mg/m³), NOx (ppb), NO₂ (µg/m³), benzene C₆H₆ (µg/m³), five PT08 sensor responses, temperature, relative/absolute humidity

## Methods
Python (pandas, matplotlib). Missing-data audit first, then diurnal/monthly/weekday aggregation and Pearson correlations between pollutants, sensors and weather. No imputation: means and correlations use pairwise-complete observations, and missingness is reported rather than hidden.

## Key findings
- **Missing data is the first story:** NMHC reference readings are missing for **90.2%** of hours (effectively unusable), CO for 18.0%. Any analysis that silently drops or fills these would mislead.

![Missing data](outputs/01_missing_data.png)

- **Averages are high:** mean CO 2.15 mg/m³ (peak hour 11.9), mean NOx 246.9 ppb, mean NO₂ 113.1 µg/m³, mean benzene 10.1 µg/m³.
- **Clear rush-hour signature:** mean CO bottoms at 0.71 mg/m³ at 05:00 and peaks at **3.73 mg/m³ at 19:00** (morning peak ~09:00), a five-fold daily swing driven by traffic.

![Hourly pattern](outputs/02_hourly_pattern.png)

- **Strong seasonality:** monthly mean NOx peaked at **424 ppb in November 2004** and fell to **76 ppb in August 2004** — winter heating, temperature inversions and lower dispersion vs summer conditions and holiday traffic.

![Monthly pattern](outputs/03_monthly_pattern.png)

- **Weekends are cleaner:** mean CO 1.65 mg/m³ at weekends vs 2.36 mg/m³ on weekdays (−30%), again pointing at traffic as the dominant source.
- **Pollutants move together** (common combustion source): CO–benzene r = 0.93, CO–NOx r = 0.80, NOx–NO₂ r = 0.76.
- **Low-cost sensors: mixed verdict.** Sensor S1 tracks reference CO well (r = 0.88) and S2 tracks benzene almost perfectly (r = 0.98), so calibrated low-cost sensors could densify CO/benzene monitoring. But S3 vs NOx is **negative** (r = −0.66, an inverse-response sensor needing careful calibration) and S4 vs NO₂ is weak (r = 0.16) — that pairing should not be trusted without recalibration or replacement.

![Correlation heatmap](outputs/04_correlation_heatmap.png)
![Sensor vs reference CO](outputs/05_sensor_vs_reference_co.png)

## Implications
1. **Traffic management is the lever:** rush-hour and weekday peaks dominate exposure; measures targeting peak traffic (or warning sensitive groups at 08:00–10:00 and 18:00–20:00) address the worst hours.
2. **Winter is the risk season** — air-quality alerts and enforcement should be weighted to November–February.
3. **Sensor networks need per-pollutant validation:** S1/S2-style sensors are promising for CO/benzene; NO₂ sensing here is not fit for purpose uncalibrated.
4. **Data-quality monitoring matters:** a reference channel missing 90% of hours (NMHC) should trigger maintenance alerts, not silent gaps.

## Limitations
- One roadside site in one Italian city, 2004–2005 — levels and fleet mix have changed since; patterns (diurnal/seasonal) generalise better than absolute values.
- Sensor drift over the 13 months was not modelled; correlations may degrade over time.
- Pairwise-complete correlations assume missingness is not systematically related to pollution level, which may not hold during analyser faults.

## How to run
```bash
pip install pandas matplotlib
python src/analysis.py
```
Outputs (charts, `missing_data_pct.csv`, hourly/monthly means, correlation matrix, `summary_metrics.csv`) are written to `outputs/`.
