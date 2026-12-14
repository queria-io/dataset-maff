{# pipelines/census.py が SA3137 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA3137.parquet')
