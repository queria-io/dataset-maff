select * from {{ ref('stg_census_communities_by_cultivated_area') }}
order by census_year, area_code
