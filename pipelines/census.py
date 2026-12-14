"""農林業センサスの農業集落別データ（2025 年の農業集落の区域に組み替えた 2005〜2025 年）を、表ごとの Parquet にする。

「地域の農業を見て・知って・活かすDB」の農業集落別データのページ（調査年ごと）にある Excel
（SA<表番号>_<調査年>_2025_<分割>.xlsx）を取る。1 ファイル 10〜25MB・約 16 万行で、
大きい表は北海道〜三重県（_01）と滋賀県〜沖縄県（_02）に分かれている。
表ごとに全調査年・全分割の行をつなぎ、型を付けて 1 つの Parquet にする。Excel は読んだら消す。

表と項目（列名・型）は pipelines/census_tables.json（scripts/gen_census.py が仕様の Excel から作る）。
Excel の列が仕様と合わないときは止める。

- 「-」は 0、「x」（秘匿）と「…」（その年に無い項目）と「@」（地域の範囲が変わって値が分からない）は NULL。秘匿のセルがある行は has_suppressed_values
- 表を絞るときは MAFF_CENSUS_TABLES（SA0001 のような表番号のカンマ区切り）、
  調査年を絞るときは MAFF_CENSUS_YEARS。絞って外した表は、列だけの空の Parquet を書く

出力: data/maff/census/<表番号>.parquet、data/maff/census/source_file.ndjson
"""

import json
import logging
import os
import re
import time
import unicodedata
from pathlib import Path
from urllib.parse import urljoin

import duckdb
from python_calamine import CalamineWorkbook

from shared.fetch import fetch, fetch_file, replacing, write_atomic

logger = logging.getLogger("pipelines")

USER_AGENT = "queria-dataset-maff (+https://queria.io/)"
YEARS = (2005, 2010, 2015, 2020, 2025)
PAGE_URL = "https://www.maff.go.jp/j/tokei/census/shuraku_data/2025/sa/{year}/sa_{year}.html"
FILE = re.compile(r'href="([^"]*?(SA\d{4})_(\d{4})_2025_(\d{2})\.xlsx)"')
TABLES = Path(__file__).with_name("census_tables.json")
OUT = Path("data/maff/census")
WORK = Path("data/maff/work/census")
SOURCE_FILES = OUT / "source_file.ndjson"

# key から rcom_name までは文字列、データ年次は調査年。桁はゼロ埋めで揃える
KEY_COLUMNS = ["key", "pref", "city", "kcity", "rcom", "pref_name", "city_name", "kcity_name", "rcom_name"]
CODE_WIDTHS = {"key": 10, "pref": 2, "city": 3, "kcity": 2, "rcom": 3}
SUPPRESSED = {"x", "X", "ｘ", "Ｘ"}
NOT_APPLICABLE = {"", "…", "...", "‥", "@", "＠"}
NULL = "\\N"


def selected(values, variable: str) -> list:
    wanted = os.environ.get(variable)
    return [v for v in values if not wanted or str(v) in wanted.split(",")]


def list_files(year: int) -> dict[str, list[str]]:
    """調査年のページから、表番号 → Excel の URL（分割の番号順）を返す。"""
    page = PAGE_URL.format(year=year)
    found = sorted({(m[2], m[4], urljoin(page, m[1])) for m in FILE.finditer(fetch(page, user_agent=USER_AGENT).decode("utf-8")) if int(m[3]) == year})
    files: dict[str, list[str]] = {}
    for code, _, url in found:
        files.setdefault(code, []).append(url)
    return files


def code_text(column: str, value) -> str:
    if isinstance(value, float):
        value = str(int(value))
    text = str(value).strip()
    return text.zfill(CODE_WIDTHS[column]) if column in CODE_WIDTHS else text


def cell(value, kind: str) -> tuple[str, bool]:
    """セルを TSV の値にする。2 つ目は秘匿のセルか。"""
    if isinstance(value, str):
        text = value.strip()
        if text in SUPPRESSED:
            return NULL, True
        if text in NOT_APPLICABLE:
            return NULL, False
        if kind == "VARCHAR":
            return re.sub(r"[\t\r\n\\]", " ", text), False
        if text in ("-", "－", "―"):
            return "0", False
        value = float(text.replace(",", ""))
    if kind == "VARCHAR":
        return code_text("", value), False
    if kind == "BIGINT":
        if not float(value).is_integer():
            raise ValueError(f"整数の項目に小数がある: {value}")
        return str(int(value)), False
    return repr(float(value)), False


def name_key(value) -> str:
    """項目名の比べ方: NFKC で揃え、空白を除き、波ダッシュの違い（～ 〜 ~）を無くす。"""
    return re.sub(r"[〜~]", "～", re.sub(r"\s", "", unicodedata.normalize("NFKC", str(value or ""))))


def item_positions(header: list, items: list[dict], name: str) -> list[int]:
    """仕様の項目ごとに、Excel の何列目かを返す（Excel に無い項目は -1）。

    1. 名前で探す。同じ名前の項目（地域資源の「農地」が都市住民と ＮＰＯ・学校・企業の 2 回出るなど）は、
       仕様の順に、まだ使っていない列を前から当てる。古い年の表は列が少なく、並びも違うことがある
    2. 名前で当たらない列が残り、列の数が仕様の項目数と同じで、名前の違う列が少なければ、並びで当てる。
       仕様（format_sa.xlsx）と Excel で項目名の書き方が違うことがあるため（「農業組合法人」と
       「農事組合法人」、「100.0～150.0」と「100～150」、「推進」と「促進」など）
    3. どちらでも当たらなければ止める
    """
    keys = [str(h).strip() for h in header[: len(KEY_COLUMNS) + 1]]
    if keys != [*KEY_COLUMNS, "データ年次"]:
        raise RuntimeError(f"{name}: 先頭の列が仕様と違う: {keys}")
    raw = list(header[len(keys):])
    while raw and name_key(raw[-1]) == "":
        raw.pop()
    columns = [name_key(h) for h in raw]
    sources = [name_key(i["source_name"]) for i in items]
    positions, used = [], set()
    for source in sources:
        found = next((n for n, c in enumerate(columns) if c == source and n not in used), None)
        if found is not None:
            used.add(found)
        positions.append(-1 if found is None else len(keys) + found)
    unmatched = [n for n, c in enumerate(columns) if c and n not in used]
    if not unmatched:
        return positions
    differ = [(raw[n], items[n]["source_name"]) for n in range(len(columns)) if columns[n] != sources[n]] if len(columns) == len(items) else None
    if differ is not None and len(differ) <= max(3, len(items) // 5):
        logger.warning("  %s: 項目名が仕様と違う列を並びで当てた（Excel, 仕様）: %s", name, differ)
        return [len(keys) + n for n in range(len(items))]
    raise RuntimeError(f"{name}: 仕様に当たらない列: {[raw[n] for n in unmatched]}（Excel の列: {raw}）")


def append_rows(xlsx: Path, year: int, items: list[dict], out, seen: set[str]) -> int:
    sheet = CalamineWorkbook.from_path(str(xlsx)).get_sheet_by_index(0)
    rows = iter(sheet.iter_rows())
    positions = item_positions(next(rows), items, xlsx.name)
    count = 0
    for row in rows:
        if not row or row[0] in ("", None):
            continue
        keys = [code_text(c, v) for c, v in zip(KEY_COLUMNS, row)]
        if int(float(row[len(KEY_COLUMNS)])) != year:
            raise RuntimeError(f"{xlsx.name}: データ年次が {year} でない行: {row[:10]}")
        if keys[0] in seen:
            raise RuntimeError(f"{xlsx.name}: key が重複: {keys[0]}")
        seen.add(keys[0])
        values = [cell(row[p], i["type"]) if p >= 0 and p < len(row) else (NULL, False) for p, i in zip(positions, items)]
        suppressed = any(s for _, s in values)
        fields = [str(year), *(re.sub(r"[\t\r\n\\]", " ", k) for k in keys), str(suppressed).lower(), *(v for v, _ in values)]
        out.write("\t".join(fields) + "\n")
        count += 1
    return count


def quote(text: str) -> str:
    return text.replace("'", "''")


def write_parquet(tsv: Path, items: list[dict], path: Path) -> int:
    columns = {"census_year": "INTEGER", **{c: "VARCHAR" for c in KEY_COLUMNS}, "has_suppressed_values": "BOOLEAN"}
    columns |= {i["name"]: i["type"] for i in items}
    spec = ", ".join(f"'{quote(name)}': '{kind}'" for name, kind in columns.items())
    source = f"read_csv('{tsv.as_posix()}', delim = '\\t', header = false, quote = '', escape = '', nullstr = '\\N', columns = {{{spec}}})"
    if tsv.stat().st_size == 0:
        # 絞って外した表と、どの調査年にも無い表は、列だけの空の Parquet にする
        nulls = ", ".join(f'NULL::{kind} AS "{name}"' for name, kind in columns.items())
        source = f"(SELECT {nulls} LIMIT 0)"
    con = duckdb.connect()
    with replacing(path) as partial:
        con.execute(f"COPY (SELECT * FROM {source} ORDER BY census_year, key) TO '{partial.as_posix()}' (FORMAT parquet, COMPRESSION zstd)")
    return con.execute(f"SELECT count(*) FROM '{path.as_posix()}'").fetchone()[0]


# 読まない表と年。列が仕様のどの項目か決められないもの
SKIPPED = {
    ("SA7001", 2005): "2005 年の表は交通手段（徒歩・自動車・公共交通機関）の区別が無く、仕様のどの列か決められない",
    ("SA7001", 2010): "2010 年の表は交通手段（徒歩・自動車・公共交通機関）の区別が無く、仕様のどの列か決められない",
}


def build_table(table: dict, files: dict[int, list[str]], records: list[dict]) -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    tsv = WORK / f"{table['code']}.tsv"
    with tsv.open("w") as out:
        for year, urls in sorted(files.items()):
            if (table["code"], year) in SKIPPED:
                logger.info("  %s %d 年は読まない: %s", table["code"], year, SKIPPED[(table["code"], year)])
                continue
            seen: set[str] = set()
            for url in urls:
                xlsx = WORK / url.rsplit("/", 1)[1]
                record = fetch_file(url, xlsx, user_agent=USER_AGENT)
                rows = append_rows(xlsx, year, table["items"], out, seen)
                xlsx.unlink()
                records.append({"table_code": table["code"], "census_year": year, "file": xlsx.name, "page_url": PAGE_URL.format(year=year), "rows": rows, **record})
                logger.info("  %s: %d 行", xlsx.name, rows)
                time.sleep(1)
    rows = write_parquet(tsv, table["items"], OUT / f"{table['code']}.parquet")
    tsv.unlink()
    logger.info("  %s %s: %d 行（%s 年）", table["code"], table["title_ja"], rows, ",".join(map(str, sorted(files))))


def download_census() -> None:
    tables = json.loads(TABLES.read_text())
    years = selected(YEARS, "MAFF_CENSUS_YEARS")
    pages = {year: list_files(year) for year in years}
    unknown = {code for files in pages.values() for code in files} - {t["code"] for t in tables}
    if unknown:
        raise RuntimeError(f"仕様に無い表がページにある（scripts/gen_census.py を回す）: {sorted(unknown)}")
    if not pages.get(2025) and 2025 in years:
        raise RuntimeError("2025 年のページに Excel が無い")
    OUT.mkdir(parents=True, exist_ok=True)
    records: list[dict] = []
    wanted = set(selected([t["code"] for t in tables], "MAFF_CENSUS_TABLES"))
    for table in tables:
        files = {year: pages[year][table["code"]] for year in years if table["code"] in pages[year]}
        build_table(table, files if table["code"] in wanted else {}, records)
    write_atomic(SOURCE_FILES, "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records))
