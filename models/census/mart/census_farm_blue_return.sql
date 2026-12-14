select * from {{ ref('stg_census_farm_blue_return') }}
order by census_year, area_code
