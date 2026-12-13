---
name: digest
description: 1_bronze_inputs/ の原本（会議メモ・既存PPT・PDF・メール）を読み解いて、原本ごとの 2_silver_digest/*.md にし、事実台帳 2_silver_knowledge/facts.md と構造モデル 2_silver_knowledge/models/*.yaml に統合する。スライドは画像として見て意味（関係・まとまり・順序）を取り出す。1_bronze_inputs/ に新しい原本が入った時に使う。
argument-hint: "[原本ファイル名（省略=未処理すべて）]"
---

# digest（素材層 → 事実層）

読む：`1_bronze_inputs/`、`1_bronze_context/brief.md`　書く：`2_silver_digest/`、`2_silver_knowledge/`、`decisions.md`、`2_silver_build/src_png/`
やらない：スライド構成の設計（compose）、brief の変更（変えたくなったら brief スキルへ）

## 1. 原本ごとに読んで digest を書く（`_shared/templates/parts/digest.md`）
- **テキスト系（会議メモ・メール）**：発言/要点を整理。出典は行番号 `1_bronze_inputs/xxx.txt L11`。
- **PPTX**
  1. `python scripts/digest/extract_pptx.py 1_bronze_inputs/x.pptx -o 2_silver_build/x.json`（不可なら `scripts/digest/extract-pptx.ps1`）で文字・位置・コネクタを機械抽出。
  2. **画像で見るのは、図・表・画像・コネクタ・グループがあるスライドだけ**（抽出 JSON で判別）。`scripts/digest/export-slides.ps1 -Path ... -OutDir 2_silver_build/src_png/<原本名> -Slides "3,5"` で PNG 化して Read で見る。文字だけのスライドはテキストで足りる。
  3. 図のあるスライドは `python scripts/digest/pptx_relations.py 2_silver_build/x.json --slide N -o 2_silver_digest/models/<原本名>-pN.draft.yaml` で**関係の下書き**を機械生成し、画像と見比べて直す（向き・抜け・廃止要素・層の名前）。
  4. digest には「図が表していた意味」を書く（見た目の再現ではなく、関係・まとまり・順序・対比）。
- **PDF**：Read で直接読む（20ページ超は分割）。
- brief に関係ないページは「対象外（理由）」と1行で済ませる（全部を詳しく読まない）。
- 事実は**原文どおり**。解釈は「（解釈）」、推測は「（推測）」。読めない所は「判読不可」と書き、補わない。

## 2. 事実台帳に統合する（`2_silver_knowledge/facts.md`）
- 全 digest から、資料に使いうる事実を **1行1事実・F-ID（F-001…）** で追加。出典（原本#ページ / 行）を必ず付ける。
- **食い違いはここで決着**：どちらを採用するか（通常は新しい・一次情報）を決め、不採用側も「不採用」の行として残し、理由を decisions.md に D-ID で追記、台帳の「決定」列にその D-ID を書く。ユーザー判断が要るものは質問する。
- 原本に無いがユーザーが口頭で言ったことは、出典「ユーザー発言 YYYY-MM-DD」として追加。
- 確度は 高／中／推測。推測は上司確認リストへ。

## 3. 構造モデルにまとめる（`2_silver_knowledge/models/<名前>.yaml`、`_shared/templates/parts/model.yaml`）
- システム・組織・プロセスなど**構造を持つ事実**は、下書きと台帳をもとに「構成要素・層・関係・状態（active/deprecated）」で記述。見た目は書かない。各要素・関係に `facts:` を付ける。
- 同じ対象を複数の図で見せそうな時だけ作る。1枚限りの図はモデル不要（compose のビューに直接書ける）。

## 4. 報告
- 原本ごとの3行要約／決着した食い違い（採用・不採用・理由）／推測として残った事実／ユーザー・上司への確認事項。README を更新。
