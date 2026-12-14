select * from {{ ref('stg_census_forest_households_by_forest_area') }}
order by census_year, area_code
