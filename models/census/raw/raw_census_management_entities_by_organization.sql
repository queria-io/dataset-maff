{# pipelines/census.py が SA0002 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA0002.parquet')
