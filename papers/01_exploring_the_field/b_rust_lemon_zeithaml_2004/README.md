# Rust, Lemon & Zeithaml (2004): Return on Marketing

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Rust, R. T., Lemon, K. N., & Zeithaml, V. A. (2004). Return on marketing: Using customer equity to focus marketing strategy. *Journal of Marketing, 68*(1), 109–127. https://doi.org/10.1509/jmkg.68.1.109.24030 |
| **Course block** | Exploring the Field of Marketing Strategy (Sessions 1–2) |
| **Paper type** | Survey (a consumer survey plus secondary inputs, used to illustrate a customer-equity model) |
| **Unit of analysis in the paper** | Respondent × brand (choice model); respondent (CLV); brand (customer equity, ROI) |
| **Raw files here** | 9 CSV files, 4,494 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

Brands are pseudonyms (`Airline_A` … `Tissue_D`). `Airline_A` plays the role of the paper's focal airline. `Airline_B`, `Tissue_A` and `Grocery_A` play the other three companies in Table 5.

## 1. What the methodology section says about the data

Paraphrased, with pointers so you have to open the paper:

- **The model (pp. 114–116, Appendix A):**
  - *Utility and choice.* A customer's utility for a brand on the next purchase has two parts. One is an inertia term: a dummy for the brand bought last time (Eq. 2). The other is the customer's ratings of the brand on the equity drivers. A multinomial logit, conditional on the last brand, gives a switching matrix for each customer (Eqs. 3–4).
  - *CLV.* Lifetime value sums contribution over the purchases expected within the firm's horizon. Discounting is per purchase, using the customer's purchase frequency (Eq. 5).
  - *Aggregates.* Customer equity is mean CLV times the number of customers in the market (Eq. 6). Customer equity share is defined in Eq. 7. ROI compares the gain in customer equity with the discounted spending (Eq. 8). A "conservative" coefficient subtracts 1.645 standard errors (Eq. 9, p. 122).
  - *Estimation.* Principal components regression (p. 116, Appendix A). The drivers and the last-brand dummy are stacked over customer × brand rows. Components with an eigenvalue above .5 are kept and varimax-rotated. A logit is fitted on the factors, with stated purchase probabilities as a fractional dependent variable (Eq. A3). Driver coefficients come back as β = A\*γ\*, with standard errors from Eq. A8.
- **Data sources (p. 117):**
  - a paper-and-pencil survey of consumers in five industries: airlines, electronics stores, facial tissues, grocery and rental cars. Each covers the four or five leading brands;
  - aggregate usage statistics from secondary sources;
  - margins, discount rate and horizon. In the method the last two come from managers (p. 115); in the example the authors assume all three, with the margins based on annual reports (p. 120).
- **Sample frame (p. 117):** two communities in the north-eastern United States.
  - An affluent small town of about 20,000 people.
  - A medium-sized city next to a larger city.

  There are three random samples. City sample 1 answered on electronics stores and rental cars; city sample 2 on grocery and facial tissues; the small-town sample on airlines.
- **Recruitment (p. 117):** a research firm recruited by telephone or building intercept. To be eligible, a person had to have bought in the industry in the last 12 months and have a household income of at least $20,000. Participants were paid $20.

  | Sample | Approached | Eligible | Cooperated | Disqualified | Completed |
  |---|---|---|---|---|---|
  | 1 (city) | 246 | 153 | 144 | 7 | 137 |
  | 2 (city) | 177 | 124 | 122 | 4 | 118 |
  | 3 (small town) | 229 | 119 | 105 | 5 | 100 |
- **Fieldwork (p. 117):** December 1998 to January 1999, at the firm's offices, about 30 minutes per questionnaire. Demographics:

  | | Small town | City |
  |---|---|---|
  | Mean age | 47 | 39 |
  | Household | 2 adults + 1 child | 2 adults + 1 child |
  | Household income | $91k | $70k |
  | Years of education | 17 | similar |
- **Questionnaire (Appendix B, airline version):**
  - Q1: last brand. Q2: probability of choosing each brand next time, adding to 100. Q3: ticket cost, 8 categories. Q4: flying frequency, 6 categories.
  - Three value items, six brand items and seven relationship items, all on 5-point scales.
- **Cleaning (p. 117, fn. 9–10; p. 120):**
  - Obvious bad cases and extreme outliers were removed. The airline sample keeps 96 of 100.
  - Missing items were filled by mean substitution.
  - Relationship items were asked only about the most recent brand. They are mean-centred on that brand's row and set to zero on the other brands' rows.
- **CLV inputs (p. 120):** the authors assume a horizon of 3 years, a discount rate of 10% and an airline contribution margin of 15%. The number of customers is 187,747,000 US adults × 23.3% active airline users = 43,745,051.
- **Reported results (airlines only):**
  - 17 variables give 11 factors (Table 2). Table 3: log-likelihood −98.46, χ²(11) = 69.25. Table 4: all 17 coefficients are positive and significant.
  - Validation (pp. 118–120): brand constants are not significant in any industry (fn. 12). Neither random coefficients nor a probit with correlated errors helps.
  - CLV distribution (Figures 2–4). The lost-for-good comparison is −47.3% (p. 121). Customer equity of $7.3 billion compares with a market value of $9.7 billion.
  - Four ROI projections (Table 5). One cost is the company's reported figure; the other costs and all rating shifts are what-if assumptions (pp. 121–122).

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/recruitment_contacts.csv` | Recruiters' contact sheets: screener answers and outcome | person approached | 652 |
| `data/respondents.csv` | Questionnaire cover sheet and demographics | respondent | 355 |
| `data/purchase_behaviour.csv` | Q1, Q3, Q4 and the relationship block (asked about the last brand only) | respondent × industry | 610 |
| `data/brand_ratings.csv` | Q2 and the value/brand rating grids; airline quality sub-drivers | respondent × industry × brand | 2,695 |
| `data/questionnaire_items.csv` | The questionnaire of each industry module (wording paraphrased) | industry × question | 95 |
| `data/response_options.csv` | Answer categories of the spend and frequency questions | industry × question × code | 56 |
| `data/market_inputs.csv` | Population and usage statistics | industry | 5 |
| `data/brand_inputs.csv` | Margins, discount rate, horizon, actual market shares, focal airline's share data | brand | 22 |
| `data/investment_scenarios.csv` | Inputs of the four Table 5 expenditures (no results) | scenario | 4 |

```mermaid
flowchart TD
  RC[recruitment_contacts.csv] --> FUN[screening funnel]
  BR[brand_ratings.csv] -->|drop bad cases, recode 9, mean substitution| X[driver ratings]
  PB[purchase_behaviour.csv] -->|last brand| L[LAST dummy]
  PB -->|centre, move to last-brand row| REL[relationship drivers]
  BR -->|blanks to 0, rescale to 1| P[stated probabilities]
  BI[brand_inputs.csv] -->|K_j calibration| P
  X --> PCA[PCA, eigenvalue above .5, varimax]
  L --> PCA
  REL --> PCA
  PCA --> MNL[(fractional logit on factors)]
  P --> MNL
  MNL -->|beta = A gamma| B[driver coefficients]
  B --> M[switching matrix per respondent]
  PB -->|codes plus response_options| FV[frequency and spend]
  M --> CLV[(CLV per respondent and brand)]
  FV --> CLV
  BI -->|margin, discount rate, horizon| CLV
  CLV --> CE[(customer equity and CES)]
  MI[market_inputs.csv] --> CE
  SC[investment_scenarios.csv] --> ROI[(ROI, Table 5)]
  CE --> ROI
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Recruitment funnel | Count `disposition` by `sample_id`. Eligible = REFUSED + DISQUALIFIED + COMPLETE. Cooperated = DISQUALIFIED + COMPLETE. | p. 117 |
| Usable sample | Drop obvious bad cases (Section 4): 100 → 96 airline respondents. | p. 117, p. 120 |
| Stated probability p\*<sub>ij</sub> | `next_purchase_pct` with blanks set to 0, divided by the respondent's total. Optionally recalibrate with multipliers K<sub>j</sub> (K<sub>1</sub> = 1) so that mean p\* equals `actual_market_share`. | p. 116, Eq. A3 |
| LAST | 1 if `brand` equals `last_brand` in `purchase_behaviour`, else 0. | Eq. 2 |
| Value and brand drivers | The `v_*` and `b_*` columns. Set 9 to missing, then fill each item with its mean. Do not fill items the industry never asked. | p. 117, fn. 9 |
| Relationship drivers | The `r_*` columns of `purchase_behaviour`. Fill missing values with the mean, subtract the mean over respondents, and put the result on the last-brand row with 0 on the other rows. | p. 117, fn. 10 |
| Factors | PCA of the correlation matrix of LAST + 16 drivers over respondent × brand rows (384 airline rows). Keep eigenvalues above .5, varimax-rotate, and compute factor scores F = ZA\*. | pp. 117–118, Table 2, App. A |
| Logit on factors | Maximise Σ<sub>i</sub>Σ<sub>k</sub> p\*<sub>ik</sub> log P<sub>ik</sub>(γ), with no intercepts. This is what standard logit software fits to proportions (p. 124); Eq. A3 as printed weights the likelihoods, not their logs. Log-likelihood of the null model is 96 × log(1/4) = −133.08. | Table 3, Eq. A3 |
| Driver coefficients | β = A\*γ\* gives effects per standard deviation; divide by each column's SD for effects per rating point. Standard errors from Eq. A8. | Table 4, Eqs. A2, A8–A9 |
| Switching matrix M<sub>i</sub> | Row j: logit over brands k of β'X<sub>ik</sub> (value and brand drivers only), plus, for the repeat choice k = j only, β<sub>LAST</sub> and the relationship term (β times the centred `r_*` items). The relationship term is used only in the row of the respondent's actual last brand; in the other rows we set it to 0, the average, because the survey did not ask about those brands (assumed). | Eqs. 3–4, p. 114 |
| f<sub>i</sub>, v<sub>ij</sub> | Purchases per year and spend per purchase, from `freq_code` and `spend_code`. Take labels from `response_options` and choose numbers for each category yourself. | Eq. 5, App. B |
| CLV | Σ<sub>t=0..T</sub> (1+d)<sup>−t/f</sup> · v · margin · B<sub>ijt</sub>, with B<sub>it</sub> = A<sub>i</sub>M<sub>i</sub><sup>t</sup>, A<sub>i</sub> = p\*<sub>i</sub> and T = int(H·f). When T > 15, sum all the terms, or use Eqs. A10–A11 with the per-purchase discount rate d\* = (1+d)<sup>1/f</sup> − 1, which is what Eq. 5 implies. Take care here: the expression for d\* printed above Eq. A10 gives about 100% per purchase, which removes almost all value after purchase 15. | Eq. 5, p. 115, App. A (p. 125) |
| Customer equity, CES | Mean CLV × `customers_pop`. CES is a brand's customer equity over the sum across brands. | Eqs. 6–7, p. 120 |
| Lost-for-good CLV | Replace B<sub>iAt</sub> by A<sub>iA</sub> · (M<sub>i</sub>[A,A])<sup>t</sup>. | p. 121 |
| ROI of a scenario | Add β × `rating_shift` to the brand's utility in every row of M<sub>i</sub>, and rescale A<sub>i</sub> the same way. For relationship items, add it only to the repeat utility of the brand. Recompute customer equity; ROI = (ΔCE − E)/E. | Eq. 8, Table 5 |
| Conservative ROI | Repeat with β − 1.645·SE. | Eq. 9, p. 122 |

## 4. Raw-data quirks you will have to handle

- **Two questionnaires per city respondent.** Samples S1 and S2 answered two industry modules each, so `purchase_behaviour` has two rows for each of these respondents. Analyse each industry separately.
- **The screener stops at the first "no".** Blank screener answers mean "not asked", not "no". The eligibility rule for two-industry samples (bought in both industries) is our assumption.
- **Some questionnaire answers contradict the screener.** One city respondent's written-in income is below $20,000 although they passed the screener.
- **Stated probabilities are messy:**
  - some respondents leave empty boxes instead of writing 0;
  - answers are rounded to 5 or 10;
  - 18 respondent × industry blocks do not add to 100, including four that are entirely blank.

  Rescale to 1 after cleaning.
- **Obvious bad cases are in the files.** Airlines has four:
  - one respondent left every probability blank;
  - one wrote 100 for three airlines;
  - one gave every rating a 5 and every brand equal odds;
  - one extreme outlier flies weekly at the top ticket price.

  Each other industry contains two similar cases. Decide on rules before you look at the results.
- **Code 9 means "don't know / not familiar".** It is not a rating. It is more common for the smaller brands. Recode it before mean substitution.
- **Some blanks mean "not asked".** Several items were never asked in some industries:
  - `r_community` for electronics stores and rental cars;
  - `b_events` and five relationship items for facial tissues;
  - the `s_*` sub-drivers outside airlines.

  `questionnaire_items.csv` shows what was asked. Do not mean-substitute these structural blanks.
- **Relationship items are in the respondent-level file.** They were asked once, about the last brand. You have to move them to the right row of the respondent × brand data.
- **Spend and frequency are categories.** Frequency codes run from most to least frequent; spend codes run the other way. The top spend category is open-ended, and one airline frequency category was ticked by nobody. Your choice of numbers drives every CLV figure.
- **Factor signs are arbitrary.** A varimax factor can come out mirrored, with its main loadings negative, and then its γ has the "wrong" sign. β = A\*γ\* is unaffected. Flip such columns before you compare with Tables 2–3.
- **The cabin scenario shifts a sub-driver, not a driver.** The paper does not say how a sub-driver shift feeds into the quality driver. The `s_*` items let you estimate that link, for example by regressing `v_quality` on the sub-drivers.

## 5. How the synthetic data were calibrated

Checks below use our own choices: category midpoints, $2,400 for the open top ticket category, and frequencies of 52, 26, 12, 3.5, 1 and 0.5 flights a year. A<sub>i</sub> is the rescaled stated probabilities.

- **Matched to the paper (stated values):**
  - the recruitment funnel of each sample, exactly (p. 117);
  - the demographic means: small town / city age 47 / 39, income $91k / $70k, 2 adults and 1 child, education 17 years in the small town (p. 117; the city's 16.8 is assumed, the paper says only that it was similar);
  - 100 airline questionnaires, 96 usable after removing the four bad cases (p. 120);
  - fieldwork dates, $20 incentive and about 30 minutes;
  - the airline answer categories (Appendix B);
  - H = 3 years, d = 10%, 15% airline margin, 43,745,051 airline customers (p. 120);
  - the focal airline's 1999 share price and share count (p. 121);
  - the Table 5 costs, rating shifts and regions.
- **Reproduced by the analysis (approximately):**
  - *Factors.* PCA with the .5 cutoff keeps 11 factors: the 11th eigenvalue is .65 and the 12th .39. The grouping is the same as Table 2: the four loyalty-programme items together, "special" with "community", ethics with image, and advertising with information. The other seven are singletons.
  - *Fit.* Log-likelihood −86.0 and χ²(11) = 94 (paper: −98.5 and 69). The fit is somewhat better than the paper's.
  - *Coefficients.* All 17 PCR coefficients are positive. Per rating point they range from .10 to .81; LAST is .81 (Table 4: .849).
  - *Significance does not match.* Eq. A8 with Table 3-sized factor standard errors gives z values of .55 to 3.3, so several drivers are not significant. The paper's Table 4 standard errors are much smaller.
  - *The conservative ROI does not match either.* For the same reason, β − 1.645·SE is negative for `v_quality` (.38 − 1.645 × .28 = −.08), so the conservative cabin ROI comes out negative (about −134%). The paper's stays positive (34.2%, p. 122).
  - *Brand-constant tests.* Not significant in all five industries (LR = .03–.20).
  - *CLV.* Mean CLV for `Airline_A` is $176 (paper $166.94). Customer equity is $7.7B against $7.3B.
    - 66.7% of respondents are below $100 (paper: more than 60%). They hold 11% of customer equity (paper: less than 10%).
    - 8.3% are at $500 or more (paper 11.6%). They hold 55% of customer equity (paper about 50%).
    - CLV share is 20% or less for 50.0% of respondents (paper: almost half), and above 80% for 14.6% (paper 10.5%).
  - *Lost-for-good.* −46.7% (paper −47.3%).
  - *Table 5 signs all match at the point estimates (paper's figures in brackets):*

    | Scenario | ΔCE | Gain | ROI |
    |---|---|---|---|
    | `Airline_A` cabin | +1.41% (+1.39%) | $108.5M ($101.3M) | 55% (44.7%) |
    | `Tissue_A` advertising | +8.9% (+7.04%) | $78.6M ($58.1M) | 75% (29.1%) |
    | `Airline_B` ethics | +1.84% (+1.68%) | $120.9M ($85.5M) | 142% (71.0%) |
    | `Grocery_A` loyalty | +6.6% (+7.04%) | $80k ($87.5k) | −20% (−12.5%) |

    For the cabin scenario we pass the shift through the estimated cabin → quality slope of .42.
- **Built-in relationships (direction only):**
  - *Utility.* Choice follows Eq. 2 with Table 4's coefficients, read as effects per rating point; LAST is a 0/1 dummy. There are no brand-specific constants.
  - *Stated probabilities.* These are noisy, rounded versions of the true choice probabilities.
  - *Heavy users and Airline_A.* Heavy users fly more often, rate the loyalty-programme items of their last airline higher, and find `Airline_A`'s network more convenient. This makes `Airline_A`'s customer equity concentrated.
  - *Other airlines.* `Airline_D` is a low-price, low-quality carrier.
  - *Sub-drivers.* The quality rating partly reflects the three sub-drivers.
- **Not matched or assumed:**
  - *Non-airline industries.* Everything here is assumed: brand counts, driver coefficients, answer categories and their shares, which items were asked, the number of bad cases, margins, and the populations and user shares. Populations and user shares were chosen so that `Tissue_A` and `Grocery_A` have roughly the customer equity Table 5 implies.
  - *Recruitment.* How ineligible people split between the purchase and income screens, recruitment mode, session dates and reasons for disqualification are assumed.
  - *Market shares.* The "actual" market shares used for calibration are assumed.
  - *Questionnaire.* Item wording is ours. The three airline sub-driver items are an assumption: the paper mentions a cabin-quality item but does not list it.
  - *Scale of Table 4.* Whether Table 4 is on a standardised or a raw scale is not stated. We assume raw.
  - *Seed.* The seed was chosen among 30 candidates as the one closest to the CLV and Table 5 figures. All 30 retain 11 factors, and 27 give all-positive airline coefficients.

## 6. Exercises

1. **Read first.**
   - Read the model (pp. 113–116), the data and sampling section (p. 117) and Appendix A.
   - Before opening the files, write down how you would turn the answers to Q3 and Q4 (Appendix B) into v<sub>ij</sub> and f<sub>i</sub>. What does the paper leave unsaid?
2. **Build the sample.**
   - Reproduce the three recruitment funnels and the demographic means on p. 117.
   - Then write cleaning rules that leave 96 usable airline questionnaires (p. 120). Apply the same rules to the other industries. Are your rules defensible a priori, or reverse-engineered from "96"?
3. **Construct the variables and reproduce Table 2.**
   - Build the 17 airline variables (LAST, the value and brand ratings, and the centred relationship items).
   - Run the PCA with the .5 cutoff and varimax, and compare your loadings with Table 2.
   - Repeat with the conventional cutoff of 1.0 (fn. 11). How many factors survive, and what happens to the driver coefficients?
4. **Estimate the main model and compare with Tables 3–4.**
   - Fit the fractional logit on the factors and map back with β = A\*γ\*.
   - Compare signs with Table 4. Compare your standard errors from Eq. A8 with the paper's: are all drivers still significant?
   - Fit the logit directly on the 17 variables. Which estimates change sign, and why did the authors use principal components (p. 116)?
   - Test brand-specific constants (p. 118, fn. 12).
5. **Push further: CLV and ROI.**
   - Compute CLV for every respondent and brand (Eq. 5; for T > 15 see the CLV row in Section 3). If you use the shortcut of Eqs. A10–A11, check it against the full sum. Reproduce Figures 2–4 and the lost-for-good comparison (p. 121).
   - Project customer equity and compare it with the focal airline's market value.
   - Evaluate the four scenarios of Table 5. Then redo the cabin scenario three ways: with the shift applied straight to `v_quality`, with the conservative coefficient (Eq. 9; Section 5 says why its sign differs from the paper's), and with K<sub>j</sub>-calibrated probabilities.
   - How fragile is each ROI to your choices for the spend and frequency categories?
6. **Boxes and arrows.**
   - Redraw Figure 1 (p. 112), the chain from a marketing investment to driver ratings, attraction and retention, CLV, customer equity and ROI.
   - Label every box with the column(s) or computed quantity that measures it in these files.
   - Mark where the cross-sectional survey forces an assumption that panel data would remove (p. 115).

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy`, `pandas` and a copy of the whole repository, because it imports `common/msdata.py`. It overwrites `data/` and `DATA_DICTIONARY.md`.
