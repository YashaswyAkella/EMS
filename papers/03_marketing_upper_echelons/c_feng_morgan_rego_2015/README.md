# Feng, Morgan & Rego (2015): Marketing Department Power and Firm Performance

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Feng, H., Morgan, N. A., & Rego, L. L. (2015). Marketing department power and firm performance. *Journal of Marketing, 79*(5), 1–20. |
| **Course block** | Marketing and Upper Echelons (Sessions 5–6) |
| **Paper type** | Empirical: secondary panel data (ExecuComp, Compustat, CRSP, USPTO) plus a small validation survey; a title-based power index, stochastic-frontier capability scores and a dynamic panel (system GMM) |
| **Unit of analysis in the paper** | Firm-year: 612 firms, 1993–2008 (7,977 firm-years; 7,114 after first differences and the consecutive-years rule) |
| **Raw files here** | 16 CSV files, 400,268 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

Paraphrased, with pointers to the journal's page numbers. Read the paper itself before using the files.

- **Sample (p. 6):** a random draw of 1,000 firms from ExecuComp, which starts in 1992. Combining ExecuComp with Compustat, CRSP and USPTO data and dropping firm-years with missing data leaves 612 firms and 7,977 firm-years over 1993–2008. First differences cost one year per firm (at most 7,365), and keeping only firms with at least four consecutive years leaves 7,114 observations, the N of Table 3. Compustat data for 2009–2011 are added only to build the forward-looking dependent variables. The 612 firms span 60 two-digit and 165 three-digit SIC industries (Appendix A, p. 15).
- **Marketing department power (pp. 6–7; Appendix B, p. 16):** all titles of every executive listed in the TMT, firm by firm and year by year (50,631 titles), are screened by two coders for marketing-related activity terms; 835 titles qualify (agreement above 80%; footnote 4 explains why sales-only titles are left out). Mean TMT size is 6.06 (SD 1.38; footnote 3). Five indicators per firm-year: (1) share of TMT members with a marketing title; (2) marketing executives' pay as a share of total TMT pay; (3) the level of the most senior marketing executive (president = 6, EVP = 5, SVP = 4, VP = 3, other = 2, none = 1; Appendix B treats "chief ... officer" titles as the top level); (4) the summed levels of all marketing executives; (5) the number of marketing responsibilities in their titles. For hypothesis testing every indicator is expressed relative to the industry-year average of the firm's primary SIC (p. 7). A principal-component factor analysis gives one factor (item correlations .83–.97, 92% of variance, loadings of at least .93), and the saved Bartlett score is rescaled to 1–100 (p. 7).
- **Validation of the power measure:** face validity with illustrative firms (Appendix C) and a follow-up survey of 175 senior managers in 80 sample firms, of whom 72 in 43 firms answered (41%; 15 firms with two or more respondents). Firms above versus below the median of the measure are compared on established survey scales of marketing's power and influence (p. 7; Appendix D, p. 17).
- **Marketing capabilities (pp. 7–8; Appendix E, pp. 17–18):** two input–output stochastic frontiers estimated by industry and year. Long-run, brand-building capability: the output is the market-based asset, the residual of a regression of ln Tobin's q on ln R&D/sales, ln patents, ln management quality and industry dummies; the inputs are current and lagged advertising/sales and SG&A/sales and the stock of trademarks. Short-run, leveraging capability: the output is ln cash flow; the inputs are current and lagged advertising and SG&A, trademarks and the market-based asset interacted with firm size. Management quality comes from a most-admired-companies survey where available and is proxied by total TMT pay otherwise (footnote 8). The inverse of each firm-year's inefficiency is rescaled to 1–100. Firms on published brand-value and sales-force lists score higher (Appendix F, p. 18).
- **Performance and controls (p. 8):** ROA = income before extraordinary items / total assets, taken one year ahead, ROA(t+1); TSR = abnormal stock return against the Fama–French–Carhart four-factor model (footnote 5), averaged over t+1 to t+3. Controls: competitive intensity as the HHI of all firms' market shares in the industry, firm size (total assets) and the number of SBUs from the segment file (pp. 8–9).
- **Models (pp. 9–10):** levels equations with a lagged dependent variable and first-difference equations, estimated by system GMM with lags from t−2 on as instruments and industry and year dummies; skewed variables are logged and the data are winsorized at 1% (p. 10). M1 = power → performance; M2 = power → capabilities; M3 = all together (Table 3, p. 11). Mediation is tested with bootstrapped indirect effects (pp. 12–13).
- **Numbers to check your build against:** Table 1 (correlations, p. 8), Table 2 (descriptives, p. 9), Table 3 (p. 11) and the growth curve of the "absolute" (not industry-adjusted) measure (Figure 2; pp. 10 and 12).

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/execucomp_anncomp.csv` | ExecuComp annual compensation, 1992–2008 | executive-firm-year | 66,813 |
| `data/compustat_company.csv` | Compustat company header | firm (the 1,000 frame firms) | 1,000 |
| `data/compustat_funda_annual.csv` | Compustat Fundamentals Annual, 1991–2011 | firm-fiscal year | 16,036 |
| `data/compustat_universe_sales.csv` | Compustat sales of every firm in the frame's three-digit industries, 1992–2008 | firm-fiscal year | 57,044 |
| `data/compustat_segments.csv` | Compustat business segments, 1992–2008 | segment record | 43,524 |
| `data/crsp_monthly.csv` | CRSP monthly stock file, 1992–2012 | security-month | 184,032 |
| `data/ccm_link.csv` | CRSP/Compustat link table | link | 975 |
| `data/ff3_factors_monthly.csv` | Fama–French three factors and risk-free rate | month | 252 |
| `data/momentum_factor_monthly.csv` | Momentum factor | month | 252 |
| `data/uspto_assignee_firm_match.csv` | USPTO assignees matched to firms | assignee | 1,569 |
| `data/uspto_assignee_year_counts.csv` | Patent grants and trademark registrations/cancellations | assignee-year (active years only) | 21,600 |
| `data/uspto_trademarks_in_force_1991.csv` | Opening stock of live trademarks | assignee | 1,569 |
| `data/admired_companies_ratings.csv` | Most-admired-companies survey, management quality | company-year | 4,915 |
| `data/validation_survey_contacts.csv` | Validation survey mailing list | contact | 175 |
| `data/validation_survey_responses.csv` | Validation survey answers (multi-item scales) | respondent | 72 |
| `data/external_rankings.csv` | Brand-value and sales-force rankings | list entry | 440 |

```mermaid
flowchart LR
  EC["execucomp_anncomp"] --> T["Code titles: marketing terms, rank, responsibilities"]
  T --> I["Five power indicators per firm-year"]
  CO["compustat_company"] --> IY["Industry-year averages (primary SIC2)"]
  I --> IY --> MDP["MDP: PCA, Bartlett score, rescale 1-100"]
  FA["compustat_funda_annual"] --> ROA["ROA(t+1), size, q, ratios, cash flow"]
  US["uspto_* files"] --> TM["Trademark stock, patents"]
  AM["admired_companies_ratings + TMT pay"] --> MQ["Management quality"]
  ROA --> MBA["MBA = residual of ln q"]
  TM --> MBA
  MQ --> MBA
  MBA --> LR["LR capability: SFE by industry-year"]
  ROA --> SR["SR capability: SFE on ln cash flow"]
  TM --> LR
  TM --> SR
  MBA --> SR
  CR["crsp_monthly + ccm_link + factor files"] --> TSR["Four-factor abnormal return, TSR(t+1~3)"]
  SG["compustat_segments"] --> SBU["Number of SBUs"]
  UN["compustat_universe_sales"] --> HHI["HHI"]
  MDP --> M[("Table 3: M1-M3, first differences, GMM")]
  LR --> M
  SR --> M
  TSR --> M
  ROA --> M
  SBU --> M
  HHI --> M
  SV["validation_survey_*"] --> V["Appendix D: high vs low MDP"]
  MDP --> V
  RK["external_rankings"] --> F["Appendix F: capability validity"]
  LR --> F
  SR --> F
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Sample | Frame = the 1,000 firms in `compustat_company`. Keep firm-years 1993–2008 with every variable available (including ROA(t+1) and TSR(t+1~3)); take first differences within runs of consecutive years; apply the four-consecutive-years rule | p. 6; Table 3 note |
| TMT and marketing titles | Every `execid` listed for the firm-year is a TMT member. A title is marketing-related if it contains a marketing activity term (marketing, brand, advertising, communications, customer, merchandising, and the others Appendix B lists); sales-only titles are not | pp. 6–7; fn. 3–4; Appendix B |
| Five power indicators | (1) marketing titles / TMT size; (2) `tdc1` of marketing executives / total TMT `tdc1`; (3) highest rank (6 to 1, none = 1); (4) sum of ranks; (5) number of distinct marketing terms in the marketing titles | p. 7 |
| Marketing department power (MDP) | Express each indicator relative to its primary-SIC2 industry-year average; principal-component factor; Bartlett scores; rescale to 1–100. The "absolute" version skips the industry adjustment | p. 7; pp. 10, 12 (Figure 2) |
| Market-based asset (MBA) | Residual of ln q on ln(1 + R&D/sales), ln(1 + patents), ln management quality and SIC2 dummies. q = (`prcc_f` × `csho` + `dltt` + `dlc` + `pstk`) / `at` (assumed: the paper names Tobin's q but gives no formula) | Appendix E |
| Trademarks, patents | Sum the assignees of each firm; trademark stock = 1991 opening stock + cumulative registrations − cumulative cancellations; patents = grants in the year | Appendix E |
| Management quality | `mgmt_quality` matched by company name and year; otherwise total TMT `tdc1` (footnote 8); standardize both before mixing them | Appendix E, fn. 8 |
| LR and SR capabilities | Stochastic frontiers (Appendix E: normal noise and a non-negative, truncated-normal inefficiency; half-normal is the special case with zero mean): MBA on ln ADS(t, t−1), ln SGAS(t, t−1), ln trademarks; ln `oancf` on ln `xad`(t, t−1), ln `xsga`(t, t−1), ln trademarks, MBA × size; industry dummies; inefficiency by Jondrow et al.; invert and rescale to 1–100 | pp. 7–8; Appendix E |
| ROA(t+1) | 100 × `ib` / `at` of the next fiscal year | p. 8 |
| TSR(t+1~3) | Monthly excess return minus the four-factor prediction (factor loadings from each firm's time series), cumulated over the months of each fiscal year (summing or compounding is your choice), then averaged over t+1 to t+3 | p. 8; fn. 5 |
| Controls | Size = ln `at`; SBUs = number of business segments in the original filing; HHI = Σ (sales share)² over all firms of the three-digit industry in `compustat_universe_sales` (industry level assumed) | pp. 8–9 |
| Models | Differences of ROA(t+1), TSR(t+1~3), LR and SR on differences of MDP, capabilities and controls, lagged DV instrumented by deeper lags (system GMM in the paper) | pp. 9–10; Table 3 |
| Validation | Survey scale means by firm, compared between firms above and below the median MDP; capability scores of firms on versus off the published lists | p. 7; Appendices D and F |

## 4. Raw-data quirks you will have to handle

- **The frame, not the sample.** Every file covers the 1,000 frame firms. The 388 that drop out do so for different reasons: no advertising in Compustat (the most common), no SG&A (mostly utilities and financial firms), no CRSP link, no USPTO match, or ExecuComp data for one year only. Some sample firms also have gaps, so runs of consecutive years start and end at different points.
- **Titles are messy.** Proxy titles mix abbreviations (Mktg., Sr. VP, EVP, Comm., Dev.), upper case, "&" for "and" and dashes. Combined titles (sales and marketing; marketing and communications) count; a sales-only title does not; Appendix B also lists terms (investor relations, business development, public affairs) that some would not call marketing. Chief-officer marketing titles take the top level. A few `tdc1` values are missing, and in 1992–1993 the `ceoann` flag is blank for about a quarter of CEOs (find them from the title).
- **Industry-year scaling is ambiguous.** "Relative to the industry-year average" can mean a ratio or a difference. With the ratio, industry-years in which no firm lists a marketing executive produce 0/0 for three indicators; decide how to treat them. The two readings give very different 1–100 distributions (section 5).
- **Fiscal years.** Six fiscal year-end months appear. Fiscal years ending January–May belong to the previous `fyear`, so the stock months of fiscal 2011 run into 2012 for those firms (CRSP here runs to 2012). Returns are decimals, factors are in percent, a new listing has no return in its first month, and a handful of extreme monthly returns sit in the file (Table 2's TSR maximum is above 1,500%).
- **TSR definition.** Footnote 5 writes the abnormal return as the excess return minus the factor model; whether the firm's intercept is also removed is not clear from the printed formula. Try both.
- **USPTO data.** Firms own trademarks and patents through one to three assignees; trademark counts are flows, so the stock must be cumulated from the 1991 opening stock; assignee-years without activity are not listed (they are zeros, not missing).
- **Most-admired ratings** cover only larger firms and not every year, and the company names carry suffixes (Group, Holdings, Cos.) that a naive merge will miss.
- **Segments** include records restated in the next year's filing (`srcdate` later than `datadate`): count SBUs on the original filing.
- **Logs of zeros and negatives.** R&D is not reported by most firms in some industries, patents are often zero, and a few firms (outside the sample) report negative operating cash flow; decide how ln(·) treats them before estimating the frontiers.
- **Outliers.** A few firm-years have large write-offs (ROA far below −100%, as Table 2's minimum); winsorize as the paper does (p. 10).

## 5. How the synthetic data were calibrated

- **Matched to the paper:** the frame of 1,000 ExecuComp firms; 612 sample firms in 60 two-digit industries; 7,977 complete firm-years, 7,365 after first differences and 7,114 after the consecutive-years rule (applied to the differenced observations, an assumption: reading it as four years in levels gives 7,294 here); mean TMT size 6.08 (SD 1.24; fn. 3: 6.06, 1.38); marketing titles are 1.6% of the sample firms' titles (835 of 50,631 = 1.65%); marketing presence rises over time (Figure 2); Table 2 for ROA (3.8, SD 23.6, median 5.0; paper 3.85, 18.0, 5.33), TSR (−11.1, 61.5; paper −10.4, 67.7), SBUs (2.9, 1.9; paper 2.8, 2.4), HHI (.21, .16, median .155; paper .18, .12, .156) and assets (median $1.9 billion, mean $7.0 billion; paper $1.06 and $8.4 billion); the survey design (175 contacts, 72 respondents, 43 firms, 41%, 15 firms with two or more respondents) and its Appendix D means (for example rank of the marketing function 5.37 vs 6.27, paper 5.38 vs 6.45).
- **Built-in relationships (direction only, all assumed):** a latent marketing presence drives the number, rank, responsibilities and pay of marketing executives; marketing power lowers the inefficiency of both capabilities; changes in LR capability lower and changes in SR capability raise next year's ROA, while power itself has a small direct cost; LR capability raises abnormal returns and power raises them directly; between firms, LR goes with higher and SR with slightly lower ROA (Table 1). Management quality, trademarks and patents enter the q and cash-flow equations as Appendix E assumes.
- **What the verification gives** (our first-difference 2SLS with the lagged DV instrumented by its t−1 level, year dummies, firm-clustered SEs, MDP as the ratio reading; Table 3's estimates in brackets): M1 ROA: MDP +.077 (t = 4.9) [.164**]; M1 TSR: MDP +.179 (2.4) [.483***]; M2: MDP → LR +.130 (4.1) [.123***], MDP → SR +.133 (7.6) [.104***]; M3 ROA: MDP +.026 (1.9, ns) [.057, ns], LR −.057 (−5.3) [−.146***], SR +.411 (22.9) [.418**]; M3 TSR: MDP +.164 (2.2) [.452**], LR +.187 (4.5) [.554**], SR −.070 (−1.0, ns) [−.380, ns]. The signs and the pattern of significance hold for three other seeds. The validation survey splits 9 high vs 34 low firms when "high" means an absolute MDP above the median of the 43 responding firms (most of them tie at the floor), and every scale is higher in the high group; firms on the brand list score higher on LR (87.6 vs 83.4) and firms on the sales-force list higher on SR (95.2 vs 89.7).
- **Not matched / simplified (assumed):** the 1–100 MDP has mean 5.5 (SD 6.2) under the ratio reading and 37.5 (7.3) under the difference reading, against 9.9 (9.0) in Table 2; the capability scores from a pooled frontier are far more skewed than Table 2's (LR 83.5 vs 63.9; SR 89.8 vs 53.3), which depends on the frontier specification and on rescaling; the absolute MDP grows .30 points per year (Figure 2: .506); the size coefficients of Table 3 are not reproduced; Table 1's correlations are only roughly matched (MDP–LR .09 vs .035; LR–SR .20 vs .277; size–SR −.16 vs −.167); system GMM, the mediation bootstrap and the robustness checks (p. 13) were not run; the HHI level (three-digit SIC) and all industry parameters, titles, pay levels and return factors are synthetic.

## 6. Exercises

1. **Read first, then rebuild the sample.** Read the "Data" paragraphs on p. 6 and the note to Table 3. Write down every condition a firm-year must meet, and which file each one needs. Starting from the 1,000 frame firms, reproduce 612 firms and 7,977 / 7,365 / 7,114 firm-years. Which reason removes the most frame firms, and which reading of "at least four consecutive years" reproduces 7,114?
2. **Code the titles.** Using Appendix B and footnote 4, write your own dictionary of marketing activity terms and a rule for the six levels. Have two people code the distinct titles independently and compute their agreement (the paper reports above 80%). How many marketing titles do you find, and how sensitive is the count to abbreviations, sales-only titles and the investor-relations / business-development terms?
3. **From indicators to a 1–100 index.** Build the five indicators, scale them by the industry-year average both as a ratio and as a difference, run the principal-component factor analysis and rescale the Bartlett scores. Compare item correlations, explained variance and loadings with p. 7, and the mean and SD with Table 2. Why does a min–max rescaling make the mean so sensitive to a handful of extreme firm-years? Then rebuild Figure 2 with the absolute version.
4. **Capabilities as frontier residuals.** Following Appendix E, estimate the MBA regression and the two stochastic frontiers, first pooled with industry dummies and then by industry and year as the paper does. Compute inefficiencies, invert and rescale them, and check them against the published lists (Appendix F). What is lost when a capability is defined as the distance to a frontier estimated on 5–20 firms per industry-year?
5. **Table 3 and mediation.** Build ROA(t+1) and the four-factor TSR(t+1~3) (footnote 5; decide on the intercept), winsorize at 1%, take first differences and estimate M1–M3 with the lagged dependent variable instrumented by deeper lags (pp. 9–10). Compare signs and significance with Table 3. Then bootstrap the indirect effects of MDP through LR and SR (pp. 12–13). What would full mediation look like in M3, and how could measurement error in the capability scores make a direct effect of MDP appear?
6. **Three ways to measure marketing at the top.** Compare this paper with Nath and Mahajan (2008; [`../a_nath_mahajan_2008`](../a_nath_mahajan_2008/)) and Germann, Ebbes and Grewal (2015; [`../b_germann_ebbes_grewal_2015`](../b_germann_ebbes_grewal_2015/)): the construct (CMO presence vs department power), its measurement (one dummy vs five title- and pay-based indicators), the sample and period, the outcome (q vs ROA and abnormal returns), the estimator and the variation it uses (between, within, first differences), and the validation offered. Using the validation survey here, discuss whether an index on which most firm-years tie at the floor can separate firms; what would you need to measure to reconcile the three papers' conclusions?

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).
