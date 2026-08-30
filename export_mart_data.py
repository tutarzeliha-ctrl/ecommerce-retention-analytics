import os
import pandas as pd
import numpy as np
import requests

# You can configure your Slack Webhook URL here or via environment variables
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "YOUR_SLACK_WEBHOOK_URL_HERE")

def send_slack_notification(message, is_error=False):
    """Sends a notification to a Slack channel."""
    if "YOUR_SLACK" in SLACK_WEBHOOK_URL:
        return # Skip if webhook is not configured
    
    emoji = "🚨" if is_error else "✅"
    payload = {"text": f"{emoji} {message}"}
    try:
        requests.post(SLACK_WEBHOOK_URL, json=payload, timeout=5)
    except Exception as e:
        print(f"Failed to send Slack notification: {e}")

try:
    # Load Raw Data
    users_df = pd.read_csv("raw_users.csv")
    orders_df = pd.read_csv("raw_orders.csv")
    order_items_df = pd.read_csv("raw_order_items.csv")
    products_df = pd.read_csv("raw_products.csv")

    # ---------------------------------------------------------
    # STAGING LAYER SIMULATION (dbt Models)
    # ---------------------------------------------------------
    stg_users = users_df.copy()

    order_items_df["item_revenue"] = order_items_df["quantity"] * order_items_df["unit_price"] * (1 - order_items_df["discount"])
    completed_orders = orders_df[orders_df["status"] == "completed"]
    completed_items = order_items_df.merge(completed_orders, on="order_id")

    # ---------------------------------------------------------
    # MARTS LAYER SIMULATION (dim_customers.sql)
    # ---------------------------------------------------------
    user_metrics = completed_items.groupby("user_id").agg(
        total_orders=("order_id", "nunique"),
        lifetime_value_ltv=("item_revenue", "sum"),
        last_order_date=("order_date", "max"),
        first_order_date=("order_date", "min")
    ).reset_index()

    dim_customers = stg_users.merge(user_metrics, on="user_id", how="left")

    dim_customers["total_orders"] = dim_customers["total_orders"].fillna(0).astype(int)
    dim_customers["lifetime_value_ltv"] = dim_customers["lifetime_value_ltv"].fillna(0.0).round(2)

    dim_customers["last_order_date"] = pd.to_datetime(dim_customers["last_order_date"])
    max_date = pd.to_datetime("2026-07-01")

    dim_customers["recency_days"] = (max_date - dim_customers["last_order_date"]).dt.days
    dim_customers["recency_days"] = dim_customers["recency_days"].fillna(999).astype(int)

    dim_customers["is_churned"] = np.where(
        (dim_customers["recency_days"] > 180) | (dim_customers["total_orders"] == 0), 1, 0
    )

    dim_customers.to_csv("dim_customers_mart.csv", index=False)

    success_msg = (
        f"Data Mart successfully updated: 'dim_customers_mart.csv'\n"
        f"Total Customers Processed: {len(dim_customers)}\n"
        f"Churned Customers Rate: {dim_customers['is_churned'].mean() * 100:.1f}%"
    )
    print(f"✅ {success_msg}")
    
    # Send success notification
    send_slack_notification(success_msg, is_error=False)

except Exception as e:
    error_msg = f"Reverse ETL Pipeline Failed! Error: {str(e)}"
    print(f"❌ {error_msg}")
    # Send error notification
    send_slack_notification(error_msg, is_error=True)
    raise e