select * from {{ ref('stg_census_farm_cultivated_area_by_size') }}
order by census_year, area_code
