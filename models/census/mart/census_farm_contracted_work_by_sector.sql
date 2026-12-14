select * from {{ ref('stg_census_farm_contracted_work_by_sector') }}
order by census_year, area_code
