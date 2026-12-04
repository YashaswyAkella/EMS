# Adding a paper (conventions)

Every paper gets a folder with a fixed structure, so students always know where to look.
These conventions also apply when a new paper joins the reading list.

```
papers/<NN_topic>/<letter>_<firstauthor>_<secondauthor>_<year>/
├── README.md            # written by hand from templates/README_template.md
├── generate.py          # builds the synthetic raw data (start from templates/generate_template.py)
├── DATA_DICTIONARY.md   # written by generate.py, never by hand
└── data/
    ├── <raw_source_1>.csv
    ├── <raw_source_2>.csv
    └── codebook.csv     # written by generate.py
```

## Workflow

1. **Read the methodology section** (data, measures, sample, model) and the descriptive-statistics table. Write down
   every raw source the authors used, the unit of observation of each, how the sources link, the sample period, the
   filters, the final N, and how each construct is measured. `templates/methodology_to_data_prompt.md` lists the
   questions to answer (it also works as a prompt if you use an LLM to draft the blueprint, but check every item
   against the paper).
2. **Design the raw files.** One CSV per raw source (or per logical table of a source), as the source would deliver
   it, *before* the authors' transformations.
3. **Write `generate.py`** from the template: build each table, save it with `ms.save_csv`, and document it in
   `CODEBOOK`. `ms.write_documentation` refuses to finish if a column is undocumented, a key is not unique, or a
   file is too large.
4. **Write `README.md`** from the template. Keep the **Reference** row in the form
   `Authors (year). Title. *Journal, volume*(issue), pages. https://doi.org/...`: the *Make a dataset* page takes the
   title and the DOI from it, to recognise the paper when someone opens its PDF.
5. **Check:** `python generate.py`, then `python check_all.py` from the repository root.
6. **Rebuild the website:** `python build_site.py` (or `python build_all.py`, which also does it), then commit the
   new and changed `index.html` files together with the data.

## Publishing the website

The site <https://yashaswyakella.github.io/EMS> is the repository itself, served by GitHub Pages:
*Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: `main`, folder `/ (root)`*.
The empty `.nojekyll` file at the root must stay: it tells GitHub to serve the pre-built HTML as-is. After every
push, the site updates within a minute or two.

The *Make a dataset* page (`make/index.html`) is built from `templates/make_page.html` and
`templates/make_ai_prompt.txt`, with the example blueprint in `make/examples/`. Its code is in `assets/make-*.js` and
runs entirely in the visitor's browser, so the site stays static. `build_site.py` also writes the reading list
into the page (each paper's title, DOI and files), which is how the page recognises a reading in an opened PDF and
offers its data; `check_all.py` fails if that list no longer matches the folders. The PDF reader (pdf.js) and the
diagram library (Mermaid) are copied into `assets/vendor/`, so the site loads no code from other servers; that
folder's README gives their versions, sources and licences, and how to update them.

To look at the site on your own computer, serve the folder instead of double-clicking a page: run
`python -m http.server` in the repository folder and open <http://localhost:8000>. Opened straight from a folder the
pages display, but browsers do not let the *Make a dataset* page start its PDF reader.

## Rules for the data

**Raw, not analysis-ready.** Students should build the paper's variables themselves. Give them the inputs, not the
regressors: daily returns rather than betas, item-level survey answers rather than scale means, Compustat-style
items (`at`, `sale`, `xad`, `xrd`, `ceq`, `csho`, `prcc_f`, …) rather than Tobin's q, coder-level ratings rather than
consensus codes, transaction lines rather than joint-purchase indicators.

**Faithful structure.** Match the paper's sources, units, frequency, sample period, number of units, and approximate
final N. Where the paper applies filters (e.g. drops financial firms or firms with missing data), include some units
that the filters should remove, so applying them is part of the exercise.

**Calibrated, then labelled.** Where the paper reports descriptive statistics, match means, SDs and the main
correlations approximately. Build the paper's key relationships into the data-generating process so the main model,
estimated on correctly constructed variables, gives the paper's *signs*. Do not chase exact coefficients. Record
what you matched and what you assumed in README section 5.

**Realistic quirks, documented.** Use a few of the things real raw data have: values missing when not reported,
fiscal years ending in different months, identifiers that must be linked through a link table, reverse-worded
survey items, units in millions, duplicated or out-of-scope rows. List every quirk in README section 4. Don't add
noise for its own sake.

**Synthetic identities only.** The units observed in the data (firms, brands, products, ads, stores, people,
tickers) are always fictitious. Use the helpers in `common/msdata.py` (`ms.gvkeys`, `ms.permnos`, `ms.ids`) or
neutral labels such as `Firm 0042`, `Brand_B`, `Airline_3`. Real *categories* (SIC/NAICS codes, industries,
countries, journals, media types, US states) are fine, and so are the names of the data sources and platforms a
file imitates (Compustat, CRSP, I/B/E/S, ACSI, YouTube, …), because they describe where such data come from.

**Reproducible and light.** numpy + pandas only, a fixed `SEED`, under a minute to run. Each CSV must stay under
25 MB (GitHub's browser-upload limit); aim for a few MB per paper. Round floats sensibly (`decimals=` in
`ms.save_csv`).

## Rules for the text

- **Paraphrase; never paste.** Do not copy sentences, survey items or tables from the paper. Describe survey items in
  your own words and point to the paper's appendix for the exact wording. Numbers (sample sizes, means, SDs,
  coefficients) are fine to use, with a page or table reference.
- **Never add the PDF** of a paper to the repository (`.gitignore` blocks `*.pdf`).
- **Separate what the paper says from what you assumed.** Use page/table references for the former; say
  "assumed" for the latter.
- **Don't replace the reading.** The README points into the paper (sections, pages, tables); it does not summarise
  the findings in a way that makes reading unnecessary.

## Real public data (optional README section 8)

A paper's README may end with `## 8. Real public data to try`: a pointer to real, public data that resemble one
of the paper's sources. The repository must stay free of other people's data, so the rules are strict:

- **Link, never copy.** Do not put the data, or any extract of them, in the repository. Link only to the
  publisher's own pages (its website, or its own repository), never to a copy that someone else uploaded (a
  Kaggle or GitHub mirror, a shared drive).
- **Add a link only if the data can really be had.** Open the page yourself and confirm that the data can be
  downloaded or queried there, free of charge, today.
- **State the terms as the publisher states them**, in your own words, and link to the page where the publisher
  states them. If you cannot find such a page, do not add the link.
- **Say what differs.** Name the file in the folder that the data correspond to, and how they differ from the
  paper's data. They are not the authors' data and will not reproduce the paper.
- **Date the check** in the *Checked* row, and open every link again before each course.

Copy the section from a paper that has one (for example `papers/05_digital_and_ai/b_joshi_hanssens_2010`): the
note under the heading and the seven rows are fixed, and `check_all.py` fails if one is missing. It also fails
if the section holds an address outside `REAL_DATA_SITES` in `check_all.py`; add a publisher's site to that list
only after you have opened it and read its terms. Outside this section, a paper's README links to nothing but
the paper's DOI. `build_site.py` adds the *real data link* tag to the paper's card and a *Real data to try*
button to its page.

## Conceptual and review papers

Some readings have no data of their own (frameworks, editorials, reviews). Their folders hold an
**operationalisation dataset**: the raw data a researcher would need to test the paper's framework or propositions,
or (for reviews) the coded corpus the authors analysed. Say so in the README's first table ("Paper type:
Conceptual, operationalisation dataset") and explain which propositions each file lets students test.
