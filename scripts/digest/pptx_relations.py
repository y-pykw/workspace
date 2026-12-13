"""PPTX の1スライドから「構成要素と関係」の下書き（model YAML）を機械生成する（digest の図の下書き用）。標準ライブラリのみ。

使い方:
    python scripts/digest/extract_pptx.py 1_bronze_inputs/a.pptx -o 2_silver_build/a.json        # まず構造抽出
    python scripts/digest/pptx_relations.py 2_silver_build/a.json --slide 1 [-o 2_silver_digest/models/a-p1.draft.yaml]

出力は「原本の図が何を表していたか」の下書き。Claude は画像と見比べて、
 - 向き・状態（廃止など）・層の名前・抜けを直し、2_silver_knowledge/models/<名前>.yaml に統合する。
機械が拾うもの: テキストを持つ図形＝要素 / コネクタの接続＝関係 / 他の図形を囲む大きな図形＝層の候補。
機械が拾えないもの: 矢印の向き（begin→end を仮定）、意味、古さ。→ 必ず目視で確認する。
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

STORE_HINT = re.compile(r"can|cylinder|disk|database|magnetic", re.I)


def flatten(shapes):
    for s in shapes:
        yield s
        yield from flatten(s.get("children", []))


def text_of(s) -> str:
    return " ".join(p["text"] for p in s.get("paragraphs", [])).strip()


def contains(a, b, tol=0.02) -> bool:
    ax, ay, aw, ah = a["pos"]
    bx, by, bw, bh = b["pos"]
    return ax - tol <= bx and ay - tol <= by and ax + aw + tol >= bx + bw and ay + ah + tol >= by + bh and a is not b


def slug(label: str, fallback: str, used: set) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
    s = s if s else fallback
    base, n = s, 2
    while s in used:
        s, n = f"{base}-{n}", n + 1
    used.add(s)
    return s


def q(v: str) -> str:
    return json.dumps(v, ensure_ascii=False)


def draft(slide: dict) -> str:
    shapes = [s for s in flatten(slide["shapes"]) if "pos" in s]
    conns = [s for s in shapes if s.get("connects")]
    boxes = [s for s in shapes if not s.get("connects") and not s.get("children") and s.get("pos")[2] and s.get("pos")[3]]
    labelled_all = [s for s in boxes if text_of(s) and not s.get("placeholder")]
    notes = [s for s in labelled_all if text_of(s).startswith(("※", "注"))]
    labelled = [s for s in labelled_all if s not in notes]
    unlabeled = [s for s in boxes if not text_of(s) and not s.get("placeholder")]
    # 囲み（層の候補）：他の図形を2つ以上含む図形
    cont = [c for c in labelled + unlabeled if sum(contains(c, o) for o in labelled if o is not c) >= 2]
    # 全要素を囲む1枚だけの大きな図形は「背景」なので層にしない
    cont = [c for c in cont if sum(contains(c, o) for o in labelled if o is not c) < len(labelled) - 1 or len(cont) > 1]
    ents = [s for s in labelled if s not in cont]
    used: set = set()
    ids = {}
    for s in ents:
        ids[s["id"]] = slug(text_of(s), f"n{s['id']}", used)
    layer_ids = {}
    for c in cont:
        layer_ids[c["id"]] = slug(text_of(c) or f"layer{c['id']}", f"layer{c['id']}", used)

    def layer_of(s):
        inside = [c for c in cont if contains(c, s)]
        if not inside:
            return None
        return layer_ids[min(inside, key=lambda c: c["pos"][2] * c["pos"][3])["id"]]

    out = ["# 自動下書き（要確認）。矢印の向きは begin→end を仮定。意味・状態(status: active/廃止)・層の名前は目視で直すこと。",
           "layers:"]
    for c in cont:
        out.append(f"  - {{id: {layer_ids[c['id']]}, label: {q(text_of(c) or '（名前なし・要確認）')}}}")
    out.append("entities:")
    for s in ents:
        kind = "store" if STORE_HINT.search(s.get("name", "")) else ""
        ly = layer_of(s)
        parts = [f"id: {ids[s['id']]}", f"label: {q(text_of(s))}"]
        if ly:
            parts.append(f"layer: {ly}")
        if kind:
            parts.append(f"kind: {kind}")
        out.append("  - {" + ", ".join(parts) + "}")
    out.append("relations:")
    skipped = 0
    for c in conns:
        a, b = c["connects"].get("from"), c["connects"].get("to")
        a, b = (int(a) if a is not None else None), (int(b) if b is not None else None)
        if a in ids and b in ids:
            out.append(f"  - {{from: {ids[a]}, to: {ids[b]}}}")
        else:
            skipped += 1
    for n in notes:
        out.append(f"# 注記（事実の候補）：{text_of(n)}")
    free = [s for s in shapes if (s.get("type") or "").startswith("LINE") or "Connector" in s.get("name", "")]
    free = [s for s in free if not s.get("connects")]
    if skipped or free:
        out.append(f"# 要確認：端点が図形に接続されていない線が {skipped + len(free)} 本あります。画像で関係を確認して追記する。")
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("extract_json")
    ap.add_argument("--slide", type=int, required=True)
    ap.add_argument("-o", "--output")
    a = ap.parse_args()
    d = json.loads(Path(a.extract_json).read_text(encoding="utf-8"))
    sl = next(s for s in d["slides"] if s["index"] == a.slide)
    text = draft(sl)
    if a.output:
        Path(a.output).parent.mkdir(parents=True, exist_ok=True)
        Path(a.output).write_text(text, encoding="utf-8")
        print(a.output)
    else:
        print(text)


if __name__ == "__main__":
    main()
