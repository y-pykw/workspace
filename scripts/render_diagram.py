"""diagram YAML/JSON → SVG。

使い方:
    python scripts/render_diagram.py <diagram.yaml> [-o out.svg] [--width 1600 --height 900]

SVG は PowerPoint に挿入後「図形に変換」で編集可能な図形にできる。
依存: 標準ライブラリのみ（YAML を読む場合だけ PyYAML）。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
from diagram_layout import anchor, layout, load_diagram  # noqa: E402

FILL = {"box": "#1F4E79", "storage": "#2E75B6", "external": "#7F7F7F", "user": "#548235"}


def render_svg(d: dict, width: int, height: int) -> str:
    pad = 40
    title_h = 50 if d.get("title") else 0
    W, H = width - pad * 2, height - pad * 2 - title_h
    L = layout(d, aspect=W / H)

    def P(x, y):
        return pad + x * W, pad + title_h + y * H

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="Segoe UI, Yu Gothic UI, sans-serif">',
        '<defs><marker id="arr" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" '
        'markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#404040"/>'
        "</marker></defs>",
        f'<rect width="{width}" height="{height}" fill="#FFFFFF"/>',
    ]
    if d.get("title"):
        out.append(f'<text x="{pad}" y="{pad + 28}" font-size="26" font-weight="bold" '
                   f'fill="#1F1F1F">{escape(str(d["title"]))}</text>')
    for gid, (x, y, w, h, label) in L["groups"].items():
        x0, y0 = P(x, y)
        out.append(f'<rect id="g-{escape(gid)}" x="{x0:.1f}" y="{y0:.1f}" width="{w * W:.1f}" '
                   f'height="{h * H:.1f}" rx="10" fill="#F2F2F2" stroke="#BFBFBF"/>')
        if label:
            if L["direction"] == "TB":
                out.append(f'<text x="{x0 + 16:.1f}" y="{y0 + h * H / 2 + 7:.1f}" font-size="20" '
                           f'font-weight="bold" fill="#404040">{escape(str(label))}</text>')
            else:
                out.append(f'<text x="{x0 + w * W / 2:.1f}" y="{y0 + 32:.1f}" font-size="20" '
                           f'font-weight="bold" fill="#404040" text-anchor="middle">{escape(str(label))}</text>')
    nodes = L["nodes"]
    for e in d.get("edges", []):
        a, b = nodes.get(e["from"]), nodes.get(e["to"])
        if not a or not b:
            continue
        (p1, _), (p2, _) = anchor(a, b, L["direction"]), anchor(b, a, L["direction"])
        x1, y1 = P(*p1)
        x2, y2 = P(*p2)
        dash = ' stroke-dasharray="6 4"' if e.get("style") == "dashed" else ""
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#404040" '
                   f'stroke-width="2"{dash} marker-end="url(#arr)"/>')
        if e.get("label"):
            out.append(f'<text x="{(x1 + x2) / 2:.1f}" y="{(y1 + y2) / 2 - 8:.1f}" font-size="15" '
                       f'fill="#404040" text-anchor="middle" paint-order="stroke" stroke="#FFFFFF" '
                       f'stroke-width="4">{escape(str(e["label"]))}</text>')
    for nid, (x, y, w, h, label, typ) in nodes.items():
        x0, y0 = P(x, y)
        fill = FILL.get(typ, FILL["box"])
        out.append(f'<rect id="n-{escape(nid)}" x="{x0:.1f}" y="{y0:.1f}" width="{w * W:.1f}" '
                   f'height="{h * H:.1f}" rx="8" fill="{fill}"/>')
        out.append(f'<text x="{x0 + w * W / 2:.1f}" y="{y0 + h * H / 2 + 6:.1f}" font-size="18" '
                   f'fill="#FFFFFF" text-anchor="middle">{escape(str(label))}</text>')
    out.append("</svg>")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("diagram")
    ap.add_argument("-o", "--output")
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--height", type=int, default=900)
    a = ap.parse_args()
    d = load_diagram(a.diagram)
    out = Path(a.output) if a.output else Path(a.diagram).with_suffix(".svg")
    out.write_text(render_svg(d, a.width, a.height), encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
