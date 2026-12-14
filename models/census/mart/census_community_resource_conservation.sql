select * from {{ ref('stg_census_community_resource_conservation') }}
order by census_year, area_code
