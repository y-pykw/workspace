# workspace

「インプット（会議メモ・既存PPT・PDF）＋プロジェクトの背景 → 資料」を Claude Code で回すためのワークスペース。
ルールの本体は [CLAUDE.md](CLAUDE.md)。

## 使い方
```
/project   依頼が来たら案件フォルダを作る（依頼文を貼る）
/brief     背景・目的・読者を対話で固める
           └ 1_bronze_inputs/ に原本（メモ・PPT・PDF）を放り込む
/digest    原本を読み解く → 事実台帳・構造モデルにまとめる（スライドは画像として見る）
/compose   資料の仕様を設計する（ストーリー → スライド仕様 → 図）
/render    PowerPoint を作る（テンプレのマスター準拠）＋ 変遷レポート ＋ Copilot用セット
   ↓ 手直し・Copilot仕上げ（以降は PPT が正）
/revise    追加依頼・変更・修正
```

## 考え方（4層・一方向）
🥉`1_bronze`（原本・背景）→ 🥈`2_silver`（digest → knowledge → storyboard → build）→ 🥇`3_gold`（pptx）。メダリオンの考え方で、フォルダ名の頭を見れば処理の段階が分かる。
判断するのは digest と compose だけ。render は機械。資料の記述は必ず事実台帳の F-ID を引く。
グチャグチャの原本から最終スライドまでの道のりは `2_silver_build/Dn/trace.html` で追える。

## 構成
- `.claude/skills/` … スキル6つ
- `scripts/` … 生成・抽出スクリプト（[scripts/README.md](scripts/README.md)）
- `_shared/templates/` … PPTテンプレ置き場（複数可）／ `parts/` 各ファイルの雛形 ／ `project/` 案件の骨組み
- `_shared/design-rules/` … スライド設計規約
- `projects/` … 案件データ（**git 管理外**）

## セットアップ（会社PC）
1. clone（置き場所は OneDrive 配下などでもOK）。
2. 使いたい PPT テンプレを `_shared/templates/` に置く。
3. `python -c "import pptx"` が通れば Python 版、通らなければ PowerShell(COM) 版が自動で使われる。
4. このフォルダで `claude` を起動。

## 情報管理
案件データ・テンプレ本体・社内知識はコミットされない（[.gitignore](.gitignore)）。コミット前に `git status` で確認。
