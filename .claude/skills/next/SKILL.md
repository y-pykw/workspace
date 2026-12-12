---
name: next
description: 案件の作業を次に進める。status.md の成果物表と inputs/ の状態からフェーズを判断し、ingest / clarify / design-spec / review-spec / render-pptx / edit-pptx / handoff-copilot などを呼び分ける。「続き」「次やって」「進めて」で使う。
argument-hint: "[案件フォルダ名] [成果物ID]"
---

# next

## 1. 対象を決める
1. 案件：引数 → 会話の文脈 → 直近更新の status.md の順で特定。複数候補で決めきれなければ `_portfolio.md` 的に一覧を見せて聞く。
2. `brief.md` `status.md` `decisions.md` と `digest/_index.md` を読む。
3. 成果物：引数 → 文脈 → status.md でブロッカーなし・期限が近い行。**決めきれない場合は候補を示して確認する**（勝手に選ばない）。

## 2. 先に割り込みチェック
- `inputs/` に `digest/_index.md` 未登録のファイルがある → まず **ingest**（どの成果物の途中でも）。
- ユーザーが「手直しした」「Copilotで仕上げた」と言っている → 正を PPT に切り替え（CLAUDE.md §3）てから進む。

## 3. フェーズごとの処理
| 成果物のフェーズ | すること |
|---|---|
| intake / collect | inputs/ が空なら、必要な資料を案内して終了 |
| digest | **ingest** |
| clarify | **clarify**（brief の TBD・未確定事項を潰す） |
| design | **design-spec**（図があれば **diagram**） |
| review | **review-spec** → 指摘を直したら render へ |
| render | テンプレ選択（CLAUDE.md §7）→ 必要なら **template-profile** → **render-pptx**。Copilot 版も作るなら **handoff-copilot** |
| finishing | 生成物の確認待ち。ユーザーの手直し有無を聞き、あれば正を PPT へ |
| edit-spec / edit（既存編集） | **edit-pptx** |
| delivered | 提出記録が decisions.md にあるか確認。追加依頼なら `/change` を案内 |

- 1回の `/next` で進めるのは原則1フェーズ。区切りでユーザー確認を挟む（特に clarify → design、design → render）。
- 正 = PPT の成果物は render-pptx で再生成しない。修正は edit-pptx。

## 4. 終わりに
status.md の該当行と作業ログを更新し、「今やったこと / 次にやること / ユーザーに頼みたいこと」を3行で伝える。
