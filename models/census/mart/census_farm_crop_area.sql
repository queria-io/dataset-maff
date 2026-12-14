select * from {{ ref('stg_census_farm_crop_area') }}
order by census_year, area_code
