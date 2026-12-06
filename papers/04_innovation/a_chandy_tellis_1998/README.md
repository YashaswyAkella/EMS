# Chandy & Tellis (1998): Organizing for Radical Product Innovation

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Chandy, R. K., & Tellis, G. J. (1998). Organizing for radical product innovation: The overlooked role of willingness to cannibalize. *Journal of Marketing Research, 35*(4), 474–487. https://doi.org/10.1177/002224379803500406 |
| **Course block** | Innovation (Sessions 7–8) |
| **Paper type** | Survey (mail survey, one key informant per strategic business unit) |
| **Unit of analysis in the paper** | Strategic business unit (SBU); 192 SBUs, 130 of them incumbents |
| **Raw files here** | 2 CSV files, 704 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

Page numbers below are the journal's printed page numbers (pp. 474–487).

## 1. What the methodology section says about the data

Paraphrase only, with page and table pointers so readers have to open the paper:

- **Data sources:** a mail questionnaire answered by one senior manager responsible for innovation in each SBU; most informants were directors or vice presidents (Method, *Sample*, p. 479). The items were developed from the literature and from face-to-face interviews with 24 managers in 14 high-tech firms, then purified with alpha, exploratory and confirmatory factor analysis (*Measures*, p. 480). All variables are measured at the SBU level; size is also measured for the whole company (p. 480 and footnote 1). The items are listed in the Appendix (pp. 485–486).
- **Sample frame and period:** SBUs in three competitive, turbulent high-tech industries (computer hardware, photonics, telecommunications), chosen to hold the industry environment roughly constant. Firms were drawn by stratified random sampling across four company-size bands by number of employees, each band making up about a quarter of the frame (p. 479). The paper gives no fieldwork dates. The innovation items refer to the last three years (Appendix).
- **Sample construction / filters:** pre-survey phone calls, a $1 incentive, a personalised cover letter and two reminder letters, the second sent by priority mail with a fresh questionnaire (p. 479). 504 SBUs were mailed and 21 questionnaires came back undeliverable. Four weeks after the first mailing 194 completed surveys had arrived, which the paper reports as a 40.3% response rate (*Response Rate*, p. 481). Two outliers were then deleted (footnote 4, p. 481). The paper does not say what made them outliers.
- **Final sample:** 192 SBUs (Tables 3, 5 and 6). An extended analysis keeps only the 130 SBUs that took part in the technology generation preceding the radical innovation (*Additional Analysis*, p. 482; Table 4).
- **Model:** a two-equation recursive path model (Equations 1–2, p. 480) estimated equation by equation and reported as standardised coefficients. Models with and without restrictions are compared using Specht's goodness-of-fit statistic Q and test statistic W (Equations 3–4, pp. 480–481). Mediation is tested with the Baron–Kenny steps (p. 482; Table 5) and direct effects are added in Table 6 (p. 483). Industry differences were tested with ANOVA and dropped (p. 481).
- **Key measures:** see Section 3 below.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/mailing_log.csv` | The researchers' sampling frame and mail-survey tracking log | SBU mailed (stratum, industry, undeliverable reason, reminder dates) | 504 |
| `data/survey_responses.csv` | Keyed-in questionnaires, answers as circled on the form | returned questionnaire (completed, incomplete, or a second copy) | 200 |

```mermaid
flowchart LR
  ML["mailing_log.csv<br/>504 SBUs mailed"] --> FLOW["sample flow<br/>504 → 483 → 194 → 192"]
  SR["survey_responses.csv<br/>200 returned forms"] --> FLOW
  FLOW --> RPI["Radical product innovation<br/>3 standardised parts"]
  FLOW --> WTC["Willingness to cannibalize<br/>8 items"]
  FLOW --> SI["Specialized investments<br/>11 items"]
  FLOW --> IM["Internal markets<br/>autonomy 4 + competition 2 items"]
  FLOW --> PCI["Product champion influence<br/>5 items"]
  FLOW --> FMF["Future-market focus<br/>4 items"]
  FLOW --> SZ["Firm size<br/>employees, band, sales"]
  FLOW --> INC["Incumbent flag"]
  SI --> E2[("Eq. 2: willingness to cannibalize")]
  IM --> E2
  PCI --> E2
  FMF --> E2
  WTC --> E1[("Eq. 1: radical product innovation")]
  SZ --> E1
  RPI --> E1
  INC --> T4[("Table 4: incumbents only")]
  E1 --> T4
  E2 --> T4
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Response rate and analysis sample | Undeliverable = non-blank `undeliverable_reason`. Count *completed* questionnaires: decide what to do with blank or half-filled forms (`entry_note`) and with SBUs that sent two forms. Response rate = completed / (mailed − undeliverable). Then find and drop the two outliers. | p. 481, footnote 4 |
| Item direction | Convert circled codes to agreement (`8 − code`). Then reverse the items whose wording runs against the construct. Start from the asterisks in the Appendix, then check the wording of every item. | Appendix, pp. 485–486 |
| Radical product innovation | Sum the two Likert items (both reverse-worded), then standardise that sum, the count `rpi_3_count` and the band `rpi_4_salescat`. The index is the sum of the three z-scores. | *Measures*, p. 480; Appendix |
| Willingness to cannibalize | Additive, equally weighted index of `wtc_1`–`wtc_8` after recoding | p. 480; Appendix |
| Specialized investments | Additive index of `si_1`–`si_11`. The items refer to the established technology the informant wrote in (`preceding_technology_named`) | p. 480; Appendix |
| Internal markets | Second-order construct built from internal autonomy (`ia_1`–`ia_4`, all reverse-worded) and internal competition (`ic_1`–`ic_2`). The paper does not say how the two parts were combined: try the six-item sum and the sum of standardised subscales | p. 480; Appendix; limitations, p. 485 |
| Product champion influence | Additive index of `pci_1`–`pci_5` | Appendix |
| Future-market focus | Additive index of `fmf_1`–`fmf_4` after recoding | Appendix |
| Firm size | The main size measure is not spelled out. Footnote 5 lists alternatives: the company's size band (`corp_employees_cat`, the sampling bands), SBU sales (`sbu_sales_musd`) and logs. `sbu_employees` is the SBU-level candidate | p. 480; footnote 5, p. 481 |
| Incumbent SBUs | `sbu_in_preceding_tech == 1` (the SBU sold products based on the established technology) | p. 482; Table 4 |
| Path model | OLS of Eq. 2 (willingness on SI, IM, PCI, FMF) and Eq. 1 (radical innovation on willingness and size) on standardised variables. Compare restricted and unrestricted models with Q and W | Eqs. 1–4, pp. 480–481; Tables 3–6 |

## 4. Raw-data quirks you will have to handle

- **Answers are stored as circled: 1 = strongly agree … 7 = strongly disagree.** The Appendix lists the anchors in that order (p. 485). That the forms were keyed this way is our assumption. A higher code therefore means *less* agreement.
- **Reverse-worded items.** The Appendix marks some items with an asterisk. Two willingness-to-cannibalize items (`wtc_3`, `wtc_5`) are worded against the construct but carry no asterisk in the printed Appendix. Look at item-total correlations and alpha before deciding how to code them.
- **Three response formats in one index.** Radical product innovation combines Likert items, a write-in count and a six-band ordinal item. The bands are coded as printed, and their edges overlap (5%, 10% and 20% each appear in two bands).
- **Returned is not the same as completed.** Four forms came back blank or stopped after the first page (see `entry_note`). They are returns but not completed surveys.
- **One SBU, two forms.** Two late respondents mailed back the original questionnaire and then the replacement copy sent with the second reminder. Their answers differ slightly. `sbu_id` is therefore not unique in `survey_responses.csv`, and `form_id` is the key.
- **Outliers.** Among the 194 completed surveys, two contain implausible answers. You have to find them and justify your rule (footnote 4 does not say what made the paper's two outliers outlying).
- **Item nonresponse.** 26 Likert answers are blank, spread over 25 of the 192 analysis SBUs. One SBU left the count item blank, and `sbu_sales_musd` is blank for 21 SBUs. The paper reports n = 192 for every model, so decide how you handle missing items (for example, person-mean scoring of the additive indices) and say so.
- **Size, measured several ways.** The tick-box company band disagrees with the list-based sampling stratum (`size_stratum` in the mailing log) for 6 of the 192 SBUs. Write-in employee counts are rounded by informants (heaping at tens and fifties). The paper's bands also leave a company with exactly 5,000 employees unassigned (p. 479); here that band is coded "5,000 or more".
- **Messy free text.** `radical_innovation_named` and `preceding_technology_named` are as written, with abbreviations, different spellings and inconsistent capitalisation. Fourteen informants ticked the "no radical innovation in my industry" box and described the closest product instead (footnote 2, p. 480).
- **Two files to link.** Industry and sampling stratum live only in the mailing log. Join on `sbu_id` for the industry ANOVA (p. 481) and for any comparison with the sampling frame.

## 5. How the synthetic data were calibrated

- **Matched to the paper:** sample flow 504 mailed, 21 undeliverable, 194 completed, 2 outliers, 192 analysed, 130 incumbents (pp. 481–482). Three industries and four company-size strata, a quarter of the frame each (p. 479). One informant per SBU, mostly directors or vice presidents. Item counts and asterisks as in the Appendix. Scale means and SDs from the Appendix, reproduced within about 3% (the largest gap is the SD of specialized investments, 14.9 vs. 15.2). Alphas within .02 of the Appendix values (the three-part radical-innovation index: .70 vs. .72). Numeric radical-innovation item 1.83 / 1.64 (paper 1.83 / 1.68); ordinal item 3.48 / 1.82 (paper 3.48 / 1.81). Every pairwise correlation in Table 2 is reproduced within ±.04 when the indices are built as in Section 3.
- **Built-in relationships (direction only):** willingness to cannibalize raises radical product innovation (H1). Specialized investments lower willingness, but only among incumbent SBUs, so the pooled coefficient is much weaker than the incumbent-only one, as in Table 3 versus Table 4 (H2). Internal markets, product champion influence and future-market focus raise willingness (H3–H5). Champion influence and future-market focus also have direct effects on radical innovation (Tables 5–6). Size has no effect on radical innovation but is positively related to specialized investments, through incumbency. Estimated on correctly built variables, every coefficient that Tables 3, 4 and 6 report as clearly non-zero has the paper's sign. Those reported as about zero (size; specialized investments and internal markets once willingness is controlled) are about zero here too. The specialized-investments coefficient is two to three times larger among incumbents than in the pooled sample. The size results on p. 481 also hold (W below the critical value; squared size not significant). There are no industry effects (ANOVA p > .10 for every construct). There is also no non-response bias: response timing is unrelated to every construct, so any early-versus-late difference you find is chance.
- **Not matched / simplified (assumed):** fieldwork calendar (first mailing on 10 February 1997, reminders on days 10 and 17, cut-off on day 28); industry shares; response and undeliverable rates by stratum and the split of undeliverable reasons; the four incomplete and two duplicate returns; item-nonresponse rates; what made the two outliers (here, implausible write-in counts of radical innovations); the within-band distribution of company and SBU employees and SBU sales; the proportions of informant job levels; the wording of the incumbency question; and the technology names in the free-text fields (generic technology categories, no firms or brands). To reproduce the gap between Tables 3 and 4, incumbents are given slightly higher willingness to cannibalize than non-incumbents with the same organisational profile. Some significance levels differ. The Baron–Kenny first step for specialized investments and internal markets has the paper's sign but p ≈ .12–.15 (p < .10 in Table 5). Among incumbents, champion influence has a significant direct effect on radical innovation (not significant in Table 4). The latent parameters in `generate.py` were tuned so that both this seeded sample and a large simulated population approximately reproduce Tables 2–6.

## 6. Exercises

1. **Read first.** Read *Method* and *Measures* (pp. 479–480), footnotes 2, 4 and 5, and the Appendix (pp. 485–486). For each construct write down the number of items, which items are reverse coded, how the index is formed, and what the specialized-investment items refer to. Which wording does the Appendix give for the scale anchors?
2. **Build the sample.** From the two files, reproduce the sample flow on p. 481: mailed, undeliverable, completed, analysed. Compute the response rate and compare it with the 40.3% the paper reports. State your rules for incomplete forms, duplicate returns and the two outliers. How would different but defensible rules change N?
3. **Construct the variables** in Section 3 and reproduce the Appendix means, SDs and alphas and Table 2. Then code willingness to cannibalize strictly by the printed asterisks: what happens to alpha and the item-total correlations, and what does that tell you about reading appendices? Compare the two ways of forming internal markets.
4. **Estimate the main model.** Estimate Equations 1–2 as standardised OLS (Table 3), then re-estimate on the incumbent SBUs only (Table 4). Compare the specialized-investments coefficient across the two samples and explain the difference using the group means of specialized investments and willingness. Compute Specht's W for the model with and without firm size (Equations 3–4) and try the alternative size measures in footnote 5.
5. **Push further.** (a) Redo the mediation analysis of Table 5 with a bootstrapped indirect effect instead of the Baron–Kenny steps. (b) Fit a measurement model to the items (CFA, then a latent-variable path model): how do the paths change once measurement error is modelled? (c) The paper reports no non-response test and uses a single informant for every variable. Use the receipt and reminder dates to compare early and late respondents, and discuss what common-method variance could do to Table 2.
6. **Boxes and arrows.** Draw Figure 1 (p. 476) and label each box with the column(s) that measure it. Add the direct paths that Table 6 supports.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).
