#!/usr/bin/env python3
"""Check that every paper folder is complete and GitHub-ready, and that the website loads nothing from other servers.

Usage
    python check_all.py                # structure, documentation, sizes
    python check_all.py --determinism  # also re-run each generate.py in a temp copy and compare files
    python check_all.py tuli           # only folders whose path contains 'tuli'

Exit code 1 if any check fails.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAX_FILE_MB = 25.0       # GitHub browser-upload limit per file
WARN_PAPER_MB = 40.0
SECTIONS = [f"## {i}." for i in range(1, 8)]
BANNER = "Synthetic teaching data"
# The optional section 8 of a paper README points to real public data. EMS never holds a copy: the section may
# only link to the publisher's own site. A site is added here after its pages were opened and its terms read.
REAL_HEAD = "## 8. Real public data to try"
REAL_NOTE = "**Real data, kept on the publisher's site.**"
REAL_ROWS = ["Publisher", "Where", "Terms", "What it holds", "Matches in this folder", "How it differs", "Checked"]
REAL_DATA_SITES = (
    "https://www.fec.gov/",                 # Federal Election Commission
    "https://www.sec.gov/",                 # Securities and Exchange Commission
    "https://data.sec.gov/",
    "https://fdc.nal.usda.gov/",            # USDA FoodData Central
    "https://ec.europa.eu/eurostat/",       # Eurostat
    "https://github.com/fivethirtyeight/",  # FiveThirtyEight's own repositories
    "https://data.fivethirtyeight.com/",
)
FORBIDDEN_EXT = {".pdf", ".docx", ".doc", ".pptx", ".xlsx", ".dta", ".sav"}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


URL = re.compile(r"\b[a-z][a-z0-9+.-]*://[^\s)\]>\"`]+")


def check_real_data(readme: str) -> list[str]:
    """Outside addresses in a paper README: the paper's DOI, and the publishers' sites of the real-data section.

    Section 8, if present, has the fixed title and note, every row filled in, and no address but a listed publisher's.
    """
    heads = [ln.strip() for ln in readme.splitlines() if ln.startswith("## 8")]
    if heads and heads != [REAL_HEAD]:
        return [f"README.md: section 8 must be titled '{REAL_HEAD}' (see CONTRIBUTING.md)"]
    main, _, body = readme.partition(REAL_HEAD)
    errs = [f"README.md links to {url} outside the real-data section; there a paper README may link only to "
            "https://doi.org/ (real data go in section 8, see CONTRIBUTING.md)"
            for url in sorted(set(URL.findall(main))) if not url.startswith("https://doi.org/")]
    if not heads:
        return errs
    if re.search(r"^## ", body, flags=re.M):
        errs.append("README.md: the real-data section must be the last section")
    if REAL_NOTE not in body:
        errs.append("README.md: the real-data section lacks its note (copy it from another paper's section 8)")
    rows = dict(re.findall(r"^\| \*\*(.+?)\*\* \| (.*?) \|$", body, flags=re.M))
    for r in REAL_ROWS:
        if not rows.get(r, "").strip():
            errs.append(f"README.md: the real-data section lacks the row '{r}'")
    if "](https://" not in rows.get("Terms", ""):
        errs.append("README.md: the Terms row must link to the page where the publisher states its terms")
    if not re.search(r"\b\d{1,2} [A-Z][a-z]+ \d{4}\b", rows.get("Checked", "")):
        errs.append("README.md: the Checked row must give the date the links were opened, e.g. 4 December 2026")
    for url in sorted(set(URL.findall(body))):
        if not url.startswith(REAL_DATA_SITES):
            errs.append(f"README.md: the real-data section links to {url}, which is not a publisher's own site "
                        "listed in REAL_DATA_SITES (check_all.py); link the publisher, never a copy")
    return errs


def check_paper(d: Path, determinism: bool) -> list[str]:
    errs: list[str] = []
    for f in ["README.md", "generate.py", "DATA_DICTIONARY.md", "data/codebook.csv"]:
        if not (d / f).exists():
            errs.append(f"missing {f}")
    readme = (d / "README.md").read_text(encoding="utf-8") if (d / "README.md").exists() else ""
    if readme and BANNER not in readme:
        errs.append("README.md lacks the synthetic-data banner")
    for s in SECTIONS:
        if readme and s not in readme:
            errs.append(f"README.md lacks section '{s}'")
    errs += check_real_data(readme)
    csvs = sorted(p for p in (d / "data").glob("*.csv") if p.name != "codebook.csv") if (d / "data").exists() else []
    if not csvs:
        errs.append("no data CSVs")
    documented = set()
    if (d / "data" / "codebook.csv").exists():
        with (d / "data" / "codebook.csv").open(newline="", encoding="utf-8") as fh:
            documented = {r["file"] for r in csv.DictReader(fh)}
    for p in csvs:
        mb = p.stat().st_size / 1e6
        if mb > MAX_FILE_MB:
            errs.append(f"{p.name} is {mb:.1f} MB (> {MAX_FILE_MB} MB)")
        if p.name not in documented:
            errs.append(f"{p.name} not in codebook.csv (re-run generate.py)")
    for md in [d / "README.md", d / "DATA_DICTIONARY.md"]:
        if md.exists() and ("{{" in md.read_text(encoding="utf-8") or "{%" in md.read_text(encoding="utf-8")):
            errs.append(f"warning: {md.name} contains '{{{{' or '{{%' (breaks GitHub Pages if .nojekyll is lost)")
    if not (d / "index.html").exists():
        errs.append("warning: no index.html web page yet (run python build_site.py)")
    total = sum(p.stat().st_size for p in d.rglob("*") if p.is_file()) / 1e6
    if total > WARN_PAPER_MB:
        errs.append(f"warning: folder is {total:.1f} MB (aim for < {WARN_PAPER_MB} MB)")

    if determinism and not [e for e in errs if not e.startswith("warning")]:
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / d.name
            shutil.copytree(d, copy, ignore=shutil.ignore_patterns("data"))
            env = dict(os.environ, PYTHONPATH=str(ROOT / "common"))
            res = subprocess.run([sys.executable, "generate.py"], cwd=copy, env=env,
                                 capture_output=True, text=True)
            if res.returncode != 0:
                errs.append("generate.py failed in a clean copy:\n" + res.stderr[-1500:])
            else:
                for p in csvs:
                    q = copy / "data" / p.name
                    if not q.exists() or sha(p) != sha(q):
                        errs.append(f"{p.name}: regenerated file differs from the committed one")
    return errs


# ---- the site loads nothing from other servers ----------------------------------------------------------------------
OUTSIDE = re.compile(r"\s*(?:https?:)?//", re.I)  # an address on another server, with or without "https:"
SCHEME = re.compile(r"\s*[a-z][a-z0-9+.-]*:", re.I)  # data:, blob:, mailto: and the like
JS_ADDRESS = re.compile(r"""["'`]((?:https?:|wss?:)?//[\w-]+(?:\.[\w-]+)+[^"'`\s]*)""", re.I)
CSS_OUTSIDE = re.compile(r"""(?:@import\s+(?:url\(\s*)?|url\(\s*)["']?\s*((?:https?:)?//[^"')\s]+)""", re.I)
# Addresses the site's own scripts may hold in a string, because they only show them as a link or as text.
LINK_ONLY = ("https://github.com/yashaswyakella/EMS", "https://yashaswyakella.github.io/EMS", "https://doi.org/")


class PageLoads(HTMLParser):
    """What a page makes the browser fetch (src, srcset, poster, <object data>, <link href>) and its inline code."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.loads: list[tuple[str, str]] = []
        self.scripts: list[str] = []
        self.styles: list[str] = []
        self._open: tuple[str, list[str]] | None = None

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        for k in ("src", "poster", "data"):
            if k in a:
                self.loads.append((tag, a[k]))
        if "srcset" in a:
            self.loads += [(tag, part.split()[0]) for part in a["srcset"].split(",") if part.strip()]
        if tag in ("link", "base", "image", "use") and "href" in a:
            self.loads.append((tag, a["href"]))
        if "style" in a:
            self.styles.append(a["style"])
        if tag == "script" and not re.search(r"json|text/plain", a.get("type", ""), re.I):
            self._open = ("script", [])
        elif tag == "style":
            self._open = ("style", [])

    def handle_endtag(self, tag):
        if self._open and tag == self._open[0]:
            (self.scripts if tag == "script" else self.styles).append("".join(self._open[1]))
            self._open = None

    def handle_data(self, data):
        if self._open:
            self._open[1].append(data)


def outside_addresses(text: str, kind: str) -> list[str]:
    """Addresses on other servers that a piece of JavaScript ("js") or CSS ("css") holds."""
    if kind == "css":
        return sorted({m.group(1) for m in CSS_OUTSIDE.finditer(text)})
    return sorted({m.group(1) for m in JS_ADDRESS.finditer(text) if not m.group(1).startswith(LINK_ONLY)})


def exists_exact(path: Path) -> bool:
    """The file exists with exactly this spelling: GitHub Pages tells upper from lower case, a Mac does not."""
    path = Path(os.path.normpath(path))
    if not path.exists():
        return False
    try:
        parts = path.relative_to(ROOT).parts
    except ValueError:
        return True
    cur = ROOT
    for part in parts:
        if part not in os.listdir(cur):
            return False
        cur = cur / part
    return True


def check_vendor_and_scripts() -> int:
    """The copied libraries match SHA256SUMS, and no page, script or style sheet loads anything from another server."""
    failed = 0

    def fail(msg: str) -> None:
        nonlocal failed
        print(f"[FAIL] {msg}")
        failed += 1

    vendor = ROOT / "assets" / "vendor"
    sums = vendor / "SHA256SUMS"
    if not sums.exists():
        fail("assets/vendor/SHA256SUMS is missing")
    else:
        listed = set()
        for line in sums.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            digest, name = line.split(None, 1)
            name = name.strip().lstrip("*")
            listed.add(name)
            f = vendor / name
            if not f.exists():
                fail(f"assets/vendor/{name} is missing")
            elif hashlib.sha256(f.read_bytes()).hexdigest() != digest:
                fail(f"assets/vendor/{name} does not match its SHA256SUMS entry")
        for f in sorted(p for p in vendor.rglob("*") if p.is_file() and p.name != ".DS_Store"):
            name = f.relative_to(vendor).as_posix()
            if name not in listed and name not in ("README.md", "SHA256SUMS"):
                fail(f"assets/vendor/{name} is not listed in SHA256SUMS (see assets/vendor/README.md)")

    copy_it = "copy the file into this repository (libraries go in assets/vendor/)"
    own = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts and vendor not in p.parents]
    for f in sorted(p for p in own if p.suffix.lower() in (".html", ".htm", ".js", ".mjs", ".css")):
        rel = f.relative_to(ROOT).as_posix()
        text = f.read_text(encoding="utf-8", errors="replace")
        if f.suffix.lower() == ".css":
            for url in outside_addresses(text, "css"):
                fail(f"{rel} loads {url} from another server; {copy_it}")
            continue
        if f.suffix.lower() in (".js", ".mjs"):
            for url in outside_addresses(text, "js"):
                fail(f"{rel} holds the address {url}. If the script loads it, {copy_it}; "
                     "if it only shows it as a link, add it to LINK_ONLY in check_all.py")
            continue
        page = PageLoads()
        page.feed(text)
        for tag, url in page.loads:
            if OUTSIDE.match(url):
                fail(f"{rel} loads {url} from another server (<{tag}>); {copy_it}")
            elif url.strip() and not url.lstrip().startswith("#") and not SCHEME.match(url):
                if not exists_exact(f.parent / url.strip().split("#")[0].split("?")[0]):
                    fail(f"{rel} loads {url}, which does not exist with that exact spelling; run python build_site.py")
        for code in page.scripts:
            for url in outside_addresses(code, "js"):
                fail(f"{rel} has a script that holds the address {url}; {copy_it}")
        for css in page.styles:
            for url in outside_addresses(css, "css"):
                fail(f"{rel} has a style that loads {url} from another server; {copy_it}")
    return failed


def flat(text: str) -> str:
    """Letters and digits only: the form in which assets/make-io.js compares titles and DOIs."""
    s = "".join(ch for ch in unicodedata.normalize("NFKD", text) if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "", s.lower().replace("&", "and"))


def check_reading_list(html: str, paper_dirs: list[Path]) -> int:
    """The list with which the Make page recognises a reading in an opened PDF and offers the files made for it."""
    def fail(msg: str) -> int:
        print(f"[FAIL] make/index.html, reading list: {msg}")
        return 1

    m = re.search(r'<script type="application/json" id="mk-paper-index">(.*?)</script>', html, flags=re.S)
    if not m:
        return fail("the list is missing; run python build_site.py")
    try:
        index = json.loads(m.group(1).replace("<\\/", "</"))
    except ValueError as e:
        return fail(f"not valid JSON ({e}); run python build_site.py")
    failed = 0
    listed = sorted(str(e.get("dir", "")).rstrip("/") for e in index)
    expected = sorted(d.relative_to(ROOT).as_posix() for d in paper_dirs)
    if listed != expected:
        failed += fail(f"it does not match the paper folders (not listed: {sorted(set(expected) - set(listed))}, "
                       f"listed without a folder: {sorted(set(listed) - set(expected))}); run python build_site.py")
    for e in index:
        name = e.get("id", "?")
        if not (e.get("title") and e.get("cite") and e.get("short") and e.get("files") and e.get("dir")):
            failed += fail(f"{name} lacks a title, a citation, a folder or its files; check the Reference row of its README")
            continue
        paths = list(e.get("docs", [])) + [f"data/{f[0]}" for f in e["files"]]
        gone = [p for p in paths if not exists_exact(ROOT / e["dir"] / p)]
        if gone:
            failed += fail(f"{name}: {', '.join(gone)} not found; run python build_site.py")
        elif sum((ROOT / e["dir"] / p).stat().st_size for p in paths) != e.get("bytes"):
            failed += fail(f"{name}: its files have changed since the page was built; run python build_site.py")
    for key, what in (("title", "title"), ("doi", "DOI"), ("id", "name")):
        vals = [(flat(str(e.get(key, ""))), e.get("id", "?")) for e in index if e.get(key)]
        for i, (a, ida) in enumerate(vals):
            for j, (b, idb) in enumerate(vals):
                if i != j and a in b:
                    failed += fail(f"the {what} of {ida} is contained in the {what} of {idb}, so the page cannot tell the two apart")
    return failed


def paper_like_files() -> list[Path]:
    """Papers and office files, by extension, and PDFs saved under any other name, by their first bytes."""
    found = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or ".git" in p.parts:
            continue
        with p.open("rb") as fh:
            if p.suffix.lower() in FORBIDDEN_EXT or b"%PDF-" in fh.read(1024):
                found.append(p)
    return found


def main(argv: list[str]) -> int:
    determinism = "--determinism" in argv
    filters = [a for a in argv if not a.startswith("-")]
    dirs = sorted(p.parent for p in (ROOT / "papers").glob("*/*/generate.py"))
    all_dirs = list(dirs)
    if filters:
        dirs = [d for d in dirs if any(f.lower() in str(d).lower() for f in filters)]

    failed = 0
    for d in dirs:
        errs = check_paper(d, determinism)
        hard = [e for e in errs if not e.startswith("warning")]
        tag = "FAIL" if hard else ("warn" if errs else " ok ")
        size = sum(p.stat().st_size for p in d.rglob("*") if p.is_file()) / 1e6
        n_csv = len([p for p in (d / "data").glob("*.csv")]) if (d / "data").exists() else 0
        print(f"[{tag}] {d.relative_to(ROOT)}  ({n_csv} csv incl. codebook, {size:.1f} MB)")
        for e in errs:
            print(f"        - {e}")
        failed += bool(hard)

    make_js = ["make-stats.js", "make-dist.js", "make-gen.js", "make-parse.js", "make-io.js", "make-ui.js", "make-view.js"]
    site_files = [".nojekyll", "index.html", "assets/ems.css", "assets/ems.js", "make/index.html",
                  "make/examples/sridhar_2016.json", "templates/make_page.html", "templates/make_ai_prompt.txt"]
    for f in site_files + [f"assets/{j}" for j in make_js]:
        if not (ROOT / f).exists():
            print(f"[FAIL] {f} is missing (needed for the GitHub Pages site; run python build_site.py)")
            failed += 1
    make_page = ROOT / "make" / "index.html"
    if make_page.exists():  # the "Make a dataset" page: every script linked, the template filled in
        html = make_page.read_text(encoding="utf-8")
        for j in make_js:
            if f"assets/{j}" not in html:
                print(f"[FAIL] make/index.html does not load assets/{j}; run python build_site.py")
                failed += 1
        for token in ("EMS_AI_PROMPT", "EMS_EXAMPLE_JSON", "EMS_READING_LIST"):
            if token in html:
                print(f"[FAIL] make/index.html still holds the placeholder {token}; run python build_site.py")
                failed += 1
        failed += check_reading_list(html, all_dirs)
    example = ROOT / "make" / "examples" / "sridhar_2016.json"
    if example.exists():
        try:
            bp = json.loads(example.read_text(encoding="utf-8"))
            p = len(bp.get("variables", []))
            if not p or len(bp.get("correlations", [])) != p:
                raise ValueError("needs variables and one correlation row per variable")
        except ValueError as e:
            print(f"[FAIL] make/examples/sridhar_2016.json: {e}")
            failed += 1
    failed += check_vendor_and_scripts()
    stray = paper_like_files()
    for p in stray:
        print(f"[FAIL] {p.relative_to(ROOT)}: papers and office files must not be in the repository (copyright)")
    files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts and p.name != ".DS_Store"]
    total_mb = sum(p.stat().st_size for p in files) / 1e6
    print(f"\n{len(dirs)} paper folders checked; {failed} failed. Repository: {len(files)} files, {total_mb:.1f} MB.")
    return 1 if failed or stray else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
