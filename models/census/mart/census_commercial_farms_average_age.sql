select * from {{ ref('stg_census_commercial_farms_average_age') }}
order by census_year, area_code
