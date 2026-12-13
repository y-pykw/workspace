"""slides.md / facts.md / views / models の読み書き（標準ライブラリのみ）。"""
from __future__ import annotations

import re
from pathlib import Path

from miniyaml import load as yload

FENCE = re.compile(r"```ya?ml[^\n]*\n(.*?)```", re.S)


def read_yaml(path) -> dict:
    return yload(Path(path).read_text(encoding="utf-8")) or {}


def parse_facts(path) -> dict:
    """knowledge/facts.md の表 → {F-ID: {text, source, status, confidence, decision}}。
    表の列: | ID | 事実 | 出典 | 状態 | 確度 | 決定 |"""
    facts = {}
    p = Path(path)
    if not p.exists():
        return facts
    for line in p.read_text(encoding="utf-8").splitlines():
        if not re.match(r"^\|\s*F-\d+", line):
            continue
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        cols += [""] * (6 - len(cols))
        facts[cols[0]] = {"text": cols[1], "source": cols[2], "status": cols[3],
                          "confidence": cols[4], "decision": cols[5]}
    return facts


def parse_slides_md(path) -> tuple[dict, list[dict]]:
    """slides.md → (deck meta, [slide spec …])。
    先頭の ```yaml ブロック＝デッキ設定。`## S<n> 見出し` ごとの最初の ```yaml ブロック＝スライド仕様。
    ブロック外の文章は人向けメモとして prose に保持（機械は読まない）。"""
    text = Path(path).read_text(encoding="utf-8")
    parts = re.split(r"(?m)^## ", text)
    head, sections = parts[0], parts[1:]
    m = FENCE.search(head)
    meta = yload(m.group(1)) if m else {}
    slides = []
    for sec in sections:
        title_line, _, body = sec.partition("\n")
        m = FENCE.search(body)
        spec = (yload(m.group(1)) if m else {}) or {}
        sid = re.match(r"(S\d+)", title_line.strip())
        spec["_id"] = sid.group(1) if sid else f"S{len(slides) + 1}"
        spec["_heading"] = title_line.strip()
        spec["_prose"] = FENCE.sub("", body).strip()
        slides.append(spec)
    return meta or {}, slides


def find_up(start: Path, rel: str) -> Path | None:
    for p in [start, *start.parents]:
        if (p / rel).exists():
            return p / rel
    return None


# ---- 案件フォルダの構成（メダリオン）：1_bronze=原本 / 2_silver=中間生成物 / 3_gold=成果物
BRONZE, SILVER, GOLD = "1_bronze", "2_silver", "3_gold"


def facts_path(proj):
    return Path(proj) / SILVER / "facts.md"


def model_path(proj, name):
    return Path(proj) / SILVER / f"model_{name}.yaml"


def spec_dir(proj, dn_full):
    return Path(proj) / SILVER / f"spec_{dn_full}"


def view_path(sdir, view_id):
    return Path(sdir) / f"view_{view_id}.yaml"


def build_dir(proj, dn):
    return Path(proj) / SILVER / f"build_{dn.split('_')[0]}"


def src_png_dir(proj):
    return Path(proj) / SILVER / "src_png"
