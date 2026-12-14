select * from {{ ref('stg_census_commercial_farms_by_full_part_time') }}
order by census_year, area_code
