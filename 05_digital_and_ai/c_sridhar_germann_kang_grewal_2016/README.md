# Sridhar, Germann, Kang & Grewal (2016): Relating Online, Regional, and National Advertising to Firm Value

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Sridhar, S., Germann, F., Kang, C., & Grewal, R. (2016). Relating online, regional, and national advertising to firm value. *Journal of Marketing, 80*(4), 39–55. https://doi.org/10.1509/jm.14.0231 |
| **Course block** | Digital and AI-Enabled Strategies (Sessions 9–10) |
| **Paper type** | Empirical: secondary panel data (Kantar Media Ad\$pender media spending merged with Compustat) |
| **Unit of analysis in the paper** | firm-year (manufacturing firms, 2001–2012) |
| **Raw files here** | 4 CSV files, 45,237 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

Paraphrased, with pointers to the journal's page numbers (pp. 39–55). Read the paper itself before using the files.

- **Data sources:** Kantar Media's Ad\$pender reports each firm's yearly media spending in 18 vehicles across television, radio, magazines, newspapers, the internet and outdoor (p. 43; footnote 4 on p. 41 lists them). Compustat's annual file supplies Tobin's q and the controls (pp. 43–44). A researcher typed each firm's Compustat name into Ad\$pender. A firm entered the data only when the two names matched exactly (fn. 5, p. 44). One robustness check adds a second set of excluded variables: yearly media-audience figures from the Pew Research Center's *State of the News Media* survey (fn. 7, p. 47).
- **Sample frame and period:** manufacturing firms (SIC 2000–3999). The authors argue that advertising matters more there than in agriculture, mining or construction (p. 43). The window is twelve years, 2001–2012 (p. 44).
- **Sample construction / filters:** the two sources were collected and merged by hand. Firms with fewer than three years of performance, advertising or control data were then removed (p. 44).
- **Final sample:** 662 firms and 6,970 firm-years (p. 44). The estimation tables report N = 6,914 (notes to Tables 4–5, pp. 49–50) and do not explain the difference. The bars of each histogram in Figure 2 (p. 47) add up to 151 four-digit SIC codes.
- **Descriptive facts worth checking against your build:**
  - average dollars per firm-year, budget shares and growth rates by media group (p. 44);
  - yearly spending paths (Figure 1, p. 46);
  - spending across SIC codes (Figure 2, p. 47);
  - means, SDs and correlations (Table 3, p. 48).
- **Model:** a panel model of q with a firm random intercept, year fixed effects and controls (eq. 3, p. 46). It is corrected for endogeneity with a control function, following Petrin and Train (2010) (pp. 46–47). The excluded variable is the average spending of the other firms in the same four-digit SIC (p. 47). The auxiliary regressions are eqs. 4a–c and the final model is eq. 5 (p. 48). Results:
  - Table 4 (p. 49);
  - Table 5, Models 1–4 (p. 50);
  - Table 6, Models 5–8 (p. 51);
  - elasticities in Table 7 (p. 52).
- **Key measures:** see Section 3 below.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/adspender_annual.csv` | Kantar Media Ad\$pender: yearly spending by parent company in 18 media vehicles, USD thousands, 2001–2012 | advertiser-calendar year (only years with measured spending) | 7,787 |
| `data/compustat_company.csv` | Compustat company header | firm: the advertisers plus every other Compustat firm in their SIC codes | 2,589 |
| `data/compustat_funda_annual.csv` | Compustat Fundamentals Annual, fiscal years 1996–2012, USD millions | firm-fiscal year | 34,849 |
| `data/media_audience_annual.csv` | Yearly media-audience indicators of the kind described in fn. 7 (synthetic values) | year | 12 |

```mermaid
flowchart LR
  AD["adspender_annual<br/>advertiser x calendar year<br/>18 media, USD thousands"] --> LINK["Name match<br/>advertiser = conm"]
  CO["compustat_company<br/>gvkey, conm, sic"] --> LINK
  LINK --> GRP["National, regional and online spending<br/>(sum the vehicles of each group)"]
  FA["compustat_funda_annual<br/>firm x fiscal year, USD millions"] --> INT["Advertising measures<br/>ln(1 + spending / sales)"]
  GRP --> INT
  FA --> Q["Tobin's q (eq. 1)"]
  FA --> CTRL["Total assets, total debt,<br/>financial leverage"]
  FA --> IND["Competitive intensity (1/HHI)<br/>and munificence by SIC-year"]
  CO --> IND
  INT --> PEER["Average of the other firms<br/>in the same SIC and year"]
  INT --> AUX[("Eqs. 4a-c: auxiliary regressions<br/>firm FE + year FE (Table 4)")]
  PEER --> AUX
  CTRL --> AUX
  IND --> AUX
  AUD["media_audience_annual<br/>(fn. 7 robustness only)"] -.-> AUX
  AUX --> RES["Three residuals<br/>(control function)"]
  Q --> M[("Eq. 5: firm random intercept + year FE<br/>(Table 5, Model 1)")]
  INT --> M
  CTRL --> M
  IND --> M
  RES --> M
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Linking the sources | There is no common key. Match `advertiser` (Ad\$pender) to `conm` (Compustat) by name, then bring in `sic` and the fiscal-year rows through `gvkey`. Ad\$pender's `year` is a calendar year and `fyear` is a fiscal year, so decide how to pair them | p. 44, fn. 5 |
| Sample | Manufacturing only (`sic` 2000–3999). Keep firm-years with q, all three advertising measures and all controls, and firms with at least three such years | pp. 43–44 |
| National advertising | Sum the eleven vehicles the paper calls national. Put the dollars in the same unit as `sale`, divide by sales and take ln(1 + ratio) | p. 44; Table 2 (p. 45); note to Table 3 (p. 48) |
| Regional advertising | The same with the six regional vehicles | p. 44; Tables 1–2 (pp. 42, 45) |
| Online advertising | The same with `internet` | p. 44 |
| Tobin's q | (MVE + PS + DEBT) / TA, with MVE = `prcc_f` × `csho`, PS = `pstkl` and TA = `at`. The paper describes DEBT only as the value of the firm's debt. The approximation it cites (Chung and Pruitt 1994) uses current liabilities minus current assets, plus inventories, plus long-term debt: `lct` − `act` + `invt` + `dltt` | eq. 1, p. 44 |
| Total assets | `at`, in USD millions as in Table 3 | p. 45; Table 3 |
| Total debt | Not defined in the paper; `dltt` + `dlc` is the obvious candidate | p. 45; Table 3 |
| Financial leverage | Not defined in the paper. Total debt over book equity (`ceq`) is consistent with Table 3's very large SD | p. 45; Table 3 |
| Industry competitive intensity | Reciprocal of the Herfindahl index of `sale` shares within each four-digit SIC and year, computed over **all** Compustat firms in the SIC, advertisers or not | p. 45 |
| Industry munificence | For each SIC and year t, regress total SIC sales on a time trend over t−5 … t−1, then divide the slope by mean SIC sales over the same years | p. 45 |
| Industry average spending (IND_NATIONAL, IND_REGIONAL, IND_ONLINE) | For each firm-year, the mean of the same advertising measure across the *other* firms in its four-digit SIC that year. Decide which firms count as "other firms", and whether to average dollars or intensities | p. 47; eqs. 4a–c (p. 48) |
| Auxiliary regressions | Regress each advertising measure on its industry average, the five controls, year dummies and firm fixed effects, and keep the residuals | eqs. 4a–c (p. 48); Table 4 (p. 49) |
| Main model | Regress q on the three measures, their three pairwise products, the controls, year dummies and the three residuals, with a firm random intercept (Model 1). Models 2–4 swap in firm fixed effects and/or drop the year effects; Model 5 drops the residuals | eqs. 3 and 5 (pp. 46, 48); Tables 5–6 (pp. 50–51) |
| Alternative excluded variables | Growth in the audience series of `media_audience_annual.csv` | fn. 7, p. 47 |

## 4. Raw-data quirks you will have to handle

- **Names are the only link, and they are spelled differently.**
  - Ad\$pender writes names in mixed case and Compustat in capitals, so a literal string comparison finds no matches at all.
  - A few advertisers also spell the legal form differently, for example "Corporation" where Compustat has CORP, or "Intl Inc" for INTERNATIONAL INC.
  - The paper's exact-match rule (fn. 5) loses those firms. Decide whether you follow it.
- **Units differ.** Ad\$pender is in USD thousands and Compustat in USD millions.
- **A blank is a zero; a missing row is not.**
  - A blank media cell means Ad\$pender measured no spending in that vehicle.
  - A year in which a firm does not appear in Ad\$pender at all has no row.
  - Filling those years with zeros adds several hundred firm-years that the paper's N does not contain.
- **Calendar vs fiscal years.** Ad\$pender's `year` is a calendar year. About a quarter of the firms close their fiscal year in March, June or September (`fyr`). `fyear` follows the Compustat convention: a fiscal year ending January–May carries the previous year's label. The paper does not say how it lined the two up.
- **The Compustat extract is wider than the sample, because the industry measures need it.**
  - It holds every firm in the advertisers' SIC codes, and most of them never advertise.
  - It goes back to fiscal 1996, because munificence for 2001 uses 1996–2000.
  - Compute competitive intensity and munificence before you cut the data down to the sample.
- **Out-of-scope advertisers.** Some advertisers are not manufacturers, and some appear in Ad\$pender for only one or two years.
- **Missing Compustat items.**
  - `pstkl` is blank in about a quarter of firm-years, which usually means no preferred stock.
  - `dlc` is blank in about 2%.
  - `prcc_f` and `invt` are missing in under 1%, and then q cannot be computed.
- **Near-zero book equity.** About 2% of firm-years have book equity close to zero, half of them negative. This gives extreme debt-to-equity ratios of both signs. Table 3's leverage SD (p. 48) suggests the authors kept such values.
- **Media names do not match the paper's wording.** No column says which group a vehicle belongs to.
  - Ad\$pender's consumer magazines correspond to the paper's "national magazines".
  - Sunday magazines are newspaper supplements (fn. 4 lists them among newspapers), but the paper counts them as magazines.
  - Outdoor is regional on p. 44 and in Table 2, but it is missing from the regional lists on p. 41 and in Table 1.
- **Online starts late.** Many firm-years have no internet spending (blank `internet`), especially early in the period. For a large share of the sample, online intensity and every product that includes it are therefore zero.
- **Some SIC codes hold a single sample firm.** For those firms the leave-one-out industry average does not exist.

## 5. How the synthetic data were calibrated

- **Matched to the paper:** what the files contain, how big the sample is, how much is spent, and the descriptive and first-stage tables.
  - *What the files contain.* The data reproduce:
    - the 18 vehicles (p. 43) and the 2001–2012 window (p. 44);
    - the name-only link (fn. 5);
    - advertisers outside manufacturing or with short histories, which have to be removed (pp. 43–44);
    - the Compustat items needed for eq. 1 and the controls (pp. 44–45);
    - 151 four-digit SICs (Figure 2, p. 47).
  - *Sample size.* Built as in Section 3, the sample has 662 firms and about 6,990 firm-years (paper: 662 and 6,970, p. 44). About 6,917 firm-years have an industry average (paper: N = 6,914, Tables 4–5).
  - *Spending.* Mean spending per firm-year is about USD 23.0 million national, 8.0 million regional and 1.7 million online (compare p. 44). The yearly means follow Figure 1, Panel A (p. 46, read off the plot).
  - *Table 3 (p. 48).* With the advertising ratios expressed in percent (see the last bullet), your build should give roughly:

    | Variable | Mean | SD |
    |---|---|---|
    | q | 1.54 | 1.09 |
    | National | .15 | .24 |
    | Regional | .10 | .16 |
    | Online | .02 | .07 |
    | Total assets | 8,390 | 22,200 |
    | Total debt | 2,610 | 11,150 |
    | Leverage | .79 | 8.85 |
    | Munificence | .01 | .08 |

    The correlations should come out at about .39 national–regional, .35 national–online, .16 regional–online and .89 assets–debt. Those of q with the three advertising measures should be about .14, .18 and .07.
  - *Table 4 (p. 49).* In the auxiliary regressions the industry averages are strong predictors, with coefficients of about .63, .74 and .79.
- **Built-in relationships (direction only):**
  - q rises with each advertising measure on its own and falls with each pairwise product, as in Table 5, Model 1 (p. 50). That model's point estimates are used as the structural coefficients.
  - q also falls with total assets and rises with total debt and munificence. Competitive intensity hardly matters.
  - Each firm's advertising shares a persistent industry-year component with its SIC peers. This is why the industry average is a strong predictor (Table 4).
  - The firm-specific yearly part of regional spending moves against the unobserved shock to q: firms spend more on regional media when their unobserved performance is weak. Dropping the control function therefore understates the regional effect, as Model 5 does in Table 6 (p. 51). National and online spending respond only weakly.
  - On variables built as in Section 3, eq. 5 recovers the signs of all six advertising terms in Models 1–5, and the regional residual comes out negative. The regional × online product is the least precise term.
- **Not matched / simplified (assumed):**
  - *Scale of the advertising measures.* The note to Table 3 defines ln(1 + x/s) with x and s in dollars. With the p. 44 dollar figures and Table 3's firm sizes, that formula gives means about a hundred times smaller than Table 3's. The data were calibrated to ln(1 + 100x/s), the ratio in percent (assumed). On the literal scale the signs survive, but the coefficients are far larger and the online terms lose precision.
  - *Competitive intensity.* A reciprocal Herfindahl index cannot fall below 1; the plain 1/HHI has a mean of about 7.4 here. Table 3's mean of .90 therefore implies a rescaling the paper does not describe. The effect of competitive intensity on q is set close to zero (assumed).
  - *Definitions the paper does not give, assumed here:*
    - the DEBT term of q (Chung and Pruitt's version);
    - total debt (`dltt` + `dlc`);
    - leverage (debt over `ceq`);
    - the four-digit SIC as the industry for both industry measures;
    - the industry average as a leave-one-out mean of the other sample firms' advertising measures.
  - *Other assumptions:*
    - the non-advertising part of the Compustat universe;
    - firm sizes, balance-sheet ratios and missing-item rates;
    - fiscal year-end months (about 73% December), and the conversion of fiscal-year spending into Ad\$pender's calendar years;
    - how many advertisers each filter removes;
    - one-firm SICs as the reason for the gap between 6,970 and 6,914;
    - year effects in q;
    - how each group's budget is split across its vehicles. Table 2's factor loadings are therefore not targeted: a two-factor solution separates national from regional vehicles only broadly.
  - *Figure 2 was not targeted either.* SIC totals over 2001–2012 come out close for regional and online spending, and less polarised for national spending.
  - *Endogeneity.* The size of the feedback from q shocks to spending is assumed. Combined with a control function that is linear in the residuals, it shrinks the online main effect and the two products with online, which come out well below Table 5's values in absolute terms.
  - The sign flip of the regional residual between Model 1 (Table 5) and Models 6–8 (Table 6) is not reproduced.
  - The audience series are synthetic trends, not Pew's figures, and play no role in the spending process.

## 6. Exercises

1. **Read first.** Read *Data Sources* and *Media Advertising Variables* (pp. 43–44), footnotes 4 and 5 (pp. 41, 44), Table 1 (p. 42) and Table 2 (p. 45).
   - Assign each of the 18 media columns to national, regional or online. Where do the paper's own lists disagree?
   - Which reading is consistent with the number of offline vehicles in the factor analysis described on p. 44?
   - List the sample filters in the order you would apply them, and note which source each one needs.
2. **Build the sample.** Link the sources (fn. 5), keep manufacturing, attach the Compustat fiscal years and drop firms with fewer than three complete years. Compare your counts with p. 44 and with the N of Tables 4–5. Then change one rule at a time and record what happens to N:
   - a looser name match;
   - zero-filling years without an Ad\$pender row;
   - a different calendar/fiscal alignment;
   - requiring an industry average.

   Which combination could have produced both of the paper's numbers?
3. **Construct the variables and reproduce Table 3 (p. 48).**
   - Compute the advertising measures exactly as the note to Table 3 defines them. Compare their means with Table 3 and with the dollar figures on p. 44. What scale must the authors have used?
   - Ask the same question of competitive intensity: can a reciprocal Herfindahl index have a mean below 1?
   - Plot mean spending by group and year against Figure 1 (p. 46) and the growth rates on p. 44.
   - Rebuild Figure 2 (p. 47). Which period and which bin edges make your histograms look like theirs?
4. **Estimate the main model.**
   - Build the industry averages and run eqs. 4a–c (compare with Table 4, p. 49).
   - Estimate eq. 5 with a firm random intercept and year fixed effects (Table 5, Model 1, p. 50), then Models 2–5 (Tables 5–6). Compare signs.
   - Which advertising coefficient moves most when you drop the residuals (Model 5)? What does the direction of the move imply about when firms spend on regional media?
   - Compare the regional residual in Model 1 with Models 6–8 in Table 6 (p. 51). Could dropping a random tenth of the firms, or two of the twelve years, plausibly flip its sign? What would you ask the authors?
5. **Push further.** Pick one:
   - (a) Rebuild Table 7 (p. 52) from Model 1 and Table 3. Which elasticity formula gets you close, given fn. 8 and the scale you settled on in Exercise 3?
   - (b) The audience series of fn. 7 vary only by year. What happens when you add them to auxiliary regressions that already contain year fixed effects? How could you make them vary across firms?
   - (c) The residuals enter eq. 5 linearly, although the endogenous measures also enter through their products. Add residual × regressor terms and see which coefficients move.
   - (d) Re-estimate on 2007–2012 only and compare with the sub-period results reported on p. 52.
6. **Boxes and arrows.** Draw eqs. 4a–c and 5 as a single diagram. Include:
   - the three media boxes and their pairwise interactions;
   - firm value;
   - the industry-average instruments, which enter only the auxiliary regressions;
   - the unobserved factors that motivate the control function (pp. 45–47).

   Label each box with the file(s) and column(s) that measure it.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).
