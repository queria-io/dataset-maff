select * from {{ ref('stg_census_forestry_work') }}
order by census_year, area_code
