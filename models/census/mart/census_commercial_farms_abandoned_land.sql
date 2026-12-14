select * from {{ ref('stg_census_commercial_farms_abandoned_land') }}
order by census_year, area_code
