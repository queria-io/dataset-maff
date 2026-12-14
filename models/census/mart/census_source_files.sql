{# 農林業センサスの農業集落別データの元の Excel。1 行が 1 ファイル。 #}

select *
from {{ ref('stg_census_source_file') }}
order by table_code, census_year, file
