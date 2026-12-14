select * from {{ ref('stg_census_farm_processed_exports') }}
order by census_year, area_code
