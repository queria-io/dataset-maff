select * from {{ ref('stg_census_management_entities') }}
order by census_year, area_code
