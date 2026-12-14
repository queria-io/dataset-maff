select * from {{ ref('stg_census_individual_temporary_employees') }}
order by census_year, area_code
