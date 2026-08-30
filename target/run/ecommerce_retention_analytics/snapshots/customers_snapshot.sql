
      
  
    
    

    create  table
      "ecom"."main_marts"."customers_snapshot"
  
    as (
      
    

    select *,
        md5(coalesce(cast(user_id as varchar ), '')
         || '|' || coalesce(cast(now()::timestamp as varchar ), '')
        ) as dbt_scd_id,
        now()::timestamp as dbt_updated_at,
        now()::timestamp as dbt_valid_from,
        
  
  coalesce(nullif(now()::timestamp, now()::timestamp), null)
  as dbt_valid_to
from (
        



select
    user_id,
    total_orders,
    lifetime_value_ltv,
    current_timestamp as updated_at
from "ecom"."main"."dim_customers"

    ) sbq



    );
  
  
  