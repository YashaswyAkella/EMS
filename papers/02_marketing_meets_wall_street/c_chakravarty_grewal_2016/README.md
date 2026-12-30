# Chakravarty & Grewal (2016): Analyst Earning Forecasts and Advertising and R&D Budgets

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Chakravarty, A., & Grewal, R. (2016). Analyst earning forecasts and advertising and R&D budgets: Role of agency theoretic monitoring and bonding costs. *Journal of Marketing Research, 53*(4), 580–596. https://doi.org/10.1509/jmr.14.0204 |
| **Course block** | Marketing Meets Wall Street / Influencer Marketing (Sessions 3–4) |
| **Paper type** | Empirical: secondary panel data (Compustat + I/B/E/S + ExecuComp/proxy statements + CEO biographies + Kantar + CRSP) |
| **Unit of analysis in the paper** | Firm-quarter: 515 technology manufacturers, 2001–2009, about 30 quarters each |
| **Raw files here** | 13 CSV files, 383,054 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

- **Data sources (p. 585):** Compustat for income-statement and balance-sheet items (R&D, sales); I/B/E/S for analyst EPS forecasts; ExecuComp, completed with proxy statements (DEF 14A), for CEO pay; 10-K, 10-Q and DEF 14A filings plus Capital IQ for CEO work experience; Kantar Media for quarterly advertising budgets. Stock returns are needed for the past-performance control (p. 586) and the long-term analysis (p. 590), which implies CRSP.
- **Sample frame and period (p. 585):** firms in SIC codes 3570–3695, 2001–2009. The authors start after 2000 because a disclosure rule changed analysts' access to information in that year.
- **Filters (p. 585):** drop firms whose total assets fall below the 1st or above the 99th percentile of the observations; drop firms with nonmanufacturing business units (identified from the business units listed in 10-K/10-Q reports); drop firms with fewer than four years of complete quarterly data.
- **Final sample (p. 585, Table 1 on p. 586):** 515 firms with about 30 quarters each.
- **Two stages.** (i) Unanticipated R&D and advertising budgets are the residuals of regressions of each budget-to-sales ratio on its own value four quarters earlier, firm-specific random intercepts and year dummies (Eqs. 1–2, p. 585). (ii) These residuals are regressed on the analyst forecast, five moderators, their interactions with the forecast and three controls, with firm and time effects; the aggregate model (Eq. 4) and a hierarchical Bayesian model with firm-specific slopes (Eq. 5) are estimated by MCMC (pp. 587–588; Tables 2–3, pp. 589–590). A separate system (Eq. 6, p. 590; Table 4, p. 591) relates changes in cash-flow level and volatility and in stock returns and their volatility to current and lagged "real activity management" dummies.
- **Key measures:** see Section 3.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/compustat_company.csv` | Compustat company header | firm | 649 |
| `data/compustat_quarterly.csv` | Compustat Fundamentals Quarterly, fiscal 2000–2009 | firm × fiscal quarter | 23,939 |
| `data/compustat_segments.csv` | Compustat business and geographic segments | firm × fiscal year × segment | 23,438 |
| `data/ibes_detail.csv` | I/B/E/S detail file, quarterly EPS forecasts | analyst × target quarter × forecast date | 187,515 |
| `data/ibes_actuals.csv` | I/B/E/S actual EPS ("street" basis) | firm × fiscal quarter | 23,939 |
| `data/ibes_crsp_link.csv` | WRDS I/B/E/S–CRSP link table | ticker–permno link | 649 |
| `data/ccm_link.csv` | CRSP/Compustat Merged link table | link period | 649 |
| `data/crsp_monthly.csv` | CRSP monthly stock file, 1998–2010 | security × month | 84,279 |
| `data/ff_factors_monthly.csv` | French data library, monthly factors incl. momentum (percent; synthetic values) | month | 156 |
| `data/execucomp_annual.csv` | ExecuComp annual compensation (top five executives) | executive × fiscal year | 12,945 |
| `data/proxy_comp_handcollected.csv` | CEO pay hand-collected from DEF 14A for firms outside ExecuComp | firm × fiscal year | 3,482 |
| `data/ceo_bios.csv` | CEO biographies (10-K / DEF 14A / Capital IQ), synthetic text | CEO spell | 1,389 |
| `data/kantar_ad_spend.csv` | Kantar measured-media spend, one column per media type | parent company × calendar quarter | 20,025 |

```mermaid
flowchart LR
  CQ["compustat_quarterly"] --> RD["R&D / sales"]
  KA["kantar_ad_spend (calendar quarters)"] --> AD["advertising / sales (fiscal quarters)"]
  CQ --> AD
  RD --> URD["URD = residual of Eq. 1"]
  AD --> UA["UA = residual of Eq. 2"]
  CO["compustat_company + compustat_segments"] --> SMP["sample: SIC 3570-3695, no nonmanufacturing units, size percentiles, 4+ years"]
  IB["ibes_detail + ibes_actuals"] --> AF["AF, AFD, AM, meet/beat"]
  LK["ibes_crsp_link + ccm_link"] --> AF
  CR["crsp_monthly + ff_factors_monthly"] --> PP["past performance, SR, SRV"]
  CR --> AFD2["price 90 days before the quarter (for AFD)"]
  AFD2 --> AF
  EX["execucomp_annual + proxy_comp_handcollected"] --> BE["bonus / equity (BE)"]
  BIO["ceo_bios"] --> EXP["OFE, TFE (keyword coding)"]
  CQ --> MRI["MRI = SG&A / assets (t-1), OCF"]
  URD --> M2[("Eq. 4: forecast x moderators, firm and time effects (Table 2)")]
  UA --> M2
  AF --> M2
  BE --> M2
  EXP --> M2
  MRI --> M2
  PP --> M2
  URD --> REAM["REAM = meet/beat and a budget cut"]
  UA --> REAM
  AF --> REAM
  REAM --> M6[("Eq. 6: changes in CFL, CFV, SR, SRV (Table 4)")]
  PP --> M6
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Sample | Header `sic` 3570–3695; drop firms with any `BUSSEG` row whose `sics1` is outside manufacturing (2000–3999, our cut-off: the paper gives no SIC rule; decide whether one such year excludes the firm); drop observations (or firms) outside the 1st–99th percentile of `atq`; keep firms with at least 16 quarters in 2001–2009 that have every variable below | p. 585 |
| R&D / sales and its t−4 lag | `xrdq / saleq`; the lag is the same fiscal quarter of the previous fiscal year (`fyearq − 1`, same `fqtr`), so build a quarter index per firm | Eq. 1, p. 585 |
| Advertising / sales | Sum the media columns of `kantar_ad_spend`; match `parent` to `conm` by name; move calendar-quarter spend to fiscal quarters (e.g. split each calendar quarter evenly over its months); quarters missing for a known advertiser are zero spend; divide by `saleq` (mind the units: Kantar is in USD thousands, Compustat in USD millions) | Eq. 2, p. 585 |
| URD, UA | Residuals of the ratio on its t−4 value, a firm intercept (random in the paper; fixed effects are a close substitute) and fiscal-year dummies | Eqs. 1–2, p. 585 |
| Analyst forecast (AF) | `ticker` → `permno` (`ibes_crsp_link`) → `gvkey` (`ccm_link`). For target quarter t (`fpedats` = `datadate`), take `fpi = 6` forecasts issued in a short window (we use 10 days) starting on the I/B/E/S announcement date of quarter t−1 (`ibes_actuals.anndats`), keep each analyst's first such forecast, take the median | p. 585 |
| Forecast dispersion (AFD) | SD of the same forecasts (needs at least two) divided by the absolute value of the CRSP price (`prc`) about 90 days before quarter t starts. The paper does not state a scale; Table 1's mean of 5.01 is consistent with multiplying by 1,000 | p. 586 |
| Analyst management (AM) | AF minus the median of each analyst's last `fpi = 6` forecast issued before quarter t's announcement | pp. 586–587 |
| Bonus vs equity (BE) | CEO row (`ceoann = 'CEO'`): bonus / (restricted stock + options). Up to 2005: `bonus / (rstkgrnt + option_awards_blk_value)`; from 2006: `(bonus + noneq_incent) / (stock_awards_fv + option_awards_fv)` (adding `noneq_incent` is assumed). For other firms use `proxy_comp_handcollected` (in dollars). Annual values apply to all four quarters of the fiscal year | p. 585 |
| Output / throughput experience (OFE, TFE) | Find the CEO in office at `datadate` in `ceo_bios`; code OFE = 1 if the biography mentions R&D, marketing, customer relationships or sales; TFE = 1 if it mentions finance, accounting, legal, production, operations or administration | p. 586, footnote 8 |
| Marketing and R&D intensity (MRI) | `xsgaq / atq`, both from quarter t−1 (Compustat SG&A already contains R&D and advertising) | p. 586 |
| Operating cash flow (OCF) | `saleq − cogsq − xsgaq − Δ(actq − lctq)` (footnote 12), scaled by `atq`; lagged one quarter in Eq. 4 | p. 586; p. 590, fn. 12 |
| Past performance (PP) | 1 if the firm's compounded return over quarter t−1 (`crsp_monthly.ret`) exceeds the average of its industry (your choice: three- or four-digit SIC), else 0 | p. 586 |
| REAM | 1 if the I/B/E/S actual (`ibes_actuals.value`) meets or beats AF (compare after rounding both to the cent) and URD < 0 or UA < 0 | p. 590 |
| CFL, CFV | CFL = OCF (scaled by assets, your choice); CFV = coefficient of variation of OCF over t−8..t | p. 590 |
| SR, SRV | Four-factor abnormal returns (`mkt_rf`, `smb`, `hml`, `umd`; momentum is assumed, the paper does not name its fourth factor) summed over the quarter's months, and the SD of the residuals. The paper uses daily returns; here only monthly returns exist (see Section 5), so estimate betas on a rolling window and compute SRV over the trailing 12 months | p. 590 |
| Models | Eq. 4: URD and UA on AF, the five moderators, their products with AF, OCF(t−1), PP, AM, firm and time effects. Eq. 6: first differences of CFL, CFV, SR, SRV on REAM(t)…REAM(t−7), firm size, leverage (debt/equity), time dummies and the lagged dependent variable (instrumented, footnote 13). Table 4 (p. 591) also has current CFL and CFV as regressors in the other equations, which the text does not list | Eqs. 3–6, pp. 587, 590 |

## 4. Raw-data quirks you will have to handle

- **Fiscal vs calendar time.** About a third of the firms do not end their fiscal year in December; fiscal years ending January–May belong to the previous `fyearq`. Kantar reports calendar quarters: for fiscal years ending in January, April or October (about 8% of the firms) a fiscal quarter straddles two Kantar quarters; for March, June and September year-ends the quarters cover the same months but carry different quarter numbers.
- **Kantar is wide, sparse and spelled differently.** One column per media type (sum them yourself); a quarter with no measured spend is simply absent; parent names ("Firm 0027 Technologies") differ from Compustat names ("FIRM 0027 SYSTEMS INC"); 25 parents are private companies that are not in Compustat; about 18% of the Compustat firms never appear in Kantar (decide whether their advertising is zero or unknown). Measured media cover only part of a firm's advertising.
- **Compustat SG&A includes R&D and advertising.** `xsgaq` is the total, so MRI mixes the two budgets you are explaining; `oancfy` (cash-flow statement) is year-to-date and differs from the footnote-12 definition of operating cash flow.
- **Segments.** Business (`BUSSEG`) and geographic (`GEOSEG`) segments share the file; some firms report a nonmanufacturing segment only in some years.
- **Size filter wording.** "Percentile of observations" can be applied to firm-quarters or to firm averages, before or after the other filters; each choice gives a slightly different sample.
- **I/B/E/S timing.** Each target quarter has `fpi = 6` forecasts issued just after the previous release, later revisions, and some older `fpi = 7` forecasts for the same quarter issued a quarter earlier. The I/B/E/S announcement date differs from Compustat `rdq` by a day for about 15% of quarters. I/B/E/S actuals are on a "street" basis (some special items excluded), so they can differ from `epspxq`. Forecasts and actuals are in USD per share, quoted to the cent, so ties occur: decide how to treat them when defining "meets or beats".
- **Three identifiers.** I/B/E/S `ticker`, CRSP `permno` and Compustat `gvkey` are linked through two tables, with one row per firm. The link windows (`edate`, and `linkenddt` where filled) end at the firm's last fiscal quarter-end, so test the fiscal period end (`pends`, `fpedats`, `datadate`) against them, not an announcement date: the last quarter is always announced after its window has closed.
- **Executive pay changed format in 2006.** Up to 2005 ExecuComp reports `rstkgrnt` and `option_awards_blk_value`; from 2006 `stock_awards_fv` and `option_awards_fv`, and most performance-based cash moves from `bonus` to `noneq_incent`. Using `bonus` alone after 2005 understates BE. The hand-collected file is in dollars, not thousands. Some CEO-years have zero equity, so BE is undefined; BE is very skewed.
- **Biographies contain keyword traps.** "Master of Business Administration", "finance committee", "operations research", "chief financial officer" (financial, not finance), "chief administrative officer" (administrative, not administration) and "research and development" spelled out. Naive substring coding moves the OFE and TFE shares by several points.
- **CRSP.** Negative `prc` marks a bid/ask midpoint (use the absolute value); a few returns are missing; returns are decimals while factors are in percent. In the stock and factor files `date` is the calendar month-end (a simplification): the real CRSP monthly file carries the last trading day, so with real data merge by year and month.

## 5. How the synthetic data were calibrated

- **Matched to the paper:** the SIC range, the 2001–2009 window, the filters and the sample size. With our own pipeline (observation-level size filter, firm-level segment filter, forecasts issued within 10 days of the previous quarter's announcement, at least 16 complete quarters with at least two forecasts for AFD) the sample has 514 firms and 14,246 firm-quarters (27.7 quarters per firm; paper: 515 firms, about 30). The length of the forecast window can matter more than any filter: first forecasts are spread over the week after the release, so a 2-day window leaves 341 firms and a 5-day window 497. Means with Table 1 (p. 586) in brackets: AF 0.10 [.09]; BE 0.50 [.51]; OFE 0.49 [.49]; TFE 0.72 [.73]; OCF/assets 0.015 [.015]; log assets 5.21 [5.16]; AM 0.002 [.003]; AFD × 1,000 6.4 (median 2.3) [5.01]; advertising/sales 0.010 for the 418 firms that appear in Kantar and 0.0085 for all 514 with the others at zero [AD .009]; R&D/sales 0.136 (p. 593 says R&D is about 12% of revenue). Naive keyword coding gives OFE .44 and TFE .76.
- **Built-in relationships (direction only):** managers cut R&D and advertising below plan when the consensus forecast is high relative to the firm's usual level, and close small shortfalls at quarter end by cutting budgets. The cut is stronger with a higher bonus-to-equity ratio and throughput experience, weaker with output experience, higher marketing and R&D intensity and (slightly) higher dispersion; lagged cash flow raises budgets and beating the industry lowers R&D. Firms with higher Tobin's q and longer-tenured CEOs react more (Table 5 pattern). A quarter that meets the forecast with a budget cut raises cash flow and stock returns and lowers return volatility in that quarter; it brings working-capital disruptions and higher return volatility four to six quarters later, lower sales five to nine quarters later (most at six and seven) and negative abnormal returns six and seven quarters later.
- **Our check (fixed-effects OLS instead of MCMC, standard errors clustered by firm):** for URD the signs match Table 2 (p. 589): AF −.12 (t = −10), AF×BE − (t = −3.5), AF×AFD + (not significant, as in the paper), AF×OFE + (t = 2.5), AF×TFE − (t = −2.0), AF×MRI + (t = 6.2), OCF(t−1) + (t = 15), PP − (t = −8). For UA all interaction signs also match (|t| between 1.8 and 5.0). The same signs appear with two other seeds. The sign of the AF main effect depends on whether the moderators are mean-centred: here it is negative either way. Part of it is mechanical: with the managers' reaction switched off in `generate.py` (`K_AF_RD, K_AF_AD = 0, 0` and `GAP_WINDOW = 0`) the same regression still gives AF −.06 (t = −8) for URD and −.002 (t = −3) for UA, against −.12 and −.013 in these files, mostly because analysts foresee the later sales dips while budgets are set on planned sales. AF×MRI also stays positive for URD (t = 2.5); the BE, OFE and TFE interactions do need the reaction. Firms with a significant negative firm-level AF slope have a higher mean Tobin's q (1.77 vs 1.50) and longer CEO tenure (62 vs 55 months); Table 5 (p. 592) reports 1.73 vs 1.17 and 100 vs 55 months. Table 4 (p. 591), with REAM(t)…REAM(t−7), size, leverage, quarter dummies and the lagged level of the dependent variable: ΔCFL + at t (t = 23) and − at t−5 and t−6 (t = −6.7 each); ΔSR + at t (t = 5.1) and − at t−6 (t = −5.4); ΔSRV − at t (t = −5.9) and + at t−4 to t−6 (t = 12, 7, 8); cash-flow volatility measured as the SD of OCF/assets rises at t−4 to t−6 (t = 4.4, 2.6, 6.2). Some lags that are not significant in Table 4 are significant here: for ΔCFL t−1, t−4 and t−7 (t about −6, 4 and −4), for ΔSR t−1, t−5 and t−7 (about 3, −2.4 and −5, the last as large as at t−6), for ΔSRV t−1 (about −2), t−3 (about 4) and t−6. The rule of adding lags until they are no longer significant (p. 590) therefore does not stop at t−7 here. Adding current CFL and CFV, as Table 4 does, leaves these signs unchanged, but the paper's positive effects of CFL on ΔSR (.19) and of CFV on ΔSRV (.22) do not appear here: CFL is negative (t = −1.5 if a missing `dlcq` counts as zero, −2.0 if these quarters are dropped) and CFV is not significant. The ΔCFL signs at t, t−5 and t−6 also appear when none of these effects is built in (t = 27, −4.5, −3.1): an unexpectedly strong sales quarter both meets the forecast and has a high cash flow (+ at t), and a low budget is partly repeated four quarters later (+ at t−4, back down at t−5). The ΔSR, ΔSRV and cash-flow-volatility results do need the built-in effects, except the rise in ΔSR at t−1: a quarter that beats the forecast is announced in the next quarter, and the simulated stock price then reacts to the good news (`ERC` in `generate.py`).
- **Not matched / simplified (assumed):** all parameters and quirks; the number of firms removed by each filter. Balance-sheet items were generated as separate shares of `atq`, so `ceqq` + `dlttq` + `lctq` exceeds `atq` in 31% of firm-quarters (by up to 29%): do not add them up. **Daily returns are replaced by monthly returns** (daily data for ~650 firms would exceed the repository's size limit), so SR and SRV are monthly-based (our SRV, annualised over trailing 12 months, averages 59 vs 64.18 in Table 1). The paper's coefficient of variation for CFV explodes when mean cash flow is near zero (median 1.15 here; mean meaningless), which fits the SD of 118.4 in Table 1; with the raw CV our Table 4 CFV results are noise, and the immediate fall of CFV at t is not built in. AM has a positive, significant coefficient here (a sales shortfall both raises R&D/sales and triggers downward revisions); the paper reports a small, insignificant negative one. Table 1 itself has problems we did not try to reproduce: RD and AD are labelled as ratios to total assets but their means (.09 and .009) look like ratios to sales; MRI's mean of .24 looks annual (our quarterly SG&A/assets is 0.067, about 0.27 when multiplied by 4); several SDs are implausible (AF 125.8, BE 57.4, OCF 103.8, AM 55.58). The correlations of Table 1 are not reproduced either; the largest gaps are R&D/sales with MRI (.47 here, −.13 in Table 1), log assets with AFD (.02, .56), R&D/sales with AF (−.58, −.14), log assets with OCF (−.01, .39), AF with OCF (.53, .13) and cash-flow volatility with return volatility (about 0, .43). More firms react here than in the paper: in firm-by-firm regressions 61% (URD) and about half (UA) have a significant negative AF slope, against 29% and 37% in Table 3 (p. 590). In Table 2, the MRI coefficient for URD (1.21) lies outside its interval (−.39, .03), as does the PP coefficient for UA (.22; −.36, −.09); Table 4's REAM(t) coefficient for ΔSR is 3.02, the text says 1.29. Past performance is 1 for 46% of our firm-quarters (paper .52) because returns are skewed.

## 6. Exercises

1. **Read first.** Read "Data" and "Independent Variables" (pp. 585–587) and the long-term method (p. 590, footnotes 11–13). For each variable in Table 1, write down the source file, the quarter it refers to (t or t−1) and every choice the text leaves open (window for "just after" the release, scaling of AFD, timing of MRI, industry for PP, size filter on observations or firms).
2. **Build the sample.** Apply the SIC, segment, size and four-year filters in different orders and with the different readings of Section 4. How close do you get to 515 firms and about 30 quarters? Which filter is most sensitive to your reading, and how much does the length of the forecast window (Section 3) change the answer?
3. **Construct the variables and reproduce Table 1** (p. 586): estimate Eqs. 1–2 (fixed vs random intercepts), build AF, AFD, AM, BE (with and without `noneq_incent` after 2005), OFE and TFE (naive vs careful keyword coding), MRI, OCF and PP. Compare means with Table 1 and footnote 8. Section 5 lists Table 1 entries that do not fit their labels: test each one with your own numbers (for example, R&D over assets next to R&D over sales) and look for others.
4. **Estimate the main model** (Eq. 4) with firm and time effects, first with raw and then with mean-centred moderators. Compare the signs with Table 2 (p. 589). Explain why the AF coefficient changes meaning when the moderators are not centred, and why the paper's random-intercept residuals from stage 1 and a fixed-effects stage 2 might interact.
5. **Push further.** (a) Run firm-by-firm regressions of URD on AF, classify firms as in Table 3 (p. 590) and compare Tobin's q and CEO tenure across groups as in Table 5 (p. 592). (b) Estimate Eq. 6 (Table 4, p. 591) with REAM(t)…REAM(t−7), with and without the lagged dependent variable, and with CFV measured as a coefficient of variation vs a volatility scaled by assets. (c) Footnote 7 (p. 585) measures the forecast against "potential EPS": last quarter's EPS plus the change predicted from a regression on the other firms of the industry. Build it from `ibes_actuals`, `crsp_monthly`, `ff_factors_monthly` and the header `sic` (compound the monthly returns of quarter t−1, net of the market, in place of daily returns; winsorise the price-scaled EPS changes; decide what to do with industries of only a few firms) and estimate Eq. 4 again. The paper's results hardly change. In these files the AF effect stays negative but becomes much weaker, and the two interactions with CEO experience disappear (for URD also the one with BE and, in most versions, the one with MRI), because the simulated managers compare the consensus with the firm's usual level (Section 5). Which benchmark would you expect real managers to use, and how could you tell?
6. **Boxes and arrows.** Draw the paper's model (forecast → unanticipated budgets, moderated by monitoring and bonding costs; real activity management → future cash flows and returns). Label each box with the file and column that measures it, and add an arrow for at least one mechanical link the design cannot rule out (for example, an unexpectedly strong sales quarter lowers R&D/sales, so it looks like an unanticipated R&D cut in a quarter that also beats the forecast).

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy`, `pandas` and a copy of the whole repository, because it imports `common/msdata.py`. It overwrites `data/` and `DATA_DICTIONARY.md`.
