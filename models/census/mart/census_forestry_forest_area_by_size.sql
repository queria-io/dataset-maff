select * from {{ ref('stg_census_forestry_forest_area_by_size') }}
order by census_year, area_code
