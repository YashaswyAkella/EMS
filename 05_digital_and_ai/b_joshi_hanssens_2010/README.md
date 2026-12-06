# Joshi & Hanssens (2010): The Direct and Indirect Effects of Advertising Spending on Firm Value

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Joshi, A., & Hanssens, D. M. (2010). The direct and indirect effects of advertising spending on firm value. *Journal of Marketing, 74*(1), 20–33. https://doi.org/10.1509/jmkg.74.1.20 |
| **Course block** | Digital and AI-Enabled Strategies (Sessions 9–10) |
| **Paper type** | Empirical: secondary time-series data (firm-by-firm VAR/VEC persistence models on monthly advertising, accounting and stock-return series) |
| **Unit of analysis in the paper** | firm-month (five PC makers 1991–2005, four sporting-goods firms 1995–2004); firm-quarter in the pooled robustness model |
| **Raw files here** | 11 CSV files, 73,731 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

Paraphrased, with pointers to the journal's page numbers (pp. 20–33). Read the paper itself before using the files.

- **Data sources:** Table 1 (p. 24) lists every variable with its role (endogenous or exogenous), its unit and its source. The data paragraph on p. 26 adds detail:
  - monthly advertising spending, bought from TNS Media Intelligence (thousands of dollars);
  - sales and pretax profit (millions) and R&D (listed as thousands), from Compustat;
  - stock returns, firm size and SIC codes from CRSP (step 1, p. 23), plus the S&P 500 index;
  - the three Fama–French factors, from the Kenneth French Data Library;
  - innovation announcements found in Factiva and LexisNexis, following Sood and Tellis (2009);
  - a merger-and-acquisition indicator (no source named).

  The monthly Consumer Price Index deflates every monetary series (p. 26).
- **Sample frame and period:** two industries chosen because they sat at different stages of the product life cycle (p. 25):
  - the five leading PC makers, with 15 years of monthly data (1991–2005);
  - four leading sporting-goods firms, with 10 years (1995–2004). In 2004 these four had about USD 19 billion of sales, around 28% of their industry (p. 25).
- **Firm-value measure:** the matched-firm return (MFR), built in four steps (p. 23):
  - each month, every focal firm is paired with the firm in its four-digit SIC code that is closest in size and market-to-book ratio (MBR), within ±30% of its size;
  - another focal firm may not serve as the match (footnote 1);
  - when no match exists, the search moves to the three-digit and then the two-digit SIC code; footnote 2 also allows a match from an unrelated SIC code;
  - the MBR is the second dependent variable, used as a robustness check (p. 23).
- **Final sample:** 180 monthly observations per PC firm and 120 per sporting-goods firm (p. 29). Model fit by firm is in Table 2 (p. 26).
- **Model:**
  - unit-root and cointegration tests come first (pp. 25–26);
  - then one VAR per firm, in differences (eqs. 1–2 and footnote 3, p. 24), with the lag length chosen by the Schwarz BIC;
  - accumulated generalized impulse responses, whose duration is set by the rule on p. 25, and forecast-error variance decompositions (Table 4, p. 28; footnote 8).
  - Extensions:
    - pairwise competitor models estimated as vector error-correction models (eq. 3, pp. 27–28; Table 5);
    - a pooled quarterly panel VAR with firm intercepts, tested for poolability with a Chow test (eq. 4, p. 29);
    - Dorfman–Steiner budget calculations (eqs. 5–6, p. 30; Tables 6–7, pp. 30–31).
- **Key measures:** see Section 3 below.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/tns_adspend_monthly.csv` | TNS Media Intelligence monthly extract, nominal USD thousands, 1990–2005 | advertiser × brand × medium × month (reported cells only) | 36,051 |
| `data/crsp_msf.csv` | CRSP monthly stock file: focal firms plus a pool of candidate matching firms | security-month | 21,067 |
| `data/crsp_msenames.csv` | CRSP names history (historical SIC codes) | security × name period | 136 |
| `data/crsp_msedelist.csv` | CRSP delisting file | security | 127 |
| `data/crsp_sp500_monthly.csv` | CRSP S&P 500 index file (synthetic path) | month | 192 |
| `data/ff_factors_monthly.csv` | Kenneth French Data Library, three factors (synthetic values, in percent) | month | 192 |
| `data/cpi_monthly.csv` | Monthly CPI (synthetic level path) | month | 192 |
| `data/compustat_fundq.csv` | Compustat quarterly fundamentals, USD millions | firm × fiscal quarter | 7,537 |
| `data/ccm_link.csv` | CRSP/Compustat link table (assumed) | link record | 131 |
| `data/news_announcements.csv` | Factiva and LexisNexis search exports | news item | 8,049 |
| `data/sdc_ma_deals.csv` | SDC-style M&A extract (assumed source) | deal | 57 |

```mermaid
flowchart LR
  TNS["tns_adspend_monthly<br/>brand x medium x month<br/>USD thousands, nominal"] --> A["A: monthly ad spend<br/>sum brands and media, deflate"]
  CPI["cpi_monthly"] --> A
  CPI --> RPRD
  FQ["compustat_fundq<br/>fiscal quarters, USD millions"] --> RPRD["R, P, RD<br/>quarterly to monthly"]
  FQ --> BE["Book equity known<br/>at each month (rdq)"]
  LINK["ccm_link"] --> ID["gvkey to permno"]
  FQ --> ID
  MSF["crsp_msf + crsp_msenames<br/>+ crsp_msedelist"] --> MATCH["Matched firm each month<br/>SIC level, size +/-30%, MBR"]
  BE --> MATCH
  ID --> MATCH
  MATCH --> MFR["MFR = focal return<br/>minus matched return"]
  NEWS["news_announcements"] --> I["I: innovation count<br/>deduplicated across databases"]
  SDC["sdc_ma_deals"] --> M["M: acquisition dummy"]
  FF["ff_factors_monthly<br/>crsp_sp500_monthly"] --> X["Exogenous block<br/>S, T, I, M, SP, factors"]
  I --> X
  M --> X
  A --> VAR[("Firm-by-firm VAR / VECM<br/>GIRFs and FEVD<br/>Tables 2-5")]
  MFR --> VAR
  RPRD --> VAR
  X --> VAR
  VAR --> DS["Dorfman-Steiner budgets<br/>eqs. 5-6, Tables 6-7"]
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| The nine sample firms | Match the advertiser names in the TNS file to `conm` in Compustat (spellings differ). Follow `gvkey` through `ccm_link` (usable link types, primary links, valid dates) to the CRSP `permno`. Keep the five PC makers for 1991–2005 and the four sporting-goods firms for 1995–2004. Drop the two smaller advertisers that are not industry leaders. | p. 25 |
| A (advertising) | Sum `dollars_000` over brands and media by firm-month. A month without rows means nothing was measured, so decide between zero and missing. Deflate with `cpi_monthly` and take logs. | Table 1 (p. 24); p. 26 |
| Market value and MBR | Market value = \|`prc`\| × `shrout` / 1000 (USD millions). Decide whether to match on this month's or last month's value. MBR = market value / `ceqq`, using the latest quarter whose `rdq` precedes the month. | p. 23 (step 1); Table 1 |
| MFR | For each focal firm and month: take the candidates in the same four-digit SIC, using the SIC valid that month from `crsp_msenames`. Keep those within ±30% of the focal firm's size, never another focal firm, and pick the closest MBR. Fall back to the three- and two-digit SIC, then to footnote 2. MFR = focal `ret` − matched `ret`. Decide what to do when the match delists (`crsp_msedelist`). | pp. 23, footnotes 1–2 |
| R, P, RD | Use `saleq`, `piq` and `xrdq`, which exist only by fiscal quarter, and fiscal years end in different months (`fyr`). Map them to calendar months, deflate, and log sales. Profit stays in levels because of losses. | Table 1; p. 25; p. 29 |
| I (innovation) | Count items tagged with one of the five innovation subjects (setup, development and market activities). The same event appears in both databases with dates up to two days apart, so deduplicate on the `ref` number in the headline. Count by firm-month. | Table 1; p. 26 |
| M (acquisitions) | Completed deals by firm-month (decide: announcement or effective month; partial stakes?) | Table 1 |
| S, T, SP, SMB, HML, RMF | Month dummies and a trend. Take the S&P 500 return, and divide the Fama–French factors by 100. | Table 1; eqs. 1–2 |
| Accumulated investor response | Run ADF tests, then estimate a VAR per firm on MFR, R, P, A and RD with the exogenous block (BIC lags). Compute the generalized IRF of MFR to an ad shock, accumulate it, and set its duration with the \|t\| > 1 rule. | pp. 24–27; Tables 2–3 |
| Share of advertising in firm-value variance | Cholesky FEVD of MFR, periods 1–10 | p. 27, footnote 8; Table 4 |
| Competitor advertising (C) | For each PC firm, add one rival's ad series to its VAR (20 pairs). Test cointegration first and use a VECM if it is present. | eq. 3; pp. 27–28; Table 5 |
| Pooled quarterly model | Aggregate to quarters and stack firms with firm intercepts and common slopes. Run the Chow test. | eq. 4; p. 29 |
| Dorfman–Steiner budget | Use eqs. (5)–(6): baseline sales, the gross margin (`saleq` − `cogsq`)/`saleq`, the ad elasticity, and annual sales and ad spending measured in the same units | p. 30; Tables 6–7 |

## 4. Raw-data quirks you will have to handle

- **Four spellings of each name.**
  - TNS: `Firm PC-A Inc`.
  - Compustat and CRSP: `FIRM PC-A INC`.
  - News: three variants.
  - SDC: TNS style.

  No common identifier links advertising to the financial data.
- **Identifiers.** Compustat uses `gvkey` and CRSP uses `permno`; `ccm_link` connects them. It also contains four rows to drop (link types `NR`/`NU`, `linkprim` `J`), and its links are valid only between `linkdt` and `linkenddt`.
- **TNS cells.**
  - Spending is nominal, in thousands, at rate-card prices.
  - Cells under USD 1,000 are not reported, and the smallest sporting-goods advertiser has a few months with no rows at all.
  - Internet appears only from 1997.
  - Each firm has two brands.
  - The extract covers whole product categories, so two smaller advertisers outside the paper's sample are included.
- **Booked cost differs from measured spending.** The advertising cost that firms book inside `xsgaq` is smaller than the TNS estimate. Do not expect the two to match.
- **Compustat timing.**
  - Data are quarterly only.
  - Fiscal years end in January, May, September, October or December for the focal firms.
  - `fyearq` follows Compustat's convention: years ending January–May take the previous calendar year.
  - `rdq` (the report date) tells you when investors could see the numbers.
- **Units differ across sources.**
  - Compustat reports USD millions, while Table 1 lists R&D in thousands.
  - TNS reports USD thousands.
  - Fama–French factors are in percent, and CRSP returns are decimals.
- **CRSP.**
  - A negative `prc` is a bid/ask average; use its absolute value.
  - Prices drop by half at 2-for-1 splits, so compute market value from `prc` × `shrout` each month.
  - `ret` is missing in a firm's first listed month and in a few other months.
  - `hsiccd` is the firm's *latest* SIC repeated on every row. Nine firms changed SIC, and their historical codes are in `crsp_msenames`.
  - Candidate firms list (IPOs) and delist (mergers, failures) during the window.
- **Dates.** CRSP `date` is the last trading day, not the calendar month-end. Compustat `datadate` is a month-end, and the factor file uses `yyyymm`.
- **News.**
  - Non-innovation subjects must go: earnings, litigation, management changes and advertising campaigns.
  - The same event appears in both databases.
  - Earnings items cluster in report months.
- **Deals.** Some deals are withdrawn, so `date_effective` is missing; values are often undisclosed, and a few deals are partial stakes.
- **Window.** Every file covers 1990–2005, wider than both samples, and one sporting-goods firm lists only in mid-1993.

## 5. How the synthetic data were calibrated

Synthetic firm PC-A plays the role of the first PC row of Table 3 (p. 27), PC-B the second, and so on to PC-E. SG-A to SG-D follow the four sporting-goods rows in the same order.

- **Matched to the paper:**
  - Sources, units, frequencies and windows of Table 1 and p. 25, with 180 and 120 monthly observations (p. 29).
  - The four sporting-goods firms' 2004 sales total about USD 19.0 billion (p. 25), and their R&D is about 2% of sales (p. 26 says 2–3%).
  - Year-end market values of PC-A and PC-B in 1997–2000 equal Table 6 (p. 30).
  - Annual measured ad spending of PC-A and PC-B in 1997–2000 equals Table 7's actual expenditures (p. 31), read in thousands of dollars as Table 1 states.
  - Plugging the Table 3 elasticities and the gross margins in `compustat_fundq` into eqs. (5)–(6) gives optimal budgets of the same order as Table 7's.
  - The long-run sales elasticities of advertising in the generator equal Table 3's column 2. The R&D elasticities roughly follow column 3, with negative values set to zero.
- **Built-in relationships (direction only):**
  - Abnormal returns rise with observed changes in a firm's (deseasonalised) advertising, partly in the same month and mostly a month later, with some persistence (p. 27).
  - The effect is near zero for PC-E and SG-C, mirroring the two non-significant investor effects in Table 3.
  - Sales respond to advertising and R&D.
  - Rivals' advertising lowers the abnormal returns of the three smaller PC firms (direction of Table 5, pp. 28–29).
  - Ad budgets follow sales and rise around product launches (p. 24).
  - Rivals' ad levels error-correct toward each other (cointegration, p. 27).
  - Innovation announcements, quarterly sales surprises and acquisition announcements also move returns.
- **What our own estimates give** on correctly built variables (a throwaway script, not in the repository):
  - It uses BIC lag 1, month dummies, a trend, I and M as exogenous variables, and 150 bootstrap replications.
  - MFR is stationary for all nine firms. Deseasonalised log advertising and quarterly log sales look evolving for six of nine each (p. 26 says most).
  - The R² of the MFR equation is 0.14–0.32 (the paper reports changes, p. 26: .155–.310).

  | Firm | Paper, Table 3: investor effect | Ours: accumulated GIRF of MFR to a unit ad shock (bootstrap t) | Ours: FEVD of MFR due to A, period 10 | Paper, Table 4, period 10 |
  |---|---|---|---|---|
  | PC-A | significant | 0.23 (2.1) | 3.0% | 4.7% |
  | PC-B | significant | 0.30 (2.9) | 3.2% | 5.7% |
  | PC-C | significant | 0.35 (2.7) | 11.0% | 5.7% |
  | PC-D | significant | 0.34 (3.9) | 7.8% | 3.3% |
  | PC-E | not significant | 0.05 (0.6) | 1.0% | not reported |
  | SG-A | significant | 0.47 (3.1) | 7.7% | 4.2% |
  | SG-B | significant | 0.37 (1.9) | 2.8% | 2.1% |
  | SG-C | not significant | 0.10 (0.6) | 1.8% | not reported |
  | SG-D | significant | 0.39 (2.3) | 7.8% | 3.5% |

  - Competitor pairs: the accumulated response to a rival's ad shock is negative in 7 of the 8 built-in pairs and averages about zero elsewhere.
  - The pooled quarterly model gives a positive accumulated MFR response in both industries.
- **Not matched / simplified (assumed):**
  - **Magnitudes.** Our responses are per unit of log advertising and far larger than the elasticities in Table 3; they were set so that 120–180 months can detect them. Compare signs, the significance pattern and FEVD shares, not coefficients.
  - **Timing.** Our FEVD reaches its level after two months, whereas Table 4 builds up over four to eight periods.
  - **Firm sizes and paths.** Sales paths, all other market values and firm sizes are assumed.
  - **Matching pool.** The candidate pool (about 120 firms) is assumed. Matching the large sporting-goods firms often needs the two-digit level or the footnote 2 fallback.
  - **Sources the paper does not describe.** The link table, the M&A file, the CPI, the S&P 500 and the factor series are synthetic.
  - **TNS details.** The media list, brand splits and the booked-to-measured cost ratio (one half) are assumptions.
  - **Cointegration.** It is built in but weak: an Engle–Granger test detects it for some rival pairs only.
  - **Correlations.** Monthly ad growth rates of rivals are nearly uncorrelated but not below footnote 9's .04.

## 6. Exercises

1. **Read first.** Read pp. 22–24 (hypothesis, the four MFR steps, eqs. 1–2) and Table 1. For each Table 1 variable, write down its source and unit, then find the file and column that supplies it here. Two Table 1 entries disagree with the text or with the source databases: which ones, and does it matter? Then check the advertising-campaign example on p. 25 against the date of the source it cites.
2. **Build the sample and the MFR.**
   - Link the advertisers to CRSP and trim to the windows on p. 25.
   - Rebuild the matched-firm return month by month (p. 23). How often do you leave the four-digit SIC, and when do you need footnote 2?
   - How much do your MFRs change if you use `hsiccd` instead of the historical SIC, drop the ±30% size band, or let focal firms match each other (footnote 1)?
3. **Construct the variables and test for unit roots** (p. 26).
   - Sales, profit and R&D are quarterly (p. 29). Explain how you put them into a monthly model, and say what alternatives you considered.
   - Footnote 3 puts the VAR in differences, yet MFR is reported stationary (p. 26). Should MFR enter in levels or in changes?
   - Compare your R² with Table 2.
4. **Estimate the main model** firm by firm (eqs. 1–2).
   - Compute the accumulated generalized response of MFR to an advertising shock and its duration (p. 25), and compare signs and significance with the last column of Table 3.
   - Then reproduce Table 4. Which Cholesky ordering gives non-zero period-1 shares? Does the ordering really not matter (footnote 8)?
   - One cell in Panel B of Table 4 repeats a number from Panel A: find it.
   - Finally, read Figure 2 (p. 25) next to Table 3 and say what each axis should be labelled.
5. **Push further.**
   - (a) Estimate the competitor pairs (eq. 3, Table 5). Test for cointegration before choosing between a VAR and a VECM.
   - (b) Footnote 9 says every correlation among the advertising series is below .04 in magnitude. With 180 monthly observations, how likely is that even if the true correlations were zero? What do you find?
   - (c) Estimate the pooled quarterly model (eq. 4) and the Chow test (p. 29). What does "partially poolable" buy you?
6. **Dorfman–Steiner and units.** Use eqs. (5)–(6) (p. 30) with the Table 3 elasticities, the gross margins from `compustat_fundq` and the annual TNS totals to rebuild Table 7 for PC-A and PC-B.
   - Table 7's note gives the unit as hundreds of dollars, while Table 1 gives thousands. Which reading makes eq. (5) work, and what happens if sales and advertising enter in different units?
   - Then draw the paper's model as boxes and arrows (Figure 1, p. 21), labelling each box with the columns that measure it.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).

## 8. Real public data to try

> 🔗 **Real data, kept on the publisher's site.** The links in this section lead to the publisher's own pages. EMS holds no copy of these data: you get them from the publisher, under the publisher's terms. They are not the authors' data, and results from them are not a replication of the paper.

| | |
|---|---|
| **Publisher** | Securities and Exchange Commission (SEC), United States |
| **Where** | [Financial Statement Data Sets](https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets) (one ZIP file per quarter) and the XBRL "frames" service described on [EDGAR application programming interfaces](https://www.sec.gov/search-filings/edgar-application-programming-interfaces). An example frame: [advertising expense of every reporting company, 2023](https://data.sec.gov/api/xbrl/frames/us-gaap/AdvertisingExpense/USD/CY2023.json) |
| **Terms** | The SEC states that information presented on sec.gov is public information and may be copied or further distributed without its permission, and asks to be cited as the source ([Website dissemination](https://www.sec.gov/about/privacy-information)). A script must declare who runs it and keep to at most 10 requests a second ([Accessing EDGAR data](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)). |
| **What it holds** | The numbers that firms report to the SEC in their annual and quarterly filings, as filed, from January 2009. The data sets hold the figures on the face of the financial statements, with each firm's SIC code. A frame gives one value per company for one reported item and one period: the 2023 advertising frame held 1,743 companies when checked. |
| **Matches in this folder** | `compustat_fundq.csv`. For advertising, a yearly, firm-reported counterpart of `tns_adspend_monthly.csv` |
| **How it differs** | The data start in 2009, after the paper's windows (1991–2005 and 1995–2004). The advertising frame is a yearly total, and only for firms that report one; the paper's series are monthly, by medium, and come from TNS Media Intelligence. There are no share prices or returns. Figures are as filed, not standardised across firms as in Compustat. |
| **Checked** | 4 December 2026 |

**Try this.** Change the year in the frame's address to collect advertising for 2019–2023, and build a firm-year panel. How many firms report in all five years? What would restricting a study of advertising and firm value to those firms do to its conclusions?
