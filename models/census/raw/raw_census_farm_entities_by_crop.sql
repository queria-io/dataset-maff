{# pipelines/census.py が SA1065 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA1065.parquet')
