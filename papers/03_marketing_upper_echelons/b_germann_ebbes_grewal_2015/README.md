# Germann, Ebbes & Grewal (2015): The Chief Marketing Officer Matters!

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Germann, F., Ebbes, P., & Grewal, R. (2015). The chief marketing officer matters! *Journal of Marketing, 79*(3), 1–22. https://doi.org/10.1509/jm.14.0244 |
| **Course block** | Marketing and Upper Echelons (Sessions 5–6) |
| **Paper type** | Empirical: secondary panel data (Compustat, CRSP and hand-collected filings); panel, IV and control-function estimators |
| **Unit of analysis in the paper** | Firm-year (Samples 1–4, 2000–2004 and 2000–2011); firm-month for the calendar-time portfolio behind Jensen's alpha |
| **Raw files here** | 10 CSV files, 72,840 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

Paraphrased, with pointers to the journal's page numbers. Read the paper itself before using the files.

- **Starting point:** the paper re-examines Nath and Mahajan (2008, "N&M") and first tries to rebuild their sample: Compustat firms with at least $250 million in sales in 2002, no missing data on the model's factors (advertising and R&D are the examples), and only the principal two-digit SIC codes that appear in N&M's footnote 7 (p. 11). CMO presence follows N&M: a top-management-team (TMT) member whose title contains the word marketing (p. 3).
- **Four samples (Table 1, p. 2; p. 11):** Sample 1 = 123 firms in N&M's industries, 2000–2004 (615 firm-years). Sample 2 = 155 firms, adding firms and principal SIC codes that N&M had left out (the paper's examples are food, SIC 20; transportation equipment, 37; miscellaneous manufacturing, 39), 2000–2004 (775). Samples 3 and 4 extend Samples 1 and 2 to 2011 with the same firms (1,258 and 1,604 firm-years; p. 11). These files assume that the three example codes are the only additions.
- **Data sources:** Compustat (screen, ratios, employees), company websites, 10-Ks and proxy statements from EDGAR, Bloomberg and Capital IQ for the TMT and CEO variables (p. 11); Compustat Segments for every primary two-digit SIC code a firm operates in, year by year (fn. 8, p. 8); CRSP and the Kenneth French data library for returns and factors (p. 16).
- **Descriptive facts worth checking against your build:** CMO prevalence of 35% in 2000 and 37% in 2011, between 32% and 40% in every year; in Sample 4, 30% of firms never and 7% always have a CMO; in Sample 1, 41% never and 16% always (p. 11). Table 3 (p. 7) gives Sample 4 descriptives and correlations; Table 4 and Figure 1 (p. 13) give mean Tobin's q by year and CMO status.
- **Controls (p. 11; Table 7 note a):** innovation, differentiation, corporate branding, total diversification, CEO tenure, outsider CEO, market concentration, ln employees, COO presence, ROA and sales growth (not when sales growth is the DV); year fixed effects in every model except between effects. N&M's two TMT-experience variables are dropped (fn. 14).
- **Performance measures (pp. 12, 14–16):** Tobin's q (focal); Jensen's alpha from a monthly-rebalanced, value-weighted calendar-time portfolio and a Fama–French three-factor model plus momentum; systematic and idiosyncratic risk from firm-year factor regressions on *daily* returns; sales growth as in N&M. Ratios are taken relative to the median of the firm's principal two-digit SIC (Table 3 note; Table 4 note).
- **Instrument (p. 8, fn. 8–10):** CMO prevalence among *sample* peers: for each primary two-digit SIC code of the firm, the share of the other sample firms in that code with a CMO, averaged over the firm's codes with the number of sample firms per code as weights (J = 44 codes). Footnote 9 drops thin peer groups as a check; footnote 16 uses principal codes only.
- **Models:** nine estimators in four families (Table 2; pp. 4–10): OLS, between effects (N&M's choice), random effects, fixed effects, OLS with lagged DV, 2SLS random effects, random effects with a control function, Hausman–Taylor and Blundell–Bond.
- **Outliers (pp. 13–14):** four firms with lagged Tobin's q above 15 in 2000 (the 1999 dot-com spike) and one firm with an extreme 2000 sales-growth value.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/compustat_company.csv` | Compustat company header | firm (all firms in the 13 industries) | 1,750 |
| `data/compustat_funda_annual.csv` | Compustat Fundamentals Annual, 1999–2011 | firm-fiscal year | 15,430 |
| `data/compustat_segments.csv` | Compustat historical segments, 2000–2011 | firm-year-source filing-segment | 6,958 |
| `data/tmt_officer_listings.csv` | Executive officers in 10-Ks and proxy statements, 2000–2011 | firm-year-filing-executive | 20,109 |
| `data/ceo_profiles.csv` | CEO dates from proxies, Bloomberg, Capital IQ | firm-CEO spell | 467 |
| `data/branding_codes.csv` | Branding strategy coded as in N&M | firm | 194 |
| `data/crsp_monthly.csv` | CRSP monthly stock file, 1999–2011 | security-month | 27,423 |
| `data/ccm_link.csv` | CRSP/Compustat link table | firm-security link | 197 |
| `data/ff3_factors_monthly.csv` | Fama–French three factors and risk-free rate | month | 156 |
| `data/momentum_factor_monthly.csv` | Momentum factor | month | 156 |

```mermaid
flowchart LR
  FA["compustat_funda_annual + compustat_company"] --> SCR["2002 screen: sales and R&D and advertising reported"]
  FA --> RAT["q, innovation, differentiation, ROA, sales growth minus SIC2 medians; HHI; ln employees"]
  SEG["compustat_segments"] --> DIV["Total diversification"]
  SEG --> CODES["Primary SIC2 codes per firm-year"]
  L["tmt_officer_listings"] --> CMO["CMO presence, COO presence"]
  P["ceo_profiles"] --> CEO["CEO tenure, outsider CEO"]
  BR["branding_codes"] --> BRD["Corporate branding"]
  CMO --> IV["Peer CMO prevalence: leave-one-out, weighted over codes"]
  CODES --> IV
  SCR --> S["Samples 1-4"]
  RAT --> M[("Nine models: Tables 5-7")]
  DIV --> M
  CEO --> M
  BRD --> M
  CMO --> M
  IV --> M
  S --> M
  CR["crsp_monthly + ccm_link + factor files"] --> A[("Calendar-time portfolio: Jensen's alpha")]
  CMO --> A
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Samples 1–4 | 2002 sales of at least $250M with both `xrd` and `xad` reported; principal SIC2 (first two digits of `sic`) in N&M's list (Sample 1/3) or also 20, 37, 39 (Sample 2/4); complete data on every variable in each year 2000–2004; Samples 3/4 then keep every complete firm-year to 2011 | p. 11; Table 1 |
| CMO presence | Officer list of the firm-year (10-K or proxy): any title containing marketing. Decide how to treat abbreviations and combined titles | p. 3; p. 11 |
| Tobin's q | Follow N&M; with these items, (`prcc_f` × `csho` + `pstk` + `dltt` + `dlc`) / `at`, minus the median of the principal SIC2 in that fiscal year over **all** firms in the extract | p. 12; Table 3 note |
| Innovation, differentiation | `xrd`/`sale` and `xad`/`sale` minus SIC2-year medians | p. 11 (via N&M pp. 71–72) |
| ROA, sales growth | `ni`/`at`; `sale`/previous `sale` − 1 (consecutive fiscal years only); both minus SIC2-year medians | pp. 11–12 |
| Market concentration | HHI of sales shares within the principal SIC2 and year, on the 0–10,000 scale used in Table 3 | Table 3 |
| ln employees | ln(`emp`), `emp` in thousands (Table 3 mean 2.16) | Table 3 |
| Total diversification | 0/1: more than one business segment (original `BUSSEG` records) | p. 11; Table 3 |
| CEO tenure, outsider CEO | From `ceo_profiles`: the person who is CEO at the fiscal year-end; months since `ceo_start_*`; outsider = hired directly as CEO (`joined_firm_year` equals `ceo_start_year`) | p. 11; Table 3 (tenure in months) |
| COO presence, corporate branding | Title containing chief operating officer; `brand_code` = corporate | p. 11 |
| Lagged q | Industry-adjusted q of the previous fiscal year (needs 1999 for 2000) | Table 3; Table 6 |
| Peer CMO prevalence (IV) | For each firm-year, the set of SIC2 codes of its business segments; for each code, the CMO share among the *other* Sample 4 firms present in that code; weighted average with code size (number of sample firms) as weights | p. 8, fn. 8 |
| Models 1–7 | Pooled OLS, between, random and fixed effects, OLS with lagged q, 2SLS random effects (instrument: peer prevalence; first stage with SIC2 dummies), random effects plus control-function terms from a probit first stage | pp. 4–10; fn. 10–11; Tables 5–6 |
| Jensen's alpha | Map months to CMO status, form a value-weighted portfolio of CMO firms each month (lagged market caps from `prc` × `shrout`), regress its excess return on the four factors | pp. 14–16 |

## 4. Raw-data quirks you will have to handle

- **The Compustat files cover the whole industry universe** (1,750 firms in 13 two-digit industries), because the medians and the HHI are computed over all firms. Only 194 firms pass the 2002 screen; most other large firms never report advertising.
- **Fiscal years:** `fyear` follows the Compustat convention and seven different fiscal year-end months (`fyr`) appear; you need `datadate` to place a CEO succession or a stock-return month in the right fiscal year.
- **Near misses:** 39 firms pass the 2002 screen but fail completeness (they enter Compustat after 2000, exit before 2004, skip advertising or R&D in one year, have no officer list or no share price in one year, lack a CEO start date, or could not be coded for branding). Later gaps (2005–2011) only remove firm-years, which is why Sample 4 has 1,604 rather than 155 × 12 firm-years.
- **Officer lists:** about 10% of firm-years come from both the 10-K and the proxy statement (deduplicate on `exec_id`); proxy titles abbreviate (Mktg., Exec., Sr.); marketing appears in combined titles (sales and marketing; marketing and communications). One title pattern names a *marketing services division* head: a literal reading of the rule counts it as a CMO (10 firm-years); decide and document.
- **CEO successions:** when a CEO changes after the fiscal year-end but before the filing, the officer list already shows the successor. Take the CEO at the year-end from `ceo_profiles`. Start months are missing for some older spells; a few start years are missing.
- **Segments:** business and geographic segments are mixed; many years appear twice (as first reported and as restated a year later, `srcdate` > `datadate`); a few restated records carry a catch-all SIC ending in 99. Most firms operate in more than one SIC2 code and the codes change over time, which is what makes the instrument vary within firms.
- **Outliers:** four small software or electronics firms have lagged q above 15 in 2000, one firm has a sales growth of about 2.4 in 2000, and one firm has a 2002 ROA of about −2.1 (compare Table 3's extremes and pp. 13–14).
- **Stock files:** returns are decimals but the factors are in percent; the first month of a security has no return; about 1% of prices are negative (bid/ask averages); three firms have a second share class (`linkprim` = J) that you should not double count; open links end with E.

## 5. How the synthetic data were calibrated

- **Matched to the paper:** sample sizes of all four samples (123/155 firms; 615, 775, 1,258, 1,604 firm-years); yearly CMO prevalence of Sample 4 (.35 in 2000, .37 in 2011, .33 to .40 in between); never/always shares close to p. 11 (Sample 4: .27/.07; Sample 1: .46/.19); Table 3 means and SDs approximately (your build should give roughly: q .37 (1.25), median .16, max about 12.7; innovation −.02 (.07); differentiation .01 (.02); corporate branding .42; total diversification .45; CEO tenure 74 (62) months; outsider CEO .20; HHI 505 (484); ln employees 2.3 (1.2); COO .30; ROA .07 (.14); sales growth .02 (.21); lagged q .65 (2.9), max about 77); mean q higher for CMO firms in every year of Table 4.
- **Built-in relationships (direction only):** a positive effect of CMO presence on Tobin's q; CMO appointments are more likely after bad transitory shocks to q (negative selection), so OLS and panel estimators understate the effect; an industry-level CMO "fashion" that moves peer prevalence and own CMO presence; q rises with innovation, differentiation, ROA and sales growth and falls with diversification. **No CMO effect on sales growth.**
- **What the verification gives (Sample 4, our estimates on correctly built variables):** OLS .24 (t = 4.3), between .29 (t = 1.3, ns), random effects .19 (4.0), fixed effects .18 (3.7), lagged-DV OLS .22 (4.6), 2SLS random effects .37 (3.3; first-stage t = 13), random effects with control function .26 (2.2); the paper's Table 6 has .26, .24 (ns), .24, .18, .17, .77 and .55. As in the paper, the IV estimate is larger than OLS and the between estimator is not significant. Sample 1: OLS .14 (ns) and between .05 (ns), as in Study 1; Sample 2 and 3 OLS significant. Sales growth: no CMO effect in any model (Table 7). Jensen's alpha of the CMO portfolio: .0065 per month (t = 2.2) vs .004 (t = 2.61).
- **Not matched / simplified (assumed):** the IV estimate is about half the paper's; the CMO portfolio's alpha is not CMO-specific here (a portfolio of non-CMO firms earns a similar alpha, so a long-short portfolio shows nothing); no daily returns, so the two risk measures cannot be built; Hausman–Taylor and Blundell–Bond were not checked; the peer instrument here has 39 SIC2 codes, not 44; titles, CEO careers, industry structure and all levels (sales, prices, medians) are synthetic; officer lists are annual, so CMO entry and exit can only be dated by fiscal year (the paper's portfolio used the month a CMO arrived or left).

## 6. Exercises

1. **Read first.** Read "Samples and Measures" (p. 11) and footnote 8 (p. 8). Write down, in order, every filter needed to go from the Compustat universe to Samples 1–4, and say which file each filter needs. Then build the samples. Do you get 123 and 155 firms and the firm-year counts of Table 1? Which filter removes the most near-miss firms?
2. **Measure CMO presence** from the officer lists. Compare a literal search for marketing with a search that also catches abbreviations, and decide what to do with the marketing-services-division title. Reproduce the prevalence path and the never/always shares on p. 11, and Table 4 / Figure 1 (p. 13).
3. **Reproduce Table 3 and Models 1–5 of Table 6** (pp. 7, 15). Which identifying assumption does each estimator make about the CMO variable (Table 2)? Why does the between estimator, N&M's choice, have such a large standard error here?
4. **Build the peer instrument** exactly as p. 8 describes (leave-one-out, several SIC2 codes per firm, code-size weights). Estimate the first stage with and without SIC2 dummies (fn. 10), then 2SLS random effects and the control-function model (fn. 11). Repeat footnote 16's check with principal codes only. Argue for or against the exclusion restriction: what industry-level shock could move both peer CMO prevalence and q?
5. **Stock-market evidence.** Link CRSP to Compustat, assign each month to a fiscal year, and estimate the CMO portfolio's alpha (pp. 14–16). Then estimate a long-short portfolio (CMO minus non-CMO). Which of the two does the paper's description support, and why does the choice matter in these data?
6. **Two papers, two conclusions.** Put N&M (2008; [`../a_nath_mahajan_2008`](../a_nath_mahajan_2008/)) and this paper side by side: sample period and industries, unit of analysis (five-year firm averages vs firm-years), estimator and the variation it uses, treatment of endogeneity, outcome measures. Using your own estimates on both folders, show how much of the difference comes from (a) more years, (b) more industries and (c) the estimator. What would you need to see to call the CMO effect causal?

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).
