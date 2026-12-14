select * from {{ ref('stg_census_community_conservation_with_partners') }}
order by census_year, area_code
