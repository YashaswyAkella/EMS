# Rutz & Watson (2019): Endogeneity and Marketing Strategy Research

> ⚠️ **Synthetic teaching data.** These files show the *structure* of the raw data one would need to apply the paper's ideas; the paper itself analyses no firm data. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Rutz, O. J., & Watson, G. F., IV (2019). Endogeneity and marketing strategy research: An overview. *Journal of the Academy of Marketing Science, 47*(3), 479–498. https://doi.org/10.1007/s11747-019-00630-4 |
| **Course block** | Exploring the Field of Marketing Strategy (Sessions 1–2) |
| **Paper type** | Conceptual (operationalisation dataset) |
| **Unit of analysis in the paper** | None: a methods review. Its one figure counts journal articles by journal and year. Here: firm-fiscal year (panel), firm (loyalty-programme decision), geo-week (experiment), Web of Science record (Fig. 1) |
| **Raw files here** | 15 CSV files, 116,461 rows in total: 13 raw files plus 2 answer keys (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

**This is an operationalisation dataset, not a reconstruction.** The paper reviews methods and analyses no firm data; the only numbers it reports are the article counts in Fig. 1. We therefore built:

- the raw search export behind Fig. 1;
- a firm-year panel for the paper's own running example (does online advertising raise sales?), generated from a **known** data-generating process (DGP);
- a loyalty-programme launch decision with self-selection;
- a geo field experiment.

Every source of endogeneity in the paper's Table 1 and every remedy in its Tables 2–3 has a file and a column you can try it on. The true parameters are in `true_parameters.csv`, so you can grade each estimator against the truth.

## 1. What the methodology section says about the data

Paraphrased, with pointers so you have to open the paper:

- **The only data in the paper (Fig. 1, p. 480):**
  - *Source and search.* Web of Science, articles in six journals (*Marketing Science*, *JMR*, *JM*, *JCR*, *Journal of Retailing*, *JAMS*), 1997–2017.
  - *Terms.* Seven keywords: endogeneity, instrumental variable, latent instrumental variable, control function, structural model, field experiment and copula. Articles that use "structural equation model" are excluded.
  - *Panels.* Panel a stacks the counts by journal. Panel b sets them against all articles in the journals, on a log scale.
  - *Claim.* The abstract and p. 479 say mentions rose five-fold but remain a small share of all research. The text says "top four journals"; the figure has six.
- **The running example (pp. 482–484):** a hypothetical researcher relates a firm's sales (y) to its online advertising (x). Table 1 (p. 482) lists three sources of endogeneity:
  - *Omitted variables (Eqs. 1.1–1.3, p. 483).* The paper's z is competitor pricing. It also mentions price endogeneity, and targeting algorithms that select "better" consumers.
  - *Simultaneity (Eqs. 2.1–2.2, pp. 483–484).* Ads raise sales, sales raise resources, and resources raise ads. Online budgets can change almost instantly. Autocorrelation can also create bias.
  - *Measurement error (Eqs. 3.1–3.3, p. 484).* Ad spend is not observed across all channels. Error in x attenuates the estimate towards zero.
- **Six remedies (Table 2, pp. 485–486; Table 3, p. 494):**
  - *Instrumental variables (Eqs. 4.1–4.5, pp. 487–488).*
    - The example instrument is ad costs in a similar but different market: the Seattle versus Portland hotel keywords.
    - Binary endogenous regressors are fine; the example is loyalty-programme membership and share of wallet.
    - Lagged values are valid only if shocks do not persist.
    - Tests: Hausman (Eq. 4.3), the Hahn–Hausman reverse regression (Eqs. 4.4–4.5), the Sanderson–Windmeijer F, and Sargan/Hansen when over-identified.
  - *Control function (Eqs. 5.1–5.4, pp. 488–489).* Equivalent to 2SLS in linear models. Suited to dependent variables that are not continuous (binary, multinomial, truncated); the paper's examples are launching a loyalty programme, the choice of ad channel and non-negative ad spend. Bootstrap the standard errors.
  - *Latent instrumental variables (Eqs. 6.1–6.2, p. 489).* Need a non-normal regressor and a normal error.
  - *Gaussian copula (Eqs. 7.1–7.3, pp. 489–490).* Add Φ⁻¹(H(x)) to the regression; its coefficient tests endogeneity. Needs a non-normal regressor and assumes a constant correlation. Bootstrap the standard errors.
  - *Field experiments (Eqs. 8.1–8.6, pp. 490–492).*
    - Analysed as a one-way ANOVA.
    - Competitors may respond to the treatment, and platforms target ads, so even experiments are not clean.
    - Footnote 13 suggests propensity-score matching for a firm's decision to start a loyalty programme and cites Heckman (1979).
  - *Structural models (Eqs. 9.1–9.4, pp. 492–493).* Strong behavioural assumptions, for example that firms optimise.
- **Guidelines (pp. 493–495):**
  - G1: rely on theory.
  - G2: when in doubt, gather more data, including controls and panel fixed effects.
  - G3: latent instruments or the copula are often the most feasible.
  - G4: balance rigour and relevance.
- **Final sample:** not applicable. Everything below the Fig. 1 files is our own design (Section 5).

## 2. The raw data in this folder

| File | Mimics | One row is | Rows | Paper hook |
|---|---|---|---|---|
| `data/wos_query_hits.csv` | Web of Science exports, one query per term | query term × record | 1,397 | Fig. 1 |
| `data/wos_journal_totals.csv` | WoS counts by journal and year | journal-year | 126 | Fig. 1b |
| `data/firms.csv` | Compustat company header, plus two columns coded by the researcher (`vertical`, `home_market_id`) | firm | 560 | running example |
| `data/financials_annual.csv` | Compustat Fundamentals Annual | firm-fiscal year | 6,405 | y, x (reported ad spend), size, margin |
| `data/competitor_price_index.csv` | price-tracking vendor | market × category × quarter | 6,929 | omitted z (Eq. 1.1) |
| `data/ad_tracker_quarterly.csv` | ad-intelligence tracker | brand × quarter × channel | 84,208 | x measured with error (Eq. 3.2) |
| `data/markets.csv` | researcher's market list | market | 24 | Seattle/Portland logic (p. 487) |
| `data/keyword_cpc_quarterly.csv` | search platform cost report | market × category × quarter | 6,912 | ad-cost instruments (Eq. 4.2) |
| `data/auction_policy_changes.csv` | platform announcements | market | 24 | a weak but valid instrument |
| `data/platform_vendors.csv` | vendor press releases | vendor | 8 | exclusion restriction for the loyalty programme |
| `data/vendor_client_history.csv` | technology-usage database | firm × vendor spell | 606 | 〃 |
| `data/loyalty_announcements.csv` | press releases and trade press | news item | 278 | self-selection (p. 487, fn. 13) |
| `data/geo_experiment.csv` | a partner retailer's geo test | geo-week | 2,520 | field experiment (Eqs. 8.1–8.6) |
| `data/true_parameters.csv` | **answer key** | DGP parameter | 59 | the truth |
| `data/answer_key_firm_year.csv` | **answer key** | firm-fiscal year | 6,405 | latent q, g, shocks, counterfactual sales |

```mermaid
flowchart LR
  W[wos_query_hits + wos_journal_totals] --> F1[(Fig. 1: counts and shares)]
  FIN[financials_annual] --> Y[log sales y]
  FIN --> X[log reported ad spend x]
  TRK[ad_tracker_quarterly] --> XT[log tracked ad spend]
  CPX[competitor_price_index] --> Z[log competitor price z]
  CPC[keyword_cpc_quarterly + markets] --> IV[own / adjacent / distant CPC]
  POL[auction_policy_changes] --> IV
  X --> LAG[lagged x]
  ANN[loyalty_announcements] --> LP[loyalty programme on]
  VEN[platform_vendors + vendor_client_history] --> MOD[module available in 2014]
  Y --> M1[(OLS, FE, FE-2SLS, control function, copula)]
  X --> M1
  XT --> M1
  Z --> M1
  IV --> M1
  LAG --> M1
  LP --> M1
  LP --> M2[(DiD, PSM, IV, Heckman two-step)]
  MOD --> M2
  Y --> M2
  EXP[geo_experiment] --> M3[(ANOVA, Eqs. 8.1-8.6)]
  T[true_parameters + answer_key] -.grade.-> M1
  T -.grade.-> M2
  T -.grade.-> M3
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Endogeneity articles per journal-year | Take the union of the seven term queries in `wos_query_hits`. Drop every `ut` that also appears under "structural equation model" (a Boolean NOT). Keep the document types `Article`, `Review` and `Article; Proceedings Paper`, de-duplicate on `ut`, and count by journal and year | Fig. 1a, p. 480 |
| Share of all articles | The counts above divided by `n_article + n_review` in `wos_journal_totals` | Fig. 1b |
| y: firm performance | `log(sale)` | Eqs. 1.1, 3.1, 4.1 |
| x: online ad spend | `log(xad)`, as reported. Alternative: sum `est_spend_usd_k` over the firm's brands, channels and the four quarters of the year, then take logs | Eqs. 1.1, 3.2 |
| z: competitor pricing | Chain-link the cells re-based in 2014 using the two 2014Q1 rows. Average the log index over the year for the firm's `home_market_id` × `vertical` | Eq. 1.1, p. 483 |
| Firm and year fixed effects | Two-way within transformation on the unbalanced panel | Guideline 2, p. 495 |
| Candidate instruments | Annual mean of log `avg_cpc_usd` in the firm's own, adjacent and distant market (same vertical), from `markets.csv`. Policy exposure is the share of the year's quarters after `effective_date`. Lagged `log(xad)` is the last candidate | Eq. 4.2, p. 487 |
| First-stage residual τ̂ | Residual of x on the instrument(s) and controls (within-transformed). Add it to the sales equation: the control function, and the Hausman test of its coefficient | Eqs. 4.3, 5.2–5.4 |
| Copula term x\* | Φ⁻¹ of the empirical CDF of x. Compute it once from raw `log(xad)`, once from `log(xad)` demeaned by firm and year. Then add the term to the firm + year FE regression as one more regressor | Eqs. 7.2–7.3 |
| Loyalty programme on (LP) | Firm has a `launch` item in `loyalty_announcements` (all in 2014). LP = 1 from fiscal 2015 | p. 487; fn. 13 |
| Exclusion restriction | Vendor active in mid-2014 (`vendor_client_history`), and its `loyalty_module_release_date` falls on or before 2014-06-30 | pp. 487–488 |
| Selection controls | Log sales in 2013 (size) and log sales growth 2011–2013, from `financials_annual` | fn. 13 |
| Change in log sales (loyalty programme) | The 546 firms listed in fiscal 2014: mean `log(sale)` over 2015–2019 minus the mean over 2008–2014, over the years in which the firm is listed | our definition |
| Inverse Mills ratio | From a probit of launch on module, size and pre-growth. φ/Φ for launchers and −φ/(1−Φ) for the rest | Heckman (1979), cited in fn. 13 |
| Treatment effects in the experiment | By geo, mean log sales in the test weeks minus the pre weeks. Compare arms; blocks are optional | Eqs. 8.1–8.6 |
| "Structural" elasticity | Dorfman–Steiner: if firms optimise, β = (xad/sale) ÷ gross margin, where margin = (sale − cogs)/sale | pp. 492–493 |

## 4. Raw-data quirks you will have to handle

- **Web of Science.**
  - There is one row per query hit, so a record found by three terms appears three times.
  - The "structural equation model" query is an exclusion list. 235 of its 466 records were also found by a search term, mostly "structural model". A Boolean NOT drops them even when they also mention endogeneity. Is that what the authors intended?
  - 48 records are editorials, corrections or book reviews. The paper does not say which document types it kept, so whether to count "Review" is your call.
- **January fiscal year-ends.** 126 firms (22%) end their fiscal year in January. Compustat assigns them to the previous `fyear`. The tracker reports calendar quarters, so its year is off by one month for these firms.
- **Unbalanced panel.** 80 firms list after 2008 and 56 delist before 2019, 14 of them before 2014. The tracker starts up to two years before listing, so 122 tracker firm-years have no financials.
- **Advertising not always reported.** `xad` is missing for 727 firm-years (11%), more often for small firms: missing, not zero. `emp` is missing for 252 firm-years.
- **The tracker is not the firm.**
  - Rows are brands: 79 firms have two `advertiser_id`s. `parent_gvkey` already links each brand to its firm; with a real tracker you would have to build that link.
  - Coverage is partial. Tracked spend is a median 75% of reported spend, and the log ratio has an SD of .34.
  - Social ads are tracked only from 2010Q1, which creates a jump in tracked spend.
  - Units are USD thousands, while `xad` is in USD millions.
- **Competitor price index.**
  - It equals 100 in 2008Q1 within each market × category cell, so levels cannot be compared across cells (fixed effects take care of this).
  - 17 of 144 cells were re-based to 2014Q1 = 100. They carry two 2014Q1 rows, one on each base, which you need to chain-link.
- **CPC data.**
  - 102 market-quarters are blank ("insufficient volume"): average the available quarters.
  - CPC rises every fourth quarter and trends upward nationally. Year effects absorb the trend.
- **Policy changes.** They take effect on the first day of a quarter in 2013–2016, so exposure is fractional in the year of the change. The announcement precedes the effective date.
- **Loyalty news.** There are 212 launch items for 201 firms: 11 launches are reported twice, by two sources a few days apart. There are 66 pre-announcements, and 6 firms pre-announced but never launched.
- **Vendor history.** 46 firms switched vendor in 2016–2018. Their current vendor is not the one that mattered for the 2014 decision.
- **Experiment.**
  - Delivered spend differs from planned spend (platform pacing).
  - The competitor index is missing for 246 geo-weeks.
  - Geos were randomised within blocks of three similar-sized geos.
  - The partner retailer is not one of the panel firms.
- **Answer keys.** `true_parameters.csv` and `answer_key_firm_year.csv` are the simulation's truth. A real researcher never sees q, g or the shocks: use them only to grade.

## 5. How the synthetic data were calibrated

**Matched to the paper (what it states):**
- *Fig. 1 design.* Six journals, 1997–2017, the seven search terms and the NOT clause (p. 480).
- *The five-fold rise.* Rebuilt as in Section 3, the 2015–17 average is 5.1 times the 1997–99 average (2017 vs 1997: 5.6). In these files the share of all articles rises from 3.3% to 8.6%: still small. We matched the five-fold claim, not the curves of the figure. Read off Fig. 1, the total peaks near 410 articles in 2011 and falls to about 305 in 2017, the share goes from about 2% to 13%, and *Marketing Science* supplies almost half of the endogeneity articles.
- *The ingredients.* The running example's variables (sales, online ad spend, competitor pricing), each mechanism of Table 1, the instrument logic of p. 487, the loyalty-programme selection story (p. 487, fn. 13) and the competitor-response problem in field experiments (pp. 491–492).

**The known DGP (all assumed; values in `true_parameters.csv`):**
- *Sales.* log S<sub>it</sub> = α<sub>i</sub> + τ<sub>t</sub> + **β** log X<sub>it</sub> + γ cp<sub>it</sub> + δ LP<sub>it</sub> + ε<sub>it</sub>, with **β = .10**, γ = .40 and δ = .05.
  - α<sub>i</sub> includes .35 × unobserved quality q<sub>i</sub>.
  - ε = d (market × category demand, AR(1)) + e (firm demand, AR(1), ρ = .5) + g<sub>i</sub> × 1[t ≥ 2015].
- *Ad spend.* log X<sub>it</sub> = κ<sub>i</sub> + κ<sub>t</sub> + h(ξ<sub>it</sub>), where h is convex (slope .06 below zero, .42 above).
  - The budget index ξ loads −.55 on own-market ad costs, +.25 on competitor prices, +.25 on same-year sales news (γcp + δLP + ε) and +.15 on last year's news. It also has an exogenous AR(1) shock.
  - Ad spend therefore responds to demand shocks (simultaneity), to last year's sales (feedback) and to quality through κ<sub>i</sub>.
  - κ<sub>i</sub> makes ad/sales ≈ 1.3 × β × gross margin: a Dorfman–Steiner rule with over-optimistic managers.
- *Ad costs.* Own-market log CPC = census-region shock + adjacent-pair shock + market noise + **1.0 × d** + .07 after the policy change. The own market's CPC is invalid; the adjacent market is strong and valid; the distant market (region shock only) and the policy change are weak but valid; lagged spend is invalid.
- *Tracker.* Coverage is .85 / .65 / .45 for search / display / social. Log errors are .30 per firm-year, .20 per channel-year and .20 per brand-quarter.
- *Loyalty programme.* The probit index is −.95 + 1.1 × module + .3 × size + .25 × pre-growth + .3q + v, with corr(v, g) = .6. 37% of firms alive in 2014 launch. The true average effect on adopters, including the ad-budget response, is **.054**.
- *Experiment.* Weekly log sales = geo + week + .10 × log(delivered/baseline spend) − .08 × log(competitor index/100) + noise. Competitors raise their ads by 80% from test week 3 in 5% / 30% / 50% of control / +50% / +100% geos. The true effects without a response are .041 and .069.

**Reproduced by the estimators (this seed):**

| Estimator | Estimate (SE) | What it shows |
|---|---|---|
| Pooled OLS, year dummies | .87 | between-firm size and quality |
| … + log assets, cp, LP | .25 | controls help but cannot finish the job |
| Firm + year FE, no cp | .21 | omitted competitor prices |
| Firm + year FE, with cp | .18 (.007) | simultaneity remains (Guideline 2 is not enough) |
| FE, tracked spend instead of `xad` | .054 | attenuation (Eq. 3.3), far worse within firms |
| FE-2SLS, adjacent-market CPC | **.097** (.025), F = 252 | valid and strong |
| Control function, adjacent CPC | .097 = 2SLS; Hausman t = 3.8 | Eqs. 4.3, 5.4 |
| FE-2SLS, adjacent CPC, tracked spend | .103 | IV also cures classical measurement error |
| FE-2SLS, own-market CPC | −.011, F = 442 | strong but invalid: "ads do not work" |
| FE-2SLS, distant-market CPC | .14 (.18), F = 4.6 | weak |
| FE-2SLS, policy change | .01 (.18), F = 6.1 | weak but valid |
| FE-2SLS, lagged `xad` | .18 (.03), F = 81 | strong but invalid (persistent shocks) |
| Sargan: adjacent + distant / + own / + lag | p = .71 / < .001 / .006 | |
| Copula term from raw `log(xad)` | .22 | pooled x is almost normal (skew .03) |
| Copula term from x demeaned by firm and year | **.072** (bootstrap .028); copula t = 3.7 | demeaned x is skewed (.93) |
| Dorfman–Steiner implied β | mean .14, median .13 | firms do not optimise (optimism 1.3) |

All rows with firm effects control for LP and, except the "no cp" row, for cp; none controls for log assets. In the IV and control-function rows, the standard errors, first-stage F and Hausman t are clustered by market × category (125 cells), the level at which ad costs and the demand shock d vary. In the FE and copula rows they are clustered or bootstrapped by firm. Sargan is the classical statistic; a Hansen J clustered by cell gives p = .81 / < .001 / .09.

For the loyalty programme:

| Estimator | Estimate | Truth .054 (direct effect .05) |
|---|---|---|
| Adopters vs non-adopters, 2017 log sales | .99 | size and quality |
| Change in log sales, OLS with size and pre-growth | .111 | selection on the future shift g |
| Panel DiD, firm + year FE | .107 | pre-trends are not flat: launchers grew faster in 2011–13 (−.05 to .00 relative to 2014, joint p < .001). Year × pre-growth controls flatten them (joint p = .22), and the estimate is still .107 |
| Propensity-score matching (1-NN with replacement; probit on size and pre-growth) | .128 | matches on observables only |
| 2SLS with vendor module, same controls | .062 | first stage .34 |
| Heckman two-step treatment model | **.054** (.030) | λ t = 2.1 |

For the experiment:

| Arm | Difference-in-differences | With the competitor index as a control | Truth without a response |
|---|---|---|---|
| +50% | .035 | .045 | .041 |
| +100% | .056 | .070 | .069 |

- *Sampling variability.* Across 80 seeds of the same DGP:
  - FE averaged .184 (SD .008) and the adjacent-market IV .099 (SD .022);
  - the copula from demeaned x averaged .076 (SD .026), so it slightly over-corrects in this DGP;
  - the raw-marginal copula averaged .172 (SD .039);
  - the Heckman estimate averaged .047 (SD .024), the module IV .045 (SD .027) and DiD .107 (SD .009).

  The seed (20270177) was chosen among those 80 as one whose estimates are all close to these averages, not the one where the copula looks best.
- *Assumed:*
  - Fig. 1: journal sizes, journal shares of endogeneity articles, the search field (topic), term frequencies, and the number of SEM and non-article records.
  - The panel: the firm universe (560 listed online retailers, 6 categories, 24 markets), the 2008–2019 window and every parameter of the DGP.
  - Data artefacts: vendors, policy dates, tracker coverage, re-basing and missing-data rates.
  - The experiment entirely.

## 6. Exercises

1. **Read first, then rebuild Fig. 1.** Read pp. 479–481 and the note to Fig. 1. Apply the Boolean search to `wos_query_hits`, pick your document types and plot both panels. Is the rise five-fold? Repeat with only the "top four" journals of p. 479 (the paper does not name them: say which four you chose, and why). Then keep the SEM records that also mention endogeneity and repeat. How sensitive is the headline to these choices?
2. **Diagnose before you treat (Table 1, pp. 482–484; Guideline 1).** For "does online advertising raise sales?", draw a causal diagram. Include x, y, q, competitor prices, demand shocks and last year's sales, and label each node with the column that measures it (if any). Predict the sign of each bias. Then estimate pooled OLS, add size (log assets), replace size with firm and year effects, and add competitor prices (Guideline 2). Which step removes which bias, and why does FE stop at .18 when the truth is .10? What happens if you keep log assets in the FE model (.08), and why are they a bad control here?
3. **Measurement error (Eqs. 3.1–3.3).** Build annual tracked spend: brands to firms, channels and quarters to years, January year-ends, and the 2010 social break. Compare FE with tracked and with reported spend. Why is attenuation severe within firms but mild in the pooled regression? Show that the adjacent-market instrument repairs it.
4. **Instruments, good and bad (pp. 487–488; Table 3).** Estimate FE-2SLS with own-market, adjacent-market and distant-market CPC, the policy change and lagged spend. For each, report the first-stage F, the Hausman test (Eq. 4.3) and, where over-identified, Sargan. Which are weak, which are invalid, and which of those verdicts could you reach *without* `true_parameters.csv`? Estimate the control function (Eqs. 5.1–5.4), check that it equals 2SLS, and bootstrap its standard error twice: resampling firms, then resampling market × category cells (about .017 against .025). Which is right, and why?
5. **Instrument-free and theory-driven fixes (pp. 489–493; Guideline 3).** Add the copula term (Eq. 7.3) computed from raw log ad spend and from log ad spend demeaned by firm and year. Check the non-normality condition, bootstrap, and explain the difference. Then take the structural route: assume firms set ad/sales optimally (Dorfman–Steiner) and back out β from `xad`, `sale` and `cogs`. Which assumption fails here, and how would you have found out? (Optional: latent instruments, Eqs. 6.1–6.2, p. 489, for example with the REndo package in R. The basic model has one regressor and no controls, so first partial firm effects, year effects, cp and LP out of log sales and log ad spend. Two latent groups then give about .16, if you try many starting values and keep the run with the highest likelihood; a single run often stops at a much worse solution. In these synthetic data LIV removes only a small part of the bias. What separates the two groups, and are they unrelated to the demand shocks in `answer_key_firm_year.csv`?)
6. **Self-selection and experiments (p. 487, fn. 13, pp. 490–492; Guideline 4).**
   - (a) Estimate the loyalty-programme effect five ways: levels, DiD with an event study, PSM, 2SLS with the vendor module, and a Heckman two-step. Are the pre-trends flat? Add year × pre-growth controls: why do flat pre-trends still not rescue DiD? Defend the exclusion restriction.
   - (b) Run the one-way ANOVA of Eqs. 8.1–8.6 on test-week log sales, then use the pre-weeks. Compare the arms with the true effects. Adding the competitor index moves the estimate towards .041/.069. Is that the effect management should plan with?

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy`, `pandas` and a copy of the whole repository, because it imports `common/msdata.py`. It overwrites `data/` and `DATA_DICTIONARY.md`.
