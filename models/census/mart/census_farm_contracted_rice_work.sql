select * from {{ ref('stg_census_farm_contracted_rice_work') }}
order by census_year, area_code
