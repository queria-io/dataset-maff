{# pipelines/census.py が SA3114 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA3114.parquet')
