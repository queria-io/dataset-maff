{# 農林業センサスの農業集落別の表（pipelines/census.py の Parquet）の、地域の列を整える。
   key の桁（都道府県 2・市区町村 3・旧市区町村 2・農業集落 3）のうち下の桁が 0 の行は集計の行。
   項目の列はそのまま後ろに並べる。 #}

{% macro census_area_columns(relation) -%}
select
    census_year,
    key as area_code,
    case
        when pref = '00' then '全国'
        when city = '000' then '都道府県'
        when kcity = '00' then '市区町村'
        when rcom = '000' then '旧市区町村'
        else '農業集落'
    end as area_level,
    nullif(pref, '00') as prefecture_code,
    case when city <> '000' then pref || city end as city_code,
    {{ local_government_code("case when city <> '000' then pref || city end") }} as local_government_code,
    case when rcom <> '000' then key end as agricultural_community_code,
    nullif(pref_name, '') as prefecture_name,
    nullif(city_name, '') as city_name,
    nullif(kcity_name, '') as old_municipality_name,
    nullif(rcom_name, '') as agricultural_community_name,
    has_suppressed_values,
    * exclude (census_year, key, pref, city, kcity, rcom, pref_name, city_name, kcity_name, rcom_name, has_suppressed_values)
from {{ relation }}
{%- endmacro %}
