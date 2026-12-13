---
name: compose
description: brief と事実台帳から、資料の仕様（storyline.md → slides.md → 図ビュー views/）を設計する。何を・どの形で見せるか（図の型、抽象度、図と文章の分担）を意味的に最適に決める。原本の再現ではなく、読者に必要なものを必要な形で構成する。
argument-hint: "[成果物ID 例 D1]"
---

# compose（事実層 → 構成層）

読む：`1_bronze_context/brief.md`、`2_silver_knowledge/`（facts.md・models/）、`_shared/design-rules/slide-design-rules.md`
書く：`2_silver_storyboard/Dn_<名前>/storyline.md`、`slides.md`、`views/*.yaml`、（足りない事実は）`2_silver_knowledge/facts.md`
やらない：`1_bronze_inputs/` や `2_silver_digest/` を直接見て内容を決めること（事実は台帳経由）、座標・色・サイズの指定（render の仕事）

## 1. storyline.md（ここでユーザー確認）
`_shared/templates/parts/storyline.md`。brief の目的・読者から逆算：キーメッセージ1文、読後の行動、セクションの流れ（各セクション「伝えること1文」と使う F-ID）、**入れなかったことと理由**。

## 2. slides.md（ここでユーザー確認）
`_shared/templates/parts/slides.md` の書式（各スライドの ```yaml が仕様）。
- **title は結論**（「〜について」ではなく「〜で〜できる」）。message はそのスライドの言いたいこと1文。1スライド1メッセージ。
- **すべての事実記述に根拠**：`facts: [F-ID]` を書く。台帳に無い内容を書きたい時は、台帳に確度「推測」で追加して `inferred: true` を付け、報告に「推測」として挙げる。**台帳にない事実を黙って書かない。**
- visual は内容の関係で選ぶ（design-rules §3 の型の表）：cards / kpi / process / compare / table / bars / bullets / diagram。文字量の上限を守る（cards の body 60字、bullets 5行など。1スライドの説明は日本語100〜200字を目安）。
- 重要語は文中で `**語**` と書くと太字＋アクセント色になる（1スライド数語まで）。表紙・章扉は `layout: Title Slide` / `Section Header`。
- 既存スライドの図だけ直したい依頼は compose ではなく `revise`（図の最適化）へ。
- テンプレは `_shared/templates/` から決める（0個＝テンプレなしで作るか確認／1個＝それ／複数＝ユーザーに聞く）。決めたら brief の成果物欄に書く。layout 名は `*.layout-catalog.json` にあるもの（無ければ `render` スキルの手順でテンプレ解析）。

## 3. 図：図ビュー（views/<id>.yaml）＝「図の意味設計」
**図は原本に忠実である必要はない。このスライドの message を最も伝える形を選ぶ。**
1. `message`（図で言う1文＝結論）と `type` を先に決める。**意見が不確かな解釈や、台帳に無い数字・因果・次アクションは足さない**（足したい時はユーザー確認）。型は意味で選ぶ（設計規約 §3、optimize-slide-diagram の考え方）。
2. モデルから**使う要素だけ**選ぶ（`include`）。廃止要素や message に不要な詳細は外し、細かいものは `merge` で1つにまとめて抽象度を揃える。
3. 層の並び（`layers`）は意味のある流れ（左→右＝データ/処理の流れ、など）に。強調（`emphasis`）は1〜2個まで。
4. **図と文章を分ける**：図のラベルは短く。説明は slides.md の `explain:`（番号つき）に書き、図側は `callouts` で番号を振る。
5. 原本から何を変えたか・なぜかを `notes` に書く（変遷の記録になる）。
- モデル無しの単発の図は、ビューに `entities`/`relations`/`layers_def` を直接書いてよい（`facts:` 必須）。

## 4. セルフレビュー（作ったら必ず）
`python scripts/build.py projects/<案件> <Dn_名前> --check` を実行し、ERROR をゼロにする（根拠なし・台帳に無い F-ID・はみ出し）。WARN は内容を確認：
- 数字が引用事実に無い → 事実を直すか台帳に足す
- 推測の事実を使っている → ユーザーに「上司確認が要る」と明示
- 文字が箱に収まらない見込み → 文を短く or スライドを分ける
加えて：brief の成功条件にキーメッセージが答えているか／読者の知らない略語が説明なしで出ていないか／社外・子会社に出してはいけない情報が無いか。

## 5. 終わりに
推測・未確認・入れなかったことを短く報告。README を更新。次は `render`。
