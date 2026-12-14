select * from {{ ref('stg_census_farm_entities_by_rice_area') }}
order by census_year, area_code
