# Sorescu, Chandy & Prabhu (2003): Sources and Financial Consequences of Radical Innovation

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Sorescu, A. B., Chandy, R. K., & Prabhu, J. C. (2003). Sources and financial consequences of radical innovation: Insights from pharmaceuticals. *Journal of Marketing, 67*(4), 82–102. https://doi.org/10.1509/jmkg.67.4.82.18687 |
| **Course block** | Innovation (Sessions 7–8) |
| **Paper type** | Empirical: secondary panel data (firm-year counts) plus an event study of FDA approvals |
| **Unit of analysis in the paper** | Firm-year for H1 (66 firms, 1991–2000, unbalanced); one breakthrough approval for H2–H5 (195 events; 117 and 85 in subsamples) |
| **Raw files here** | 15 CSV files, 140,979 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

Page numbers below are the journal's printed page numbers (pp. 82–102).

## 1. What the methodology section says about the data

Paraphrase only, with page and table pointers so readers have to open the paper:

- **Data sources:** the authors combine 14 databases (p. 89; listed in Table 4, p. 90). The starting point is the NDA Pipeline, a commercial tracker of drugs through FDA approval (p. 88, footnote 1). The FDA classifies each approved drug by review priority (priority vs. standard) and chemical novelty (new molecular entity or not), and the paper maps these two codes onto its innovation types (Table 2, p. 88). Accounting data come from Compustat, Datastream and Standard & Poor's (Table 4). Sales-force data were bought from Verispan (p. 91). Table 4 also lists Schonfeld & Associates among the marketing-support sources; direct-to-consumer advertising enters only a robustness check (p. 97). Patents and citations come from the USPTO (p. 91), product portfolios from the National Drug Code (NDC) directory (p. 92), and the inventor of each drug from the Pink Sheet, Pharmaprojects and trade-press searches (p. 92). Stock data come from CRSP and Datastream (Table 4) for firms listed in the U.S., Europe and Japan, converted with daily Datastream exchange rates (Appendix A, p. 99). Credit spreads come from Lehman Brothers fixed-income data (Table 4; Appendix B, p. 100).
- **Sample frame and period:** a census of every FDA-approved breakthrough from 1991 to 2000: 380 market breakthroughs, technological breakthroughs and radical innovations (p. 88). Priority review plus a new molecular entity counts as a radical innovation. Priority review without one is a market breakthrough. Standard review of a new molecular entity is a technological breakthrough (p. 88, Table 2).
- **Sample construction / filters:** 255 of the 380 could be matched to accounting data. These belong to 66 publicly traded firms headquartered in seven countries, four of which were acquired before 2000 and are kept until their acquisition (pp. 88–89). The rest came from divisions of conglomerates, private firms, joint ventures, firms that had disappeared, or public firms without data (Table 3, p. 89). Of the 255, 226 have all three components of dominance and 212 also have stock data. Seventeen more are dropped because an earnings, dividend, equity-offering or M&A announcement fell in the NPV window (pp. 88–89). The 66 firms launched 3,891 new products in 1991–2000, so breakthroughs are under 7% of launches (p. 89).
- **Final sample:** for H1, an unbalanced firm-year panel of the 66 firms (Table 5, p. 93; no N reported). For H2–H5: 195 breakthroughs in Model 1 and 117 in Models 2–3, which add support and scope (Table 8, p. 96; the paper does not say which data cost the other 78 events). Table 9 uses 85 breakthroughs of 16 firms with advertising data (p. 97).
- **Key measures:** see Section 3 below.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/nda_pipeline_approvals.csv` | NDA Pipeline census of FDA approvals with the two FDA codes | one approval, any sponsor, Oct 1990–Mar 2001 | 5,867 |
| `data/fda_sponsor_link.csv` | the ownership research behind Table 3 | one sponsor name as printed by the FDA | 189 |
| `data/originator_records.csv` | Pharmaprojects / Pink Sheet / trade-press inventor search | one researched drug of a sample firm | 1,506 |
| `data/firm_header.csv` | Compustat / Datastream company records | one sample firm | 66 |
| `data/firm_financials_annual.csv` | Compustat (U.S.), Datastream and S&P (others) | firm × fiscal year, 1990–2000 | 683 |
| `data/salesforce_annual.csv` | Verispan sales-force audit | firm × calendar year covered | 224 |
| `data/dtc_advertising_annual.csv` | Schonfeld & Associates | firm × year (16 firms) | 120 |
| `data/uspto_patents.csv` | USPTO grants with forward citations | one granted patent | 35,950 |
| `data/ndc_products.csv` | NDC directory | one listed product | 10,652 |
| `data/daily_stock_prices.csv` | CRSP / Datastream daily files | security × trading day, event windows only | 49,974 |
| `data/market_index_daily.csv` | equally weighted market and pharma indices | market × trading day | 20,545 |
| `data/fx_daily.csv` | Datastream exchange rates | currency × day | 11,740 |
| `data/corporate_events.csv` | news screens for confounding announcements | one announcement | 3,309 |
| `data/rates_annual.csv` | government bond yields, tax rates, equity premium | country × year | 77 |
| `data/credit_spreads_annual.csv` | Lehman Brothers-style credit spreads | year × rating class | 77 |

```mermaid
flowchart LR
  AP[nda_pipeline_approvals] --> TY["innovation type: RI / MB / TB"]
  AP --> CNT["breakthrough and incremental counts per firm-year"]
  LK[fda_sponsor_link] --> CNT
  LK --> LIC["Licensed dummy"]
  OG[originator_records] --> LIC
  FN[firm_financials_annual] --> DOM["dominance factor score"]
  FX[fx_daily] --> DOM
  PT[uspto_patents] --> PAT["patents applied for"]
  HD[firm_header] --> NPV["3-day dollar NPV"]
  DP[daily_stock_prices] --> NPV
  MK[market_index_daily] --> NPV
  FX --> NPV
  CE[corporate_events] --> NPV
  SF[salesforce_annual] --> MS["marketing support"]
  AD[dtc_advertising_annual] --> MS
  FN --> TS["technology support"]
  PT --> TS
  ND[ndc_products] --> SC["product scope"]
  FN --> W["cost of capital (WACC)"]
  RT[rates_annual] --> W
  CS[credit_spreads_annual] --> W
  DOM --> H1[("Table 5: random-effects Poisson")]
  CNT --> H1
  PAT --> H1
  NPV --> H2[("Table 8: random-effects NPV regression")]
  DOM --> H2
  TY --> H2
  MS --> H2
  TS --> H2
  SC --> H2
  LIC --> H2
  W --> H2
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Innovation type (RI, MB, TB) | In `nda_pipeline_approvals`, keep approvals dated 1991–2000. `review_class` P with `chem_type_code` 1 = radical innovation; P with any other code = market breakthrough; S with code 1 = technological breakthrough; S with other codes = incremental. | p. 88, Table 2 |
| Sample firm and the Table 3 categories | Map `sponsor_name` to its owner with `fda_sponsor_link`. Breakthroughs whose owner has a `firm_id` are the 255. Group the rest by `ownership_type` / `parent_status`. | p. 89, Table 3 |
| Dominance | Per firm-year: sales, assets and profits (= assets × `roa_pct` / 100), converted to USD with `fx_daily` (decide on average vs. year-end rates). Then one principal *factor* (not component) and its factor score. Employees (`emp`) give the robustness version. | pp. 89–90 |
| Count of breakthroughs and controls (H1) | Breakthroughs per firm and year (the dependent variable). Incremental approvals of the same firm-year. Patents by `app_date` year from `uspto_patents`. A U.S. dummy from `firm_header.hq_country`, plus year dummies. | Eqs. 1–4, pp. 90–91; Table 5 |
| NPV of a breakthrough | Day 0 is `approval_date`. For days 0, +1, +2: R_t = (\|prc_t\| + divamt_t) / \|prc_{t−1}\| − 1, minus `ew_ret` of the firm's `stock_market`. Multiply the summed abnormal return by market value on day −1 (\|prc\| × `shrout`; pence → pounds; local currency → USD on that day). This is one reading of the appendix; see Exercise 3. | Appendix A, p. 99 |
| Confounded events | Drop an event if `corporate_events` has an announcement of the same firm on day 0, +1 or +2. | pp. 88–89 |
| Marketing support | Per firm-year: `sales_reps`, `calls_000`, `detailing_usd_m`, each divided by the number of new products (all approvals) that year; take logs if you like (the paper is silent). First principal component. For Table 9, add `dtc_adv_usd_m` per new product as a fourth item. | p. 91; p. 97 |
| Technology support | R&D (`xrd`, in USD) and a citation-weighted patent stock, each per new product; first principal component. The paper does not say how the stock is built (weights, depreciation, window): choose and justify. | p. 91 |
| Product support | Sum of standardized marketing and technology support. | p. 91 |
| Product scope | From `ndc_products`, the firm's products marketed in the last 17 years, counted by `ther_category`. Scope = entropy × number of products = Σ P_j ln(P / P_j). Use 14 and 21 years for robustness. | Eqs. 5–6, pp. 91–92 |
| Licensed (source of invention) | Compare `originator_records.originator_name`, mapped to its parent via `fda_sponsor_link`, with the parent of the approving sponsor. Universities are flagged in `originator_type`. Mind the definition problem flagged in Section 6. | p. 92, Eq. 7 |
| Cost of capital (WACC) | K_d = `rf_pct` + `spread_bp` / 100 for the firm's rating class. K_e = `rf_pct` + `beta_vendor` × `mrp_pct`. D = `dltt` + `dlc` (book). E = `csho` × `prcc_f` (pence!). WACC = K_d(1 − T)D/A + K_e E/A with A = D + E and T = `tax_rate_pct`. | Appendix B, p. 100 |
| Number of breakthroughs (NRI), Diuretics, Country | NRI = breakthroughs of the firm in the event year. Diuretics = major category in `drug_class` (text before ";"). Country = U.S. headquarters dummy. | Eq. 7, p. 92; p. 96 |

## 4. Raw-data quirks you will have to handle

- **The approvals file is the whole FDA census, not the sample.** It covers every sponsor and every approval, including incremental ones, from October 1990 to March 2001. Trim to 1991–2000 and classify the approvals yourself.
- **Sponsor names are as printed by the FDA.** One owner can appear as its own name, as "… Pharmaceuticals Inc", or as a subsidiary. Divisions of conglomerates, joint ventures, private firms and firms acquired before 2000 are in the census but have no `firm_id` in `fda_sponsor_link`.
- **Originators are sometimes the introducing firm's own subsidiaries.** Those drugs are in-house inventions, not licensed ones, so map names through `fda_sponsor_link` first. Outside inventors are not in the link file.
- **The panel is unbalanced.** Four sample firms were acquired before 2000 (`firm_header.delisting_date`). Their financials stop with the fiscal year before the acquisition, so a breakthrough in the acquisition year has no dominance score; compare the paper's wording on p. 89. Six firms listed during the 1990s and one was formed by a merger (see `firm_header.notes`).
- **Money is in local currency** (`curcd`: USD, GBP, JPY, CHF, EUR). U.K. share prices are in pence: `prc_unit` = "GBp (pence)" in the financials and `curcd` = "GBp" in the daily file. The euro series before 1999 is a vendor-style synthetic rate.
- **Fiscal years differ.** Nine firms close their books in March and three in September. `fyear` follows the Compustat rule (years ending January–May belong to the previous year). Approvals carry calendar dates, so you must decide how to match an approval to a fiscal year.
- **There is no net income column.** The vendor gives `roa_pct`, so profits = assets × ROA (p. 90).
- **Missing is not zero.** `sale`, `at` or `roa_pct` are missing in the firm-years that cost the paper its 29 events, plus a few others. `xrd` is missing for some small firm-years. `sp_rating` is empty for unrated firms (most small ones), so you need a rule for their credit spread.
- **Sales-force data cover 25 firms and advertising 16, each for only some years.** A firm-year without a row was not audited; it does not mean zero spending.
- **Patents are truncated.** Rows are granted patents (by the end of 2002) dated by application, so 1999–2000 applications are under-counted. `cites_received` counts citations up to 2002, so older patents have had more time to collect them.
- **NDC listings lag approval by 0–4 months.** A December approval may enter the portfolio only the next year. `appl_no` is filled only for products approved since October 1990.
- **Daily prices exist only for trading days −250 to +10 around each breakthrough of a sample firm.** The calendar contains every weekday (holidays are not removed).
  - Some U.S. prices are negative (CRSP's bid–ask midpoint convention): use the absolute value.
  - `divamt` is empty on days without a dividend.
  - `shrout` is in thousands, while `csho` in the financials is in millions.
  - For the 14 events without stock data, prices are missing on the days around the approval.
- **`corporate_events` lists every announcement of the four screened types, all year round.** Only those falling inside an event's NPV window matter.
- **pandas tip:** the assets column is called `at`, which clashes with `DataFrame.at`. Write `fin["at"]`, not `fin.at`.

## 5. How the synthetic data were calibrated

- **Matched to the paper:**
  - The census of 380 breakthroughs and its Table 3 split (255 sample, 37 public without data, 32 private, 31 at firms acquired before 2000, 22 divisions, 3 joint ventures). The division and acquired-firm counts follow Table 3 line by line, with synthetic owners.
  - 66 firms in the seven countries of p. 89, four of them acquired before 2000; 3,891 new products (p. 89).
  - 62 of the 255 breakthroughs licensed or bought, and 4 invented at universities (p. 92).
  - The attrition 255 → 226 → 212 → 195 (p. 88), 117 events in Models 2–3 and 85 events at 16 firms with advertising (Tables 8–9).
  - The type mix within each dominance group is drawn from the shares in Figure 2 (p. 93).
  - Average dollar values of 456 vs. 37.3 ($M) for dominant vs. nondominant firms (Figure 3, p. 94) are built into the event values. Measured NPVs add market noise; these files give about 560 vs. 37.
  - Detailing dollars per rep: the paper reports $116k for dominant and $79k for nondominant firms (p. 97); these files give about $119k vs. $84k. Dollars per call are about $133 in both groups (paper: $132 vs. $129).
  - Correlations of about .8 between advertising and detailing dollars, and between advertising and calls (p. 97). Here they are about .84 across firm-years but about .6 across the 85 events; the paper does not say at which level it computed them.
  - A median of about 1,000 employees among U.S. firms (footnote 2, p. 93).
- **Built-in relationships (direction only):**
  - Breakthrough counts rise with dominance (capped at +2.5 SD) and with incremental launches, and are slightly lower for U.S. firms (Table 5). Every sample firm has at least one breakthrough, as in the paper's sample definition.
  - Event values are linear in dollars, the form of Eq. 7, for firms worth at least $6 billion. They rise with dominance, radical innovation (vs. technological breakthroughs), marketing and technology support, scope, cost of capital, diuretics and the firm's number of breakthroughs that year. They are lower for licensed drugs and, slightly, for U.S. firms. Market breakthroughs get only a small premium.
  - Smaller firms get the same reaction scaled down in proportion to market value. The intercepts are solved to hit Figure 3.
  - The value is spread over days 0, +1 and +2 of the daily returns, on top of market, sector and firm-specific noise.
  - A check run on these files reproduces the paper's signs. In Table 5, dominance and incremental products have incidence-rate ratios above 1, patents about 1, and the U.S. dummy below 1. In Table 8, dominance, radical innovation, product support and both of its parts, scope and cost of capital are positive, and Licensed is negative. Magnitudes differ: dominance is stronger than the paper's in Model 1 and weaker (and not significant) in Model 2.
- **Not matched / simplified:**
  - Firm sizes, valuation multiples, betas, volatilities, rates, credit spreads and tax rates are assumed: the paper reports no descriptive table to calibrate them.
  - Idiosyncratic volatility of the largest firms is kept low, about 0.7% a day. At realistic levels, three days of noise on a $40 billion firm would swamp the value of a single approval.
  - Because the value model is linear and dominance is very skewed, firms just above the median dominance earn little on average; some of their average reactions are negative.
  - The paper does not say why Models 2–3 lose 78 events; here the loss comes from gaps in Verispan coverage.
  - The paper does not say how it built the citation-weighted patent stock. The generator weights each patent by 1 + its citations and lets the stock decay by 15% a year; other choices are equally defensible.
  - The 21 category labels are assumed; the paper names only Diuretics.
  - Figures 1, 2 and 4 are matched only roughly: market breakthroughs average more than technological ones here, unlike Figure 4.
  - The rankings of Tables 6 and 7 (real company names) are not reproduced.
  - There are no long-horizon returns (p. 97).
  - Where Table 3 and p. 88 disagree on the sample flow, the files follow p. 88.

## 6. Exercises

1. **Read first.** Read the Method section up to the measures (pp. 87–90) with Tables 2–4. Then compare Table 3, which reports 226 "used" events plus 29 lacking dominance *or* stock data, with p. 88, which reports 226 complete on dominance, 212 also on stock data and 195 after the confounding screen. Write down the sample flow you think the authors had. Which reading do these files follow?
2. **Build the sample.** From `nda_pipeline_approvals` and `fda_sponsor_link`, rebuild the census of 380 and the Table 3 categories. Then build the 255 → 226 → 212 → 195 flow, and the 117- and 85-event subsamples of Tables 8–9. Where did you have to make a judgement call (approval dates outside 1991–2000, subsidiaries, acquired firms, fiscal-year matching)?
3. **Construct the variables** in Section 3 and reproduce the descriptive evidence: Figures 1–6, the detailing comparisons and advertising correlations on p. 97, and the employee median in footnote 2. Appendix A prints the return as [(P_t + d_t)/P_t − 1] − 1: what should it be? Does "market value on the day before the announcement" mean day −1 for all three days, or the previous day for each day? Use days −250 to −11 to compare the market-adjusted NPV with a market-model NPV, and check days −2 and −1 for leakage.
4. **Estimate the main models and compare signs.**
   - Fit the random-effects Poisson of Table 5 (Eqs. 1–4, pp. 90–91), then the fixed-effects and negative binomial versions (p. 93). The text calls the first control the number of incremental products (pp. 90–91), while Table 5 labels it the number of new products: which did you use? Every firm in this panel has at least one breakthrough by construction: what does this selection do to the dominance ratio?
   - Fit Eq. 7 with firm random effects and standardized coefficients (Table 8, Models 1–3). Compare signs with the paper.
5. **Push further.**
   - Eq. 7 (p. 92) defines Licensed as 1 when the introducing firm *invented* the drug, the opposite of what the name says. Code it both ways and explain how the reading of Table 8's negative coefficient changes.
   - Redo Table 8 with percentage abnormal returns instead of dollars. Which results survive? Appendix A (p. 99) argues for the dollar measure; is dominance then partly built into the dependent variable?
   - Rebuild scope with 14- and 21-year windows (p. 92).
6. **Boxes and arrows.** Draw the paper's two models (Eqs. 2 and 7) and label each box with the column(s) that measure it.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).
