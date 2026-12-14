select * from {{ ref('stg_census_farm_rented_in_land') }}
order by census_year, area_code
