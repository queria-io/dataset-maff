select * from {{ ref('stg_census_communities_by_total_area') }}
order by census_year, area_code
