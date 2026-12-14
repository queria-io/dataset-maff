{# pipelines/census.py が SA4006 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA4006.parquet')
