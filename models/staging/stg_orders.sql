with source as (
    select * from {{ source('ecom_raw', 'raw_orders') }}
),

renamed as (
    select
        cast(order_id as {{ dbt.type_string() }}) as order_id,
        cast(user_id as {{ dbt.type_string() }}) as user_id,
        cast(order_date as {{ dbt.type_timestamp() }}) as order_timestamp,
        lower(status) as order_status
    from source
)

select * from renamed
