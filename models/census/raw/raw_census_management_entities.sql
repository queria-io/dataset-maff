{# pipelines/census.py が SA0001 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA0001.parquet')
