"""Reverse ETL step: export the dbt mart and the customers approaching churn to CSV.

If SLACK_WEBHOOK_URL is set, a one-line summary is posted to Slack (not tested
against a real webhook). Without it, nothing is sent.
"""
import os

import requests

from mart import approaching_churn, load_customers

customers = load_customers()
at_risk = approaching_churn(customers)

customers.to_csv("dim_customers_mart.csv", index=False)
at_risk.to_csv("customers_approaching_churn.csv", index=False)

summary = (
    f"{len(customers)} customers exported; churn rate {customers['is_churned'].mean():.1%}; "
    f"{len(at_risk)} active customers approaching the churn threshold."
)
print(summary)

url = os.getenv("SLACK_WEBHOOK_URL")
if url:
    requests.post(url, json={"text": summary}, timeout=5).raise_for_status()
    print("Summary posted to Slack.")
else:
    print("SLACK_WEBHOOK_URL not set: nothing sent.")
