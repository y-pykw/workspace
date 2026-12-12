---
name: diagram
description: アーキテクチャ図・フロー図などを、ノード/エッジ/グループの YAML（図の正）として作成・修正し、SVG を生成する。図を作る・整理する・直す時に使う。
user-invocable: false
---

# diagram

## 原則
- **正は YAML、SVG/PNG/PPT図形は派生物。** 図を直す時は YAML を直して再生成する。
- 書式：`_shared/templates/project/diagram.yaml`。詳細は `scripts/README.md`。

## 作り方
1. このスライドで伝えたいこと（message）を確認。それに不要なノードは落とす（1図あたりノード 12 個以内目安）。
2. groups = 層・境界。並べたい順に書く（左→右 or 上→下）。流れは基本 `direction: LR`。
3. nodes の label は短く（製品名・役割）。説明は slides.md の body や notes へ。
4. edges は意味が1つのものだけ（データの流れ / 呼び出し）。意味が違う線は `style: dashed` などで分け、notes に凡例を書く。
5. 生成：`python scripts/render_diagram.py spec/Dn/diagrams/<id>.yaml` → 同名 .svg。
6. **生成した SVG を Read で見て**、重なり・読みにくさがないか確認。ダメなら groups の分け方・順序・ノード数を見直す。

## 出力先と使われ方
- Claude Code 版 PPT：render_pptx.py が YAML から**編集可能なネイティブ図形**を直接描く。
- COM 版 / Copilot 版：SVG を挿入 → PowerPoint の「図形に変換」で編集可能。
- PyYAML が無い環境では .json で同じ構造を書く。
- 自動レイアウトで表現しきれない複雑な図は、YAML を正として残しつつ、slides.md の `shapes` で手配置するか、Copilot の optimize-slide-diagram で仕上げる。
