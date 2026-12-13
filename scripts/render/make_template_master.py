"""スライドマスタ仕様（アーティファクト deck.css）を PowerPoint テンプレ(.pptx)にする。
色・サイズ・マスター要素は下の定数。社名や社外秘バッジの文言は引数で変えられる。
使い方: python make_template_master.py <出力.pptx> [--badge "社外秘|INTERNAL USE ONLY"] [--no-badge] [--font Meiryo]
"""
import argparse
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Emu, Inches, Pt

PX = 914400 / 144          # 1920px = 13.333in
INK, RED, BLUE, GRAY, WHITE = "333333", "E60012", "0068B7", "D2D7DA", "FFFFFF"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"


def px(v):
    return Emu(int(v * PX))


def rgb(h):
    return RGBColor.from_string(h)


def rect(shapes, x, y, w, h, color, name):
    s = shapes.add_shape(MSO_SHAPE.RECTANGLE, px(x), px(y), px(w), px(h))
    s.fill.solid(); s.fill.fore_color.rgb = rgb(color); s.line.fill.background()
    s.name = name
    st = s._element.find(f"{P}style")
    if st is not None:
        s._element.remove(st)
    return s


def set_bg(layout, color):
    cSld = layout._element.find(f"{P}cSld")
    bg = etree.SubElement(cSld, f"{P}bg"); cSld.remove(bg); cSld.insert(0, bg)
    bgPr = etree.SubElement(bg, f"{P}bgPr")
    f = etree.SubElement(bgPr, f"{A}solidFill"); etree.SubElement(f, f"{A}srgbClr", val=color)
    etree.SubElement(bgPr, f"{A}effectLst")


def style_ph(ph, size, bold=False, color=INK, align=PP_ALIGN.LEFT, anchor=None):
    """lstStyle（プレースホルダーの既定書式）に書く。スライド側は何も指定しなくても継承される。"""
    tf = ph.text_frame
    txBody = tf._txBody
    ls = txBody.find(f"{A}lstStyle")
    if ls is None:
        ls = etree.Element(f"{A}lstStyle"); txBody.insert(1, ls)
    for ch in list(ls):
        ls.remove(ch)
    al = {PP_ALIGN.LEFT: "l", PP_ALIGN.RIGHT: "r", PP_ALIGN.CENTER: "ctr"}[align]
    l1 = etree.SubElement(ls, f"{A}lvl1pPr", algn=al, marL="0", indent="0")
    etree.SubElement(l1, f"{A}buNone")
    d = etree.SubElement(l1, f"{A}defRPr", sz=str(int(size * 100)), b="1" if bold else "0")
    f = etree.SubElement(d, f"{A}solidFill"); etree.SubElement(f, f"{A}srgbClr", val=color)
    if anchor is not None:
        tf.vertical_anchor = anchor


def place(ph, x, y, w, h):
    ph.left, ph.top, ph.width, ph.height = px(x), px(y), px(w), px(h)


def phs(layout):
    out = {}
    for p in layout.placeholders:
        out[str(p.placeholder_format.type).split(".")[-1].split(" ")[0]] = p
    return out


def add_badge(shapes, jp, en):
    b = rect(shapes, 1716, 0, 204, 88 if en else 52, RED, "badge")
    tf = b.text_frame; tf.margin_left = tf.margin_right = 0; tf.margin_top = px(6); tf.margin_bottom = px(4)
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = jp; r.font.size = Pt(14); r.font.bold = True; r.font.color.rgb = rgb(WHITE)
    if en:
        p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run(); r2.text = en; r2.font.size = Pt(8); r2.font.bold = True; r2.font.color.rgb = rgb(WHITE)


def add_eyebrow(layout):
    """タイトルの上の小さな青いラベル（例: CONTENT）。プレースホルダー（idx=13, name=Eyebrow）。"""
    sp = etree.fromstring(f"""<p:sp xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
<p:nvSpPr><p:cNvPr id="90" name="Eyebrow"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="body" sz="quarter" idx="13"/></p:nvPr></p:nvSpPr>
<p:spPr><a:xfrm><a:off x="{int(128*PX)}" y="{int(72*PX)}"/><a:ext cx="{int(1000*PX)}" cy="{int(40*PX)}"/></a:xfrm></p:spPr>
<p:txBody><a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0" anchor="b"/><a:lstStyle><a:lvl1pPr marL="0" indent="0"><a:buNone/><a:defRPr sz="1200" b="1"><a:solidFill><a:srgbClr val="{BLUE}"/></a:solidFill></a:defRPr></a:lvl1pPr></a:lstStyle>
<a:p><a:r><a:rPr lang="en-US"/><a:t>EYEBROW</a:t></a:r></a:p></p:txBody></p:sp>""")
    layout.shapes._spTree.append(sp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--badge", default="社外秘|INTERNAL USE ONLY")
    ap.add_argument("--no-badge", action="store_true")
    ap.add_argument("--font", default="Meiryo")
    a = ap.parse_args()

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    m = prs.slide_masters[0]
    # 使うレイアウトだけ残す
    keep = {"Title Slide", "Title and Content", "Title Only", "Section Header", "Blank"}
    lst = m.slide_layouts
    for l in list(lst):
        if l.name not in keep:
            lst.remove(l)
    L = {l.name: l for l in m.slide_layouts}

    # ---- マスター：白背景、赤タブ、バッジ、タイトル/本文/フッター/ページ番号
    mp = phs(m)
    place(mp["TITLE"], 128, 112, 1664, 88); style_ph(mp["TITLE"], 28, True, INK, anchor=MSO_ANCHOR.MIDDLE)
    place(mp["BODY"], 128, 220, 1664, 760)
    for para in mp["BODY"].text_frame.paragraphs:
        para.font.size = Pt(16); para.font.color.rgb = rgb(INK)
    place(mp["DATE"], 1100, 996, 150, 20)
    place(mp["FOOTER"], 128, 996, 1150, 24); style_ph(mp["FOOTER"], 10, False, INK, PP_ALIGN.LEFT, MSO_ANCHOR.MIDDLE)
    place(mp["SLIDE_NUMBER"], 1292, 996, 500, 24); style_ph(mp["SLIDE_NUMBER"], 10, False, INK, PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE)
    tmp = prs.slides.add_slide(L["Blank"])
    shapes = []
    if not a.no_badge:
        jp, _, en = a.badge.partition("|")
        add_badge(tmp.shapes, jp, en)
        shapes.append(tmp.shapes[-1])
    for sh in shapes:
        m.shapes._spTree.append(sh._element)
    sid = prs.slides._sldIdLst[0]; prs.part.drop_rel(sid.rId); prs.slides._sldIdLst.remove(sid)

    # ---- 各レイアウトの位置（タイトル・本文・フッター系は必ずプレースホルダー）
    for name in ("Title and Content", "Title Only"):
        lp = phs(L[name])
        place(lp["TITLE"], 128, 112, 1664, 88); style_ph(lp["TITLE"], 28, True, INK, anchor=MSO_ANCHOR.MIDDLE)
        if "OBJECT" in lp or "BODY" in lp:
            b = lp.get("OBJECT") or lp.get("BODY"); place(b, 128, 220, 1664, 760)
        add_eyebrow(L[name])
        for k, (x, y, w, h) in {"FOOTER": (128, 996, 1150, 24), "SLIDE_NUMBER": (1292, 996, 500, 24), "DATE": (1100, 996, 150, 20)}.items():
            if k in lp:
                place(lp[k], x, y, w, h)
        style_ph(lp["FOOTER"], 10, False, INK, PP_ALIGN.LEFT, MSO_ANCHOR.MIDDLE)
        style_ph(lp["SLIDE_NUMBER"], 10, False, INK, PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE)

    # 表紙：暗背景＋右の青帯＋赤の縦線
    lay = L["Title Slide"]; set_bg(lay, INK)
    tmp = prs.slides.add_slide(L["Blank"])
    deco = [rect(tmp.shapes, 128, 380, 120, 12, BLUE, "cover-bar")]
    cf = tmp.shapes.add_textbox(px(128), px(128), px(800), px(40)); cf.name = "cover-confidential"
    cf.text_frame.margin_left = 0; cf.text_frame.word_wrap = True
    cf.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT
    r0 = cf.text_frame.paragraphs[0].add_run(); r0.text = "CONFIDENTIAL"; r0.font.size = Pt(12); r0.font.color.rgb = rgb(GRAY)
    deco.append(cf)
    for sh in deco:
        lay.shapes._spTree.insert(2, sh._element)
    sid = prs.slides._sldIdLst[0]; prs.part.drop_rel(sid.rId); prs.slides._sldIdLst.remove(sid)
    lp = phs(lay)
    place(lp["CENTER_TITLE"] if "CENTER_TITLE" in lp else lp["TITLE"], 128, 420, 1168, 260)
    style_ph(lp.get("CENTER_TITLE") or lp["TITLE"], 48, True, WHITE, anchor=MSO_ANCHOR.TOP)
    place(lp["SUBTITLE"], 128, 700, 1168, 120); style_ph(lp["SUBTITLE"], 18, False, GRAY, anchor=MSO_ANCHOR.TOP)
    for para in lp["SUBTITLE"].text_frame.paragraphs:
        para.level = 0
    for k, (x, y, w, h, al) in {"FOOTER": (128, 996, 1150, 24, PP_ALIGN.LEFT), "SLIDE_NUMBER": (1292, 996, 500, 24, PP_ALIGN.RIGHT)}.items():
        place(lp[k], x, y, w, h); style_ph(lp[k], 10, False, WHITE, al, MSO_ANCHOR.MIDDLE)
    if "DATE" in lp:
        place(lp["DATE"], 1100, 996, 150, 20)

    # セクション扉：青背景＋白
    lay = L["Section Header"]; set_bg(lay, BLUE)
    tmp = prs.slides.add_slide(L["Blank"])
    bar = rect(tmp.shapes, 128, 380, 120, 12, WHITE, "section-bar")
    lay.shapes._spTree.insert(2, bar._element)
    sid = prs.slides._sldIdLst[0]; prs.part.drop_rel(sid.rId); prs.slides._sldIdLst.remove(sid)
    lp = phs(lay)
    place(lp["TITLE"], 128, 420, 1664, 200); style_ph(lp["TITLE"], 48, True, WHITE, anchor=MSO_ANCHOR.TOP)
    tx = lp.get("BODY") or lp.get("TEXT")
    if tx is not None:
        place(tx, 128, 640, 1664, 120); style_ph(tx, 18, False, WHITE, anchor=MSO_ANCHOR.TOP)
    for k, (x, y, w, h, al) in {"FOOTER": (128, 996, 1150, 24, PP_ALIGN.LEFT), "SLIDE_NUMBER": (1292, 996, 500, 24, PP_ALIGN.RIGHT)}.items():
        place(lp[k], x, y, w, h); style_ph(lp[k], 10, False, WHITE, al, MSO_ANCHOR.MIDDLE)

    # ---- テーマ：色とフォント（図形はテーマ色参照で塗られる）
    cols = {"dk1": INK, "lt1": WHITE, "dk2": INK, "lt2": "EDEFF0", "accent1": BLUE, "accent2": RED,
            "accent3": "80B3DB", "accent4": GRAY, "accent5": "E5F0F8", "accent6": "FCE5E7", "hlink": BLUE, "folHlink": "80B3DB"}
    for rel in m.part.rels.values():
        if rel.reltype.endswith("/theme"):
            part = rel.target_part; root = etree.fromstring(part.blob)
            for c in root.find(f".//{A}clrScheme"):
                n = etree.QName(c).localname
                if n in cols:
                    for ch in list(c):
                        c.remove(ch)
                    etree.SubElement(c, f"{A}srgbClr", val=cols[n])
            for k in ("majorFont", "minorFont"):
                f = root.find(f".//{A}{k}")
                f.find(f"{A}latin").set("typeface", a.font)
                f.find(f"{A}ea").set("typeface", a.font)
            part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    ts = m._element.find(f"{P}txStyles/{P}titleStyle/{A}lvl1pPr")
    if ts is not None:
        ts.set("algn", "l")
        d = ts.find(f"{A}defRPr"); d.set("sz", "2800"); d.set("b", "1")
    prs.save(a.out)
    print("saved", a.out)


if __name__ == "__main__":
    main()
