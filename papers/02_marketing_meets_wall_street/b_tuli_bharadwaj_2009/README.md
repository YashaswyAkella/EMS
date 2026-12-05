# Tuli & Bharadwaj (2009): Customer Satisfaction and Stock Returns Risk

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Tuli, K. R., & Bharadwaj, S. G. (2009). Customer satisfaction and stock returns risk. *Journal of Marketing, 73*(6), 184–197. https://doi.org/10.1509/jmkg.73.6.184 |
| **Course block** | Marketing Meets Wall Street / Influencer Marketing (Sessions 3–4) |
| **Paper type** | Empirical: secondary panel data (ACSI + CRSP + Compustat + Fama–French factors) |
| **Unit of analysis in the paper** | Firm-year, where the "year" is the four quarters to which a firm's ACSI score refers |
| **Raw files here** | 9 CSV files, 410,785 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

- **Data sources:** firm-level scores from the American Customer Satisfaction Index (pp. 187–188); daily stock returns from CRSP; the value-weighted market, SMB, HML, the risk-free rate and the momentum factor from Kenneth French's data library (p. 188 and footnote 3); quarterly Compustat for the control variables, defined with legacy item numbers in the Appendix (p. 195).
- **Sample frame and period:** ACSI-covered firms whose shares trade on NYSE, AMEX or NASDAQ (p. 187); scores released from the fourth quarter of 1994 to the fourth quarter of 2006 (p. 188). ACSI releases each sector once a year, but in different quarters (durables in Q2, retail in Q4; p. 188).
- **Sample construction / filters:** only firms with at least three years of satisfaction scores, because the models use changes and lagged changes (p. 188). The four risk measures come from Fama–French three-factor regressions on the daily returns of the four quarters for which satisfaction is measured (Eq. 1–5, p. 187). Quarterly Compustat data are aligned with the annual ACSI data following Jacobson and Mizik (p. 188).
- **Final sample:** 1,318 firm-year observations (= 1,318 first-stage regressions) from 29 two-digit SIC industries, utilities being the largest group with 255 (p. 188, Table 1); 1,162 first differences (Table 2, p. 189); 806 observations from 129 firms in the GMM models (Table 3, p. 191). On average the three-factor model explains 21% of the return variance (p. 188).
- **Key measures:** see Section 3.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/acsi_scores_wide.csv` | ACSI score tables as published on the web (wide) | published entity (company, brand or "All Others") | 223 |
| `data/acsi_release_schedule.csv` | ACSI release calendar | sector × ACSI year | 78 |
| `data/crsp_daily.csv` | CRSP daily stock file (`permno`, `date`, `ret`) | security × trading day | 358,232 |
| `data/crsp_stocknames.csv` | CRSP name/exchange history | security × name period | 185 |
| `data/ccm_link.csv` | CRSP/Compustat Merged link table | link period | 187 |
| `data/compustat_company.csv` | Compustat company header | firm | 1,076 |
| `data/compustat_quarterly.csv` | Compustat Fundamentals Quarterly | firm × fiscal quarter × format | 43,242 |
| `data/ff_factors_daily.csv` | French data library, daily factors (percent) | trading day | 3,781 |
| `data/vol_index_daily.csv` | Implied-volatility index (VIX-style) | trading day | 3,781 |

```mermaid
flowchart LR
  A["acsi_scores_wide"] --> CS["log ACSI score (firm-year)"]
  S["acsi_release_schedule"] --> W["ACSI-year window (4 quarters)"]
  CO["compustat_company"] --> G["gvkey (name match)"]
  CS --> G
  G --> L["ccm_link + crsp_stocknames: permno, exchange"]
  L --> R["daily FF3 regressions: beta, downside beta, idiosyncratic and downside idiosyncratic risk"]
  D["crsp_daily"] --> R
  F["ff_factors_daily"] --> R
  W --> R
  Q["compustat_quarterly"] --> X["leverage, R&D/assets, ROA, log assets, dividend yield, current ratio, SIC4 HHI"]
  W --> X
  R --> M[("first-difference GMM, Eq. 6-9")]
  CS --> M
  X --> M
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Customer satisfaction | Reshape `acsi_scores_wide` to long (one row per entity-year), treat `NM` as missing, drop `All Others`, combine brand rows into their `parent_company` and renamed rows into one firm, match names to `compustat_company.conm` after normalising them (case, punctuation, legal suffixes), take the natural log | p. 187 |
| ACSI-year window | For each sector-year take the quarter of `release_date` in `acsi_release_schedule`; the window is the four calendar quarters ending with that quarter (our reading of "the four quarters for which satisfaction is measured") | pp. 187–188 |
| Security identifier | `gvkey` → `lpermno` in `ccm_link` (link types LC/LU, primary links P/C, link valid at the window end); keep securities with `exchcd` 1–3 in `crsp_stocknames` on that date | pp. 187–188 |
| Systematic risk (β) | Within each window, regress the daily excess return `100*ret - rf` on `mkt_rf`, `smb`, `hml`; β is the `mkt_rf` slope | Eq. 1–3, p. 187 |
| Idiosyncratic risk | Standard deviation of the residuals of that regression (daily, in percent) | Eq. 1, p. 187; Table 2 |
| Downside systematic risk | Same regression on the days with `mkt_rf < 0` only | Eq. 4, p. 187 |
| Downside idiosyncratic risk | Standard deviation of the residuals of the regression run on the days on which the firm's excess return is negative | Eq. 5, p. 187 |
| Leverage | `dlttq / (dlttq + prccq * cshoq)` | Appendix, p. 195 (DATA51, DATA14, DATA61) |
| R&D intensity | `xrdq / atq` (sum R&D over the window's four quarters; decide what to do when `xrdq` is missing) | Appendix (DATA4/DATA44) |
| Return on assets | `oibdpq / atq` (sum over the window) | Appendix (DATA21/DATA44) |
| Firm size | `log(atq)` | Appendix (DATA44) |
| Dividend payout | cash dividends / (`prccq * cshoq`); `dvy` is year-to-date, so de-cumulate it within fiscal years before summing the window's quarters | Appendix (DATA89) |
| Liquidity | `actq / lctq` | Appendix (DATA40/DATA49) |
| Competitive intensity | Herfindahl index of `saleq` across **all** firms with the same four-digit `sic` in `compustat_company` | Appendix (DATA2) |
| Model | First differences of all variables, lagged change of the dependent variable, year dummies; Arellano–Bond GMM with lagged levels as instruments for the lagged dependent variable, satisfaction and R&D | Eq. 6–15, pp. 189–190; Table 3 |

## 4. Raw-data quirks you will have to handle

- **Wide web table.** One column per year (`y1994` … `y2006`), scores stored as text, `NM` for "listed but not measured", plus a derived `prev_year_pct_change` column you should not use as data.
- **Rows that are not firms.** `All Others` aggregates in every industry; brand-level rows for three automakers (the parent is given in `parent_company`; the paper does not say how brand scores were combined); five firms appear under two names after a rename.
- **Entities you cannot link.** Sixteen entities have no US listing (private, mutual, cooperative or foreign firms): no gvkey, no permno. Fourteen listed firms have only one or two years of scores (three-year rule). Four firms were scored before their IPO, so their first windows have almost no returns; decide on a minimum number of trading days per window.
- **Names never match exactly.** ACSI ("Firm 0042 Inc.", "The Firm 0042 Company"), Compustat ("FIRM 0042 HOLDINGS INC") and CRSP spell names differently.
- **Sector-specific timing.** Release quarters differ by sector. The 1994 baseline is released in Q4 1994 for every sector (assumed), so for sectors released in Q1–Q3 the 1994 and 1995 windows overlap.
- **Units differ across sources.** CRSP `ret` is a decimal; the French factors and `rf` are in percent.
- **Restricted extract.** `crsp_daily` holds each permno only from one quarter before its first ACSI window to the end of its last one; a few returns are missing. Weekdays only (holidays are not removed).
- **Links and listings change over time.** `ccm_link` has `NR` rows without a permno (before an IPO) and three firms with a second share class (`linkprim = J`, `shrcls = B`) whose returns are also in `crsp_daily`; some firms move from NASDAQ to NYSE during the sample; two firms are ADRs (`shrcd = 31`, foreign `fic`). The paper only states the exchange filter, so the ADR decision is yours.
- **Industry codes disagree.** CRSP `siccd` differs from Compustat `sic` for some firms; `sic` is stored as a number, so 0100 appears as `100`.
- **Compustat quarterly.** Fiscal years end in January (most retailers), March, June, September or December, so fiscal quarters must be mapped to calendar windows (`datadate` or `datacqtr`); `dvy` is year-to-date; `xrdq` is missing (not zero) for firms that do not report R&D; banks and insurers have no `actq`/`lctq` and an extra `indfmt = FS` duplicate of every quarter (keep `INDL`); `prccq` is missing before the IPO; a few items are missing at random.
- **The HHI needs the whole industry.** `compustat_quarterly` includes about 900 non-ACSI firms that share a four-digit SIC with an ACSI firm; they matter only for the Herfindahl index.

## 5. How the synthetic data were calibrated

- **Matched to the paper:** the period (ACSI years 1994–2006) and the industry composition of Table 1 exactly: the correctly filtered sample has 1,318 firm-years from 156 firms in the 29 SIC2 industries of Table 1, and 1,162 first differences (Table 2). Means (SDs) from our own construction of the variables, with Table 2 in brackets: β 0.90 (0.47) [.91 (.45)]; downside β 0.86 (0.58) [.91 (.55)]; idiosyncratic risk 1.75 (1.06) [1.80 (1.07)]; downside idiosyncratic risk 1.24 (0.75) [1.24 (.81)]; log satisfaction 4.33 (0.09) [4.32 (.09)]; leverage 0.25 (0.23) [.28 (.23)]; R&D/assets 0.014 (0.056) [.01 (.04)]; ROA 0.13 (0.08) [.13 (.08)]; log assets 9.58 (1.50) [9.65 (1.45)]; dividends 0.028 (0.032) [.03 (.04)]; liquidity 1.32 (0.84) [1.25 (.69)]; HHI 0.21 (0.15) [.19 (.19)]. The year-to-year correlation of log satisfaction is about .92 (the paper reports .91, p. 192). Changes: SD of Δβ 0.43 [.44], Δdownside β 0.63 [.66], Δidiosyncratic 0.82 [.81], Δdownside idiosyncratic 0.61 [.74], Δlog satisfaction 0.039 [.04].
- **Built-in relationships (direction only):** within a firm, a rise in (latent) satisfaction lowers the beta of down-market days strongly and the beta of up-market days less, so both overall and downside beta fall (H1a, H1b), and it lowers idiosyncratic volatility (H2a, H2b); rising book leverage raises beta and volatility, rising profitability lowers volatility. Between firms, satisfaction is negatively related to the risk measures, leverage and size, and positively to profitability and dividends (Table 2 signs). Our check on correctly built variables: first-difference regressions with the lagged change, controls and year dummies give ΔlogCS coefficients of −1.1, −2.0, −2.3 and −1.7 (OLS) and −0.6, −1.4, −2.5 and −2.0 (one-step Arellano–Bond GMM) for β, downside β, idiosyncratic and downside idiosyncratic risk; Table 3 reports −1.88, −3.76, −3.42 and −2.31. All signs agree; the beta coefficient is the least precise.
- **Not matched / simplified (assumed):** firms per industry, all industry parameters, the release quarters other than durables and retail, the Q4 release of the 1994 baseline, and every quirk listed above. Raw correlations between Δsatisfaction and the Δrisk measures are about −.10 to −.12, stronger than in Table 2 (−.05 to −.07). Several change statistics of the controls in Table 2 look inconsistent with their level statistics (e.g. a dividend-change SD of .34 against a level SD of .04, a mean ROA change of .07) and were not targeted. If missing R&D stays missing, the GMM sample is about 620 observations from 124 firms instead of 806 from 129 firms. Average three-factor R² is about .28 (paper .21). There are no I/B/E/S data (the analyst-dispersion check in Table 4 cannot be done) and no daily prices (use `prccq` for the $2 filter).

## 6. Exercises

1. **Read first.** Read "Measures" and "Data Collection" (pp. 187–188) and the Appendix (p. 195). For each of the four risk measures, write down exactly which trading days enter its regression, and what "the four quarters for which satisfaction is measured" means once you look at `acsi_release_schedule.csv`. Which alternative definitions of the window are defensible?
2. **Build the sample.** Reshape the ACSI table, match names to gvkeys, link to permnos with date-valid primary links, apply the exchange filter and the three-year rule. Compare your firm-years by two-digit SIC with Table 1 (p. 188). Document how many rows each step removes and what you decided about brands, renamed firms, ADRs, pre-IPO years and the overlapping 1994 windows.
3. **Construct the variables** in Section 3 and reproduce the level and change panels of Table 2 (p. 189). Which of Table 2's change statistics can you reproduce, and which seem to have been computed differently?
4. **Estimate the main model** (Eq. 6–9, pp. 189–190), first by OLS in first differences with the lagged change and year dummies, then by Arellano–Bond GMM with the instruments described on p. 190. Compare signs and magnitudes with Table 3 (p. 191). Why is the OLS coefficient on the lagged change so negative?
5. **Push further.** Re-run the main models with the robustness variants in Table 4 (p. 192): the Carhart model (`umd`), the Ang et al. model with the daily change in `vol_index` as an extra factor, dropping the top and bottom 5% of residuals, dropping observations with a price below $2, and (footnote 4) dropping SIC 37, 59, 73 and 49. Then change the window to end one quarter before the release and see whether the conclusions move.
6. **Boxes and arrows.** Draw the paper's model (satisfaction → four risk measures, with the controls) and label each box with the column(s) in these files that measure it.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).
