select * from {{ ref('stg_census_farm_livestock') }}
order by census_year, area_code
