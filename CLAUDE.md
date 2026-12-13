# Workspace ルール（Claude Code 向け）

業務依頼（主にビジネスサイドの資料作成）を「インプット＋プロジェクトの背景 → 資料」で回すワークスペース。
ユーザーは Windows + PowerPoint + Teams/Outlook。成果物は主に PowerPoint。

## 0. 大原則
1. **4層・一方向**。各層は1つ前の層だけを読む。層をまたいだ近道をしない。
2. **推論（判断）は digest と compose の2か所だけ**。render は全部スクリプト（判断しない）。
3. **事実は台帳（knowledge/facts.md）にあるものだけ**を資料に書く。台帳に無い内容は推測として明示する。
4. **原本は触らない**。出力は上書きしない（`_v1`, `_v2` …）。git は使わない（案件データは .gitignore 対象）。
5. 図は **原本の再現ではなく、そのスライドの message を最も伝える形**で設計する。図は「構造（ビュー）」、説明は「文章（explain）」に分ける。
6. 不明点は質問する。推測で埋めない。

## 1. 4層
```
① 素材層   inputs/                    原本（メモ・PPT・PDF）          ← 触らない
   ↓ digest   読む・解釈する（判断①）
② 事実層   digest/ → knowledge/       事実台帳(facts.md)・構造モデル(models/)   ← 見た目は考えない
   ↓ compose  何を・どの形で見せるか決める（判断②）
③ 構成層   spec/Dn_名前/              storyline.md・slides.md・views/           ← ツール非依存の仕様
   ↓ render   機械的に描く（判断なし）
④ 出力層   build/Dn/ → outputs/       deck.json・draw.json・pptx・trace         ← 派生物。作り直せる
横串：context/brief.md（背景・目的・読者・制約）… digest と compose の「残す/捨てる」の物差し
```

## 2. 案件フォルダ
```
projects/<YYYY-MM>_<slug>/
├─ README.md            成果物の状況表（業務管理はここだけ）
├─ context/brief.md     背景・目的・読者・場・スコープ・制約・成果物一覧（使うテンプレ）
├─ decisions.md         決定・矛盾の採否(D-ID)・変更要求・提出・正の切替（追記のみ）
├─ inputs/              原本をフラットに放り込む
├─ digest/<原本名>.md   原本1つ＝MD1つ（＋ digest/models/*.draft.yaml 図の下書き）
├─ knowledge/
│  ├─ facts.md          事実台帳（F-ID。出典・状態・確度・決定）
│  └─ models/*.yaml     構成要素と関係の事実（図の素材）
├─ spec/Dn_<名前>/      storyline.md / slides.md / views/*.yaml / edits.md
├─ build/Dn/            deck.json / draw.json / png/ / trace.html（自動生成・消してよい）
└─ outputs/             Dn_<名前>_v1.pptx …
```
共有物：`_shared/templates/`（PPTテンプレ＋layout-catalog、複数可）、`_shared/templates/parts/`（各ファイルの雛形）、`_shared/design-rules/`。

## 3. スキル（6つ）
| スキル | すること | 読む → 書く |
|---|---|---|
| `project` | 案件フォルダ作成、README 状況表の更新 | 雛形 → 案件の骨組み |
| `brief` | 背景を対話で具体化 | 依頼・メモ → context/brief.md |
| `digest` | 原本を読み解き事実台帳・モデルに統合 | inputs → digest, knowledge |
| `compose` | storyline・slides.md・図ビューを設計、セルフレビュー | brief+knowledge → spec |
| `render` | テンプレ準拠でビルド・画像確認・trace・Copilot 用セット | spec → build, outputs |
| `revise` | 追加・変更・修正（既存PPTの直接編集を含む） | 該当層から再実行 |
典型：`project` → `brief` →（inputs に原本）→ `digest` → `compose` → `render` → 手直し →（`revise`）。

## 4. 「正」（成果物ごと）
- 生成〜手直し前：**spec が正**。直すなら spec を直して再ビルド。
- 人や Copilot が仕上げた後：**PPT が正**。再生成せず `revise` で PPT を直接編集し、変更を spec・decisions に書き戻す。
- ユーザーが「手直しした」「Copilotで仕上げた」と言ったら、その成果物の正を PPT に切り替え、README と decisions.md に記録。

## 5. 事実と根拠のルール
- `knowledge/facts.md`：1行1事実（F-ID・出典・状態・確度・決定）。確度＝高/中/推測。食い違いはここで決着し decisions.md に D-ID で理由を残す。
- slides.md の各スライドは `facts: [F-ID]` を持つ（表紙等の枠だけ `structural: true`）。台帳に無い事実を書く時は確度「推測」で台帳に追加し `inferred: true`。
- `python scripts/build.py <案件> <Dn_名前> --check` の lint が、根拠なし・未登録の F-ID・引用事実に無い数字・はみ出しを検出する。ERROR が残る間は pptx を作らない。

## 6. スライドマスター準拠（render が自動で守る。手で崩さない）
- タイトル・サブタイトル・フッター・ページ番号は必ずレイアウトのプレースホルダー。本文エリアの内側だけに図形・表・図解を置く。
- 色はテーマカラー、フォントはテーマフォント。テンプレがある時は独自配色を持ち込まない。
- テンプレ選択：`_shared/templates/` に 0個→テンプレなしで作るか確認／1個→それ／複数→ユーザーに聞き brief の成果物欄に記録。

## 7. 環境・スクリプト
Windows。PowerPoint COM（PowerShell）は常に使える。python-pptx は入っていれば使う（pip 制限あり）。`python -c "import pptx"` で確認し、不可なら自動で COM 版に切り替わる。詳細は `scripts/README.md`。
- `scripts/build.py` … slides.md → pptx 一括（`--check` / `--preview` / `--redo`）
- `scripts/render/` … 描画エンジン（build_deck / layout_deck / lint_deck / draw_pptx / draw-pptx.ps1 / draw_svg / make_trace / make_copilot）
- `scripts/digest/` … 抽出（export-slides.ps1 / extract_pptx.py / extract-pptx.ps1 / pptx_relations.py / profile_template.py / profile-template.ps1）

## 8. 情報管理
- 案件データ・テンプレ本体・社内知識は git に入れない（.gitignore 済み）。コミット前に `git status` で確認。
- 社内資料の内容を外部サービス（Web検索・画像生成など）に送らない。
