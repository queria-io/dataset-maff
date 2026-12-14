select * from {{ ref('stg_census_forestry_entities_by_forest_area') }}
order by census_year, area_code
