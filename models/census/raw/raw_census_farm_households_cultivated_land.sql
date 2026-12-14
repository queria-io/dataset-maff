{# pipelines/census.py が SA5200 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA5200.parquet')
