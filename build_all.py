#!/usr/bin/env python3
"""Regenerate the synthetic raw data for every paper and refresh the index in README.md.

Usage
    python build_all.py              # every paper
    python build_all.py tuli germann # only folders whose path contains one of these words
    python build_all.py --index-only # just rebuild the paper index in README.md

It also rebuilds the website (build_site.py) when markdown-it-py is installed.
The CSV files are already in the repository, so students never need to run this.
"""
from __future__ import annotations

import csv
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAPERS = ROOT / "papers"

TOPICS = {
    "01_exploring_the_field": "1. Exploring the Field of Marketing Strategy (Sessions 1–2)",
    "02_marketing_meets_wall_street": "2. Marketing Meets Wall Street / Influencer Marketing (Sessions 3–4)",
    "03_marketing_upper_echelons": "3. Marketing and Upper Echelons (Sessions 5–6)",
    "04_innovation": "4. Innovation (Sessions 7–8)",
    "05_digital_and_ai": "5. Digital and AI-Enabled Strategies (Sessions 9–10)",
}
START, END = "<!-- PAPER-INDEX:START -->", "<!-- PAPER-INDEX:END -->"


def paper_dirs(filters: list[str] | None = None) -> list[Path]:
    dirs = sorted(p.parent for p in PAPERS.glob("*/*/generate.py"))
    if filters:
        dirs = [d for d in dirs if any(f.lower() in str(d.relative_to(ROOT)).lower() for f in filters)]
    return dirs


def run_generators(dirs: list[Path]) -> bool:
    ok = True
    for d in dirs:
        t0 = time.time()
        res = subprocess.run([sys.executable, "generate.py"], cwd=d, capture_output=True, text=True)
        status = "ok " if res.returncode == 0 else "ERR"
        print(f"[{status}] {d.relative_to(ROOT)}  ({time.time() - t0:.1f}s)")
        if res.returncode != 0:
            ok = False
            print(res.stdout[-2000:], res.stderr[-3000:], sep="\n")
    return ok


def _readme_facts(d: Path) -> dict:
    text = (d / "README.md").read_text(encoding="utf-8") if (d / "README.md").exists() else ""
    title = next((ln[2:].strip() for ln in text.splitlines() if ln.startswith("# ")), d.name)
    m = re.search(r"\*\*Paper type\*\*\s*\|\s*(.+?)\s*\|", text)
    ptype = m.group(1).strip() if m else ""
    files, rows = set(), {}
    cb = d / "data" / "codebook.csv"
    if cb.exists():
        with cb.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                files.add(r["file"])
                rows[r["file"]] = int(float(r["n_rows"]))
    return {"title": title, "type": ptype, "n_files": len(files), "n_rows": sum(rows.values())}


def update_index() -> None:
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    if START not in text or END not in text:
        print("README.md has no index markers; skipped index update.")
        return
    out = []
    for topic_dir in sorted(p for p in PAPERS.iterdir() if p.is_dir()):
        dirs = sorted(p.parent for p in topic_dir.glob("*/generate.py"))
        if not dirs:
            continue
        out += [f"### {TOPICS.get(topic_dir.name, topic_dir.name)}", "",
                "| Paper | Type | Raw files | Rows |", "|---|---|---|---|"]
        for d in dirs:
            f = _readme_facts(d)
            rel = d.relative_to(ROOT).as_posix()
            out.append(f"| [{f['title']}]({rel}/) | {f['type']} | {f['n_files']} | {f['n_rows']:,} |")
        out.append("")
    new = text.split(START)[0] + START + "\n\n" + "\n".join(out) + "\n" + END + text.split(END)[1]
    readme.write_text(new, encoding="utf-8")
    print(f"README.md index refreshed ({len(paper_dirs())} papers).")


def main(argv: list[str]) -> int:
    if "--index-only" in argv:
        update_index()
        return 0
    dirs = paper_dirs([a for a in argv if not a.startswith("-")])
    if not dirs:
        print("No matching paper folders.")
        return 1
    ok = run_generators(dirs)
    update_index()
    try:
        import build_site
    except ImportError:
        print("Website not rebuilt: pip install -r requirements.txt, then run python build_site.py")
    else:
        build_site.main()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
