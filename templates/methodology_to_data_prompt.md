# From a methodology section to raw data: the blueprint

Use this when a new paper joins the reading list. Part A is the checklist to fill in from the paper (by hand or
with an LLM's help). Part B is a prompt that turns the completed blueprint into a `generate.py` that follows this
repository's conventions. Either way, **check every line against the paper**: an LLM will confidently invent sample
sizes, variable definitions and data sources that look plausible.

---

## Part A: the data blueprint (answer from the paper, with page numbers)

**1. Design**
- What kind of study is this? (secondary panel / survey / field or lab experiment / meta-analysis / content
  analysis / transaction data / conceptual)
- What is the unit of analysis in the main model (firm-year, firm-quarter, respondent, store-week, ad, effect
  size…)? Is it the same in every model?

**2. Raw sources**, for each one:
- Name of the source (e.g. Compustat, CRSP, I/B/E/S, ExecuComp, a proprietary retailer, a survey, coders).
- What one row of the source looks like *as delivered* (e.g. one daily return per security; one answer per
  respondent and item; one line item per basket).
- Identifiers and how this source links to the others (gvkey, permno, CUSIP, dates, respondent id, store id…).
- Frequency and period covered.

**3. Sample**
- Sampling frame (e.g. S&P 1500 firms, ACSI-covered firms, managers in high-tech SBUs).
- Filters, in order, and how many units each removes.
- Final N (units, periods, observations) and where it is reported.

**4. Measures**, for each construct in the conceptual model:
- Definition in the paper and its operationalisation (formula, items, coding rule, window).
- Raw inputs it needs (which source, which fields).
- Transformations (logs, lags, ratios, scale averages, residuals from a first-stage model, industry adjustment).
- Reported descriptive statistics (mean, SD, range) and the table they come from.

**5. Model and identification**
- Main specification(s) and estimator.
- Controls, fixed effects, clustering.
- Endogeneity/selection concerns and how they are addressed (instruments, control functions, matching, Heckman,
  Gaussian copula, panel VAR…).
- Main results: sign, rough magnitude, significance, and the table they come from.

**6. What the data cannot tell you**
- Anything the paper does not report (e.g. the distribution of a control variable). These become explicit
  assumptions in the README.

---

## Part B: prompt for drafting `generate.py`

Paste the completed blueprint (not the PDF) after the prompt below.

```text
You are helping build a teaching repository of SYNTHETIC raw datasets that mimic the structure of the data
behind published marketing papers. Using the data blueprint below, write a Python script `generate.py` that:

1. Creates one pandas DataFrame per raw source, in the form the source would deliver it BEFORE any of the
   authors' transformations (e.g. daily returns rather than betas, item-level survey answers rather than scale
   means, line items rather than joint-purchase indicators).
2. Matches the paper's units, identifiers, frequency, period, number of units and approximate final N, and
   includes some out-of-sample units that the paper's filters remove.
3. Calibrates means/SDs to the reported descriptive statistics and builds the paper's main relationships into
   the data-generating process so that the main model, estimated on correctly constructed variables, recovers
   the paper's signs (not exact coefficients).
4. Adds a few realistic, documented quirks (missing when not reported, fiscal-year misalignment, link tables,
   reverse-worded items).
5. Uses only synthetic identities (no real firms, brands, people or tickers) and only numpy + pandas, with a
   fixed seed.
6. Uses the repository helper module `msdata` (import header and main() as in templates/generate_template.py):
   ms.paths, ms.rng, ms.save_csv, and a CODEBOOK dict documenting every column, passed to
   ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE).

After the script, list: (a) what was matched to the paper (with page/table references from the blueprint),
(b) every assumption made where the blueprint is silent, and (c) the quirks a student will need to handle.

DATA BLUEPRINT:
<paste here>
```

Then write the paper's `README.md` from `templates/README_template.md`, run `python generate.py` and
`python check_all.py`, and estimate the main model yourself to confirm the signs.
