---
name: render-pptx
description: 新規生成ルートで、slides.md と diagrams からテンプレのスライドマスターに沿った pptx を作る（タイトル・サブタイトル・フッター等はプレースホルダー、本文エリアは図形も自由）。生成後に PNG で目視チェックして直す。
user-invocable: false
---

# render-pptx

前提：成果物の「正」が `spec` であること。`PPT` なら中止して edit-pptx を使う。

## 手順
1. **テンプレ確定**：template-profile §1。catalog が無ければ §2。
2. **deck.json 生成**：slides.md → `spec/Dn_<name>/deck.json`（形式は `scripts/README.md`）。
   - layout はテンプレの実レイアウト名に。
   - visual ごとの変換：bullets→`body` / diagram→`diagram` / table→`table` / flow・comparison・timeline など→`shapes`（本文エリアに対する 0〜1 座標で配置。catalog の body_area の縦横比を考えて配置） / image→`image`
   - 色はテーマカラー（accent1〜6 等）。テンプレがある時に #RRGGBB を使わない。
   - `output` は `outputs/Dn_<name>_v<k>.pptx`。k は既存の最大+1。
3. **生成**：
   - `python scripts/render_pptx.py <deck.json> --base <workspaceルート>`
   - python-pptx 不可なら `powershell -ExecutionPolicy Bypass -File scripts\render-pptx.ps1 -Deck <deck.json> -Base <workspaceルート>`
4. **目視チェック（必須）**：`scripts\export-slides.ps1 -Path <出力> -OutDir work\render\v<k>` → 全 PNG を見る。
   - タイトル位置が全スライドで揃っている／フッター・ページ番号が出ている
   - 文字溢れ・はみ出し・重なり・小さすぎる文字（14pt 未満）がない
   - 図形が本文エリアの外（タイトル帯・フッター帯）に出ていない
   - 問題があれば deck.json を直して**同じ版番号で** `"overwrite": true` にして再生成（ユーザーに渡す前の修正のみ）。
5. **記録**：status.md（フェーズ `finishing`、次アクション「ユーザー確認・手直し」、正は `spec` のまま）、decisions.md に「v<k> 生成」。

## ユーザーへ
- 出力パスと、目視チェックで直したこと、残っている課題。
- 「PowerPoint や Copilot で手直ししたら教えて。以降はその PPT を正として扱うよ」と伝える。
