select * from {{ ref('stg_census_farm_organic') }}
order by census_year, area_code
