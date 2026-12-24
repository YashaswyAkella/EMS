# Katsikeas, Morgan, Leonidou & Hult (2016): Assessing Performance Outcomes in Marketing

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Katsikeas, C. S., Morgan, N. A., Leonidou, L. C., & Hult, G. T. M. (2016). Assessing performance outcomes in marketing. *Journal of Marketing, 80*(2), 1–20. https://doi.org/10.1509/jm.15.0287 |
| **Course block** | Exploring the Field of Marketing Strategy (Sessions 1–2) |
| **Paper type** | Content analysis (systematic review of 998 empirical articles) |
| **Unit of analysis in the paper** | Published article (and article × performance measure) |
| **Raw files here** | 6 CSV files, 9,965 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

Paraphrased, with pointers so you have to open the paper:

- **Data sources:** published articles. The authors started from the 20 most influential marketing journals in Baumgartner and Pieters (2003). Five expert judges reduced this list to 15 journals (Appendix A). They then searched every issue of these journals for empirical work on marketing's performance outcomes (p. 7). *Journal of Consumer Research* is one of the 15 but contributed no eligible article (fn. 7).
- **Sample frame and period:** articles published from 1981 to 2014, split into three periods: 1981–1994, 1995–2004 and 2005–2014. The "top three" journals are *JM*, *JMR* and *Marketing Science* (Table 2 notes).
- **Eligibility (pp. 6–7):** an article is eligible if it meets four criteria:
  1. it studies performance outcomes of marketing resources or actions;
  2. it is empirical;
  3. it has at least one marketing independent variable and a performance dependent variable;
  4. it falls inside the period.

  The following are excluded:
  - reviews and meta-analyses;
  - studies that use performance only as an independent variable;
  - individual-employee outcomes, such as salesperson performance;
  - idiosyncratic or industry-specific outcomes;
  - simulated or industry-level studies;
  - consumer choice-model studies (fn. 6).
- **Coding (p. 7):**
  - *Protocol.* A four-part protocol was drafted, refined on 25 articles, reviewed by four scholars and pre-tested by two judges on 20 more articles. It has four parts:
    1. 59 performance indicators in 14 groups, plus miscellaneous items;
    2. theoretical rationale, conceptual approach and methodological approach;
    3. aspects, referents, time horizon, market context, mode, data source and time frame;
    4. drivers, recorded as open text.
  - *Coding and checks.* Two coders coded all 998 articles independently. Their agreement was 89–100%. They settled disagreements with the lead investigator, who then coded 30 more random articles as a check.
- **Final sample:** 998 articles (99 / 234 / 665 by period), 315 of them in the top three journals (Tables 2–3, Appendix A).
- **Results built from these codes:**
  - Table 2: evaluative criteria.
  - Table 3: frequency of each measure.
  - Appendix B: data collection and research scope.
  - Appendix D: correlations between performance measures.
  - Figures quoted in the text: 38% of studies use a single measure; 40% more treat performance as latent but do not report correlations between its indicators (p. 12); fewer than 36% report a correlation matrix (p. 15); about one-fifth of studies that give a rationale are internally inconsistent (pp. 7–8).

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/screening_log.csv` | Screening log from the issue-by-issue search | candidate record | 1,270 |
| `data/indicator_protocol.csv` | Part 1 of the coding protocol (59 indicators + misc.) | indicator | 60 |
| `data/coder_article_codes.csv` | Coding forms, parts 2–4 (coders C1, C2; lead check LEAD) | article × coder | 2,026 |
| `data/coder_measure_codes.csv` | Coding form, part 1 (multi-response, long format) | article × coder × measure | 5,518 |
| `data/resolution_log.csv` | Log of C1–C2 disagreements and the agreed values | article × field | 855 |
| `data/reported_correlations.csv` | Correlations between performance measures transcribed from the articles | article × measure pair | 236 |

```mermaid
flowchart LR
  S[screening_log.csv] -->|eligibility filters, name clean-up, de-duplication| E[998 eligible articles: period, top-3]
  A[coder_article_codes.csv C1, C2] --> C[consensus codes]
  R[resolution_log.csv] --> C
  M[coder_measure_codes.csv] --> C
  A --> K[intercoder agreement, LEAD check]
  P[indicator_protocol.csv] --> X[aspects and Table 3 rows per article]
  C --> X
  E --> T[(Table 2, Table 3, Appendices A and B)]
  C --> T
  X --> T
  Q[reported_correlations.csv] --> D[(Appendix D panels A and B)]
  P --> D
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Eligible sample (N = 998) | In `screening_log`, keep records that meet all of these:<br>• `pub_year` 1981–2014<br>• `doc_type` is article or research note<br>• `data_type` is not `none` or `simulated`<br>• `perf_role` is dependent variable<br>• `perf_unit` is not salesperson, industry, other or consumer<br>• `marketing_iv` = 1<br>• `choice_model` = 0<br>Then harmonise `journal` and drop repeated (journal, year, issue, first page) records. Keep the first-logged record, which is the one coded. | pp. 6–7, fn. 6 |
| Journal × period counts | Cross-tabulate the eligible sample by journal and period. | Appendix A |
| Period, top three | Assign periods 1981–94, 1995–2004, 2005–14. Top three = *JM*, *JMR*, *Marketing Science*. | Table 2 notes, fn. 7 |
| Consensus codes | Use C1's value wherever C1 = C2, treating C2's blanks as 0. Otherwise take `resolved_value` from `resolution_log`, which also covers measure lists (`field = indicator_codes`). | p. 7 |
| Intercoder agreement | Share of articles on which C1 and C2 recorded the same value, per field and before resolution. Leave out the LEAD rows. | p. 7 (89–100%) |
| Lead-investigator check | Compare the 30 LEAD rows with the consensus codes. | p. 7 |
| Aspects of performance | An article uses an aspect if at least one of its consensus measures maps to it through `indicator_protocol.aspect`. "Customer based" means any of the three customer aspects. | Table 2, Table 3 |
| Measure frequencies | Share of articles (not of measures) with at least one measure in each row: indicator and Table 3 sub-heading. | Table 3 |
| Theoretical rationale, conceptual approach | `theo_rationale = Y`; shares of LAT / SEP / AGG. | Table 2, Appendix C |
| Agreement between concept and operationalisation | `concept_approach == method_approach`. | Table 2, Appendix C |
| Referents, time horizon | Share of articles with each box ticked. Several boxes can be ticked per article. | Table 2 |
| Market context, time frame, data source, mode | Shares among articles not coded `ND`. | Appendix B |
| Single measure; latent without correlations | Number of measures per article = 1. Separately: `concept_approach = LAT`, at least 2 measures and `reports_corr_matrix = 0`. | p. 12 |
| Correlations, panel A | Classify each pair as objective–objective, subjective–subjective or mixed using `measure_*_mode`. Report the number of articles and correlations, the mean, the strongest and weakest coefficient, and the strongest and weakest negative one. | Appendix D |
| Correlations, panel B | Map both codes to aspects, average r per aspect pair, and show only pairs with at least 5 correlations. Company and miscellaneous items fall outside the six aspects. | Appendix D |

## 4. Raw-data quirks you will have to handle

- **Journal names are typed inconsistently.** Five records use an abbreviation and one is in capitals; all six are the duplicate records below. Also, "Journal of Marketing" is a prefix of "Journal of Marketing Research", so match exact cleaned names rather than using `str.contains`.
- **Duplicate records.** Six articles were logged twice. The second record sits at the end of the log, has a different `article_id` and the journal typed differently. De-duplicate on the bibliographic key.
- **Look-alike records outside the window.** Some records otherwise look eligible but fall outside the window (1979–80 or 2015). *JCR* records appear in the log but none is eligible.
- **Blank tick boxes.** Coder C2 left unticked referent and time-horizon boxes blank; C1 and LEAD wrote 0. Blank means "not ticked", not "missing".
- **`ND` means "not determinable".** Market context is ND for 54 articles and time frame for 37. One article is ND on conceptual approach and on data source. The paper does not mention such articles; `ND` is our device, because some Appendix B percentages cannot be obtained from the column sizes. For example, the time-frame shares of the top three journals in 1981–94 fit 33 articles, not the 43 in the column heading. In other cells several bases fit, and the files use one of them. Decide how to treat `ND` when you compute shares (exercise 3).
- **Agreement percentage.** Count the article whose conceptual and methodological approaches are both `ND` as agreeing; that reproduces 83.2%.
- **The measure list is a multi-response item in long format.**
  - The same `indicator_code` can appear twice in one article, as two different measures coded to the same indicator. Table 3 counts articles, so count each code once.
  - `measure_seq` is the order in which each coder listed the measures, which can differ between coders after an omission.
- **The resolution log stores measure lists as sorted strings joined by `;`.** The disagreements behind them are of three kinds: omissions, neighbouring codes (e.g. profit vs. profit margin) and control variables wrongly coded as outcomes.
- **Drivers are free text.** Coders used their own spellings and abbreviations. C2 sometimes added a control variable or left out the last driver. The paper did not precode drivers, so no agreement figure exists for them.
- **LEAD rows sit in the same files as C1 and C2.** Exclude them before computing C1–C2 agreement.
- **A reported matrix is not always in the correlations file.** `reports_corr_matrix` is 1 for 176 articles with two or more measures, but only 101 of them have rows in `reported_correlations.csv`. For the other 75, assume that the matrix shows a composite or only one of the measures. Use the flag for the 40% figure (Section 3) and the file for Appendix D.
- **Table 3 has small internal inconsistencies.** Revenue premium in 2005–14 is .5%, which is more than its own "Brand related" heading (.3%). The synthetic data follow the heading, so revenue premium comes out at .3%. Two cells of the Total column also disagree with the three period columns: Satisfaction is printed as 10.8%, but the periods imply 10.5%; Product related is printed as 9.0%, but the periods imply 9.2%. The files follow the periods.

## 5. How the synthetic data were calibrated

- **Matched to the paper:**
  - Exact or to rounding:
    - journal × period counts (Appendix A, exact);
    - every percentage in Table 2, Table 3 and Appendix B, for each period, for all journals and for the top three. The largest deviation is 0.1 point, caused by rounding or by small inconsistencies in the published cells; the exceptions are revenue premium and two cells of the Total column in Table 3, as noted in Section 4;
    - Appendix D panel A: the number of articles (35 / 62 / 8) and correlations (93 / 131 / 12), the means (.25 / .46 / .29) and the extreme values (.98, .99, .88; −.50, −.51; .01, .05; −.01).
    - Appendix D panel B: the eight cells with at least 5 correlations and their means (.11, .13, .27, −.04, .33, .34, .07, .11). Every other aspect pair has fewer than 5 correlations.
  - Approximate:
    - total agreement between concept and operationalisation, 83.2%;
    - single-measure studies, 38.0%;
    - latent with 2+ measures and no correlation matrix, 40.0%;
    - correlation matrix reported, 35.4% (< 36%);
    - inconsistent among studies giving a rationale, 19.6% (one-fifth);
    - intercoder agreement 89.5–99.0% by field (89–100%).
- **Built-in relationships (direction only):**
  - Secondary data go with objective measures, financial-market measures, the stock-market referent and long time frames.
  - Growth measures go with the temporal referent. Market share goes with the competition referent.
  - Subjective survey studies go with goal referents, company or overall-performance measures and a latent conceptualisation.
  - A latent conceptualisation goes with multiple measures.
  - Journals tilt as expected:
    - *JPIM* towards product measures;
    - *IMM* towards B2B;
    - *JR* towards B2C;
    - *JIBS* towards export ventures.
- **Not matched or assumed:**
  - Article identities and the wording of measures are synthetic.
  - The number of ineligible records and the reasons for excluding them are invented; the paper reports no screening counts. The same goes for the six duplicates.
  - Agreement rates for each field are assumed; the paper gives only the 89–100% range.
  - Who deviated from the consensus, and the kinds of measure-list disagreement, are assumed.
  - The driver texts are invented.
  - Whether each measure is objective or subjective is assumed.
  - The two approach codes were drawn to match Table 2, not derived from the measure lists. In 54 of the 322 articles whose only measure is a specific one (e.g. market share), `method_approach` is `LAT`, where Appendix C (p. 18) would give `SEP`. Use the codes as given.
  - The paper's form also has boxes for the six aspects of performance (part 3, p. 7). The files leave them out; aspects follow from the measure codes (Section 3).
  - Financial-market measures go mostly, not always, with secondary data: 32 of the 150 articles that use one (e.g. abnormal returns, Tobin's q, beta) are coded `PRIMARY`, although real studies take such measures from archival data.
  - The `ND` codes: how many there are and which articles carry them. We chose bases that fit the printed percentages (664 for conceptual approach and data source in 2005–14, smaller ones for market context and time frame); the paper gives only the column sizes.
  - Not included: the 25-article training set, the 20-article pre-test, and the five Baumgartner–Pieters journals the judges dropped.

## 6. Exercises

1. **Read first.**
   - Read the Methodology section (pp. 6–7), Table 1 and Appendix C.
   - Before opening the files, write down the rules you would use to code "conceptual approach" and "methodological approach" for an article. Where would two careful coders disagree?
2. **Build the sample.**
   - Apply the four eligibility criteria and the exclusions to `screening_log.csv`.
   - Harmonise the journal names and remove the duplicates.
   - Reproduce N = 998, the 99 / 234 / 665 split and Appendix A. Which filter removes the most records?
3. **Construct the consensus data set.**
   - Compute intercoder agreement for each field and compare it with the paper's 89–100%. Check the lead investigator's 30 articles.
   - Reproduce Table 2, Table 3 and Appendix B.
   - Compute the Appendix B shares with `ND` included in the denominators and with it excluded. Which version gives the published numbers? The `ND` codes are ours, so test the idea on the paper itself: which whole numbers of articles can produce the printed 1981–94 shares for the top three journals?
4. **Estimate the main comparisons.** The paper's results are descriptive.
   - Test the trends it describes with χ² tests, or with a logit of aspect use on period × top-three. Two examples: the rise of financial-market measures, and the fall of market share in the top three journals (Table 3, pp. 8–11).
   - Then rebuild both panels of Appendix D.
5. **Push further.**
   - Is disagreement between concept and operationalisation more common among articles that give a rationale (the "one-fifth" claim on pp. 7–8)?
   - Use Appendix D to discuss common-method variance: why might subjective–subjective correlations (.46) be higher than objective–objective ones (.25)? Then compare the two kinds within the same pair of aspects. In these files the gap disappears there: the weak financial-market pairs are all objective, and the strong pairs with company measures are mostly subjective. That mix is our assumption; the paper does not report it.
   - Code the open-ended drivers into marketing *resources* and *actions*, once from C1's text and once from C2's. Give each article one code per coder (resources only, actions only, or both) and compute Cohen's κ. The two texts differ only in spelling, added controls and omitted drivers: what does a high κ show here, and what does it not show?
6. **Boxes and arrows.**
   - Redraw Figure 1, the chain from marketing to performance outcomes.
   - Place every `indicator_code` that belongs to one of the six aspects in its box (see `aspect` in `indicator_protocol.csv`). Where, if anywhere, would you put the four company codes and the miscellaneous code?
   - Label each arrow between two of the six performance boxes with the mean Appendix D correlation you computed, or "fewer than 5 correlations". The files hold no correlations with marketing variables, so leave the other arrows blank. Which links of the chain does the evidence cover?

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy`, `pandas` and a copy of the whole repository, because it imports `common/msdata.py`. It overwrites `data/` and `DATA_DICTIONARY.md`.
