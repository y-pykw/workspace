# scripts

判断はしない。slides.md ＋ views ＋ models ＋ facts → pptx を機械的に作る／原本から抽出するだけ。

## ビルド
```
python scripts/build.py <案件フォルダ> <Dn_名前> [--check] [--redo] [--backend python|ps1] [--preview] [--no-lint-stop]
```
- 工程：`slides.md`＋`views/`＋`2_silver_knowledge/models/`＋`facts.md` → `2_silver_build/Dn/deck.json` → `draw.json`（絶対座標の描画リスト）→ lint → pptx
- `--check`：lint まで（pptx を作らない）。ERROR が残る間は pptx を作らない（`--no-lint-stop` で無視）
- 出力は `3_gold_outputs/Dn_名前_v<k>.pptx`。常に新しい版番号。`--redo` だけ最新版を作り直す
- `--preview`：`2_silver_build/Dn/png/pNN.png` を書き出す（PowerPoint COM、無ければ soffice+pdftoppm）
- バックエンド：python-pptx が入っていれば `draw_pptx.py`、無ければ `draw-pptx.ps1`（PowerPoint COM）。同じ `draw.json` を描くだけ

## 入力フォーマット
- `2_silver_storyboard/Dn_名前/slides.md`：先頭の ```yaml がデッキ設定（`template:` 等）。`## S<n> 見出し` ごとの最初の ```yaml がスライド仕様（`parts`、`facts: [F-ID]`、`structural: true`、`inferred: true`）。雛形は `_shared/templates/parts/slides.md`
- `2_silver_storyboard/Dn_名前/views/<id>.yaml`：図ビュー。`model`・`include`・`merge`・`layers`・`relabel`・`callouts`・`emphasis`・`hide_edges`・`band`。雛形 `parts/view.yaml`
- `2_silver_knowledge/models/<name>.yaml`：構成要素と関係の事実。雛形 `parts/model.yaml`
- `2_silver_knowledge/facts.md`：行頭 `| F-` の表

## render/
| ファイル | 役割 |
|---|---|
| `build_deck.py` | slides.md/views/models → deck.json |
| `layout_deck.py` / `design.py` | レイアウト・デザイン判断を全部ここに集約 → draw.json |
| `lint_deck.py` | 根拠なし・未登録F-ID・事実に無い数字・はみ出し・重なりの検査 |
| `patch_slide.py` | 既存PPTの1枚の図を図ビューで描き直して別名保存（revise「図の最適化」）。`--dry-run` で削除対象を確認 |
| `draw_pptx.py` / `draw-pptx.ps1` | draw.json → pptx（python-pptx / COM） |
| `draw_svg.py` | draw.json の図 → SVG |
| `make_trace.py` | `2_silver_build/Dn/trace.md|html`（原本→事実→スライドの変遷） |
| `make_copilot.py` | `3_gold_outputs/Dn_copilot/`（spec.md・prompt.txt・図SVG） |
| `specio.py` / `miniyaml.py` | 読み込み補助（PyYAML が無ければ miniyaml） |

## digest/（抽出）
| ファイル | 役割 |
|---|---|
| `export-slides.ps1` | PPT → スライドPNG（COM） |
| `extract_pptx.py` / `extract-pptx.ps1` | PPT → テキスト・図形位置・コネクタのJSON |
| `find_duplicates.py` | 重複図形の候補を報告（検出のみ・削除しない） |
| `pptx_relations.py` | 抽出JSON → 図の下書き（`2_silver_digest/models/*.draft.yaml`）。判断は含まない |
| `profile_template.py` / `profile-template.ps1` | テンプレ → layout-catalog.json |

## 注意
`.ps1` は会社PCで初回に動作確認すること（開発環境では構文チェックのみ）。

## 図の型（visual / view）
- `type: hierarchy`（view。edges の from=親/to=子。組織図・親子）
- `type: journey`（visual。`steps: [{title, body}]`。波線＋上下交互カード）
- `type: bars` の拡張：`longtail: true`（降順ソート）、`head: n`（先頭n件を強調）、`head_label` / `tail_label`

## 任意の演出（slides.md のスライド仕様）
- `gradient: true` … カード・リード帯を淡いグラデーションに（`style: flat` では無効）
- `animate: rise` … 図形を順にフェード＋せり上がりで表示（PowerPoint 実機での確認が必要。COM 版は AddEffect）
- cards の各 item に `image: icon.png` … `1_bronze_inputs/` のPNG/JPGをカード上部に貼る（画像は生成しない）
