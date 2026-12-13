"""slides.md ＋ views ＋ models ＋ facts → deck.json（LLM を使わない機械変換）。

使い方: python scripts/render/build_deck.py <案件フォルダ> <成果物フォルダ名 例 D1_databricks-intro> [--out 2_silver_build/D1/deck.json]

- slides.md の各スライド YAML を deck.json 形式に変換し、図ビューはモデルから解決して展開する。
- 事実の根拠（facts: [F-ID]）を各スライドに引き継ぐ。ここでは検査せず lint_deck.py が行う。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from specio import find_up, parse_slides_md, read_yaml  # noqa: E402

KIND2TYPE = {"external": "external", "storage": "storage", "store": "storage", "user": "user"}


def resolve_view(view_id: str, spec_dir: Path, proj: Path) -> tuple[dict, dict]:
    """views/<id>.yaml（＋2_silver_knowledge/models）→ layout_deck が描ける diagram 辞書。戻り値: (diagram, 使った事実IDの集合info)"""
    v = read_yaml(spec_dir / "views" / f"{view_id}.yaml")
    if v.get("model"):
        model = read_yaml(proj / "2_silver_knowledge" / "models" / f"{v['model']}.yaml")
    else:
        model = {"layers": v.get("layers_def", []), "entities": v.get("entities", []),
                 "relations": v.get("relations", [])}
    ents = {e["id"]: dict(e) for e in model.get("entities", [])}
    rels = [dict(r) for r in model.get("relations", [])]
    layer_def = {l["id"]: l for l in model.get("layers", [])}

    include = v.get("include")
    if include is None:
        include = [i for i, e in ents.items() if e.get("status", "active") == "active"]
    include = [i for i in include if i in ents]
    # 統合（merge）
    alias = {}
    for m in v.get("merge", []) or []:
        new = dict(m["as"])
        new.setdefault("layer", ents[m["ids"][0]].get("layer"))
        new["facts"] = sorted({f for i in m["ids"] if i in ents for f in ents[i].get("facts", [])})
        ents[new["id"]] = new
        for i in m["ids"]:
            alias[i] = new["id"]
        first = min((include.index(i) for i in m["ids"] if i in include), default=None)
        include = [i for i in include if i not in m["ids"]]
        if first is not None:
            include.insert(first, new["id"])
    amap = lambda i: alias.get(i, i)  # noqa: E731
    shown = set(include)

    layers = v.get("layers") or []
    if not layers:
        seen = []
        for i in include:
            ly = ents[i].get("layer")
            if ly not in seen:
                seen.append(ly)
        layers = seen
    groups = []
    for ly in layers:
        if isinstance(ly, dict):
            groups.append({"id": ly["id"], "label": ly.get("label", "")})
        else:
            groups.append({"id": ly, "label": layer_def.get(ly, {}).get("label", ly)})
    relabel = v.get("relabel", {}) or {}
    callouts = v.get("callouts", {}) or {}
    emphasis = set(v.get("emphasis", []) or [])
    nodes = []
    for i in include:
        e = ents[i]
        nodes.append({"id": i, "label": relabel.get(i, e.get("label", i)), "group": e.get("layer"),
                      "type": KIND2TYPE.get(e.get("kind"), "box"),
                      "sub": e.get("sub"), "callout": callouts.get(i), "emphasis": i in emphasis})
    edges, seen, facts = [], set(), set()
    hide = {tuple(x) for x in (v.get("hide_edges") or [])}
    for r in rels:
        if r.get("status", "active") != "active" and not v.get("show_deprecated"):
            continue
        a, b = amap(r["from"]), amap(r["to"])
        if a == b or a not in shown or b not in shown or (a, b) in seen or (r["from"], r["to"]) in hide:
            continue
        seen.add((a, b))
        edges.append({"from": a, "to": b, "label": r.get("label")})
        facts.update(r.get("facts", []) or [])
    for i in include:
        facts.update(ents[i].get("facts", []) or [])
    d = {"groups": groups, "nodes": nodes, "edges": edges, "type": v.get("type")}
    if v.get("band"):
        d["band"] = v["band"]
    return d, {"facts": sorted(facts), "message": v.get("message"), "type": v.get("type")}


def compile_deck(proj: Path, dn: str, templates: Path | None = None) -> dict:
    spec_dir = proj / "2_silver_storyboard" / dn
    meta, slides = parse_slides_md(spec_dir / "slides.md")
    out = {"template": None, "footer": meta.get("footer"), "show_date": meta.get("show_date", False),
           "deliverable": dn, "style": meta.get("style"), "slides": []}
    tpl = meta.get("template")
    if tpl:
        tdir = templates or find_up(proj, "_shared/templates")
        out["template"] = str((Path(tdir) / tpl).resolve())
        out["catalog"] = str((Path(tdir) / (Path(tpl).stem + ".layout-catalog.json")).resolve())
    for s in slides:
        item = {"id": s["_id"], "heading": s["_heading"]}
        for k in ("layout", "title", "subtitle", "notes", "note", "facts", "structural", "inferred", "gradient", "animate", "eyebrow"):
            if k in s:
                item[k] = s[k]
        if s.get("message") and s.get("show_message", True) and not s.get("subtitle"):
            item["lead"] = s["message"]
        if s.get("message"):
            item["message"] = s["message"]
        vis = s.get("visual")
        if vis:
            vis = dict(vis)
            if vis.get("type") == "diagram" and vis.get("view"):
                d, info = resolve_view(vis["view"], spec_dir, proj)
                vis["diagram"] = d
                item["view"] = {"id": vis["view"], **info}
            if vis.get("type") == "cards":
                items = []
                for ci in vis.get("items", []):
                    ci = dict(ci)
                    if ci.get("image"):
                        ip = (proj / "1_bronze_inputs" / ci["image"]).resolve()
                        ci["image"] = str(ip) if ip.exists() else None
                    items.append(ci)
                vis["items"] = items
            item["visual"] = vis
        out["slides"].append(item)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("deliverable")
    ap.add_argument("--out")
    ap.add_argument("--templates")
    a = ap.parse_args()
    proj = Path(a.project).resolve()
    deck = compile_deck(proj, a.deliverable, Path(a.templates) if a.templates else None)
    dn_short = a.deliverable.split("_")[0]
    out = Path(a.out) if a.out else proj / "2_silver_build" / dn_short / "deck.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(deck, ensure_ascii=False, indent=1), encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
