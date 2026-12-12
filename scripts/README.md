# scripts

Windows の会社PCで使う前提。PowerPoint COM（`.ps1`）は追加インストール不要、Python 版（`.py`）は `python-pptx` が必要。

```powershell
python -c "import pptx"   # 通れば .py 版、ダメなら .ps1 版
```
PowerShell スクリプトは `powershell -ExecutionPolicy Bypass -File scripts\xxx.ps1 ...` で実行する。

| 用途 | COM 版 | Python 版 |
|---|---|---|
| スライド → PNG | `export-slides.ps1 -Path a.pptx -OutDir work\slides\a [-Slides "1,3-5"]` | （なし。COM 版を使う） |
| テキスト・図形構造の抽出 | `extract-pptx.ps1 -Path a.pptx -Out work\a.json` | `extract_pptx.py a.pptx -o work/a.json` |
| テンプレ解析 | `profile-template.ps1 -Path tpl.potx [-PreviewDir work\layouts]` | `profile_template.py tpl.pptx` |
| deck.json → pptx | `render-pptx.ps1 -Deck spec\D1\deck.json -Base <workspace>` | `render_pptx.py spec/D1/deck.json --base <workspace>` |
| 図 YAML/JSON → SVG | — | `render_diagram.py diagram.yaml [-o x.svg]`（標準ライブラリのみ。YAML は PyYAML 必要） |

- PDF は Claude Code の Read ツールで直接ページ画像として読めるので変換不要。
- `.potx` を python-pptx で使うときは、PowerPoint で `.pptx` として保存してから。COM 版はそのまま開ける。

## deck.json（描画用データ。slides.md から Claude が生成する派生物）

```json
{
  "template": "_shared/templates/corp.pptx",      // 省略/null ならテンプレなし
  "output": "projects/2026-12_x/outputs/D1_overview_v1.pptx",   // 既存ファイルがあればエラー（上書き禁止）
  "footer": "Confidential",                       // フッター文字（マスターのフッター枠に入る）
  "slides": [
    {"layout": "タイトル スライド", "title": "…", "subtitle": "…"},
    {"layout": "タイトルとコンテンツ", "title": "…",
     "body": ["箇条書き", {"text": "下位レベル", "level": 1}], "notes": "話す内容"},
    {"layout": "タイトルのみ", "title": "…", "diagram": "spec/D1_overview/diagrams/arch-01.yaml"},
    {"layout": "タイトルのみ", "title": "…", "table": {"header": ["項目","A"], "rows": [["x","1"]], "font_size": 12}},
    {"layout": "タイトルのみ", "title": "…", "image": "work/fig.png"},
    {"layout": "タイトルのみ", "title": "…", "shapes": [
      {"type": "chevron", "x": 0, "y": 0.3, "w": 0.32, "h": 0.25, "text": "取込", "color": "accent1"},
      {"type": "text", "x": 0, "y": 0.7, "w": 1, "h": 0.2, "text": "補足", "size": 16},
      {"type": "arrow", "from": [0.3, 0.5], "to": [0.6, 0.5]}
    ]}
  ]
}
```
- `layout` はテンプレのレイアウト名（完全一致 → 大文字小文字無視 → 部分一致）。`layout_index` でも可。
- `shapes` の x/y/w/h は **本文エリアに対する 0〜1 の相対座標**。はみ出さない。
- 図形の type：`box`(角丸) / `rect` / `circle` / `chevron` / `pentagon` / `text` / `arrow`。
- 色：`accent1`〜`accent6`, `dark1`, `dark2`, `light1`, `light2`（テーマカラー）または `#RRGGBB`。テンプレ利用時はテーマカラーを使う。
- `body` と図解を同じスライドに書くと、箇条書きの下の残りエリアに図解を置く。
- Python 版の `diagram` は編集可能なネイティブ図形（ノード＝角丸四角、エッジ＝接続済みコネクタ）で描く。COM 版は SVG を挿入（PowerPoint で「図形に変換」すれば編集可）。

## diagram YAML
雛形：`_shared/templates/project/diagram.yaml`。`groups` が列（LR）/ 行（TB）になり、ノードはその中に縦（横）に積まれる。
`type`: box / storage / external / user（色分け）。`edges[].style: dashed` で破線。
