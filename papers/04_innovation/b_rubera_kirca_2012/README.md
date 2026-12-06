# Rubera & Kirca (2012): Firm Innovativeness and Its Performance Outcomes

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Rubera, G., & Kirca, A. H. (2012). Firm innovativeness and its performance outcomes: A meta-analytic review and theoretical integration. *Journal of Marketing, 76*(3), 130–147. https://doi.org/10.1509/jm.10.0494 |
| **Course block** | Innovation (Sessions 7–8) |
| **Paper type** | Meta-analysis |
| **Unit of analysis in the paper** | Effect size: the reliability-corrected, Fisher-z-transformed correlation between one innovativeness measure and one performance measure; 376 effects from 159 independent samples in 153 studies |
| **Raw files here** | 4 CSV files, 2,541 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

- **Data sources:** empirical studies, published or not, that relate a firm-level innovativeness measure to firm performance. The authors found them in four ways: a keyword search of ABI/INFORM restricted to 15 marketing and management journals (listed in footnote 2), an issue-by-issue scan of those journals' abstracts, requests for unpublished work on two academic mailing lists, and the reference lists of earlier reviews (p. 136).
- **Sample frame and period:** no start year is given; the issue-by-issue scan covers studies published before 2010 (p. 136).
- **Sample construction / filters:** a study qualifies if (1) it treats both innovativeness and performance as firm-level (organisational) constructs, (2) it reports a Pearson correlation, or a statistic that Hunter and Schmidt's (1990, p. 272) formulas turn into one (univariate F, t, χ²), and (3) its samples are independent. Studies are dropped if they link innovation to customer outcomes, reuse data from a study already included, or report only multivariate results (p. 136).
- **Coding:** the authors used a coding form and Table 1's definitions (p. 137). The first author coded every study. The second author separately coded 35 randomly drawn studies (about 90% agreement; disagreements were settled by discussion), and an outside investigator later recoded all studies (93% agreement) (p. 136).
- **Final sample:** 159 independent samples from 153 studies (p. 136); 376 innovativeness–performance effects. Of these, 159 involve market position, 140 financial position and 77 firm value, coming from 86, 77 and 36 studies (Table 6, p. 142). Total N is 36,814, 33,544 and 35,368 (Table 2, p. 139).
- **Analysis steps:** correct each r for unreliability, transform it to Fisher z, weight by n − 3, average and back-transform, then compute Rosenthal's fail-safe N (pp. 136–137; Table 2). The meta-analytic correlation matrix of innovativeness, the three outcomes and five controls feeds a path model estimated with a harmonic-mean N of 5,441 (p. 137; Tables 3–4). Q tests and hierarchical linear models (HLM) regress z on dummy-coded moderators, with missing values replaced by series means (pp. 137–138 and footnote 3; Table 6). Robustness checks cover reverse causality (p. 139; Table 5) and omitted variables (p. 141; Table 7).
- **Key measures:** see Section 3 below.

## 2. The raw data in this folder

The three coding sheets are what a meta-analyst holds after the literature search and *before* any screening, conversion or correction. So they still include the 27 candidate studies that the inclusion rules have to remove.

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/studies.csv` | Study sheet of the coding form: synthetic citation, publication type and year, outlet and its field, how the study was found, level of analysis, dataset label | candidate study (153 to keep, 27 to remove) | 180 |
| `data/samples.csv` | Sample sheet: what the coder copies about each sample (n and its unit, country, industry in the study's words, mean employees or a verbal size description, advertising-to-sales ratio, period) | independent sample | 186 |
| `data/effect_sizes.csv` | Effect-size sheet: every bivariate statistic between two constructs of the model, as printed (r, t, F, χ² or a standardized beta), with its n, both measure labels, measure types, reported alphas and the timing of the two measures | printed statistic | 1,707 |
| `data/double_coding.csv` | Intercoder check: the codes two coders gave independently in the 35 double-coded studies, plus the consensus code | one coded field of one sample or one effect | 468 |

```mermaid
flowchart LR
  ST["studies.csv<br/>180 candidate studies"] --> INC["inclusion rules, p. 136<br/>153 studies, 159 samples"]
  ES["effect_sizes.csv<br/>1,707 printed statistics"] --> INC
  INC --> R["r from t, F, chi-square<br/>Hunter and Schmidt"]
  R --> RC["corrected r, Fisher z<br/>weight n - 3"]
  RC --> T2[("Table 2<br/>pooled r, CI, Q, fail-safe N")]
  SA["samples.csv<br/>186 samples"] --> MOD["moderator dummies<br/>Table 1 criteria"]
  ST --> MOD
  INC --> MOD
  RC --> HLM[("Table 6<br/>HLM of z on moderators")]
  MOD --> HLM
  R --> MX["N-weighted r for every<br/>pair of constructs"]
  MX --> PATH[("Tables 3 to 5<br/>matrix and path model")]
  MX --> T7[("Table 7<br/>omitted variables")]
  DC["double_coding.csv<br/>35 studies"] --> AG[("intercoder agreement<br/>p. 136")]
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Analysis sample | Keep studies whose `analysis_level` is firm or business unit. When two studies share a `dataset_label`, keep one (the earlier one, assumed). Drop effect rows whose `stat_type` is a standardized regression coefficient and rows whose outcome is a customer metric. Check: 153 studies and 159 samples; 159 / 140 / 77 innovativeness–performance effects from 86 / 77 / 36 studies | p. 136; Table 6, last two rows (p. 142) |
| Construct of each measure | Classify `var1_label` and `var2_label`. Innovativeness: inputs, outputs or culture; radical or incremental. Market position: sales, market share, sales growth. Financial position: overall profitability, ROA, ROI, ROE, ROS. Firm value: stock returns, Tobin's q, market capitalization, market-to-book. Also the five controls and the six omitted variables | Table 1 (p. 137); Table 2 (p. 139); Figure 1 (p. 132); p. 141 |
| Correlation r | Use `r` as printed. t → t / √(t² + df2). F(1, df2) → √(F / (F + df2)) and χ²(1) → √(χ² / n), both signed by `direction`. Reverse the sign of correlations that involve the four-firm concentration ratio | p. 136 (citing Hunter & Schmidt 1990, p. 272) |
| Reliability-corrected r, Fisher z, weight | r / √(α₁α₂) with `var1_alpha` and `var2_alpha`. You choose the reliability for archival measures, single items and scales with no reported alpha. Then z = atanh(r) and w = n − 3 | pp. 136–137 |
| Pooled effects | Weighted mean of z, back-transformed; SE = 1 / √Σw; 95% CI; Q = Σw(z − z̄)²; Rosenthal's fail-safe N. Compute them for each relationship and for each sub-measure with at least 10 effects | Table 2 (p. 139); Q tests on p. 138 |
| Meta-analytic correlation matrix | For every pair of INN, MP, FP, FV, ADV, PD, AGE, INT and CI: the N-weighted mean of the uncorrected r, its number of effects and its total N. Then the harmonic mean of the cell Ns | p. 137; Table 3 (p. 140) |
| Path coefficients | Regressions on the matrix. MP on INN and the 5 controls; FP on MP, INN and the 5 controls; FV on FP and INN (the revised model adds ADV). Fit χ² uses the harmonic-mean N. For Table 5, repeat after dropping innovativeness–performance rows in which performance was measured first | pp. 137–139; Table 4 (p. 141); Table 5 (p. 142) |
| Moderator dummies | Firm size: `employees_mean` > 500, otherwise `size_note`. Advertising: high vs. low `adv_sales_pct` (the paper gives no cut-off; the data were generated with 2% of sales, and a median split works too; both assumed). High- vs. low-tech: `industry_description` checked against Table 1's lists. Western: `country`. Manufacturing vs. services: `sector_reported`. Inputs, outputs or culture and radical vs. incremental: `var1_label`. Objective vs. subjective: `var1_source` and `var2_source`. Outlet: `outlet_field`. Year: `pub_year`. Cases you cannot classify get the series mean | Table 1 (p. 137); pp. 137–138 and footnote 3; Table 6 (p. 142) |
| Moderator models | HLM of z on the dummies, with a random intercept for each study, estimated by ML. The overall model adds outcome dummies (15 regressors); the MP and FP models have 13; the FV model has 11 (no Western dummy and no objective-performance dummy) | Equations 1–4 (pp. 137–138); Table 6 (p. 142) |
| Omitted-variable check | Add customer orientation, competitor orientation, interfunctional coordination, learning orientation, environmental uncertainty and competitive intensity to the matrix. Compute the partial correlation of INN with each outcome, then regress each outcome on the omitted variables | p. 141; Table 7 (p. 143) |
| Intercoder reliability | Share of `double_coding.csv` rows where `coder_1` equals `coder_2`, overall and by `field` | p. 136 |

## 4. Raw-data quirks you will have to handle

- **Five statistic formats.** 1,583 rows are correlations, 63 are t, 24 are F, 19 are χ² and 18 are standardized betas. F and χ² carry no sign, so take it from `direction`. t and F rows give the error df (`stat_df2`); χ² needs `n`. Betas cannot be converted under the paper's rule 2. Drop them: six candidate studies report nothing else.
- **A reverse-keyed measure.** Some studies measure competitive intensity inversely, through the four-firm concentration ratio. Flip the sign of its correlations before pooling (this coding is assumed; the paper does not discuss measure direction).
- **Several effects per sample.** A sample that uses two innovativeness measures or two performance measures contributes one row per pair. That is why 159 market-position effects come from 86 studies. The paper counts such rows as separate effects (Tables 2, 3 and 6), and the HLM's study random effect absorbs the dependence.
- **Missing reliabilities.** `var1_alpha` and `var2_alpha` are empty for archival measures and single survey items, which have no alpha. They are also empty for roughly one multi-item scale in nine, because the study does not print the alpha. The paper does not say how it handled any of these cases.
- **Labels, not codes.** Measures carry the study's own wording, and you must classify them with Table 1. Examples: "market turbulence" counts as environmental uncertainty (assumed); "ROA relative to competitors" counts as ROA; "exploratory innovation" counts as a radical output (assumed: Table 1 lists it as radical but does not say whether it is an output or culture). Some performance measures fit no Table 2 sub-row (earnings per share, price–earnings ratio, revenue per employee, …). They count only in the relationship totals.
- **Moderators must be derived.** `employees_mean` is missing for about half the samples; some of these have a verbal `size_note` and the rest have nothing. `adv_sales_pct` is missing for about 60% of samples. Industries appear in the study's words, which do not match Table 1's list literally (e.g. telecommunications equipment makers vs. communication equipment). Cross-industry samples and unlisted industries cannot be classified, and "multiple countries" is neither Western nor non-Western. Cases you cannot classify become missing and get the series mean (footnote 3, p. 138).
- **Judgement call on countries.** The paper gives no list of Western countries. When generating the data, East Asian countries (including Japan), India, South-East Asia, Turkey and Brazil were treated as non-Western (assumed).
- **Out-of-scope candidates.** The files contain 10 product- or project-level studies (`analysis_level`) and 6 firm-level studies whose only outcome is a customer metric (satisfaction, loyalty, retention). They also contain 6 studies that report only betas and 5 studies that reuse a dataset an earlier study already analysed (same `dataset_label`).
- **Levels and units.** 24 studies measure at the business-unit level; they were treated as organisational level (assumed). 16 panel samples report `n` in firm-years, which inflates their weight. The paper's N totals were reproduced using `n` as printed (assumed).
- **`n` varies within a sample.** Because of missing data, a statistic's `n` can be smaller than the sample's `n_reported` (about 4% of rows). Weight by the statistic's own `n`.
- **Timing.** `measurement_order` says whether var1 was measured before var2, at the same time, or after it. Whenever innovativeness is involved, it is var1. Rows where performance was measured first are the raw material for the reverse-causality check (p. 139; Table 5).
- **Not every sample reports a full matrix.** Some samples report correlations among the outcomes and controls; others report only the innovativeness–performance pairs. Each cell of the meta-analytic matrix therefore rests on a different subset of samples (the k and N of each cell in Table 3).
- **Extreme correlations.** A few small samples report |r| above .6. The paper does not mention trimming, so check how much these samples matter.

## 5. How the synthetic data were calibrated

- **Matched to the paper:**
  - Counts: 153 studies and 159 samples (p. 136); 376 effects (159 / 140 / 77) from 86 / 77 / 36 studies (Table 6); total N per relationship matches exactly; N per sub-measure is within 2% (Table 2).
  - Search design: 35 double-coded studies with roughly 90% raw agreement (p. 136); 15 searched journals split into 8 marketing, 6 management and 1 international business journal, as in footnote 2 (relabelled Journal_01 to Journal_15).
  - Pooled reliability-corrected correlations for market position (.176) and financial position (.146), and the ranking of the sub-measures within each relationship (Table 2).
  - Every cell of the meta-analytic matrix (Table 3): the N-weighted r to within about .01, the number of effects approximately, and the total N only roughly. The path models in Tables 4 and 5 therefore come out with the paper's signs and similar sizes.
  - The omitted-variable correlations in Table 7, except those with competitive intensity (see below).
- **Built-in relationships (direction only):**
  - The Table 6 moderator effects (H2–H8, plus the measurement, outlet and year controls) enter the data-generating process for the corrected z. Estimated with the paper's HLM on correctly built variables, all 29 hypothesised coefficients have the paper's sign. Five of the 23 control coefficients, all close to zero in the paper, come out with the opposite sign.
  - Innovativeness–market position and innovativeness–firm value correlations are larger when performance was measured before innovativeness, so dropping those rows lowers both paths, as in Table 5.
  - Each correlation also includes a study effect shared across that study's outcomes, attenuation by the measures' reliabilities, and sampling error that depends on n.
- **Not matched / simplified:**
  - Firm value: Table 2 prints a mean of .162 with a 95% CI of .166 to .187, and its sub-rows average about .18. The data target .170, a compromise.
  - The paper's sub-rows do not average to its totals. The sub-measure targets were shifted together so that each relationship total comes out right.
  - Heterogeneity: Q is close to the paper's for market position, somewhat larger for financial position and about 1.7 times larger for firm value. Table 6's large firm-value coefficients cannot coexist with the paper's small firm-value Q.
  - The fail-safe Ns were not targeted: the paper's values cannot be reproduced from its own k and r with Rosenthal's formula.
  - The moderators are much more correlated with each other than the paper's reported maximum of .16 (p. 138). For example, culture measures are always survey scales, and firm-value effects come from archival data.
  - Table 7 prints competitive-intensity correlations that differ from Table 3's. The data follow Table 3, so the partial innovativeness–market position correlation is about .15 instead of .12. Table 7 does not print the k of each cell; those k's are assumed.
  - The N-weighted uncorrected innovativeness–market position correlation is about .15, against .14 in Table 3.
  - The advertising effect on the innovativeness–financial position link is .10 in the data-generating process, larger than the paper's .04, so that its sign survives sampling noise.
  - The authors' reverse-causality regression (innovativeness on lagged outcomes and firm size, p. 139) cannot be rebuilt, because firm size is a sample descriptor here rather than a correlated variable.
  - Everything else the paper does not report is assumed: publication years, outlets, countries, industries, firm sizes, advertising levels, alphas, the mix of statistic formats, missing-data rates, which samples report full matrices, the timing of measures and the coders' disagreements.

## 6. Exercises

1. **Read first.** Read *Database Development* and *Data Analysis* (pp. 136–137), Table 1 (p. 137), Figure 2 (p. 133) and the HLM paragraph with footnote 3 (pp. 137–138). Write down three things: the inclusion rules and the three reasons for exclusion; which statistics can become an r and what each one needs besides its value; and which Table 1 criterion defines each moderator. Then find the column(s) each item needs in [DATA_DICTIONARY.md](DATA_DICTIONARY.md). List what the paper leaves unsaid, such as the reliability of archival measures, the cut-off for "high" advertising, the treatment of firm-years and the list of Western countries.
2. **Build the sample.** Apply the rules to the three coding sheets until you reach 153 studies and 159 samples (p. 136), and 159 / 140 / 77 innovativeness–performance effects from 86 / 77 / 36 studies (Table 6, p. 142). Which rule removes the most candidates? Why do 159 market-position effects come from only 86 studies? What does that imply for the "independent samples" rule, and for the note to Table 3 (p. 140), which calls its counts samples?
3. **Construct the variables** in Section 3 and reproduce Table 2 (p. 139): convert, correct, pool. Then audit the table. (a) Show that the SE column equals 1 / √Σ(n − 3). (b) The firm-value row's confidence interval (.166 to .187) does not contain its own mean (.162). Judging from the sub-rows, which printed number is more likely wrong? (c) All three market-position sub-rows lie below the .176 total. What would the remaining four effects have to look like? (d) Try to reproduce the fail-safe Ns (2,560; 1,766; 1,220) with Rosenthal's formula. (e) Compute Q and compare it with p. 138, looking closely at the degrees of freedom printed there.
4. **Estimate the main models** and compare signs. (a) Build the matrix (Table 3, p. 140) and estimate the path model of Figure 1 (p. 132) by regressions on the correlation matrix. Compare with Table 4 (p. 141), including the change in χ² when ADV → FV is added. What harmonic mean of cell Ns do you get, and what do Table 3's own Ns give, compared with the 5,441 on p. 137? (b) Estimate the HLMs of Table 6 (Equations 1–4) with series-mean imputation and a random study intercept, and compare the signs for H2–H8 (results on pp. 139–141). (c) Check the multicollinearity claims on p. 138 (largest moderator correlation .16, largest VIF 1.95) on your own dummies. Which pairs are related by construction, and why does the firm-value model lose two moderators?
5. **Push further** (pick two). (a) *Reverse causality* (p. 139; Table 5): compare mean correlations when performance was measured first and when it was not, then re-estimate the path model without the reverse-timed rows. What extra data would you need to rebuild the authors' regression of innovativeness on lagged performance and firm size? (b) *Omitted variables* (p. 141; Table 7, p. 143): compute the partial correlations. Table 7's competitive-intensity correlations differ from Table 3's: what changes if you use one or the other? The F tests have (6, 152), (5, 134) and (4, 72) degrees of freedom. Which N do they use, and is it the right one? (c) *Sensitivity*: try random-effects weights instead of n − 3, drop or winsorize the few |r| > .6, set archival reliabilities to .90 instead of 1, and convert firm-years to firms. Which conclusions survive? (d) *Coding reliability*: compute percent agreement and Cohen's κ by field from `double_coding.csv`. Which fields are least reliable, and how would you redesign the coding form?
6. **Boxes and arrows.** Draw Figure 1 (p. 132) with the moderators of Figure 2 (p. 133) and hypotheses H2–H8. Label each construct with the `var1_label` / `var2_label` values that measure it, and each moderator with the column it is derived from (in `samples.csv`, `studies.csv` or `effect_sizes.csv`). Mark the arrows these files cannot test and explain why (see the note on H5c, p. 141).

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).
