select * from {{ ref('stg_census_farm_households') }}
order by census_year, area_code
