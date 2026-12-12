---
name: template-profile
description: _shared/templates/ の PowerPoint テンプレを解析し、レイアウト名・プレースホルダー・本文エリア・テーマ色/フォントを layout-catalog.json にまとめる。テンプレ選択と、未解析テンプレの解析に使う。
user-invocable: false
---

# template-profile

## 1. テンプレを選ぶ（render の前に毎回）
1. brief.md の成果物欄にテンプレが記録済み → それを使う。
2. 未記録 → `_shared/templates/` の .pptx/.potx を列挙。
   - 0個：テンプレなしで作るか、テンプレを置いてもらうか聞く
   - 1個：それを使う（ユーザーに一言伝える）
   - 複数：**どれを使うか聞く**（ファイル名と、catalog があれば layouts の概要を添えて）
3. 決まったら brief.md の成果物一覧「テンプレ」列に記録。decisions.md にも追記。

## 2. 解析（catalog が無い / テンプレが更新された時だけ）
- python-pptx 可：`python scripts/profile_template.py _shared/templates/<name>.pptx`（.potx は PowerPoint で .pptx 保存してから）
- 不可 or .potx：`powershell -ExecutionPolicy Bypass -File scripts\profile-template.ps1 -Path _shared\templates\<name>.potx -PreviewDir work\layouts\<name>`
- PreviewDir の PNG（レイアウト見本）を見て、各レイアウトの `usage`（例：「表紙」「本文＋図」「2カラム比較」「セクション区切り」）と `notes`（例：「本文エリアが狭いので図には不向き」）を埋める。
- 同じ用途のレイアウトが複数あれば、推奨するものを notes に書く。

## 3. slides.md との対応
slides.md の layout 名が catalog に無い時は、usage を見て一番近いレイアウトに対応付け、slides.md を更新する。
