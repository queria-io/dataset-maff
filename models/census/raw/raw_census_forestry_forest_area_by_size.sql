{# pipelines/census.py が SA8004 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA8004.parquet')
