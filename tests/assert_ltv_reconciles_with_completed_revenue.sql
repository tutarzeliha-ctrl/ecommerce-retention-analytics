-- Fails if total LTV differs from completed-order revenue computed directly from
-- the raw source (not from the staging model), by more than 1 currency unit.
with ltv as (
    select sum(lifetime_value_ltv) as total_ltv from {{ ref('dim_customers') }}
),
revenue as (
    select sum(
        cast(i.quantity as {{ dbt.type_float() }})
        * cast(i.unit_price as {{ dbt.type_float() }})
        * (1 - cast(i.discount as {{ dbt.type_float() }}))
    ) as total_revenue
    from {{ source('ecom_raw', 'raw_order_items') }} i
    join {{ source('ecom_raw', 'raw_orders') }} o
        on cast(i.order_id as {{ dbt.type_string() }}) = cast(o.order_id as {{ dbt.type_string() }})
    where lower(o.status) = 'completed'
)
select total_ltv, total_revenue
from ltv cross join revenue
where abs(total_ltv - total_revenue) > 1
