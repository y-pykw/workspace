---
name: ingest
description: 案件の inputs/ にある原本（PPT/PDF/テキスト/メール）を、スライドは画像として見たうえで整理し digest/ に1原本1ファイルで書く。アーキテクチャ図などはノード/エッジの YAML に正規化する。inputs/ に未整理ファイルがある時に使う。
user-invocable: false
---

# ingest

## 0. 対象
`inputs/` のうち `digest/_index.md` に無いファイル（または更新日時が新しいもの）。複数あれば全部、1ファイルずつ処理。

## 1. 読む（PPT は必ず「画像＋テキスト」の両方）
| 形式 | 手順 |
|---|---|
| .pptx/.ppt | ① `scripts/export-slides.ps1 -Path inputs\a.pptx -OutDir work\slides\a` で PNG 化 ② `extract_pptx.py`（不可なら `extract-pptx.ps1`）で `work\a.json` ③ JSON で正確な文字・数値・コネクタ接続を、PNG で配置・グルーピング・矢印の意味を把握 |
| .pdf | Read ツールで直接読む（ページ画像として見える）。20ページ超は pages 指定で分割 |
| .txt/.md/.eml/.docx | そのまま読む（docx は docx スキル） |

- スライドが多い（30枚超）場合：まず JSON を全部読み、図・表・画像が主のスライドだけ PNG を見る。
- 画像は1スライドずつ見る。読めない・潰れている所は推測で補わず「判読不可」と書く。

## 2. digest を書く
- 雛形 `_shared/templates/project/digest.md` → `digest/<原本名>.md`。
- 事実（数値・固有名詞・製品名）は**原文どおり**。解釈・推測は「（推測）」と明記。
- スライドごとに「要旨 / 重要な事実 / 図の構造 / 不明点・矛盾」。似たスライドはまとめてよい。
- 他の原本と矛盾する点は両方の digest の「不明点・矛盾」に相互参照で書く。
- 出典表記：`inputs/<file>#p<n>`。

## 3. 図の正規化（汚いアーキ図対策）
図を含むスライドは、見た目を写すのではなく**意味を構造化**する：
1. 構成要素（システム・データストア・人・外部）を列挙 → nodes（type: box/storage/external/user）
2. 境界・層（オンプレ/クラウド、ソース/基盤/利用、ネットワーク）→ groups
3. 矢印・線の意味（データの流れ / 呼び出し / 所属）→ edges。向きが不統一なら**データの流れ**に揃え、notes に「何を整理したか」を書く
4. `digest/diagrams/<原本名>-p<n>.yaml`（雛形 `_shared/templates/project/diagram.yaml`）に保存
5. 線がどこにも繋がっていない・ラベルが無いなどの曖昧さは notes と digest の不明点に残す
6. `python scripts/render_diagram.py <yaml>` で SVG を作り、元スライド PNG と見比べて、抜け・誤りがないか自己チェック

## 4. 仕上げ
- `digest/_index.md` に行を追加（ファイル / 種別 / 追加日 / 概要 / digest / 図YAML / 信頼度・注意）。
- 案件横断で使えそうな一般知識（例：Databricks の基本構成）は、社内固有情報を除いて `_shared/knowledge/` に昇格を提案。
- status.md：該当成果物のフェーズを `clarify`（brief に TBD がある場合）または `design` に進め、作業ログを追記。
- ユーザーへ：原本ごとの3行要約、矛盾・不明点（上司確認が必要なもの）を伝える。
