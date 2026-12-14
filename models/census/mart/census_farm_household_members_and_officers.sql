select * from {{ ref('stg_census_farm_household_members_and_officers') }}
order by census_year, area_code
