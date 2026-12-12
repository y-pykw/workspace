---
name: edit-pptx
description: 既存の PowerPoint（自分で仕上げた資料、他部署の資料、正=PPT になった成果物）の指定箇所だけを変更し、別名で保存する。既存スライドは削除しない。変更内容は spec と decisions に書き戻す。
user-invocable: false
---

# edit-pptx

## 原則
- **元ファイルは変更しない。** 出力は `outputs/Dn_<name>_v<k+1>.pptx`（他部署資料なら `outputs/<元名>_v<k>.pptx`）。
- **既存スライドを削除しない。** 削除・並べ替えが必要ならユーザーに確認してから。
- 変更は指定箇所だけ。周りの書式（フォント・色・位置）は既存に合わせる。新規スライドは元資料のレイアウトから選ぶ。

## 手順
1. **把握**：対象 PPT を `export-slides.ps1` で PNG 化、`extract_pptx.py`（or `extract-pptx.ps1`）で構造 JSON。図形名・プレースホルダー種別・位置を確認。
2. **edits.md 作成**：`_shared/templates/project/edits.md` を元に `spec/Dn_<name>/edits.md`。スライド番号・対象図形（名前 or プレースホルダー種別）・操作・変更内容を1行ずつ。ユーザーに確認。
3. **実行**：`work/edit_v<k>.py`（python-pptx）か `work/edit_v<k>.ps1`（COM）を書いて実行。元ファイルを開き → 変更 → 別名保存。
   - テキスト置換は run 単位で書式を保つ（段落ごと消して入れ直さない）。
   - 新規スライド挿入は元資料の既存レイアウトを使い、タイトルはプレースホルダーに入れる。
   - COM の要点：`$pres = $app.Presentations.Open($src, 0, 0, 0)` → 編集 → `$pres.SaveAs($dst, 24)`。`Slides.AddSlide(idx, $pres.Slides(n).CustomLayout)` で同じレイアウトのスライド追加。
4. **差分チェック**：変更スライドの前後 PNG を見比べる。意図しない変化がないこと、文字溢れがないこと。
5. **書き戻し**：edits.md の状態を「済」に。slides.md（あれば）を新しい内容に更新。decisions.md に「v<k+1>：変更内容」。status.md の正が `PPT` になっていることを確認・更新。

## 他部署資料の場合
- 元資料の作成者・版を decisions.md に記録。追記部分が分かるよう、必要ならノートに「YYYY-MM-DD 追記」と残すか確認する。
