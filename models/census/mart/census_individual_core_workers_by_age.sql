select * from {{ ref('stg_census_individual_core_workers_by_age') }}
order by census_year, area_code
