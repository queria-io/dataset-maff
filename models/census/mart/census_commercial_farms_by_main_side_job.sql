select * from {{ ref('stg_census_commercial_farms_by_main_side_job') }}
order by census_year, area_code
