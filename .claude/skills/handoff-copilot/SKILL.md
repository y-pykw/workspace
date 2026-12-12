---
name: handoff-copilot
description: slides.md と図を、PowerPoint の Microsoft Copilot（エージェントモード＋powerpoint-agent-skills）に渡せる形にまとめる。Copilot で資料を作る・仕上げる時に使う。
user-invocable: false
---

# handoff-copilot

Copilot は PowerPoint 内で作業するので、**ファイル1つ＋貼り付けるプロンプト**にまとめる。

## 出力（`outputs/Dn_<name>_copilot/`）
1. `spec.md`：slides.md をそのまま使える形に整理（内部リンクや digest 参照は除き、必要な事実は本文に展開）。冒頭に読者・目的・トーン・言語・枚数。
2. `diagrams/*.svg`：`render_diagram.py` で生成した SVG（PowerPoint で「図形に変換」可）。
3. `prompt.txt`：Copilot に貼るプロンプト。

## prompt.txt のひな形
```
添付の spec.md に従ってプレゼンテーションを作成してください。
- このファイルのテンプレート（スライドマスター）を使い、タイトル・サブタイトル・フッターはレイアウトのプレースホルダーに入れてください。
- 各スライドの layout / title / body / notes は spec.md の通りに。事実や数値を追加・変更しないでください。
- visual が diagram のスライドには、指定の SVG を挿入してください。
- 図解の見た目を整える時は optimize-slide-diagram スキルを使い、テンプレートの配色・フォントを優先してください（presentation-theme は使わない）。
```
- テンプレを使わないで作る場合のみ presentation-theme を使ってよい、と書き換える。

## 合わせ技（推奨パターン）
Claude Code の render-pptx で「マスター準拠の骨組み pptx」を作り、Copilot で **選択スライドの見た目だけ** optimize-slide-diagram / highlight-key-points で仕上げる。
→ 仕上げたら正を PPT に切り替える（CLAUDE.md §3）。

## 記録
status.md の該当行に「Copilot 版 handoff 済」と次アクション、decisions.md に追記。
