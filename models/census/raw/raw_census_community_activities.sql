{# pipelines/census.py が SA7007 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA7007.parquet')
