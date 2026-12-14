import json, logging, os, traceback
logging.basicConfig(level=logging.INFO, format="%(message)s")
from pipelines import census
failed = []
for t in json.load(open("pipelines/census_tables.json")):
    os.environ["MAFF_CENSUS_TABLES"] = t["code"]
    try:
        census.download_census()
        print("OK", t["code"], flush=True)
    except Exception as e:
        failed.append(t["code"])
        print("FAIL", t["code"], repr(e), flush=True)
print("FAILED:", failed)
