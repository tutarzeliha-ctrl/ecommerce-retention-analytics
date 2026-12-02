-- One row per user. Metrics use completed orders only.
-- Churn is measured against a fixed date (var as_of_date) so results are reproducible.
{% set as_of = "cast('" ~ var('as_of_date') ~ "' as " ~ dbt.type_timestamp() ~ ")" %}

with users as (
    select * from {{ ref('stg_users') }}
),

completed_orders as (
    select * from {{ ref('stg_orders') }}
    where order_status = 'completed'
),

order_revenue as (
    select order_id, sum(item_revenue) as order_revenue
    from {{ ref('stg_order_items') }}
    group by 1
),

customer_orders as (
    select
        o.user_id,
        count(distinct o.order_id) as total_orders,
        min(o.order_timestamp) as first_order_at,
        max(o.order_timestamp) as most_recent_order_at,
        sum(coalesce(r.order_revenue, 0)) as lifetime_value_ltv
    from completed_orders o
    left join order_revenue r on o.order_id = r.order_id
    group by 1
),

final as (
    select
        u.user_id,
        u.country_code,
        u.acquisition_channel,
        u.user_age,
        coalesce(co.total_orders, 0) as total_orders,
        co.first_order_at,
        co.most_recent_order_at,
        round(coalesce(co.lifetime_value_ltv, 0), 2) as lifetime_value_ltv,
        {{ dbt.datediff('co.most_recent_order_at', as_of, 'day') }} as recency_days
    from users u
    left join customer_orders co on u.user_id = co.user_id
)

select
    *,
    case
        when total_orders = 0 then true
        when recency_days > {{ var('churn_after_days') }} then true
        else false
    end as is_churned
from final
