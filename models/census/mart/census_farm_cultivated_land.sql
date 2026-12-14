select * from {{ ref('stg_census_farm_cultivated_land') }}
order by census_year, area_code
