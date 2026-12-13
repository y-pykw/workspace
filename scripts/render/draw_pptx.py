"""描画リスト(draw.json) → pptx（python-pptx バックエンド。ロジックは持たない）。

使い方: python draw_pptx.py <draw.json> --base <dir>
"""
import argparse
import copy
import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE, PP_PLACEHOLDER
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Pt

THEME = {"accent1": MSO_THEME_COLOR.ACCENT_1, "accent2": MSO_THEME_COLOR.ACCENT_2,
         "accent3": MSO_THEME_COLOR.ACCENT_3, "accent4": MSO_THEME_COLOR.ACCENT_4,
         "accent5": MSO_THEME_COLOR.ACCENT_5, "accent6": MSO_THEME_COLOR.ACCENT_6,
         "dark1": MSO_THEME_COLOR.TEXT_1, "light1": MSO_THEME_COLOR.BACKGROUND_1,
         "dark2": MSO_THEME_COLOR.TEXT_2, "light2": MSO_THEME_COLOR.BACKGROUND_2}
SHAPES = {"rect": MSO_SHAPE.RECTANGLE, "round": MSO_SHAPE.ROUNDED_RECTANGLE, "oval": MSO_SHAPE.OVAL,
          "chevron": MSO_SHAPE.CHEVRON, "pentagon": MSO_SHAPE.PENTAGON}
ALIGN = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}
ANCHOR = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}
TITLE_T = {PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE}


def color(cf, c):
    if c is None:
        return
    if isinstance(c, str):
        cf.rgb = RGBColor.from_string(c.lstrip("#"))
    else:
        cf.theme_color = THEME[c["theme"]]
        if c.get("b"):
            cf.brightness = c["b"]


def fill_text(tf, t):
    tf.word_wrap = True
    l, tp, r, b = t.get("inset", [0, 0, 0, 0])
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = Pt(l), Pt(tp), Pt(r), Pt(b)
    tf.vertical_anchor = ANCHOR[t.get("anchor", "t")]
    paras = t.get("paras", [])
    for i, pd in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = ALIGN[pd.get("align") or t.get("align", "l")]
        if pd.get("space_before"):
            p.space_before = Pt(pd["space_before"])
        runs = pd["runs"]
        if pd.get("bullet"):
            runs = [dict(runs[0], t="• " + runs[0]["t"])] + runs[1:]
        for rd in runs:
            r = p.add_run()
            r.text = rd["t"]
            r.font.size = Pt(rd["size"])
            r.font.bold = rd.get("bold", False)
            color(r.font.color, rd.get("color"))


def add_arrow(line_owner):
    ln = line_owner.line._get_or_add_ln()
    tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
    ln.append(tail)


def draw(slide, it, named):
    k = it["k"]
    if k in ("shape", "text"):
        if k == "text":
            s = slide.shapes.add_textbox(Pt(it["x"]), Pt(it["y"]), Pt(it["w"]), Pt(it["h"]))
        else:
            s = slide.shapes.add_shape(SHAPES[it["shape"]], Pt(it["x"]), Pt(it["y"]), Pt(it["w"]), Pt(it["h"]))
            st = s._element.find(qn("p:style"))
            if st is not None:
                s._element.remove(st)
            if it["shape"] == "round":
                s.adjustments[0] = it.get("radius", 0.06)
            if it.get("grad"):
                g = it["grad"]
                s.fill.gradient(); s.fill.gradient_angle = g.get("angle", 90)
                color(s.fill.gradient_stops[0].color, g["from"]); color(s.fill.gradient_stops[1].color, g["to"])
            elif it.get("fill"):
                s.fill.solid(); color(s.fill.fore_color, it["fill"])
            else:
                s.fill.background()
            if it.get("line"):
                color(s.line.color, it["line"]); s.line.width = Pt(it.get("lw", 0.75))
                if it.get("dash"):
                    s.line.dash_style = 4
            else:
                s.line.fill.background()
        if it.get("text"):
            fill_text(s.text_frame, it["text"])
        if it.get("name"):
            s.name = it["name"]; named[it["name"]] = s
    elif k == "image":
        if not it.get("path") or not Path(it["path"]).exists():
            return
        pic = slide.shapes.add_picture(it["path"], 0, 0)
        sc = min(Pt(it["w"]) / pic.width, Pt(it["h"]) / pic.height)
        pic.width, pic.height = int(pic.width * sc), int(pic.height * sc)
        pic.left = int(Pt(it["x"]) + (Pt(it["w"]) - pic.width) / 2); pic.top = int(Pt(it["y"]) + (Pt(it["h"]) - pic.height) / 2)
        pic.name = it.get("name", "image")
    elif k == "line":
        c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(it["x1"]), Pt(it["y1"]), Pt(it["x2"]), Pt(it["y2"]))
        color(c.line.color, it["color"]); c.line.width = Pt(it["lw"])
        if it.get("arrow"):
            add_arrow(c)
        st = c._element.find(qn("p:style"))
        if st is not None:
            c._element.remove(st)
        if it.get("name"):
            c.name = it["name"]
    elif k == "connector":
        a, b = named[it["from"]], named[it["to"]]
        kind = MSO_CONNECTOR.ELBOW if it["type"] == "elbow" else MSO_CONNECTOR.STRAIGHT
        c = slide.shapes.add_connector(kind, 0, 0, 0, 0)
        c.begin_connect(a, it["from_idx"]); c.end_connect(b, it["to_idx"])
        color(c.line.color, it["color"]); c.line.width = Pt(it["lw"])
        if it.get("arrow"):
            add_arrow(c)
        c.name = it.get("name", c.name)
        st = c._element.find(qn("p:style"))
        if st is not None:
            c._element.remove(st)
    elif k == "table":
        rows, rh, cw = it["rows"], it["row_h"], it["col_w"]
        gf = slide.shapes.add_table(len(rows), len(cw), Pt(it["x"]), Pt(it["y"]), Pt(it["w"]), Pt(sum(rh)))
        tbl = gf.table
        tblPr = tbl._tbl.tblPr
        tblPr.set("firstRow", "0"); tblPr.set("bandRow", "0")
        for j, f in enumerate(cw):
            tbl.columns[j].width = Pt(it["w"] * f)
        for i, r in enumerate(rows):
            tbl.rows[i].height = Pt(rh[i])
            head = it["header"] and i == 0
            for j in range(len(cw)):
                cell = tbl.cell(i, j)
                cell.fill.solid()
                color(cell.fill.fore_color, it["head_fill"] if head else (it["band_fill"] if i % 2 == 0 else it["fill"]))
                cell.margin_left = cell.margin_right = Pt(10)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                tf = cell.text_frame
                tf.text = str(r[j]) if j < len(r) else ""
                for p in tf.paragraphs:
                    for run in p.runs:
                        run.font.size = Pt(it["size"]); run.font.bold = head or j == 0
                        color(run.font.color, it["head_text"] if head else it["text"])
        gf.name = it.get("name", "table")


P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"


def add_rise_animation(slide):
    """各図形を 前の動作の後に フェード＋下からせり上がり で順に出す（timing XML を直接生成）。
    PowerPoint 実機での確認が必要。"""
    from lxml import etree
    ids = [sh.shape_id for sh in slide.shapes
           if not sh.is_placeholder and sh._element.tag in (qn("p:sp"), qn("p:pic"), qn("p:graphicFrame"))]
    if not ids:
        return
    n = [2]

    def nid():
        n[0] += 1
        return n[0]
    pars = []
    for sid in ids:
        a, b, c, e, f = nid(), nid(), nid(), nid(), nid()
        tgt = f'<p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl>'
        pars.append(f"""<p:par><p:cTn id="{a}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>
<p:par><p:cTn id="{b}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
<p:par><p:cTn id="{c}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" nodeType="afterEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
<p:set><p:cBhvr><p:cTn id="{e}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>{tgt}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>
<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{f}" dur="500"/>{tgt}</p:cBhvr></p:animEffect>
<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{nid()}" dur="500" fill="hold"/>{tgt}<p:attrNameLst><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst><p:tav tm="0"><p:val><p:strVal val="#ppt_y+0.05"/></p:val></p:tav><p:tav tm="100000"><p:val><p:strVal val="#ppt_y"/></p:val></p:tav></p:tavLst></p:anim>
</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>""")
    xml = f"""<p:timing xmlns:p="{P_NS}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>
<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{''.join(pars)}</p:childTnLst></p:cTn>
<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>
<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>
</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>"""
    slide._element.append(etree.fromstring(xml))


def remove_all_slides(prs):
    lst = prs.slides._sldIdLst
    for sid in list(lst):
        prs.part.drop_rel(sid.rId); lst.remove(sid)


def build(d, base):
    prs = Presentation(str(base / d["template"]))
    remove_all_slides(prs)
    layouts = {l.name: l for m in prs.slide_masters for l in m.slide_layouts}
    for s in d["slides"]:
        lay = layouts[s["layout"]]
        slide = prs.slides.add_slide(lay)
        want = {PP_PLACEHOLDER.FOOTER, PP_PLACEHOLDER.SLIDE_NUMBER} | ({PP_PLACEHOLDER.DATE} if d.get("show_date") else set())
        for p in lay.placeholders:
            if p.placeholder_format.type in want:
                el = copy.deepcopy(p._element)
                if p.placeholder_format.type == PP_PLACEHOLDER.SLIDE_NUMBER and not list(el.iter(qn("a:fld"))):
                    txb = el.find(qn("p:txBody"))
                    for a_p in txb.findall(qn("a:p")):
                        txb.remove(a_p)
                    a_p = txb.makeelement(qn("a:p"), {})
                    fld = a_p.makeelement(qn("a:fld"), {"id": "{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}", "type": "slidenum"})
                    t = fld.makeelement(qn("a:t"), {}); t.text = "‹#›"; fld.append(t); a_p.append(fld); txb.append(a_p)
                slide.shapes._spTree.append(el)
        used = set()
        ph = s["ph"]
        for p in list(slide.placeholders):
            t = p.placeholder_format.type
            if p.placeholder_format.idx == 13:
                if ph.get("eyebrow"):
                    p.text_frame.text = ph["eyebrow"]; used.add(p.shape_id)
            elif t in TITLE_T and ph.get("title"):
                p.text_frame.text = ph["title"].replace("**", ""); used.add(p.shape_id)
            elif t == PP_PLACEHOLDER.SUBTITLE and ph.get("subtitle"):
                p.text_frame.text = ph["subtitle"]; used.add(p.shape_id)
            elif t == PP_PLACEHOLDER.FOOTER:
                if d.get("footer"):
                    p.text_frame.text = d["footer"]
                used.add(p.shape_id)
            elif t in (PP_PLACEHOLDER.SLIDE_NUMBER, PP_PLACEHOLDER.DATE):
                used.add(p.shape_id)
            elif ph.get("body") and p.shape_id not in used and t in (PP_PLACEHOLDER.BODY, PP_PLACEHOLDER.OBJECT):
                x, y, w, h = ph["body_box"]
                p.left, p.top, p.width, p.height = Pt(x), Pt(y), Pt(w), Pt(h)
                tf = p.text_frame; tf.clear()
                for i, b in enumerate(ph["body"]):
                    para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                    if isinstance(b, str):
                        b = {"text": b}
                    para.level = b.get("level", 0)
                    for j, seg in enumerate(b["text"].split("**")):
                        if seg == "":
                            continue
                        rr = para.add_run(); rr.text = seg
                        if j % 2:
                            rr.font.bold = True; rr.font.color.theme_color = THEME["accent1"]
                    if i:
                        para.space_before = Pt(10)
                used.add(p.shape_id)
        for p in list(slide.placeholders):
            if p.shape_id not in used:
                p._element.getparent().remove(p._element)
        named = {}
        for it in s["items"]:
            draw(slide, it, named)
        if s.get("animate") == "rise":
            add_rise_animation(slide)
        if s.get("notes"):
            slide.notes_slide.notes_text_frame.text = s["notes"]
    out = base / d["output"]
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("draw")
    ap.add_argument("--base", default=".")
    a = ap.parse_args()
    print(build(json.loads(Path(a.draw).read_text(encoding="utf-8")), Path(a.base).resolve()))
