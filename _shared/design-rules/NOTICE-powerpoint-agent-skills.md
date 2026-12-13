# 出典表記（NOTICE）

この workspace の一部の考え方・手順は、次のリポジトリのスキル（optimize-slide-diagram / presentation-theme / highlight-key-points / remove-duplicate-shapes / hierarchy-diagram / journey-map / long-tail-chart / gradient-fill / fade-in-rise-animation / slide-illustrations）を参考に、
Claude Code 向けに要約・再構成したものです（原文の転載ではありません）。

- 出典：https://github.com/geekfujiwara/powerpoint-agent-skills
- ライセンス：MIT License　Copyright (c) 2026 geekfujiwara

MIT License

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## 取り込み先の対応表
| 元スキル | この workspace での場所 |
|---|---|
| optimize-slide-diagram | 設計規約（§7 図の最適化）／ `revise`「図の最適化」ルート／ `scripts/render/patch_slide.py` |
| presentation-theme | 設計規約（§8 表紙・扉）／ `_shared/templates/` のテンプレ（Title Slide・Section Header） |
| highlight-key-points | slides.md の文中 `**語**`（太字＋アクセント色） |
| remove-duplicate-shapes | `scripts/digest/find_duplicates.py`（検出のみ）／ lint |
| hierarchy-diagram / journey-map / long-tail-chart | 図の型 `hierarchy` / `journey` / bars の `longtail`（フェーズ2） |
| gradient-fill / fade-in-rise-animation / slide-illustrations | 任意機能（フェーズ3） |
