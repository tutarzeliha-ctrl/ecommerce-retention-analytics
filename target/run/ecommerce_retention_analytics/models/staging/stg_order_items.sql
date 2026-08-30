
  
  create view "ecom"."main"."stg_order_items__dbt_tmp" as (
    with source as (
    select * from "ecom"."ecom_raw"."raw_order_items"
),

renamed as (
    select
        cast(order_id as string) as order_id,
        cast(product_id as string) as product_id,
        1 as quantity,
        1.0 as unit_price,
        0.0 as discount_rate
    from source
)

select * from renamed
  );
