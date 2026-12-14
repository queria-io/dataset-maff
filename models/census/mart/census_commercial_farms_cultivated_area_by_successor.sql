select * from {{ ref('stg_census_commercial_farms_cultivated_area_by_successor') }}
order by census_year, area_code
