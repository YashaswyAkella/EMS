# Akella, Kopalle, Noble, Nordfält & Grewal (2026): The Impact of Interdepartmental Distance on Joint Sales in Retail Stores

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Akella, L. Y., Kopalle, P. K., Noble, S. M., Nordfält, J., & Grewal, D. (2026). The impact of interdepartmental distance on joint sales in retail stores. *Journal of Marketing*, online first, 1–22. https://doi.org/10.1177/00222429261419762 |
| **Course block** | Innovation (Sessions 7–8) |
| **Paper type** | Empirical: secondary panel data (store blueprints plus weekly department sales), followed by an online experiment |
| **Unit of analysis in the paper** | Study 1: store × department pair × week (N = 1,117,477). Study 2: participant × department pair (199 × 5) |
| **Raw files here** | 10 CSV files, 146,977 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

Page numbers below are the printed pages of the online-first PDF (pp. 1–22).

## 1. What the methodology section says about the data

Paraphrased, with pointers so that you have to open the paper:

- **Data sources, Study 1 (p. 8):** a Swedish grocery chain (not named) supplied weekly sales at the department and category levels for 64 stores. The authors also obtained each store's blueprint, which shows the entrance, the exit and where every department sits; department locations did not change during the study window. The blueprints also show each department's layout, which the authors classify as racetrack (loop), grid or free flow (definitions on p. 7, Figure 3), and how many categories each department carries. The department list is in Web Appendix A, which is not part of the article; store-manager interviews are in Web Appendix B (pp. 2, 9).
- **What the sales data are:** weekly department sales, not shopping baskets or loyalty-card transactions. *Joint sales* is the sum of the two departments' weekly sales in SEK (p. 8; Table 2).
- **Coding the blueprints (p. 8):** two authors trained eight research assistants, who extracted the distances from all 64 blueprints. One author checked the assistants' work and the second author checked it again; agreement between the two authors was above .9. Plan measurements were then scaled to real distances.
- **Sample frame and period (p. 8; Table 2):** 52 weeks (the calendar period is not reported); 64 stores, each either a *larger supermarket* (near residential areas, ample parking, 12,000–19,000 SKUs) or a *smaller supermarket* (7,000–11,000 SKUs). Each store has between 25 and 28 departments. Page 14 mentions that 32 of the stores are larger supermarkets.
- **Unit and final sample (p. 8; Tables 5–6):** every distinct pair of departments in a store in a week; more than a million observations, N = 1,117,477 in Tables 5 and 6.
- **Key measures (Table 2; pp. 8–9):** joint sales (SEK); interdepartmental distance (IDD, metres between department midpoints); the instrument *theta* (the angle between the two midpoints with the entrance as the vertex, in radians; Figure 4); *Layout* (1 if the two layouts differ); *Variety* (the absolute difference in the number of categories, with categories identified from the sales data; every store has the same number of categories in a given department); *Size* (larger = 1); *Locations* (the distance from the entrance to every other department); store dummies (64) and week dummies (52).
- **Identification and model (pp. 9–10):** IDD may be endogenous because managers place departments. The authors use a control function (Petrin & Train 2010), instrumenting IDD with theta and IDD² with theta² (Equations 1a–1b), and add both first-stage residuals to Equation 2. The correlation between IDD and theta is .597, and between joint sales and theta −.004 (p. 9). Equation 2 is a random-effects panel model on the store-pair effect α_ijs, chosen with a Wu–Hausman test (p = .1417) and a Breusch–Pagan test (p < .01), and it includes store dummies (p. 10).
- **Results reported (pp. 10–11):** correlations (Table 3), descriptive statistics (Table 4), first stages (Table 5; theta 14.481, theta² 299.367, each F with 24 numerator df), the full model (Table 6), a U-test turning point at 23.76 m (p. 10, footnote 1) and elasticities (p. 11). Robustness checks (p. 12; Table 7; Web Appendices C–D) include benchmark models, VIFs, adding interactions one at a time, and a random 50% sample to deal with the fact that joint sales are fully dependent.
- **Layout optimisation (pp. 12–15):** Equations 5–7, a Size × IDD interaction (Web Appendix F), the BARON solver, and mean department areas in the larger stores (p. 14: department 17 bread 146.33 m², 20 manual deli 32.6 m², 21 fish 31.44 m²).
- **Study 2 (pp. 15–18; Table 8; footnotes 2–5):** 200 Prolific participants, one of whom failed an instructed-response attention check, leaving 199 (mean age 43.02, range 18–79; 48.7% women, 50.3% men, 1% preferred not to say). Each participant saw a store map with five highlighted pairs, all involving map Department 5 (the order of presentation is not reported; participants could not skip or go back), and for each pair rated the likelihood of buying from both departments (1–7) and whether the departments are substitutes (1) or unrelated (9). The analyses are repeated-measures ANOVAs with Huynh–Feldt corrections, polynomial contrasts, LSD pairwise comparisons, and within-subject mediation in MEMORE with 5,000 bootstrap samples.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/s1_dept_week_sales.csv` | Retailer's weekly sales extract by department line | store × week × line × delivery | 98,189 |
| `data/s1_category_week_sales_sample.csv` | Retailer's weekly category-level extract, **4 of 52 weeks** (weeks 10–13) | store × week × category with sales | 43,134 |
| `data/s1_department_master.csv` | Department list: retailer line codes ↔ study department numbers | line code | 31 |
| `data/s1_category_master.csv` | Category hierarchy | category | 173 |
| `data/s1_stores.csv` | Store list with format (Table 2) | store | 64 |
| `data/s1_blueprints.csv` | Blueprint coding sheet: drawing scale, outline, entrance, exit, coder | store | 64 |
| `data/s1_blueprint_departments.csv` | Blueprint coding sheet: department midpoints (plan mm), layout, categories, area | store × department | 1,696 |
| `data/s1_blueprint_checks.csv` | The two authors' re-measurements of every midpoint | store × department × verifier | 3,392 |
| `data/s2_store_map.csv` | The map shown to Study 2 participants (Figure 7) | map department | 34 |
| `data/s2_responses.csv` | Online-panel survey export | participant | 200 |

```mermaid
flowchart LR
  SW[s1_dept_week_sales] -->|latest delivery, departments only| DS[department-week sales]
  DM[s1_department_master] --> DS
  DS --> JS[Joint sales: S_i + S_j per store-week]
  BP[s1_blueprints] --> GEO[midpoints and entrance in metres]
  BD[s1_blueprint_departments] --> GEO
  CK[s1_blueprint_checks] --> GEO
  GEO --> IDD[IDD and IDD squared]
  GEO --> TH[theta and theta squared]
  GEO --> LOC[Locations of other departments]
  BD --> LAY[Layout: nonidentical]
  CS[s1_category_week_sales_sample] --> VAR[Variety differential]
  CM[s1_category_master] --> VAR
  ST[s1_stores] --> SIZE[Size]
  TH --> FS[(First stages: Eqs 1a-1b, Table 5)]
  LOC --> FS
  IDD --> FS
  FS --> RES[control-function residuals]
  JS --> M2[(Equation 2: Table 6)]
  IDD --> M2
  LAY --> M2
  VAR --> M2
  SIZE --> M2
  LOC --> M2
  RES --> M2
  MAP[s2_store_map] --> ORD[distance order of the five pairs]
  RESP[s2_responses] --> AN[(RM-ANOVA, contrasts, MEMORE: Table 8)]
  ORD --> AN
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Department-week sales | In `s1_dept_week_sales`, keep `delivery` 2 where a store-week was re-delivered. Merge `dept_code` with `s1_department_master` and drop the `non-merchandise` lines. | p. 8 |
| Joint sales (JS) | For every store-week, form all unordered pairs of departments that have sales that week and add their sales: JS = S_i + S_j (SEK). Your panel should have 1,117,477 rows. | p. 8; Table 2; Tables 5–6 (N) |
| Department midpoints (m) | Parse `drawing_scale` (1:200 means 1 mm on the plan = 0.2 m). Where `s1_blueprint_checks` marks a department `corrected`, replace the assistant's coordinates with the verifiers' (average the two authors). Convert mm on the plan to metres. | p. 8 |
| IDD, IDD² | Euclidean distance between the two midpoints in metres, and its square. | Table 2 |
| theta, theta² | Angle at the entrance between the vectors entrance→midpoint i and entrance→midpoint j: arccos of the normalised dot product (0 to π radians). | Table 2; Figure 4; p. 9 |
| Locations | Distance from the entrance to each department's midpoint. For pair (i, j), use the locations of the *other* departments (see Exercise 2 on how many there can be). | pp. 8–9; Tables 5–6 |
| Layout | Harmonise `layout_raw` to racetrack / grid / free flow; Layout = 1 if the two departments' layouts differ. | pp. 7–8; Table 2 |
| Variety | Count distinct `category_code`s per department in the category sample (via `s1_category_master`); Variety = absolute difference between the two departments. Cross-check with `n_categories_plan`. | p. 8; Table 2 |
| Size | 1 if `store_format` is "Larger supermarket". | Table 2 |
| First stages | IDD on theta and locations; IDD² on theta² and locations (pooled OLS on the pair-week panel); keep the residuals. | Eqs. 1a–1b; Table 5 |
| Full model | JS on IDD, IDD², Layout, Layout × IDD, Variety, Variety × IDD, both residuals, locations, Size, store and week dummies, with a random effect for each store-pair. | Eq. 2; Table 6 |
| Turning point | −β_IDD / (2 β_IDD²), and the Lind–Mehlum U-test. | p. 10; footnote 1 |
| Study 2 pair order | Distance from map Department 5 to Departments 3, 6, 15, 24 and 33 in `s2_store_map`. | p. 16; Figure 7 |
| Study 2 outcomes | Drop the failed attention check, reshape `buy_5_k` and `subunrel_5_k` to long format, order pairs by distance, then run the repeated-measures ANOVAs, contrasts, LSD tests and MEMORE mediation (focal pair 5 & 6). | pp. 16–18; Table 8 |

## 4. Raw-data quirks you will have to handle

- **Re-delivered weeks.** Four stores re-sent three weeks each with corrected figures (`delivery` = 2). The first delivery for those store-weeks contains wrong values, so keep the latest delivery; 351 store-week-line keys appear twice.
- **Non-merchandise lines.** Deposit refunds (negative), carrier bags, and gift cards and lottery sit in the same extract (codes D900–D920). They are not departments on the blueprints, so drop them before you form pairs.
- **Two numbering systems.** The sales extract uses the retailer's line codes (`D1xx`); the blueprint files use study department numbers 1–28. `s1_department_master` links the two.
- **Unbalanced panel.** Some department-weeks are missing because of refits or closed service counters (deli, fish and flowers close more often). A pair exists only in weeks when both departments have sales. Weeks around a closure can be partial, with very low sales.
- **Plan units.** Coordinates are millimetres on the drawing, with an origin at the lower-left corner of the store outline. Drawing scales differ by store and are written in several ways ("1:200", "1 : 200", "1/250").
- **Coding errors.** About 3% of the assistants' midpoints are wrong (x and y swapped, or a 100 mm slip). The authors' checks flag these rows as `corrected`; the two authors agree closely with each other.
- **Layout spellings.** "racetrack", "Race-track", "RT", "loop", "grid", "GRID", "grid " (with a trailing space), "Free-flow", "FF" and so on.
- **Missing category counts.** `n_categories_plan` is blank for about 8% of departments (illegible on the plan). Build Variety from the sales data, as the paper does.
- **Sparse category file.** A category with no sales in a store-week has no row. Count categories over the whole file, not within one store-week. Category sales add up to the department's (corrected) sales.
- **Shared fixtures.** Some departments sit back to back on one fixture, so IDD can be almost 0 m.
- **Relative weeks.** Weeks are numbered 1–52 because the paper does not give the calendar period; seasonality (holiday peaks, summer drinks) is in the data, which is why the paper uses week dummies.
- **Study 2.** Map numbers are not Study 1 department numbers. The export is wide, and its columns follow the order in which the text lists the pairs (5&3, 5&6, 5&15, 5&24, 5&33), not distance order. One participant failed the attention check.

## 5. How the synthetic data were calibrated

All checks below were run on variables built from these CSV files only, following Section 3.

- **Matched to the paper:**
  - Design: 64 stores (32 larger), 52 weeks, 25–28 departments per store, 8 coders, the SKU ranges in Table 2, and exactly **1,117,477** pair-weeks. The mean areas of departments 17, 20 and 21 in the larger stores equal the values on p. 14.
  - Table 4 (synthetic vs paper):
    - JS mean 141.6k vs 142.3k; SD 126k vs 117k
    - IDD mean 21.09 vs 21.18; SD 11.6 vs 12.1; max 82.9 vs 84.2
    - theta mean .66 vs .635; SD .52 vs .547
    - Layout .442 vs .434
    - Variety mean 4.66 vs 4.78; SD 4.82 vs 4.81; max 23 vs 23
    - Size .490 vs .490
  - Table 3, correlations with JS: IDD .155 (.172), theta −.002 (−.004), Layout .313 (.326), Variety .198 (.210), Size .386 (.375).
  - Table 5, first stages (pooled OLS, 24 regressors): theta 12.9 (14.5), constant −7.3 (−7.8); theta² 269 (299), constant −649 (−678).
  - Table 6, all eight signs. Equation 2 was estimated as a between regression on store-pair means with store dummies and 23 location controls (weighted by weeks), which is close to random effects when every regressor is time-invariant:
    - IDD 1,109 (1,144), IDD² −23.7 (−24.1), turning point 23.4 m (23.76 m)
    - Layout 31,000 (49,900), Layout × IDD 491 (436)
    - Variety 1,487 (2,936), Variety × IDD 32 (70)
    - residual of IDD −1,662 (−872), residual of IDD² 9.9 (16.9; the weakest, t ≈ 2)
    - The signs hold in a random 50% of pairs.
  - Study 2:
    - Every Table 8 mean is exact to two decimals; the demographics match p. 16 and footnote 2.
    - Likelihood to buy: F(4, 792) = 124 with partial η² .38 (paper F = 116.91, η² .382).
    - Substitute–unrelated: F = 209 with η² .51 (paper 198.40, .500).
    - The linear and quadratic contrasts (approximately) and the LSD significance pattern on pp. 16–17 are reproduced.
    - Indirect effects (focal pair 5&6) are positive for all four comparisons. The confidence intervals exclude zero for 5&3 and 5&33 and include it for 5&24, as in Table 8.
- **Built-in relationships (direction only):**
  - Weekly sales of a department rise with store scale (larger stores sell more), the department's type and its store-specific popularity. Grid departments sell less the deeper they sit in the store; racetrack and free-flow departments act as destinations.
  - **Cross-department shopping.** A department gains from partner departments at moderate distances and loses from very close ones (substitutes) and very distant ones (unrelated): an inverted U that peaks at 20 m (H1). The gain grows with distance faster when the two layouts differ (H2) and when the category gap is larger (H3).
  - **Endogeneity.** Synthetic managers moved popular departments radially towards the entrance. This makes IDD correlate with unobserved popularity, while the angle theta is left untouched (a valid instrument by construction).
  - Joint sales are sums of department sales, so every department's sales enter n − 1 pairs in the same store-week.
  - Study 2: the likelihood of buying from both departments is an inverted U in distance, and perceived unrelatedness rises with distance. Within a person, rating a pair as more unrelated goes with a lower likelihood of buying from both, except for the 5&24 pair (assumed, to mimic its null indirect effect).
- **Not matched / simplified / assumed:**
  - **Departments.** Numbering is assumed except 17, 20 and 21 (p. 14); names come from the Figure 5 labels. Which departments are optional, their zones, layouts and areas (other than 17, 20 and 21), the store dimensions and the entrance positions are all assumptions. Category names are generic grocery categories.
  - **Store size.** Larger stores were given slightly fewer departments, so that Size has the paper's mean of .490 with 32 of 64 stores larger.
  - **Locations control.** It is coded as the distances of the 23 departments present in every store, set to 0 for the pair's own departments. This is our reading of the 24 numerator df in Table 5 (assumed).
  - **Calendar and money.** Weeks are relative, seasonality is assumed, and the store sales scale is calibrated only to the JS mean. The JS maximum (1.48M vs 1.053M SEK) and minimum (4.1k vs 735 SEK) are not matched. The IDD–theta correlation is lower (.50 vs .597).
  - **Category data.** Only a 4-week category sample is shipped (the paper has 52 weeks), to keep the folder small.
  - **Not targeted.** The Size coefficient, the p. 15 revenue figures, the optimisation and the Web Appendix B interviews are not reproduced.
  - **Study 2 map and design.** The layout of the map and the labels of the 27 unused map departments are assumed. The synthetic sample gives 199 complete cases for both ANOVAs. Huynh–Feldt corrections are milder here (ε ≈ .95 and .83, against .79 for both in the paper).

## 6. Exercises

1. **Read first.** Read the Data and Variable Construction sections of Study 1 (p. 8), Table 2 and Figure 4. For each construct, write down the raw source and the operation that turns it into a variable. Joint sales is built from weekly department sales (S_i + S_j): discuss what this measure captures, how the authors handle the dependence among pair-weeks (p. 12, random 50% sample), and how the measure enters the layout optimisation (Equation 5c, p. 12).
2. **Build the sample.** Apply the steps in Section 3 and check that you get N = 1,117,477 pair-weeks. The Locations control can be coded in more than one way when stores have 25 to 28 departments. Code at least two alternatives (for example, the 23 departments common to all stores, or each store's other departments sorted by distance) and see whether Table 5 or Table 6 changes.
3. **Construct the variables** and reproduce Tables 3 and 4. Also compute the reliability between the two authors' measurements (p. 8 reports above .9): correlate the IDDs implied by Author A's and Author B's coordinates. Compare `n_categories_plan` with your sales-based category counts. Which of the paper's correlations do you match, and why might yours differ?
4. **Estimate the main model.** Run the first stages (Eqs. 1a–1b; Table 5) and Equation 2 (Table 6), and compare signs.
   - Compare random effects with a between regression on store-pair means, for example with `linearmodels` RandomEffects on a subsample against OLS on pair means. When do the two coincide?
   - For each regressor, note whether it varies over weeks, across store-pairs or across stores, and discuss which source of variation identifies its coefficient.
   - Compute the turning point −β_IDD / (2 β_IDD²) and run a Lind–Mehlum U-test (p. 10, footnote 1).
   - As a robustness check, re-estimate with standard errors clustered by store (64 clusters), and relate it to the authors' random 50% sample (p. 12).
5. **Push further.**
   - (a) **Elasticities.** Write down ∂JS/∂IDD and ∂JS/∂Variety for Equation 2, evaluate both elasticities at the Table 4 means with your estimates, and interpret them for a store manager.
   - (b) **Instrument.** Follow the authors' argument for theta: departments lie on concentric arcs around the entrance (p. 9), and managers move *individual* departments (p. 9; Web Appendix B). Then check whether theta predicts JS once IDD and the locations are controlled for.
   - (c) **Study 2.** Reproduce Table 8 and the repeated-measures F-tests on pp. 16–17, including the Huynh–Feldt corrections (footnotes 3 and 5) and the polynomial contrasts.
6. **Boxes and arrows.** Draw the conceptual model (Figure 1, p. 3) and label each box and arrow with the column(s) that measure it: IDD, Layout, Variety, joint sales and the controls from Study 1, and the perceived substitute–unrelated mediator from Study 2. Mark which arrows Study 1 can test and which only Study 2 can.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root). It runs in a few seconds and writes about 3.5 MB.
