select * from {{ ref('stg_census_organization_temporary_employees') }}
order by census_year, area_code
