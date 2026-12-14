select * from {{ ref('stg_census_forestry_entities_by_log_production') }}
order by census_year, area_code
