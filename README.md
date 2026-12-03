# Telecom Customer Churn Analysis (SQL + Python)

**Question:** Which customers are leaving, how much revenue does that cost, and where should a retention team focus first?

Analysis of 7,043 customers of a fictional telecom company (IBM's public Telco customer churn sample dataset), using Python for cleaning and SQL (SQLite) for analysis.

![Dashboard](dashboard/dashboard.png)

## Summary for non-technical readers

About 1 in 4 customers (26.5%) left, taking **$139K of monthly revenue (31% of the total)** with them. The losses are concentrated: **month-to-month customers on fiber internet account for 72% of the lost revenue** and churn at 55%. Customers on one- or two-year contracts rarely leave (11% and 3%). Retention effort should go to first-year, month-to-month fiber customers, especially those who pay by electronic check and have no support add-ons.

## Key findings

| Finding | Evidence |
|---|---|
| Contract type is the strongest signal | Churn: month-to-month 42.7%, one year 11.3%, two year 2.8%. Month-to-month customers are 55% of the base but 89% of churners |
| The first year is the danger zone | Customers with 12 months or less of tenure churn at 47.4% and make up 55.5% of all churners; customers past 4 years churn at 9.5% |
| One segment drives most of the loss | Month-to-month + fiber optic: 2,128 customers, 54.6% churn, $100K of the $139K monthly revenue lost |
| Payment method matters beyond contract | Electronic-check customers churn at 45.3%, versus 15-19% for the other methods. Within month-to-month contracts only, electronic check is 53.7% versus 32.6% for the rest |
| Support add-ons go with lower churn | Internet customers with neither online security nor tech support churn at 49.0%, with one at 21.8% and with both at 9.0% |
| Highest-risk profile | Month-to-month, fiber, electronic check, first year: 631 customers, 71.2% churn |

## Recommendations

1. **Offer first-year month-to-month fiber customers a move to a 12-month contract** in exchange for a discount or free add-on. This group is the largest source of lost revenue.
2. **Encourage automatic payment** (bank transfer or card) with a small bill credit, since electronic-check customers churn about three times as often as the others.
3. **Bundle online security and tech support free for the first few months** for new internet customers, and track whether churn falls.
4. **Run it as a test.** Offer 1-3 to a random half of the target group, then compare churn after 3 to 6 months, so the effect is measured and not assumed.

**Size of the prize (scenario, not a forecast):** month-to-month customers pay an average of about $66 a month. If churn in this group fell by 5, 10 or 15 percentage points, roughly 194, 388 or 581 customers would stay, protecting about **$154K, $309K or $463K of revenue per year** (query 9). The reduction targets are assumptions, and the real effect would come from the test in step 4.

## Data cleaning (`clean_and_load.py` prints this log when run)

The dataset is fairly tidy, but needed these fixes:

- **TotalCharges stored as text:** 11 rows were blank. All are customers with a tenure of 0 (signed up, not yet billed). I set them to 0, flagged them with `new_customer_flag`, and converted the column to numbers.
- **Redundant categories:** "No internet service" and "No phone service" repeated what other columns already say. I merged them into "No" so that yes/no columns compare cleanly.
- **Consistency check:** TotalCharges differs from tenure x MonthlyCharges by more than $100 on 873 rows (12.4%). I kept the billed amounts, since plans and prices change over time, and did not use TotalCharges in the analysis.
- **Labels and types:** SeniorCitizen recoded from 0/1 to No/Yes, a numeric `churned` flag and a `tenure_band` column added, and column names made consistent.
- No duplicate customers were found.

## Limits of this analysis

- **Association, not cause.** Contract type, payment method, fiber and tenure overlap with each other. For example, customers who choose month-to-month may be the ones most likely to leave anyway, and customers who buy support add-ons may already be more committed. The recommendations are therefore tests to run, not proven fixes.
- **Small groups.** Month-to-month fiber customers with both add-ons number only 82, so rates for narrow segments (such as the 71.2% above) should be read as indicative.
- **Snapshot data.** There is one row per customer, with no dates, so the analysis can't show how churn changes over time. For churned customers, monthly charges are their last monthly charge.
- Fictional company data, used to show method.

## Repo contents

| File | Purpose |
|---|---|
| `clean_and_load.py` | Cleaning with a printed log, then loading into SQLite |
| `sql/queries.sql` | 9 queries: KPIs, churn by contract, tenure, payment and add-ons, a Pareto of lost revenue with window functions (`SUM() OVER`, running share), a high-risk segment, and the scenario table |
| `make_dashboard.py` | Runs the SQL and draws the dashboard |
| `dashboard/dashboard.png` | Output dashboard |

## How to run

1. Download `Telco-Customer-Churn.csv` from [IBM/telco-customer-churn-on-icp4d](https://github.com/IBM/telco-customer-churn-on-icp4d/tree/master/data) and save it in a `data/` folder. The data is not included in this repo.
2. `pip install -r requirements.txt`
3. `python clean_and_load.py`
4. `python make_dashboard.py`
5. Run the queries in `sql/queries.sql` against `data/telco.db` (SQLite 3.25+).
