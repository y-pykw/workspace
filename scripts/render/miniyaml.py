"""PyYAML が無い環境用の最小 YAML 読み込み（標準ライブラリのみ）。

対応: ブロックのマップ/リスト、1行のフロー {a: b} / [a, b]、クォート文字列、# コメント、
      `|` `>` のブロックスカラー、数値/真偽/null。
非対応: アンカー/エイリアス、複数ドキュメント、複雑なキー。
PyYAML があればそちらを使う（load() が自動で切り替える）。
"""
from __future__ import annotations

import json
import re


def load(text: str):
    try:
        import yaml  # type: ignore
        return yaml.safe_load(text)
    except ImportError:
        return _Parser(text).parse()


def _strip_comment(s: str) -> str:
    out, q = [], None
    for i, ch in enumerate(s):
        if q:
            out.append(ch)
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
            out.append(ch)
        elif ch == "#" and (i == 0 or s[i - 1] in " \t"):
            break
        else:
            out.append(ch)
    return "".join(out).rstrip()


def _scalar(s: str):
    s = s.strip()
    if s == "" or s in ("~", "null", "Null", "NULL"):
        return None
    if s in ("true", "True", "TRUE"):
        return True
    if s in ("false", "False", "FALSE"):
        return False
    if (s[0] == s[-1]) and s[0] in "\"'" and len(s) >= 2:
        if s[0] == '"':
            try:
                return json.loads(s)
            except Exception:
                return s[1:-1]
        return s[1:-1].replace("''", "'")
    if re.fullmatch(r"[-+]?\d+", s):
        return int(s)
    if re.fullmatch(r"[-+]?(\d+\.\d*|\.\d+)([eE][-+]?\d+)?", s):
        return float(s)
    if s[0] == "{" or s[0] == "[":
        return _flow(s)
    return s


def _split_top(s: str):
    parts, depth, q, cur = [], 0, None, []
    for ch in s:
        if q:
            cur.append(ch)
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch; cur.append(ch)
        elif ch in "{[":
            depth += 1; cur.append(ch)
        elif ch in "}]":
            depth -= 1; cur.append(ch)
        elif ch == "," and depth == 0:
            parts.append("".join(cur)); cur = []
        else:
            cur.append(ch)
    if "".join(cur).strip():
        parts.append("".join(cur))
    return parts


def _find_colon(s: str):
    q, depth = None, 0
    for i, ch in enumerate(s):
        if q:
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
        elif ch in "{[":
            depth += 1
        elif ch in "}]":
            depth -= 1
        elif ch == ":" and depth == 0 and (i + 1 == len(s) or s[i + 1] in " \t"):
            return i
    return -1


def _flow(s: str):
    s = s.strip()
    if s[0] == "[":
        return [_scalar(p) for p in _split_top(s[1:-1])]
    d = {}
    for p in _split_top(s[1:-1]):
        i = _find_colon(p)
        if i < 0:
            d[_scalar(p)] = None
        else:
            d[_scalar(p[:i])] = _scalar(p[i + 1:])
    return d


class _Parser:
    def __init__(self, text: str):
        self.lines = []
        raw = text.replace("\t", "  ").splitlines()
        i = 0
        while i < len(raw):
            ln = raw[i]
            body = _strip_comment(ln)
            if body.strip() == "":
                i += 1
                continue
            indent = len(ln) - len(ln.lstrip(" "))
            stripped = body.strip()
            # ブロックスカラー
            m = re.search(r"(^|:\s|^-\s)([|>])[-+]?$", stripped)
            if m:
                blk, j = [], i + 1
                while j < len(raw) and (raw[j].strip() == "" or len(raw[j]) - len(raw[j].lstrip(" ")) > indent):
                    blk.append(raw[j]); j += 1
                ind = min((len(b) - len(b.lstrip(" ")) for b in blk if b.strip()), default=0)
                lines = [b[ind:] for b in blk]
                val = ("\n".join(lines).rstrip("\n") + "\n") if m.group(2) == "|" else " ".join(l.strip() for l in lines)
                stripped = stripped[:m.start(2)] + json.dumps(val, ensure_ascii=False)
                self.lines.append((indent, stripped))
                i = j
                continue
            self.lines.append((indent, stripped))
            i += 1
        self.pos = 0

    def parse(self):
        if not self.lines:
            return None
        return self._block(self.lines[0][0])

    def _block(self, indent):
        ind, s = self.lines[self.pos]
        if s.startswith("- ") or s == "-":
            return self._list(indent)
        return self._map(indent)

    def _list(self, indent):
        out = []
        while self.pos < len(self.lines):
            ind, s = self.lines[self.pos]
            if ind != indent or not (s.startswith("- ") or s == "-"):
                break
            rest = s[1:].strip()
            if rest == "":
                self.pos += 1
                out.append(self._block(self.lines[self.pos][0]) if self.pos < len(self.lines) and self.lines[self.pos][0] > indent else None)
            elif _find_colon(rest) >= 0 and rest[0] not in "{[\"'":
                # "- key: value" → 擬似的に次インデントのマップとして処理
                self.lines[self.pos] = (indent + 2, rest)
                out.append(self._map(indent + 2))
            else:
                self.pos += 1
                out.append(_scalar(rest))
        return out

    def _map(self, indent):
        d = {}
        while self.pos < len(self.lines):
            ind, s = self.lines[self.pos]
            if ind != indent or s.startswith("- "):
                break
            i = _find_colon(s)
            if i < 0:
                raise ValueError(f"YAML 解析エラー: {s}")
            key, val = _scalar(s[:i]), s[i + 1:].strip()
            self.pos += 1
            if val == "":
                if self.pos < len(self.lines) and (self.lines[self.pos][0] > indent or
                                                   (self.lines[self.pos][0] == indent and self.lines[self.pos][1].startswith("- "))):
                    d[key] = self._block(self.lines[self.pos][0])
                else:
                    d[key] = None
            else:
                d[key] = _scalar(val)
        return d
