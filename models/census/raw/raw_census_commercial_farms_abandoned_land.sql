{# pipelines/census.py が SA3043 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA3043.parquet')
