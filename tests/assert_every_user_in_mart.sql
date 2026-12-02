-- Fails if the mart loses or duplicates users.
select 1
from (select count(*) as n from {{ ref('stg_users') }}) u
cross join (select count(*) as n from {{ ref('dim_customers') }}) d
where u.n != d.n
