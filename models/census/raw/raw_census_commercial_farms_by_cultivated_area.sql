{# pipelines/census.py が SA3025 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA3025.parquet')
