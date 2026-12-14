select * from {{ ref('stg_census_commercial_farms_farming_population_by_age') }}
order by census_year, area_code
