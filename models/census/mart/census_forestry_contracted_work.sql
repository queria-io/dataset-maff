select * from {{ ref('stg_census_forestry_contracted_work') }}
order by census_year, area_code
