{# pipelines/census.py が SA7005 の Excel を全調査年つないで書いた Parquet。 #}

select * from read_parquet('data/maff/census/SA7005.parquet')
