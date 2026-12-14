select * from {{ ref('stg_census_community_time_to_did') }}
order by census_year, area_code
