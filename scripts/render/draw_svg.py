"""描画リスト → SVG（標準ライブラリのみ）。Copilot へ渡す図の SVG 生成と、PowerPoint なしの簡易プレビュー用。

使い方: python draw_svg.py <draw.json> --slide 4 --catalog <catalog.json> -o out.svg [--diagram-only]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from xml.sax.saxutils import escape

from design import text_width_em

THEME_KEY = {"dark1": "dk1", "light1": "lt1", "dark2": "dk2", "light2": "lt2"}
FONT = "Yu Gothic UI, Meiryo, IPAPGothic, Segoe UI, sans-serif"


def theme_rgb(theme: dict, name: str) -> tuple:
    key = THEME_KEY.get(name, name)
    h = (theme.get("colors", {}).get(key) or "888888").lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def col(c, theme):
    if c is None:
        return None
    if isinstance(c, str):
        return "#" + c.lstrip("#")
    r, g, b = theme_rgb(theme, c["theme"])
    br = c.get("b", 0) or 0
    f = (lambda v: v + (255 - v) * br) if br > 0 else (lambda v: v * (1 + br))
    return "#%02X%02X%02X" % tuple(int(max(0, min(255, f(v)))) for v in (r, g, b))


def wrap(text, size, width):
    lines = []
    for raw in str(text).split("\n"):
        cur, w = "", 0.0
        for ch in raw:
            cw = text_width_em(ch) * size
            if w + cw > width and cur:
                lines.append(cur); cur, w = "", 0.0
            cur += ch; w += cw
        lines.append(cur)
    return lines


def text_svg(it, theme, x, y, w, h):
    t = it.get("text")
    if not t or not t.get("paras"):
        return ""
    l, tp, r, b = t.get("inset", [0, 0, 0, 0])
    inner = w - l - r
    rows = []  # (line, size, bold, color, align)
    for p in t["paras"]:
        runs = p["runs"]
        txt = "".join(r_["t"] for r_ in runs)
        size = max(r_["size"] for r_ in runs)
        first = runs[0]
        for k, ln in enumerate(wrap(txt, size, inner)):
            rows.append((ln, size, first.get("bold"), col(first.get("color"), theme), p.get("align") or t.get("align", "l"),
                         (p.get("space_before") or 0) if k == 0 else 0))
    total = sum(r_[1] * 1.3 + r_[5] for r_ in rows)
    anchor = t.get("anchor", "t")
    cy = y + tp + (0 if anchor == "t" else (h - tp - b - total) / (2 if anchor == "m" else 1))
    out = []
    for ln, size, bold, color, al, sb in rows:
        cy += sb
        tx = x + l if al == "l" else (x + w - r if al == "r" else x + w / 2)
        ta = {"l": "start", "c": "middle", "r": "end"}[al]
        out.append(f'<text x="{tx:.1f}" y="{cy + size * 1.0:.1f}" font-size="{size}" '
                   f'font-weight="{"bold" if bold else "normal"}" fill="{color}" text-anchor="{ta}">{escape(ln)}</text>')
        cy += size * 1.3
    return "".join(out)


def site(rect, idx):
    x, y, w, h = rect
    return [(x + w / 2, y), (x, y + h / 2), (x + w / 2, y + h), (x + w, y + h / 2)][idx]


def render(slide, theme, size, only_prefix=None, pad=16):
    items = slide["items"]
    sel = [it for it in items if not only_prefix or any(str(it.get("name", "")).startswith(p) for p in only_prefix)]
    rects = {it["name"]: (it["x"], it["y"], it["w"], it["h"]) for it in items if it.get("name") and "x" in it}
    xs = [r for it in sel if "x" in it for r in (it["x"], it["x"] + it["w"])]
    ys = [r for it in sel if "y" in it for r in (it["y"], it["y"] + it["h"])]
    if xs:
        x0, x1, y0, y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
    else:
        x0, y0, x1, y1 = 0, 0, size[0], size[1]
    W, H = x1 - x0, y1 - y0
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="{x0:.1f} {y0:.1f} {W:.1f} {H:.1f}" '
         f'font-family="{FONT}"><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
         f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#5A6578"/></marker></defs>'
         f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{W:.1f}" height="{H:.1f}" fill="#FFFFFF"/>']
    for it in sel:
        k = it["k"]
        if k in ("shape", "text"):
            x, y, w, h = it["x"], it["y"], it["w"], it["h"]
            fill = col(it.get("fill"), theme) if k == "shape" else None
            line = col(it.get("line"), theme) if k == "shape" else None
            attrs = f'fill="{fill or "none"}"' + (f' stroke="{line}" stroke-width="{it.get("lw", .75)}"' if line else "")
            if line and it.get("dash"):
                attrs += ' stroke-dasharray="5 3"'
            kind = it.get("shape", "rect") if k == "shape" else None
            if kind == "oval":
                o.append(f'<ellipse cx="{x + w / 2:.1f}" cy="{y + h / 2:.1f}" rx="{w / 2:.1f}" ry="{h / 2:.1f}" {attrs}/>')
            elif kind == "chevron":
                d = min(h / 2, w / 3)
                o.append(f'<polygon points="{x},{y} {x + w - d},{y} {x + w},{y + h / 2} {x + w - d},{y + h} {x},{y + h} {x + d},{y + h / 2}" {attrs}/>')
            elif kind in ("rect", "round"):
                rx = it.get("radius", 0.06) * min(w, h) if kind == "round" else 0
                o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}" {attrs}/>')
            o.append(text_svg(it, theme, x, y, w, h))
        elif k == "line":
            o.append(f'<line x1="{it["x1"]:.1f}" y1="{it["y1"]:.1f}" x2="{it["x2"]:.1f}" y2="{it["y2"]:.1f}" '
                     f'stroke="{col(it["color"], theme)}" stroke-width="{it["lw"]}"/>')
        elif k == "connector":
            a, b = rects.get(it["from"]), rects.get(it["to"])
            if not a or not b:
                continue
            (x1, y1), (x2, y2) = site(a, it["from_idx"]), site(b, it["to_idx"])
            if it["type"] == "elbow" and it["from_idx"] in (1, 3):
                mx = (x1 + x2) / 2
                d = f"M{x1:.1f},{y1:.1f} H{mx:.1f} V{y2:.1f} H{x2:.1f}"
            else:
                d = f"M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}"
            o.append(f'<path d="{d}" fill="none" stroke="{col(it["color"], theme)}" stroke-width="{it["lw"]}" marker-end="url(#a)"/>')
    o.append("</svg>")
    return "\n".join(o)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("draw")
    ap.add_argument("--slide", type=int, required=True)
    ap.add_argument("--catalog", required=True)
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--diagram-only", action="store_true")
    a = ap.parse_args()
    draw = json.loads(Path(a.draw).read_text(encoding="utf-8"))
    cat = json.loads(Path(a.catalog).read_text(encoding="utf-8"))
    pre = ("group:", "node:", "edge:", "callout:", "band") if a.diagram_only else None
    svg = render(draw["slides"][a.slide - 1], cat["theme"], [v * 72 for v in cat["slide_size_in"]], pre)
    Path(a.output).write_text(svg, encoding="utf-8")
    print(a.output)


if __name__ == "__main__":
    main()
