{# 取得の記録に型を付ける。 #}

select
    table_code,
    census_year,
    file,
    url as source_url,
    page_url,
    rows,
    sha256,
    bytes,
    media_type,
    cast(retrieved_at as timestamptz) as retrieved_at,
    etag,
    last_modified
from {{ ref('raw_census_source_file') }}
