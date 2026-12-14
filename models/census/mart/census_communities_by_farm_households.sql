select * from {{ ref('stg_census_communities_by_farm_households') }}
order by census_year, area_code
