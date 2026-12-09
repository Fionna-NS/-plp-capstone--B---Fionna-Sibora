# PesaPap Growth Analytics (Track B: Fintech and Mobile Money)

An end-to-end analytics project for a fictional mobile-money app, PesaPap: from business question to cleaned data, SQL, statistics, dashboard and recommendations.

## Business problem

**Stakeholder:** Head of Growth, PesaPap.
**Decision:** where to spend next quarter's acquisition budget, and which users to target with a retention campaign.

**Analytical questions**
1. Which acquisition channels bring the highest-value users?
2. How does retention change across monthly signup cohorts?
3. Which counties and products drive the most activity?
4. Which RFM segments are most valuable, and which are at risk?
5. Did experiment variant B change conversion compared with A?

**Success criteria:** channels ranked by value per user; a cohort retention table locating the drop-off; the experiment tested with a p-value and interval; at least three recommendations, each with a number.

## Key findings

- **Referral users are worth the most:** KES 7,229 per user versus KES 3,723 for Social (94% more), and 46% of Referral users are Champions against 11% for Social.
- **25% of active users (730 Champions) generate 44% of transaction value.** 970 users are At risk, with KES 4.35M of past spend.
- **Retention drops after month 1:** about 74% of each cohort transacts in month 1, about 43% in month 2 and 10 to 13% by month 4, with the same curve in every cohort.
- **Variant B converts 13.3% versus 10.9% for A** (z-test p = 0.046), but the 95% interval for the lift runs from about 0 to 4.7 points: promising, not proven.
- **Headline numbers (clean data):** 11,543 transactions, KES 15.4M total value, 2,910 active users, KES 5,120 per signed-up user.

**Recommendations:** shift budget toward Referral (pilot a referral bonus); win back the 970 At risk users with a control group; time engagement nudges for weeks 4 to 8; extend the experiment before rolling out B.

*All data is synthetic, so findings illustrate the method and are not evidence about real customers. See `reports/executive_summary` for limitations.*

## Tools

Python (pandas, NumPy, matplotlib, seaborn, statsmodels), SQLite, Jupyter notebooks, Looker Studio, Excel (openpyxl).

## Repository structure

```
README.md
requirements.txt
pesapap.db                    SQLite database built by 01_cleaning.ipynb
data/
  README.md                   source, licence, grain, ethics and privacy statement
  generate_data.py            seeded generator for the three CSVs
  users.csv  transactions.csv  experiment.csv
src/
  cleaning.py                 clean_data(): returns clean tables and a cleaning log
notebooks/
  01_cleaning.ipynb           six-dimension audit, cleaning log, load into SQLite
  02_eda.ipynb                univariate, bivariate, segmentation (RFM), cohort retention
  03_analysis.ipynb           SQL via pd.read_sql, KPI scorecard, z-test
sql/
  queries.sql                 six commented queries (JOIN, HAVING, window functions)
reports/
  executive_summary.pdf
  dashboard.png  (and visual_report.pdf)
  slides.pdf
  stakeholder_summary.xlsx    filterable summary table
```

## How to run

```bash
git clone https://github.com/Fionna-NS/-plp-capstone--B---Fionna-Sibora.git
cd plp-capstone--B---Fionna-Sibora.
pip install -r requirements.txt

# optional: regenerate the data (identical output every time, seed 77)
cd data && python generate_data.py && cd ..

# run the notebooks in order from the notebooks/ folder
jupyter notebook
#   01_cleaning.ipynb  (creates pesapap.db)
#   02_eda.ipynb
#   03_analysis.ipynb
```

Run the notebooks in order: `01_cleaning.ipynb` creates `pesapap.db`, which the other two read.

## Dashboard

Live Looker Studio dashboard: **<https://datastudio.google.com/reporting/0f802c51-7fd8-4f68-b669-448db718f915>**
A screenshot is saved at `reports/dashboard.png`.

## Author

**Fionna Nchagwa Sibora**
1MILLION DEV COHORTS, PLP Data Analysis capstone
GitHub: <https://github.com/Fionna-NS> | LinkedIn: <www.linkedin.com/in/fionna-sibora-413612430> | Email: <fionnans24@gmail.com>
