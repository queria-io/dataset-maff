select * from {{ ref('stg_census_community_legal_designations') }}
order by census_year, area_code
