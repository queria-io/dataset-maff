select * from {{ ref('stg_census_farm_exports') }}
order by census_year, area_code
