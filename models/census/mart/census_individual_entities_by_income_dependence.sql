select * from {{ ref('stg_census_individual_entities_by_income_dependence') }}
order by census_year, area_code
