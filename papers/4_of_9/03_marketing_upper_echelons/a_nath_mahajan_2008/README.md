# Nath & Mahajan (2008): Chief Marketing Officers in Top Management Teams

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Nath, P., & Mahajan, V. (2008). Chief marketing officers: A study of their presence in firms' top management teams. *Journal of Marketing, 72*(1), 65–81. https://doi.org/10.1509/jmkg.72.1.065 |
| **Course block** | Marketing and Upper Echelons (Sessions 5–6) |
| **Paper type** | Empirical: secondary panel data (Compustat plus hand-coded filings and biographies) |
| **Unit of analysis in the paper** | Firm-year for the CMO-presence models (Models 1–2); firm for Model 3 and the performance models |
| **Raw files here** | 7 CSV files, 60,189 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

Paraphrased, with pointers to the journal's page numbers. Read the paper itself before using the files.

- **Data sources:** Compustat for sales, R&D, advertising, employees, segment sales and the performance measures; the list of executive officers in each firm's 10-K or proxy statement for the TMT and CMO presence; executive biographies from 10-Ks, Bloomberg, Dun & Bradstreet and company websites, coded by trained research assistants; branding strategy coded by two coders from media and analyst reports, 10-Ks and websites; the firm's customer profile coded from the 10-K business description (pp. 71–72).
- **Sample frame and period:** every Compustat firm with at least $250 million in sales in fiscal 2002, the midpoint of a 2000–2004 observation window (p. 70).
- **Sample construction / filters:** firms with missing data on the model's factors are dropped, and so are industries that do not report R&D (retailing is the example given) (p. 70).
- **Final sample:** 167 firms; footnote 7 (p. 70) gives the split by two-digit SIC. Table 1 (p. 73) pools 668 firm-years (167 firms × 2001–2004); the GEE models use 645 firm-years and Model 3 uses 167 firms (Table 2 notes, p. 75); the performance models use 156 firms (Tobin's q) and 165 firms (sales growth) (Table 3 notes, p. 76).
- **Descriptive facts worth checking against your build:** CMO prevalence by year, the share of firms that always / never have a CMO, the share of CMOs whose title is literally "Chief Marketing Officer", and the share of TMTs with a finance executive (all p. 70); mean TMT size (p. 71); coder agreement (p. 71); availability of biographies (p. 71); CMO prevalence by industry (footnote 12, p. 79).
- **Key measures and models:** see Section 3.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/compustat_company.csv` | Compustat company header | firm (whole universe, not only the sample) | 2,425 |
| `data/compustat_funda_annual.csv` | Compustat Fundamentals Annual, 1998–2004 | firm-fiscal year | 13,837 |
| `data/compustat_segments.csv` | Compustat historical segments | firm-year-source filing-segment | 26,790 |
| `data/tmt_officer_listings.csv` | Executive-officer lists in 10-Ks and proxy statements, 2000–2004 | firm-year-filing-executive | 9,643 |
| `data/executive_career_spells.csv` | Biographies coded by research assistants | executive-career spell | 6,583 |
| `data/branding_strategy_codes.csv` | Two-coder content analysis of branding strategy | firm-round-coder | 731 |
| `data/customer_profile_codes.csv` | Coding of the 10-K business description | firm | 180 |

```mermaid
flowchart LR
  FA["compustat_funda_annual + compustat_company"] --> INN["Innovation and differentiation: R&D and advertising intensity minus SIC2 median"]
  FA --> HHI["Market concentration: HHI at SIC2"]
  FA --> CTL["Firm size, prior performance"]
  SEG["compustat_segments"] --> DIV["Diversification: entropy"]
  L["tmt_officer_listings"] --> CMO["CMO presence"]
  L --> STR["COO presence, divisionalization"]
  L --> EXP["TMT marketing and general-management experience"]
  SP["executive_career_spells"] --> EXP
  SP --> CEO["Outsider CEO, CEO tenure"]
  L --> CEO
  BR["branding_strategy_codes"] --> BRD["Corporate branding"]
  CP["customer_profile_codes"] --> B2C["B2C or mixed vs B2B"]
  INN --> M1[("Models 1-3: logit / GEE for CMO presence")]
  HHI --> M1
  DIV --> M1
  EXP --> M1
  CEO --> M1
  BRD --> M1
  B2C --> M1
  STR --> M1
  CTL --> M1
  CMO --> M1
  FA --> PERF["Tobin's q, sales growth, ROA: SIC2-median adjusted, averaged 2000-04"]
  CMO --> M4[("Table 3: OLS of performance on CMO presence")]
  PERF --> M4
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Sample | 2002 sales screen in the funda file; drop industries without R&D; keep firms with usable data on every factor (Compustat items *and* the hand codes) | p. 70, fn. 7 |
| CMO presence (DV) | From the officer list of each firm-year, flag an officer whose title contains the word marketing (the paper also accepted titles with branding or corporate marketing). Firm-year dummy | p. 71 |
| Innovation, differentiation | `xrd/sale` and `xad/sale`, minus the two-digit-SIC median of the same ratio computed over **all** Compustat firms with data that year; lagged one year | pp. 71–72; Table 1 note a |
| Corporate branding | Final code per firm: the round-2 code where the two coders agree, otherwise the round-3 code; 1 = corporate, 0 = house of brands or mixed; constant over time | p. 71; Table 1 note b |
| Diversification | Entropy of business-segment sales (total; related and unrelated versions) using four-digit segment SICs; also a 0/1 diversified dummy | p. 71 |
| TMT marketing / general-management experience | For each officer with a biography, does any spell (up to the year) fall in marketing-related functions (marketing, sales, advertising, brand management, customer service) or general management (division or region head; top executive without a functional portfolio)? Take the share of the TMT, excluding the CMO; alternative: share of years of experience | p. 71; Table 1 note d |
| Outsider CEO | The CEO (title in the listing) had spent zero years in the firm before becoming CEO, from the CEO's spells at the focal firm | pp. 71–72 |
| Market concentration | HHI of sales shares within the two-digit SIC over all Compustat firms (four- and eight-firm ratios as alternatives); lagged | p. 72 |
| Controls | ln(employees); CEO tenure; COO presence (title); share of officers who are divisional heads; prior sales growth less the industry median; B2C or mixed vs B2B; year | p. 72; Table 1 |
| Models 1–2 | Pooled logit estimated by GEE over 2001–2004, time-varying regressors lagged (except outsider CEO, size, COO, CEO tenure, divisionalization); Model 2 swaps median adjustment for SIC dummies | pp. 72, 74; Table 2 |
| Model 3 | Cross-sectional logit: CMO = 1 if present in more than half of 2000–2004; regressors averaged; diversification × size (mean-centred) added post hoc | p. 74; Table 2 |
| Performance models | Tobin's q (Chung–Pruitt approximation) and sales growth, less SIC2 medians, averaged 2000–2004; prior performance = the 1999 value; OLS | p. 72, p. 74; Table 3 |
| Endogeneity check | Add the residual of a logit of CMO presence to the performance model | fn. 10, p. 74 |

## 4. Raw-data quirks you will have to handle

- **The Compustat files cover the whole universe** (2,425 firms in 10 R&D-reporting and 4 retail industries), because the industry medians and the HHI are computed over all firms, not only the sample. You have to find the 167 sample firms yourself.
- **Fiscal years:** `fyear` follows the Compustat convention (fiscal years ending January–May belong to the previous `fyear`); several fiscal year-end months appear (`fyr`).
- **Missing is not zero:** `xrd` is missing for the retail industries and for some other firms; `xad` is missing for the many firms that never report advertising. A few sample firms skip one year, which is why the GEE sample has fewer firm-years than 167 × 4. Whether a firm with one unreported year stays in the sample is a judgment call; the paper's Ns (167 firms, 645 firm-years) are consistent with keeping it.
- **`emp` is in thousands** (Compustat convention); the paper's mean of ln(employees) is about 8.65.
- **Market data:** some sample firms have no share price (`prcc_f`, `csho` missing), so Tobin's q cannot be computed for them; two sample firms enter Compustat in 1999, so their 1999 sales growth is missing.
- **Segments:** business (`BUSSEG`) and geographic (`GEOSEG`) segments are mixed; many fiscal years appear twice, as first reported (`srcdate == datadate`) and as restated in the next filing; segment sales do not add up exactly to `sale`; occasionally two segments share a four-digit SIC (aggregate them before computing entropy).
- **Officer lists:** some firm-years come from both the 10-K and the proxy statement (deduplicate on `exec_id`); the proxy version abbreviates some titles; titles vary in case and wording (for example abbreviations of marketing, or branding instead of marketing). Sales-only titles are not CMOs under the paper's rule, but sales does count as marketing *experience*.
- **Promotions and successions:** the same `exec_id` can change title between years (for example a COO who becomes CEO, or a sales head who is retitled as head of marketing). Table 1 note d tells you how to treat a future CMO who already sits in the TMT.
- **Biographies:** about 5% of officers have no biography (no rows in `executive_career_spells.csv`); the paper drops them from the experience measures. `end_year` is missing when the spell was ongoing at the last filing.
- **Hand codes with gaps:** some firms could not be classified (`insufficient_information` in the branding file, `unclear` customer profile); they drop out of the sample.
- **Finance-executive vacancies:** a few firm-years list no finance executive.

## 5. How the synthetic data were calibrated

- **Matched to the paper:** 167 sample firms with footnote 7's industry split, 2000–2004 window and $250M screen (p. 70); Ns of 668 / 645 firm-years and 167 / 165 / 156 firms (Tables 1–3); CMO prevalence of about 42% with similar persistence (about a quarter always, about 45% never; p. 70); about 19% of CMOs with the formal CMO title, rising over time; about 97% of firm-years with a finance executive (p. 70); TMT size about 9.8 (SD 3.7) vs 9.65 (3.71) (p. 71); about 95% of officers with a biography, median 12 years of biographical information (p. 71); coder agreement of 80.2% and 93.6% vs 80.5% and 93.4% (p. 71); CEO change in roughly a tenth of firm-years (fn. 11). Table 1 means and SDs are matched approximately (your build should give roughly: CMO .42, innovation −.01 (.11), differentiation .01 (.03), corporate branding .49, diversification .32 (.40), TMT marketing experience .15 (.14), general-management experience .57 (.21), outsider CEO .35, HHI .04 (.03), ln employees 8.6 (1.5), CEO tenure 7.0 (8.0), COO .30, divisionalization .17 (.15), prior performance .07 (.35), B2C/mixed .42). CMO prevalence by industry is close to footnote 12 (e.g. about 57% in SIC 73, 18% in SIC 28).
- **Built-in relationships (direction only):** CMO presence rises with innovation, differentiation, corporate branding and an outsider CEO; diversification lowers it in small firms and raises it in large ones; homophily (TMT marketing experience, +) and the opposite pull of general-management experience (−) are built in at the firm level; market concentration has no effect. Tobin's q depends on innovation, differentiation, size, ROA and sales growth (+) and on an outsider CEO (−); sales growth falls with diversification and ROA and is persistent. **There is no CMO term in any performance equation.**
- **What the verification gives (our estimates on correctly built variables):** Model 1 (GEE): innovation +, differentiation +, corporate branding +, outsider CEO + and diversification × size + are significant; diversification, the two TMT-experience shares, market concentration and the other controls are not, as in Table 2. Model 3: the same signs, but in our data the two TMT-experience shares are not significant (the paper finds them significant only in Model 3, "partial support"). Table 3: CMO presence has no effect on Tobin's q or on sales growth, while innovation, differentiation, size, sales growth (and, more weakly, ROA) raise q and an outsider CEO lowers it.
- **Not matched / simplified (assumed):** the size and composition of the non-sample Compustat universe, industry medians and q levels (tuned so that the sample's industry-adjusted means resemble Table 1); title wording and executive careers (synthetic templates); the coder process; how CMO presence evolves within firms; the timing of CEO successions. Only one branding code per firm is generated (constant over time, as the paper assumes). Model 2's industry dummies and the related/unrelated split are left for you to construct; they were not targeted.

## 6. Exercises

1. **Read first.** Read "Sample", "Data Sources and Measures" and "Controls" (pp. 70–72). List every filter in the order you would apply it and note which ones need only Compustat and which need hand-collected data. Before touching the files, predict how many firms survive each step.
2. **Build the sample.** Apply the 2002 sales screen, the R&D-industry filter and the data-completeness rule, then merge the hand codes. Do you get 167 firms with footnote 7's industry split? Which reading of "without missing data" gives you the 645 firm-years of Table 2 note a, and which gives fewer?
3. **Code CMO presence from titles** following p. 71. Compare a literal match on the word marketing with a match that also accepts branding and abbreviations. How many firm-years change? Then compute the yearly prevalence, the always/never shares and the share of CMOs with the formal title, and compare them with p. 70.
4. **Reproduce Table 1 and estimate Models 1 and 3.** Pay attention to Table 1 note d (which officers enter the experience shares, and in which year) and to the lag structure on p. 72. Compare signs and significance with Table 2. Why might the TMT-experience coefficients differ between the firm-year GEE and the firm-level logit? Then reproduce Figure 2 (p. 77): predicted CMO probability by size quartile for diversified and undiversified firms.
5. **Push further: the performance null.** Estimate Table 3, then the control-function check in footnote 10. What would you need to believe for the null to mean "CMOs do not matter"? List the identification problems a cross-section of five-year averages cannot solve (selection on the factors of Table 2, few within-firm switches, heterogeneous effects). Then read Germann, Ebbes and Grewal (2015) in [`../b_germann_ebbes_grewal_2015`](../b_germann_ebbes_grewal_2015/): contrast the two papers' samples, periods, definitions of CMO presence, performance measures and identification strategies, and explain how each design could produce its conclusion.
6. **Boxes and arrows.** Redraw Figure 1 (p. 66) and label each box with the column(s) and file(s) that measure it. Add the performance model, which the paper describes but does not draw.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).
