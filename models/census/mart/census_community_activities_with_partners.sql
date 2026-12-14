select * from {{ ref('stg_census_community_activities_with_partners') }}
order by census_year, area_code
