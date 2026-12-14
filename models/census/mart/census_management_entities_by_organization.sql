select * from {{ ref('stg_census_management_entities_by_organization') }}
order by census_year, area_code
