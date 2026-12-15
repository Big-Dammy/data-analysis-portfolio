# UK Online Retail Sales Analysis

**Author:** Damilola Eniolorunda — MSc Data Science, University of Sunderland
**Tools:** Python (pandas, NumPy, matplotlib)

## Business question
Where does revenue come from for a UK-based online retailer, which customers matter most, and what should the business do to grow and retain revenue?

## Dataset
- **Source:** Online Retail II — UCI Machine Learning Repository
- **Link:** https://archive.ics.uci.edu/dataset/502/online+retail+ii
- **Coverage:** 1,067,371 transaction rows, 1 Dec 2009 – 9 Dec 2011, 43 countries
- The full file is ~44 MB, so this repo includes a 20,000-row sample (`data/online_retail_sample.csv`). Download the full dataset from the link above and place `online_retail_II.xlsx` in `data/` to reproduce the headline numbers exactly; the script uses the full file when present and falls back to the sample.

## Method
1. Combined both yearly sheets; parsed dates; computed line revenue (`Quantity × Price`).
2. Separated sales from returns/cancellations (invoices starting with “C” or negative quantity) so revenue is not overstated.
3. Analysed monthly trend, top products, revenue by country and weekday.
4. Built RFM (Recency, Frequency, Monetary) customer segments with quartile scoring.

## Key findings
- **£20.97m revenue** from 40,077 invoices; average order value **£523.31** (wholesale-style baskets).
- **Returns are material:** 22,951 return rows worth **−£1.53m** (~7.3% of gross sales value) — worth a dedicated returns-reduction workstream.
- **UK concentration:** 85.2% of revenue is UK; next are EIRE (£664k), Netherlands (£554k) and Germany (£431k) — clear headroom for targeted international growth.
- **Top product:** Regency Cakestand 3 Tier (£345k), followed by White Hanging Heart T-Light Holder (£267k). Note “Manual” and postage lines rank highly — data-quality/fee lines that should be excluded from merchandising decisions.
- **Champions drive the business:** 1,806 RFM “Champion” customers (31% of known customers) generated **£13.43m (64% of revenue)**. 888 previously frequent customers are now “at risk” (£2.25m historic revenue) — the highest-value win-back list.

![Monthly revenue](outputs/01_monthly_revenue.png)
![Top products](outputs/02_top_products.png)
![Revenue by country](outputs/03_revenue_by_country.png)
![Revenue by weekday](outputs/04_revenue_by_weekday.png)
![RFM segments](outputs/05_rfm_segments.png)

## Recommendations
1. Protect Champions with early access/loyalty pricing; run a win-back campaign on the 888 at-risk customers before acquiring new ones.
2. Investigate the top return reasons/products behind the £1.53m returns value.
3. Test localised marketing in EIRE, Netherlands and Germany where demand already exists.
4. Clean product master data (“Manual”, postage codes) so reporting reflects sellable products.

## Limitations
- 2009–2011 data — patterns illustrate method, not current market conditions.
- ~25% of rows have no Customer ID, so RFM covers identified customers only.
- No cost/margin data, so revenue ≠ profit.

## How to run
```bash
pip install pandas numpy matplotlib openpyxl
python src/analysis.py
```
Charts and summary tables are written to `outputs/`.
