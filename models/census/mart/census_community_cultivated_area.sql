select * from {{ ref('stg_census_community_cultivated_area') }}
order by census_year, area_code
