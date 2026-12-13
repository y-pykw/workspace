# Decisions：経済財政資料のリファクタリング

> 追記のみ。消さない。種別：矛盾の採否 / 決定 / 変更要求 / 提出 / 正の切替 / 前提

| ID | 日付 | 種別 | 対象 | 内容と理由 | 決めた人 |
|---|---|---|---|---|---|
| D-001 | 2026-12-13 | 前提 | 全体 | 案件作成 | - |
- D-001 2026-12-13 テンプレ：仮のcorp.pptxから、ユーザー提供のスライドマスタ(master.pptx)へ変更。社外秘バッジ・フッター文言はテンプレ固定要素としてそのまま採用
- D-002 2026-12-13 フォルダ名に層の接頭辞を付与（1_bronze_*=与えたもの / 2_silver_*=中間生成物 / 3_gold_*=成果物）。構成は元のまま。spec は storyboard に改名

## D-003 S6 地方創生を図の最適化で作り直し（v3 → v4）
- 結論：「令和の日本列島改造」を5本柱で進め、柱ごとに目標を置く。カード5枚 → 親子図（hierarchy）。
- view: `2_silver_storyboard/D1_policy-file-summary/views/regional-tree.yaml` ／ model: `2_silver_knowledge/models/regional.yaml`
- 他スライド・タイトル・リード帯は変更なし。成果物: `3_gold_outputs/D1_policy-file-summary_v4.pptx`
- 取りこぼし：旧カードの「延べ1億人」「ふるさと住民登録を創設」「食の輸出＋インバウンド消費の"合計"」は新図では省略（F-014/F-015 に残っている）。

## D-004 テンプレを貼り付けHTMLに合わせて作り直し（v6）
- 既存テンプレ（corp.pptx / master.pptx）を削除し、HTMLの寸法・色・配置から master.pptx を再生成。変更点：赤タブ廃止／タイトル上の青い小ラベル（eyebrow）／表紙は暗背景＋青バー＋CONFIDENTIAL（青パネル・赤縦線を廃止）。
- PDF → 台帳：台帳の数字をPDF本文と機械照合（相違0件）。D-003 の S6 階層図を storyboard に反映（slides.md は view: regional-tree）。
