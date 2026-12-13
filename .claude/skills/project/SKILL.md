---
name: project
description: 新しい案件フォルダを作る／案件 README の成果物状況表を更新する。依頼が来て案件を始める時、成果物の状況を更新する時に使う。業務管理はここに最小限だけ置いてある（進捗の自動判定やポートフォリオは持たない）。
argument-hint: "[依頼文 or 案件名]"
---

# project（業務管理・最小限）

読む：`_shared/templates/project/`　書く：`projects/<案件>/` の骨組み、README.md の表　やらない：資料の中身の判断

## 案件を作る
1. フォルダ名 `projects/<YYYY-MM>_<英小文字slug>/`（例 `2026-12_databricks-us-onboarding`）。同名があれば別名。
2. `_shared/templates/project/` を丸ごとコピー（`1_bronze_context/ 1_bronze_inputs/ 2_silver_digest/ 2_silver_knowledge/ 2_silver_storyboard/ 2_silver_build/ 3_gold_outputs/ decisions.md README.md`）。`{{...}}` を埋める（日付は今日）。
3. 依頼文があれば `1_bronze_context/brief.md` の「依頼原文」に貼る。ほかは埋めずに **`brief` スキルに引き継ぐ**。
4. README の成果物表に D1 を1行（分かる範囲）。
5. ユーザーへ：作った場所／`1_bronze_inputs/` に原本（メモ・PPT・PDF）を入れてほしいこと／次は `brief` → `digest`。

## 状況表を更新する
各スキルの作業の最後に、README の成果物表（正・最新版・状況と次にやること）と更新履歴の1行を更新する。`正` は storyboard か PPT（手直し・Copilot 仕上げの後は PPT）。

## 軽い依頼
成果物ファイルが要らず1日未満で終わる依頼は、案件を作らずに会話で回答する。必要なら `_inbox/YYYY-MM-DD_件名.md` に1ファイルでメモを残す（任意）。
