select * from {{ ref('stg_census_farm_data_use') }}
order by census_year, area_code
