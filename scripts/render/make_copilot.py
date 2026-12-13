"""同じ slides.md から Microsoft Copilot 用の受け渡しセットを作る。標準ライブラリのみ。

使い方: python scripts/render/make_copilot.py <案件フォルダ> <Dn>
出力:  3_gold_outputs/<Dn>_copilot/spec.md ・ prompt.txt ・ diagrams/*.svg
前提:  2_silver_build/<Dn>/deck.json と draw.json が作成済み（build.py を先に実行）。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from draw_svg import render  # noqa: E402
from specio import parse_facts  # noqa: E402

PROMPT = """添付の spec.md に従ってプレゼンテーションを作成してください。
- この PowerPoint のスライドマスター（テンプレート）を使い、タイトル・サブタイトル・フッター・ページ番号は必ずレイアウトのプレースホルダーに入れてください（テキストボックスで代用しない）。
- 各スライドの layout / title / 言いたいこと / 本文 / ノート は spec.md の通りにしてください。事実・数値・固有名詞を追加・変更しないでください。
- 「図」の指定があるスライドには、添付の SVG を挿入し、必要なら「図形に変換」してください。図の番号（①②…）と右側の説明は spec.md の通りに対応させてください。
- 見た目を整える時はテンプレートの配色・フォントを最優先にしてください。1ボックス1メッセージ、本文は 14pt 以上を目安にしてください。
"""


def describe(v: dict) -> list[str]:
    t = v.get("type")
    L = []
    if t == "cards":
        L.append(f"{len(v['items'])}枚のカードを横に並べる。各カードは「見出し＋1〜2行の説明」。")
        L += [f"  - {i['title']}：{i.get('body', '')}" for i in v["items"]]
    elif t == "kpi":
        L.append("大きな数字を横に並べる（数字・ラベル・補足）。")
        L += [f"  - {i['value']}{i.get('unit', '')}　{i['label']}（{i.get('note', '')}）" for i in v["items"]]
    elif t == "process":
        L.append("番号つきステップを左から右へ（番号の丸＋見出し＋説明）。")
        L += [f"  {n}. {s['title']}：{s.get('body', '')}" for n, s in enumerate(v["steps"], 1)]
    elif t == "compare":
        L.append("左右2列で比較（左が現状、右が将来）。見出し帯の色を変え、間に矢印を置く。")
        for side in ("left", "right"):
            L.append(f"  - {v[side]['label']}：" + " / ".join(v[side]["items"]))
    elif t == "table":
        h = v.get("header", [])
        L.append("表（ヘッダー行は濃い色、行は薄い縞）。")
        if h:
            L += ["| " + " | ".join(h) + " |", "|" + "---|" * len(h)]
        L += ["| " + " | ".join(map(str, r)) + " |" for r in v["rows"]]
    elif t == "bullets":
        L.append("箇条書き（本文プレースホルダー）。")
        L += [f"  - {i if isinstance(i, str) else i['text']}" for i in v["items"]]
    elif t == "diagram":
        L.append(f"図：添付の diagrams/{v.get('view', 'diagram')}.svg を挿入する。")
        for e in v.get("explain", []) or []:
            L.append(f"  ({e['n']}) {e['text']}")
    return L


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("dn")
    a = ap.parse_args()
    proj = Path(a.project).resolve()
    b = proj / "2_silver_build" / a.dn
    deck = json.loads((b / "deck.json").read_text(encoding="utf-8"))
    draw = json.loads((b / "draw.json").read_text(encoding="utf-8"))
    cat = json.loads(Path(deck["catalog"]).read_text(encoding="utf-8"))
    facts = parse_facts(proj / "2_silver_knowledge" / "facts.md")
    out = proj / "3_gold_outputs" / f"{deck.get('deliverable', a.dn)}_copilot"
    (out / "diagrams").mkdir(parents=True, exist_ok=True)
    md = [f"# {deck.get('deliverable', a.dn)} 資料仕様（Copilot 用）", "",
          "- 事実・数値はこの仕様にあるものだけを使うこと。", f"- フッター：{deck.get('footer') or '（なし）'}", ""]
    for i, s in enumerate(deck["slides"], 1):
        md.append(f"## {s['id']}　{s.get('title') or s.get('heading')}")
        md.append(f"- レイアウト：{s.get('layout') or '（内容に合うもの）'}")
        if s.get("subtitle"):
            md.append(f"- サブタイトル：{s['subtitle']}")
        if s.get("message"):
            md.append(f"- 言いたいこと（タイトル下に1行で）：{s['message']}")
        v = s.get("visual")
        if v:
            if v.get("type") == "diagram" and v.get("view"):
                svg = render(draw["slides"][i - 1], cat["theme"], [x * 72 for x in cat["slide_size_in"]],
                             ("group:", "node:", "edge:", "callout:", "band"))
                (out / "diagrams" / f"{v['view']}.svg").write_text(svg, encoding="utf-8")
            md.append("- 内容：")
            md += ["  " + ln for ln in describe(v)]
        if s.get("note"):
            md.append(f"- 注記（小さく下部に）：{s['note']}")
        if s.get("notes"):
            md.append(f"- スピーカーノート：{s['notes']}")
        ids = sorted(set(list(s.get("facts") or []) + list((s.get("view") or {}).get("facts", []))))
        if ids:
            md.append("- 根拠：" + "；".join(f"{f} {facts[f]['text']}" for f in ids if f in facts))
        md.append("")
    (out / "spec.md").write_text("\n".join(md), encoding="utf-8")
    (out / "prompt.txt").write_text(PROMPT, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
