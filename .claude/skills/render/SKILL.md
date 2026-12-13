---
name: render
description: storyboard（slides.md・views）から、テンプレのスライドマスターに沿った PowerPoint を機械的に生成し、画像で確認し、変遷レポート（trace）と Copilot 用の受け渡しセットを作る。資料を作る・作り直す時に使う。
argument-hint: "[成果物ID 例 D1] [--copilot]"
---

# render（構成層 → 出力層）

読む：`2_silver_storyboard/Dn_*/`、`2_silver_knowledge/`、`_shared/templates/`　書く：`2_silver_build/Dn/`、`3_gold_outputs/`
やらない：**内容の判断**。文言・構成・図の中身を直したいなら storyboard（compose）を直して再実行する。出力 PPT を手で直す・build 内の JSON を手書きするのは禁止。

## 1. テンプレ
- `slides.md` 先頭の `template:` のファイルに `*.layout-catalog.json` があるか確認。無い・テンプレが更新された時：
  - `python scripts/digest/profile_template.py _shared/templates/<name>.pptx`（.potx は PowerPoint で .pptx 保存）／ python-pptx 不可なら `scripts/digest/profile-template.ps1 -Path ... -PreviewDir 2_silver_build/layouts`
  - レイアウト見本 PNG を見て、catalog の各 `usage`/`notes`（表紙・本文・2カラム 等）を埋める。slides.md の layout 名が catalog に無ければ、usage が近いものに直す（これは storyboard の修正）。

## 2. ビルド（全部スクリプト）
```
python scripts/build.py projects/<案件> <Dn_名前> --preview
```
slides.md ＋ views ＋ models ＋ facts → `2_silver_build/Dn/deck.json` → `draw.json` → **lint** → `3_gold_outputs/<Dn_名前>_v<k>.pptx`（k は自動で増える。上書きしない）。
- python-pptx が使えなければ自動で PowerShell(COM) 版（`scripts/render/draw-pptx.ps1`）に切替。
- lint の ERROR は止まる → compose に戻って storyboard を直す。

## 3. 目視チェック（必須）
`2_silver_build/Dn/png/` の全スライドを見る。プロの目で採点：余白と端が揃っている／色が3色以内／文字が詰まっていない・小さすぎない／図の線が交差していない／タイトル位置が全枚で同じ／フッターとページ番号が出ている。
直す場合は **storyboard を直して** `python scripts/build.py ... --redo`（渡す前だけ同じ版番号を再生成）。エンジンやテンプレの不具合に見えたら、直さず報告する。

## 4. 変遷レポートと Copilot
- `python scripts/render/make_trace.py projects/<案件> Dn` → `2_silver_build/Dn/trace.html`（原本→事実→仕様→最終スライドが追える）。
- Copilot でも作る/仕上げる場合：`python scripts/render/make_copilot.py projects/<案件> Dn` → `3_gold_outputs/<Dn_名前>_copilot/`（spec.md・prompt.txt・図のSVG）。PowerPoint で対象 pptx を開き、prompt.txt を貼り spec.md・SVG を添付する。

## 5. 終わりに
出力パス・lint の警告・推測を含むスライド・目視で気になった点を報告。「手直し/Copilot 仕上げをしたら教えて。以降はその PPT を正として扱う」と伝える。README の表（最新版・正）を更新。
