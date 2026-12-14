{# pipelines/census.py が SA3135 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA3135.parquet')
