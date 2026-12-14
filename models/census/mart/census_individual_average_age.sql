select * from {{ ref('stg_census_individual_average_age') }}
order by census_year, area_code
