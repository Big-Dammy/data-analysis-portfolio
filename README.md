# Data Analysis Portfolio

**Damilola Eniolorunda** — MSc Data Science (University of Sunderland)

**Skills:** Python (pandas, NumPy, matplotlib) · SQL · Power BI · Tableau · Excel

Five end-to-end data analysis projects. Each project folder is self-contained: a detailed report (question, methods, findings, limitations), runnable Python code in `src/`, the dataset (or a sample plus a link to the full source) in `data/`, and generated charts and summary tables in `outputs/`. Every dataset includes its source link so employers can verify the data and reproduce the results.

## Projects

### 1. [UK Online Retail Sales Analysis](01-uk-retail-sales/README.md)
Two years of transactions from a UK-based online retailer: revenue trends, top products and countries, returns, and RFM customer segmentation.

### 2. [Public Health Analysis: Heart Disease Risk Factors](02-public-health-heart-disease/README.md)
Cleveland heart-disease cohort (UCI): prevalence by age, sex and chest-pain type, exercise-test signals, and a logistic-regression risk model (AUC 0.87) with screening implications.

### 3. [Bank Marketing Campaign Analysis](03-bank-marketing-campaign/README.md)
41,188 phone-marketing contacts (UCI Bank Marketing): what drives term-deposit conversion — previous campaign outcome, contact type, age, timing and campaign fatigue — plus targeting recommendations.

### 4. [Air Quality Analysis: Pollution Patterns and Low-Cost Sensors](04-air-quality/README.md)
A year of hourly air-quality data (UCI): rush-hour and winter pollution peaks, missing-data handling, and how well low-cost sensors track reference analysers.

### 5. [Tableau Dashboard: UK Online Retail Sales](05-tableau-retail-dashboard/README.md)
Interactive Tableau version of Project 01: Tableau-ready extracts, a workbook (revenue trend, top products, revenue by country, RFM segments), dashboard design mock-ups, and a Tableau Public publishing guide.

## How to run any project
```bash
pip install pandas numpy matplotlib
cd <project-folder>
python src/analysis.py
```
Charts and summary CSVs are regenerated in that project's `outputs/` folder.

## Contact
- Email: damilola.eniolorunda@gmail.com
- GitHub: [github.com/Big-Dammy](https://github.com/Big-Dammy)
- Sunderland, UK
