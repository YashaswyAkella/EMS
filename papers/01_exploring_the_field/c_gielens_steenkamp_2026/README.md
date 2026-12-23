# Gielens & Steenkamp (2026): The Evolution of Marketing-Mix Effectiveness

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Gielens, K., & Steenkamp, J.-B. E. M. (2026). An investigation into the evolution of marketing-mix effectiveness: An empirics-first approach. *Journal of Marketing, 90*(4), 165–191. https://doi.org/10.1177/00222429251412261 |
| **Course block** | Exploring the Field of Marketing Strategy (Sessions 1–2) |
| **Paper type** | Empirical: secondary panel data (household-panel purchases in 34 countries; rolling-window elasticities, brand-level trends, then a moderator regression) |
| **Source status** | **Built from the open-access HTML full text (CC BY 4.0).** The HTML has no page numbers, so the pointers below name sections, tables, equations and footnotes. **Web Appendices A–C** (country coverage, category coverage, summary statistics and correlations) **were not consulted**, and neither were Web Appendices D–I. |
| **Unit of analysis in the paper** | A "brand" is one brand in one category and one country, observed weekly. Eq. 1 is estimated per brand and 130-week window, Eq. 2 per brand, Eq. 3 across brands. Here: SKU × week purchase records (raw) → brand × week series → brand × window elasticities → one trend per brand and instrument |
| **Raw files here** | 18 CSV files, 816,222 rows in total: 15 raw files (789,416 rows) plus 3 answer keys (26,806 rows); see [DATA_DICTIONARY.md](DATA_DICTIONARY.md) |

**What this folder is.** A scaled-down set of agency deliveries, before any aggregation to brands, generated from a **known** data-generating process (DGP). The authors received individual household purchases; here these are already summed to SKU × week, which keeps the files small. It covers:

- 12 of the 34 countries and 4 of the 85 categories;
- 44 category-country cells with 214 national brand lines, of which 189 pass the paper's selection rules (the paper keeps 16,642).

The deliveries are:

- SKU-week purchase totals with a product dictionary;
- monthly retailer listings and retailer grocery shares;
- category KPIs and a cross-country brand list;
- a Euromonitor channel export, country indicators and CPI.

You build the weekly brand series, apply the filters and run the paper's three steps yourself. The DGP was calibrated so that this pipeline lands near Tables 6 and 7, and so that brand, category and country factors push the trends in the Table 8 directions. Section 5 lists where it falls short. Answer keys hold the true elasticity paths and moderator effects.

## 1. What the methodology section says about the data

Paraphrased from the full text; pointers are to sections, tables, equations and footnotes.

- **Data sources** (Data and Measures → Sample Composition; Acknowledgments; Data availability statement):
  - household panels from Kantar, GfK and IRI covering grocery (CPG) purchases in 34 countries, licensed through AiMark and not public;
  - the records are individual household purchases with SKU details and dates, which the authors sum to weekly series for each brand in each category and country;
  - the Step 3 factors also draw on Euromonitor (e-commerce and discounter shares, population, GDP per capita), the World Bank (Gini) and Hofstede, Hofstede and Minkov (2010) (Table 4).
- **Countries and period** (Sample Composition; fn. 6):
  - six groups: South/East Asia (6 countries), the Middle East (Turkey), South America (7), North America (3, one of them a regional panel for Guatemala, Costa Rica and Panama), Eastern Europe (6) and Western Europe (11);
  - Table 7 reports five regions instead (Asia, Eastern Europe, Latin America, North America, Western Europe);
  - panels run up to 2020 and average 10 years, from 5 (Ireland, Vietnam) to 16 (Germany, United Kingdom).
- **Categories** (Sample Composition; fn. 7): 85 categories with provider-harmonized labels. A category is analysed in a country only if at least two brands are consistently on sale there, which leaves about 63 per country.
- **Brand selection** (Sample Composition; fn. 8):
  - national brands with at least 1% of the category in volume or in units;
  - no interruption longer than six months, and at least three years on the market;
  - after Steps 1 and 2, brands outside the 1st–99th percentiles on any of the three elasticities are dropped, taking 17,510 brands to 16,642, about seven per category-country (fn. 8 does not say whether this means the mean elasticities; we read it that way).
- **Variables for Step 1** (Variable Operationalization; fn. 9; Table 3):
  - dependent variable: volume market share;
  - price: revenue divided by volume, i.e., the average price actually paid, discounts included;
  - assortment: the number of the brand's SKUs on the market;
  - distribution: measured monthly, so that stockouts are not mistaken for delistings (fn. 9), as the share of the brand's SKUs that each retailer carries, averaged over retailers with last month's grocery market share as weight;
  - competitor price, assortment and distribution: averages over the competing brands with at least 1% share;
  - gaps of up to two weeks are interpolated; around longer gaps, the most consistent stretch of data is kept;
  - Table 3 reports how within-brand SDs and CVs of the three instruments spread across brands.
- **Step 1, Eq. 1** (Method → Model specification; Endogeneity strategy; Table 5):
  - per brand and window, ln volume share is regressed on the logs of:
    - own price, assortment and distribution;
    - the three competitor indices;
    - retail (C3_Ret) and brand (C3_Brand) concentration;
    - inflation and a trend;
  - plus sin and cos of 2πt/52 and six control functions;
  - windows are 130 weeks long and move forward 4 weeks at a time;
  - the control functions are first-stage residuals, estimated brand by brand. Each of the six mix variables is regressed on the peer-country instruments and all exogenous variables of Eq. 1. An instrument is the average of a mix variable over the top three brands of the same category in a geographically or culturally close peer market, with the focal brand excluded. The paper does not list the peer markets.
- **Robustness of Step 1** (Robustness checks):
  - over 95% of windows pass a unit-root test;
  - 90-, 150- and 180-week windows give similar results (Web Appendix D);
  - adding US advertising and coupon use changes little (Web Appendix E);
  - a Kalman filter converges for only about half of the specifications; where it does, its averages correlate above .90 with the rolling-window ones (Web Appendix F).
- **Step 2, Eq. 2:** per brand and instrument, a weighted regression of the window elasticities on the window's start week, with weights equal to the inverse standard errors. α0 is read as the brand's mean elasticity and α1 as its trend. A linear trend beats quadratic and log trends on AIC.
- **Step 3, Eq. 3:** α1 regressed on 28 brand, category and country factors (Table 4), with a category random effect and the same kind of weighting. Effect size is γ times the predictor's SD (Table 8 notes). Fn. 1 and fn. 11 explain the sign conventions: a positive change in a price elasticity means weaker price sensitivity.
- **Results we calibrated against:**
  - Table 6: mean and median own and competitive elasticities;
  - the Univariate Results text: own elasticities significant for 80–90% of brands and trends for about 75–80% per instrument. Only 1.61% of brands have no significant trend; all three elasticities become significantly stronger for 6.1% and weaker for 7.1%. No pair of trends correlates above .057 in absolute value;
  - Table 7: the distribution of annual changes overall, by region and by product type;
  - Table 8: γ, p-values and effect sizes of the 28 factors.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/sku_week_purchases.csv` | Household-panel purchase records (Kantar, GfK, IRI via AiMark), summed by SKU and week; panel sample, not projected | SKU × week with at least one purchase | 582,165 |
| `data/products.csv` | Provider's item dictionary: pack size, unit, multipack | SKU | 2,454 |
| `data/brands.csv` | Provider's brand dictionary: national brands plus a PRIVATE LABEL and an ALL OTHER BRANDS line per cell; no selection applied | brand × category × country | 302 |
| `data/periods.csv` | Week calendar (provider's running week numbers) | week | 835 |
| `data/countries.csv` | Coverage list of the 34 study countries; panel provider, dates and currency for the 12 delivered | country | 34 |
| `data/categories.csv` | List of 85 categories (ours, as Web Appendix B was not consulted) with product type; data for 4 | category | 85 |
| `data/retailers.csv` | Banner list per country (banner 7 = all other outlets) | country × banner | 84 |
| `data/brand_retailer_month.csv` | Monthly listing report: the brand's SKUs on sale at each banner, plus a banner 0 total | brand × month × banner | 143,578 |
| `data/retailer_grocery_share.csv` | Banner shares of total grocery spending | country × banner × month | 10,584 |
| `data/category_retailer_month.csv` | Category purchases by banner (volume, spend) | country × category × month × banner | 39,312 |
| `data/category_month_kpis.csv` | Category KPIs: panel households, buyers, trips, spend, total grocery spend, promoted volume, new items of the top ten brands | country × category × month | 5,616 |
| `data/brand_footprint.csv` | Cross-country brand dictionary: where each brand name is sold (all 34 countries, 58 categories) | brand code × country × category | 1,011 |
| `data/euromonitor_channels.csv` | Euromonitor channel shares of retail value, exported wide (one column per year, 2005–2020) | country × category × channel | 308 |
| `data/country_indicators.csv` | Stacked exports: Euromonitor population and GDP, World Bank Gini, Hofstede scores | country × indicator × year | 732 |
| `data/cpi_monthly.csv` | National consumer price index (2015 = 100) | country × month | 2,316 |
| `data/answer_key_brands.csv` | **Answer key:** selection outcome; true mean elasticities, true annual changes and their parts; true competitive elasticities | national brand line | 214 |
| `data/answer_key_elasticity_paths.csv` | **Answer key:** true weekly own elasticities, every fourth week | selected brand × week | 26,508 |
| `data/answer_key_moderator_effects.csv` | **Answer key:** true effect of each Table 4 factor on the annual change | instrument × moderator | 84 |

A `brand_id` is one brand in one category and country, the paper's "brand". The same `brand_code` in another country or category is the same brand name.

`sku_week_purchases.csv` (12.5 MB) is by far the largest file, because the paper's raw unit is the purchase record. The folder is about 18 MB in total.

```mermaid
flowchart LR
  E1[(Eq. 1 per 130-week window<br/>with control functions)]
  E2[(Eq. 2 per brand:<br/>mean elasticity and trend)]
  E3[(Eq. 3 across brands:<br/>trend on 28 factors)]
  SW[sku_week_purchases] --> BW[brand-week volume,<br/>spend, SKUs bought]
  PR[products + brands] --> BW
  BW --> X[ln volume share, ln price,<br/>ln assortment, competitor indices,<br/>C3_Brand]
  BRM[brand_retailer_month] --> D[ln distribution, monthly]
  RGS[retailer_grocery_share] --> D
  CRM[category_retailer_month] --> C3[C3_Ret]
  CPI[cpi_monthly] --> E1
  X --> E1
  D --> E1
  C3 --> E1
  PEER[same variables in the peer country] --> E1
  E1 --> E2
  E2 --> E3
  KPI[category_month_kpis] --> F[Table 4 factors]
  FP[brand_footprint] --> F
  EU[euromonitor_channels] --> F
  CI[country_indicators] --> F
  BW --> F
  F --> E3
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

Rows marked *(our choice)* fill gaps in the paper's description. The numbers in Section 5 come from exactly these steps, with OLS windows and no control functions. Where a week needs its month (distribution, C3_Ret, inflation, category KPIs), use the month of `week_end` in `periods.csv`: the monthly files are built that way, and 167 of the 835 weeks straddle two months.

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Brand series | Keep `brand_type == "national brand"` in `brands.csv`. Weekly volume = Σ `units` × `pack_size` × `multipack` / 1,000 over the brand's SKUs (kg for g packs, litres for ml packs; the simulator counts 1 l as 1 kg) *(our choice)*. Weekly spend = Σ `spend` | Sample Composition |
| Selection | Average volume share ≥ 1% over the weeks with purchases *(our choice: the paper accepts 1% in volume or in units; on unit share two more coffee lines, `brand_id` 1177 and 1197, would pass)*; no gap longer than 26 weeks; first to last purchase ≥ 156 weeks. This keeps 189 of 214 lines (compare `answer_key_brands.passes_selection`) | Sample Composition; fn. 8 |
| Volume share (dependent variable) | Brand volume / category volume in the week. The category total includes the PRIVATE LABEL and ALL OTHER BRANDS lines | Variable Operationalization; Eq. 1 |
| Price | Weekly spend / volume, in local currency per kg or litre, nominal. Eq. 1 controls for inflation separately, so do not deflate as well *(our reading)* | Variable Operationalization |
| Assortment | SKUs on the market in the week. The panel shows only SKUs that were bought, so count an SKU as on the market in weeks it was bought and fill gaps of up to two weeks *(our choice)*. `brand_retailer_month` (banner 0) gives the monthly number of SKUs on sale as a check | Variable Operationalization |
| Distribution | Per month: Σ over banners 1–7 of (`n_items` at the banner / `n_items` at banner 0) × last month's `grocery_share_pct` / 100. Give each week its month's value | Variable Operationalization; fn. 9 |
| Competitor price, assortment and distribution | Mean of the same three variables over the other national brands in the cell *(our reading: private label is left out)* with an average share of at least 1% that are on the market that week; then logs | Variable Operationalization |
| C3_Ret | Share of the month's category volume bought at the three largest banners in `category_retailer_month` (banners 1–6; banner 7 is a bucket, not a retailer) | Eq. 1 |
| C3_Brand | Summed volume share of the three largest national brands other than the focal one *(our choice; including the focal brand ties the control to the dependent variable)* | Eq. 1 |
| Inflation | ln(`cpi_2015_100`) of the week's month *(our reading of "ln Inflation"; a log of the inflation rate fails in deflation years)* | Eq. 1 |
| Trend and seasonality | ln of a week counter that starts at 1 in the brand's first week *(our choice)*; sin and cos of 2πt/52 | Eq. 1 |
| Control functions | Per brand, regress each of the six mix variables on the peer-country instruments and the exogenous variables of Eq. 1, and add the six residuals to Eq. 1. An instrument is one of the six mix variables averaged over the top three brands of the same category in the peer country, with the focal brand excluded. One peer per country here: DE–AT, GB–IE, PL–CZ, TH–VN, CL–PE, MX–US *(our choice; the paper speaks of several peer markets and does not list them)*. An instrument exists only for weeks covered by both panels (GB and TH: from 2016), so compare OLS and control-function estimates on the same windows | Endogeneity strategy; Table 5 |
| Time-varying elasticities | Eq. 1 by OLS in every 130-week window, moved by 4 weeks. Keep the six mix coefficients and their SEs. Skip a window in which the brand's SKU count never changes: ln(assortment) is then collinear with the intercept *(our choice; the main text does not discuss such windows)*. This drops about 10% of the windows, among them every window of eight selected brands | Model specification |
| Mean elasticity α0, trend α1 | Per brand and instrument: WLS of the window estimates on the window start week, weights 1/SE. Centre the start week within the brand so that α0 is the mean elasticity, as the paper reads it *(our choice)*. α1 × 52 is the annual change of Table 7 | Eq. 2 |
| Trimming | Drop brands outside the 1st–99th percentile of α0 for any of the three instruments *(our reading; fn. 8 does not name the estimate)* | fn. 8 |
| Significance shares | Share of brands with \|α/SE\| > 1.96, for α0 and α1. Also: the share with no significant trend; the shares whose three elasticities all become stronger or all weaker (sign conventions in fn. 1 and 11); and correlations between the three α1 | Univariate Results |
| Brand factors | <ul><li>**PricePos:** brand unit price / category unit price (all lines) in the same week, averaged.</li><li>**AssortPos:** mean SKUs / mean SKUs of the cell's selected brands.</li><li>**DistriPos:** presence at the three largest banners (1–6), weighted by lagged grocery share, relative to the cell average *(our choice of three; Table 4 gives no number)*.</li><li>**CatReach:** number of categories of the `brand_code` in the country (`brand_footprint`).</li><li>**IntReach:** number of countries of the `brand_code` in the category / `categories.n_countries_tracked`; 0 if local.</li><li>**Local:** the `brand_code` is sold in one country only.</li><li>**Power:** mean volume share.</li><li>**BrandGrowth:** ln of volume per panel household, last year over first year *(our choice: a log ratio)*.</li><li>**OwnEff:** α0 of the same instrument *(our reading)*.</li><li>**CompVul:** \|competitive α0\| of the same instrument *(our reading)*.</li></ul> | Table 4; Eq. 3 |
| Category factors | <ul><li>**Ecomm, HardDisc:** the "E-commerce" and "Discounters" rows of `euromonitor_channels`, averaged over the brand's years.</li><li>**PLShare:** private-label volume share, averaged.</li><li>**RetailConc:** C3_Ret, averaged.</li><li>**BrandConc:** volume share of the top three national brands, averaged.</li><li>**CatPromo:** `promo_volume` / category volume per month, averaged *(our choice: a share, see Section 4)*.</li><li>**CatInno:** `new_items_top10_brands` per month, averaged.</li><li>**CatGrowth:** ln of category volume per panel household, last year over first year *(our choice: a log ratio)*.</li><li>**CatFreq:** `purchase_occasions` / `panel_households`, averaged.</li><li>**CatPene:** `category_buyers` / `panel_households`, averaged.</li><li>**CatSOW:** `category_spend` / `grocery_spend_all_households`, averaged *(our reading)*.</li></ul> | Table 4; Eq. 3 |
| Country factors | Over the brand's years:<ul><li>**MarketSize:** mean ln `population`.</li><li>**GDPCap:** mean ln `gdp_per_capita`.</li><li>**GDPGrowth:** ln of last-year over first-year GDP per capita *(our choice: a log ratio)*.</li><li>**Gini:** mean of the available `gini_index` years.</li><li>**PD, UA, MAS:** the Hofstede rows (no year).</li></ul> | Table 4; Eq. 3 |
| Step 3 | WLS of α1 on the 28 factors, weights 1/SE(α1). The paper uses a category random effect; with four categories, fixed category dummies are the practical choice here. Effect size = γ × SD of the predictor | Eq. 3; Table 8 |

## 4. Raw-data quirks you will have to handle

**In the files.**

- **Purchases, not sales.**
  - `sku_week_purchases` holds what the panel households bought, not projected to the population.
  - It has a row only when an SKU was bought at least once that week, so a missing row means zero purchases. This file alone cannot tell you whether the SKU was on sale.
  - Small brands have many empty weeks.
- **Mixed pack units.**
  - Laundry detergents come in powder (g) and liquid (ml) packs in all 10 laundry countries.
  - Toothpaste is sold in ml in the six European panels and in g elsewhere.
  - 12.2% of SKUs are multipacks, and `units` counts multipacks, not single items.
- **Local currency at current prices.** Weekly spend on a single SKU reaches 36 million in Vietnam and 1.2 million in Chile. Unit prices compare within a country only.
- **Panel size changes.** `panel_households` (in `category_month_kpis`) jumps by 24.5% in Mexico (2016-01) and 32% in Vietnam (2018-07), and falls by 10% in the UK (2012-01). Volume shares are unaffected, but brand and category growth computed from raw volumes are not, so divide by panel households.
- **Different start dates.**
  - Panels start in 2005 (DE, GB), 2008 (US), 2009 (AT), 2010 (PL), 2011 (CZ, TH, MX), 2012 (CL), 2013 (PE) and 2016 (IE, VN).
  - All panels end with the week ending 2020-12-27 (`period_id` 783–1617).
  - Some brands enter late or leave early within their panel's span.
- **Brands to screen out.**
  - Of the 214 national brand lines, 15 average below 1% volume share, 8 have less than three years of data and 2 have a gap of more than six months.
  - Selected brands also have one- or two-week supply gaps, and a few have gaps of 3–8 weeks near the start or end of their series. Apply the paper's two-week interpolation rule and keep the longest consistent stretch.
- **Assortment moves for reasons other than strategy.**
  - Non-core SKUs go out of stock for 3–6 weeks at a time.
  - About a third of coffee and soft-drink brands sell a seasonal edition for about three months a year.
  - Category demand is seasonal, most strongly for soft drinks, and peaks six months later in Chile and Peru than in the northern-hemisphere panels.
  - A weekly SKU count picks up all of this; fn. 9 is the paper's reason for measuring distribution monthly.
  - Some brands have no assortment variation at all: seven selected brands sell a single SKU and one keeps three SKUs throughout. Another 51 keep the same SKU count throughout some 130-week windows. In such windows R returns `NA` for ln(assortment); other software may return a meaningless coefficient and standard error (0 and 0 for a one-SKU brand in statsmodels), which would break the 1/SE weights of Eq. 2.
- **Listing-file conventions.**
  - `brand_retailer_month` has a banner 0 row with the brand's SKUs on sale anywhere in the month (the denominator of distribution). Banner rows exist only where at least one SKU is listed.
  - Banner 7, "All other outlets", is a bucket.
  - Online banners and the bucket sell no private label (`retailers.sells_private_label`).
  - Grocery shares start one month before each panel, so the lagged weight exists in the first month.
  - Online shares jump from 2020-04.
- **Euromonitor export.**
  - Wide format, one column per year. In R, read the file with `fread(file, header = TRUE)`: without it `fread` takes the header for data, and `read.csv` renames the years to `X2005` and so on.
  - 252 cells are empty (the Asian and Latin American markets before 2008).
  - Discounters have a share of 0 in the Asian markets.
  - Reshape to long and average over each brand's years.
- **Country indicators.**
  - Long format with `unit` and `source` columns.
  - The Gini index exists for 84 country-years only.
  - The six Hofstede dimensions have no year; the paper uses three of them.
  - Population and GDP cover 2005–2020 for every country, including years before its panel starts.
- **Deflation.** In 2006–2020, 20 country-years have negative CPI inflation in annual averages (11 of them in 2014–2016, in European and Asian panels). A log of the inflation rate is undefined there; ln CPI is the workable reading of Eq. 1.
- **Brand codes are names.**
  - There are 134 national brand codes. 111 appear in a single country in `brand_footprint` (local in Table 4's sense), and 21 appear in more than one of the 12 delivered countries.
  - `brand_footprint` spans all 34 countries and 58 categories, so build reach measures from it, not from `brands.csv`.

**In the paper.** Points to settle before choosing a specification or comparing your numbers with the tables.

- **Instrument numbering.** Eq. 2 numbers the instruments price (1), distribution (2), assortment (3); Eq. 3 uses price (1), assortment (2), distribution (3). Keep track of which is which when you read the subscripts.
- **Trimming.** Fn. 8 calls the removal of brands outside the 1st–99th percentiles "winsorization", but those brands are dropped (17,510 → 16,642), i.e., trimmed. Trimming and winsorizing give different samples; follow the counts.
- **Table 3.** The note mentions p10/p50/p90, but the columns are p25/p50/p75. Compare your Table 3 with the column headings.
- **Table 7.** The product-type rows of the distribution panel repeat the numbers of the assortment panel, so they cannot serve as a target for distribution.
- **Table 4 definitions.**
  - OwnEff, CompVul and CatSOW enter Eq. 3 but are not defined in Table 4; Section 3 gives our readings.
  - CatPromo is defined as absolute promoted volume, which does not compare across countries of different size. We use a share of category volume.
- **Table 8 effect sizes.** Effect size is γ times the predictor's SD. The own-effectiveness effect sizes (−.215, −.189, −.189) and their γs (−.115, −.101, −.101) imply the same SD, about 1.87, for all three instruments. Compute the SD of α0 for each instrument in your own build and see whether that is plausible.
- **Table 9 signs.** Table 9 ranks the significant predictors and marks each with (+) or (−). In the price column, 13 of the 19 marks are the opposite of the Table 8 sign (e.g., brand power, local brand) and 6 match it (e.g., penetration, GDP per capita), although brand power and penetration have the same sign in Table 8. Work out the directions from Table 8 and the sign conventions in fn. 1 and fn. 11.
- **Table 12 baseline.** The baseline is evaluated at the means of the predictors (−.094, .077, .076), while the Table 7 means are .001, −.009 and .000. Weighting by 1/SE and the category random effect mean that the fitted value at the predictor means need not equal the unweighted mean of α1. Check how large that gap is in your own Step 3.

## 5. How the synthetic data were calibrated

**Scale.**

| | Paper | This extract |
|---|---|---|
| Countries | 34 (Sample Composition) | 12 delivered: DE, AT, GB, IE (Western Europe); PL, CZ (Eastern Europe); TH, VN (Asia); CL, PE (Latin America); MX, US (North America). All 34 appear in `countries.csv` and `brand_footprint.csv` |
| Categories | 85, about 63 per country | 4 delivered: coffee, carbonated soft drinks, laundry detergents, toothpaste. The 85-category list is ours |
| Category-country cells | about 34 × 63 | 44 (coffee is not tracked in CL and PE, laundry not in TH and VN; assumed) |
| Brands | 17,510 → 16,642 after trimming; about 7 per cell | 214 national lines → 189 selected (4.3 per cell) → 181 with windows (eight have a constant SKU count) → 171 after trimming (172 in a second run, see below) |
| Years of data | about 10 per country panel on average (5–16) | 10.7 per brand on average (4.2–16 in the longest consistent stretch) |
| Windows per brand | 130 weeks, step 4 | median 99 windows (23–177) |
| Providers | Kantar, GfK, IRI | GfK (DE, AT, PL, CZ), Kantar (GB, IE, TH, VN, CL, PE, MX), IRI (US); assumed |

**How the data are generated.**

- **Weekly log volume share** of a national brand is the sum of:
  - base share, growth, seasonality, slow momentum and a weekly demand shock;
  - own elasticities × ln(own price, SKUs, distribution);
  - constant competitive elasticities × ln(competitor indices).

  Private label and the bucket of all other brands share what is left.
- **True own elasticities** follow a linear path (true mean plus true annual change × years from the brand's midpoint) plus a slow wiggle. Paths are clipped to [−8, 2] for price and [−1, 3] for assortment and distribution.
- **True annual change** is the sum of four parts:
  - Table 8 effect sizes × the standardized latent factors, for every factor with p < .10 in Table 8, plus a local-brand shift;
  - a convergence term −κ × (true mean − average true mean), with κ = .12 / .15 / .15 (price / assortment / distribution);
  - a region shift that sets each region's mean change to its Table 7 mean;
  - a heavy-tailed idiosyncratic term, scaled by region to approach the Table 7 regional spreads.
- **Endogeneity:**
  - price reacts slightly to the current demand shock;
  - listings follow the brand's slow momentum;
  - countries in a peer pair share cost shocks, which enter prices only. The peer-country price instruments are therefore relevant but weak; nothing links SKU counts or listings across a peer pair, so the assortment and distribution instruments have no built-in relevance.
- **Selection:** some cells get a brand below 1% share, a late entrant or a brand with a long interruption, so the filters have work to do.

**Matched to the paper.** The main column is seed 20270126, computed from the raw files with the Section 3 steps (OLS windows, no control functions, 171 brands after trimming). A second run with independent code keeps 172 brands; its means differ by about .01 and its percentiles by about .02, so do not worry about gaps of that size. Brackets give the mean over seeds 20270126–20270131.

| Statistic (source) | Paper | This extract [six seeds] |
|---|---|---|
| Own price elasticity, mean (median) (Table 6) | −.640 (−.471) | −.549 (−.398) [−.618 (−.466)] |
| Own assortment elasticity, mean (median) | .311 (.276) | .279 (.266) [.293 (.256)] |
| Own distribution elasticity, mean (median) | .213 (.164) | .210 (.166) [.194 (.160)] |
| Competitive price / assortment / distribution elasticity, means (Table 6) | .274 / −.178 / −.115 | .265 / −.196 / −.083 [.280 / −.182 / −.099] |
| Brands with a significant own elasticity (Univariate Results) | 80–90% | 93% / 87% / 86% [93 / 86 / 83%] |
| Brands with a significant trend | about 75–80% per instrument | 95% / 84% / 88% [93 / 85 / 88%] |
| No significant trend in any instrument | 1.61% | 0% [0.1%] |
| All three significantly stronger / weaker | 6.1% / 7.1% | 5.3% / 8.2% [7.7% / 9.7%] |
| Correlations of trends (price–assortment, price–distribution, assortment–distribution) | none above .057 in absolute value | −.14, .12, −.09 [.00, .08, .07] |
| Annual change in price elasticity: mean; p10, p25, p75, p90 (Table 7) | .001; −.643, −.220, .231, .633 | .002; −.417, −.231, .245, .478 [−.008; −.459, −.245, .227, .452] |
| Annual change in assortment elasticity | −.009; −.298, −.133, .119, .280 | −.012; −.264, −.131, .113, .252 [−.003; −.281, −.126, .130, .277] |
| Annual change in distribution elasticity | .000; −.258, −.109, .106, .256 | .001; −.214, −.113, .113, .205 [−.002; −.215, −.119, .114, .213] |

Table 7, region rows: p10 / p90 of the annual change. Brands per region in this seed: Asia 19, Eastern Europe 32, Latin America 24, North America 30, Western Europe 66.

| Region | Price: paper | Price: here [six seeds] | Assortment: paper | Assortment: here [six seeds] | Distribution: paper | Distribution: here [six seeds] |
|---|---|---|---|---|---|---|
| Asia | −1.08 / 1.10 | −.61 / .49 [−.64 / .67] | −.39 / .37 | −.23 / .37 [−.32 / .37] | −.33 / .40 | −.36 / .32 [−.30 / .31] |
| Eastern Europe | −.76 / .70 | −.54 / .50 [−.52 / .51] | −.34 / .29 | −.22 / .18 [−.27 / .25] | −.24 / .24 | −.07 / .18 [−.15 / .24] |
| Latin America | −.41 / .41 | −.44 / .53 [−.38 / .32] | −.29 / .28 | −.38 / .22 [−.37 / .32] | −.26 / .25 | −.24 / .24 [−.26 / .20] |
| North America | −.25 / .34 | −.36 / .25 [−.30 / .29] | −.22 / .23 | −.22 / .26 [−.23 / .25] | −.24 / .22 | −.18 / .21 [−.21 / .17] |
| Western Europe | −.55 / .53 | −.34 / .44 [−.46 / .44] | −.25 / .24 | −.26 / .24 [−.24 / .25] | −.24 / .22 | −.21 / .19 [−.21 / .19] |

- **Table 8 directions.** Step 3 on this seed uses WLS with category dummies. Take the predictors that are significant at p < .10 in Table 8: 19 for price, 14 for assortment and 23 for distribution.

  | Instrument | Same sign as Table 8 | Also significant (p < .10) | Significant with the opposite sign | Six-seed mean: same sign | Six-seed mean: also significant |
  |---|---|---|---|---|---|
  | Price | 17 of 19 | 6 | 0 | 15.5 | 7.5 |
  | Assortment | 8 of 14 | 3 | 1 | 9.5 | 2.8 |
  | Distribution | 19 of 23 | 9 | 1 | 17.2 | 7.0 |

  With about 170 brands instead of 16,642, most single effects cannot be detected. Compare your estimates with `answer_key_moderator_effects.csv` rather than with p-values.
- **Answer key, selected brands.**
  - True mean elasticities: −.621 (median −.482) for price, .244 (.209) for assortment and .187 (.145) for distribution. True competitive means: .263, −.233 and −.110.
  - Estimated and true trends correlate .90, .64 and .78 in this seed.
- **Within-brand variation (Table 3; p25 / p50 / p75 across selected brands).**

  | Instrument | Statistic | This extract | Paper |
  |---|---|---|---|
  | Distribution | SD | .042 / .063 / .092 | .038 / .058 / .087 |
  | Distribution | CV | .22 / .29 / .41 | .21 / .33 / .51 |
  | Assortment | SD | .68 / .99 / 1.39 | 1.02 / 2.03 / 4.04 |
  | Assortment | CV | .17 / .24 / .31 | .20 / .29 / .40 |
  | Price | CV | .10 / .13 / .15 | .13 / .21 / .34 |

  Price SDs are in local currency and cannot be compared.

**Not matched or simplified.**

- **Price tails.** The tails of the annual change in price elasticity are about 30% narrower than in Table 7, most of all in Asia and Eastern Europe. Wider tails made the true paths implausible over 16 years. Even now, 27.5% of the true weekly price elasticities in `answer_key_elasticity_paths.csv` are positive (84% of selected brands have at least one positive week). Likewise, 25% of true assortment and 31.5% of true distribution elasticities are negative.
- **Significance.** Trends come out significant more often than in the paper, and almost no brand has no significant trend (the paper reports 1.61%). Eq. 2 treats overlapping windows as independent observations, which shrinks its standard errors. With every true annual change set to zero in the simulator, Eq. 2 still finds 69–76% of the trends significant, HAC standard errors with 32 lags about half, and non-overlapping windows with t critical values 4–8%; see Exercise 3.
- **Explanatory power of the factors.**
  - The factors explain 49%, 30% and 43% of the variance of the true annual change (price, assortment, distribution), far more than Table 8 implies for the paper. This is deliberate, so that Step 3 has some power with about 170 brands.
  - In Latin America and North America the idiosyncratic price term is scaled down, so most of their price spread comes from the factors.
  - Shared factors can induce correlations between the three trends. These average close to zero across seeds, but in a single seed they reach about ±.15.
- **Own effectiveness.** In the paper the brand's mean elasticity is the strongest predictor of the trend for all three instruments (Tables 8 and 9). Here its built-in effect per unit (−.12, −.15, −.15) is at or above the paper's γ in size, but mean elasticities vary less across brands. The effect per SD is therefore only about −.07 for price and −.02 to −.03 for assortment and distribution (paper: −.215, −.189, −.189), and several other factors rank above it. In this seed Step 3 recovers it for price and distribution. For assortment the estimate is close to zero, because the estimated mean elasticities are noisy (they correlate only about .3 with the true ones).
- **Region shift.** The shift that sets the region means to Table 7 also cancels part of the country- and category-factor effects, which differ mostly between regions. Step 3 with category dummies only would miss that part even without estimation noise (GDP per capita on the price trend: −.02 instead of the keyed −.087). The keyed effects hold within regions; brand-factor effects are not affected.
- **Not targeted:** the product-type rows of Table 7 (toothpaste is the only personal-care category here) and the price and assortment spreads of Table 3.
- **Control functions and endogeneity.**
  - The calibration used OLS windows, not control functions.
  - The built-in endogeneity is weak: OLS overstates the mean price elasticity, i.e., biases it toward zero, by only about .02–.03.
  - The peer-country instruments are weak. In a first stage with its own instrument and the exogenous variables, own price has a median partial R² of about .02, and assortment and distribution have the expected positive sign for only about half of the brands. The usual F statistic of the six instruments hides this: for assortment and distribution it exceeds 10 for more than 80% of the brands, because slow-moving weekly series correlate by chance.
  - Expect control-function estimates to be much noisier than OLS (window standard errors roughly 10 to 20 times as large), with brand means that need not resemble the OLS ones. The gap is not a correction for endogeneity.
- **Missing mechanisms.** There is no advertising, no coupons and no retailer-specific pricing. Promotions enter only through the price paid, as in the paper.
- **Synthetic values.**
  - All values are synthetic approximations: macro, cultural, Euromonitor, retailer and panel-size figures, and the provider assignment.
  - Banners and brands are coded; the category list and the peer pairs are ours.
- **Answer keys** are not part of any real delivery.

## 6. Exercises

1. **Read first.** Read Data and Measures and the Method section.
   - For each regressor in Eq. 1, write down the files and columns you will use. Section 3 is a partial key.
   - Mark every point where the paper leaves a choice, for example: C3_Brand with or without the focal brand, "ln Inflation", the definitions of OwnEff, CompVul and CatSOW, and how Time is centred in Eq. 2. Decide before you look at any results.
   - Draw the paper's framework (Figure 1) as boxes and arrows, and label each box with the columns that measure it.
2. **Build the panel and the sample.**
   - From `sku_week_purchases` and `products`, build weekly brand volume, spend and SKU counts, then volume shares.
   - Apply the three selection rules and compare your result with `answer_key_brands.passes_selection`.
   - Report brands per cell and years of data next to the paper's numbers, and reproduce Table 3 for your sample.
3. **Rolling windows and trends.**
   - Estimate Eq. 1 by OLS in 130-week windows moved by 4 weeks, then Eq. 2. Reproduce Table 6 and the overall and regional rows of Table 7, and check α1 against `answer_key_brands.true_annual_change_*`. The key gives the linear part only: for brands whose true path touches a bound (Section 5), compare α1 with the slope of `answer_key_elasticity_paths.csv`.
   - Re-run with 90- and 180-week windows.
   - Count significant trends three times: with Eq. 2's standard errors, with HAC standard errors (32 lags span the overlap), and with windows that do not overlap and t critical values. A brand has only one to six such windows; the last test needs at least three (about 140 brands here) and has little power. Which count is closest to the paper's 75–80% and 1.61%, and which test would you trust (see "Significance" in Section 5)?
4. **Endogeneity.**
   - Build the peer-country instruments (top three brands of the same category in the peer country) and the six control functions.
   - Report the strength of the first stages, then compare OLS and control-function estimates of the mean own elasticities on the same windows. What can you conclude when the instruments are weak?
   - What would a poor peer, for example GB for DE, do to your estimates?
5. **Drivers of change (Eq. 3).**
   - Build the 28 factors and estimate Eq. 3 with category fixed effects and with a category random effect. With only four categories the variance of the random effect comes out at or near zero (the software reports a singular or boundary fit), so the second version is practically WLS without category terms.
   - Compare the signs with Table 8 and the estimates with `answer_key_moderator_effects.csv` (see "Own effectiveness" and "Region shift" in Section 5).
   - Is the OwnEff effect convergence or regression to the mean? Re-estimate with OwnEff taken from the first half of each brand's windows and the trend from the second half, then swap the halves. With a linear trend, a brand whose elasticity rises starts low and ends high, so the first version comes out negative and the second positive even without convergence; neither settles the question alone. What does that say about the full-sample estimate with a centred start week? Use price and distribution: for assortment the full-sample effect does not show in this extract (Section 5).
   - Split the countries into emerging and developed markets with a rule you state (the main text does not list them) and re-estimate for price without the seven country factors: with only about six countries per group they cannot be estimated. Compare only the brand factors with Table 13, which covers price; the category factors stay too collinear. The simulated effects are the same in every country, so a difference between your two groups is noise, not a finding.
6. **Push further: plausibility and allocation.**
   - Start a brand at Table 6's median price elasticity and apply Table 7's p10 and p90 annual changes for ten years. Where does it end up, and what does that say about a linear trend over 16 years? Compare with `answer_key_elasticity_paths.csv`.
   - For one brand, recompute the assortment-versus-distribution allocation of Table 10 (equal unit costs) from its first and last windows. Take a brand whose two elasticities are positive in both windows, such as `brand_id` 1036; only about one brand in ten qualifies, and with one negative elasticity the rule gives a share below 0% or above 100%. With two negative ones the share looks normal but means nothing. Is the paper's 19.9% a share of the budget or a ratio of the two elasticities?

## 7. Reproduce the files

```bash
python generate.py
```

Seeded (`SEED = 20270126`) and deterministic; requires `numpy`, `pandas` and a copy of the whole repository, because it imports `common/msdata.py`. It overwrites `data/` and `DATA_DICTIONARY.md`. It takes a few seconds.
