select * from {{ ref('stg_census_farm_entities_by_organization') }}
order by census_year, area_code
