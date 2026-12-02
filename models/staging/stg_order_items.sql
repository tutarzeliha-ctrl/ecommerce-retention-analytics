with source as (
    select * from {{ source('ecom_raw', 'raw_order_items') }}
),

renamed as (
    select
        cast(item_id as {{ dbt.type_string() }}) as item_id,
        cast(order_id as {{ dbt.type_string() }}) as order_id,
        cast(product_id as {{ dbt.type_string() }}) as product_id,
        cast(quantity as {{ dbt.type_int() }}) as quantity,
        cast(unit_price as {{ dbt.type_float() }}) as unit_price,
        cast(discount as {{ dbt.type_float() }}) as discount_rate,
        cast(quantity as {{ dbt.type_float() }})
            * cast(unit_price as {{ dbt.type_float() }})
            * (1 - cast(discount as {{ dbt.type_float() }})) as item_revenue
    from source
)

select * from renamed
