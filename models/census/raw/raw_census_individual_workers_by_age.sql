{# pipelines/census.py が SA4002 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA4002.parquet')
