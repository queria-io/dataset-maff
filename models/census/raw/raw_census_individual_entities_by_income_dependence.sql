{# pipelines/census.py が SA4001 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA4001.parquet')
