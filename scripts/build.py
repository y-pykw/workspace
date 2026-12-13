"""資料ビルド（render 層の入口）。slides.md → pptx を一括実行する。全工程が機械処理で、判断は一切しない。

使い方:
  python scripts/build.py <案件フォルダ> <成果物フォルダ名 例 D1_databricks-intro> [--check] [--redo] [--no-lint-stop] [--backend python|ps1] [--preview]

工程: slides.md ＋ views ＋ models ＋ facts → 2_silver_build/Dn/deck.json → draw.json → lint → pptx(3_gold_outputs/)
  --redo  ：最新版を作り直す（渡す前の修正用）。省略時は常に新しい版番号（_v1, _v2 …）で上書きしない。
  --preview：スライドPNGを 2_silver_build/Dn/png/ に書き出す（PowerPoint COM、無ければ soffice）。
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "render"))
import build_deck  # noqa: E402
import layout_deck  # noqa: E402
import lint_deck  # noqa: E402
from specio import parse_facts  # noqa: E402


def next_version(outdir: Path, stem: str, redo: bool) -> int:
    vs = [int(m.group(1)) for p in outdir.glob(f"{stem}_v*.pptx") if (m := re.search(r"_v(\d+)\.pptx$", p.name))]
    if not vs:
        return 1
    return max(vs) if redo else max(vs) + 1


def has_python_pptx() -> bool:
    try:
        import pptx  # noqa: F401
        return True
    except ImportError:
        return False


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("deliverable")
    ap.add_argument("--redo", action="store_true")
    ap.add_argument("--no-lint-stop", action="store_true")
    ap.add_argument("--backend", choices=["python", "ps1"])
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--check", action="store_true", help="lint まで実行して終了（pptx を作らない）")
    a = ap.parse_args()
    proj = Path(a.project).resolve()
    dn = a.deliverable.split("_")[0]
    b = proj / "2_silver_build" / dn
    b.mkdir(parents=True, exist_ok=True)

    deck = build_deck.compile_deck(proj, a.deliverable)
    if not deck.get("template"):
        sys.exit("slides.md の先頭に template: <ファイル名> を書いてください（_shared/templates/ 内）")
    outdir = proj / "3_gold_outputs"
    outdir.mkdir(exist_ok=True)
    k = next_version(outdir, a.deliverable, a.redo)
    out = outdir / f"{a.deliverable}_v{k}.pptx"
    if out.exists():
        out.unlink()
    deck["output"] = str(out)
    deck["version"] = k
    (b / "deck.json").write_text(json.dumps(deck, ensure_ascii=False, indent=1), encoding="utf-8")

    catalog = json.loads(Path(deck["catalog"]).read_text(encoding="utf-8"))
    draw = layout_deck.build(deck, catalog, proj)
    draw["version"] = k
    (b / "draw.json").write_text(json.dumps(draw, ensure_ascii=False, indent=1), encoding="utf-8")

    errs, warns = lint_deck.lint(deck, draw, parse_facts(proj / "2_silver_knowledge" / "facts.md"), catalog)
    for e in errs:
        print("ERROR", e)
    for w in warns:
        print("WARN ", w)
    print(f"lint: エラー{len(errs)}件 / 警告{len(warns)}件")
    if errs and not a.no_lint_stop:
        sys.exit("lint エラーがあるため pptx を作りません（仕様を直してください）")
    if a.check:
        return

    backend = a.backend or ("python" if has_python_pptx() else "ps1")
    if backend == "python":
        import draw_pptx
        print(draw_pptx.build(draw, proj))
    else:
        ps = shutil.which("powershell") or shutil.which("pwsh")
        if not ps:
            sys.exit("python-pptx も PowerShell も使えません。会社PCで --backend ps1 を実行してください")
        subprocess.run([ps, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "render" / "draw-pptx.ps1"),
                        "-Draw", str(b / "draw.json")], check=True)
    print(f"→ {out}")

    if a.preview:
        png = b / "png"
        shutil.rmtree(png, ignore_errors=True)
        png.mkdir(parents=True)
        ps = shutil.which("powershell")
        if ps:
            subprocess.run([ps, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                            str(HERE / "digest" / "export-slides.ps1"), "-Path", str(out), "-OutDir", str(png)], check=True)
        elif shutil.which("soffice") and shutil.which("pdftoppm"):
            subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(png), str(out)],
                           check=True, capture_output=True)
            pdf = png / (out.stem + ".pdf")
            subprocess.run(["pdftoppm", "-r", "80", "-png", str(pdf), str(png / "p")], check=True)
            for f in png.glob("p-*.png"):
                f.rename(png / f"p{int(f.stem.split('-')[1]):02d}.png")
        else:
            print("プレビュー変換ツールがありません。scripts/digest/export-slides.ps1 を使ってください")
        print(f"preview → {png}")


if __name__ == "__main__":
    main()
