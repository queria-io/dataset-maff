select * from {{ ref('stg_census_farm_machinery') }}
order by census_year, area_code
