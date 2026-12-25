"""白書の掲載ページから、年版ごとの PDF の一覧・原本・文字起こしを取り込む。

取り込みは shared/white_papers.py。

出力: maff._source.white_paper_links（1 行 = 掲載ページの PDF へのリンク）、
      maff._source.white_paper_files（1 行 = 取得した PDF。ページごとの文字起こしを持つ）
"""

import os

from shared.white_papers import WhitePaper, ingest_white_papers

PAPERS = [
    WhitePaper("食料・農業・農村白書", "https://www.maff.go.jp/j/wpaper/", "食料・農業・農村"),
    WhitePaper("食育白書", "https://www.maff.go.jp/j/wpaper/", "食育白書"),
    WhitePaper("森林・林業白書", "https://www.rinya.maff.go.jp/j/kikaku/hakusyo/index.html"),
    WhitePaper("水産白書", "https://www.jfa.maff.go.jp/j/kikaku/wpaper/index.html"),
]
# これを超えたら次の PDF に進まず、残りを次の回に回す
MAX_MINUTES = int(os.environ.get("WHITE_PAPERS_MAX_MINUTES", "60"))


def download_white_papers() -> None:
    ingest_white_papers("maff", PAPERS, user_agent="queria-dataset-maff (+https://queria.io/)", max_minutes=MAX_MINUTES)
