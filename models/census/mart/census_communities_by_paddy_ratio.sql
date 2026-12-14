select * from {{ ref('stg_census_communities_by_paddy_ratio') }}
order by census_year, area_code
