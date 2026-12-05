# Beichert, Bayerl, Goldenberg & Lanz (2024): Revenue Generation Through Influencer Marketing

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Beichert, M., Bayerl, A., Goldenberg, J., & Lanz, A. (2024). Revenue generation through influencer marketing. *Journal of Marketing, 88*(4), 40–63. https://doi.org/10.1177/00222429231217471 |
| **Course block** | Marketing Meets Wall Street / Influencer Marketing (Sessions 3–4) |
| **Paper type** | Empirical: secondary sales data from influencer-specific discount codes, linked to Instagram and third-party data, plus three field studies. **Built from the open-access full text of the article. The web appendices (A–L) were not available, so the reach and cost imputation and the field-study details are assumptions. Check them against the paper's Data section and web appendices.** |
| **Unit of analysis in the paper** | Sponsored Instagram feed posting with its own discount code: 2,808 postings by 1,698 influencers, codes created 2018–2021. Field studies: 319 influencers who posted stories in three campaigns |
| **Raw files here** | 12 CSV files, 101,272 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

This folder was built from the open-access full text of the article. Page numbers are journal pages. The paper refers to twelve web appendices (A–L) that we could not consult. Anything they specify is an assumption here: the manager survey (A), the example comments (C), how reach and payment were inferred (E–F), the robustness checks and matching (H–I) and the field-study material (J–L).

- **Source (p. 46):** a large European direct-to-consumer fashion firm (not named) provided influencer-specific discount codes created 2018–2021. Each code was shared in one sponsored Instagram feed posting, so there are 2,808 codes, 2,808 postings and 1,698 influencers. Influencers are invited on a rolling basis according to product fit. Handing out codes and payments is mostly automated for small accounts and handled personally for macro-influencers.
- **Totals (pp. 40, 46, 50):** the codes attribute 1,881,533 sold products (called "purchases" in the abstract) worth more than €17 million.
- **Outcomes (p. 46; Table 2, p. 48):** three ROI metrics chosen in a survey of influencer-marketing managers: revenue per follower, revenue per reach and return on influencer spend, ROIS = (revenue − cost) / cost. Reach and payment are not in the firm's data. They are inferred from industry sources. Page 46 works through one nano and one macro posting, which implies that about 29% vs 19% of followers were reached and that the fee was about €13 vs €7.5 per 1,000 followers. We used these two examples to set the synthetic rate card.
- **Independent variable and tiers (pp. 46–47; Table 2):** followers on the day of the sponsored posting, ranging from 1,219 to 1,399,480. Influencers are split at the quartiles: nano = bottom quartile (up to 8,496), macro = top quartile (from 49,845), micro = the middle half.
- **Mediators (p. 47; Table 2, p. 48):** *follower engagement* = likes + comments on the five postings before the sponsored one, divided by followers. *Influencer engagement* = the influencer's replies on the same five postings, divided by followers. Both are a mean over a mean: the five time-varying follower counts go into the denominator.
- **Controls (p. 49; Table 2, pp. 48–49):** 30 controls. Influencer: following, media count, days on platform, interest in the focal brand, sponsored postings, tone of previous postings, beauty score. Follower: age, female, Caucasian, fashion focus, home-country focus, geographic overlap, sponsored vs nonsponsored engagement, activity. Posting: likes, comments, replies, discount, length, tone, visual complexity, balance, clarity, sharpness, face shown. Timing: campaign area, weekend, time of day, time of year.
- **Model (pp. 49–50; Figure 3; Table 3, p. 52; Appendix C, pp. 59–60):** first an OLS total-effect model of log revenue per follower on log followers and all controls. Then a parallel mediation with both engagement measures as mediators and bootstrapped indirect effects (1,000 resamples). Both are repeated with revenue per reach and ROIS. Appendix C lists the logged variables and notes that likes were dropped because of collinearity.
- **Robustness (p. 51):** 12 robustness checks, propensity-score matching (Web Appendices H–I), and a check that the average item price is similar across tiers (€27.16–€28.15).
- **Text analysis (pp. 52–53; Table 4):** follower comments and influencer replies on the five earlier postings (570,603 comments and 136,714 replies in 16 languages) were translated and scored with LIWC-22, using per-posting medians. LIWC categories are regressed on log followers. Language style matching (LSM) is built from eight function-word categories with the formula on p. 53.
- **Field studies (pp. 53–55; Table 5, p. 54; Appendix D, p. 61):** three Instagram story campaigns run through two influencer-marketing platforms (Germany for Studies 1–2, the UK for Study 3). Only the bottom and top 25% of each platform's influencers were invited, and slots went first come, first served. Study 3 required at least 10,000 followers, because only those accounts could use swipe-up links. Influencers were paid in store vouchers. Sales were tracked with influencer-specific codes (Studies 1–2) or links (Study 3), and reach came from screenshots of the influencers' insights. The analysis compares mean revenue per follower between low and high tiers.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/code_registry.csv` | Firm's discount-code register | discount code | 2,975 |
| `data/influencer_crm.csv` | Firm's influencer-relations system | influencer | 1,774 |
| `data/shop_sales_daily.csv` | Online-shop orders aggregated by code and day | code × day | 17,523 |
| `data/instagram_posts.csv` | Posting data from a social-media data provider: postings that shared a code and the earlier postings | feed posting | 20,892 |
| `data/profile_snapshots.csv` | Profile snapshot on the posting day | posting that shared a code | 2,853 |
| `data/audience_reports.csv` | Audience-analytics report | posting that shared a code | 2,853 |
| `data/image_features.csv` | Image-analysis output | posting that shared a code | 2,853 |
| `data/comment_liwc.csv` | LIWC-22 scores of translated comments and replies | earlier posting × author group | 34,046 |
| `data/industry_benchmarks.csv` | Industry rate card for reach and fees (assumed) | follower bracket | 10 |
| `data/field_outreach.csv` | Platform outreach logs, Studies 1–3 | invited influencer | 15,051 |
| `data/field_campaign.csv` | Campaign records and insights screenshots | influencer with a slot | 382 |
| `data/field_orders.csv` | Orders through the field-study codes and links | order | 60 |

```mermaid
flowchart LR
  REG[code_registry] --> S["sample: 2,808 codes, 1,698 influencers"]
  SHOP[shop_sales_daily] --> REV[revenue per code]
  POSTS[instagram_posts] --> F[followers on posting day]
  POSTS --> MED[follower and influencer engagement, five earlier postings]
  BENCH[industry_benchmarks] --> RC[reach and cost]
  REV --> DV[revenue per follower, per reach, ROIS]
  F --> DV
  RC --> DV
  PROF[profile_snapshots] --> CT[30 controls]
  AUD[audience_reports] --> CT
  IMG[image_features] --> CT
  CRM[influencer_crm] --> CT
  POSTS --> CT
  S --> M[(total effect and parallel mediation, Table 3)]
  DV --> M
  F --> M
  MED --> M
  CT --> M
  LIWC[comment_liwc] --> T4[(LIWC regressions and LSM, Table 4)]
  FO[field_outreach] --> FS[(field studies, Table 5)]
  FC[field_campaign] --> FS
  FOR[field_orders] --> FS
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Sample | `code_registry`: `code_type == "influencer"`, `created_date` in 2018–2021, non-empty `post_id`. Check that every code has sales in `shop_sales_daily`. | p. 46 |
| Revenue | Sum `net_revenue_eur` over the code's rows in `shop_sales_daily`. The paper counts all sales made with the code, so decide (and report) whether you use a sales window. | p. 46 |
| Followers | `followers_at_post` of the posting that shared the code (`post_id` starting with P) | Table 2 |
| Nano / micro / macro | Quartiles of followers across the 2,808 postings | pp. 46–47 |
| Revenue per follower | revenue / followers | Table 2 |
| Revenue per reach | revenue / (followers × `reach_share_feed_post` of the follower's bracket in `industry_benchmarks`) | Table 2; Web Appendix E (not consulted) |
| ROIS | (revenue − cost) / cost, with cost = followers / 1,000 × `price_per_1000_followers_eur` of the bracket | Table 2; Web Appendix F (not consulted) |
| Follower engagement | For each posting that shared a code, take the influencer's five most recent earlier postings without the paid-partnership label. Divide the sum of likes + comments by the sum of `followers_at_post`. | p. 47; Table 2 |
| Influencer engagement | Sum of `replies_by_influencer` over the sum of followers, on the same five postings (left unlogged; see Section 4) | p. 47; Table 2 |
| Tone of previous postings | Mean `caption_tone_liwc` of the same five postings | Table 2 |
| Days on platform | `snapshot_date − first_post_date` (`profile_snapshots`) | Table 2 |
| Sponsored vs nonsponsored comparison | follower engagement − (likes + comments) / followers of the sponsored posting | Table 2, p. 49 |
| Other controls | `profile_snapshots` (following, media count, brand mentions, sponsored postings); `influencer_crm` (beauty score); `audience_reports`; the sponsored posting's row in `instagram_posts` (likes, comments, replies, caption length, tone); `discount_pct` and `campaign_area` from `code_registry`; `image_features` (n_faces > 0 = face shown); weekend, time of day and season from `posted_at_local` | p. 49; Table 2 and its note |
| Logs | log revenue per follower, followers, follower engagement, following, media count, brand interest, caption length, sharpness; log(1 + x) for sponsored postings, comments and replies (our choice, because these have zeros); likes left out | Appendix C notes, p. 60 |
| Total effect and mediation | OLS: (1) log RPF on log followers + controls; (2A) log FE on the same; (2B) influencer engagement on the same; (3) log RPF on log followers + both mediators + controls. Indirect effects are a1·b1 and a2·b2, with bootstrap CIs. Repeat with revenue per reach and ROIS (Models 2–3). | pp. 49–50; Figure 3; Table 3 |
| Table 4 | Regress each LIWC category in `comment_liwc` on the log followers of the earlier posting, separately for `author_group` = followers and influencer | pp. 52–53; Table 4 |
| LSM | For each function-word category c (ppron, ipron, article, prep, auxverb, adverb, conj, negate): 1 − abs(influencer − followers) / (influencer + followers + 0.0001). Average over the eight categories, then by influencer and tier. | p. 53 |
| Field-study ROI | Keep influencers in `field_campaign` with `posted_story == 1`. Revenue = sum of `field_orders.revenue` by `tracking_id`, and 0 when there are no orders. RPF = revenue / `followers_at_posting`. Compare low vs high tier within each study. | pp. 54–55; Table 5 |

## 4. Raw-data quirks you will have to handle

- **The register holds more than the sample.** It also has 45 codes created in early 2022, 110 codes that were never posted (36 of them still have sales, because codes leak) and 12 internal test codes (prefix TEST, 50% off, no influencer). If you filter only on dates or only on `post_id`, your N will not be 2,808.
- **Codes carry their discount.** The code string ends with the discount percentage, and `discount_pct` in the register is the value to use.
- **Sales are code × day totals, not orders.** About 1% of orders come before the posting day, because some codes are shared before the feed posting. About 6% of codes keep selling for months afterwards. About 85% of revenue arrives within a week of the posting. The paper does not state a window.
- **Gross vs net.** `gross_merch_value_eur − discount_eur = net_revenue_eur`. We assume the paper's revenue is net of the discount.
- **Every code in the sample sold at least once.** About 27% sold exactly one order, so revenue per follower is never zero and its log is defined. The paper's Table 2 shows a minimum of 0, which is presumably rounding.
- **One file for all postings.** `instagram_posts` mixes postings that shared a code (P…) with earlier postings (Q…). About 6% of the earlier postings are other brands' paid partnerships, which you must skip. Up to six nonsponsored earlier postings were scraped per sponsored posting, so you must choose the five most recent before it. When an influencer has several codes, earlier windows can overlap.
- **Followers change over time.** The five earlier postings have different follower counts, so "mean over mean" (p. 47) is not the same as averaging the five engagement rates.
- **Stale and irrelevant fields.** `followers_at_onboarding` in the CRM is recorded once and never updated, so do not use it as the independent variable. `handled_by` is not a variable in the paper.
- **Timing of third-party reports.** Audience reports are pulled up to ten days before the posting.
- **Units.** `file_size_kb` is in kilobytes, while Table 2 reports visual complexity as about 2×10⁻⁵, so the paper must have rescaled it in a way it does not state.
- **LIWC rows.** Earlier postings with no comments (or no replies) have no row. LIWC scores are medians over very different numbers of texts (`n_texts`).
- **Rate card.** `industry_benchmarks` gives bracket values, not a formula. Decide whether to use the bracket value or interpolate, and note that the paper's own method (Web Appendices E–F) is unknown to us.
- **Field-study funnel.** The outreach log has four outcomes. The number accepted matches Appendix D (70/73, 70/70, 56/43 low/high). Not all who accepted posted: the posted counts match Table 5 (68/70, 60/54, 36/31). Insights screenshots exist only for 68/19, 60/54 and 24/23 influencers, and `story_views_screenshot` is empty otherwise. Influencers without orders do not appear in `field_orders`. Study 3 is in GBP and adds a 10% commission.
- **Inconsistencies in the paper worth discussing:**
  - (a) 1,881,533 products for "over €17 million" works out to about €9 per product, but p. 51 reports item prices of €27–28 and footnote 1 (p. 47) reports €110–119 per buyer. Multiplying the Table 2 tier means also gives only about €9 million. We matched Table 2, the item price and revenue per buyer: about €8.6 million, 309,000 units and 73,500 orders.
  - (b) Median followers is 19,004 in the text (p. 46) but 19,044 in Table 2.
  - (c) The 95% CI reported for the follower-engagement indirect effect, [−.171, −.135], does not contain its point estimate of −.133 (p. 50).
  - (d) The Appendix C note lists influencer engagement as logged, but its coefficients (a2 = −.001, b2 = 30.9) only make sense for the raw ratio, so we treat it as unlogged.
  - (e) Field-study compensation differs between Table 5 (Study 1: €20/€60; Study 2: €30/€60) and Appendix D (Study 1: €10 or €20 / €30 or €60; Study 2: €20/€60). Our file follows Appendix D.
  - (f) The nano example on p. 47 has a follower engagement of .0019, far below the nano mean of .147 in Table 2.
  - (g) Visual complexity: see Units above.

## 5. How the synthetic data were calibrated

- **Matched exactly:** 2,808 codes and postings, 1,698 influencers, codes created 2018–2021, the follower range (1,219–1,399,480), and the field-study counts by study and tier (contacted, accepted, posted, insights reported; Appendix D and Table 5).
- **Matched approximately (Table 2, pp. 46–49, 51, 53–55):**
  - Followers: quartiles 7,922 / 19,201 / 47,846 (paper 8,496 / 19,044 / 49,845) and mean 52,809 (52,849).
  - Follower engagement: mean .090 and median .066 (.088, .063); nano .150 vs macro .056 (.147, .058).
  - Influencer engagement: mean .00098 (.001).
  - Revenue per follower: mean .140 and median .030 (.117, .030); nano .30, micro .10, macro .06 (.265, .080, .049).
  - Revenue per reach: median .117 (.117). ROIS: median 1.78 and mean 10.3 (1.66, 8.55).
  - Controls: most are within about 10% of the Table 2 means and medians. The exception is replies to the sponsored posting (mean 14 vs 17).
  - Revenue per buyer €114–117 (€110–119). Revenue per item €27.1–28.1 (€27.16–28.15).
- **Verification.** We rebuilt the variables from the raw files as in Section 3 and estimated the paper's models (throwaway script, not in the repository).

| Estimate | Paper | These data |
|---|---|---|
| Total effect of log followers on log revenue per follower (Table 3) | −.453 | −.431 |
| a1: log followers → log follower engagement | −.251 | −.241 |
| a2: log followers → influencer engagement | −.001 | −.0007 |
| Direct effect of log followers | −.297 | −.282 |
| b1: log follower engagement → log RPF | .531 | .501 |
| b2: influencer engagement → log RPF | 30.9 | 38.2 (t = 2.4) |
| Indirect effect via follower / influencer engagement / total | −.133 / −.023 / −.156 | −.121 / −.028 / −.149 |
| Bootstrap 95% CI, total indirect | [−.163, −.107] | [−.178, −.117] |
| Model 2 (revenue per reach): total / direct | −.332 / −.175 | −.312 / −.164 |
| Model 3 (ROIS): total / direct | −.303 / −.147 | −.283 / −.135 |
| Total-effect model R² / residual SE | .319 / 1.393 | .336 / 1.382 |
| Table 4, follower comments on log followers | negative for all reported categories | all ten negative |
| Table 4, influencer replies | tone and social negative; positive emotion, affiliation, netspeak positive; others not significant | same pattern (others not significant at 5%) |
| LSM nano / micro / macro (p. 53) | .886 / .868 / .855 | .885 / .870 / .857 |
| Field RPF low vs high, Study 1 / 2 / 3 | .008 vs .00007 / .007 vs .0001 / .001 vs .00006 | .0087 vs .00007 / .0065 vs .00011 / .0010 vs .00005 |
| Field Welch test, low > high | p < .001 in all three | p = .0008 / .0001 / .0002 |

- **Robustness across seeds.** Across 30 seeds of the main data, the signs of the total, direct and indirect effects, a1, b1 and Models 2–3 matched the paper 30/30 times. b2 was positive 29/30 times but significant at 5% only 13/30 times. The influencer-engagement path is the fragile part, as in the paper, where it carries only about 15% of the indirect effect.
- **Built-in relationships (direction only).** Larger accounts have lower follower engagement. Revenue per follower rises with follower and influencer engagement and also falls directly with followers. Influencers have a persistent component in revenue per follower. Revenue is lumpy: whole orders of about €115, with at least one order per code. Small accounts' followers write longer, more personal and more "social" comments. The influencers' replies match their followers' function-word style less as the account grows (LSM falls with followers).
- **Not matched / assumed.** Everything about reach and cost (bracket rate card fitted to the two worked examples on p. 46). The structure of the firm's register, CRM and shop export. Sales timing and leaks. The number of codes outside the sample. How earlier postings were scraped. LIWC levels and spreads. The control variables' effects on revenue (Appendix C was not matched coefficient by coefficient). The tails of the sponsored vs nonsponsored comparison (ours run from −1.0 to .38; the paper's from −.27 to .84). Total revenue and units (see Section 4). Field-study order counts, order values, response dates and story views. The field studies use their own random seed because each cell has only 2–17 orders.

## 6. Exercises

1. **Read first.** Read pp. 46–47 and Table 2. For each of the three ROI metrics, list the inputs and say whether each one is observed in the firm's data or inferred. Which file here plays the role of the inferred inputs, and what would you need from Web Appendices E–F to replace it?
2. **Build the sample.** Starting from `code_registry` and `shop_sales_daily`, reproduce 2,808 codes and 1,698 influencers. Decide what to do with 2022 codes, unposted codes that have sales, test codes and sales long after the posting. Then show how mean revenue per follower and the quartile cut-offs (p. 47) change with a 30-day sales window.
3. **Construct the mediators** as on p. 47: the five most recent nonsponsored earlier postings, mean over mean. Compute two wrong versions, an average of the five ratios and a version that keeps other brands' paid partnerships. How far do the tier means of follower engagement move from Table 2?
4. **Estimate Table 3.** Run the total-effect model and steps 2A, 2B and 3, and bootstrap the indirect effects with 1,000 resamples. Then resample influencers rather than postings, since many influencers have several codes. Do the CIs on p. 50 survive? Draw Figure 3 and label each box and arrow with the columns that measure it.
5. **Push further.** The controls include the sponsored posting's own likes, comments and replies and the sponsored vs nonsponsored comparison, all measured after the posting went live. Re-estimate the total effect without these post-treatment controls and discuss which estimate answers the manager's question, "nano or macro?". Then change the rate card (for example, make fees fall faster with followers): at what fee schedule would ROIS stop favouring nano-influencers?
6. **Text and field.** Reproduce Table 4 and the LSM values (p. 53) from `comment_liwc`. Then reproduce the field-study comparison (pp. 54–55). Include influencers with no orders, compute RPF by study and tier, and run Welch tests. Finally, compute revenue per reach from the insights screenshots. Only 19 of 70 high-tier influencers in Study 1 sent one. What selection problem does this create, and how would you handle it?

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic (main data seed 20270213, field studies seed 20270241). Runs in a few seconds and requires `numpy` and `pandas` (see the repository root).
