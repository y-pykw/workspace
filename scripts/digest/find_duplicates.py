"""重複図形の検出（検出のみ。削除しない）。remove-duplicate-shapes の考え方：既存の重複は消さず報告する。

使い方: python scripts/digest/find_duplicates.py <file.pptx> [--slide N] [--tol 0.03]
重複候補 = 同じ種類・ほぼ同じ位置と大きさ（±tol インチ）・同じ文言。見えない重なり（文字なし同形）も候補にする。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Emu


def _flat(shapes):
    for sh in shapes:
        yield sh
        if sh.shape_type is not None and "GROUP" in str(sh.shape_type):
            yield from _flat(sh.shapes)


def shape_key(sh, tol):
    def q(v):
        return round(Emu(v or 0).inches / tol)
    text = sh.text_frame.text.strip() if getattr(sh, "has_text_frame", False) and sh.has_text_frame else ""
    return (str(sh.shape_type), q(sh.left), q(sh.top), q(sh.width), q(sh.height), text)


def find_in_slide(slide, tol=0.03):
    """[(shape_a_name, shape_b_name, text)] を返す。"""
    seen, out = {}, []
    for sh in _flat(slide.shapes):
        if sh.is_placeholder:
            continue
        k = shape_key(sh, tol)
        if k in seen:
            out.append((seen[k].name, sh.name, k[5][:30]))
        else:
            seen[k] = sh
    return out


def find_in_draw(items, tol=0.5):
    """draw.json の items（pt）用。同位置・同サイズ・同文言の図形。"""
    seen, out = {}, []
    for it in items:
        if it.get("k") not in ("shape", "text"):
            continue
        txt = "".join(r["t"] for p in (it.get("text") or {}).get("paras", []) for r in p["runs"])
        k = (it["k"], round(it["x"] / tol), round(it["y"] / tol), round(it["w"] / tol), round(it["h"] / tol), txt)
        if k in seen:
            out.append((seen[k].get("name"), it.get("name"), txt[:30]))
        else:
            seen[k] = it
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx")
    ap.add_argument("--slide", type=int)
    ap.add_argument("--tol", type=float, default=0.03)
    a = ap.parse_args()
    prs = Presentation(a.pptx)
    total = 0
    for i, s in enumerate(prs.slides, 1):
        if a.slide and i != a.slide:
            continue
        for x, y, t in find_in_slide(s, a.tol):
            total += 1
            print(f"slide {i}: 重複候補 「{x}」と「{y}」 {('文言: ' + t) if t else '（文言なし）'}")
    print(f"重複候補 {total} 件（検出のみ。削除はしていません）")
    sys.exit(0)


if __name__ == "__main__":
    main()
