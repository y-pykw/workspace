"""変遷レポート（trace）を作る：原本 → 事実台帳 → スライド仕様 → 最終スライド。標準ライブラリのみ。

使い方: python scripts/render/make_trace.py <案件フォルダ> <Dn>
出力:  2_silver_build/<Dn>/trace.md と trace.html（ブラウザで開くと画像つきで見られる）

画像（任意）:
  最終スライド  2_silver_build/<Dn>/png/p01.png …            ← export-slides.ps1 で作る
  原本スライド  2_silver_build/src_png/<原本の拡張子なし名>/p01.png ← digest スキルが作る
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from specio import parse_facts  # noqa: E402

SRC_REF = re.compile(r"([^\s;、,（）()]+)\.(pptx|pdf)#p(\d+)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("dn")
    a = ap.parse_args()
    proj = Path(a.project).resolve()
    b = proj / "2_silver_build" / a.dn
    deck = json.loads((b / "deck.json").read_text(encoding="utf-8"))
    facts = parse_facts(proj / "2_silver_knowledge" / "facts.md")
    md = [f"# Trace：{deck.get('deliverable', a.dn)}", "",
          "原本 → digest → 事実台帳(F-ID) → slides.md → 最終スライド。各スライドの根拠を1枚で追える。", ""]
    hh = ["<meta charset='utf-8'><style>body{font-family:Meiryo,sans-serif;max-width:1200px;margin:24px auto}"
          "table{border-collapse:collapse;width:100%}td,th{border:1px solid #ccc;padding:4px 8px;font-size:13px;vertical-align:top}"
          "img{max-width:100%;border:1px solid #bbb}.row{display:flex;gap:16px}.row>div{flex:1}"
          "h2{border-left:6px solid #0078d4;padding-left:8px;margin-top:40px}.warn{color:#c00}</style>",
          f"<h1>Trace：{html.escape(deck.get('deliverable', a.dn))}</h1>"]
    for i, s in enumerate(deck["slides"], 1):
        ids = list(s.get("facts") or []) + list((s.get("view") or {}).get("facts", []))
        ids = sorted(set(ids))
        title = s.get("title") or s.get("heading")
        final = b / "png" / f"p{i:02d}.png"
        md.append(f"## {s['id']} {title}")
        hh.append(f"<h2>{html.escape(s['id'])} {html.escape(str(title))}</h2>")
        if s.get("message"):
            md.append(f"- 言いたいこと：{s['message']}")
            hh.append(f"<p>言いたいこと：<b>{html.escape(s['message'])}</b></p>")
        if s.get("view"):
            md.append(f"- 図ビュー：`{s['view']['id']}`（{s['view'].get('message') or ''}）")
            hh.append(f"<p>図ビュー：<code>{html.escape(s['view']['id'])}</code> {html.escape(s['view'].get('message') or '')}</p>")
        if s.get("structural"):
            md.append("- 構成上の枠（根拠なし・意図的）")
        if s.get("inferred"):
            md.append("- ⚠ 推測を含む")
        md += ["", "| F-ID | 事実 | 出典 | 状態 | 確度 | 決定 |", "|---|---|---|---|---|---|"]
        rows, srcimgs = [], []
        for f in ids:
            r = facts.get(f)
            if not r:
                md.append(f"| {f} | **台帳に無い** | | | | |")
                rows.append(f"<tr><td>{f}</td><td class='warn' colspan=5>台帳に無い</td></tr>")
                continue
            md.append(f"| {f} | {r['text']} | {r['source']} | {r['status']} | {r['confidence']} | {r['decision']} |")
            cls = " class='warn'" if "推測" in r["confidence"] else ""
            cells = "".join(f"<td{cls if k == 'confidence' else ''}>{html.escape(r[k])}</td>"
                            for k in ("text", "source", "status", "confidence", "decision"))
            rows.append(f"<tr><td>{f}</td>{cells}</tr>")
            for m in SRC_REF.finditer(r["source"]):
                p = proj / "2_silver_build" / "src_png" / m.group(1) / f"p{int(m.group(3)):02d}.png"
                if p.exists():
                    srcimgs.append((f"{m.group(1)}.{m.group(2)} p{m.group(3)}", p))
        if not ids:
            md.append("| - | （根拠なし） | | | | |")
        hh.append("<table><tr><th>F-ID</th><th>事実</th><th>出典</th><th>状態</th><th>確度</th><th>決定</th></tr>"
                  + "".join(rows) + "</table>")
        md.append("")
        imgs = []
        for label, p in srcimgs[:2]:
            rel = p.relative_to(b.parent.parent).as_posix()
            md.append(f"- 原本 {label}：![](../../{rel})")
            imgs.append(f"<div><p>原本 {html.escape(label)}</p><img src='../../{rel}'></div>")
        if final.exists():
            md.append(f"- 最終スライド：![](png/{final.name})")
            imgs.append(f"<div><p>最終スライド</p><img src='png/{final.name}'></div>")
        if imgs:
            hh.append("<div class='row'>" + "".join(imgs) + "</div>")
        md.append("")
    (b / "trace.md").write_text("\n".join(md), encoding="utf-8")
    (b / "trace.html").write_text("<html><body>" + "\n".join(hh) + "</body></html>", encoding="utf-8")
    print(b / "trace.html")


if __name__ == "__main__":
    main()
