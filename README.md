# 農林水産省 筆ポリゴンと農林業センサス農業集落別データ

農林水産省の筆ポリゴン（農地の区画情報）を、SQL で集計・地図表示できるテーブルにしたデータセットです。全国の田と畑を 1 枚ずつ区画の形で収録しています。農地の場所と広さを地図で見る、市区町村や農業集落ごとに田畑の数や面積を数える、農林業センサスの農業集落別の数字と結合する、といった使い方ができます。

## 白書（white_papers）

2021 年（令和3年版）からの食料・農業・農村白書・食育白書・森林・林業白書・水産白書の PDF を収録しています。

| テーブル | 内容 |
| --- | --- |
| `white_papers.documents` | 1 行が 1 つの PDF の URL。白書の名前・年版・題名・原本 |
| `white_papers.pages` | 1 行が 1 ページの文字起こし |

- PDF の原本をアセットとして保存しています（`asset_sha256`）。図表には農林水産省以外の著作物が含まれることがあります
- 文字の入っていないページは、国立国会図書館の [NDLOCR-Lite](https://github.com/ndl-lab/ndlocr-lite)（CC BY 4.0）で読んでいます（`transcription` が `ocr`）
- 府省のサイトに PDF が載っている年版だけを収録しています。国立国会図書館のアーカイブに移った年版は含みません
- 取り込みは dataset-shared の `white_papers.py` で行います。1 秒に 1 回の頻度で、新しい年版から取得します

## 出典と利用条件

農林水産省「[地域の農業を見て・知って・活かすDB](https://www.maff.go.jp/j/tokei/census/shuraku_data/2025/mb/index.html)」の筆ポリゴンデータ（農業集落コード付き、FlatGeobuf）を加工しています。筆ポリゴンそのものの説明は「[農地の区画情報（筆ポリゴン）のデータ提供・利用](https://www.maff.go.jp/j/tokei/porigon/)」にあります。

- 筆ポリゴンの利用規約（政府標準利用規約 第2.0版に準拠）にしたがって、使うときは出典「筆ポリゴンデータ（2026年度公開）」（農林水産省）と、加工したものであることを明記してください

## テーブル

| テーブル | 内容 |
| --- | --- |
| `farmland.fields` | 1 行が 1 区画（田か畑の 1 枚）。耕地の種類、農業集落コード、市区町村コード、重心の経緯度、形 |

## 使い方

東京都の市区町村ごとの田と畑の面積（ha）:

```sql
SELECT local_government_code, land_type_name,
       count(*) AS fields,
       round(sum(ST_Area_Spheroid(ST_FlipCoordinates(geometry))) / 1e4) AS hectares
FROM maff.farmland.fields
WHERE city_code LIKE '13%'
GROUP BY ALL
ORDER BY hectares DESC;
```

農業集落コード（`agricultural_community_code`）で、農林業センサスの農業集落別の数字と結合できます。

## 収録範囲の注意

- 全国の 2026 年度公開データを収録しています
- 区画は航空写真・衛星画像を目視で判読して描いたもので、現地で確認したものではありません。土地の権利関係や筆界を示すものではなく、登記の筆（moj データセット）とは 1 対 1 になりません
- 田か畑かも写真の判読によるものです
- 区画の形は毎年描き直され、`polygon_uuid` は年度ごとに振り直されます
- 農業集落コードは区画の重心が入る農業集落です。先頭 5 桁が市区町村コードです

## 変換方法

都道府県ごとの分割 zip を取得して結合し、中の FlatGeobuf を DuckDB の spatial 拡張で読んで Parquet にします。全国で zip が 5.4GB あるため、都道府県ごとに Parquet にした直後に zip と FlatGeobuf を削除します。Parquet が既にある都道府県は取得し直しません。都道府県を絞るときは環境変数 `MAFF_PREFECTURES`（都道府県コードのカンマ区切り）を使います。

## 農林業センサス 農業集落別（census）

農林水産省「[地域の農業を見て・知って・活かすDB](https://www.maff.go.jp/j/tokei/census/shuraku_data/2025/sa/2025/sa_2025.html)」の農林業センサス農業集落別データを、原典の表（SA0001 など 77 表）ごとのテーブルにしています。2005・2010・2015・2020・2025 年の値を、2025 年の農業集落の区域に組み替えたもので収録しています。

- 1 行が 1 つの調査年の 1 つの地域です。農業集落の行のほか、都道府県・市区町村・旧市区町村の集計の行があり、`area_level` で分けられます
- 項目の列名は原典の項目名のままです（例: `経営耕地総面積`）。面積の単位は原典のまま（a か ha）で、列の説明に単位があります
- 原典の「-」は 0、「x」（秘匿）、「…」（その年に無い項目）、「@」（地域の範囲が変わって昔の値が分からない）は NULL です。秘匿の値がある行は `has_suppressed_values` が true です
- 項目名は仕様（農林業センサス 農業集落別データの様式）に合わせます。Excel の項目名の書き方が仕様と少し違う列は並びで当て、Build と Apply のログに出します
- DID までの所要時間（`census.community_time_to_did` の元の SA7001）の 2005〜2015 年の表は交通手段（徒歩・自動車・公共交通機関）の区別が無いので、仕様に無い「交通手段の区別なし_」の列に入れています。2020 年からは交通手段別の列です
- 表と項目によって収録年が違います（販売農家の表 `commercial_farms_*` は 2025 年に無い、など）。その年に無い表は行が無く、その年に無い項目は NULL です
- 農業集落の行の `agricultural_community_code` で `farmland.fields` と結合できます
- 元の Excel の一覧は `census.source_files` にあります

| テーブル | 内容 |
| --- | --- |
| `census.farm_cultivated_land` | 農業経営体の経営耕地の状況（田・畑・樹園地の経営体数と面積） |
| `census.individual_workers_by_age` | 個人経営体の年齢階層別の農業従事者数 |
| `census.community_*` / `census.communities_*` | 地域調査（DID までの所要時間、寄り合い、地域資源の保全など） |
| `census.forestry_*` / `census.forest_households*` | 林業経営体と林家 |
| ほか 70 表 | 表の一覧は `scripts/census_names.tsv` |

農業集落ごとの経営耕地面積（ha）の 2005 年からの変化（北海道の上位）:

```sql
SELECT agricultural_community_code, city_name, agricultural_community_name,
       max(経営耕地総面積) FILTER (census_year = 2005) / 100 AS ha_2005,
       max(経営耕地総面積) FILTER (census_year = 2025) / 100 AS ha_2025
FROM maff.census.farm_cultivated_land
WHERE area_level = '農業集落' AND prefecture_code = '01'
GROUP BY ALL
ORDER BY ha_2025 DESC NULLS LAST
LIMIT 20;
```

表と項目（列名と型）は `pipelines/census_tables.json` にあり、原典の仕様の Excel（format_sa.xlsx）から `scripts/gen_census.py` で作ります。モデルと説明（`*.fdl.yml`）も同じスクリプトが作るので、手で直さず、仕様が変わったらスクリプトを回してください。Excel の列が仕様と合わないときは、パイプラインが止まります。表を絞るときは環境変数 `MAFF_CENSUS_TABLES`（表番号のカンマ区切り）、調査年を絞るときは `MAFF_CENSUS_YEARS` を使います。

- 出典の表記: 「農林業センサス 農業集落別データ」（農林水産省）を加工して作成。農林水産省のサイトの利用規約（公共データ利用規約 第1.0版に準拠）によります

## 計画・通知等（plans）

[行政事業レビュー見える化サイト](https://rssystem.go.jp)のレビューシート（政策・施策、法令等、2024 年度から）が「関係する計画・通知等」に挙げる URL のうち、農林水産省のサイト（www.maff.go.jp）の PDF を取得し、ページごとの本文にしています。

| テーブル | 内容 |
| --- | --- |
| `plans.documents` | 1 行が 1 つの計画・通知等の PDF の URL。名前・sha256・ページ数・取得日時 |
| `plans.pages` | 1 行が 1 ページ。PDF から取り出して NFKC で正規化した本文 |

- 文字コードの対応表が無いフォントの文字は、Adobe-Japan1 の CID とみなして文字に戻しています（`cid_repaired_chars`）
- ほかのサイトの文書と HTML のページは入っていません。シートの URL のうち、取得できなかったもの（リンク切れなど）と開けない PDF も入っていません
- 全文検索の索引は持っていません。`plans.pages` の `text` を検索してください
- 取得と Parquet 化は dataset-shared の `review_plans.py` で行います。PDF は 1 秒に 1 回の頻度で取得します

## ライセンス

このリポジトリのコードのライセンスは [MIT](LICENSE.md) です。データには適用されません。データの利用条件は、出典の説明を確認してください。
