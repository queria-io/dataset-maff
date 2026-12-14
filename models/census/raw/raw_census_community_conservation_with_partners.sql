{# pipelines/census.py が SA7009 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA7009.parquet')
