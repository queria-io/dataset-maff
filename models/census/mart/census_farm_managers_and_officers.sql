select * from {{ ref('stg_census_farm_managers_and_officers') }}
order by census_year, area_code
