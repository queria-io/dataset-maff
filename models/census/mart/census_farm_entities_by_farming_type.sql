select * from {{ ref('stg_census_farm_entities_by_farming_type') }}
order by census_year, area_code
