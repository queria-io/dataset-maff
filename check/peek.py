from pathlib import Path
from python_calamine import CalamineWorkbook
from pipelines import census
for year in census.YEARS:
    urls = census.list_files(year).get("SA7001", [])
    print("YEAR", year, [u.rsplit("/", 1)[1] for u in urls], flush=True)
    for u in urls:
        p = Path("/tmp") / u.rsplit("/", 1)[1]
        census.fetch_file(u, p, user_agent=census.USER_AGENT)
        wb = CalamineWorkbook.from_path(str(p))
        print(" ", p.name, "sheets:", wb.sheet_names)
        for name in wb.sheet_names:
            rows = wb.get_sheet_by_name(name).to_python()
            print("   ", name, "rows:", len(rows))
            for r in rows[:3]:
                print("     ", r[:24])
