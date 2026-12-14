select * from {{ ref('stg_census_commercial_farms_by_cultivated_area') }}
order by census_year, area_code
