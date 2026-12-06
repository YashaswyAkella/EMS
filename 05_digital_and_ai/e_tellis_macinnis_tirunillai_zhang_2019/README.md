# Tellis, MacInnis, Tirunillai & Zhang (2019): What Drives Virality (Sharing) of Online Digital Content?

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Tellis, G. J., MacInnis, D. J., Tirunillai, S., & Zhang, Y. (2019). What drives virality (sharing) of online digital content? The critical role of information, emotion, and brand prominence. *Journal of Marketing, 83*(4), 1–20. https://doi.org/10.1177/0022242919841034 |
| **Course block** | Digital and AI-Enabled Strategies (Sessions 9–10) |
| **Paper type** | Empirical: content analysis (human coding of YouTube video ads) combined with share counts collected from social-media APIs |
| **Unit of analysis in the paper** | video ad (Study 1: 345 ads; Study 2: 512 ads) |
| **Raw files here** | 11 CSV files, 51,405 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

Paraphrase only, with page and table pointers so readers have to open the paper:

- **Data sources:** Study 1 used the YouTube API for every ad a set of brand channels uploaded and for each channel's subscriber count at upload. It also queried the share-count APIs of Facebook, Twitter, Google+ and LinkedIn every hour from upload onwards. Smaller platforms such as StumbleUpon and Pinterest were tracked but left out of the total (p. 8). Three trained coders rated each ad on 0–5 scales, and two other coders rated price (pp. 9–10, Table 2; full instrument in Web Appendix Table A3). Study 2 drew a fresh random pool of YouTube ads and took the same API fields plus availability, views, likes and dislikes. Two new coders used 1–5 scales, and a third coder settled their disagreements (p. 14).
- **Sample frame and period:** Study 1 tracked the channels of the 2012 top-100 U.S. advertisers that had a matching channel. It added brands that were active on YouTube: at least one upload a month and at least one ad above one million views in the previous year. That gave 109 brands, whose 1,962 uploads between 25 November 2013 and 4 March 2014 were tracked (p. 8). Study 2 drew about 7,700 ads uploaded between January 2014 and February 2017 (p. 14; p. 3 gives December 2016 as the end).
- **Sample construction / filters:** In Study 1 the dependent variable is the sum of shares on the four major platforms during the first 30 days after upload (p. 8). Because shares are very skewed, ads were sampled in four strata cut at the 50th, 75th and 90th percentiles of shares (roughly 100, 1,000 and 10,000 shares; fn. 6), with 90 ads drawn per stratum. Fifteen duplicate uploads were then removed (p. 9). In Study 2 the pool was screened for English-language titles (automatic detection plus a manual check), for offers aimed at U.S. customers, and for copies or compilations of older ads, then stratified on shares (p. 14).
- **Final sample:** Study 1 has 345 ads from 79 brands, 50 of them from the top-100 list (pp. 8–9). Study 2 has 512 ads from 228 brands; 42 brands and a single ad appear in both studies (pp. 3, 14). Equation 1 (p. 11) is a mixed-effects model of standardised log shares with a brand random intercept. Study 1 estimates are in Tables 3–5 (pp. 12–14), Study 2 results are summarised on p. 15 (full table in Web Appendix Table A7), and the Study 3 prediction results are in Tables 6–7 (pp. 16–17).
- **Key measures:** see Section 3 below. The descriptive statistics, the item frequencies and the emotion loadings are in the online Web Appendix (Tables A2–A5), not in the article. The synthetic data are therefore calibrated to the figures quoted in the text (pp. 8–10, 17).

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/channels.csv` | Researchers' list of brand channels (Web Appendix Table A1) | brand channel (Study 1 tracked + Study 2 pool) | 849 |
| `data/s1_videos_tracked.csv` | YouTube API video + channel fields, Study 1 sampling frame | uploaded ad (incl. re-uploads) | 1,962 |
| `data/s1_share_polls.csv` | Hourly share-count API log (thinned) for six platforms | ad × poll | 21,362 |
| `data/s1_sample_draw.csv` | Stratified random draw, 90 per stratum | drawn ad | 360 |
| `data/s1_coder_ratings.csv` | Coding sheets of three coders (0–5, 0/1, categories, seconds) | coded ad × coder | 1,035 |
| `data/s1_price_coding.csv` | Price-level coding by two further coders | coded ad × price coder | 690 |
| `data/s2_youtube_videos.csv` | YouTube API fields of the Study 2 pool, pulled once | ad | 7,700 |
| `data/s2_screening.csv` | Language detection and manual screening of the pool | ad | 7,700 |
| `data/s2_share_scrape.csv` | Share counts from the four platforms' APIs, pulled once | ad | 7,700 |
| `data/s2_sample_draw.csv` | Stratified random draw of eligible ads | drawn ad | 512 |
| `data/s2_coder_ratings.csv` | Two coders (1–5 scales) + third coder on disagreements | coded ad × coder | 1,535 |

```mermaid
flowchart LR
  subgraph RAW1["Study 1 raw files"]
    CH["data/channels.csv"]
    V1["data/s1_videos_tracked.csv"]
    P1["data/s1_share_polls.csv"]
    D1["data/s1_sample_draw.csv"]
    C1["data/s1_coder_ratings.csv"]
    PR["data/s1_price_coding.csv"]
  end
  P1 --> SH["30-day shares on 4 major platforms"]
  V1 --> SH
  SH --> SMP["strata check and 360 to 345 ads"]
  D1 --> SMP
  V1 --> SMP
  C1 --> CONS["consensus codes and reliability"]
  CONS --> INFO["information x new product"]
  PR --> PRICE["price dummies"]
  CONS --> EMO["6 emotion components: PCA + varimax"]
  CONS --> DRAMA["dramatisation, surprise, characters"]
  CONS --> BRAND["brand timing, brand seconds per ad second"]
  V1 --> CTRL["log length + square, log subscribers at upload"]
  CH --> RE["brand random intercept"]
  SMP --> M1[("Eq. 1 mixed model: Tables 3 and 5")]
  INFO --> M1
  PRICE --> M1
  EMO --> M1
  BRAND --> M1
  CTRL --> M1
  RE --> M1
  DRAMA --> M4[("Table 4: drama elements to emotions")]
  EMO --> M4
  subgraph RAW2["Study 2 raw files"]
    V2["data/s2_youtube_videos.csv"]
    SC["data/s2_screening.csv"]
    SS["data/s2_share_scrape.csv"]
    D2["data/s2_sample_draw.csv"]
    C2["data/s2_coder_ratings.csv"]
  end
  V2 --> R2[("Study 2: Eq. 1 replicated, p. 15")]
  SC --> R2
  SS --> R2
  D2 --> R2
  C2 --> R2
  M1 --> P3[("Study 3: logit prediction, Tables 6-7")]
  R2 --> P3
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Number of shares (DV, Study 1) | Age of each poll = `polled_at_utc` − `published_at_utc`. For each ad and platform take the last non-missing cumulative count with age ≤ 720 hours, then sum Facebook, Twitter, Google+ and LinkedIn (not StumbleUpon or Pinterest). Use log(1 + shares) (or another rule for zeros), standardised within the sample | p. 8; p. 11 |
| Sampling strata | 50/75/90% quantiles of 30-day shares over the 1,962 tracked ads; compare with `s1_sample_draw.stratum` | p. 9, fn. 6 |
| Analysis sample | Drawn ads minus re-uploads: an upload whose channel, title and duration repeat an earlier upload. Result: 345 ads, 79 brands (`channels.s1_selection_route` for the top-100 count) | pp. 8–9 |
| Consensus codes (Study 1) | Per ad and item: the value at least two coders agree on, otherwise the mean of the three ratings. Categorical items need your own rule for a three-way split. Brand seconds: average the coders | p. 10 |
| Intercoder reliability | Percentage agreement, kappa and tau across coder pairs or items, with and without `brand_seconds`; share of items on which all three coders differ | p. 10 |
| Information-focused content (H1) | Consensus `argument`, standardised | pp. 9, 11 |
| New product (H2a) | Consensus `new_product` (0/1); interact with standardised argument | p. 9; Eq. 1 |
| Price level (H2b) | `s1_price_coding.csv` (two coders; the rule for disagreements is not stated). Dummies for moderate and high, low as reference; interact with argument | pp. 9, 11 |
| Discrete emotions (H3) | PCA with varimax rotation of the 11 emotion items (drop the absent `emo_anger`, `emo_disgust`, `emo_hatred`; see Section 5 on `emo_deprivation`, `emo_failure`). Keep six components, label them from the loadings and use standardised component scores | pp. 10–11; Web App. Table A5 |
| Dramatisation (H4) | Mean of consensus `character` and `plot` | p. 10 |
| Character types (H4) | `celebrity`, `cartoon`, and baby/animal = 1 if `baby` or `animal` | p. 10; Table 4 |
| Surprise, suspense (H4) | Consensus `surprise`, `suspense` (and `surprise_location`) | p. 10; Table 4 |
| Brand prominence (H5) | Brand frequency = mean `brand_seconds` / ad length. Timing dummies from `brand_location` (none, early, intermittent; end = reference) | pp. 10–12 |
| Ad length (control) | Parse `duration_iso8601` to seconds; log, standardise, add the square | pp. 11, 13 |
| Channel popularity (control) | log `channel_subscribers_at_upload`, standardised | pp. 8, 11 |
| Timeliness (control) | Consensus `timeliness` | p. 10 |
| Brand random intercept | `channel_id` (channel = brand) | p. 11 |
| Shares by platform | Same 30-day rule, one platform at a time | pp. 13–14, Table 5 |
| Study 2 sample and codes | Keep `lang_manual_check == "en"`, `targets_us_market == 1`, `content_type == "original_ad"` (and public videos). Strata on total shares. Consensus = the shared value when S2_C1 and S2_C2 agree, otherwise S2_C3's rating | p. 14 |
| Study 3 classifier | High vs low shares at the median. Predictors coded high/low at their means, controlling for length. Logit; precision, recall and F1, within study (5-fold, 80/20) and from Study 1 to Study 2 | p. 16, Eqs. 2–4 |

## 4. Raw-data quirks you will have to handle

- Ad length comes as an ISO-8601 duration string (`PT1M35S` = 95 s), as the YouTube API returns it.
- Share counts are **cumulative** and are polled at irregular ages. Polls continue after day 30, so taking the last poll overstates 30-day shares for about 490 ads. About 2% of platform cells are blank (failed API call) and about 1% of polls are missing altogether: carry the last value forward. The 30-day poll itself is always present.
- The poll file has six platforms; the paper's total uses four.
- About 10% of tracked ads are never shared, so log(shares) needs a rule for zeros. The paper does not state one.
- The Study 1 sampling frame contains re-uploads of the same ad (same channel, title and length). Fifteen of the 360 drawn ads are such duplicates, and only 345 ads were coded.
- Coder files are long (one row per ad × coder). Price is in its own file, rated by two different coders. In Study 2 the third coder (`S2_C3`) has values only for the items on which `S2_C1` and `S2_C2` disagreed.
- Categorical items are numeric codes: `brand_location` 0 none, 1 early, 2 end, 3 intermittent; `surprise_location` 0 none … 4 throughout. End placement is the paper's reference category, not code 0.
- `emo_anger`, `emo_disgust` and `emo_hatred` are always 0 (absent, p. 10). `emo_deprivation` and `emo_failure` are almost always 0.
- Babies and animals are coded separately; the paper combines them.
- Scales differ across studies: 0–5 in Study 1 and 1–5 (3 = midpoint) in Study 2.
- `brand_seconds` is a count by each coder, so coders rarely agree exactly (lowest agreement of all items, as on p. 10).
- Study 2 was pulled once, at data collection in 2017. Its shares are therefore lifetime totals for ads of very different ages. Its `channel_subscribers` is the count at collection, not at upload as in Study 1, and viral ads raise later subscriber counts.
- The Study 2 pool includes non-English titles (the automatic and manual language checks disagree for about 4% of ads), non-U.S. offers, compilations, blooper reels, re-uploads of older ads, and unlisted, private or deleted videos (views or likes blank).
- One ad appears in both studies under the same `video_id`.
- `channels.csv` lists every channel in either study. Two tracked Study 1 channels uploaded nothing during the window.
- All timestamps are UTC.

## 5. How the synthetic data were calibrated

- **Matched to the paper:**
  - *Structure and counts.* 109 tracked channels, 1,962 ads in a 100-day window (25 Nov 2013 – 4 Mar 2014), four strata × 90 ads, 15 duplicates, 345 coded ads, 79 brands of which 50 are top-100 (pp. 8–9). Study 2: a pool of 7,700, 512 coded ads, 228 brands, 42 brands and one ad shared with Study 1 (p. 14).
  - *Shares.* About 10% of the tracked ads are never shared, and the median (88) is below 158 (p. 8). The strata cut points (50/75/90%) are about 90, 980 and 8,000 shares, against roughly 100, 1,000 and 10,000 in the paper (p. 9, fn. 6). Shares are summed over four platforms within 30 days (p. 8).
  - *Coding design.* Three coders plus two price coders in Study 1; two coders plus an adjudicator in Study 2; scales and item list follow Table 2 and pp. 9–10, 14.
  - *Reliability.* Pairwise agreement is .80 (.82 without brand seconds), against .76/.81 in the paper. Kappa pooled over items is .70 (paper .67/.70). Brand seconds has the lowest agreement. All three coders disagree on 2.5% of item ratings (paper about 4%) (p. 10).
  - *Ad length.* Median 60 s, first quartile 30 s (p. 10).
  - *Prevalences (p. 17).* Information-focused ads (argument above overall emotion) 58% (paper about 55%); strong positive emotion 5% (7%); strong dramatisation 10% (11%); surprise 13% (10%); babies or animals 2% (<3%); celebrities 29% (>26%); brand at the end 33% (30%).
  - *Emotion components.* Six varimax components with the four positive and two negative labels of p. 11. They explain about 85% (Study 1) and 83% (Study 2) of the variance of the 11 emotion items; p. 15 reports 85% for Study 2.
- **Built-in relationships (direction only):**
  - Equation 1 follows the signs of Table 3 for Study 1: information, the information × new-product and information × price interactions, new product, the four positive emotion components, brand timing, the inverted U in ad length, and subscribers.
  - Study 2 follows the signs on p. 15, including the inspiration × price interactions.
  - Drama elements, celebrities, babies/animals and cartoons drive the emotion components with the signs of Table 4.
  - LinkedIn shares react less to information and to entertainment cues than the other platforms (Table 5).
  - Fear, shame, timeliness and brand frequency have near-zero effects, as in Table 3.
- **Not matched / simplified (assumed unless a page is given):**
  - *Web Appendix not used.* Tables A1–A7 are not in the article, so item distributions, product categories, the price mix, coder error rates and the emotion loading pattern are assumed. The assumed pattern is pride/courage/triumph → inspiration; love/warmth → warmth; humour/joy → amusement; excitement; fear/sadness → fear; shame. Only the Table 2 items are generated, not all 60+ coded characteristics.
  - *Emotion items.* Table 2 lists 16 emotions and the text analyses 11; we assume deprivation and failure are the two besides anger, disgust and hatred that drop out. Sexual appeal is 0/1, following the text (p. 10), although Table 2 lists it with the rating scales. Table 2 also lists a separate "drama" item, generated here as `drama`; the dramatisation scale is still character + plot (p. 10).
  - *Share data.* The hourly polling log is thinned to 11 polls per ad. The API failure rates, the re-upload rate, zero inflation (3.5% of ads cannot be shared at all; the other zeros come from low sharing rates), the subscriber dynamics (viral ads add subscribers), the platform split (Facebook > Twitter > Google+ > LinkedIn) and small direct effects of celebrities and babies/animals on sharing (which produce the Table 5 pattern) are all assumed.
  - *Study 2 design.* Assumed: strata cut at the same quantiles with 128 ads each; the screening rates; and a single pull of shares, views and subscriber counts on 20 March 2017. Study 2 shares are therefore lifetime totals, not 30-day counts. The distributions of views, likes, dislikes and availability are also assumed: p. 14 lists these fields but not when they were pulled. Video titles are left out; the screening file gives the language detected from each title. The upload window follows p. 14 (to February 2017), not p. 3.
  - *Reliability and length mismatches.* Kendall's tau (about .74) is higher than the paper's .60–.63. The length distribution has a shorter right tail: the third quartile is about 100 s and 19% of ads run past two minutes, against about 120 s (p. 10) and 25% (p. 17).
  - *Secondary tables.* Only the effects the paper reports as significant in Tables 4 and 5 were targeted. There are only about 8 baby/animal ads, so these estimates are fragile. In this draw:
    - the baby/animal effects in Table 5 are positive but not significant;
    - baby/animal lowers the excitement component significantly (Table 4: about zero);
    - argument is significant on Google+ (Table 5: negative but not significant).
  - *Study 3.* Hit rates are lower than the paper's. Within-study F1 is about 68 (Study 1) and 65 (Study 2), against 69 and 68 in Table 6. Cross-study F1 is 63, against 72. In this draw, dropping the emotion predictors does not lower the cross-study F1, whereas Table 7 reports a sharp drop. Other draws of the same process lose 1–5 F1 points.
  - Effect sizes are not targeted; only signs are.

## 6. Exercises

1. **Read first.** Read the "Data Collection", "Data Sampling" and "Content Coding" subsections of Study 1 (pp. 8–10) and Table 2. List every step between an API response and a regressor in Equation 1. Mark which steps the article specifies and which it leaves open: zero shares, a three-way coder split on a categorical item, price disagreements.
2. **Build the sample.** Compute 30-day shares from `s1_share_polls.csv` (p. 8), reproduce the stratum cut points (p. 9, fn. 6) and check them against `s1_sample_draw.csv`. Reconcile the 360 drawn ads with the 345 coded ones and confirm the brand counts on p. 8. Then discuss what sampling on the dependent variable does to Equation 1, and how you would reweight the sample to represent all 1,962 ads.
3. **Construct the variables** in Section 3 and check them against the paper.
   - Compute the intercoder statistics and compare them with p. 10. Which way of computing kappa gets you close to .67?
   - Run the PCA with varimax (pp. 10–11). Decide how many components to keep and label them.
   - Check the prevalence figures quoted on p. 17. Where do you differ, and why might that be?
4. **Estimate the main model** (Equation 1, p. 11) with a brand random intercept and compare signs with Table 3. Then reproduce the logic of Table 4 (p. 13) and the platform models of Table 5 (p. 14). Two puzzles:
   - Table 3 has an "effect size (%)" column. How is it computed, and what does it mean when the dependent variable is standardised?
   - The paper reports VIFs of 7.17 and 6.64 for length and its square (p. 11). Which way of building the quadratic produces VIFs that large?
5. **Push further: Studies 2 and 3.**
   - Apply the Study 2 screening (p. 14), resolve disagreements with the third coder and re-estimate Equation 1 with inspiration × price added (p. 15).
   - Compare the subscriber variables of the two studies. Why does p. 8 insist on counts at upload, and what does a 2017 count do to the estimate? Study 2 shares are also lifetime totals: does ad age need a control?
   - Find the one ad coded in both studies and compare the two coding teams.
   - Run the Study 3 logit (p. 16) and compute precision, recall and F1 within and across studies (Equations 2–4). Compare with Tables 6–7.
6. **Boxes and arrows.** Draw Figure 1 (p. 3), label each box with the column(s) that measure it, and add the arrows tested in Table 4.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).

## 8. Real public data to try

> 🔗 **Real data, kept on the publisher's site.** The links in this section lead to the publisher's own pages. EMS holds no copy of these data: you get them from the publisher, under the publisher's terms. They are not the authors' data, and results from them are not a replication of the paper.

| | |
|---|---|
| **Publisher** | FiveThirtyEight |
| **Where** | [fivethirtyeight/superbowl-ads](https://github.com/fivethirtyeight/superbowl-ads) on GitHub: one CSV file, 244 ads |
| **Terms** | FiveThirtyEight's [data index](https://data.fivethirtyeight.com/), which lists this data set, states that its data sets are available under the Creative Commons Attribution 4.0 International licence unless otherwise noted. The repository itself has no licence file. The file links to videos on YouTube, which are other parties' content. |
| **What it holds** | Ads shown during the Super Bowls of 2000 to 2020 by the ten brands that advertised there most often. For each ad: the year, the brand, a link to the video where one was found, and seven yes/no codes assigned by FiveThirtyEight staff (funny, shows the product quickly, patriotic, celebrity, danger, animals, uses sex). |
| **Matches in this folder** | `s1_coder_ratings.csv` and `s2_coder_ratings.csv` |
| **How it differs** | Television ads from one event, not the paper's YouTube video ads (345 in Study 1, 512 in Study 2). One code per ad and item, so agreement between coders cannot be computed. Seven yes/no items chosen by journalists, not the paper's measures of information, emotion and brand prominence. No share counts. |
| **Checked** | 4 December 2026 |

**Try this.** With a classmate, code 30 of the linked ads on the seven items without looking at the published codes. Compute your agreement with each other and with the file, as you would for `s1_coder_ratings.csv`. Which items are hardest to agree on, and why?
