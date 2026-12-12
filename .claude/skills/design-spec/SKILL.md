---
name: design-spec
description: brief と digest から成果物の仕様（storyline.md → slides.md → diagrams）を段階的に作る。Copilot でも Claude Code でも同じ資料が作れる、ツール非依存の Markdown 仕様にする。
user-invocable: false
---

# design-spec

参照：`_shared/design-rules/slide-design-rules.md`（必読）、brief.md、digest/、テンプレ確定済みなら layout-catalog.json。
出力先：`spec/D<n>_<name>/`。雛形は `_shared/templates/project/` の storyline.md / slides.md。

## Step 1：storyline.md（ここで一度ユーザー確認）
- キーメッセージ1文、読後の行動、セクション構成（各セクション「伝えること1文」＋根拠 digest）。
- 枚数配分。読者が知らない概念は前に置く。

## Step 2：slides.md（ここで一度ユーザー確認）
各スライドに：
- `layout`：テンプレのレイアウト名（テンプレ未確定なら「タイトルとコンテンツ」など一般名で書き、render 時に対応付け）
- `title`：結論を言うタイトル（「〜について」ではなく「〜で〜できる」）
- `message`：このスライドで言いたいこと1文
- `visual`：図解の型（bullets / flow / comparison / hierarchy / timeline / matrix / table / chart / diagram / image / none）。型の選び方は design-rules の表に従う
- `body`：本文。1ボックス1メッセージ。箇条書きは最大5行・2階層
- `diagram`：図を使うなら `diagrams/<id>.yaml`
- `source`：根拠（digest へのリンク）。根拠の無い事実は書かない
- `notes`：話す内容（発表用）

## Step 3：diagrams/
- 図は **diagram** スキルで作る。digest/diagrams/ の正規化済み YAML を出発点に、このスライドのメッセージに必要な要素だけ残して簡略化する（全部載せない）。

## ルール
- 英語資料なら slides.md 自体を英語で書く（翻訳工程を作らない）。
- 推測・仮置きは notes に「（仮）」と明記。
- 完了したら status を `review` に、作業ログ追記。
