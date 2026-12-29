"""農林業センサスの農業集落別データの表を、仕様（format_sa.xlsx）から作る。

pipelines/census_tables.json と、表ごとの dbt モデル（raw・stg・mart）と説明（*.fdl.yml）を書き直す。
原典の仕様が変わったら、format_sa.xlsx を取り直してこのスクリプトを回す。

使い方: uv run --with python-calamine python scripts/gen_census.py <format_sa.xlsx>
"""

import json
import re
import sys
from pathlib import Path

from python_calamine import CalamineWorkbook

ROOT = Path(__file__).resolve().parent.parent
NAMES = ROOT / "scripts" / "census_names.tsv"
TABLES = ROOT / "pipelines" / "census_tables.json"
MODELS = ROOT / "models" / "census"
COUNT_UNITS = {"経営体", "人", "集落", "戸", "人日", "頭", "台", "羽", "回"}
KEYS = 10  # key … データ年次 までは表に共通の列

AREA_COLUMNS = """\
  - name: census_year
    title: 調査年
    description: 農林業センサスの年（2005・2010・2015・2020・2025）
    dimension: categorical
  - name: area_code
    title: 地域コード
    description: 原典の key（10 桁）。都道府県 2 桁・市区町村 3 桁・旧市区町村 2 桁・農業集落 3 桁で、集計の行は下の桁が 0
  - name: area_level
    title: 地域の単位
    description: 全国 / 都道府県 / 市区町村 / 旧市区町村 / 農業集落
    dimension: categorical
  - name: prefecture_code
    title: 都道府県コード
    entity: prefecture
  - name: city_code
    title: 市区町村コード（5 桁）
    description: 検査数字なし。全国と都道府県の行は NULL
    entity: city
  - name: local_government_code
    title: 全国地方公共団体コード
    description: city_code に検査数字を付けた 6 桁
    entity: city
  - name: agricultural_community_code
    title: 農業集落コード
    description: 10 桁。農業集落の行だけに入る。farmland.fields の agricultural_community_code と結合できる
  - name: prefecture_name
    title: 都道府県名
  - name: city_name
    title: 市区町村名
  - name: old_municipality_name
    title: 旧市区町村名
    description: 1950 年 2 月 1 日時点の市区町村
  - name: agricultural_community_name
    title: 農業集落名
  - name: has_suppressed_values
    title: 秘匿の値がある
    description: 原典で「x」（秘匿）のセルがある行は true。秘匿のセルは NULL
"""


def column_type(name: str, kind: str, unit: str) -> str:
    if kind == "文字列":
        return "VARCHAR"
    # 数える単位（経営体・人・戸など）だけ整数にする。平均年齢と面積（a・ha）・体積は小数があり得る
    # （2005 年の SA1066 の作付面積 a に小数がある）
    return "BIGINT" if unit in COUNT_UNITS else "DOUBLE"


def qualify(items: list[dict]) -> list[dict]:
    """同じ名前の項目がある表（地域調査の連携の表）は、その項目に「いずれかの…」の見出しの相手を付ける。

    原典の列名は source_name に残す。
    """
    names = [i["name"] for i in items]
    if len(set(names)) == len(names):
        return [{**i, "source_name": i["name"]} for i in items]
    partner, out = None, []
    for i in items:
        if i["name"].startswith("いずれかの"):
            partner = "都市住民" if "都市住民" in i["name"] else "ＮＰＯ・学校・企業"
        if names.count(i["name"]) == 1:
            out.append({**i, "source_name": i["name"]})
        else:
            out.append({**i, "name": f"{partner}_{i['name']}", "source_name": i["name"]})
    if len({i["name"] for i in out}) != len(out):
        raise SystemExit(f"項目名が重複したまま: {names}")
    return out


# 仕様に無いが、古い年の Excel にだけある列。SA7001 の 2005〜2015 年の表は交通手段（徒歩・自動車・公共交通機関）の
# 区別が無い 1 組の列なので、交通手段別の列とは別の列にする
TIME_TO_DID_UNSPLIT = "2005〜2015 年の表の値。この年の表は交通手段（徒歩・自動車・公共交通機関）の区別が無い"
EXTRA_ITEMS = {
    "SA7001": [
        {"name": f"交通手段の区別なし_{n}", "type": "BIGINT", "unit": "集落", "note": "", "source_name": n, "description": TIME_TO_DID_UNSPLIT}
        for n in ["計", "15分未満", "15分～30分", "30分～1時間", "1時間～1時間半", "1時間半以上", "計測不能"]
    ],
}


def read_spec(path: Path) -> dict[str, dict]:
    book = CalamineWorkbook.from_path(str(path))
    spec = {}
    for sheet in book.sheet_names:
        rows = book.get_sheet_by_name(sheet).to_python()
        title = next(str(r[1]) for r in rows if r and r[0] == "データ名")
        title = re.sub(r"^農林業センサス_?", "", title).replace("地域調査_地域調査_", "地域調査_")
        items = [
            {"name": str(r[1]).strip(), "type": column_type(str(r[1]), str(r[2]), str(r[3])), "unit": str(r[3]), "note": str(r[4]).strip()}
            for r in rows
            if r and isinstance(r[0], float) and r[0] > KEYS
        ]
        spec[sheet] = {"title_ja": re.sub(r"_\s+", "_", title), "items": qualify(items) + EXTRA_ITEMS.get(sheet, [])}
    return spec


def tables(spec: dict[str, dict]) -> list[dict]:
    names = [line.split("\t") for line in NAMES.read_text().splitlines() if line]
    missing = set(spec) ^ {code for code, _, _ in names}
    if missing:
        raise SystemExit(f"census_names.tsv と仕様の表が合わない: {sorted(missing)}")
    return [{"code": code, "slug": slug, "title_en": en, **spec[code]} for code, slug, en in names]


def yaml_str(text: str) -> str:
    return json.dumps(text, ensure_ascii=False)


def description(t: dict) -> str:
    columns = "".join(
        f"  - name: {yaml_str(i['name'])}\n    title: {yaml_str(i['name'] + (f'（{i['unit']}）' if i['unit'] else ''))}\n"
        + (f"    description: {yaml_str('原典の備考: ' + i['note'])}\n" if i["note"] else "")
        + (f"    description: {yaml_str(i['description'])}\n" if i.get("description") else "")
        for i in t["items"]
    )
    return f"""\
$schema: https://fdl.queria.io/schemas/table/v1.json
table: census.{t['slug']}
title:
  ja: 農林業センサス 農業集落別 {t['title_ja'].replace('_', ' ')}
  en: "Census of Agriculture and Forestry by agricultural community: {t['title_en']}"
description:
  ja: |-
    2005〜2025 年の農林業センサスの農業集落別集計「{t['title_ja']}」（{t['code']}）です。1 行が 1 つの調査年の 1 つの地域で、2025 年の農業集落の区域に組み替えた値です。全国・都道府県・市区町村・旧市区町村の集計の行もあり、area_level で分けられます。

    - 原典の「-」（該当なし・0）は 0、「x」（秘匿）、「…」（その年に調査していない項目）、「@」（地域の範囲が変わって昔の値が分からない）は NULL です。秘匿の値がある行は has_suppressed_values が true です
    - 項目は調査年によって有無が違います。その年に無い項目は NULL です。項目の列の説明に原典の備考があります
    - 農業集落の行の agricultural_community_code で、farmland.fields（筆ポリゴン）やほかの census の表と結合できます
  en: |-
    The tabulation "{t['title_en']}" ({t['code']}) of the 2005 to 2025 Census of Agriculture and Forestry by agricultural community. Each row is one area in one census year, with values recompiled to the agricultural community boundaries of 2025. There are also total rows for the nation, prefectures, municipalities and former municipalities, which area_level tells apart.

    - "-" (none, zero) in the source is 0. "x" (suppressed), "…" (not surveyed that year) and "@" (unknown after a boundary change) are NULL. Rows with a suppressed value have has_suppressed_values set to true
    - Which items exist differs by census year. An item that does not exist in a year is NULL. The column descriptions carry the notes of the source
    - Join on agricultural_community_code of the community rows to farmland.fields (Fude Polygon) and the other census tables
primary_key: [census_year, area_code]
sources: [{'2025-sa'}]
columns:
{AREA_COLUMNS}{columns}"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def main(argv: list[str]) -> None:
    found = tables(read_spec(Path(argv[1])))
    TABLES.write_text(json.dumps(found, ensure_ascii=False, indent=1) + "\n")
    # 取得の記録の表（census_source_files）は手で書いたものなので残す
    for f in MODELS.rglob("*"):
        if f.is_file() and "source_file" not in f.name:
            f.unlink()
    for t in found:
        name = f"census_{t['slug']}"
        write(
            MODELS / "raw" / f"raw_{name}.sql",
            f"{{# pipelines/census.py が {t['code']} の Excel を全調査年つないで書いた Parquet。 #}}\n\n"
            f"select * from read_parquet('data/maff/census/{t['code']}.parquet')\n",
        )
        write(MODELS / "stg" / f"stg_{name}.sql", f"{{{{ census_area_columns(ref('raw_{name}')) }}}}\n")
        write(MODELS / "mart" / f"{name}.sql", f"select * from {{{{ ref('stg_{name}') }}}}\norder by census_year, area_code\n")
        write(MODELS / "mart" / f"{name}.fdl.yml", description(t))
    print(f"{len(found)} tables")


if __name__ == "__main__":
    main(sys.argv)
