#!/usr/bin/env python3
"""Build the EMS website (https://yashaswyakella.github.io/EMS) from the repository itself.

    python build_site.py

Writes static HTML next to the Markdown it comes from:
    index.html                         landing page (from README.md)
    papers/index.html                  all papers
    papers/<topic>/index.html          one page per course block
    papers/<topic>/<paper>/index.html  one page per paper: README + preview of every raw file + data dictionary
    make/index.html                    "Make a dataset from a paper": runs in the browser (assets/make-*.js)

GitHub Pages publishes the repository root as-is (the empty .nojekyll file switches Jekyll off), so the
download links on each paper page point straight at the CSV files in its data/ folder.
Requires markdown-it-py (with linkify) and mdit-py-plugins; see requirements.txt.
"""
from __future__ import annotations

import csv
import html
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from markdown_it import MarkdownIt
from mdit_py_plugins.anchors import anchors_plugin

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from build_all import END, START, TOPICS  # noqa: E402

SITE_URL = "https://yashaswyakella.github.io/EMS/"
REPO_URL = "https://github.com/yashaswyakella/EMS"
BRANCH = "main"
PREVIEW_ROWS = 8
MERMAID_JS = "assets/vendor/mermaid-10.9.8/mermaid.min.js"  # a copy that ships with the site (assets/vendor/README.md)
# Optional last section of a paper README: links to real public data on the publisher's own site (CONTRIBUTING.md).
REAL_HEAD = "## 8. Real public data to try"
MAKE_JS = ["make-stats.js", "make-dist.js", "make-gen.js", "make-parse.js", "make-io.js", "make-ui.js", "make-view.js"]


# --------------------------------------------------------------------------- #
# Markdown
# --------------------------------------------------------------------------- #

def slugify(text: str) -> str:
    """GitHub-style heading anchors."""
    text = re.sub(r"<[^>]+>", "", text).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


MD = MarkdownIt("gfm-like", {"html": True, "linkify": True, "typographer": False})
MD.linkify.set({"fuzzy_link": False, "fuzzy_email": False})  # like GitHub: only http(s):// and www. links
MD.use(anchors_plugin, min_level=1, max_level=4, slug_func=slugify)


def render(md_text: str) -> str:
    out = MD.render(md_text)
    return out.replace("<table>", '<div class="table-scroll"><table>').replace("</table>", "</table></div>")


def inline(md_text: str) -> str:
    return MD.renderInline(md_text)


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


# --------------------------------------------------------------------------- #
# Links
# --------------------------------------------------------------------------- #

def rel_url(from_dir: Path, to_path: Path) -> str:
    return Path(os.path.relpath(to_path, from_dir)).as_posix()


def has_page(d: Path) -> bool:
    d = d.resolve()
    return (d == ROOT or d == ROOT / "papers" or d == ROOT / "make" or d.parent == ROOT / "papers"
            or (d / "generate.py").exists())


def resolve_link(url: str, page_dir: Path) -> str:
    if not url or url.startswith(("#", "mailto:", "http://", "https://", "//")):
        return url
    path, _, frag = url.partition("#")
    frag = f"#{frag}" if frag else ""
    target = (page_dir / path).resolve()
    try:
        rel = target.relative_to(ROOT).as_posix()
    except ValueError:
        return url
    if target.is_dir():
        if has_page(target):
            return rel_url(page_dir, target / "index.html") + frag
        return f"{REPO_URL}/tree/{BRANCH}/{rel}"
    if target.name == "README.md" and has_page(target.parent):
        return rel_url(page_dir, target.parent / "index.html") + frag
    if target.name == "DATA_DICTIONARY.md" and has_page(target.parent):
        if target.parent == page_dir.resolve():
            return "#data-dictionary"
        return rel_url(page_dir, target.parent / "index.html") + "#data-dictionary"
    if target.name == "index.html" and has_page(target.parent):
        return rel_url(page_dir, target) + frag  # a page of this site (may not be built yet)
    if target.suffix.lower() in {".html", ".css", ".js", ".svg", ".png", ".jpg"} and target.exists():
        return rel_url(page_dir, target) + frag  # other website files
    if target.suffix.lower() == ".csv":
        return rel_url(page_dir, target) + frag  # served by GitHub Pages
    return f"{REPO_URL}/blob/{BRANCH}/{rel}{frag}"


def rewrite_links(html_text: str, page_dir: Path) -> str:
    def fix(m: re.Match) -> str:
        new = resolve_link(html.unescape(m.group(1)), page_dir)
        attrs = f'href="{esc(new)}"'
        if new.startswith(("http://", "https://")) and not new.startswith(SITE_URL):
            attrs += ' target="_blank" rel="noopener"'
        return attrs

    return re.sub(r'href="([^"]*)"', fix, html_text)


# --------------------------------------------------------------------------- #
# Paper metadata
# --------------------------------------------------------------------------- #

@dataclass
class Paper:
    dir: Path
    topic: str
    title_md: str
    ptype: str
    unit: str
    n_files: int
    n_rows: int
    real_data: bool = False  # the README has the real-data section

    @property
    def optional(self) -> bool:
        return self.dir.name.endswith("_optional")

    @property
    def short_title(self) -> str:
        return re.split(r":\s", re.sub(r"[*_`]", "", self.title_md), maxsplit=1)[0]


def _table_value(text: str, label: str) -> str:
    m = re.search(rf"\*\*{re.escape(label)}\*\*\s*\|\s*(.+?)\s*\|\s*$", text, flags=re.M)
    return m.group(1).strip() if m else ""


def load_papers() -> list[Paper]:
    papers = []
    for gen in sorted((ROOT / "papers").glob("*/*/generate.py")):
        d = gen.parent
        text = (d / "README.md").read_text(encoding="utf-8") if (d / "README.md").exists() else ""
        title = next((ln[2:].strip() for ln in text.splitlines() if ln.startswith("# ")), d.name)
        files, rows = set(), {}
        cb = d / "data" / "codebook.csv"
        if cb.exists():
            with cb.open(newline="", encoding="utf-8") as fh:
                for r in csv.DictReader(fh):
                    files.add(r["file"])
                    rows[r["file"]] = int(float(r["n_rows"]))
        papers.append(Paper(d, d.parent.name, title, _table_value(text, "Paper type"),
                            _table_value(text, "Unit of analysis in the paper"), len(files), sum(rows.values()),
                            any(ln.strip() == REAL_HEAD for ln in text.splitlines())))
    return papers


def type_badge(ptype: str) -> str:
    plain = re.sub(r"[*_`]", "", ptype)
    return re.split(r"[:;,(]| - | – ", plain, maxsplit=1)[0].strip() or "Paper"


def card(p: Paper, from_dir: Path) -> str:
    href = rel_url(from_dir, p.dir / "index.html")
    opt = '<span class="badge optional">optional</span>' if p.optional else ""
    opt += '<span class="badge real">real data link</span>' if p.real_data else ""
    unit = re.split(r";|, where| \(| — | – ", re.sub(r"[*_`]", "", p.unit), maxsplit=1)[0].strip()
    unit = (unit[:57].rstrip() + "…" if len(unit) > 60 else unit)
    unit = f"Unit: {esc(unit)} · " if unit else ""
    return (
        f'<a class="card" href="{href}"><p class="title">{inline(p.title_md)}</p>'
        f'<span class="badge">{esc(type_badge(p.ptype))}</span>{opt}'
        f'<p class="meta">{unit}{p.n_files} raw file{"s" if p.n_files != 1 else ""} · {p.n_rows:,} rows</p></a>'
    )


def cards_by_topic(papers: list[Paper], from_dir: Path, topics: list[str] | None = None, heading: str = "h3") -> str:
    out = []
    for topic in topics or sorted({p.topic for p in papers}):
        group = [p for p in papers if p.topic == topic]
        if not group:
            continue
        name = TOPICS.get(topic, topic)
        out.append(f'<section class="topic"><{heading} id="{slugify(name)}">{esc(name)}</{heading}><div class="cards">')
        out += [card(p, from_dir) for p in group]
        out.append("</div></section>")
    return "\n".join(out)


# --------------------------------------------------------------------------- #
# Page pieces
# --------------------------------------------------------------------------- #

def page(title: str, body: str, page_dir: Path, description: str = "", crumbs: str = "", scripts: list[str] | None = None) -> str:
    root = rel_url(page_dir, ROOT)
    root = "" if root == "." else root + "/"
    mermaid = f'<script src="{root}{MERMAID_JS}"></script>\n' if "language-mermaid" in body else ""
    extra = "".join(f'<script src="{root}assets/{name}"></script>\n' for name in (scripts or []))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{root}assets/ems.css">
</head>
<body>
<header class="site-header"><div class="wrap">
<a class="brand" href="{root}index.html"><span class="logo">EMS</span><span class="brand-text">Empirical Marketing Strategy</span></a>
<nav><a href="{root}index.html#paper-index">Papers</a><a href="{root}make/index.html">Make a dataset</a><a href="{root}index.html#how-to-use-it-in-the-seminar">How to use</a><a href="{REPO_URL}" target="_blank" rel="noopener">GitHub</a></nav>
</div></header>
<main class="wrap">
{crumbs}
<article class="content">
{body}
</article>
</main>
<footer class="site-footer"><div class="wrap">
<p><strong>EMS: Empirical Marketing Strategy</strong> · synthetic raw data behind the readings of the PhD seminar <em>Marketing Strategy</em>, Bocconi University.</p>
<p>All firms, brands and people in these data are fictitious, and results from them are not replications. Code and data under the MIT licence · <a href="{REPO_URL}" target="_blank" rel="noopener">Source on GitHub</a></p>
</div></footer>
{mermaid}<script src="{root}assets/ems.js"></script>
{extra}</body>
</html>
"""


def crumbs_html(parts: list[tuple[str, str | None]]) -> str:
    bits = [f'<a href="{href}">{esc(label)}</a>' if href else esc(label) for label, href in parts]
    return '<nav class="crumbs">' + "<span>›</span>".join(bits) + "</nav>"


def parse_dictionary(d: Path) -> tuple[list[dict], str]:
    """Return per-file facts from DATA_DICTIONARY.md and the Markdown of its 'Variables by file' part."""
    text = (d / "DATA_DICTIONARY.md").read_text(encoding="utf-8")
    facts = []
    for line in text.splitlines():
        if not line.startswith("| [`"):
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        name = re.search(r"`([^`]+)`", cells[0]).group(1)
        facts.append({"file": name, "mimics": cells[1], "unit": cells[2], "rows": cells[3],
                      "cols": cells[4], "key": cells[5], "size": cells[6]})
    for f in facts:
        m = re.search(rf"^### `{re.escape(f['file'])}`\s*\n\n(.+?)\n\n", text, flags=re.M | re.S)
        f["desc"] = m.group(1).strip() if m else ""
    body = text.split("## Variables by file", 1)[1] if "## Variables by file" in text else ""
    return facts, body


def preview_section(d: Path, facts: list[dict]) -> str:
    parts = [
        '<h3 id="raw-data-preview">What the raw files look like</h3>',
        f'<p class="note">The first {PREVIEW_ROWS} rows of every file, exactly as stored (hatched cells are missing '
        'values). Variable definitions are in the <a href="#data-dictionary">data dictionary</a> below.</p>',
    ]
    for f in facts:
        path = d / "data" / f["file"]
        with path.open(newline="", encoding="utf-8") as fh:
            reader = csv.reader(fh)
            header = next(reader)
            rows = [r for _, r in zip(range(PREVIEW_ROWS), reader)]
        head = "".join(f"<th>{esc(h)}</th>" for h in header)
        body = "".join(
            "<tr>" + "".join(f'<td class="na"></td>' if v == "" else f"<td>{esc(v)}</td>" for v in r) + "</tr>"
            for r in rows
        )
        parts.append(
            f'<section class="rawfile"><h4><code>{esc(f["file"])}</code></h4>'
            + (f'<p class="desc">{inline(f["desc"])}</p>' if f["desc"] else "")
            + f'<p class="facts">Mimics: {inline(f["mimics"])} · One row = {inline(f["unit"])} · '
            f'{esc(f["rows"])} rows × {esc(f["cols"])} columns · {esc(f["size"])} · '
            f'<a href="data/{esc(f["file"])}" download>Download CSV</a></p>'
            f'<div class="table-scroll"><table class="preview"><thead><tr>{head}</tr></thead>'
            f"<tbody>{body}</tbody></table></div></section>"
        )
    return "\n".join(parts)


def dictionary_section(dict_md: str) -> str:
    html_text = render(dict_md)
    out = ['<h2 id="data-dictionary">Data dictionary</h2>',
           '<p class="note">Every variable in every file, with summary statistics. Also available as '
           '<a href="data/codebook.csv" download>data/codebook.csv</a>.</p>']
    for chunk in re.split(r"(?=<h3[^>]*>)", html_text):
        m = re.match(r"<h3[^>]*>(.*?)</h3>(.*)", chunk, flags=re.S)
        if m:
            out.append(f'<details class="dict-file"><summary>{m.group(1)}</summary><div class="inner">{m.group(2)}</div></details>')
        elif chunk.strip():
            out.append(chunk)
    return "\n".join(out)


# --------------------------------------------------------------------------- #
# Pages
# --------------------------------------------------------------------------- #

def build_paper(p: Paper, prev: Paper | None, nxt: Paper | None) -> None:
    d = p.dir
    text = (d / "README.md").read_text(encoding="utf-8")
    lines = text.splitlines()
    h1 = next((i for i, ln in enumerate(lines) if ln.startswith("# ")), None)
    rest = "\n".join(lines[h1 + 1:] if h1 is not None else lines)
    m = re.search(r"^## 3\.", rest, flags=re.M)
    md_a, md_b = (rest[: m.start()], rest[m.start():]) if m else (rest, "")
    facts, dict_md = parse_dictionary(d)

    rel_dir = d.relative_to(ROOT).as_posix()
    actions = (
        '<p class="page-actions">'
        '<a class="chip" href="#raw-data-preview">Preview the raw files</a>'
        '<a class="chip" href="#data-dictionary">Data dictionary</a>'
        + (f'<a class="chip" href="#{slugify(REAL_HEAD[3:])}">Real data to try</a>' if p.real_data else "") +
        f'<a class="chip" href="{REPO_URL}/blob/{BRANCH}/{rel_dir}/generate.py">generate.py</a>'
        f'<a class="chip" href="{REPO_URL}/tree/{BRANCH}/{rel_dir}">Folder on GitHub</a></p>'
    )  # external links get target="_blank" in rewrite_links()

    pager = ['<nav class="pager">']
    pager.append(f'<a href="{rel_url(d, prev.dir / "index.html")}"><span class="label">← Previous</span>{esc(prev.short_title)}</a>'
                 if prev else "<span></span>")
    pager.append(f'<a href="{rel_url(d, nxt.dir / "index.html")}" style="text-align:right"><span class="label">Next →</span>{esc(nxt.short_title)}</a>'
                 if nxt else "<span></span>")
    pager.append("</nav>")

    body = (
        f"<h1>{inline(p.title_md)}</h1>\n{actions}\n"
        + render(md_a)
        + preview_section(d, facts)
        + render(md_b)
        + dictionary_section(dict_md)
        + "\n".join(pager)
    )
    body = rewrite_links(body, d)
    topic_name = TOPICS.get(p.topic, p.topic)
    crumbs = crumbs_html([("EMS", rel_url(d, ROOT / "index.html")),
                          (topic_name, rel_url(d, d.parent / "index.html")),
                          (p.short_title, None)])
    title = re.sub(r"[*_`]", "", p.title_md)
    desc = f"{title}. Synthetic raw data reconstructed from the paper's methodology section (EMS: Empirical Marketing Strategy)."
    (d / "index.html").write_text(page(f"{title} · EMS", body, d, desc, crumbs), encoding="utf-8")


def build_topic(topic_dir: Path, papers: list[Paper]) -> None:
    name = TOPICS.get(topic_dir.name, topic_dir.name)
    body = f"<h1>{esc(name)}</h1>\n" + cards_by_topic(papers, topic_dir, [topic_dir.name], heading="h2").replace(
        f'<h2 id="{slugify(name)}">{esc(name)}</h2>', "")
    crumbs = crumbs_html([("EMS", rel_url(topic_dir, ROOT / "index.html")),
                          ("Papers", rel_url(topic_dir, ROOT / "papers" / "index.html")), (name, None)])
    (topic_dir / "index.html").write_text(page(f"{name} · EMS", body, topic_dir, f"EMS papers: {name}", crumbs),
                                          encoding="utf-8")


def build_papers_index(papers: list[Paper]) -> None:
    d = ROOT / "papers"
    body = "<h1>All papers</h1>\n" + cards_by_topic(papers, d, heading="h2")
    crumbs = crumbs_html([("EMS", rel_url(d, ROOT / "index.html")), ("Papers", None)])
    (d / "index.html").write_text(page("All papers · EMS", body, d, "All EMS papers by course block", crumbs),
                                  encoding="utf-8")


def build_home(papers: list[Paper]) -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    lines = text.splitlines()
    start = next((i for i, ln in enumerate(lines) if ln.startswith("> ")), 0)
    body_md = "\n".join(lines[start:])
    if START in body_md and END in body_md:
        pre, rest = body_md.split(START, 1)
        body_md = pre + "\nEMS_PAPER_INDEX\n" + rest.split(END, 1)[1]
    body = render(body_md).replace("<p>EMS_PAPER_INDEX</p>", cards_by_topic(papers, ROOT))
    body = rewrite_links(body, ROOT)
    n_files = sum(p.n_files for p in papers)
    n_rows = sum(p.n_rows for p in papers)
    hero = f"""<section class="hero">
<p class="eyebrow">PhD seminar · Marketing Strategy · Bocconi University</p>
<h1>EMS: Empirical Marketing Strategy</h1>
<p class="lede">See the raw data behind every reading. Each dataset is rebuilt from the paper's methodology section,
so you can construct the variables and rerun the models yourself.</p>
<p class="cta"><a class="btn" href="#paper-index">Browse the papers</a>
<a class="btn ghost" href="make/index.html">Make a dataset from a paper</a>
<a class="btn ghost" href="{REPO_URL}" target="_blank" rel="noopener">View on GitHub</a>
<a class="btn ghost" href="{REPO_URL}/archive/refs/heads/{BRANCH}.zip">Download everything (ZIP)</a></p>
<ul class="stats"><li><b>{len(papers)}</b>papers</li><li><b>{n_files}</b>raw files</li><li><b>{n_rows:,}</b>rows of synthetic data</li></ul>
</section>"""
    desc = ("Synthetic raw datasets reconstructed from the methodology sections of the readings of a PhD seminar "
            "in marketing strategy, so students can build the variables and rerun the models themselves.")
    (ROOT / "index.html").write_text(page("EMS: Empirical Marketing Strategy", hero + body, ROOT, desc),
                                     encoding="utf-8")


def paper_index(papers: list[Paper]) -> list[dict]:
    """What the Make page needs to recognise a reading-list paper in a PDF and offer the data already made for it.

    Titles and DOIs come from the '**Reference**' row of each paper's README; the file facts from its data dictionary.
    """
    index = []
    for p in papers:
        ref = _table_value((p.dir / "README.md").read_text(encoding="utf-8"), "Reference")
        title = re.search(r"\(\d{4}\)\.\s+(.+?)\s*\*", ref)
        if not title:
            raise SystemExit(f"{p.dir.name}/README.md: the Reference row must read 'Authors (year). Title. *Journal* ...'")
        doi = re.search(r"https://doi\.org/(\S+)", ref)
        cite, _, short = re.sub(r"[*_`]", "", p.title_md).partition(": ")
        facts, _ = parse_dictionary(p.dir)
        docs = ["README.md", "DATA_DICTIONARY.md", "data/codebook.csv"]
        index.append({
            "id": re.sub(r"^[a-z]_|_optional$", "", p.dir.name),
            "cite": cite,
            "short": short,
            "title": title.group(1).rstrip("."),
            "doi": doi.group(1).rstrip(".") if doi else "",
            "dir": p.dir.relative_to(ROOT).as_posix() + "/",
            "docs": docs,
            "files": [[f["file"], f["mimics"], f["unit"], f["rows"], f["cols"]] for f in facts],
            "bytes": sum((p.dir / x).stat().st_size for x in docs + [f"data/{f['file']}" for f in facts]),
        })
    ids = [e["id"] for e in index]
    if len(set(ids)) != len(ids):
        raise SystemExit("two paper folders share a name once the letter prefix is dropped")
    return index


def build_make(papers: list[Paper]) -> None:
    """The in-browser page that turns a paper's descriptives and correlations into a practice dataset."""
    d = ROOT / "make"
    body = (ROOT / "templates" / "make_page.html").read_text(encoding="utf-8")
    body = re.sub(r"^<!--.*?-->\n", "", body, flags=re.S)
    prompt = (ROOT / "templates" / "make_ai_prompt.txt").read_text(encoding="utf-8").strip()
    example = (d / "examples" / "sridhar_2016.json").read_text(encoding="utf-8").strip().replace("</", "<\\/")
    listed = json.dumps(paper_index(papers), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    body = body.replace("EMS_AI_PROMPT", esc(prompt)).replace("EMS_EXAMPLE_JSON", example).replace("EMS_READING_LIST", listed)
    body = rewrite_links(body, d)
    crumbs = crumbs_html([("EMS", rel_url(d, ROOT / "index.html")), ("Make a dataset", None)])
    desc = ("Turn a paper's table of means, SDs and correlations into a synthetic practice dataset, in the browser, "
            "and check which of its results the numbers alone reproduce.")
    (d / "index.html").write_text(page("Make a dataset from a paper · EMS", body, d, desc, crumbs, scripts=MAKE_JS),
                                  encoding="utf-8")


def main() -> int:
    papers = [p for p in load_papers() if (p.dir / "README.md").exists() and (p.dir / "DATA_DICTIONARY.md").exists()]
    for i, p in enumerate(papers):
        build_paper(p, papers[i - 1] if i > 0 else None, papers[i + 1] if i + 1 < len(papers) else None)
    for topic_dir in sorted(t for t in (ROOT / "papers").iterdir() if t.is_dir()):
        build_topic(topic_dir, papers)
    build_papers_index(papers)
    build_make(papers)
    build_home(papers)
    print(f"Site built: index.html + make/ + {len(papers)} paper pages "
          f"(publish the repository root with GitHub Pages; see README).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
