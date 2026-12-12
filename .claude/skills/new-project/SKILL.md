---
name: new-project
description: 新しい業務依頼（Teams/Outlookの依頼文など）から案件フォルダを作る。軽い依頼なら _inbox への記録を提案し、_inbox からの案件昇格もこれで行う。「依頼が来た」「新しい案件」「プロジェクト作って」で使う。
argument-hint: "[依頼文 or _inbox のファイル名]"
---

# new-project

## 1. 案件化するか判定
依頼内容を読み、CLAUDE.md §6 の基準で判定する。
- **成果物ファイルが必要 or 1日以上かかる** → 案件化（§2へ）
- どちらでもない → 「これは _inbox で十分そう」と提案。同意されたら `_shared/templates/inbox.md` を元に `_inbox/YYYY-MM-DD_<件名>.md` を作って終了。
- 迷ったら1問だけ聞く。
- 引数が `_inbox/` のファイルなら**昇格**：その内容を元に §2 を行い、inbox ファイルの「状態」を `案件化 → projects/<フォルダ名>` に更新。

## 2. 案件フォルダを作る
1. フォルダ名 `projects/<YYYY-MM>_<英小文字slug>/` を提案（例 `2026-12_databricks-us-onboarding`）。同名があれば別名。
2. サブフォルダ `inputs/ digest/ digest/diagrams/ work/ spec/ outputs/` を作る。
3. `_shared/templates/project/` から `README.md brief.md status.md decisions.md` をコピーし、`digest_index.md` を `digest/_index.md` としてコピー。`{{...}}` を埋める（DATE は今日）。
4. brief.md に依頼原文を貼り、読み取れる範囲で埋める。**分からない所は推測で埋めず `TBD`** にし、§6 未確定事項に列挙する。
5. 成果物一覧に D1 を置く（ルート：新規生成 / 既存編集 を依頼から判断。既存PPTの修正・追記なら既存編集）。複数成果物が明らかなら D2… も。
6. status.md の成果物表を brief に合わせて作る（フェーズ `collect`、次アクション「インプットを inputs/ に入れる」）。
7. decisions.md に「案件作成」と、依頼時点の前提を記録。

## 3. 最後にユーザーへ
- 作ったフォルダのパス
- inputs/ に入れてほしい資料の候補（依頼から想定されるもの）
- brief の TBD のうち、特に早めに上司へ確認した方がいい点（最大3つ）
- 「資料を入れたら `/next`」と案内
