{% snapshot customers_snapshot %}

{{
    config(
        unique_key='user_id',
        strategy='check',
        check_cols=['total_orders', 'lifetime_value_ltv'],
    )
}}

select
    user_id,
    total_orders,
    lifetime_value_ltv,
    current_timestamp as updated_at
from {{ ref('dim_customers') }}

{% endsnapshot %}