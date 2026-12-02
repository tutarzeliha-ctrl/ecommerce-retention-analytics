-- Fails for any user whose is_churned flag does not follow the documented rule.
select user_id, total_orders, recency_days, is_churned
from {{ ref('dim_customers') }}
where is_churned != (
    total_orders = 0 or recency_days > {{ var('churn_after_days') }}
)
