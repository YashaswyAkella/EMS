# Nam & Kannan (2014): The Informational Value of Social Tagging Networks

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Nam, H., & Kannan, P. K. (2014). The informational value of social tagging networks. *Journal of Marketing, 78*(4), 21–40. https://doi.org/10.1509/jm.12.0151 |
| **Course block** | Digital and AI-Enabled Strategies (Sessions 9–10) |
| **Paper type** | Empirical: secondary panel data (social bookmarking tags + CRSP + Compustat + I/B/E/S + news and blog counts) |
| **Unit of analysis in the paper** | Brand (= monobrand firm) × calendar quarter |
| **Raw files here** | 16 CSV files, 101,658 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

- **Data sources:** public bookmarks and the tags users attached to them on the bookmarking site Delicious, collected per corporate brand name, plus the site's monthly search counts for every key tag and brand name (pp. 29–30); a three-rater valence coding of the tags (p. 31); CRSP and Compustat for returns and accounting data (p. 30, Table 4); Fama–French–Carhart factors from Kenneth French's website (Eq. 4, p. 32); I/B/E/S analyst forecasts (p. 32); monthly article counts from Factiva and blog-post counts from Google Blog Search (p. 32); the Interbrand Best Global Brands lists 2006–2009 (p. 32).
- **Sample frame and period:** monobrand firms in consumer markets such as retail, consumer electronics and Internet services (p. 29). Financial data run from 2006Q1 to 2010Q1; bookmarks before 2006 are dropped because the site's user base was still growing (p. 30). Media and blog counts cover January 2006 to May 2010 (p. 32). Everything is matched by calendar quarter (p. 30).
- **Sample construction / filters:** more than 100 bookmarks per month on average; US-based and US-listed; at least ten quarters of financial data between 2006Q1 and 2010Q1; no serious M&A in that window; and no more than 5% unrelated bookmarks in a hand-checked sample of 100 per brand (pp. 29–30). For the tags, 2,000 bookmarks per firm give a dictionary of 60,377 tags. Of these, 7,019 "key tags" appear on more than five brand bookmarks, and each brand keeps the tags that together account for 99% of its brand–tag co-occurrences (p. 30).
- **Final sample:** 683,822 bookmarks for 44 firms in 14 markets (p. 30; footnote 6 lists the NAICS codes); 710 brand-quarters in Tables 5–7 (pp. 34–36). Fifteen brands are in the Interbrand top 100 in every year from 2006 to 2009, and 18 brands count as strong under the two-of-three rule (p. 32).
- **Key measures:** see Section 3 (definitions in Table 4, p. 30, and Eqs. 1–7, pp. 31–33).

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/site_posts.csv` | Delicious bookmarks crawled by brand-name tag | bookmark (user × page × date, all tags in one string) | 67,061 |
| `data/site_tag_trends_monthly.csv` | Delicious tag search: site-wide monthly volume per tag | tag (one column per month, Oct 2005–May 2010) | 1,070 |
| `data/tag_valence_ratings.csv` | the authors' valence coding by three raters | tag × rater | 2,652 |
| `data/relevance_check_sample.csv` | hand check of 100 bookmarks per brand | brand × sampled bookmark | 5,300 |
| `data/brand_firm_map.csv` | the authors' list of corporate brands and their firms | candidate brand | 53 |
| `data/firm_header.csv` | Compustat company header | firm | 53 |
| `data/compustat_fundq.csv` | Compustat Fundamentals Quarterly | firm × fiscal quarter | 1,351 |
| `data/ccm_link.csv` | CRSP/Compustat Merged link table | link period | 53 |
| `data/crsp_msf.csv` | CRSP Monthly Stock File | security × month | 4,589 |
| `data/ff_factors_monthly.csv` | French data library, monthly factors (percent) | month | 90 |
| `data/ibes_detail_eps.csv` | I/B/E/S detail history, quarterly EPS estimates | analyst estimate | 12,669 |
| `data/ibes_actuals_eps.csv` | I/B/E/S actuals | firm × fiscal quarter | 1,019 |
| `data/factiva_monthly.csv` | Dow Jones Factiva article counts | brand × month | 2,809 |
| `data/blog_search_monthly.csv` | Google Blog Search hit counts | brand × month | 2,809 |
| `data/brand_ranking.csv` | Interbrand Best Global Brands (sample candidates only) | year × ranked brand | 64 |
| `data/sdc_ma_deals.csv` | M&A deal database (SDC-style) | deal | 16 |

```mermaid
flowchart LR
  P["site_posts"] --> T["bookmark x tag tokens (lower case, duplicates removed)"]
  RS["relevance_check_sample"] --> S["sample screens: 44 brands"]
  H["brand_firm_map + firm_header"] --> S
  CQ["compustat_fundq"] --> S
  MA["sdc_ma_deals"] --> S
  S --> T
  T --> K["key tags, 99% refinement, co-occurrence a_ijt"]
  TR["site_tag_trends_monthly"] --> K
  TR --> SP["socially popular tags: top-N volume growth"]
  V["tag_valence_ratings"] --> PN["positive and negative tag sets"]
  PN --> SP
  H --> CF["competitor sets: NAICS 6, 4 or 2 digits"]
  K --> TM["VolBK, SocialPop, Positive, Negative, CatDominance, Connectedness"]
  SP --> TM
  PN --> TM
  CF --> TM
  CR["crsp_msf + ccm_link"] --> AR["FFRET: Carhart abnormal return (Eq. 4)"]
  FF["ff_factors_monthly"] --> AR
  CQ --> ACC["Sales, ROA, SGA, MktValue, BkMk"]
  IB["ibes_detail_eps + ibes_actuals_eps"] --> EPS["UDEPS"]
  FA["factiva_monthly"] --> MB["Media, Blogs"]
  BL["blog_search_monthly"] --> MB
  RK["brand_ranking"] --> ST["ST: strong +1, weak -1"]
  MB --> ST
  TM --> UD["unanticipated changes (Eq. 6 and 7)"]
  MB --> UD
  ACC --> UD
  AR --> UD
  UD --> M[("stock response model, Eq. 5")]
  AR --> M
  EPS --> M
  ST --> M
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Brand bookmarks N<sub>t</sub>(F<sub>i</sub>) | Drop exact duplicate rows of `site_posts`, split `tags` on spaces, lower-case, keep each tag once per bookmark. A bookmark belongs to brand *i* if one of its tags is exactly `brand_xxx`. Quarter = calendar quarter of `saved_date` | pp. 30–31 |
| Brand familiarity (VolBK) | log of N<sub>t</sub>(F<sub>i</sub>) | Table 4, p. 30 |
| Key tags | Non-brand tags on more than five bookmarks of the final brands; then, brand by brand, rank the tags by co-occurrence count and keep them until 99% of the brand's co-occurrences are covered | p. 30 |
| Affiliation network a<sub>ijt</sub> and cosine a′<sub>ijt</sub> | a<sub>ijt</sub> = bookmarks of brand *i* carrying tag *j* in quarter *t*; a′<sub>ijt</sub> = a<sub>ijt</sub> / √(N<sub>t</sub>(F<sub>i</sub>) · N<sub>t</sub>(K<sub>j</sub>)), with N<sub>t</sub>(K<sub>j</sub>) the quarter's sum of the tag's site-wide monthly counts in `site_tag_trends_monthly` | Eq. 1a–1b, p. 31 |
| Social popularity (SocialPop) | Per quarter, rank the non-negative, non-brand tags in `site_tag_trends_monthly` by volume growth from *t*−1 to *t* and take the top N; SocialPop = share of the brand's tags that are popular. Decide whether "number of tags" means distinct tags or tag occurrences, and whether growth is absolute or relative | p. 31; Table 4 |
| Positive, Negative | Majority vote of the three raters in `tag_valence_ratings` (report Fleiss' kappa); number of positive (negative) tags on the brand's bookmarks divided by N<sub>t</sub>(F<sub>i</sub>) | Eq. 2, p. 31 |
| Competitor set CF<sub>i</sub> | The other final brands with the same NAICS code in `firm_header`; if there are none, the same first four digits, otherwise the same first two | p. 31 and footnote 7 |
| Category dominance | Σ<sub>j</sub> Σ<sub>i′∈CF<sub>i</sub></sub> a′<sub>ijt</sub> a′<sub>i′jt</sub> | Eq. 3a, p. 31 |
| Competitors' connectedness | For each tag of brand *i* in quarter *t* (a<sub>ijt</sub> > 0), count the competitors that also have it; average over the brand's tags | Eq. 3b, p. 31 |
| Abnormal return (FFRET) | Link `gvkey` to `permno` with date-valid rows of `ccm_link`; regress the monthly `ret` minus `rf` on `mktrf`, `smb`, `hml`, `mom` firm by firm (factors are in percent); abnormal return = actual minus fitted, summed over the quarter's three months | Eq. 4, p. 32 |
| MktValue, BkMk | log(`prccq` × `cshoq`) and log(`ceqq` / (`prccq` × `cshoq`)), after mapping fiscal quarters to calendar quarters; choose the timing (end of *t* or of *t*−1) | Table 4, p. 30 |
| Sales, ROA, SGA | log(`saleq`); operating ROA from `oibdpq` / `atq`; `xsgaq` / `atq` | Table 4, p. 30; Table 5, p. 34 |
| UDSale, UDROA, UDSGA | Standardised residuals of Eq. 7: the metric on its seasonal lag (*t*−4) and the lagged seasonal change, with random firm and time effects | Eq. 7, p. 33 |
| UDEPS | I/B/E/S actual EPS minus the median of the analysts' latest estimates before the announcement | p. 32; Table 4, p. 30; p. 33 |
| Media, Blogs | log of the quarterly sums of `n_articles` and `n_blog_posts` | Table 4, p. 30; p. 32 |
| UD tag metrics, UDMedia, UDBlogs | Standardised residuals of Eq. 6: the metric on its own lag, lagged sales and lagged FFRET, with random firm and time effects | Eq. 6, p. 33 |
| Brand strength (ST) | Strong if at least two of three hold: in the ranking in every year 2006–2009; above-median blog volume; above-median Factiva volume (Jan 2006–May 2010, among the 44); ST = +1 if strong, −1 otherwise | p. 32; Table 7 note |
| Model | FFRET on MktValue, BkMk, UDSale, UDEPS, UDSGA, UDMedia, UDBlogs, the six UD tag metrics, UDCatDominance × ST and UDConnectedness × ST, brand fixed effects, four year dummies, White standard errors | Eq. 5, pp. 32–33; Table 7, p. 36 |

## 4. Raw-data quirks you will have to handle

- **One string of tags per bookmark.** Tags are space-separated, in the user's order and capitalisation (about 7,500 rows contain capitals); after lower-casing, a bookmark can carry the same tag twice. Some bookmarks carry only the brand tag. The crawl left 241 exact duplicate rows.
- **Brand tags are easy to over-match.** Sub-brand tags such as `brand_017_pro` start with the brand tag. 1,107 bookmarks carry two brand tags and 4 carry three; they count for every brand involved.
- **The window is wider than the paper's.** Bookmarks start in October 2005 and run to the end of May 2010, so 2010Q2 has only two months. The paper drops pre-2006 data, yet Eq. 6 needs a lagged level. Taking 2006Q2–2010Q1 gives at most 44 × 16 = 704 brand-quarters, fewer than the 710 in Tables 5–7: what did the authors include?
- **A long tail of tags.** About 6,600 distinct tags appear on brand bookmarks; most are one-off compounds. The trend file covers the site's tag list: every key tag, the brand tags and some community tags that never appear with a brand. Its counts are site-wide, case-insensitive and free of crawl duplicates.
- **Ambiguous brand names.** Two candidate brand names also mean something else, so part of their bookmarks is off-topic; see `relevance_check_sample`. One brand has exactly 5 unrelated bookmarks out of 100. The rule says *more than* 5%, so watch floating-point comparisons.
- **Rater disagreement.** Twenty tags have a 2–1 split. Some words (for example `recall`, `outage`, `layoffs`) and trending bad-news topics are coded negative by some or all raters. Negative tags must leave the popular-tag list (p. 31).
- **Screens you must reconstruct.** Two brands fall below the scaled volume threshold. One firm is Canadian (`loc`), one trades OTC (`exchg` 19) and has no CRSP link, one listed in 2008 and one went private in 2008. There is a large completed acquisition (55% of the acquirer's assets, 2007), a withdrawn one (70%, 2008) and a completed mid-sized one (15%, 2008). The paper does not define "serious".
- **NAICS codes.** One firm reports a five-digit code (33411), so no other firm shares its six digits; the four-digit rule then gives it six competitors. NAICS 339931 has a single firm. Footnote 6 lists 15 codes for "14 markets".
- **Fiscal calendars.** Retailers' fiscal years end in January, so their quarters end in January, April, July and October. Two firms end the year in June and one in September, so `fyearq`/`fqtr` do not follow calendar quarters.
- **CRSP and links.** `date` is the last trading day, not the month end. There are 56 negative prices (bid/ask averages). One firm changes `permno` on 2007-07-01, so it has two link rows, and some links are type `LU`. The IPO month has a missing return. Returns are decimals; the factors are in percent.
- **Analyst data.** Every revision is kept, and some analysts have only stale estimates (more than 90 days old). Page 32 says median, Table 4 says mean, and p. 33 describes the subtraction the other way round. The I/B/E/S actual differs from Compustat `epspxq` in about a quarter of the firm-quarters ("street" EPS). One firm has no I/B/E/S ticker.
- **Media and blog counts.** Some brand-months have zero articles (log of zero). Blog counts above 1,000 are rounded to three significant digits.
- **Brand rankings.** The ranking file lists only sample candidates. Fifteen appear in all four years and three only in some years: reading "from 2006 to 2009" as "any year" gives 19 strong brands instead of 18.
- **Definitions that do not fit the numbers.** Table 4 calls Sales "log sales scaled by total assets", but Table 5's mean of 8.04 matches log sales in USD millions. Table 5's ROA of .174 matches an annualised operating ROA (4 × `oibdpq` / `atq`; assumed). Table 4 dates MktValue and BkMk "at quarter *t*". `oibdpq` is missing in about 2% of firm-quarters.
- **Scale (assumed).** This synthetic site is about 1/25 of Delicious, so the 100-per-month threshold becomes 4, log volumes are about ln 25 ≈ 3.2 lower, and the top-500 popular tags (about 7% of the 7,019 key tags) correspond to roughly 50–100 of the 836 key tags here.

## 5. How the synthetic data were calibrated

- **Matched to the paper:** 44 brands survive the screens (53 candidates), with 18 strong brands, 15 of them ranked in all four years (pp. 30, 32). NAICS codes are from footnote 6. Fleiss' kappa is about .92 (paper .904, p. 31). Means (SDs) from our own construction of the variables (2006Q2–2010Q1, N = 704, top-100 popular tags by absolute growth), with Table 5 (p. 34) in brackets:
  - FFRET −.009 (.158) [−.023 (.156)]
  - VolBK 4.06 (.76) [7.26 (1.78), i.e. 4.04 after subtracting ln 25]
  - SocialPop .25 (.10) [.19 (.07)]
  - Positive .27 (.21) [.26 (.13)]
  - Negative .10 (.12) [.10 (.10)]
  - CatDominance .28 (.17) [.25 (.23)]
  - Connectedness 1.40 (.80) [1.87 (1.47)]
  - Media 4.20 (1.21) [4.13 (1.28)]
  - Blogs 11.00 (2.00) [11.11 (1.93)]
  - Sales 8.14 (1.22) [8.04 (1.28)]
  - EPS surprise .044 (.154) [.042 (.161)]
  - ROA .178 (.058) [.174 (.069)]
  - SGA .081 (.041) [.075 (.036)]
  - MktValue 9.97 (1.32) [9.94 (1.26)]
  - BkMk −.50 (.81) [−.50 (.75)]
- **Built-in relationships (direction only):** each brand has quarterly latent states that drive its tags. Their innovations move abnormal returns in the directions of Table 7, col. 4 (p. 36):
  - positive: trend links (SocialPop), positive evaluation, category dominance (more so for strong brands), sales and earnings surprises, book-to-market;
  - negative: negative evaluation, connectedness for strong brands (positive for weak brands), SG&A and size;
  - about zero: bookmark volume, media and blogs.

  Correlations among the innovations follow the signs of Table 6 (p. 35). A general "evaluative tagging" state moves positive and negative tags together. Our check, with standardised residuals from fixed-effects versions of Eqs. 6–7, ran Eq. 5 with brand effects, year dummies and White errors (N = 704):
  - 14 of 15 signs in col. 4 agree with the paper. UDBlogs is +.0002 here and −.0011 in the paper; both are insignificant.
  - Tag metrics: SocialPop +.016 (t 2.8), Positive +.013 (2.2), Negative −.012 (−2.3), CatDominance +.012 (1.9), Connectedness +.001 (0.1).
  - Interactions: CatDominance × ST +.017 (2.8), Connectedness × ST −.017 (−2.7).
  - Controls: UDSale +.012 (2.2), UDEPS +.11 (2.9), BkMk +.12 (2.9), MktValue −.07 (−1.5), UDSGA −.006 (−1.1).
  - The signs hold for the top 50 or 200 tags, for relative instead of absolute growth, and with mixed-model residuals. R² within brands is .20 in col. 4; the paper reports .126.
- **Not matched / simplified (assumed):**
  - **Scale and volumes.** The 1/25 scale, and a compressed spread of bookmark volume across brands, to keep `site_posts.csv` near 4 MB.
  - **Vocabulary and assignments.** The tag vocabulary (generic English words, synthetic brand and sub-brand tags), every tag-type rate, the trending-topic calendar, the number of firms per NAICS code, which candidate fails which screen, and all fiscal-year ends.
  - **Effect sizes.** The latent effects on returns are 2–3 times Table 7's coefficients. The tag metrics built from these smaller counts measure the latent states with error (correlations of about .4–.7 with the truth), so the estimated coefficients land near the paper's.
  - **Level misses.**
    - Connectedness is lower and Positive more dispersed than in Table 5, because tag sets are smaller at this scale.
    - UDPositive–UDNegative correlate .22 (paper .37).
    - UDMedia comes out significantly negative (−.013, t −2.4), whereas the paper's coefficient is insignificant.
  - **Valuation ratios.** The direct book-to-market effect is small. Much of the BkMk coefficient comes from fixed effects on a persistent ratio whose changes move with returns.

## 6. Exercises

1. **Read first.** Read "Data" and "Social tagging data collection" (pp. 29–30), Table 4 (p. 30) and the metric definitions (p. 31). For each tag metric write down what is counted (bookmarks, distinct tags or tag occurrences), over which window, and what N<sub>t</sub>(K<sub>j</sub>) refers to. List every place where the text leaves you a choice.
2. **Build the sample.** Apply the screens of pp. 29–30 to the 53 candidates, in order, and report how many brands each removes. What threshold did you use for "serious" M&A, and what happens to N if you change it? Compare your brand-quarters with the 710 in Table 5 (p. 34).
3. **Construct the variables** in Section 3 and reproduce Table 5 (p. 34) and the correlations of Table 6 (p. 35), including Fleiss' kappa (p. 31). Which metrics differ most from the paper? Which differences come from the smaller number of bookmarks per brand-quarter, and which from your definitional choices?
4. **Estimate the main model.** Obtain the unanticipated changes from Eqs. 6–7 (p. 33), first with random firm and time effects as in the paper, then with fixed effects. Estimate Eq. 5 column by column and compare signs and significance with Table 7 (p. 36). Check which way your EPS surprise is signed (pp. 32–33).
5. **Push further.** Re-run Eq. 5 with the robustness variants on pp. 36–37:
   - first differences of the tag metrics instead of Eq. 6 residuals;
   - several popular-tag cut-offs, scaled to this site, with absolute and relative growth;
   - each single-criterion definition of brand strength;
   - competitor sets built from tag sharing instead of NAICS codes (footnote 7, p. 31), checking how strongly the two versions of each competitive metric correlate.

   Which conclusions move? Finally, ask whether a lagged valuation ratio with about 16 quarters per firm and brand fixed effects can give an unbiased BkMk coefficient.
6. **Boxes and arrows.** Draw the conceptual model of Figure 5 (p. 27) and label each box with the column(s) in these files that measure it.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).
