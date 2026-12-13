"""PPTX からテキストと図形構造を JSON で抽出する（ingest / edit-pptx 用）。

使い方:
    python scripts/extract_pptx.py <file.pptx> [-o out.json]

出力: スライドごとに layout 名・図形（名前/種類/プレースホルダー種別/位置(インチ)/テキスト/表）・
コネクタの接続先・ノートを含む JSON。スライド画像（export-slides.ps1）と合わせて読むこと。
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from pptx import Presentation
from pptx.util import Emu

NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main"}


def inch(v) -> float | None:
    return None if v is None else round(Emu(v).inches, 2)


def shape_info(sh) -> dict:
    d = {
        "id": sh.shape_id,
        "name": sh.name,
        "type": str(sh.shape_type).split(".")[-1].split(" ")[0] if sh.shape_type else None,
        "pos": [inch(sh.left), inch(sh.top), inch(sh.width), inch(sh.height)],
    }
    if sh.is_placeholder:
        pf = sh.placeholder_format
        d["placeholder"] = {"idx": pf.idx, "type": str(pf.type).split(".")[-1].split(" ")[0]}
    if getattr(sh, "has_text_frame", False) and sh.has_text_frame:
        paras = [{"level": p.level, "text": "".join(r.text for r in p.runs)}
                 for p in sh.text_frame.paragraphs]
        paras = [p for p in paras if p["text"].strip()]
        if paras:
            d["paragraphs"] = paras
    if getattr(sh, "has_table", False) and sh.has_table:
        d["table"] = [[c.text for c in r.cells] for r in sh.table.rows]
    if getattr(sh, "has_chart", False) and sh.has_chart:
        ch = sh.chart
        d["chart"] = {"type": str(ch.chart_type),
                      "series": [{"name": s.name, "values": list(s.values)} for s in ch.series]}
    # コネクタの接続先（アーキ図の関係を復元するのに重要）
    st = sh._element.find(".//a:stCxn", NS)
    en = sh._element.find(".//a:endCxn", NS)
    if st is not None or en is not None:
        d["connects"] = {"from": st.get("id") if st is not None else None,
                         "to": en.get("id") if en is not None else None}
    if sh.shape_type is not None and "GROUP" in str(sh.shape_type):
        d["children"] = [shape_info(c) for c in sh.shapes]
    return d


def extract(path: Path) -> dict:
    prs = Presentation(str(path))
    out = {"file": path.name,
           "slide_size_in": [inch(prs.slide_width), inch(prs.slide_height)],
           "slides": []}
    for i, s in enumerate(prs.slides, 1):
        notes = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
        out["slides"].append({
            "index": i,
            "layout": s.slide_layout.name,
            "shapes": [shape_info(sh) for sh in s.shapes],
            "notes": notes,
        })
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx")
    ap.add_argument("-o", "--output")
    a = ap.parse_args()
    data = extract(Path(a.pptx))
    text = json.dumps(data, ensure_ascii=False, indent=1)
    if a.output:
        Path(a.output).write_text(text, encoding="utf-8")
        print(a.output)
    else:
        print(text)


if __name__ == "__main__":
    main()
