{# pipelines/census.py が SA5194 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA5194.parquet')
