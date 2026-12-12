"""図データ（diagram YAML/JSON）の読み込みと、単純なグループ段組みレイアウト計算。

座標はすべて 0〜1 の相対値で返す。SVG 出力・PPT 図形出力の両方で使う。
"""
from __future__ import annotations

import json
from pathlib import Path


def load_diagram(path: str | Path) -> dict:
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        data = json.loads(text)
    else:
        try:
            import yaml  # type: ignore
        except ImportError as e:  # pragma: no cover
            raise SystemExit(
                "PyYAML がありません。pip install pyyaml するか、図データを .json で書いてください。"
            ) from e
        data = yaml.safe_load(text)
    data.setdefault("direction", "LR")
    data.setdefault("groups", [])
    data.setdefault("nodes", [])
    data.setdefault("edges", [])
    return data


def layout(diagram: dict, aspect: float = 16 / 9) -> dict:
    """グループを列（LR）または行（TB）として並べ、ノードをその中に積む。

    aspect: 描画領域の 幅/高さ。ノードの縦横比を整えるのに使う。
    戻り値: {"groups": {id: (x,y,w,h,label)}, "nodes": {id: (x,y,w,h,label,type)}}
    """
    direction = str(diagram.get("direction", "LR")).upper()
    groups = [dict(g) for g in diagram.get("groups", [])]
    known = {g["id"] for g in groups}
    nodes = diagram.get("nodes", [])
    if any(n.get("group") not in known for n in nodes):
        groups.append({"id": "_", "label": ""})
    members: dict[str, list[dict]] = {g["id"]: [] for g in groups}
    for n in nodes:
        gid = n.get("group") if n.get("group") in known else "_"
        members[gid].append(n)
    groups = [g for g in groups if members[g["id"]]]
    if not groups:
        return {"groups": {}, "nodes": {}}

    ng = len(groups)
    gap = 0.03
    header = 0.09  # グループラベル用（相対）
    out_groups, out_nodes = {}, {}
    for i, g in enumerate(groups):
        items = members[g["id"]]
        k = len(items)
        if direction == "TB":
            gh = (1 - gap * (ng - 1)) / ng
            gx, gy, gw = 0.0, i * (gh + gap), 1.0
            out_groups[g["id"]] = (gx, gy, gw, gh, g.get("label", ""))
            label_w = 0.16 if g.get("label") else 0.0
            inner_x = gx + label_w + 0.02
            inner_w = gw - label_w - 0.04
            nw = min(0.22, (inner_w - 0.02 * (k - 1)) / k)
            total = nw * k + 0.02 * (k - 1)
            start = inner_x + (inner_w - total) / 2
            nh = min(gh * 0.6, nw * aspect * 0.45)
            for j, n in enumerate(items):
                out_nodes[n["id"]] = (
                    start + j * (nw + 0.02), gy + (gh - nh) / 2, nw, nh,
                    n.get("label", n["id"]), n.get("type", "box"),
                )
        else:
            gw = (1 - gap * (ng - 1)) / ng
            gx, gy, gh = i * (gw + gap), 0.0, 1.0
            out_groups[g["id"]] = (gx, gy, gw, gh, g.get("label", ""))
            top = gy + (header if g.get("label") else 0.03)
            avail = gh - (top - gy) - 0.03
            nh = min(0.16, (avail - 0.03 * (k - 1)) / k)
            total = nh * k + 0.03 * (k - 1)
            start = top + (avail - total) / 2
            nw = gw * 0.78
            for j, n in enumerate(items):
                out_nodes[n["id"]] = (
                    gx + (gw - nw) / 2, start + j * (nh + 0.03), nw, nh,
                    n.get("label", n["id"]), n.get("type", "box"),
                )
    return {"groups": out_groups, "nodes": out_nodes, "direction": direction}


def anchor(rect, other, direction: str):
    """エッジの接続点（相対座標）と、PowerPoint 矩形の接続ポイント番号を返す。
    矩形の接続ポイント: 0=上, 1=左, 2=下, 3=右
    """
    x, y, w, h = rect[:4]
    ox, oy, ow, oh = other[:4]
    cx, cy, ocx, ocy = x + w / 2, y + h / 2, ox + ow / 2, oy + oh / 2
    dx, dy = ocx - cx, ocy - cy
    # 同じ列/行の中のつながりは縦/横に切り替える
    horizontal = abs(dx) * 1.0 >= abs(dy) * (1.0 if direction == "LR" else 2.5)
    if horizontal:
        return ((x + w, cy), 3) if dx >= 0 else ((x, cy), 1)
    return ((cx, y + h), 2) if dy >= 0 else ((cx, y), 0)
