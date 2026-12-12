"""PPT テンプレートを解析して layout-catalog.json を作る（template-profile 用）。

使い方:
    python scripts/profile_template.py <template.pptx|.potx> [-o <template>.layout-catalog.json]

出力: スライドサイズ、テーマ色・フォント、レイアウトごとのプレースホルダー一覧と
本文エリア(body_area)。usage/notes 欄は空なので、Claude がレイアウト画像を見て埋める。
.potx は python-pptx で直接開けないため、PowerPoint で .pptx として保存してから使うか
profile-template.ps1 を使う。
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from pptx import Presentation
from pptx.util import Emu

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
FIXED = {"TITLE", "CENTER_TITLE", "SUBTITLE", "FOOTER", "DATE", "SLIDE_NUMBER"}


def inch(v) -> float:
    return round(Emu(v).inches, 2)


def ph_type(ph) -> str:
    return str(ph.placeholder_format.type).split(".")[-1].split(" ")[0]


def body_area(layout, sw, sh) -> dict:
    phs = list(layout.placeholders)
    content = [p for p in phs if ph_type(p) not in FIXED]
    if content:
        l = min(p.left for p in content)
        t = min(p.top for p in content)
        r = max(p.left + p.width for p in content)
        b = max(p.top + p.height for p in content)
        src = "content placeholders"
    else:
        titles = [p for p in phs if ph_type(p) in {"TITLE", "CENTER_TITLE", "SUBTITLE"}]
        footers = [p for p in phs if ph_type(p) in {"FOOTER", "DATE", "SLIDE_NUMBER"}]
        l, r = int(sw * 0.05), int(sw * 0.95)
        t = max((p.top + p.height for p in titles), default=int(sh * 0.18)) + int(sh * 0.02)
        b = min((p.top for p in footers), default=int(sh * 0.92)) - int(sh * 0.02)
        src = "between title and footer"
    return {"left": inch(l), "top": inch(t), "width": inch(r - l), "height": inch(b - t), "source": src}


def theme_info(prs) -> dict:
    master = prs.slide_masters[0]
    for rel in master.part.rels.values():
        if rel.reltype.endswith("/theme"):
            from lxml import etree
            root = etree.fromstring(rel.target_part.blob)
            colors = {}
            cs = root.find(f".//{A}clrScheme")
            if cs is not None:
                for c in cs:
                    v = c.find(f"{A}srgbClr")
                    s = c.find(f"{A}sysClr")
                    colors[etree.QName(c).localname] = (
                        v.get("val") if v is not None else (s.get("lastClr") if s is not None else None))
            fonts = {}
            for k in ("majorFont", "minorFont"):
                f = root.find(f".//{A}{k}")
                if f is not None:
                    fonts[k] = {"latin": f.find(f"{A}latin").get("typeface"),
                                "ea": (f.find(f"{A}ea").get("typeface") if f.find(f"{A}ea") is not None else "")}
            return {"colors": colors, "fonts": fonts}
    return {}


def profile(path: Path) -> dict:
    prs = Presentation(str(path))
    sw, sh = prs.slide_width, prs.slide_height
    layouts = []
    for mi, m in enumerate(prs.slide_masters):
        for li, lay in enumerate(m.slide_layouts):
            layouts.append({
                "master": mi,
                "index": li,
                "name": lay.name,
                "placeholders": [{
                    "idx": p.placeholder_format.idx, "type": ph_type(p), "name": p.name,
                    "pos": [inch(p.left), inch(p.top), inch(p.width), inch(p.height)],
                } for p in lay.placeholders],
                "body_area": body_area(lay, sw, sh),
                "usage": "",
                "notes": "",
            })
    return {
        "template": path.name,
        "slide_size_in": [inch(sw), inch(sh)],
        "existing_slides": len(prs.slides),
        "theme": theme_info(prs),
        "layouts": layouts,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("template")
    ap.add_argument("-o", "--output")
    a = ap.parse_args()
    p = Path(a.template)
    out = Path(a.output) if a.output else p.with_name(p.stem + ".layout-catalog.json")
    out.write_text(json.dumps(profile(p), ensure_ascii=False, indent=1), encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
