# Slides D1
```yaml
template: master.pptx
style: flat
footer: "© 2026　Sony Corporation　Sec.2 Customer Insight Dept.Customer Engagement Div.GSM"
```
## S1 表紙
```yaml
layout: Title Slide
title: 政策ファイル2025 をざっくり理解する
subtitle: 経済財政運営と改革の基本方針2025｜12テーマの要点
structural: true
```
## S2 全体像
```yaml
eyebrow: OVERVIEW
title: 12のテーマを4つの切り口で見る
message: 政策ファイルは12テーマ。まずは4つのグループでつかむ
facts: [F-001, F-054]
inferred: true
visual:
  type: cards
  items:
    - {title: 経済・暮らし, body: 賃上げ／地方創生2.0／観光／農林水産}
    - {title: 成長産業, body: 宇宙／海洋／スタートアップ}
    - {title: 先端技術, body: AI・半導体／防災DX}
    - {title: 安全・安心と人, body: 防災体制／防犯／女性活躍}
```
## S3 数字
```yaml
eyebrow: TARGETS
title: 数字で見る主な目標
message: 賃金・観光・AI・宇宙で、それぞれ具体的な数値目標が置かれている
facts: [F-002, F-018, F-026, F-039]
visual:
  type: kpi
  items:
    - {value: "1", unit: "%/年", label: 実質賃金の上昇, note: 2029年度まで}
    - {value: "6,000", unit: 万人, label: 訪日客, note: 2030年目標}
    - {value: "50", unit: 兆円〜, label: AI・半導体投資, note: 10年間}
    - {value: "8", unit: 兆円, label: 宇宙産業の市場, note: 2030年代早期}
```
## S4 賃上げ(1)
```yaml
eyebrow: POLICY 01
title: 賃上げ支援①　現状と目標
message: 賃上げ率は2年連続で**5%超**。次は「**物価を上回る賃上げ**」を当たり前にする
facts: [F-002, F-003, F-004, F-005, F-006]
visual:
  type: bars
  title: 春季労使交渉の結果（％）
  items:
    - {label: 賃上げ率 2024, value: 5.10, text: "5.10"}
    - {label: 賃上げ率 2025, value: 5.26, text: "5.26", hl: true}
    - {label: ベア率 2024, value: 3.56, text: "3.56"}
    - {label: ベア率 2025, value: 3.71, text: "3.71", hl: true}
  aside:
    - {title: "最低賃金 1,055円", body: 全国平均。過去最大の引上げ（51円）}
    - {title: "2020年代に1,500円", body: 官民で5年間集中的に取り組む}
```
## S5 賃上げ(2)
```yaml
eyebrow: POLICY 01
title: 賃上げ支援②　4つの取組
message: 中小企業でも賃上げできるよう、取引・生産性・事業承継・人材の4方向から後押し
facts: [F-007, F-008, F-009, F-010]
visual:
  type: cards
  items:
    - {title: 価格転嫁・取引適正化, body: 国・自治体の契約で価格転嫁。不適切な取引への指導・助言を強化}
    - {title: 生産性の向上, body: 省力化投資を支援。5年間で概ね60兆円の生産性向上投資}
    - {title: 事業承継・M&A, body: 売手のニーズ掘り起こし。官民の支援機能を強化}
    - {title: 人材育成・処遇改善, body: リ・スキリング促進。医療・介護・保育・福祉の公定価格を引上げ}
```
## S6 地方創生
```yaml
eyebrow: POLICY 02
title: 地方創生2.0
message: 「令和の日本列島改造」。5本柱で、強く・豊かで・楽しい地方をつくる
facts: [F-011, F-012, F-013, F-014, F-015, F-016, F-017]
visual:
  type: diagram
  view: regional-tree
```
## S7 観光
```yaml
eyebrow: POLICY 03
title: 高付加価値型観光
message: 訪日客も消費額も、2030年までに大きく伸ばす
facts: [F-018, F-019, F-020]
note: "取組：自然・食・文化を活かした稼げる観光プログラムづくりと、バリアフリー改修など観光地づくりを支援"
visual:
  type: table
  header: [指標, 2024年, 2030年目標]
  rows:
    - [訪日外国人旅行者数, "3,687万人", "6,000万人"]
    - [訪日外国人消費額, 8.1兆円, 15兆円]
```
## S8 農林水産
```yaml
eyebrow: POLICY 04
title: 農林水産業の構造転換
message: コストを下げて所得を上げ、食料安全保障と輸出を強くする
facts: [F-021, F-022, F-023, F-024, F-025]
visual:
  type: cards
  items:
    - {title: 生産コストを下げる, body: 農地の大区画化、施設の再編・集約、スマート技術、輸出向け産地の育成}
    - {title: 米価を落ち着かせる, body: 政府備蓄米など米の円滑な流通で、上昇した米価を安定させる}
    - {title: 水田政策を転換, body: 米・麦・大豆・国産飼料の作物ごとの生産性向上を支援}
```
## S9 AI・半導体
```yaml
eyebrow: POLICY 05
title: AI・半導体への支援
message: 10年で50兆円超の官民投資を引き出し、160兆円の経済波及効果を狙う
facts: [F-026, F-027, F-028, F-029, F-030, F-031]
visual:
  type: compare
  left:
    label: AI
    items: [研究開発・活用を支援, 人材の育成・確保, モデルに含まれるバイアスを防止, "将来像：画像診断での早期発見、個人に合った教材"]
  right:
    label: 半導体
    items: [先端半導体への設備投資を支援, 次世代半導体の研究開発を支援, TSMC熊本：最大約1.2兆円を支援決定, ラピダス北海道：最大約1.7兆円を支援決定]
```
## S10 防災
```yaml
eyebrow: POLICY 06
title: 防災：司令塔の新設とデジタル化
message: 防災庁を令和8年度中に設置し、防災DXで災害対応を速く・確実にする
facts: [F-032, F-033, F-034, F-035]
visual:
  type: cards
  items:
    - {title: 避難生活の環境改善, body: トイレ・パーティションの備蓄。災害対応車両をデータベース化して迅速に支援}
    - {title: 地域の防災力強化, body: 被災者支援団体の活動環境を整備。地域の防災拠点を形成}
    - {title: 防災DX・研究開発, body: SOBO-WEB（情報を一元共有するシステム）を中核にAI・民間アプリと連携}
```
## S11 宇宙
```yaml
eyebrow: POLICY 07
title: 宇宙政策
message: 世界の打上げは急増中。日本は年5件から30件へ増やし、宇宙を成長産業にする
facts: [F-036, F-037, F-038, F-039, F-040, F-041]
visual:
  type: bars
  title: 世界のロケット打上げ回数（回）
  items:
    - {label: 2014年, value: 92}
    - {label: 2019年, value: 97}
    - {label: 2024年, value: 253, hl: true}
  aside:
    - {title: 日本 5件 → 30件/年, body: 2024年から2030年代前半へ}
    - {title: 市場 4兆円 → 8兆円, body: 2020年から2030年代早期へ}
```
## S12 海洋
```yaml
eyebrow: POLICY 08
title: 海洋政策
message: 探査ロボット（AUV）とレアアースで、海から資源と技術を取りにいく
facts: [F-042, F-043, F-044]
visual:
  type: compare
  left:
    label: 取組
    items: [洋上風力などでAUVの利用可能性を調査, "南鳥島沖の深海6,000mでレアアース生産の研究開発", 北極域研究船「みらいⅡ」の建造・就航]
  right:
    label: 目指す将来像（2030年度まで）
    items: [AUVの国内生産・海外展開, レアアースの国内生産で海外依存を下げる, 「みらいⅡ」で北極域研究を加速]
```
## S13 スタートアップ
```yaml
eyebrow: POLICY 09
title: スタートアップ支援
message: 拠点都市を8から13に広げ、大学・高専発の起業を後押しする
facts: [F-045, F-046, F-047]
note: "高専発の例：産業用AIカメラ（長岡高専）、点字⇄文書の翻訳AI（東京高専）、送電線点検ロボット（香川高専）など"
visual:
  type: kpi
  items:
    - {value: "8", unit: 都市, label: グローバル拠点都市, note: 札幌・北海道／東京圏／関西圏／福岡など}
    - {value: "5", unit: 都市, label: NEXTグローバル拠点都市, note: 北陸／長野×新潟／瀬戸内／熊本／沖縄}
    - {value: "13", unit: 都市, label: 目指す拠点都市数, note: 現状の8都市から拡大}
```
## S14 防犯
```yaml
eyebrow: POLICY 10
title: 防犯対策の強化
message: SNS悪用の詐欺が急増。2024年の被害額は2,631億円まで拡大した
facts: [F-048, F-049, F-050]
visual:
  type: bars
  title: 詐欺等の被害額（億円）
  items:
    - {label: 2019, value: 615}
    - {label: 2020, value: 550}
    - {label: 2021, value: 620}
    - {label: 2022, value: 823}
    - {label: 2023, value: 1536, text: "1,536"}
    - {label: 2024, value: 2631, text: "2,631", hl: true}
  aside:
    - {title: 主な取組, body: SNS・電話・口座の悪用対策／闇バイト情報の削除／オンライン賭博の取締り／マネロン対策}
```
## S15 女性活躍
```yaml
eyebrow: POLICY 11
title: 女性活躍・参画の推進
message: 日本の女性役員割合は12.6%。意思決定への参画と、その前提の環境整備を進める
facts: [F-051, F-052, F-053]
visual:
  type: bars
  title: 女性役員の割合（％）
  items:
    - {label: フランス, value: 45.3, text: "45.3"}
    - {label: アメリカ, value: 29.7, text: "29.7"}
    - {label: 中国, value: 13.8, text: "13.8"}
    - {label: 日本, value: 12.6, text: "12.6", hl: true}
    - {label: 韓国, value: 8.7, text: "8.7"}
  aside:
    - {title: 環境整備の3本柱, body: 無痛分娩を選べる環境／乳がん検診の推進／女性用トイレの利用環境改善}
```
