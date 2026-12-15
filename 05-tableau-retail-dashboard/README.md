# Tableau Dashboard: UK Online Retail Sales

**Author:** Damilola Eniolorunda — MSc Data Science, University of Sunderland
**Tools:** Tableau (dashboard) · Python/pandas (data preparation)

An interactive Tableau dashboard version of [Project 01](../01-uk-retail-sales/README.md):
the same UK online-retail analysis, rebuilt as a filterable dashboard an
employer can explore — revenue trend, top products, revenue by country and
RFM customer segments.

> **Status — read this first.** The data extracts, dashboard design and
> workbook in this folder are complete and the numbers are real. The
> workbook (`.twb`) was authored programmatically and its XML is
> well-formed, but it has **not yet been opened in Tableau** — Tableau
> Desktop/Public was not available in the build environment, so it is
> not claimed as verified-in-Tableau. The screenshots below are
> **design mock-ups generated in Python with the real data**, not
> screenshots of Tableau. Final step: open the workbook in Tableau
> Public (free), check/repair the sheets if Tableau asks, and publish —
> step-by-step guide at the bottom. If the workbook misbehaves, the
> fallback build from the CSV extracts takes about 20 minutes and is
> also documented below.

## Business question
Where does revenue come from, which products and countries drive it, and
which customers matter most — in a form a manager can filter live
(by country, month and customer segment) rather than a static report?

## Dataset
- **Source:** Online Retail II — UCI Machine Learning Repository
- **Link:** https://archive.ics.uci.edu/dataset/502/online+retail+ii
- **Coverage:** 1,067,371 transaction rows, 1 Dec 2009 – 9 Dec 2011,
  43 countries, 5,878 identified customers
- Full file (~44 MB) is not in this repo; `src/prepare_tableau_extract.py`
  rebuilds the extracts from it, or from the 20,000-row sample in
  Project 01 if the full file is absent (headline numbers then differ).

## Data preparation (Python → Tableau extracts)
Tableau Public works best with clean, aggregated extracts, so Python does
the heavy lifting and Tableau does the exploring:
1. Combined both yearly sheets; parsed dates; line revenue = `Quantity × Price`.
2. Separated returns/cancellations (invoice starting “C” or negative
   quantity) so revenue is never overstated; returns kept as their own measure.
3. Aggregated to month × country, day, product, country and customer level.
4. RFM segmentation with the same quartile method as Project 01.
5. Fee/manual lines (POSTAGE, DOTCOM POSTAGE, MANUAL) flagged, not deleted,
   so the dashboard can exclude them with one filter.

### Data dictionary (`data/`, 784 KB total)
| File | Grain | Key fields |
|---|---|---|
| `monthly_sales_by_country.csv` | month × country (573 rows) | Month, Country, revenue_gbp, orders, units_sold, customers, returns_value_gbp, avg_order_value_gbp |
| `daily_sales.csv` | day | Date, weekday, revenue_gbp, orders, units_sold |
| `product_sales.csv` | product (5,630 rows) | StockCode, Description, revenue_gbp, units_sold, orders, avg_price_gbp, is_fee_or_manual |
| `country_sales.csv` | country (43 rows) | Country, revenue_gbp, orders, customers, revenue_share_pct, avg_order_value_gbp |
| `customer_rfm.csv` | customer (5,878 rows) | Customer ID, country, recency_days, frequency_orders, monetary_gbp, r/f/m_score, segment |
| `headline_metrics.csv` | metric | every headline number below, for traceability |

## Dashboard design
**Workbook:** `workbook/uk-retail-sales-dashboard.twb` — 4 CSV data
sources, 5 worksheets, 1 dashboard (“UK Retail Sales Dashboard”, 1200×800).

| Sheet | Source | Design |
|---|---|---|
| KPI Revenue | monthly | Big-number revenue (add Orders + AOV text sheets the same way) |
| Revenue Trend | monthly | Line chart, Month → revenue; **Country filter** (apply to all sheets) |
| Revenue by Country | country | Sorted bar (or filled map: Country → geographic role); UK dwarfs the rest — consider log scale or “excl. UK” toggle |
| Top Products | products | Sorted bar, Top-N parameter (default 10), filter `is_fee_or_manual = FALSE` |
| RFM Segments | customer_rfm | Bar of revenue by segment; segment as dashboard filter/action |

**Filters & actions to set in Tableau:** Country (all sheets), Month
range, Segment highlight action from RFM sheet, Top-N parameter on
products. Calculated fields worth adding: `Returns % = -SUM(returns_value_gbp)/SUM(revenue_gbp)`,
`Revenue share` (percent-of-total table calc).

![Dashboard overview mock-up](screenshots/01_dashboard_overview_mockup.png)
![Customer RFM sheet mock-up](screenshots/02_customer_rfm_sheet_mockup.png)

*Design mock-ups with real data (Python/matplotlib) — the layout to
reproduce in Tableau, not Tableau screenshots.*

## Key findings (verified from the full dataset)
- **£20.97m revenue**, 40,077 orders, **average order value £523.31**
  (wholesale-style baskets), Dec 2009 – Dec 2011.
- **UK = 85.2% of revenue** (£17.87m); next EIRE £664k, Netherlands
  £554k, Germany £431k — the country filter makes this concentration,
  and the international headroom, immediately visible.
- **Top product:** Regency Cakestand 3 Tier (£345k), then White Hanging
  Heart T-Light Holder (£267k) — once postage/manual fee lines are
  filtered out, which the dashboard does by design.
- **Champions drive the business:** 1,806 customers (31% of identified)
  generated **£13.43m — 64.1% of revenue**. 888 previously frequent
  customers are “at risk” — the win-back list the RFM sheet surfaces.
- **Returns −£1.53m** (~7.3% of gross sales) across 22,951 return rows;
  tracked as its own measure so it can be monitored, not hidden.
- Strong **Q4 seasonality** (Nov peaks both years) — visible in the
  trend sheet and the reason stock/marketing should be planned around it.

## Publish it on Tableau Public (free) — step by step
1. Create a free account at https://public.tableau.com (in your own name —
   the profile becomes part of your CV presence).
2. Download **Tableau Public** desktop app (free) from the same site and sign in.
3. Open `workbook/uk-retail-sales-dashboard.twb`. If Tableau cannot find
   the CSVs, point each data source at the matching file in `data/`
   (Data → Edit Data Source). Check each sheet renders; fix shelves if
   Tableau flags a field — the design table above says what each sheet
   should show, and the mock-ups show the intended result.
   *Fallback if the workbook won't open cleanly:* Data → New Data Source
   → Text File, connect the four CSVs, and rebuild the five sheets from
   the design table (each is a simple drag-and-drop: dimension to
   Rows/Columns, measure opposite, sort descending where shown).
4. Add the Country filter (right-click Country → Show Filter, apply to
   all worksheets), Top-N parameter and segment action as described.
5. **Server → Tableau Public → Save to Tableau Public**, name it
   “UK Online Retail Sales Dashboard”, add a description with the UCI
   source link and key findings.
6. Copy the public URL from your Tableau Public profile and add it to
   your CV next to the GitHub portfolio link — employers can then filter
   the live dashboard themselves.
7. Optional but recommended: replace the mock-up images in
   `screenshots/` with real Tableau screenshots and update the status
   note at the top of this README.

## Limitations
- 2009–2011 data — demonstrates method and dashboard craft, not current trading.
- Aggregated extracts: line-level drill-down (single invoice/product-day)
  needs the full dataset connected instead.
- ~25% of transaction rows have no Customer ID, so RFM covers identified
  customers only; revenue ≠ profit (no cost data).
- Workbook not yet verified in Tableau (see status note) — publishing
  step includes the check.

## How to run the preparation
```bash
pip install pandas numpy matplotlib
python src/prepare_tableau_extract.py   # rebuilds data/*.csv + headline metrics
python src/make_dashboard_mockups.py    # rebuilds screenshots/*.png mock-ups
```
