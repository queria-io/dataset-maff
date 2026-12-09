{# 筆ポリゴンに型を付け、列名を付け替える。農業集落コードの先頭 5 桁は市区町村コード。 #}

select
    polygon_uuid,
    cast(land_type as integer) as land_type,
    case land_type when 100 then '田' when 200 then '畑' end as land_type_name,
    key as agricultural_community_code,
    substr(key, 1, 5) as city_code,
    {{ local_government_code('substr(key, 1, 5)') }} as local_government_code,
    cast(issue_year as integer) as issue_year,
    point_lng as longitude,
    point_lat as latitude,
    st_geomfromwkb(geometry) as geometry,
    -- 行を読んだ都道府県（Parquet の名前）
    regexp_extract(filename, '([0-9]{2})\.parquet$', 1) as source_prefecture_code
from {{ ref('raw_field') }}
