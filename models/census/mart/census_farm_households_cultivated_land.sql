select * from {{ ref('stg_census_farm_households_cultivated_land') }}
order by census_year, area_code
