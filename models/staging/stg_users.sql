with source as (
    select * from {{ source('ecom_raw', 'raw_users') }}
),

renamed as (
    select
        cast(user_id as {{ dbt.type_string() }}) as user_id,
        cast(signup_date as {{ dbt.type_timestamp() }}) as signup_timestamp,
        upper(country) as country_code,
        lower(acquisition_channel) as acquisition_channel,
        cast(age as {{ dbt.type_int() }}) as user_age
    from source
)

select * from renamed
