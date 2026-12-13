"""deck.json（意味のパーツ）+ layout-catalog.json → 描画リスト（絶対座標 pt）。標準ライブラリのみ。

使い方: python layout_deck.py <deck.json> --catalog <catalog.json> -o <draw.json>
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from design import (STYLE, apply_style, ACCENT, ACCENT_TINT, GAP, LINE, MUTED, PAD, PANEL, RADIUS, SIZE, TEXT, WHITE,  # noqa
                    C, est_height, para, run, text_width_em)

IN = 72.0


def load_any(path):
    from miniyaml import load as yload
    p = Path(path)
    t = p.read_text(encoding="utf-8")
    if p.suffix.lower() in (".yaml", ".yml"):
        return yload(t)
    return json.loads(t)


class Ctx:
    def __init__(self, catalog):
        self.cat = catalog
        self.sw, self.sh = (v * IN for v in catalog["slide_size_in"])

    def layout(self, name):
        for l in self.cat["layouts"]:
            if l["name"] == name:
                return l
        for l in self.cat["layouts"]:
            if name.lower() in l["name"].lower():
                return l
        raise SystemExit(f"layout {name} not in catalog")

    def area(self, layout):
        a = layout["body_area"]
        x, y, w, h = a["left"] * IN, a["top"] * IN, a["width"] * IN, a["height"] * IN
        # 下端はフッター枠・フッター線に寄りすぎないよう少し詰める
        foot = [p for p in layout["placeholders"] if p["type"] in ("FOOTER", "SLIDE_NUMBER", "DATE")]
        if foot:
            limit = min(p["pos"][1] for p in foot) * IN - 0.25 * IN
            h = min(h, limit - y)
        return [x, y + 6, w, h - 6]


def shape(x, y, w, h, fill=None, line=None, lw=0.75, kind="rect", paras=None, align="l", anchor="t",
          inset=None, name=None, radius=RADIUS, dash=False):
    if STYLE["flat"] and kind == "round":
        kind = "rect"
    return {"k": "shape", "shape": kind, "x": x, "y": y, "w": w, "h": h, "fill": fill, "line": line, "lw": lw,
            "radius": radius, "dash": dash, "name": name,
            "text": {"paras": paras or [], "align": align, "anchor": anchor,
                     "inset": inset if inset is not None else [PAD, PAD, PAD, PAD]}}


def textbox(x, y, w, h, paras, align="l", anchor="t", name=None):
    s = shape(x, y, w, h, paras=paras, align=align, anchor=anchor, inset=[0, 0, 0, 0], name=name)
    s["k"] = "text"
    return s


# ------------------------------------------------------------------ parts
def place_block(area, block_h, bias=0.3):
    x, y, w, h = area
    return y + max(0.0, (h - block_h) * bias)


def part_lead(area, text):
    x, y, w, h = area
    th = est_height(text, SIZE["lead"], w - 14)
    if STYLE["flat"]:
        th = est_height(text, SIZE["lead"], w - 2 * PAD - 8) + 2 * PAD - 4
        return [shape(x, y, w, th, fill=ACCENT_TINT, kind="rect", anchor="m", inset=[PAD + 6, 4, PAD, 4], name="lead",
                      paras=[para(run(text, SIZE["lead"], True, TEXT))])], [x, y + th + GAP, w, h - th - GAP]
    items = [
        shape(x, y + 2, 4, th - 4, fill=ACCENT, kind="rect", name="lead-bar"),
        textbox(x + 14, y, w - 14, th, [para(run(text, SIZE["lead"], True, TEXT))], anchor="m", name="lead"),
    ]
    return items, [x, y + th + GAP, w, h - th - GAP]


def part_note(area, text):
    x, y, w, h = area
    th = est_height(text, SIZE["note"], w)
    return [textbox(x, y + h - th, w, th, [para(run(text, SIZE["note"], False, MUTED))], name="note")], \
        [x, y, w, h - th - 8]


def part_cards(area, spec, warn):
    x, y, w, h = area
    items = spec["items"]
    n = len(items)
    cols = n if n <= 4 else math.ceil(n / 2)
    rows = math.ceil(n / cols)
    cw = (w - GAP * (cols - 1)) / cols
    inner = cw - PAD * 2
    need = 0
    for it in items:
        hh = PAD + 4 + 8 + SIZE["small"] * 1.4 + est_height(it["title"], SIZE["h"], inner) + 6 + \
            est_height(it.get("body", ""), SIZE["body"], inner) + PAD
        need = max(need, hh)
    ch = max(need * 1.25, min(h / rows - GAP, h * 0.42 if rows == 1 else need))
    if need * rows + GAP * (rows - 1) > h:
        warn("cards: 文字量が多くカードに収まりません（本文を短く or 分割）")
    ch = min(ch, (h - GAP * (rows - 1)) / rows)
    top = place_block(area, ch * rows + GAP * (rows - 1), 0.3)
    out = []
    for i, it in enumerate(items):
        r, c = divmod(i, cols)
        cx, cy = x + c * (cw + GAP), top + r * (ch + GAP)
        out.append(shape(cx, cy, cw, ch, fill=PANEL, kind="rect", name=f"card{i+1}", inset=[PAD, PAD + 8, PAD, PAD],
                         paras=[para(run(f"{i+1:02d}", SIZE["small"], True, ACCENT)),
                                para(run(it["title"], SIZE["h"], True, TEXT), space_before=4),
                                para(run(it.get("body", ""), SIZE["body"], False, MUTED), space_before=6)]))
        if STYLE["stripes"]:
            out.append(shape(cx, cy, cw, 4, fill=ACCENT, kind="rect", name=f"card{i+1}-bar"))
    return out


def part_process(area, spec, warn):
    x, y, w, h = area
    steps = spec["steps"]
    n = len(steps)
    cw = (w - GAP * (n - 1)) / n
    d = 44
    need = d + 14 + max(est_height(s["title"], SIZE["h"], cw) + 6 + est_height(s.get("body", ""), SIZE["body"], cw)
                        for s in steps)
    if need > h:
        warn("process: 文字量が多すぎます")
    top = place_block(area, need, 0.4)
    out = [{"k": "line", "x1": x + d / 2, "y1": top + d / 2, "x2": x + (n - 1) * (cw + GAP) + d / 2,
            "y2": top + d / 2, "color": LINE, "lw": 1.5, "arrow": False, "name": "process-line"}]
    for i, s in enumerate(steps):
        sx = x + i * (cw + GAP)
        out.append(shape(sx, top, d, d, fill=ACCENT, kind="oval", align="c", anchor="m", inset=[0, 0, 0, 0],
                         name=f"step{i+1}-no", paras=[para(run(i + 1, 16, True, WHITE), align="c")]))
        out.append(textbox(sx, top + d + 14, cw - 6, need - d - 14, [
            para(run(s["title"], SIZE["h"], True, TEXT)),
            para(run(s.get("body", ""), SIZE["body"], False, MUTED), space_before=6)], name=f"step{i+1}"))
    return out


def part_compare(area, spec, warn):
    x, y, w, h = area
    mid = 44
    pw = (w - mid) / 2
    hh = 40
    bodies = []
    for side in ("left", "right"):
        its = spec[side]["items"]
        bodies.append(sum(est_height(t, SIZE["body"] + 1, pw - PAD * 2 - 14) + 8 for t in its) + PAD * 2)
    bh = max(max(bodies), h * 0.45)
    if hh + bh > h:
        warn("compare: 文字量が多すぎます")
    top = place_block(area, hh + bh, 0.15)
    out = []
    for i, side in enumerate(("left", "right")):
        sx = x + i * (pw + mid)
        col = C("dark2", 0.45) if i == 0 else ACCENT
        out.append(shape(sx, top, pw, hh, fill=col, kind="rect", anchor="m", inset=[PAD, 0, PAD, 0],
                         name=f"{side}-head", paras=[para(run(spec[side]["label"], 16, True, WHITE))]))
        out.append(shape(sx, top + hh, pw, bh, fill=PANEL if i == 0 else ACCENT_TINT, kind="rect",
                         name=f"{side}-body", inset=[PAD, PAD, PAD, PAD],
                         paras=[para(run(t, SIZE["body"] + 1, False, TEXT), bullet=True, space_before=0 if j == 0 else 8)
                                for j, t in enumerate(spec[side]["items"])]))
    out.append(shape(x + pw + 10, top + hh + bh / 2 - 14, mid - 20, 28, fill=ACCENT, kind="chevron",
                     name="compare-arrow", inset=[0, 0, 0, 0]))
    return out


def part_kpi(area, spec, warn):
    x, y, w, h = area
    its = spec["items"]
    n = len(its)
    cw = (w - GAP * (n - 1)) / n
    th = PAD * 2 + SIZE["kpi"] * 1.25 + SIZE["h"] * 1.4 + max(est_height(i.get("note", ""), SIZE["small"], cw - PAD * 2) for i in its) + 8
    top = place_block(area, th, 0.3)
    out = []
    for i, it in enumerate(its):
        cx = x + i * (cw + GAP)
        out.append(shape(cx, top, cw, th, fill=PANEL, kind="rect", name=f"kpi{i+1}", inset=[PAD + 4, PAD, PAD, PAD],
                         paras=[para(run(it["value"], SIZE["kpi"], True, ACCENT), run(" " + it.get("unit", ""), SIZE["kpi_unit"], True, ACCENT)),
                                para(run(it["label"], SIZE["h"], True, TEXT), space_before=2),
                                para(run(it.get("note", ""), SIZE["small"], False, MUTED), space_before=6)]))
        if STYLE["stripes"]:
            out.append(shape(cx, top, 4, th, fill=ACCENT, kind="rect", name=f"kpi{i+1}-bar"))
    return out


def part_table(area, spec, warn):
    x, y, w, h = area
    header, rows = spec.get("header", []), spec["rows"]
    allrows = ([header] if header else []) + rows
    ncol = max(len(r) for r in allrows)
    lens = [max(text_width_em(str(r[c])) if c < len(r) else 0 for r in allrows) + 2 for c in range(ncol)]
    cw = spec.get("col_widths") or [l / sum(lens) for l in lens]
    heights = []
    for r in allrows:
        heights.append(max(est_height(str(v), SIZE["table"], cw[c] * w - 20) for c, v in enumerate(r)) + 18)
    th = sum(heights)
    if th > h:
        warn("table: 行が多すぎます（分割を検討）")
    return [{"k": "table", "x": x, "y": y, "w": w, "row_h": heights, "col_w": cw, "rows": allrows,
             "header": bool(header), "size": SIZE["table"], "head_fill": ACCENT_TINT if STYLE["flat"] else C("dark2"), "head_text": TEXT if STYLE["flat"] else WHITE,
             "band_fill": PANEL, "fill": WHITE, "text": TEXT, "name": "table"}]


def part_bullets(area, spec, warn):
    return []  # 本文プレースホルダーに入れる（render 側）


def part_explain(area, items, warn):
    """図の右側に置く番号つき説明（図=構造、文章=説明、の分離）。"""
    x, y, w, h = area
    out, cy = [], y
    for it in items:
        n, text = it["n"], it["text"]
        th = est_height(text, SIZE["body"], w - 34) + 6
        out.append(shape(x, cy + 2, 22, 22, fill=ACCENT, kind="oval", align="c", anchor="m", inset=[0, 0, 0, 0],
                         name=f"explain{n}-no", paras=[para(run(n, 12, True, WHITE), align="c")]))
        out.append(textbox(x + 32, cy, w - 32, th, [para(run(text, SIZE["body"], False, TEXT))], name=f"explain{n}"))
        cy += max(th, 26) + 12
    if cy - 12 > y + h:
        warn("diagram: 右側の説明が長すぎます（短く or 分割）")
    return out


def part_diagram(area, spec, warn, base):
    d = spec["diagram"] if "diagram" in spec else load_any(base / spec["src"])
    x, y, w, h = area
    out = []
    if spec.get("explain"):
        ew = max(w * 0.30, 250)
        out += part_explain([x + w - ew, y, ew, h], spec["explain"], warn)
        w = w - ew - GAP * 1.5
        area = [x, y, w, h]
    groups = d.get("groups", [])
    members = {g["id"]: [n for n in d["nodes"] if n.get("group") == g["id"]] for g in groups}
    groups = [g for g in groups if members[g["id"]]]
    ng = len(groups)
    gw = (w - GAP * (ng - 1)) / ng
    head, gpad, ngap = 34, 14, 12
    nh_of = lambda n: 40 + (16 if n.get("sub") else 0)  # noqa
    gh = max(head + sum(nh_of(n) for n in members[g["id"]]) + ngap * (len(members[g["id"]]) - 1) + gpad for g in groups)
    band = d.get("band")
    bandh = 34 if band else 0
    total = gh + (12 + bandh if band else 0)
    if total > h:
        warn("diagram: 本文エリアに収まりません（ノードを減らす）")
    top = place_block(area, total, 0.25)
    gx, badges = {}, []
    for i, g in enumerate(groups):
        X = x + i * (gw + GAP)
        gx[g["id"]] = (X, gw)
        out.append(shape(X, top, gw, gh, fill=PANEL, kind="round", radius=0.04, name=f"group:{g['id']}",
                         inset=[gpad, 10, gpad, 0], paras=[para(run(g.get("label", ""), SIZE["group"], True, MUTED))]))
        m = members[g["id"]]
        content = sum(nh_of(n) for n in m) + ngap * (len(m) - 1)
        ny = top + head + (gh - head - gpad - content) / 2
        for n in m:
            nh = nh_of(n)
            typ = n.get("type", "box")
            emph = n.get("emphasis")
            fill = ACCENT_TINT if typ == "storage" else WHITE
            line = ACCENT if emph else (None if typ == "storage" else LINE)
            ps = [para(run(n["label"], SIZE["node"], True, TEXT if typ != "external" else C("dark2", 0.2)), align="c")]
            if n.get("sub"):
                ps.append(para(run(n["sub"], SIZE["node_sub"], False, MUTED), align="c"))
            out.append(shape(X + gpad, ny, gw - gpad * 2, nh, fill=fill, line=line, lw=2.25 if emph else 0.75,
                             kind="round", radius=0.12, align="c", anchor="m", inset=[6, 2, 6, 2],
                             name=f"node:{n['id']}", paras=ps, dash=(typ == "external")))
            n["_r"] = (X + gpad, ny, gw - gpad * 2, nh, g["id"])
            if n.get("callout"):
                badges.append((n["callout"], X + gpad - 8, ny - 8, n["id"]))
            ny += nh + ngap
    nodes = {n["id"]: n["_r"] for n in d["nodes"] if "_r" in n}
    for e in d.get("edges", []):
        if e["from"] not in nodes or e["to"] not in nodes:
            continue
        a, b = nodes[e["from"]], nodes[e["to"]]
        if a[4] == b[4]:
            fi, ti, kind = (2, 0, "straight") if b[1] > a[1] else (0, 2, "straight")
        else:
            fi, ti, kind = 3, 1, "elbow"
        out.append({"k": "connector", "from": f"node:{e['from']}", "from_idx": fi, "to": f"node:{e['to']}",
                    "to_idx": ti, "type": kind, "color": C("dark2", 0.4), "lw": 1.25, "arrow": True,
                    "name": f"edge:{e['from']}->{e['to']}"})
    for n, bx, by, nid in badges:
        out.append(shape(bx, by, 20, 20, fill=ACCENT, kind="oval", align="c", anchor="m", inset=[0, 0, 0, 0],
                         name=f"callout:{nid}", paras=[para(run(n, 11, True, WHITE), align="c")]))
    if band:
        xs = [gx[g] for g in band["across"] if g in gx]
        bx = xs[0][0]
        bw = xs[-1][0] + xs[-1][1] - bx
        out.append(shape(bx, top + gh + 12, bw, bandh, fill=C("dark2"), kind="round", radius=0.2, align="c",
                         anchor="m", inset=[8, 0, 8, 0], name="band",
                         paras=[para(run(band["label"], SIZE["node"], True, WHITE), align="c")]))
    return out


def part_bars(area, spec, warn):
    """棒グラフ（図形で描くので PowerPoint 側でも同じ見た目）。items=[{label,value,text?,hl?}]、aside=右に置く要点カード。"""
    x, y, w, h = area
    aside = spec.get("aside") or []
    cw = w * 0.58 if aside else w
    its = spec["items"]
    n = len(its)
    vmax = max(float(i["value"]) for i in its) * 1.0
    title_h = est_height(spec.get("title", ""), SIZE["small"], cw) + 6 if spec.get("title") else 0
    base_y = y + h - 26
    top_y = y + title_h + 30
    ph = base_y - top_y
    gap = 14
    bw = (cw - gap * (n + 1)) / n
    out = [shape(x, y, cw, h, fill=PANEL, kind="rect", name="bars-panel")]
    if spec.get("title"):
        out.append(textbox(x + 14, y + 10, cw - 28, title_h, [para(run(spec["title"], SIZE["small"], True, MUTED))], name="bars-title"))
    for i, it in enumerate(its):
        v = float(it["value"])
        bh = max(3.0, ph * v / vmax)
        bx = x + gap + i * (bw + gap)
        hl = it.get("hl")
        out.append(shape(bx, base_y - bh, bw, bh, fill=ACCENT if hl else C("accent1", 0.6), kind="rect", name=f"bar{i+1}"))
        out.append(textbox(bx - 6, base_y - bh - 22, bw + 12, 20,
                           [para(run(it.get("text", f"{v:,.0f}"), SIZE["small"] + 1, True, TEXT if hl else MUTED), align="c")], align="c", name=f"bar{i+1}-v"))
        out.append(textbox(bx - 6, base_y + 4, bw + 12, 18, [para(run(it["label"], SIZE["small"], False, MUTED), align="c")], align="c", name=f"bar{i+1}-l"))
    if aside:
        ax = x + cw + GAP
        aw = w - cw - GAP
        m = len(aside)
        ah = (h - GAP * (m - 1)) / m
        for j, a in enumerate(aside):
            ay = y + j * (ah + GAP)
            if est_height(a.get("body", ""), SIZE["body"], aw - PAD * 2 - 4) + est_height(a["title"], SIZE["h"], aw - PAD * 2 - 4) + PAD * 2 > ah:
                warn("bars: 右カードの文字量が多すぎます")
            out.append(shape(ax, ay, aw, ah, fill=ACCENT_TINT, kind="rect", name=f"aside{j+1}", inset=[PAD + 6, PAD, PAD, PAD], anchor="m",
                             paras=[para(run(a["title"], SIZE["h"], True, TEXT)), para(run(a.get("body", ""), SIZE["body"], False, MUTED), space_before=4)]))
            if STYLE["stripes"]:
                out.append(shape(ax, ay, 4, ah, fill=ACCENT, kind="rect", name=f"aside{j+1}-bar"))
    return out


PARTS = {"cards": part_cards, "process": part_process, "compare": part_compare, "kpi": part_kpi,
         "table": part_table, "bullets": part_bullets, "bars": part_bars}


def build(deck, catalog, base):
    apply_style(deck.get("style"))
    ctx = Ctx(catalog)
    out = {"template": deck.get("template"), "output": deck["output"], "footer": deck.get("footer"),
           "show_date": deck.get("show_date", False), "slides": [], "warnings": []}
    for i, s in enumerate(deck["slides"], 1):
        v = s.get("visual") or {}
        vt = v.get("type")
        default = "Title Slide" if s.get("subtitle") and not vt else ("Title and Content" if vt == "bullets" else "Title Only")
        lay = ctx.layout(s.get("layout", default))
        warn = lambda m, i=i: out["warnings"].append(f"S{i}: {m}")  # noqa
        area = ctx.area(lay)
        items = []
        if s.get("lead"):
            it, area = part_lead(area, s["lead"]); items += it
        if s.get("note"):
            it, area = part_note(area, s["note"]); items += it
        ph = {"title": s.get("title"), "subtitle": s.get("subtitle")}
        if vt == "bullets":
            ph["body"] = v["items"]
            ph["body_box"] = area
        elif vt == "diagram":
            items += part_diagram(area, v, warn, base)
        elif vt:
            items += PARTS[vt](area, v, warn)
        out["slides"].append({"layout": lay["name"], "ph": ph, "items": items, "notes": s.get("notes", "")})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deck")
    ap.add_argument("--catalog", required=True)
    ap.add_argument("-o", "--output", required=True)
    a = ap.parse_args()
    deck = load_any(a.deck)
    res = build(deck, json.loads(Path(a.catalog).read_text(encoding="utf-8")), Path(a.deck).resolve().parent)
    Path(a.output).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for w in res["warnings"]:
        print("WARN", w)
    print(a.output)


if __name__ == "__main__":
    main()
