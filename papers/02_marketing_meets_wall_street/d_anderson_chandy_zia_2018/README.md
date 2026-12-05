# Anderson, Chandy & Zia (2018): Pathways to Profits

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Anderson, S. J., Chandy, R., & Zia, B. (2018). Pathways to profits: The impact of marketing vs. finance skills on business performance. *Management Science, 64*(12), 5559–5583. https://doi.org/10.1287/mnsc.2017.2920 |
| **Course block** | Marketing Meets Wall Street / Influencer Marketing (Sessions 3–4) |
| **Paper type** | Field experiment: three-arm randomised controlled trial (screening survey, paper baseline, training records, two electronic follow-up surveys) |
| **Unit of analysis in the paper** | Small business in Cape Town: 852 randomised (266 finance, 270 marketing, 316 control); outcomes for operating businesses at midline (588, six months) and end line (476, twelve months) |
| **Raw files here** | 10 CSV files, 27,736 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

Page numbers are journal pages.

- **Design (p. 5563):** two treatment arms (a ten-week finance course and a ten-week marketing course) and a control arm that was surveyed in the same way and promised the training after 18 months. Hypotheses: H1–H2 on p. 5562 (marketing skills raise profits through growth-focused practices, finance skills through efficiency-focused ones), H3–H4 on p. 5563 (marketing helps owners with narrow prior exposure most; finance helps more established businesses most).
- **Stage 1, recruiting (pp. 5563–5564):** twelve research assistants spent ten weeks from July 2012 approaching about 10,000 businesses that operate from a physical structure (no street stands or carts) and collected 2,168 short recruiting surveys. Using the financial answers and the open-ended descriptions, the team dropped 116 businesses that were not operating and 101 records that were duplicates, incomplete or inconsistent (for example, the respondent was not the owner). Sampling frame: 1,951 businesses.
- **Stages 2–3, screening and registration (p. 5564):** the frame was ranked on a composite of education, years in operation, registration, motivation and commitment plus the interviewer's impressions (aspirations, English, literacy, numeracy); the weights are not reported. From September 2012 the top 1,500 were invited by phone to a registration session; 852 came, signed for their scholarship letter and completed the baseline, which the training partner ran on paper (endnote 5, p. 5581).
- **Randomisation (p. 5564):** by computer after the baseline, stratified on gender, education, firm size and formal registration; capacity was 13 classes of about 20 per course; finance and marketing classes met on different days and participants were not told about the other course.
- **Training (pp. 5564–5566):** ten modules of one four-hour class per week plus homework, October–December 2012; a certificate needs at least six modules.
- **Follow-ups (p. 5564; Figure 1, p. 5565):** midline in May–June 2013 (670 interviewed, 82 closed, 588 operating) and end line in October–November 2013 (611 interviewed, 135 closed, 476 operating), by an independent survey firm with an electronic tool (endnote 5).
- **Measures (pp. 5566–5567):** last month's sales come from three anchors (simple recall; the average of the best and worst of the last six months; a typical day last week scaled up to a month) followed by a final estimate; costs are the sum of 12 categories, each with sub-questions that could be answered per day or per week and were converted to a month by the tool; profit is asked as a simple recall question and is also computed by the tool as sales minus costs, shown on a summary page where respondents could revise any line.
- **Model (Eq. 1, p. 5567):** intention-to-treat OLS of each outcome on the two arm dummies, baseline controls (gender, age, children, race and origin, education, years in operation, hours worked, type of premises, employees, registration, 16 industry dummies) and the baseline value of the outcome, with robust standard errors. ATT estimates are in the online appendix.
- **Results used here:** Table 1 (p. 5568, balance), Table 2 (p. 5569, attendance), Tables 3–4 (p. 5570, attrition and survival), Tables 5–8 (pp. 5571–5573, profits, sales, employees, costs and output–input ratio), Tables 9–10 (p. 5575, practices, midline only), Tables 11–12 (pp. 5577–5578, heterogeneity), spillover distances (p. 5578).

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/recruitment_survey.csv` | Door-to-door recruiting survey, before any cleaning | survey (visit) | 2,168 |
| `data/invitation_log.csv` | Invitation calls and registration sessions | invited business | 1,500 |
| `data/baseline_survey.csv` | Paper baseline form filled in at registration | business in the experiment | 852 |
| `data/randomization.csv` | Randomisation output: stratum, arm, class | business | 852 |
| `data/training_sessions.csv` | Class schedule of the training partner | class × module | 260 |
| `data/training_attendance.csv` | Class sign-in registers | signature | 2,855 |
| `data/training_evaluation.csv` | Tests, instructor scores, feedback forms, certificates | participant who attended | 437 |
| `data/followup_survey.csv` | Electronic midline and end-line surveys: visit outcome, sales anchors, profits, workers | business × round | 1,704 |
| `data/followup_cost_items.csv` | Cost sections of the electronic survey tool | business × round × cost component | 16,520 |
| `data/midline_practices.csv` | Business-practice module of the midline survey (30 yes/no items) | business operating at midline | 588 |

```mermaid
flowchart LR
  RS["recruitment_survey"] --> FR["frame of 1,951"]
  FR --> SC["screening composite: top 1,500"]
  IL["invitation_log"] --> SC
  SC --> BS["baseline_survey (852)"]
  BS --> X["controls, baseline outcomes, exposure and establishment composites"]
  RA["randomization"] --> T["Finance and Marketing dummies"]
  TS["training_sessions"] --> AT["attendance, certificates, distance (Table 2)"]
  TA["training_attendance"] --> AT
  TE["training_evaluation"] --> AT
  FS["followup_survey"] --> SV["attrition and survival (Tables 3-4)"]
  FS --> Y["sales, profits, employees"]
  CI["followup_cost_items"] --> C["monthly costs, output-input ratio"]
  C --> Y
  MP["midline_practices"] --> P["practice scores"]
  T --> M[("Eq. 1 ITT OLS, robust SE: Tables 5-8")]
  X --> M
  Y --> M
  C --> M
  T --> M2[("Eq. 1 without baseline outcome: Tables 9-10")]
  P --> M2
  X --> H[("Eq. 1 plus arm x above-median composite: Tables 11-12")]
  T --> H
  Y --> H
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Sampling frame (1,951) | In `recruitment_survey`: drop non-operating businesses (zero sales and zero customers; the description says they are not trading), repeat visits (same `contact_key`; keep the first), forms missing a screening answer, and respondents who are not an owner or co-owner | pp. 5563–5564 |
| Invited list (1,500) | Standardise the nine screening answers within the frame, combine them, rank, keep the top 1,500; compare with `invitation_log.invite_rank` | p. 5564 |
| Treatment dummies | `randomization.arm`; `stratum` holds the four stratification variables | p. 5564 |
| Baseline controls | From `baseline_survey`: female; age = 2012 − `birth_year`; children; race; foreign = `nationality` not South Africa; education; years in operation from `start_year`/`start_month` to the September 2012 baseline; weekly hours = `hours_per_day` × `days_per_week`; `structure_type`; employees = `n_fulltime` + `n_parttime`; registered; `industry` dummies | p. 5567; Table 1 |
| Attendance and certificates | Unique business × module pairs in `training_attendance` (a make-up session in another class counts for its module); any module; six or more modules; compare with `certificate_issued` | p. 5564; Table 2 |
| Distance to training (miles) | Euclidean distance from `x_km`, `y_km` to the venue of the assigned class, divided by 1.609 | Table 2 |
| Attrition and survival | Present = `interview_status` is "Completed"; operating among those interviewed | Tables 3–4 |
| Total monthly costs | Convert each `amount` to a month (per day: × days open per week × 52/12; per week: × 52/12) and sum over components; `profit_final` should equal `sales_final` minus this sum | p. 5566; Table 8 |
| Sales | Simple recall = `sales_recall`; anchored and adjusted = `sales_final`; composite = their average | p. 5566; Table 6 |
| Profits | Simple recall = `profit_recall` (end line only); anchored and adjusted = `profit_final`; composite = average of the two (midline: anchored only); IHS = asinh(`profit_final`) | pp. 5566–5567; Table 5 |
| Winsorising | 1% and 99% within round for sales, profits, costs and the output–input ratio | Notes to Tables 5–8 |
| Employees | Full-time, part-time and total = full-time + ½ part-time | Table 7 |
| Output–input ratio | Final sales ÷ (supplies and materials + energy) per the notes to Table 8; the text on p. 5574 mentions stock, materials and capital instead | p. 5574; Table 8 |
| Practice scores | Share of "yes" among the five items of each sub-area (`fin_trk_*`, `fin_ana_*`, `fin_pln_*`, `mkt_res_*`, `mkt_tac_*`, `mkt_sal_*`) and among all 15 finance or 15 marketing items | p. 5575; Tables 9–10 |
| Exposure composite | Previous salaried jobs, size of the firm of the longest job, its number of products, years lived outside the province, languages; normalise each to 0–1, average, split at the median | p. 5576; endnote 14; Table 11 |
| Establishment composite | Employees, start-up capital, registered, independent store, baseline sales, business age; same steps | p. 5576; Table 12 |
| Spillover distance | For each treated business, distance to the nearest control business | p. 5578 |

## 4. Raw-data quirks you will have to handle

- **The recruiting file is uncleaned.** It holds all 2,168 surveys: 116 non-operating businesses, 40 repeat visits by a second RA (same `contact_key`, slightly different answers), 35 forms with a missing screening answer and 26 respondents who are employees or relatives. The paper reports only "116" and "101"; the split of the 101 is ours. Missing answers to questions that are not used for screening (sales, customers, workers) do not remove a business.
- **Registration is not the baseline.** 875 invited businesses came to a session, but 23 did not finish the form and are not in the experiment.
- **The baseline is a paper form.** Start-up capital is free text ("R 25 000", "25k", "R25,000.00", "don't know"); age, business age and weekly hours must be computed; the size of the longest-held job's firm is a bracket; baseline sales, costs and profits are single questions and are missing for about 4% of businesses.
- **Baseline and follow-up outcomes are measured differently.** The baseline has one question each for sales, costs and profit; the follow-ups use the anchoring tool. Equation 1 needs a baseline outcome for every dependent variable, including the anchored ones and the output–input ratio, which the baseline cannot supply exactly. Decide (and report) what you use, and how you treat missing baseline values.
- **Registers are signatures, not attendance.** Some participants signed in at a make-up session of another class of the same course, and 30 signatures are exact duplicates.
- **Follow-up file covers everyone.** Each of the 852 businesses has a midline and an end-line row. Outcomes are filled only for interviewed businesses that still operate; `closure_reason` only for closed ones.
- **Costs are entered per day, week or month,** and components with no spending are absent (treat as zero). The conversion factor for daily items is an assumption (days open per week × 52/12); try 30 days per month and see what happens.
- **Respondents revise at the summary page.** About 23% of operating business-rounds have `profit_first_pass` different from `profit_final`, mostly when the first pass was negative. The cost items and `sales_final` are the revised values. About 9% of final profits are still negative.
- **Practice answers include "don't know"** (code 8, about 2% of answers).
- **The paper is not internally consistent in places.** The exposure item on years away is labelled "outside current state/province" (Table 1), "in other cities" (Table 11) and "outside one's own hometown" (p. 5576). Columns 3 and 5 of Table 11 report identical estimates. The notes to Table 10 refer to finance practices. The control-group mean of total employees in Table 7 equals neither full-time + ½ part-time nor full-time + part-time from columns 1–4. The 2.99 "employees at the longest-held job" in Table 1 looks like a bracket code, not a head count.
- **Coordinates are a synthetic kilometre grid,** not real locations.

## 5. How the synthetic data were calibrated

- **Matched to the paper (exact counts):** 2,168 surveys, 116 + 101 dropped, frame of 1,951, 1,500 invited, 852 in the baseline; arms of 266, 270 and 316; 13 classes per course, 10 modules each; 77% and 86% of the finance and marketing arms attended at least once, 67% and 73% got a certificate (Table 2); 670 and 611 interviewed, 588 and 476 operating, and the presence and survival shares by arm in Tables 3–4 (control: .807, .756, .873 and .855, .778).
- **Matched approximately** (our value [paper]). Table 1: female .45 [.45]; Black or Coloured .91 [.87]; foreign .10 [.12]; matric or more .67 [.67]; age 38.1 [38.0]; children 1.89 [1.94]; previous jobs 1.70 [1.67]; longest-job firm size, bracket code 2.87 [2.99]; products there 1.75 [1.92]; years outside the province 7.1 [7.5]; languages 2.68 [2.67]; registered .42 [.42]; independent store .41 [.42]; business age 4.8 [5.1]; employees 2.40 [2.40]; weekly hours 52.7 [53.2]; formal credit .05 [.06]; start-up capital mean R28,700 [R31,800], SD R193,000 [R203,000]. Table 2: modules among attendees 6.5 [6.45]; distance 4.98 miles [4.98]; feedback scores, willingness to pay (R949 [R961]) and pre/post test scores within about 0.4 points. Control-group means: anchored profits 7,660 / 8,610 [6,140 / 7,850]; anchored sales 21,130 / 21,580 [20,230 / 21,270]; costs 13,070 / 12,630 [13,930 / 13,430]; practice scores .32 finance, .50 marketing [.29, .51]. Nearest-control distance 1.19 km [1.16 km].
- **Built-in relationships (direction only):** marketing training raises sales, stock purchases and part-time staff, most for owners with narrow prior exposure, so costs rise too; finance training trims supplies and energy and stock at midline, raises loan repayments and efficiency, and raises sales mainly in more established businesses; profit effects are small at midline and larger at end line; each course raises its own practices with some cross-learning. Neither course changes survival or response beyond the counts above.
- **Our check** (Eq. 1 with the controls listed above, baseline outcome median-imputed with a missing dummy, HC1 standard errors; paper in brackets):

| Outcome | Finance | Marketing |
|---|---|---|
| Profit, anchored, midline (Table 5, col. 3) | +2,110 [+1,647] | +1,459 [+1,469] |
| Profit, anchored, end line (col. 4) | +3,100 [+2,836] | +5,596 [+3,433] |
| Profit, recall, end line (col. 2) | +1,129 [+2,577] | +4,842 [+4,638] |
| Profit, composite, end line (col. 6) | +2,115 [+2,707] | +5,219 [+4,035] |
| Sales, anchored, midline (Table 6, col. 3) | +1,109 [+803] | +1,156 [+3,714] |
| Sales, anchored, end line (col. 4) | +5,248 [+5,334] | +11,414 [+13,421] |
| Total employees, end line (Table 7, col. 6) | +0.4 [+0.44] | +0.5 [+1.18] |
| Costs, midline (Table 8, col. 1) | −1,512 [−1,639] | +1,060 [+1,735] |
| Costs, end line (col. 2) | +624 [+2,280] | +5,775 [+8,814] |
| Output–input ratio, end line (col. 4) | +1.5 [+3.46] | +0.2 [+1.48] |
| All finance practices (Table 9, col. 4) | +.091 [+.118] | +.020 [+.032] |
| All marketing practices (Table 10, col. 4) | +.034 [+.047] | +.074 [+.084] |
| Arm × above-median exposure (Table 11, col. 6) | −1,551 [−1,141] | −4,981 [−5,340] |
| Arm × above-median establishment (Table 12, col. 7) | +5,018 [+5,217] | +2,630 [+3,205] |

  The two heterogeneity rows use percentile ranks as the 0–1 normalisation; min–max normalisation gives the same signs but is pulled around by start-up-capital outliers. Over 30 seeds of the generator, the signs of end-line profits and sales (both arms), marketing's cost increases, finance's midline cost cut, the own-course practice effects and the two key interactions held in 29–30 of 30 draws, and marketing beat finance on end-line sales and costs in all 30. Signs that the paper also reports as insignificant are fragile here: finance on midline sales and end-line employees (23/30), marketing on the output–input ratio (23/30), IHS profits at midline, full-time employees.
- **Not matched / simplified (assumed):** effect sizes are only roughly tuned (marketing's end-line profit effect is too large, its employee and output–input effects too small); the screening weights (equal-weighted z-scores, with years in operation in logs, reproduce the invited list exactly); the split of the 101 dropped records; the stratification cells; survey wording, cost components, wage levels and conversion factors; the random baseline imbalance in business age (Table 1) and the arm difference in distance (Table 2) are not reproduced.

## 6. Exercises

1. **Read first.** Read Section 3.1 and Figure 1 (pp. 5563–5565) and list every filter with the N after it. Then read Section 3.3 (pp. 5566–5567) and draw the survey tool's flow for sales, costs and profits. Which numbers in `followup_survey` are typed by the respondent and which are computed by the tool?
2. **Build the sample.** Rebuild the frame of 1,951 from `recruitment_survey` and the list of 1,500 from the ingredients named on p. 5564. Try two different weightings: how many invited businesses change? Then reproduce Figure 1 and Tables 3–4, and the three bounding exercises described on pp. 5569–5570 for end-line profits.
3. **Construct the variables and reproduce Tables 1–2** (pp. 5568–5569): parse start-up capital, compute ages and hours, code the firm-size bracket, deduplicate the registers. Which Table 1 entries can you match only after guessing a coding rule?
4. **Estimate Eq. 1** (p. 5567) for profits, sales, employees and costs (Tables 5–8) and compare signs. Then change one choice at a time: no baseline outcome; 30-day instead of 52/12-week months; full-time + part-time instead of full-time + ½ part-time; the output–input denominator from the text (p. 5574) instead of the table notes. Which conclusions move?
5. **Pathways.** Break costs into the 12 categories (the paper's Online Appendix Table 4 is summarised on p. 5574) and estimate Eq. 1 for each. Do marketing businesses spend more on stock and wages and finance businesses more on loan repayments? Add the practice scores (Tables 9–10). Does the evidence support "growth" vs "efficiency" (H1–H2, p. 5562)?
6. **Push further and draw it.** (a) Build the exposure and establishment composites (p. 5576, endnote 14) with min–max and with rank normalisation and re-estimate Tables 11–12; explain why the two differ. (b) Estimate the ATT by instrumenting attendance (or six or more modules) with assignment, as the online appendix does (p. 5567), and discuss the exclusion restriction (endnote 8). (c) Draw the paper's model (course → practices → sales and costs → profits, moderated by exposure and establishment) and label every box with the file and column that measures it.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).
