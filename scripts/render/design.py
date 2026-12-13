"""デザイントークンと文字量見積もり（標準ライブラリのみ）。単位はポイント(pt)。"""
import math
import unicodedata

GAP = 18          # 要素間
PAD = 14          # 箱の内側余白
RADIUS = 0.06     # 角丸（短辺に対する比）

SIZE = {"lead": 18, "h": 19, "body": 15, "small": 12, "note": 10.5,
        "kpi": 44, "kpi_unit": 18, "node": 13, "node_sub": 10.5, "group": 12, "table": 13}


STYLE = {"flat": False, "stripes": True}
FLAT_SIZE = {"lead": 18, "h": 18, "body": 16, "small": 12, "note": 12, "node": 14, "node_sub": 12, "group": 12, "table": 14, "kpi": 36, "kpi_unit": 16}


def apply_style(name):
    """deck の style: flat＝角丸なし・縁取りストライプなし・文字は最小12pt（テンプレの規約に合わせる）。"""
    if name == "flat":
        STYLE.update(flat=True, stripes=False)
        SIZE.update(FLAT_SIZE)


def C(theme, b=0.0):
    """テーマ色参照。b>0 で明るく（tint）、b<0 で暗く。"""
    return {"theme": theme, "b": b}


TEXT = C("dark2")
MUTED = C("dark2", 0.35)
LINE = C("dark2", 0.75)
PANEL = C("light2")
ACCENT = C("accent1")
ACCENT_TINT = C("accent1", 0.85)
WHITE = C("light1")


def text_width_em(s: str) -> float:
    w = 0.0
    for ch in s:
        if unicodedata.east_asian_width(ch) in ("W", "F", "A"):
            w += 1.0
        elif ch.isupper() or ch.isdigit():
            w += 0.62
        else:
            w += 0.52
    return w


def est_lines(text: str, size: float, width: float) -> int:
    text = str(text).replace("**", "")
    if width <= 0:
        return 99
    n = 0
    for line in str(text).split("\n"):
        n += max(1, math.ceil(text_width_em(line) * size / width))
    return n


def est_height(text: str, size: float, width: float, spacing: float = 1.3) -> float:
    return est_lines(text, size, width) * size * spacing


def run(t, size=None, bold=False, color=None):
    return {"t": str(t), "size": size or SIZE["body"], "bold": bold, "color": color or TEXT}


def _expand_emphasis(r):
    """文中の **語** を 太字＋アクセント色 の run に分ける（highlight-key-points の考え方）。"""
    t = r["t"]
    if "**" not in t:
        return [r]
    out = []
    for i, seg in enumerate(t.split("**")):
        if seg == "":
            continue
        if i % 2:
            out.append(dict(r, t=seg, bold=True, color=ACCENT))
        else:
            out.append(dict(r, t=seg))
    return out or [dict(r, t="")]


def strip_emphasis(t):
    return str(t).replace("**", "")


def para(*runs, align=None, space_before=0, bullet=False):
    rs = [x for r in runs for x in _expand_emphasis(r)]
    return {"runs": rs, "align": align, "space_before": space_before, "bullet": bullet}
