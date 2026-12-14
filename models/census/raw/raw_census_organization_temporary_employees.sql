{# pipelines/census.py が SA6003 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA6003.parquet')
