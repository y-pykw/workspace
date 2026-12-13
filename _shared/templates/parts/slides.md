# Slides：D{{N}} {{名前}}

> 資料の唯一の仕様。人が読めて、機械（scripts/build.py）がそのまま読む。
> 各スライドの ```yaml ブロックが仕様。ブロックの外は自由に書ける人向けメモ。
> **事実を書くスライドは facts: に F-ID を必ず書く**（2_silver_knowledge/facts.md）。枠だけのスライド（表紙・区切り）は structural: true。
> 推測を書く時は inferred: true を付け、facts.md に確度「推測」の行を作る。

```yaml
template: corp.pptx          # _shared/templates/ 内のファイル名（brief の成果物欄と一致させる）
footer: "Internal ｜ 資料名"
```

## S1 表紙
```yaml
layout: Title Slide
title: 資料のタイトル
subtitle: 誰向け ｜ 日付
structural: true
```

## S2 カード（観点を並べる）
```yaml
title: 今日のゴール
message: 読者がこの資料のあと何ができるようになるか（タイトル下に1行表示）
facts: [F-001]
visual:
  type: cards                 # 2〜4個。各 title 20字・body 60字程度まで
  items:
    - {title: 観点1, body: 説明}
    - {title: 観点2, body: 説明}
```

## S3 数字（kpi）
```yaml
title: 規模
message: …
facts: [F-003, F-004]
note: "出典：…"
visual:
  type: kpi                   # 2〜4個
  items:
    - {value: "3", unit: "", label: ワークスペース, note: dev / stg / prod}
```

## S4 図（図＝構造、explain＝説明を分ける）
```yaml
title: 全体アーキテクチャ
message: 図で言いたいこと1文
facts: [F-005]                # 図ビューが引く事実は自動で加わる
visual:
  type: diagram
  view: arch-overview         # views/arch-overview.yaml
  explain:                    # 図の番号(callouts)と対応する説明
    - {n: 1, text: 説明}
```

## S5 ステップ / S6 比較 / S7 表 / S8 箇条書き
```yaml
title: ステップ
message: …
facts: [F-006]
visual:
  type: process               # 2〜5ステップ
  steps:
    - {title: 手順1, body: 説明}
# type: compare → left: {label: 今, items: [..]} / right: {label: 将来, items: [..]}
# type: table   → header: [列1, 列2] / rows: [[a, b], …]（行は6まで）
# type: bullets → items: [文, {text: 下位, level: 1}]（5行以内）
```
