---
name: brief
description: プロジェクトの背景（目的・読者・場・スコープ・制約・成果物）を対話で具体化し 1_bronze_context/brief.md に書く。依頼がふわっとしている時、背景が変わった時に使う。後続の digest・compose の判断基準になる。
argument-hint: "[案件フォルダ名]"
---

# brief

読む：`1_bronze_context/brief.md`、`1_bronze_inputs/` の依頼メモ・会話メモ、（あれば）`2_silver_knowledge/facts.md`
書く：`1_bronze_context/brief.md`、`decisions.md`　やらない：原本の整理（digest）、資料設計（compose）

## 手順
1. brief.md と依頼原文を読み、**埋まっていない／曖昧な項目**を洗い出す：目的・成功条件／読者（役割・前提知識・言語）／場（時間・発表者）／スコープ（入れる・入れない）／制約（社外秘・トーン・テンプレ）／成果物。
2. 質問は**1回に最大3問**、重要度順。推奨案と根拠を添えた選択肢にする（AskUserQuestion が使えれば使う）。
   - 例：読者は Spark 経験あり？ ／ 目的は概要理解？自社環境の使い方まで？ ／ 英語？日本語？
3. ユーザーも知らない点は「上司に確認」リストにし、**仮置きで先に進めるか**を聞く。仮置きは brief に `（仮）` と書く。確認メッセージ（Teams に貼れる短文）を作ってもよい。
4. 確定したら brief.md を更新し、decisions.md に「決定」として1行追記。brief が変わった時は変更前後も残す。
5. brief が埋まったら、次は `digest`（1_bronze_inputs/ に原本が入っていれば）と案内する。README の表を更新（project スキルの手順）。

## 判断の基準
brief は「何を残して何を捨てるか」の物差し。ここが曖昧なまま digest/compose に進まない（進む場合は仮置きを明示）。
