"""deck.json → PPTX（スライドマスター準拠）。render-pptx スキル用。

使い方:
    python scripts/render_pptx.py <deck.json> [--base <workspaceルート>]

方針（CLAUDE.md §7）:
- テンプレを開き、既存スライドを削除し、レイアウトを指定してスライドを追加する。
- タイトル/サブタイトル/フッター/日付/ページ番号は必ずレイアウトのプレースホルダーに入れる。
- 本文エリア（レイアウトの本文プレースホルダー範囲）の内側には図形・表・図解を自由に置く。
- 色はテーマカラーを使う。

deck.json の形式は scripts/README.md を参照。
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE, PP_PLACEHOLDER
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
from diagram_layout import anchor, layout as diagram_layout, load_diagram  # noqa: E402

TITLE_T = {PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE}
FOOTER_T = {PP_PLACEHOLDER.FOOTER, PP_PLACEHOLDER.DATE, PP_PLACEHOLDER.SLIDE_NUMBER}
THEME = {
    "accent1": MSO_THEME_COLOR.ACCENT_1, "accent2": MSO_THEME_COLOR.ACCENT_2,
    "accent3": MSO_THEME_COLOR.ACCENT_3, "accent4": MSO_THEME_COLOR.ACCENT_4,
    "accent5": MSO_THEME_COLOR.ACCENT_5, "accent6": MSO_THEME_COLOR.ACCENT_6,
    "dark1": MSO_THEME_COLOR.DARK_1, "dark2": MSO_THEME_COLOR.DARK_2,
    "light1": MSO_THEME_COLOR.LIGHT_1, "light2": MSO_THEME_COLOR.LIGHT_2,
}
NODE_COLOR = {"box": "accent1", "storage": "accent2", "external": "dark2", "user": "accent6"}


# ---------------------------------------------------------------- helpers
def set_color(fill_or_font_color, color: str | None):
    if not color:
        return
    if color.lower() in THEME:
        fill_or_font_color.theme_color = THEME[color.lower()]
    else:
        fill_or_font_color.rgb = RGBColor.from_string(color.lstrip("#"))


def remove_all_slides(prs):
    sldIdLst = prs.slides._sldIdLst
    for sldId in list(sldIdLst):
        prs.part.drop_rel(sldId.rId)
        sldIdLst.remove(sldId)


def find_layout(prs, name: str | None, index: int | None):
    layouts = [l for m in prs.slide_masters for l in m.slide_layouts]
    if index is not None:
        return layouts[index]
    if name:
        for cmp in (lambda a, b: a == b, lambda a, b: a.lower() == b.lower(),
                    lambda a, b: b.lower() in a.lower()):
            for l in layouts:
                if cmp(l.name, name):
                    return l
        raise SystemExit(f"レイアウト '{name}' が見つかりません。候補: {[l.name for l in layouts]}")
    return layouts[1] if len(layouts) > 1 else layouts[0]


def ph_type(ph):
    return ph.placeholder_format.type


def copy_footer_placeholders(slide, layout_):
    """python-pptx は add_slide でフッター/日付/番号を複製しないので、レイアウトから複製する。"""
    have = {ph_type(p) for p in slide.placeholders}
    for p in layout_.placeholders:
        if ph_type(p) in FOOTER_T and ph_type(p) not in have:
            slide.shapes._spTree.append(copy.deepcopy(p._element))


def body_area(slide, layout_, prs):
    content = [p for p in layout_.placeholders if ph_type(p) not in TITLE_T | FOOTER_T
               and ph_type(p) != PP_PLACEHOLDER.SUBTITLE]
    if content:
        l = min(p.left for p in content); t = min(p.top for p in content)
        r = max(p.left + p.width for p in content); b = max(p.top + p.height for p in content)
        return l, t, r - l, b - t
    sw, sh = prs.slide_width, prs.slide_height
    titles = [p for p in layout_.placeholders if ph_type(p) in TITLE_T]
    t = max((p.top + p.height for p in titles), default=int(sh * 0.18)) + int(sh * 0.02)
    return int(sw * 0.05), t, int(sw * 0.9), int(sh * 0.9) - t


def fill_paragraphs(tf, items):
    tf.clear()
    first = True
    for it in items:
        if isinstance(it, str):
            it = {"text": it}
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.text = it.get("text", "")
        p.level = int(it.get("level", 0))
        if it.get("bold"):
            for r in p.runs:
                r.font.bold = True


def add_arrowhead(connector):
    ln = connector.line._get_or_add_ln()
    tail = ln.find(qn("a:tailEnd"))
    if tail is None:
        tail = ln.makeelement(qn("a:tailEnd"), {})
        ln.append(tail)
    tail.set("type", "triangle")


def add_box(shapes, x, y, w, h, text, color="accent1", text_color="light1", size=14,
            shape=MSO_SHAPE.ROUNDED_RECTANGLE, line=None):
    s = shapes.add_shape(shape, int(x), int(y), int(w), int(h))
    s.fill.solid(); set_color(s.fill.fore_color, color)
    if line:
        set_color(s.line.color, line)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    tf = s.text_frame; tf.word_wrap = True
    tf.text = text or ""
    for p in tf.paragraphs:
        p.alignment = PP_ALIGN.CENTER
        for r in p.runs:
            r.font.size = Pt(size); set_color(r.font.color, text_color)
    return s


# ---------------------------------------------------------------- body content
def draw_diagram(slide, area, path: Path):
    d = load_diagram(path)
    L, T, W, H = area
    lay = diagram_layout(d, aspect=W / H)
    def R(x, y, w, h):
        return L + x * W, T + y * H, w * W, h * H
    for gid, (x, y, w, h, label) in lay["groups"].items():
        g = add_box(slide.shapes, *R(x, y, w, h), "", color="light2", line="light2",
                    shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        g.name = f"group:{gid}"
        if label:
            tf = g.text_frame; tf.text = label
            tf.vertical_anchor = 1  # top
            for p in tf.paragraphs:
                p.alignment = PP_ALIGN.LEFT if lay["direction"] == "TB" else PP_ALIGN.CENTER
                for r in p.runs:
                    r.font.size = Pt(14); r.font.bold = True; set_color(r.font.color, "dark1")
    shapes = {}
    for nid, (x, y, w, h, label, typ) in lay["nodes"].items():
        s = add_box(slide.shapes, *R(x, y, w, h), label, color=NODE_COLOR.get(typ, "accent1"))
        s.name = f"node:{nid}"
        shapes[nid] = (s, (x, y, w, h))
    for e in d.get("edges", []):
        if e["from"] not in shapes or e["to"] not in shapes:
            continue
        (sa, ra), (sb, rb) = shapes[e["from"]], shapes[e["to"]]
        (p1, c1), (p2, c2) = anchor(ra, rb, lay["direction"]), anchor(rb, ra, lay["direction"])
        c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, int(L + p1[0] * W), int(T + p1[1] * H),
                                       int(L + p2[0] * W), int(T + p2[1] * H))
        c.begin_connect(sa, c1); c.end_connect(sb, c2)
        set_color(c.line.color, "dark1"); c.line.width = Pt(1.5)
        if e.get("style") == "dashed":
            c.line.dash_style = 4
        add_arrowhead(c)
        c.name = f"edge:{e['from']}->{e['to']}"
        if e.get("label"):
            mx, my = L + (p1[0] + p2[0]) / 2 * W, T + (p1[1] + p2[1]) / 2 * H
            tb = slide.shapes.add_textbox(int(mx - W * 0.06), int(my - H * 0.07), int(W * 0.12), int(H * 0.05))
            tb.text_frame.text = e["label"]
            for p in tb.text_frame.paragraphs:
                p.alignment = PP_ALIGN.CENTER
                for r in p.runs:
                    r.font.size = Pt(11); set_color(r.font.color, "dark1")


def draw_shapes(slide, area, items):
    """自由図形。x,y,w,h は本文エリアに対する 0〜1 の相対値。"""
    L, T, W, H = area
    for it in items:
        typ = it.get("type", "box")
        if typ == "arrow":
            (x1, y1), (x2, y2) = it["from"], it["to"]
            c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, int(L + x1 * W), int(T + y1 * H),
                                           int(L + x2 * W), int(T + y2 * H))
            set_color(c.line.color, it.get("color", "dark1")); c.line.width = Pt(it.get("width", 2))
            add_arrowhead(c)
            continue
        x, y, w, h = (it.get(k, 0) for k in ("x", "y", "w", "h"))
        shape = {"box": MSO_SHAPE.ROUNDED_RECTANGLE, "rect": MSO_SHAPE.RECTANGLE,
                 "circle": MSO_SHAPE.OVAL, "chevron": MSO_SHAPE.CHEVRON,
                 "pentagon": MSO_SHAPE.PENTAGON}.get(typ, MSO_SHAPE.ROUNDED_RECTANGLE)
        if typ == "text":
            tb = slide.shapes.add_textbox(int(L + x * W), int(T + y * H), int(w * W), int(h * H))
            tb.text_frame.word_wrap = True
            fill_paragraphs(tb.text_frame, it.get("paragraphs") or [it.get("text", "")])
            for p in tb.text_frame.paragraphs:
                for r in p.runs:
                    if it.get("size"):
                        r.font.size = Pt(it["size"])
                    set_color(r.font.color, it.get("text_color"))
            continue
        add_box(slide.shapes, L + x * W, T + y * H, w * W, h * H, it.get("text", ""),
                color=it.get("color", "accent1"), text_color=it.get("text_color", "light1"),
                size=it.get("size", 14), shape=shape, line=it.get("line"))


def draw_table(slide, area, spec):
    L, T, W, H = area
    header, rows = spec.get("header", []), spec.get("rows", [])
    nrows, ncols = len(rows) + (1 if header else 0), max(len(header), *(len(r) for r in rows)) if rows else len(header)
    h = Pt(28) * nrows
    tbl = slide.shapes.add_table(nrows, ncols, int(L), int(T), int(W), int(min(H, h))).table
    r0 = 0
    if header:
        for j, v in enumerate(header):
            tbl.cell(0, j).text = str(v)
        r0 = 1
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            tbl.cell(i + r0, j).text = str(v)
    size = spec.get("font_size", 12)
    for row in tbl.rows:
        for c in row.cells:
            for p in c.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(size)


def draw_image(slide, area, path: Path):
    from PIL import Image  # python-pptx の依存として入っている
    L, T, W, H = area
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(W / iw, H / ih)
    w, h = iw * scale, ih * scale
    slide.shapes.add_picture(str(path), int(L + (W - w) / 2), int(T + (H - h) / 2), int(w), int(h))


# ---------------------------------------------------------------- main
def build(deck: dict, base: Path, deck_dir: Path) -> Path:
    def resolve(p):
        p = Path(p)
        if p.is_absolute():
            return p
        for root in (deck_dir, base):
            if (root / p).exists():
                return root / p
        return base / p

    tpl = deck.get("template")
    prs = Presentation(str(resolve(tpl))) if tpl else Presentation()
    remove_all_slides(prs)
    footer = deck.get("footer")

    for i, s in enumerate(deck["slides"], 1):
        lay = find_layout(prs, s.get("layout"), s.get("layout_index"))
        slide = prs.slides.add_slide(lay)
        copy_footer_placeholders(slide, lay)
        area = body_area(slide, lay, prs)
        used = set()
        for ph in list(slide.placeholders):
            t = ph_type(ph)
            if t in TITLE_T and s.get("title") is not None:
                ph.text_frame.text = s["title"]; used.add(ph.placeholder_format.idx)
            elif t == PP_PLACEHOLDER.SUBTITLE and s.get("subtitle") is not None:
                ph.text_frame.text = s["subtitle"]; used.add(ph.placeholder_format.idx)
            elif t == PP_PLACEHOLDER.FOOTER:
                if footer is not None:
                    ph.text_frame.text = footer
                used.add(ph.placeholder_format.idx)
            elif t in (PP_PLACEHOLDER.DATE, PP_PLACEHOLDER.SLIDE_NUMBER):
                used.add(ph.placeholder_format.idx)

        content_phs = [ph for ph in slide.placeholders if ph.placeholder_format.idx not in used]
        if s.get("body") is not None and content_phs:
            ph = content_phs.pop(0)
            fill_paragraphs(ph.text_frame, s["body"]); used.add(ph.placeholder_format.idx)
            # 箇条書きと図解を併用する時は、残りの本文エリアを使う
            if any(k in s for k in ("diagram", "shapes", "table", "image")):
                area = (area[0], ph.top + ph.height, area[2], max(area[3] - ph.height, int(area[3] * 0.4)))
        if s.get("image") and content_phs and ph_type(content_phs[0]) == PP_PLACEHOLDER.PICTURE:
            ph = content_phs.pop(0); ph.insert_picture(str(resolve(s["image"]))); used.add(ph.placeholder_format.idx)
        elif s.get("image"):
            draw_image(slide, area, resolve(s["image"]))
        if s.get("diagram"):
            draw_diagram(slide, area, resolve(s["diagram"]))
        if s.get("table"):
            draw_table(slide, area, s["table"])
        if s.get("shapes"):
            draw_shapes(slide, area, s["shapes"])
        # 使わなかった本文系プレースホルダーは削除（「テキストを入力」が残らないように）
        for ph in list(slide.placeholders):
            if ph.placeholder_format.idx not in used and ph_type(ph) not in FOOTER_T:
                ph._element.getparent().remove(ph._element)
        if s.get("notes"):
            slide.notes_slide.notes_text_frame.text = s["notes"]

    out = resolve(deck["output"]) if Path(deck["output"]).is_absolute() else base / deck["output"]
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and not deck.get("overwrite"):
        raise SystemExit(f"{out} は既に存在します。版番号を上げてください（上書き禁止）。")
    prs.save(str(out))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("deck")
    ap.add_argument("--base", default=".", help="相対パスの基準（通常は workspace ルート）")
    a = ap.parse_args()
    deck_path = Path(a.deck)
    deck = json.loads(deck_path.read_text(encoding="utf-8"))
    print(build(deck, Path(a.base).resolve(), deck_path.resolve().parent))


if __name__ == "__main__":
    main()
