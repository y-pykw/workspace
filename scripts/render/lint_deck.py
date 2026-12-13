"""deck.json / draw.json の機械チェック（標準ライブラリのみ）。

使い方: python scripts/render/lint_deck.py <案件フォルダ> <Dn> [--catalog ...]
終了コード: エラーがあれば 1（render を止める）。警告は表示のみ。

[内容チェック]
  E: 根拠(F-ID)が無いスライド（structural: true を除く） / 台帳に無い F-ID
  W: 確度が「推測」の事実を使っている / inferred: true の項目 / 数字が引用事実に見当たらない
[見た目チェック]
  E: スライド外へのはみ出し
  W: 文字が箱に収まらない見込み / 要素の重なり / フッター帯への侵入
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from design import est_height  # noqa: E402
from specio import parse_facts  # noqa: E402

NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
SKIP_OVERLAP = ("group:", "callout:", "lead-bar", "-bar", "-no", "process-line", "edge:", "compare-arrow", "band")


def texts_of(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for k, v in o.items():
            if k in ("type", "view", "src", "id", "group", "layer", "kind", "facts", "label_id"):
                continue
            yield from texts_of(v)
    elif isinstance(o, list):
        for v in o:
            yield from texts_of(v)


def norm_num(s: str) -> str:
    return s.replace(",", "")


def lint_content(deck: dict, facts: dict):
    errs, warns = [], []
    for s in deck["slides"]:
        sid = s["id"]
        ids = list(s.get("facts") or []) + list((s.get("view") or {}).get("facts", []))
        if not ids and not s.get("structural"):
            errs.append(f"{sid}: 根拠(F-ID)がありません。facts: を書くか、構成上の枠なら structural: true にする")
        for f in ids:
            if f not in facts:
                errs.append(f"{sid}: {f} は 2_silver_knowledge/facts.md にありません")
            elif "推測" in facts[f]["confidence"]:
                warns.append(f"{sid}: 推測の事実 {f} を使っています（上司確認に回す）")
        if s.get("inferred"):
            warns.append(f"{sid}: inferred: true（推測を含むスライド）")
        if s.get("structural"):
            continue
        body = " ".join(" ".join(texts_of({k: s[k] for k in ("title", "lead", "visual", "note") if k in s}))
                        for _ in [0])
        src = " ".join(facts[f]["text"] for f in ids if f in facts)
        src_n = norm_num(src)
        for n in sorted(set(NUM.findall(body))):
            nn = norm_num(n)
            if (len(nn) >= 2 or "," in n) and nn not in src_n:
                warns.append(f"{sid}: 数字「{n}」が引用した事実の中に見当たりません")
    return errs, warns


def para_need(p, width):
    runs = p["runs"]
    text = "".join(r["t"] for r in runs)
    size = max(r["size"] for r in runs)
    return est_height(text, size, width) + (p.get("space_before") or 0)


def lint_geometry(draw: dict, catalog: dict | None):
    errs, warns = [], []
    sw = sh = None
    lay_foot = {}
    if catalog:
        sw, sh = (v * 72 for v in catalog["slide_size_in"])
        for l in catalog["layouts"]:
            foot = [p["pos"][1] * 72 for p in l["placeholders"] if p["type"] in ("FOOTER", "SLIDE_NUMBER", "DATE")]
            lay_foot[l["name"]] = min(foot) if foot else None
    for i, s in enumerate(draw["slides"], 1):
        items = [it for it in s["items"] if it["k"] in ("shape", "text", "table")]
        for it in items:
            nm = it.get("name", it["k"])
            if it["k"] == "table":
                continue
            x, y, w, h = it["x"], it["y"], it["w"], it["h"]
            if sw and (x < -1 or y < -1 or x + w > sw + 1 or y + h > sh + 1):
                errs.append(f"S{i}: {nm} がスライド外にはみ出しています")
            foot = lay_foot.get(s["layout"])
            if foot and y + h > foot + 1:
                warns.append(f"S{i}: {nm} がフッター帯に入っています")
            t = it.get("text")
            if t and t.get("paras"):
                l, tp, r, b = t.get("inset", [0, 0, 0, 0])
                need = sum(para_need(p, w - l - r) for p in t["paras"]) + tp + b
                if need > h * 1.08 + 2:
                    warns.append(f"S{i}: {nm} の文字が箱に収まらない見込み（必要{need:.0f}pt > 高さ{h:.0f}pt）")
        # 重なり
        cand = [it for it in items if it["k"] != "table" and not any(k in it.get("name", "") for k in SKIP_OVERLAP)]
        for a in range(len(cand)):
            for b in range(a + 1, len(cand)):
                p, q = cand[a], cand[b]
                ox = min(p["x"] + p["w"], q["x"] + q["w"]) - max(p["x"], q["x"])
                oy = min(p["y"] + p["h"], q["y"] + q["h"]) - max(p["y"], q["y"])
                if ox > 2 and oy > 2:
                    contained = (p["x"] - 1 <= q["x"] and p["y"] - 1 <= q["y"] and p["x"] + p["w"] + 1 >= q["x"] + q["w"]
                                 and p["y"] + p["h"] + 1 >= q["y"] + q["h"]) or \
                                (q["x"] - 1 <= p["x"] and q["y"] - 1 <= p["y"] and q["x"] + q["w"] + 1 >= p["x"] + p["w"]
                                 and q["y"] + q["h"] + 1 >= p["y"] + p["h"])
                    if not contained:
                        warns.append(f"S{i}: {p.get('name')} と {q.get('name')} が重なっています")
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "digest"))
        from find_duplicates import find_in_draw
        for i, s in enumerate(draw["slides"], 1):
            for a, b, t in find_in_draw(s["items"]):
                warns.append(f"S{i}: 重複図形の疑い {a} と {b}")
    except ImportError:
        pass
    for w in draw.get("warnings", []):
        warns.append(w)
    return errs, warns


def lint(deck, draw, facts, catalog=None):
    e1, w1 = lint_content(deck, facts)
    e2, w2 = lint_geometry(draw, catalog)
    return e1 + e2, w1 + w2


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("dn", help="例 D1")
    ap.add_argument("--catalog")
    a = ap.parse_args()
    proj = Path(a.project).resolve()
    b = proj / "2_silver_build" / a.dn
    deck = json.loads((b / "deck.json").read_text(encoding="utf-8"))
    draw = json.loads((b / "draw.json").read_text(encoding="utf-8"))
    cat_path = a.catalog or deck.get("catalog")
    catalog = json.loads(Path(cat_path).read_text(encoding="utf-8")) if cat_path and Path(cat_path).exists() else None
    errs, warns = lint(deck, draw, parse_facts(proj / "2_silver_knowledge" / "facts.md"), catalog)
    for e in errs:
        print("ERROR", e)
    for w in warns:
        print("WARN ", w)
    print(f"lint: エラー{len(errs)}件 / 警告{len(warns)}件")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
