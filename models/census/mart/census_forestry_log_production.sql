select * from {{ ref('stg_census_forestry_log_production') }}
order by census_year, area_code
