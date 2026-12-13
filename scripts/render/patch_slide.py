"""既存 PPTX の「1枚」の図を、図ビュー(view_*.yaml / views/*.yaml)で描き直して別名保存する（optimize-slide-diagram の機械部分）。

判断（結論・構造の選択・ビュー作成）は compose / revise スキルで済ませておく。ここは機械処理だけ。
- 対象は指定した1枚だけ。原本は変更せず、新しいファイルに保存する（上書きしない）。
- プレースホルダー（タイトル等）と図の領域の外の図形は触らない。削除するのは領域内の非プレースホルダー図形だけで、全部報告する。
- 前後で重複図形の候補を検出して報告する（既存の重複は消さない）。

使い方:
  python scripts/render/patch_slide.py <原本.pptx> --slide 3 --proj <案件> --storyboard D1_name --view arch-overview \
      [--region x,y,w,h(インチ)] [--out 出力.pptx] [--style flat] [--dry-run]
領域の既定: タイトルより下・フッターより上にある非プレースホルダー図形すべての外接矩形。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "digest"))

from pptx import Presentation  # noqa: E402
from pptx.enum.shapes import PP_PLACEHOLDER  # noqa: E402
from pptx.util import Emu, Pt  # noqa: E402

import build_deck  # noqa: E402
import draw_pptx  # noqa: E402
import layout_deck  # noqa: E402
from design import apply_style  # noqa: E402
from find_duplicates import find_in_slide  # noqa: E402

IN = 914400
TITLES = {PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE}
FOOT = {PP_PLACEHOLDER.FOOTER, PP_PLACEHOLDER.SLIDE_NUMBER, PP_PLACEHOLDER.DATE}


def body_limits(slide):
    """タイトル下端・フッター上端（EMU）。"""
    top, bottom = 0, slide.part.package.presentation_part.presentation.slide_height
    for ph in slide.placeholders:
        t = ph.placeholder_format.type
        if t in TITLES:
            top = max(top, ph.top + ph.height)
        if t in FOOT:
            bottom = min(bottom, ph.top)
    return top, bottom


def auto_region(slide):
    top, bottom = body_limits(slide)
    xs = [sh for sh in slide.shapes if not sh.is_placeholder and sh.top + sh.height > top - Emu(int(0.05 * IN))
          and sh.top < bottom]
    if not xs:
        return None, []
    l = min(s.left for s in xs); t = min(s.top for s in xs)
    r = max(s.left + s.width for s in xs); b = max(s.top + s.height for s in xs)
    return (l, t, r - l, b - t), xs


def next_out(src: Path) -> Path:
    stem = re.sub(r"_v\d+$", "", src.stem)
    vs = [int(m.group(1)) for p in src.parent.glob(f"{stem}_v*.pptx") if (m := re.search(r"_v(\d+)\.pptx$", p.name))]
    return src.parent / f"{stem}_v{(max(vs) if vs else 0) + 1}.pptx"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--slide", type=int, required=True)
    ap.add_argument("--proj", required=True)
    ap.add_argument("--storyboard", required=True, help="例 D1_policy-file-summary")
    ap.add_argument("--view", required=True)
    ap.add_argument("--region", help="x,y,w,h（インチ）")
    ap.add_argument("--out")
    ap.add_argument("--style", default="none", help="flat＝角丸なし・最小12pt（テンプレの規約に合わせる時）")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    apply_style(a.style)

    src = Path(a.src).resolve()
    proj = Path(a.proj).resolve()
    sdir = proj / "2_silver_storyboard" / a.storyboard
    diagram, info = build_deck.resolve_view(a.view, sdir, proj)
    prs = Presentation(str(src))
    if not 1 <= a.slide <= len(prs.slides):
        sys.exit(f"スライド {a.slide} はありません（全{len(prs.slides)}枚）")
    slide = prs.slides[a.slide - 1]

    before_dups = find_in_slide(slide)
    if a.region:
        x, y, w, h = [float(v) for v in a.region.split(",")]
        region = (int(x * IN), int(y * IN), int(w * IN), int(h * IN))
        targets = [sh for sh in slide.shapes if not sh.is_placeholder and
                   sh.left >= region[0] - 9144 and sh.top >= region[1] - 9144 and
                   sh.left + sh.width <= region[0] + region[2] + 9144 and sh.top + sh.height <= region[1] + region[3] + 9144]
    else:
        region, targets = auto_region(slide)
        if region is None:
            sys.exit("図の領域が見つかりません。--region で指定してください")
    pt = lambda v: v / 12700  # noqa: E731
    area = [pt(region[0]), pt(region[1]), pt(region[2]), pt(region[3])]

    view_spec = {"diagram": diagram}
    v = build_deck.read_yaml(sdir / "views" / f"{a.view}.yaml")
    if v.get("explain"):
        view_spec["explain"] = v["explain"]
    warns = []
    items = layout_deck.part_diagram(area, view_spec, warns.append, proj)

    def _txt(sh):
        return sh.text_frame.text.strip().replace("\n", " / ")[:40] if getattr(sh, "has_text_frame", False) and sh.has_text_frame else ""
    removed = [(sh.name, str(sh.shape_type).split(".")[-1].split(" ")[0] + (f" 「{_txt(sh)}」" if _txt(sh) else "")) for sh in targets]
    print(f"対象: {src.name} スライド{a.slide}／領域(in) {[round(v / IN, 2) for v in region]}")
    print(f"削除する図形（領域内の非プレースホルダー）{len(removed)} 件:")
    for n, t in removed:
        print(f"  - {n} ({t})")
    for w in warns:
        print("WARN", w)
    if a.dry_run:
        print("--dry-run のため保存しません")
        return
    for sh in targets:
        sh._element.getparent().remove(sh._element)
    named = {}
    for it in items:
        draw_pptx.draw(slide, it, named)
    out = Path(a.out) if a.out else next_out(src)
    if out.resolve() == src:
        sys.exit("原本は上書きしません。--out を変えてください")
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    after_dups = find_in_slide(prs.slides[a.slide - 1])
    print(f"保存: {out}")
    print(f"重複候補 前{len(before_dups)}件 → 後{len(after_dups)}件（検出のみ。既存の重複は消していません）")
    for x, y, t in after_dups:
        print(f"  重複候補: {x} / {y} {t}")
    print(f"図の事実: {info.get('facts')}")
    lost = [t for _, t in removed if "「" in t]
    print("※ 削除した図形の文言のうち、新しい図に入っていないものがないか確認してください（情報の取りこぼし防止）")


if __name__ == "__main__":
    main()
