# Wies & Moorman (2015): Going Public

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Wies, S., & Moorman, C. (2015). Going public: How stock market listing changes firm innovation behavior. *Journal of Marketing Research, 52*(5), 694–709. https://doi.org/10.1509/jmr.13.0289 |
| **Course block** | Innovation (Sessions 7–8) |
| **Paper type** | Empirical: secondary panel data |
| **Unit of analysis in the paper** | Firm-year (Eqs. 1, 3 and 4) and product launch (Eq. 2) |
| **Raw files here** | 14 CSV files, 139,521 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

Page numbers are the printed pages of the article. The data are described in "Method" (pp. 698–700).

- **Data sources** ("Data Sources", p. 698): six archival sources. A launch-tracking database (Datamonitor's ProductLaunch Analytics) covers new CPG products that U.S. firms introduced in U.S. food, drug and mass retailers. EDGAR and SDC Platinum give IPO dates (Global New Issues) and mergers and acquisitions. Compustat gives annual accounting data. ReferenceUSA and CRSP give public status and firm age. Factiva gives press coverage. The IRI Marketing Factbook gives category-level (industry) controls.
- **Sample frame and period** (p. 698): U.S. firms in the launch database, 1980–2011. IPOs cluster in the mid-1990s (Figure 1, p. 700).
- **Sample construction / filters** ("Sample", p. 698, and footnote 1):
  - Start from 215,668 launch records.
  - Drop records with no identifiable company or with incomplete category or breakthrough information (434).
  - Drop companies with only one product in the period (28,709).
  - Check each remaining firm in ReferenceUSA for an IPO in 1980–2011, and take the IPO date from the S-1 filing.
  - Drop non-U.S. firms, firms without an unambiguous Compustat match, all-private and all-public firms, and firm-years after a delisting (145,798 in total).
  - Use the SDC M&A data to credit launches to the right firm.
  - Changeover firms need at least three years before and after the IPO, so IPOs after March 2009 are excluded (footnote 1).
- **Final sample:**
  - From p. 698: 207 changeover (IPO) firms with 3,954 firm-years, and a benchmark of 158 firms that stayed private throughout, with 3,433 firm-years and 18,160 launches.
  - From Table 3 (p. 701): the estimation samples are 7,387 firm-years (Eqs. 1 and 3), 40,731 launches (Eq. 2) and 2,848 firm-years (Eq. 4).
  - Descriptive statistics are in Table 2 (p. 700).
- **Key measures** ("Measures", pp. 698–699): see Section 3 below.
- **Models** ("Modeling and Estimation Approach", pp. 699–700):
  - Eqs. 1–3 are linear models with firm fixed effects and year dummies.
  - Eq. 4 is a probit with year dummies.
  - All four use firm-clustered standard errors.
  - The follow-up and endogeneity analyses (pp. 702–705) add industry moderators (Eq. 5), a going-private sample, seasoned equity offerings, selection corrections and placebo tests.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/productlaunch_records.csv` | Datamonitor ProductLaunch Analytics | a launch record (one new product) | 53,028 |
| `data/ra_category_coding.csv` | Two research assistants' IRI-category coding (pp. 698–699) | a launch record of a linked company | 50,779 |
| `data/link_marketer_company.csv` | Research team's match of launch-database companies to the directory | a marketer code | 611 |
| `data/referenceusa_directory.csv` | ReferenceUSA business directory | a company | 513 |
| `data/identifier_links.csv` | Research team's crosswalk to SDC and Compustat identifiers | a company | 513 |
| `data/crsp_listing_spells.csv` | CRSP header and delisting information | a listing spell | 352 |
| `data/compustat_funda.csv` | Compustat Fundamentals Annual | a firm-fiscal year | 6,780 |
| `data/sdc_new_issues.csv` | SDC Global New Issues (with S-1 filing dates) | an IPO, follow-on offering or withdrawn filing | 407 |
| `data/sdc_mergers.csv` | SDC Mergers & Acquisitions | a deal | 208 |
| `data/factiva_article_counts.csv` | Factiva company searches | a company-year | 11,883 |
| `data/factiva_yearly_volume.csv` | Factiva search totals | a year | 32 |
| `data/iri_factbook_category_year.csv` | IRI Marketing Factbook, category pages | an IRI category-year | 1,504 |
| `data/iri_factbook_manufacturer_shares.csv` | IRI Marketing Factbook, manufacturer share tables | a category-year-manufacturer | 12,864 |
| `data/crosswalk_iri_sic.csv` | Researcher-built crosswalk (assumed) | an IRI category | 47 |

The keys chain through the files:

- `marketer_code` (launch database) links to `company_id` (directory), the firm key used throughout.
- `company_id` links to `cusip6` (SDC) and `gvkey` (Compustat) in `identifier_links.csv`.
- CRSP spells carry `gvkey` and `permno`.

```mermaid
flowchart LR
  PL[productlaunch_records] --> L[Launches by firm and year]
  LK[link_marketer_company] --> L
  MA[sdc_mergers] --> L
  RA[ra_category_coding] --> NC[New-to-the-firm category]
  L --> NC
  L --> INN["Innovations, variety, breakthroughs"]
  DIR[referenceusa_directory] --> S["Sample and Public"]
  IDL[identifier_links] --> S
  NI[sdc_new_issues] --> S
  CR[crsp_listing_spells] --> S
  DIR --> AGE[Firm age]
  CR --> AGE
  FA[factiva_article_counts] --> PR[Press coverage]
  FV[factiva_yearly_volume] --> PR
  IC[iri_factbook_category_year] --> IND["Purchasing frequency, HHI, industry growth"]
  IS[iri_factbook_manufacturer_shares] --> IND
  XW[crosswalk_iri_sic] --> IND
  CS[compustat_funda] --> AE[Appropriation emphasis]
  INN --> M[("Eqs. 1–4, Table 3")]
  NC --> M
  S --> M
  AGE --> M
  PR --> M
  IND --> M
  M --> F[("Eq. 5 and follow-up analyses, pp. 702–705")]
  AE --> F
  NI --> F
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Firm and its launches | Drop launch records with a blank `marketer_code`, `pla_category` or rating flag. Drop companies with a single launch. Map `marketer_code` to `company_id` with `link_marketer_company.csv` (a firm can have several codes). For completed majority acquisitions in `sdc_mergers.csv`, move the target's launches dated after `date_effective` to the acquirer (issuer codes map to `company_id` through `identifier_links.csv`). | p. 698 |
| Changeover firms and private benchmark | IPO date is the earliest completed `IPO` row in `sdc_new_issues.csv` (via `cusip6`). Keep U.S.-incorporated firms, IPOs up to 31 March 2009, at least three launch years before the IPO, and `compustat_match == "unique match"`. Benchmark firms have no completed IPO and no CRSP listing. Firms already listed at their first launch are all-public and drop out. | p. 698, footnote 1 |
| Firm-year panel | One row per firm and year, from the firm's first recorded launch year to 2011, or to the delisting year (`listing_end` in `crsp_listing_spells.csv`, via `gvkey`). Years with no launches are zeros (assumed). | p. 698; Table 3 |
| Public (focal variable) | 1 from the IPO year on (the IPO year is coded 1, assumed); 0 before the IPO and always 0 for benchmark firms. | p. 699 |
| Firm innovations (Eq. 1 DV; control in Eqs. 2–4) | Count launches per firm-year and take ln(1 + count). | p. 698; Eq. 1, p. 699 |
| Innovation variety (Eq. 2 DV) | ln(`n_skus`) for each launch. | p. 698; Eq. 2, p. 699 |
| Breakthrough innovations (Eq. 3 DV) | A launch is a breakthrough if any of the six flags is `Y` (`new_market`, `new_positioning`, `new_merchandising`, `new_packaging`, `new_formulation`, `new_technology`). Take ln(1 + count) per firm-year. | p. 698; Eq. 3, p. 700 |
| New-to-the-firm category (Eq. 4 DV) | Give each launch an IRI category from `ra_category_coding.csv`, and decide how to resolve the coders' disagreements. The variable is 1 if, in that year, the firm launches in a category absent from its earlier launches, else 0. Estimate on firm-years with at least one launch. Decide how to code the firm's first launch year (assumed 0 here). | pp. 698–699; Eq. 4, p. 700 |
| Firm age | `year − founding_year` from `referenceusa_directory.csv`. If `founding_year` is blank, use the year of the first CRSP `listing_start`. | p. 699 |
| Press coverage (size proxy) | `n_articles / universe_articles` of the same year. The paper calls the count "weighted" without saying how; the share of the year's search universe is an assumption. | p. 699 |
| Industry purchasing frequency | Map IRI categories to SIC codes with `crosswalk_iri_sic.csv`. Average `purchase_frequency` over the categories of the firm's industry, by year. Industry here is the directory's `primary_sic`: the paper says Compustat, which private firms lack. | p. 699 |
| Industry concentration (HHI) | Turn category shares (`iri_factbook_manufacturer_shares.csv`) times category sales into manufacturer shares of the industry, then sum the squared shares. Decide what to do with the "All other" line (excluded here). | p. 699 |
| Eq. 5 moderators | **Industry sales growth:** three-year compound growth of summed `dollar_sales_musd`. **Demand instability:** SD of yearly industry growth (window length not given; 5 years assumed). **Appropriation emphasis:** (`xad` − `xrd`) / `at`, averaged over Compustat firms in the industry-year (via `sich`). **HHI:** as above. Mean-center each moderator and interact it with Public. | pp. 702–703, Eq. 5 |
| SEO exposure | Cumulative count of completed `Follow-on offering` rows, interacted with Public. | p. 704 |
| IPO offer size (magnitude correction) | `offer_amount_musd` of the IPO row; available for about half of the IPO firms. | p. 704 |
| Going-private sample | Firms listed before their first launch whose CRSP spell ends with `went private` (leveraged buyouts in `sdc_mergers.csv`). Keep firms with at least three years either side of the delisting. Public is 1 while listed, and the going-private effect is minus its coefficient. | pp. 703–704 |
| Selection into going public | Probit on benchmark firm-years and pre-IPO changeover firm-years. The outcome is 1 in the IPO year, 0 before, and missing afterwards. Predictors are press, `hq_state`, age and industry dummies. | p. 704 |
| Withdrawn IPO filings | Rows of `sdc_new_issues.csv` with a `withdrawn_date`. The planned IPO date is taken as `filing_date` (assumed). | p. 705 |

## 4. Raw-data quirks you will have to handle

- **Records the filters must remove** (`productlaunch_records.csv`): 150 records have a blank `marketer_code`, 99 a blank `pla_category`, and 181 have no rating flags. About 2,000 marketer codes have a single launch; these are single-product companies and are not in the link table.
- **One firm, several codes:** 94 companies have two or three marketer codes, so count launches by `company_id`. A few secondary codes have only one launch. Dropping one-launch *codes* before linking removes them; dropping one-product *firms* after linking keeps them. Choose one and say which.
- **Mergers:**
  - Acquired IPO firms keep launching under their own codes for one to four years after the deal.
  - Only completed acquisitions of a majority stake should move those launches to the acquirer.
  - `sdc_mergers.csv` also holds rows that should not move launches: withdrawn deals, minority stake purchases (10–49%), and leveraged buyouts by management or investor groups (blank `acquirer_cusip6`).
- **Out-of-scope firms** you should end up dropping:
  - 6 non-U.S. firms (`incorporation_country`);
  - 4 IPO firms with `compustat_match == "multiple candidate gvkeys"`;
  - 3 IPOs after March 2009;
  - 5 IPO firms with fewer than three launch years before the IPO (two of them launch only after listing);
  - 130 firms already listed at their first launch: 40 stay listed throughout (they are also the acquirers) and 90 later go private (the follow-up sample);
  - 60 Compustat firms with no launches, which are needed only for the industry appropriation measure.
- **Status is a history, not a snapshot:** `status_at_lookup` in the directory is the status on the day of the search. An acquired IPO firm shows up as a subsidiary, and a firm that went private shows up as private. Build Public from SDC and CRSP dates.
- **Delistings:** firm-years after `listing_end` belong to no sample (p. 698). `delist_reason` separates acquisitions, going-private deals and exchange delistings.
- **Compustat back-fill:** for IPO firms, Compustat rows can start up to two fiscal years before the IPO (prospectus data). A Compustat row is not evidence that a firm is public.
- **Fiscal years:** `datadate` months vary, and about 40% of rows do not end in December. `fyear` follows the Compustat convention: fiscal years ending January–May belong to the previous year.
- **Units:** USD millions for `sale`, `at`, `xad`, `xrd`, `offer_amount_musd` and `dollar_sales_musd`; thousands for `emp`; percent for shares and household penetration.
- **Missing, not zero:**
  - `xad` is blank in 34% of Compustat rows and `xrd` in 53% when not reported.
  - `sich` is blank in 5% of rows and, for some IPO firms, differs from the directory's `primary_sic`.
  - `offer_amount_musd` is blank for about half of the IPOs.
- **Founding years:** 8 companies have no founding year in the directory. The paper's fallback, the first CRSP date, gives negative ages in the pre-IPO years of an IPO firm. Compare your minimum age with Table 2 (p. 700).
- **Category coding:** the two coders agree on 99.4% of records (the paper reports 99%, p. 699). Disagreements concentrate on launch-database labels that straddle two IRI categories.
- **IRI share tables:** each table lists the leading manufacturers plus an "All other" line (blank `share_rank`). Shares are rounded to 0.1 and sum to 100 within a category-year. A manufacturer label that recurs across categories of the same department is the same manufacturer, which is what makes an industry-level HHI possible.
- **Factiva coverage grows** roughly a hundredfold between 1980 and 2011 (`factiva_yearly_volume.csv`), so raw counts are not comparable across years. Company-years with no articles appear as zeros.
- **SKU top-code:** `n_skus` is capped at 99, the Table 2 maximum (treated as a top-code; assumed).

## 5. How the synthetic data were calibrated

- **Matched to the paper:**
  - **Sources, units and period** (pp. 698–699). Launch years run 1980–2011, and the number of IPOs per year follows Figure 1 (p. 700) approximately.
  - **Sample sizes.** 207 changeover and 158 private firms (p. 698). The Section 3 choices give:
    - 7,377 firm-years (paper 7,387): 3,890 changeover vs. 3,954, and 3,487 private vs. 3,433;
    - 40,681 launches (Eq. 2 N = 40,731), of which 18,577 by private firms (p. 698: 18,160);
    - 2,932 firm-years with at least one launch (Eq. 4 N = 2,848).
  - **Table 2 (p. 700), approximately** (paper values in brackets):
    - innovations M 5.52, SD 18.3, max 357 [5.513, 19.668, 295];
    - SKUs per launch 2.35 / 3.52 / max 99 [2.296 / 3.106 / 99];
    - breakthroughs .32 / 1.23 [.324 / 1.343];
    - new-to-the-firm category .080 [.078];
    - Public .277 [.282];
    - age 40.6 / 37.2 [41.0 / 41.0];
    - purchasing frequency 3.85 / 2.01, range .93–15.9 [3.93 / 1.80, .917–15.873];
    - HHI .26 / .29 [.249 / .259];
    - press .003 / .008 [.003 / .012].
  - **Other reported figures:**
    - press correlates .55 / .54 / .31 with sales, assets and employees in public firm-years [.51 / .47 / .32, p. 699];
    - SEOs per changeover firm M .70, SD 1.46, max 9 [.61, 1.40, 9; p. 704];
    - IPO proceeds available for 104 of 207 firms [p. 704];
    - 90 going-private firms, 77 with three years on each side [pp. 703–704];
    - 36 withdrawn IPO filers [p. 705];
    - about 3% of new-category entries involve two categories in the same year [p. 698].
- **Built-in relationships (direction only):**
  - Going public raises both the chance of launching in a year and the number launched, phased in over the first post-IPO years (H1).
  - It raises SKUs per launch (H2).
  - It lowers the probability that a launch is a breakthrough (H3), after a rise in the year before the IPO (compare Figure 2, p. 702).
  - It lowers new-category entry (H4).
  - Older firms and firms with many launches in a year enter new categories less often. More launches mean fewer SKUs per launch and more breakthroughs (the signs of the controls in Table 3).
  - Industry growth, appropriation emphasis and concentration soften the breakthrough decline of public firms, and demand instability barely matters (Eq. 5, p. 703).
  - More SEOs deepen the decline (p. 704).
  - Going private reverses the launch, SKU and new-category effects but leaves breakthrough rates unchanged (pp. 703–704).
  - Press coverage tracks firm size and rises around the IPO.
  - IPO timing does not depend on past launches, and withdrawn filers show no change at their planned IPO date (p. 705).
  - **Check with a reference pipeline built on the Section 3 choices:**
    - Public: positive in Eqs. 1–2 and negative in Eqs. 3–4, all p < .01. In Eq. 1 it is ≈ .11, an 11.5% Halvorsen–Palmquist effect.
    - ln innovations: negative in Eqs. 2 and 4 and positive in Eq. 3.
    - Age: negative in Eq. 4.
    - These are the signs of Table 3 (p. 701).
    - Eq. 5 interactions: all four signs match p. 703. In this draw, instability is significant and HHI is not; the paper reports the reverse.
- **Not matched / simplified (assumed):**
  - **Out-of-scope records are a sample.** They let you practise every filter but are not the full funnel (53,028 records here, not 215,668), so your drop counts will not equal the 434 / 28,709 / 145,798 on p. 698.
  - **Launch totals follow the tables.** p. 698 attributes 40,724 launches to the changeover firms. Table 2 (5.513 × 7,387) and Table 3 (40,731 launches in Eq. 2) imply about 40,700 launches in total, and the data follow the tables. Changeover firms have about 22,100 launches.
  - **Panel window.** The paper does not say when a firm's panel starts. Here it starts at the first launch year, which reproduces the reported firm-year counts closely.
  - **Controls are not calibrated.** Purchasing frequency, HHI and press have no or small built-in effects, so their coefficients need not match Table 3 (press, for example, comes out positive in Eqs. 3–4).
  - **Invented components.** Categories are real IRI-style CPG categories with invented numbers. The IRI–SIC crosswalk, the manufacturer labels, all money amounts and the press weighting are invented. The HHI pooling, the age fallback, the first-year coding of the new-category variable and the instability window are assumptions.
  - **Not provided.** Wards/D&B revenues (footnote 2, p. 699) and the data behind the insider-trading, CEO-tenure and analyst checks (p. 705, footnote 9) are not included.

## 6. Exercises

1. **Read first.** Read "Data Sources", "Sample" and "Measures" (pp. 698–699) and footnote 1.
   - For each of the six sources, write down its unit of observation and the key you would use to link it to the others.
   - Then check the launch counts on p. 698 against the Ns in Tables 2 and 3 (pp. 700–701). How many launches enter Eq. 2, and which reading of p. 698 is consistent with that?
2. **Build the sample.** Apply the filters of p. 698 and footnote 1 in the paper's order, and keep a funnel table (records → companies → firms → firm-years). Compare with 207 / 158 firms and 3,954 / 3,433 firm-years. Which choices move your N most?
   - (a) Dropping one-launch codes before or after linking them to firms.
   - (b) Which `sdc_mergers.csv` deals should move launches.
   - (c) When a firm's panel starts and ends.

   The paper lists all-private firms among the deletions yet keeps 158 of them as the benchmark. What do you think was dropped?
3. **Construct the variables** in Section 3 and reproduce Table 2 (p. 700). Where do you differ, and why might that be? Pay attention to:
   - the first launch year in the new-to-the-firm measure;
   - the CRSP fallback for age, given the minimum of 2 in Table 2;
   - the "All other" line and the pooling in the HHI;
   - how you weight Factiva counts.
4. **Estimate the main model.**
   - Estimate Eqs. 1–4 (pp. 699–700) with firm-clustered standard errors and compare signs with Table 3 (p. 701).
   - Convert the Eq. 1 Public coefficient into a percentage effect as the paper does (p. 699).
   - Then add age to Eq. 1 next to the firm and year fixed effects. What happens, and what does it imply for the age coefficients that Table 3 reports for Eqs. 1–3?
5. **Push further.** Pick one of the following and state what variation identifies the effect:
   - (a) Build the Eq. 5 moderators (pp. 702–703) from IRI and Compustat. Do industry conditions soften the breakthrough decline?
   - (b) Assemble the going-private sample (pp. 703–704). Do the effects reverse, and which do not?
   - (c) Run the SEO exposure test (p. 704).
   - (d) Run the selection probit (p. 704) and the withdrawn-IPO placebo (p. 705).
   - (e) Plot event-time means for changeover firms and compare with Figure 2 (p. 702).
6. **Boxes and arrows.** Draw the model behind H1–H4 (pp. 697–698) and the moderators on p. 703, and label each box with the column(s) that measure it.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).
