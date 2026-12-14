select * from {{ ref('stg_census_forest_households') }}
order by census_year, area_code
