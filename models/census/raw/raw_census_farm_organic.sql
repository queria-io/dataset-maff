{# pipelines/census.py が SA1112 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA1112.parquet')
