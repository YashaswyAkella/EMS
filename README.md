# EMS: Empirical Marketing Strategy PhD semniar (Bocconi University)

**The raw data behind the readings.** Synthetic datasets that show what the **raw data** behind each reading of the
PhD seminar *Marketing Strategy* (Bocconi University, 2027) look like. Each dataset is reconstructed from the
paper's **methodology section**.

🌐 **Website:** <https://yashaswyakella.github.io/EMS> · 📦 **Repository:** <https://github.com/yashaswyakella/EMS>

> ⚠️ **Everything here is synthetic.** The files mimic the *structure* of each paper's data (sources, units of
> observation, identifiers, variables, sample size, time span) and are calibrated so that the main analyses point in
> the paper's direction. They are **not** the authors' data, contain no real firms, people or brands, and results
> obtained from them are **not** replications and must not be cited as evidence.

## Why this exists (my thoughts only: bias)

Language models now summarise a paper in seconds, so it is easy to "cover" a reading without ever working through
it. The part a summary skips is the part a researcher most needs: how the authors turned messy raw sources into the
variables in their tables. Marketing-strategy papers are also hard to replicate in class, because authors rarely
share their data (much of it is licensed, proprietary or confidential).

This repository rebuilds that missing piece for every paper on the reading list: a **raw dataset that looks like
what the authors started from**, as described in their methodology section. The data are not cleaned or merged, and
no variables are pre-built. To use them you have to read the paper closely: which sources were merged, on which
keys, which filters were applied, how each construct was measured, and which model was estimated.

## What you get for each paper

| File | What it is |
|---|---|
| `README.md` | What the methodology section says about the data (with page and table pointers), the raw files, how to go from raw data to the paper's variables, the quirks you will meet, how the data were calibrated, and exercises |
| `data/*.csv` | The raw files, one per source the paper uses (e.g. a Compustat-like annual file, CRSP-like daily returns, item-level survey answers, coder ratings, basket line items) |
| `DATA_DICTIONARY.md` | Every variable in every file: description, units, type, missingness and summary statistics |
| `data/codebook.csv` | The same dictionary in machine-readable form |
| `generate.py` | The seeded script that produced the files, so every assumption is inspectable |

Some paper pages end with a section *Real public data to try*, and their cards carry the tag *real data link*.
The section points to real data that a public body or a publisher offers on its own pages, and gives the
publisher's terms. Those data are not part of EMS: nothing from them is stored here.

## How to use it in the seminar

1. **Read the paper first**, especially the data, measures and model sections.
2. Open the paper's folder. Before opening the CSVs, sketch how you expect the raw data to look, then compare.
3. **Build the sample and the variables** following the paper (the README's Section 3 tells you which files feed which
   construct, not how to code it).
4. **Reproduce the descriptive table** and **estimate the main model**. Compare signs with the paper and explain any
   differences.
5. For the session summary, map every box in your *boxes-and-arrows* figure to the columns that measure it.

Conceptual papers (frameworks, editorials, methods overviews) have no data of their own. Their folders hold an
**operationalisation dataset**: the raw data you would need to test the paper's framework. Each of these READMEs
says so at the top.

## Make a dataset from any paper

The website's [Make a dataset](https://yashaswyakella.github.io/EMS/make/) page turns a paper's table of means,
standard deviations and correlations into practice data with the same statistics. It works for any empirical paper,
including papers that are not on the reading list.

1. **Get the numbers.** Paste the table from the PDF, open the PDF itself (it is read in your browser and never
   uploaded), or give the paper and the page's prompt to an AI chat and paste back its answer.
2. **Check them** against the paper in an editable grid, and set how each variable is spread: normal, skewed, many
   zeros, 0/1, count, rating scale or a bounded share.
3. **Describe the sample:** a cross-section, or a panel of units observed over time.
4. **List the key results** (optional): the outcome, the predictor and the sign the paper reports.
5. **Make the file.** Download `data.csv`, a codebook, the blueprint (to reload and edit later) and a README. The page
   sets the paper's statistics next to the file's and shows which of the paper's result signs follow from the
   correlations alone.

These rows reproduce only what the table reports: there are no raw sources to merge and no interactions or lags
built in. They are for practising estimation and checking a paper's numbers. The paper folders are where you
practise building the data.

If the PDF you open is one of the readings, the page recognises it by its title or DOI. It then lists the raw files
already made for that paper and offers them as one ZIP, with a link to the paper's page.

## Paper index

<!-- PAPER-INDEX:START -->

### 1. Exploring the Field of Marketing Strategy (Sessions 1–2)

| Paper | Type | Raw files | Rows |
|---|---|---|---|
| [Rutz & Watson (2019): Endogeneity and Marketing Strategy Research](papers/01_exploring_the_field/a_rutz_watson_2019/) | Conceptual (operationalisation dataset) | 15 | 116,461 |
| [Rust, Lemon & Zeithaml (2004): Return on Marketing](papers/01_exploring_the_field/b_rust_lemon_zeithaml_2004/) | Survey (a consumer survey plus secondary inputs, used to illustrate a customer-equity model) | 9 | 4,494 |
| [Gielens & Steenkamp (2026): The Evolution of Marketing-Mix Effectiveness](papers/01_exploring_the_field/c_gielens_steenkamp_2026/) | Empirical: secondary panel data (household-panel purchases in 34 countries; rolling-window elasticities, brand-level trends, then a moderator regression) | 18 | 816,222 |
| [Katsikeas, Morgan, Leonidou & Hult (2016): Assessing Performance Outcomes in Marketing](papers/01_exploring_the_field/d_katsikeas_et_al_2016/) | Content analysis (systematic review of 998 empirical articles) | 6 | 9,965 |
| [Chandy, Johar, Moorman & Roberts (2021): Better Marketing for a Better World](papers/01_exploring_the_field/e_chandy_johar_moorman_roberts_2021/) | Conceptual (operationalisation dataset): an editorial for a special issue. Its only data are a 44-person survey of the journal's editorial board and a text analysis. Both are reported as a handful of summary numbers. | 7 | 199,175 |

### 2. Marketing Meets Wall Street / Influencer Marketing (Sessions 3–4)

| Paper | Type | Raw files | Rows |
|---|---|---|---|
| [Srivastava, Shervani & Fahey (1998): Market-Based Assets and Shareholder Value](papers/02_marketing_meets_wall_street/a_srivastava_shervani_fahey_1998/) | Conceptual (operationalisation dataset). **The paper has no data and no methodology section.** These files are the raw data a researcher could put together to test the framework. They were generated by a process that follows the framework's arrows, and every effect size is our assumption. | 15 | 119,016 |
| [Tuli & Bharadwaj (2009): Customer Satisfaction and Stock Returns Risk](papers/02_marketing_meets_wall_street/b_tuli_bharadwaj_2009/) | Empirical: secondary panel data (ACSI + CRSP + Compustat + Fama–French factors) | 9 | 410,785 |
| [Chakravarty & Grewal (2016): Analyst Earning Forecasts and Advertising and R&D Budgets](papers/02_marketing_meets_wall_street/c_chakravarty_grewal_2016/) | Empirical: secondary panel data (Compustat + I/B/E/S + ExecuComp/proxy statements + CEO biographies + Kantar + CRSP) | 13 | 383,054 |
| [Anderson, Chandy & Zia (2018): Pathways to Profits](papers/02_marketing_meets_wall_street/d_anderson_chandy_zia_2018/) | Field experiment: three-arm randomised controlled trial (screening survey, paper baseline, training records, two electronic follow-up surveys) | 10 | 27,736 |
| [Beichert, Bayerl, Goldenberg & Lanz (2024): Revenue Generation Through Influencer Marketing](papers/02_marketing_meets_wall_street/e_beichert_bayerl_goldenberg_lanz_2024/) | Empirical: secondary sales data from influencer-specific discount codes, linked to Instagram and third-party data, plus three field studies. **Built from the open-access full text of the article. The web appendices (A–L) were not available, so the reach and cost imputation and the field-study details are assumptions. Check them against the paper's Data section and web appendices.** | 12 | 101,272 |

### 3. Marketing and Upper Echelons (Sessions 5–6)

| Paper | Type | Raw files | Rows |
|---|---|---|---|
| [Nath & Mahajan (2008): Chief Marketing Officers in Top Management Teams](papers/03_marketing_upper_echelons/a_nath_mahajan_2008/) | Empirical: secondary panel data (Compustat plus hand-coded filings and biographies) | 7 | 60,189 |
| [Germann, Ebbes & Grewal (2015): The Chief Marketing Officer Matters!](papers/03_marketing_upper_echelons/b_germann_ebbes_grewal_2015/) | Empirical: secondary panel data (Compustat, CRSP and hand-collected filings); panel, IV and control-function estimators | 10 | 72,840 |
| [Feng, Morgan & Rego (2015): Marketing Department Power and Firm Performance](papers/03_marketing_upper_echelons/c_feng_morgan_rego_2015/) | Empirical: secondary panel data (ExecuComp, Compustat, CRSP, USPTO) plus a small validation survey; a title-based power index, stochastic-frontier capability scores and a dynamic panel (system GMM) | 16 | 400,268 |
| [Kashmiri & Mahajan (2017): CEOs' Political Ideologies, Innovation, Shareholder Value and Risk](papers/03_marketing_upper_echelons/d_kashmiri_mahajan_2017/) | Empirical: secondary panel data (ExecuComp, proxy statements, Compustat, CRSP, individual political contribution records, Capital IQ announcements, executive biographies, letters to shareholders); random-effects negative binomial and GLS random-effects models, bootstrapped mediation, a two-step IV and change regressions around CEO turnover | 16 | 212,440 |
| [Kumar, Borah, Sharma & Akella (2021): CMO Discretion and Firms' Internationalization](papers/03_marketing_upper_echelons/e_kumar_borah_sharma_akella_2021/) | Empirical: secondary panel data (Compustat, ExecuComp-type executive pay and dates, Bloomberg revenue breakdowns and company pages, Yahoo Finance prices, LinkedIn and other executive profiles); random-effects panel model with a control-function correction for three endogenous discretion measures, a Heckman selection check, and scale and scope models | 9 | 262,665 |

### 4. Innovation (Sessions 7–8)

| Paper | Type | Raw files | Rows |
|---|---|---|---|
| [Chandy & Tellis (1998): Organizing for Radical Product Innovation](papers/04_innovation/a_chandy_tellis_1998/) | Survey (mail survey, one key informant per strategic business unit) | 2 | 704 |
| [Rubera & Kirca (2012): Firm Innovativeness and Its Performance Outcomes](papers/04_innovation/b_rubera_kirca_2012/) | Meta-analysis | 4 | 2,541 |
| [Wies & Moorman (2015): Going Public](papers/04_innovation/c_wies_moorman_2015/) | Empirical: secondary panel data | 14 | 139,521 |
| [Sorescu, Chandy & Prabhu (2003): Sources and Financial Consequences of Radical Innovation](papers/04_innovation/d_sorescu_chandy_prabhu_2003/) | Empirical: secondary panel data (firm-year counts) plus an event study of FDA approvals | 15 | 140,979 |
| [Akella, Kopalle, Noble, Nordfält & Grewal (2026): The Impact of Interdepartmental Distance on Joint Sales in Retail Stores](papers/04_innovation/e_akella_kopalle_noble_nordfalt_grewal_2026/) | Empirical: secondary panel data (store blueprints plus weekly department sales), followed by an online experiment | 10 | 146,977 |
| [Sorescu & Spanjol (2008): Innovation's Effect on Firm Value and Risk](papers/04_innovation/f_sorescu_spanjol_2008_optional/) | Empirical: secondary panel data (new-product records linked to stock-market, accounting, advertising and M&A data) | 11 | 594,662 |

### 5. Digital and AI-Enabled Strategies (Sessions 9–10)

| Paper | Type | Raw files | Rows |
|---|---|---|---|
| [Grewal, Satornino, Davenport & Guha (2024): How generative AI is shaping the future of marketing](papers/05_digital_and_ai/a_grewal_satornino_davenport_guha_2024/) | Conceptual (operationalisation dataset) | 6 | 33,898 |
| [Joshi & Hanssens (2010): The Direct and Indirect Effects of Advertising Spending on Firm Value](papers/05_digital_and_ai/b_joshi_hanssens_2010/) | Empirical: secondary time-series data (firm-by-firm VAR/VEC persistence models on monthly advertising, accounting and stock-return series) | 11 | 73,731 |
| [Sridhar, Germann, Kang & Grewal (2016): Relating Online, Regional, and National Advertising to Firm Value](papers/05_digital_and_ai/c_sridhar_germann_kang_grewal_2016/) | Empirical: secondary panel data (Kantar Media Ad\$pender media spending merged with Compustat) | 4 | 45,237 |
| [Nam & Kannan (2014): The Informational Value of Social Tagging Networks](papers/05_digital_and_ai/d_nam_kannan_2014/) | Empirical: secondary panel data (social bookmarking tags + CRSP + Compustat + I/B/E/S + news and blog counts) | 16 | 101,658 |
| [Tellis, MacInnis, Tirunillai & Zhang (2019): What Drives Virality (Sharing) of Online Digital Content?](papers/05_digital_and_ai/e_tellis_macinnis_tirunillai_zhang_2019/) | Empirical: content analysis (human coding of YouTube video ads) combined with share counts collected from social-media APIs | 11 | 51,405 |
| [Arora, Chakraborty & Nishimura (2025): AI–Human Hybrids for Marketing Research](papers/05_digital_and_ai/f_arora_chakraborty_nishimura_2025_optional/) | Empirical: qualitative interviews (Study 1) and a concept-test survey (Study 2), each re-run with LLM-generated respondents | 13 | 32,554 |

<!-- PAPER-INDEX:END -->

## Getting started

Browse the papers and preview every raw file on the website, download single files there, or get everything
(green **Code** button on GitHub → *Download ZIP*, or clone):

```bash
git clone https://github.com/yashaswyakella/EMS.git
```

The CSV files are already included; you only need Python to regenerate them.

```python
# Python
import pandas as pd
df = pd.read_csv("papers/02_marketing_meets_wall_street/b_tuli_bharadwaj_2009/data/acsi_scores_wide.csv")
```

```r
# R
df <- read.csv("papers/02_marketing_meets_wall_street/b_tuli_bharadwaj_2009/data/acsi_scores_wide.csv")
```

```stata
* Stata
import delimited using "papers/02_marketing_meets_wall_street/b_tuli_bharadwaj_2009/data/acsi_scores_wide.csv", clear
```

To regenerate everything and check the repository (requires `numpy` and `pandas`):

```bash
pip install -r requirements.txt
python build_all.py     # re-creates every data/ folder and refreshes the index above
python check_all.py     # structure, documentation and file-size checks
```

## Repository layout

```
├── papers/
│   ├── 01_exploring_the_field/
│   ├── 02_marketing_meets_wall_street/
│   ├── 03_marketing_upper_echelons/
│   ├── 04_innovation/
│   └── 05_digital_and_ai/
│       └── <paper>/            README.md · DATA_DICTIONARY.md · generate.py · data/ · index.html (web page)
├── common/msdata.py            shared helpers (calendars, IDs, scales, codebook checks)
├── templates/                  README and generator templates, methodology-to-data blueprint,
│                               the Make-a-dataset page (make_page.html) and its AI prompt (make_ai_prompt.txt)
├── assets/                     website style sheet and script; make-*.js runs the Make-a-dataset page
│   └── vendor/                 pdf.js and Mermaid, copied in so the site needs no other server
├── make/                       the Make-a-dataset page (built) and its example blueprint
├── index.html                  website home page (built from this README)
├── build_all.py                regenerate all data, the index and the website
├── build_site.py               rebuild only the website
├── check_all.py                validate every paper folder
└── CONTRIBUTING.md             conventions for adding a paper
```

The website at <https://yashaswyakella.github.io/EMS> is this repository published with GitHub Pages: every paper
folder has an `index.html` that shows its README, the first rows of each raw file and the data dictionary.

## Adding a paper

See [CONTRIBUTING.md](CONTRIBUTING.md). In short: fill in the data blueprint in
[`templates/methodology_to_data_prompt.md`](templates/methodology_to_data_prompt.md) from the paper's methodology
section, copy [`templates/generate_template.py`](templates/generate_template.py) and
[`templates/README_template.md`](templates/README_template.md) into a new folder, then run `python generate.py` and
`python check_all.py`.

## Ground rules

- The papers themselves are **not** included (copyright). Get them through your library. A PDF opened on the
  *Make a dataset* page is read in your own browser and is never uploaded or saved. `check_all.py` fails if a PDF
  is found anywhere in the repository.
- Paper descriptions are paraphrased, with page and table references; survey items are described, not reproduced.
- All firms, brands, people and identifiers are fictitious. Industry codes, countries and media types are real
  categories.
- Real data are linked, never copied. A *Real public data to try* section links only to the publisher's own
  pages and states the publisher's terms, with the date the links were checked. No real dataset is stored in
  this repository or served by this site. `check_all.py` fails if such a section links anywhere but a publisher's
  site on its list.

## Citation and licence

Code and synthetic data: MIT licence (see [LICENSE](LICENSE)). The two libraries in `assets/vendor/` keep their own
licences (pdf.js: Apache-2.0; Mermaid: MIT; see [assets/vendor/README.md](assets/vendor/README.md)). If you use
these materials, cite the repository (see [CITATION.cff](CITATION.cff)) **and the original papers**.

The MIT licence covers what is in this repository. It does not cover the real data that some paper pages link
to: those stay with their publishers, under the publishers' own terms, which each page states next to
the link.
