---
name: revise
description: 追加依頼・要件変更・修正依頼を反映する。変更がどの層に効くか判断して該当層からやり直す。手直し済みの PPT（正=PPT）や他部署の既存 PPT は、既存スライドを消さずに指定箇所だけ直して別名保存する。「追加で」「変更になった」「直して」「手直ししたよ」で使う。
argument-hint: "[変更内容]"
---

# revise

読む：`decisions.md`、`README.md`、`2_silver_storyboard/`、`2_silver_knowledge/`　書く：該当層のファイル、`decisions.md`、`3_gold_outputs/`（新しい版）

## 1. 受け取って分類する
- 変更内容・依頼者・期限を把握。依頼文や追加資料は `1_bronze_inputs/` に保存。
- **どの層に効くか**で入口を決める（上流から再実行すれば下流は機械的に再生成される）：

| 変更 | 入口 |
|---|---|
| 目的・読者・スコープが変わった | `brief` → 影響する成果物すべて |
| 新しい原本・新しい事実・事実の訂正 | `digest`（台帳・モデル更新）→ 影響する slides の facts を確認 |
| 構成・言い回し・図の見せ方を変えたい | `compose`（slides.md / views）→ `render` |
| 見た目だけ（余白・色）が気になる | エンジン/テンプレの問題。storyboard ではなく報告（render 参照） |
| 新しい成果物（別資料） | 新しい `Dn` を storyboard に切って brief の成果物欄に追加。既存 Dn は触らない |

## 2. 「正」を確認
README の表の「正」列を見る。
- **storyboard が正**：storyboard を直して `render`（新しい版番号で出力）。
- **PPT が正**（人/Copilot が手直しした後、または他部署の既存 PPT）：再生成しない → §3。
- ユーザーが「手直しした」「Copilot で仕上げた」と言ったら、**その成果物の正を PPT に切り替え**、README と decisions.md に記録する。

## 3. 既存 PPT を直接編集する（既存編集ルート）
1. 対象 PPT を `scripts/digest/export-slides.ps1` で PNG 化、`extract_pptx.py`（or `extract-pptx.ps1`）で構造を取得して現状を把握。
2. 変更を `2_silver_storyboard/Dn_*/edits.md`（`_shared/templates/parts/edits.md`）に1行ずつ整理（スライド・対象・操作・内容・根拠 F-ID）。**ユーザー確認**。
3. `2_silver_build/Dn/edit_v<k>.py`（python-pptx）または `.ps1`（COM）を書いて実行：
   - **元ファイルは変更せず別名保存**（`<元名>_v<k+1>.pptx`）。
   - **既存スライドは削除しない**（削除・並べ替えはユーザー確認）。変更は指定箇所だけ。書式は既存に合わせる（run 単位で置換）。
   - 新規スライドは元資料の既存レイアウトを使い、タイトル等はプレースホルダーに入れる。
   - COM の要点：`$pres.Slides(n).CustomLayout` を `Slides.AddSlide` に渡すと同じレイアウトで追加できる。
4. 変更スライドの前後 PNG を見比べて、意図しない変化・文字溢れがないか確認。
5. **書き戻し**：変更で出た新事実は facts.md へ、構成の変更は slides.md へ反映（再生成はしない、記録のため）。

## 4. 記録
decisions.md に「日付・種別（変更要求）・対象・内容と理由・依頼者・影響範囲」、提出した版があれば「vN 提出」。README の表（最新版・正・状況）を更新。
