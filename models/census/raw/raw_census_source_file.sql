{# 農林業センサスの農業集落別データの Excel の取得の記録。pipelines/census.py が data/maff/census/source_file.ndjson に書いたものをそのまま読む。 #}

select *
from read_json(
    'data/maff/census/source_file.ndjson',
    format = 'newline_delimited',
    columns = {
        table_code: 'VARCHAR',
        census_year: 'INTEGER',
        file: 'VARCHAR',
        page_url: 'VARCHAR',
        rows: 'BIGINT',
        url: 'VARCHAR',
        sha256: 'VARCHAR',
        bytes: 'BIGINT',
        media_type: 'VARCHAR',
        retrieved_at: 'VARCHAR',
        etag: 'VARCHAR',
        last_modified: 'VARCHAR'
    }
)
