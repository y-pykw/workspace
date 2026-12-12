# workspace

Claude Code で「上司からの依頼 → インプット整理 → 要件の具体化 → 仕様 Markdown → PowerPoint」を回すためのワークスペース。
ルールの本体は [CLAUDE.md](CLAUDE.md)。

## 使い方（ユーザーが叩くのは4つ）
| コマンド | いつ |
|---|---|
| `/new-project <依頼文>` | 依頼が来たら貼るだけ。軽い依頼なら `_inbox/` 記録を提案してくれる |
| `/next` | 作業を進める。inputs/ に資料を放り込んでから叩けば整理から始まる |
| `/change <内容>` | 追加依頼・変更・修正が来たら |
| `/portfolio` | 朝イチ、どれからやるか迷ったら |

```
依頼 ─/new-project→ inputs/に資料を入れる ─/next→ digest(画像も見て整理) ─/next→ 要件の質問
     ─/next→ storyline → slides.md → 図YAML ─/next→ レビュー ─/next→ pptx生成 / Copilot用ハンドオフ
     → 手直し（以降は PPT が正）─/change→ 追加・修正
```

## 構成
- `.claude/skills/` … スキル（ユーザー向け4つ＋内部9つ）
- `scripts/` … PowerPoint COM（.ps1）/ python-pptx（.py）スクリプト。[scripts/README.md](scripts/README.md)
- `_shared/templates/` … PPT テンプレを置く場所（複数可）＋案件ファイルの雛形
- `_shared/design-rules/` … スライド設計規約
- `projects/` `_inbox/` … 案件データ（**git 管理外**）

## セットアップ（会社PC）
1. このリポジトリを clone（置き場所は OneDrive 配下などでOK）。
2. 使いたい PPT テンプレを `_shared/templates/` に置く。
3. `python -c "import pptx"` が通れば Python 版、通らなければ PowerShell 版が使われる（どちらも可）。
4. このフォルダで `claude` を起動。

## 情報管理
社内資料・案件データ・テンプレ本体はコミットされない（[.gitignore](.gitignore)）。コミット前に `git status` で確認すること。
