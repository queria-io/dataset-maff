select * from {{ ref('stg_census_community_meetings') }}
order by census_year, area_code
