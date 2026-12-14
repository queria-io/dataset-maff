select * from {{ ref('stg_census_community_activities') }}
order by census_year, area_code
