select * from {{ ref('stg_census_organization_regular_employees') }}
order by census_year, area_code
