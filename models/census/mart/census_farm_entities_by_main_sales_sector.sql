select * from {{ ref('stg_census_farm_entities_by_main_sales_sector') }}
order by census_year, area_code
