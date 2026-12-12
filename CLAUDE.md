# Workspace ルール（Claude Code 向け）

このフォルダは業務依頼（主にビジネスサイドの資料作成）を「依頼 → インプット整理 → 要件具体化 → 仕様MD → 資料生成 → 変更対応」で回すためのワークスペース。
ユーザーは Windows + PowerPoint + Teams/Outlook で仕事をしている。成果物は主に PowerPoint。

## 0. 大原則
1. **仕様（何を作るか）と描画（どう描くか）を分ける。** 仕様は `spec/` の Markdown。描画は Claude Code（`scripts/`）でも Microsoft Copilot でもよい。
2. **原本は触らない。** `inputs/` の原本は読むだけ。整理結果は `digest/` に書く。
3. **追記で残す。** 決定・変更は `decisions.md` に日付付きで追記。過去の記述を消さない。
4. **出力の版はファイル名で管理。** `D1_<name>_v1.pptx`, `_v2` … 上書き禁止。git は使わない（案件データは .gitignore 対象）。
5. **事実を捏造しない。** 数値・固有名詞・因果関係はインプットにあるものだけ。推測は「（推測）」と明記し、不明点は質問する。
6. **status.md を常に最新に。** スキル・作業の最後に必ず更新する（§4）。

## 1. フォルダ構成
```
workspace/
├─ CLAUDE.md / README.md
├─ .claude/skills/        スキル
├─ scripts/               PowerPoint 変換・生成スクリプト（.ps1 = COM / .py = python-pptx）
├─ _shared/
│  ├─ templates/          PPTテンプレ(.pptx/.potx。社内とは限らない・複数可) + <名前>.layout-catalog.json
│  │  └─ project/         案件ファイルの雛形
│  ├─ design-rules/       スライド設計規約
│  ├─ knowledge/          案件横断の知識（ローカルのみ）
│  └─ glossary.md         用語集（ローカルのみ）
├─ _inbox/                軽い依頼のログ（ローカルのみ）
├─ _portfolio.md          全案件サマリ（ローカルのみ）
└─ projects/<YYYY-MM>_<slug>/   案件（ローカルのみ）
   ├─ README.md  brief.md  status.md  decisions.md
   ├─ inputs/             原本をフラットに放り込む
   ├─ digest/             1原本=1MD + _index.md
   ├─ work/               中間物（PNG・抽出JSON・試作）。消してよい
   ├─ spec/D<n>_<name>/   storyline.md / slides.md / deck.json / edits.md / diagrams/
   └─ outputs/            D<n>_<name>_v<k>.pptx
```

## 2. 各ファイルの役割（混ぜない）
| ファイル | 役割 |
|---|---|
| brief.md | 依頼の全体像。依頼者/目的/読者/期限/成功条件/スコープ/成果物一覧(D1,D2…)/使用テンプレ |
| status.md | 「今どこ？」だけ。成果物ごとの表（成果物／ルート／フェーズ／次アクション／ブロッカー／正） |
| decisions.md | 決定ログ・変更要求ログ・提出記録（追記のみ） |
| digest/*.md | 原本の整理結果。出典 `inputs/<file>#p<n>` 付き |
| spec/Dn/slides.md | スライド単位仕様（レイアウト名・タイトル・メッセージ・本文・図・ノート） |
| spec/Dn/deck.json | slides.md から生成する描画用データ（派生物） |
| spec/Dn/diagrams/*.yaml | 図の正（ノード/エッジ/グループ）。SVG/PNG/PPT図形は派生物 |

## 3. 成果物（Deliverable）・ルート・「正」
- 成果物は `D1, D2 …` で管理。追加依頼は新しい Dn を切る（既存Dnを膨らませない）。
- **ルート**
  - `新規生成`：digest → spec → render-pptx でテンプレから生成
  - `既存編集`：既存PPT（自分で仕上げた資料・他部署資料）の指定箇所だけ変更。**既存スライドは削除しない**。別名保存。
- **正（Source of Truth）**
  - 生成〜手直し前：`spec` が正 → 修正は spec を直して再生成
  - 人や Copilot が仕上げた後：`PPT` が正 → 再生成しない。PPT を直接編集（edit-pptx）し、変更内容を spec と decisions.md に書き戻す
  - ユーザーが「手直しした」「Copilotで仕上げた」と言ったら、その成果物の正を `PPT` に切り替え、status.md と decisions.md に記録する。

## 4. status.md の更新ルール
- フォーマットは `_shared/templates/project/status.md`。成果物ごとに1行。
- フェーズ：`intake → collect → digest → clarify → design → review → render → finishing → delivered`（既存編集は `collect → digest → edit-spec → edit → delivered`）
- 作業の最後に：該当行のフェーズ・次アクション・ブロッカー・正を更新し、「最終更新」と「作業ログ」に1行追記。

## 5. スキル
ユーザーが叩くのは4つだけ：`/new-project` `/next` `/change` `/portfolio`。
それ以外は内部スキル。フェーズに応じて自分で呼ぶ（普通の会話で頼まれた時も該当スキルを使う）。

| フェーズ / 状況 | 内部スキル |
|---|---|
| inputs/ に未digestのファイルがある | ingest |
| brief に未確定項目がある | clarify |
| spec を作る | design-spec（図は diagram） |
| spec を検証する | review-spec |
| テンプレ未解析 | template-profile |
| 新規生成で PPT を作る | render-pptx |
| 既存PPTを直す / 正=PPT の成果物を直す | edit-pptx |
| Copilot で作る・仕上げる | handoff-copilot |

## 6. 軽い依頼（_inbox）
- 質問回答・軽い調査・障害対応など、**成果物ファイル不要 かつ 1日未満** のものは projects/ を作らず `_inbox/YYYY-MM-DD_<件名>.md`（雛形 `_shared/templates/inbox.md`）に記録。
- 途中で基準を超えたら `/new-project` で案件に昇格（inbox の内容を brief/decisions に引き継ぎ、inbox 側に案件フォルダへのリンクを残す）。

## 7. スライドマスター準拠ルール（Claude Code で PPT を作る時）
- **枠はマスター、中身は自由。** タイトル・サブタイトル・フッター・日付・ページ番号は必ずレイアウトのプレースホルダーを使う（TextBox で代用しない）。
- 本文エリア（layout-catalog の `body_area`）の内側なら図形・表・図解を自由に追加してよい。タイトル帯・フッター帯にはみ出さない。
- 色はテーマカラー（accent1〜6 等）、フォントはテーマフォントを優先。テンプレがある時は独自配色を持ち込まない。
- テンプレ選択：`_shared/templates/` に 1つ→それを使う／複数→ユーザーに聞き brief.md の成果物欄に記録／0個→テンプレなしで作るか確認。
- 生成後は必ず PNG に書き出して目視チェック（はみ出し・重なり・文字溢れ）し、直してから渡す。

## 8. 環境・スクリプト
- Windows。PowerPoint COM（PowerShell）は常に使える。python-pptx は入っていれば使う（pip 制限あり）。
- 先に `python -c "import pptx"` で可否確認し、不可なら `.ps1` 版を使う。
- 主なスクリプト（詳細は `scripts/README.md`）
  - `scripts/export-slides.ps1` … PPT/PDF → スライドPNG
  - `scripts/extract-pptx.ps1` / `scripts/extract_pptx.py` … テキスト・図形構造を JSON 抽出
  - `scripts/profile-template.ps1` / `scripts/profile_template.py` … テンプレ解析 → layout-catalog.json
  - `scripts/render-pptx.ps1` / `scripts/render_pptx.py` … deck.json → pptx（マスター準拠）
  - `scripts/render_diagram.py` … diagram YAML/JSON → SVG

## 9. 情報管理
- 社内資料・案件データは git に入れない（.gitignore 済み）。コミット前に `git status` で projects/ 等が出ていないことを確認。
- 社内資料の内容を外部サービス（Web検索・画像生成など）に送らない。
- 1つのPPTが複数案件で使われる場合も、各案件の inputs/ にコピーして扱う。
