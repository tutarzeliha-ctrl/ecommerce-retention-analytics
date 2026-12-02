# E-Commerce Retention & Churn Analytics (dbt)

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://ecommerce-retention-analytics-zibke7ep3sa9zr2v3rbpxi.streamlit.app/)

Personal portfolio project on synthetic e-commerce data. dbt models (staging → marts) build a customer mart with lifetime value, recency and a churn flag; RFM segmentation and a reverse-ETL export run on that mart, and a Streamlit dashboard reads it. Every number in the dashboard comes from the dbt mart.

## Architecture

```text
raw_*.csv  (generate_data.py: 1,000 users, 5,000 orders, 10,008 order items, 50 products; PII hashed)
     │
     ▼  dbt sources (DuckDB reads the CSVs; on BigQuery they are tables in the ecom_raw dataset)
stg_users · stg_orders · stg_order_items          (views, typed and renamed)
     │
     ▼
dim_customers                                       (table, one row per user)
     │
     ├──► customers_snapshot                        (dbt snapshot, check strategy)
     ├──► main.py              RFM segmentation  → assets/rfm_segmentation.png
     ├──► export_mart_data.py  reverse ETL export → CSV (+ optional Slack summary)
     └──► app.py               Streamlit dashboard (builds the mart with dbt if it is missing)
```

## Metric definitions

| Metric | Definition |
|---|---|
| Revenue | Σ quantity × unit_price × (1 − discount), completed orders only |
| Lifetime value | Revenue per user |
| Recency | Days from the last completed order to `as_of_date` (dbt var, default 2026-07-01) |
| Churned | No completed order, or recency above `churn_after_days` (dbt var, default 180) |
| Approaching churn | Not churned, recency 120–180 days |

The churn date is a fixed variable, so the same data always gives the same result.

## Results (dbt build on DuckDB, as of 2026-07-01)

| Measure | Value |
|---|---|
| Completed orders | 4,112 of 5,000 (82.2%) |
| Revenue, completed orders | €3,273,375 |
| Average order value | €796.05 |
| Churned customers | 432 of 1,000 (43.2%), incl. 15 with no completed order |
| RFM segments, 568 active customers | At Risk 209 · Champions 126 · Needs Attention 124 · Loyal Customers 109 |
| Approaching churn | 149 customers, lifetime value €543,570 |

## Tests

`dbt build` runs 4 models, 16 data tests and the snapshot (PASS=21), on every push in GitHub Actions.

- Keys: `unique` / `not_null` on users, orders, order items and the mart
- Integrity: every order belongs to a user, every item to an order; status in (completed, returned, cancelled)
- `assert_ltv_reconciles_with_completed_revenue`: total LTV must equal completed revenue computed **directly from the raw source**, not from the staging model
- `assert_churn_rule`: every `is_churned` flag follows the definition above
- `assert_every_user_in_mart`: the mart has exactly one row per user

Each new singular test was checked against a deliberate bug: the LTV test fails on the v1 staging logic (quantity 1, price 1, no discount), and the churn test fails when users with no orders are not flagged.

## Changes in v2

- **LTV fixed:** v1 staging hard-coded quantity 1, price 1.0 and discount 0, so "LTV" counted items. v2 uses the real values.
- **One source of truth:** v1 had a second, Pandas copy of the mart with a different churn rule. RFM, export and dashboard now read the dbt mart.
- **Dashboard numbers from data:** v1 assumed $125 per order and a fixed "$375 at risk". v2 reads revenue and risk from the mart; Slack payloads are labelled as a dry run.
- **Churn model removed:** the v1 label was defined from order count and recency, which were also model inputs (target leakage), so its score was not meaningful.
- **CI runs dbt:** v1 CI only printed a message. v2 runs `dbt build` and the two scripts.
- dbt artefacts (`target/`, `logs/`, `ecom.duckdb`) are no longer committed.

## BigQuery

The v1 models ran on BigQuery (`dbt run` 4/4, `dbt test` 6/6, per the v1 dbt log). v2 uses dbt cross-database macros and a `bigquery` target in `profiles.yml`, but v2 has been run on DuckDB only.

```bash
pip install dbt-bigquery
export BQ_PROJECT=<your-project> BQ_DATASET=ecom_analytics
dbt build --profiles-dir . --target bigquery   # raw tables expected in the ecom_raw dataset
```

## Run locally

```bash
git clone https://github.com/tutarzeliha-ctrl/ecommerce-retention-analytics.git
cd ecommerce-retention-analytics
pip install -r requirements.txt

dbt build --profiles-dir .     # DuckDB: ecom.duckdb
python main.py                 # RFM chart
python export_mart_data.py     # CSV exports; posts to Slack only if SLACK_WEBHOOK_URL is set
streamlit run app.py
```

## Known limits

- Synthetic data; RFM thresholds are quartiles, not tuned to a business.
- The Slack summary in `export_mart_data.py` has not been tested against a real webhook.
- The snapshot only records history when `dbt build` runs.
