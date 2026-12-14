select * from {{ ref('stg_census_community_farming_associations') }}
order by census_year, area_code
