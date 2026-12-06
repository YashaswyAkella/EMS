"""
Synthetic raw data for:
    Tellis, G. J., MacInnis, D. J., Tirunillai, S., & Zhang, Y. (2019), "What Drives Virality
    (Sharing) of Online Digital Content? The Critical Role of Information, Emotion, and Brand
    Prominence," Journal of Marketing, 83(4), 1-20.

What the methodology sections describe (paraphrased; printed page numbers of the article):
    Study 1 (pp. 8-10)
    - Brand channels on YouTube: top-100 U.S. advertisers of 2012 that ran a channel, plus
      brands that were active on YouTube; 109 brands tracked        -> data/channels.csv
    - YouTube API metadata of every ad these channels uploaded between 25 Nov 2013 and
      4 Mar 2014 (1,962 ads), incl. channel subscribers at upload    -> data/s1_videos_tracked.csv
    - Hourly API queries of how often each ad's URL had been shared on Facebook, Twitter,
      Google+ and LinkedIn (and smaller platforms), from upload on   -> data/s1_share_polls.csv
    - Stratified random draw: 4 strata cut at the 50/75/90% quantiles of shares, 90 ads per
      stratum (360); 15 re-uploaded duplicates later removed (345)   -> data/s1_sample_draw.csv
    - Content coding by three trained coders (0-5 extent scales, 0/1 indicators, categories,
      seconds)                                                        -> data/s1_coder_ratings.csv
    - Product price level rated by two further coders                -> data/s1_price_coding.csv
    Study 2 (p. 14)
    - ~7,700 ads uploaded Jan 2014 - Feb 2017, YouTube API metadata   -> data/s2_youtube_videos.csv
    - Screening: automated title-language detection, manual checks of language, U.S. target
      market, and copies/compilations of older ads                    -> data/s2_screening.csv
    - Share counts from the four platforms' APIs                      -> data/s2_share_scrape.csv
    - Stratified draw of 512 ads from 228 brands                      -> data/s2_sample_draw.csv
    - Two coders on 1-5 scales; a third coder settles disagreements   -> data/s2_coder_ratings.csv

Everything that is not stated in the article (it refers to an online Web Appendix for the
descriptive tables, scales and loadings) is marked "assumed" below.

Run from anywhere:
    python generate.py
It writes data/*.csv, data/codebook.csv and DATA_DICTIONARY.md next to this file.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _p in [HERE, *HERE.parents]:  # find the repo's common/ folder from any depth
    if (_p / "common" / "msdata.py").exists():
        sys.path.insert(0, str(_p / "common"))
        break

import numpy as np
import pandas as pd

import msdata as ms

TITLE = "Tellis, MacInnis, Tirunillai & Zhang (2019), What Drives Virality (Sharing) of Online Digital Content?"
SEED = 20270505
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants taken from the paper (printed page numbers)
# --------------------------------------------------------------------------- #
S1_N_CHANNELS = 109            # p. 8: brand sampling resulted in 109 brands
S1_N_TOP100_TRACKED = 70       # assumed split of the 109 (p. 8 only says 50 of the 79 used were top-100)
S1_N_VIDEOS = 1962             # p. 8: 1,962 ads uploaded over ~100 days (one per 5.6 days per channel)
S1_FIRST_DAY, S1_N_DAYS = "2013-11-25", 100   # p. 8: 25 Nov 2013 - 4 Mar 2014
S1_PER_STRATUM = 90            # p. 9: 90 ads per stratum -> 360
S1_N_DUPLICATES = 15           # p. 9: 15 duplicates (re-uploads) removed -> 345 ads
S1_TARGET_BRANDS = 79          # p. 8: 79 brands in the analysed sample
S1_TARGET_TOP100 = 50          # p. 8: 50 of the 79 from the top-100 advertiser list
STRATA_Q = (0.50, 0.75, 0.90)  # p. 9 and fn. 6: strata cut at the 50/75/90% share quantiles
POLL_TARGET_HOURS = (1, 24, 48, 72, 120, 168, 240, 336, 504, 720, 792)  # assumed thinning of the hourly log (p. 8)
WINDOW_HOURS = 720             # p. 8: shares counted over the first 30 days
REUPLOAD_RATE = 0.043          # assumed share of re-uploaded duplicates among tracked ads

S2_POOL = 7700                 # p. 14: ~7,700 ads sampled at random
S2_FIRST_DAY, S2_LAST_DAY = "2014-01-01", "2017-02-28"   # p. 14 (p. 3 says Dec 2016; see README)
S2_COLLECTED = "2017-03-20"    # assumed date of the Study 2 API pulls
S2_N_NEW_CHANNELS = 740        # assumed number of additional brand channels in the Study 2 pool
S2_PER_STRATUM = 128           # assumed: same 4-strata design as Study 1 -> 512 ads (p. 14)
S2_TARGET_BRANDS = 228         # p. 14
S2_OVERLAP_BRANDS = 42         # p. 14: 42 brands (and one ad) appear in both studies

MU_LOG_SHARES = np.log(112.0)  # assumed: population median of 30-day shares ~100-160 (p. 8, fn. 6)
SD_LOG_SHARES = 3.50           # assumed: puts the 75%/90% quantiles near 1,000 / 10,000 (fn. 6)
BRAND_RE_SD = 0.30             # assumed SD of the brand random intercept (standardised units)
P_NEVER_SHARED = 0.035         # assumed: ads nobody shares whatever their content (p. 8: ~10% never shared)

# Data-generating coefficients in standardised units (SD of the latent log-share index = 1).
# Signs follow Table 3 (Study 1) and the text on p. 15 (Study 2). Magnitudes are set a little
# above the reported betas because coder noise and the PCA attenuate them (assumed). The price
# main effects (mod, high) are shifted because, with argument x price interactions, the estimated
# main effects depend on where argument is centred (population here, sample in the paper).
# Direct effects of celebrities and babies/animals are assumed; they produce the platform
# pattern of Table 5 (Eq. 1 itself omits them, as in the paper).
B1 = dict(arg=-0.55, new=0.50, arg_new=0.32, arg_mod=0.36, arg_high=0.43, mod=-0.05, high=0.20,
          insp=0.09, warm=0.12, amuse=0.18, exc=0.09, fear=-0.05, shame=0.05,
          insp_mod=0.0, insp_high=0.0, subs=0.33, timely=-0.04, bfreq=0.05,
          early=-0.38, none=-0.50, inter=-0.33, len=0.20, len2=-0.14, celeb=0.22, babyanimal=0.65)
B2 = dict(arg=-0.24, new=0.45, arg_new=0.28, arg_mod=0.03, arg_high=0.30, mod=-0.04, high=0.05,
          insp=0.16, warm=0.13, amuse=0.19, exc=0.12, fear=-0.03, shame=0.03,
          insp_mod=-0.22, insp_high=-0.22, subs=0.35, timely=-0.05, bfreq=0.0,
          early=-0.46, none=-0.50, inter=-0.40, len=0.65, len2=-0.50, celeb=0.22, babyanimal=0.65)

# Product categories (real categories, synthetic brands). typical price level: 1 low (packaged
# goods), 2 moderate (electronics, retail), 3 high (cars) as in Table 2; the rest is assumed.
#            name                       price info  celeb baby/animal  w_top100 w_active w_new
CATS = [("Automotive",                     3, 0.45, 0.00, -0.3,      0.14, 0.07, 0.07),
        ("Consumer electronics",           2, 0.55, 0.10, -0.3,      0.06, 0.15, 0.10),
        ("Telecommunications",             2, 0.40, 0.20, 0.0,       0.08, 0.04, 0.04),
        ("Financial services",             3, 0.60, -0.20, 0.0,      0.08, 0.02, 0.06),
        ("Travel & hospitality",           3, 0.10, 0.00, 0.0,       0.02, 0.04, 0.07),
        ("Food & beverage",                1, -0.25, 0.20, 0.3,      0.14, 0.15, 0.13),
        ("Personal care & beauty",         1, 0.20, 0.50, 0.6,       0.10, 0.08, 0.09),
        ("Household products",             1, 0.30, -0.20, 0.9,      0.07, 0.02, 0.05),
        ("Restaurants",                    1, 0.00, 0.30, 0.0,       0.07, 0.05, 0.05),
        ("Health & pharmaceuticals",       1, 0.50, -0.30, 0.3,      0.06, 0.01, 0.05),
        ("Retail",                         2, 0.25, 0.20, 0.2,       0.12, 0.05, 0.09),
        ("Apparel & footwear",             2, -0.35, 0.60, -0.2,     0.03, 0.10, 0.08),
        ("Entertainment & media",          2, -0.40, 0.50, 0.0,      0.02, 0.15, 0.08),
        ("Toys & games",                   2, -0.20, 0.00, 0.4,      0.01, 0.07, 0.04)]
CAT_NAMES = [c[0] for c in CATS]
CAT_PRICE = np.array([c[1] for c in CATS])
CAT_INFO = np.array([c[2] for c in CATS])
CAT_CELEB = np.array([c[3] for c in CATS])
CAT_BABY = np.array([c[4] for c in CATS])

# Coded items (Table 2 and pp. 9-10). Sixteen emotions are listed in Table 2; anger, disgust and
# hatred were absent from the ads (p. 10). The text analyses 11 emotions (p. 10); we assume
# deprivation and failure are the other two dropped (almost never present).
EMOTIONS = ["love", "pride", "courage", "joy", "triumph", "warmth", "excitement", "sadness",
            "shame", "fear", "humor", "anger", "disgust", "hatred", "deprivation", "failure"]
EMO_COLS = [f"emo_{e}" for e in EMOTIONS]
INTENSITY = ["argument", "emotion_overall"] + EMO_COLS + ["surprise", "suspense", "drama",
                                                          "narrator", "character", "plot"]
BINARY = ["new_product", "sex_appeal", "baby", "animal", "cartoon", "celebrity", "timeliness"]
MISS = dict(new_product=0.05, sex_appeal=0.10, baby=0.03, animal=0.03, cartoon=0.04,
            celebrity=0.04, timeliness=0.08)           # assumed coder miss rates
FALSE_ALARM = dict(new_product=0.04, sex_appeal=0.02, baby=0.003, animal=0.004, cartoon=0.01,
                   celebrity=0.03, timeliness=0.03)    # assumed coder false-alarm rates
BRAND_LOC_CONFUSION = np.array([[0.90, 0.08, 0.01, 0.01],   # true none
                                [0.01, 0.89, 0.02, 0.08],   # true early
                                [0.01, 0.02, 0.90, 0.07],   # true end
                                [0.01, 0.07, 0.05, 0.87]])  # true intermittent (assumed)
PLATFORMS = ["facebook", "twitter", "googleplus", "linkedin", "stumbleupon", "pinterest"]
PLATFORM_NAMES = dict(facebook="Facebook", twitter="Twitter", googleplus="Google+", linkedin="LinkedIn",
                      stumbleupon="StumbleUpon", pinterest="Pinterest")

# Events that make an upload "timely" (p. 10 mentions the Olympics, World Cup, Super Bowl);
# windows and probabilities are assumed.
BASE_TIMELY = 0.06
EVENTS = [("2013-11-25", "2013-12-02", 0.18), ("2013-12-09", "2013-12-31", 0.16),
          ("2014-01-20", "2014-02-03", 0.30), ("2014-02-04", "2014-02-23", 0.24),
          ("2014-06-05", "2014-07-13", 0.25), ("2014-12-01", "2014-12-31", 0.18),
          ("2015-01-20", "2015-02-02", 0.35), ("2015-12-01", "2015-12-31", 0.18),
          ("2016-01-25", "2016-02-08", 0.35), ("2016-07-25", "2016-08-21", 0.25),
          ("2016-12-01", "2016-12-31", 0.18), ("2017-01-23", "2017-02-06", 0.35)]


# --------------------------------------------------------------------------- #
# 2. Helpers
# --------------------------------------------------------------------------- #
def _z(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, float)
    return (x - x.mean()) / x.std()


def _cat(r: np.random.Generator, probs: np.ndarray) -> np.ndarray:
    """One categorical draw per row of an (n, k) probability matrix."""
    cum = np.cumsum(probs / probs.sum(axis=1, keepdims=True), axis=1)
    return (r.random((len(probs), 1)) > cum).sum(axis=1).clip(0, probs.shape[1] - 1)


def _iso_duration(sec: np.ndarray) -> list[str]:
    """YouTube API style ISO-8601 duration, e.g. 95 -> 'PT1M35S'."""
    out = []
    for s in np.asarray(sec, int):
        h, m, x = s // 3600, (s % 3600) // 60, s % 60
        txt = "PT" + (f"{h}H" if h else "") + (f"{m}M" if m else "") + (f"{x}S" if x or (h == 0 and m == 0) else "")
        out.append(txt)
    return out


def _fmt(ts: pd.DatetimeIndex | pd.Series) -> np.ndarray:
    return np.asarray(pd.DatetimeIndex(ts).strftime("%Y-%m-%d %H:%M"))


def _ns(ts) -> np.ndarray:
    """Nanoseconds since 1970 (works across pandas versions and resolutions)."""
    return np.asarray(pd.DatetimeIndex(ts).to_numpy().astype("datetime64[ns]").astype(np.int64))


def _from_ns(x) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(pd.to_datetime(np.asarray(x, dtype=np.int64), unit="ns"))


def _upload_times(r, n, first_day, n_days):
    """Weekday-weighted upload days, mostly U.S. daytime hours (UTC). Assumed pattern."""
    days = pd.Timestamp(first_day) + pd.to_timedelta(np.arange(n_days) * 86400, unit="s")
    w = np.where(np.asarray(days.dayofweek) >= 5, 0.45, 1.0)
    d = r.choice(n_days, n, p=w / w.sum())
    sec = (np.clip(r.normal(17.5, 3.5, n), 0.0, 23.98) * 3600).astype(int)
    return pd.Timestamp(first_day) + pd.to_timedelta(d * 86400 + sec, unit="s")


def _timely_prob(ts: pd.DatetimeIndex) -> np.ndarray:
    p = np.full(len(ts), BASE_TIMELY)
    dates = ts.normalize()
    for a, b, pr in EVENTS:
        p[(dates >= pd.Timestamp(a)) & (dates <= pd.Timestamp(b))] = pr
    return p


# --------------------------------------------------------------------------- #
# 3. Brand channels
# --------------------------------------------------------------------------- #
def make_channels(r):
    n1, n2 = S1_N_CHANNELS, S2_N_NEW_CHANNELS
    n = n1 + n2
    route = np.array([""] * n, dtype=object)
    route[:n1] = r.permutation(["top100_us_advertiser_2012"] * S1_N_TOP100_TRACKED
                               + ["active_youtube_brand"] * (n1 - S1_N_TOP100_TRACKED))
    top = route == "top100_us_advertiser_2012"
    active = route == "active_youtube_brand"
    w_top = np.array([c[5] for c in CATS]); w_act = np.array([c[6] for c in CATS]); w_new = np.array([c[7] for c in CATS])
    cat = np.where(top, r.choice(len(CATS), n, p=w_top / w_top.sum()),
                   np.where(active, r.choice(len(CATS), n, p=w_act / w_act.sum()),
                            r.choice(len(CATS), n, p=w_new / w_new.sum())))
    # subscribers on 25 Nov 2013 (assumed scale: thousands to millions)
    log_subs0 = np.where(top, r.normal(np.log(20000), 1.4, n),
                         np.where(active, r.normal(np.log(90000), 1.1, n), r.normal(np.log(6000), 1.7, n)))
    ch = pd.DataFrame({
        "channel_id": [f"ch_{k:05d}" for k in r.choice(np.arange(10000, 99999), n, replace=False)],
        "brand_label": [f"Brand_{k:03d}" for k in range(1, n + 1)],
        "product_category": np.array(CAT_NAMES)[cat],
        "s1_tracked": np.r_[np.ones(n1, int), np.zeros(n2, int)],
        "s1_selection_route": route,
    })
    hidden = dict(cat=cat, top=top, active=active, log_subs0=log_subs0,
                  growth=r.normal(0.30, 0.15, n),            # yearly log growth of subscribers (assumed)
                  style=r.normal(0, 0.5, n),                 # brand's emotional vs informational style
                  re=r.normal(0, BRAND_RE_SD, n),            # unobserved brand popularity
                  w_s2=np.exp(r.normal(0, 1.25, n)) * np.where(np.arange(n) < n1, 2.6, 1.0))
    return ch, hidden


# --------------------------------------------------------------------------- #
# 4. True ad content (latent; coders only see noisy versions of it)
# --------------------------------------------------------------------------- #
def draw_content(r, cat, style_brand, ts):
    n = len(cat)
    s = style_brand + r.normal(0, 1, n)        # + = emotional/dramatic execution, - = informational
    T = {"s": s}
    T["new_product"] = (r.random(n) < ms.logistic(-1.2 - 0.25 * s)).astype(int)
    price = CAT_PRICE[cat].copy()
    flip = r.random(n) < 0.15
    price[flip] = r.choice([1, 2, 3], flip.sum())
    T["price"] = price
    T["argument"] = 3.0 - 0.85 * s + 0.7 * T["new_product"] + CAT_INFO[cat] + r.normal(0, 0.85, n)
    drama_lat = 1.45 + 0.85 * s + r.normal(0, 1.0, n)
    T["character"] = drama_lat + 0.2 + r.normal(0, 0.55, n)
    T["plot"] = drama_lat - 0.2 + r.normal(0, 0.55, n)
    T["drama"] = drama_lat + r.normal(0, 0.45, n)
    dram = (np.clip(T["character"], 0, 5) + np.clip(T["plot"], 0, 5)) / 2
    dz = _z(dram)
    T["surprise"] = -1.25 + 0.55 * dz + r.normal(0, 1.1, n)
    T["suspense"] = -1.0 + 0.45 * dz + r.normal(0, 1.0, n)
    T["narrator"] = 2.3 - 0.6 * s + 0.25 * (T["argument"] - 2.4) + r.normal(0, 1.0, n)
    T["celebrity"] = (r.random(n) < ms.logistic(-1.35 + 0.2 * s + CAT_CELEB[cat])).astype(int)
    T["baby"] = (r.random(n) < ms.logistic(-5.6 + 0.35 * s + CAT_BABY[cat])).astype(int)
    T["animal"] = (r.random(n) < ms.logistic(-5.4 + 0.25 * s + 0.5 * CAT_BABY[cat])).astype(int)
    T["cartoon"] = (r.random(n) < ms.logistic(-2.9 + 0.35 * s + 1.0 * (cat == CAT_NAMES.index("Toys & games")))).astype(int)
    sexy = np.isin(cat, [CAT_NAMES.index("Apparel & footwear"), CAT_NAMES.index("Personal care & beauty")])
    T["sex_appeal"] = (r.random(n) < ms.logistic(-3.3 + 0.2 * s + 0.8 * sexy)).astype(int)
    T["timeliness"] = (r.random(n) < _timely_prob(pd.DatetimeIndex(ts))).astype(int)

    # Ad length: spikes at TV spot lengths plus a long right tail (p. 10: median ~60 s, quartiles ~30/120 s)
    is_std = r.random(n) < 0.40
    std_len = r.choice([15, 30, 60, 90, 120], n, p=[0.22, 0.38, 0.27, 0.05, 0.08])
    free_len = np.exp(r.normal(4.25 + 0.2 * s, 1.05, n))
    T["length"] = np.clip(np.where(is_std, std_len, np.round(free_len)), 6, 1500).astype(int)

    # Brand placement (p. 10, H5): none / early / end / intermittent; ~30% end (p. 17)
    util = np.column_stack([np.full(n, -2.4) - 0.1 * s, 0.35 - 0.35 * s, -0.35 + 0.40 * s,
                            0.0 + 0.15 * (T["argument"] - 2.4)])
    T["brand_location"] = _cat(r, np.exp(util))
    share = np.select([T["brand_location"] == 1, T["brand_location"] == 2, T["brand_location"] == 3],
                      [r.beta(2, 8, n), r.beta(2, 10, n), r.beta(3, 5, n)], 0.0)
    T["brand_seconds"] = share * T["length"]
    loc = _cat(r, np.tile([0.10, 0.25, 0.50, 0.15], (n, 1))) + 1
    T["surprise_location"] = np.where(T["surprise"] < 0.5, 0, loc)

    # Latent discrete-emotion components (H4). Signs follow Table 4; a few sizes are enlarged
    # (surprise -> inspiration, babies/animals -> amusement; assumed) so they survive coder noise.
    sz, spz = _z(np.clip(T["surprise"], 0, 5)), _z(np.clip(T["suspense"], 0, 5))
    ba = np.maximum(T["baby"], T["animal"])
    ce, ca, sx = T["celebrity"], T["cartoon"], T["sex_appeal"]
    E = {
        "insp": .17 * dz - .25 * sz + .36 * ce + .59 * ba - .23 * ca - .25 * sx + .04 * spz + .30 * s,
        "warm": .13 * dz + .04 * sz - .14 * ce + 1.24 * ba - .24 * ca - .23 * sx - .09 * spz + .25 * s,
        "amuse": .54 * dz + .18 * sz - .10 * ce + .90 * ba + .54 * ca + .08 * sx - .04 * spz + .10 * s,
        "exc": -.05 * dz + .10 * sz + .30 * ce + .04 * ba + .04 * ca - .26 * sx + .10 * spz + .12 * s,
        "fear": .15 * (T["argument"] - 2.4) / 1.3,
        "shame": np.zeros(n),
    }
    for k in E:
        E[k] = _z(E[k] + r.normal(0, 1, n))
        T["E_" + k] = E[k]
    # Item-level "true" intensities (can be < 0 = clearly absent). Assumed loading pattern:
    # inspiration: pride, courage, triumph | warmth: love, warmth | amusement: humor, joy |
    # excitement: excitement | fear: fear, sadness | shame: shame
    def item(base, lam, comp, sd=0.45):
        return base + lam * E[comp] + r.normal(0, sd, n)
    T["emo_pride"], T["emo_courage"], T["emo_triumph"] = item(.6, 1.0, "insp"), item(.3, .9, "insp"), item(.4, 1.0, "insp")
    T["emo_love"], T["emo_warmth"] = item(.7, 1.0, "warm"), item(1.0, 1.1, "warm")
    T["emo_humor"], T["emo_joy"] = item(.9, 1.2, "amuse"), item(.9, 1.0, "amuse")
    T["emo_excitement"] = item(1.0, 1.1, "exc")
    T["emo_fear"], T["emo_sadness"] = item(-1.0, 1.0, "fear", .4), item(-1.1, .9, "fear", .4)
    T["emo_shame"] = item(-1.0, 1.0, "shame", .4)
    for e in ["anger", "disgust", "hatred"]:
        T[f"emo_{e}"] = np.full(n, -3.0)
    T["emo_deprivation"] = item(-2.0, .8, "fear", .3)
    T["emo_failure"] = item(-2.0, .8, "shame", .3)
    pos_max = np.max(np.column_stack([E["insp"], E["warm"], E["amuse"], E["exc"]]), axis=1)
    T["emotion_overall"] = 0.7 + 1.05 * pos_max + 0.15 * s + r.normal(0, 0.45, n)
    return T


def share_index(T, B):
    """Linear index of Eq. (1) in standardised units, before subscribers, brand effect, noise."""
    zA = _z(np.clip(T["argument"], 0, 5))
    pm, ph = (T["price"] == 2).astype(float), (T["price"] == 3).astype(float)
    zlen = _z(np.log(T["length"]))
    bfreq = _z(T["brand_seconds"] / T["length"])
    bl = T["brand_location"]
    ba = np.maximum(T["baby"], T["animal"])
    return (B["arg"] * zA + B["new"] * T["new_product"] + B["arg_new"] * zA * T["new_product"]
            + B["arg_mod"] * zA * pm + B["arg_high"] * zA * ph + B["mod"] * pm + B["high"] * ph
            + B["insp"] * T["E_insp"] + B["warm"] * T["E_warm"] + B["amuse"] * T["E_amuse"]
            + B["exc"] * T["E_exc"] + B["fear"] * T["E_fear"] + B["shame"] * T["E_shame"]
            + B["insp_mod"] * T["E_insp"] * pm + B["insp_high"] * T["E_insp"] * ph
            + B["timely"] * T["timeliness"] + B["bfreq"] * bfreq
            + B["none"] * (bl == 0) + B["early"] * (bl == 1) + B["inter"] * (bl == 3)
            + B["len"] * zlen + B["len2"] * (zlen ** 2 - 1)
            + B["celeb"] * T["celebrity"] + B["babyanimal"] * ba)


def subscriber_boost(ch_idx, ts, log_pre, log_subs0):
    """Earlier ads that went viral add subscribers to their channel (why p. 8 measures them at upload)."""
    df = pd.DataFrame({"ch": ch_idx, "t": _ns(ts), "i": np.arange(len(ch_idx))})
    df["gain"] = 0.15 * np.minimum(1.0, np.exp(log_pre - log_subs0[ch_idx]))
    df = df.sort_values(["ch", "t"])
    df["boost"] = df.groupby("ch")["gain"].cumsum() - df["gain"]
    return df.sort_values("i")["boost"].to_numpy(), df.sort_values("i")["gain"].to_numpy()


def latent_log_shares(r, T, B, ch_idx, ts, hid, ref_day):
    """Returns (log expected 30-day shares, log subscribers at upload, per-ad subscriber gain)."""
    base = share_index(T, B)
    years = (_ns(ts) - _ns([ref_day])[0]) / (86400e9 * 365.25)
    log_subs_nob = hid["log_subs0"][ch_idx] + hid["growth"][ch_idx] * years
    eps = r.normal(0, 1, len(base))
    re = hid["re"][ch_idx]
    pre = base + B["subs"] * _z(log_subs_nob) + re
    sd_eps = np.sqrt(max(0.25, 1 - pre.var()))
    log_pre = MU_LOG_SHARES + SD_LOG_SHARES * (pre + sd_eps * eps - (pre + sd_eps * eps).mean())
    boost, gain = subscriber_boost(ch_idx, ts, log_pre, hid["log_subs0"])
    log_subs = log_subs_nob + np.log1p(boost)
    idx = base + B["subs"] * _z(log_subs) + re
    sd_eps = np.sqrt(max(0.25, 1 - idx.var()))
    idx = idx + sd_eps * eps
    return MU_LOG_SHARES + SD_LOG_SHARES * (idx - idx.mean()), log_subs, gain


def platform_counts(r, T, log_m):
    """Split expected 30-day shares across platforms; LinkedIn reacts differently (Table 5)."""
    n = len(log_m)
    zA = _z(np.clip(T["argument"], 0, 5))
    ba = np.maximum(T["baby"], T["animal"])
    eta = np.column_stack([
        np.zeros(n),                                           # Facebook (largest, assumed)
        np.full(n, -1.0),                                      # Twitter
        -2.2 + 0.80 * zA,                                      # Google+
        -3.0 + 1.60 * zA - 0.70 * T["E_amuse"] - 0.75 * T["celebrity"] - 1.9 * ba,   # LinkedIn
    ]) + r.normal(0, 0.25, (n, 4))
    p = np.exp(eta) / np.exp(eta).sum(axis=1, keepdims=True)
    lam = np.exp(log_m)[:, None] * p * np.exp(r.normal(0, 0.2, (n, 4)))
    lam[r.random(n) < P_NEVER_SHARED] = 0.0
    major = r.poisson(np.minimum(lam, 1e12))
    minor = r.poisson(np.exp(log_m)[:, None] * np.array([0.012, 0.008]) * np.exp(r.normal(0, 0.5, (n, 2))))
    minor[lam.sum(axis=1) == 0] = 0
    return np.column_stack([major, minor])


# --------------------------------------------------------------------------- #
# 5. Coders
# --------------------------------------------------------------------------- #
def rate(r, T, rows, scale, lenience, sigma=0.33):
    """One coder's ratings of the ads in `rows` (indices into T)."""
    n = len(rows)
    d = {}
    for it in INTENSITY:
        t = T[it][rows]
        e = r.normal(0, sigma, n)
        if scale == "0-5":
            d[it] = np.clip(np.rint(t + lenience + e), 0, 5).astype(int)
        else:   # Study 2: odd five-point scale, 3 = midpoint (p. 14)
            d[it] = np.clip(np.rint(1 + 0.8 * t + lenience + e), 1, 5).astype(int)
    for it in BINARY:
        t = T[it][rows].astype(bool)
        u = r.random(n)
        d[it] = np.where(t, u >= MISS[it], u < FALSE_ALARM[it]).astype(int)
    # where in the ad the surprise happens (0 none, 1 beginning, 2 middle, 3 end, 4 throughout)
    saw = d["surprise"] > (0 if scale == "0-5" else 1)
    true_loc = T["surprise_location"][rows]
    rnd_loc = r.integers(1, 5, n)
    keep = (r.random(n) < 0.85) & (true_loc > 0)
    d["surprise_location"] = np.where(saw, np.where(keep, true_loc, rnd_loc), 0)
    # brand placement (0 none, 1 early, 2 end, 3 intermittent) and seconds on screen/mentioned
    bl = _cat(r, BRAND_LOC_CONFUSION[T["brand_location"][rows]])
    d["brand_location"] = bl
    true_sec = T["brand_seconds"][rows]
    sec = np.rint(true_sec * np.exp(r.normal(0, 0.15, n)) + r.normal(0, 1.0, n))
    sec = np.where(true_sec <= 0, np.rint(r.uniform(1, 4, n)), sec)
    d["brand_seconds"] = np.where(bl == 0, 0, np.clip(sec, 1, T["length"][rows])).astype(int)
    return d


def price_rating(r, true_price):
    n = len(true_price)
    wrong = r.random(n) < 0.09
    step = np.where(true_price == 1, 1, np.where(true_price == 3, -1, r.choice([-1, 1], n)))
    return np.where(wrong, true_price + step, true_price).astype(int)


# --------------------------------------------------------------------------- #
# 6. Build all files
# --------------------------------------------------------------------------- #
def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    channels, hid = make_channels(r)
    n_ch = len(channels)
    vid_numbers = r.choice(np.arange(100000, 1000000), S1_N_VIDEOS + S2_POOL, replace=False)
    vid_ids = np.array([f"vid_{k}" for k in vid_numbers])

    # ---------------- Study 1: tracked population ---------------- #
    n1 = S1_N_VIDEOS
    counts = np.zeros(S1_N_CHANNELS, int)
    counts[hid["active"][:S1_N_CHANNELS]] = 3          # active brands upload >= 1 ad per month (p. 8)
    w = np.exp(r.normal(0, 1.15, S1_N_CHANNELS)) * np.where(hid["active"][:S1_N_CHANNELS], 1.4, 1.0)
    counts += r.multinomial(n1 - counts.sum(), w / w.sum())
    ch1 = np.repeat(np.arange(S1_N_CHANNELS), counts)
    ts1 = _upload_times(r, n1, S1_FIRST_DAY, S1_N_DAYS)
    order = np.lexsort((_ns(ts1), ch1))
    ch1, ts1 = ch1[order], ts1[order]
    T1 = draw_content(r, hid["cat"][ch1], hid["style"][ch1], ts1)
    v1 = vid_ids[:n1]

    # re-uploads: same ad (content, title, length) uploaded again later by the same channel
    pos = pd.Series(ch1).groupby(ch1).cumcount().to_numpy()
    first_row = np.r_[0, np.cumsum(counts)[:-1]][ch1]
    cand = np.flatnonzero(pos >= 1)
    is_dup = np.zeros(n1, bool)
    is_dup[r.choice(cand, int(round(REUPLOAD_RATE * n1)), replace=False)] = True
    orig_of = np.arange(n1)
    for i in np.flatnonzero(is_dup):                   # chronological within channel
        earlier = np.arange(first_row[i], i)
        earlier = earlier[~is_dup[earlier]]
        if len(earlier) == 0:
            is_dup[i] = False
            continue
        orig_of[i] = r.choice(earlier)
    for k, v in T1.items():
        if k != "timeliness":
            T1[k] = np.asarray(v)[orig_of]
    seq = pd.Series(~is_dup).groupby(ch1).cumsum().to_numpy()
    titles = np.array([f"{channels['brand_label'].iat[c]} spot {k:03d}" for c, k in zip(ch1, seq)], dtype=object)
    titles = titles[orig_of]

    log_m1, log_subs1, gain1 = latent_log_shares(r, T1, B1, ch1, ts1, hid, S1_FIRST_DAY)
    log_m1 = np.where(is_dup, log_m1 - 0.3, log_m1)
    counts30 = platform_counts(r, T1, log_m1)
    total30 = counts30[:, :4].sum(axis=1)

    videos1 = pd.DataFrame({
        "video_id": v1, "channel_id": channels["channel_id"].to_numpy()[ch1], "title": titles,
        "published_at_utc": _fmt(ts1), "duration_iso8601": _iso_duration(T1["length"]),
        "channel_subscribers_at_upload": np.round(np.exp(log_subs1)).astype(np.int64),
    })

    # polling log: hourly polls on the hour; we keep one poll near each target age (assumed)
    hour_ns = 3600 * 10**9
    first_tick = _from_ns(((_ns(ts1) + hour_ns - 1) // hour_ns) * hour_ns)   # next full hour
    tau = np.exp(r.normal(np.log(40), 0.6, n1))        # hours; most sharing happens early (assumed)
    rows = []
    t30_age = None
    for h in POLL_TARGET_HOURS:
        poll = first_tick + pd.to_timedelta((h - 1) * 3600, unit="s")
        age = (poll - ts1).total_seconds().to_numpy() / 3600
        if h == WINDOW_HOURS:
            t30_age = age
        rows.append((h, poll, age))
    F30 = 1 - np.exp(-t30_age / tau)
    poll_frames = []
    for h, poll, age in rows:
        if age.max() <= WINDOW_HOURS:
            frac = (1 - np.exp(-age / tau)) / F30
        else:
            frac = 1 + 0.004 * r.random(n1)                # (almost) no change after 30 days (p. 8)
        vals = np.floor(counts30 * frac[:, None]).astype(float)
        if h != WINDOW_HOURS:                          # failed API calls (assumed), never at the 30-day poll
            vals[r.random(vals.shape) < 0.02] = np.nan
        df = pd.DataFrame(vals, columns=[f"shares_{p}" for p in PLATFORMS])
        df.insert(0, "polled_at_utc", _fmt(poll))
        df.insert(0, "video_id", v1)
        if h != WINDOW_HOURS:
            df = df[r.random(n1) >= 0.01]              # some polls missing entirely (assumed)
        poll_frames.append(df)
    polls = pd.concat(poll_frames, ignore_index=True)
    polls = polls.sort_values(["video_id", "polled_at_utc"]).reset_index(drop=True)
    for c in [f"shares_{p}" for p in PLATFORMS]:
        polls[c] = pd.array(polls[c].to_numpy(), dtype="Int64")

    # stratified draw (p. 9): 90 per stratum; accept the draw that matches the paper's counts
    cuts = np.quantile(total30, STRATA_Q)
    stratum = 1 + np.searchsorted(cuts, total30, side="left")
    strata_idx = [np.flatnonzero(stratum == k) for k in (1, 2, 3, 4)]
    top_ch = hid["top"]
    best = None
    for _ in range(12000):
        draw = np.concatenate([r.choice(ix, S1_PER_STRATUM, replace=False) for ix in strata_idx])
        kept_ch = np.unique(ch1[draw[~is_dup[draw]]])
        score = (100 * abs(int(is_dup[draw].sum()) - S1_N_DUPLICATES) + abs(len(kept_ch) - S1_TARGET_BRANDS)
                 + abs(int(top_ch[kept_ch].sum()) - S1_TARGET_TOP100))
        if best is None or score < best[0]:
            best = (score, draw)
        if score == 0:
            break
    draw1 = best[1]
    draw1 = draw1[np.lexsort((r.random(len(draw1)), stratum[draw1]))]
    sample1 = pd.DataFrame({"video_id": v1[draw1], "stratum": stratum[draw1],
                            "draw_order": np.arange(1, len(draw1) + 1)})
    coded1 = np.sort(draw1[~is_dup[draw1]])

    # coders: three for content (p. 10), two others for price (p. 9)
    lenience1 = [-0.10, 0.02, 0.10]
    frames = []
    for c, lw in enumerate(lenience1):
        d = rate(r, T1, coded1, "0-5", lw)
        frames.append(pd.DataFrame({"video_id": v1[coded1], "coder_id": f"S1_C{c + 1}", **d}))
    coder1 = pd.concat(frames, ignore_index=True)
    coder1 = coder1[["video_id", "coder_id", "argument", "new_product", "emotion_overall"] + INTENSITY[2:]
                    + ["surprise_location", "sex_appeal", "baby", "animal", "cartoon", "celebrity",
                       "brand_location", "brand_seconds", "timeliness"]]
    coder1 = coder1.sort_values(["video_id", "coder_id"]).reset_index(drop=True)
    price1 = pd.concat([pd.DataFrame({"video_id": v1[coded1], "coder_id": f"S1_P{c + 1}",
                                      "price_level": price_rating(r, T1["price"][coded1])}) for c in range(2)],
                       ignore_index=True).sort_values(["video_id", "coder_id"]).reset_index(drop=True)

    # ---------------- Study 2: pool of ~7,700 ads ---------------- #
    n2 = S2_POOL - 1                                   # + 1 ad that also appears in Study 1 (p. 14)
    w2 = hid["w_s2"] / hid["w_s2"].sum()
    ch2 = r.choice(n_ch, n2, p=w2)
    first2 = pd.Timestamp(S2_FIRST_DAY)
    n_days2 = (pd.Timestamp(S2_LAST_DAY) - first2).days + 1
    ts2 = _upload_times(r, n2, S2_FIRST_DAY, n_days2)
    T2 = draw_content(r, hid["cat"][ch2], hid["style"][ch2], ts2)
    log_m2, log_subs_up2, gain2 = latent_log_shares(r, T2, B2, ch2, ts2, hid, S1_FIRST_DAY)
    counts2 = platform_counts(r, T2, log_m2)[:, :4]
    counts2 = np.floor(counts2 * (1 + 0.03 * r.random((n2, 1)))).astype(np.int64)  # totals at collection

    # the one overlapping ad: a coded Study 1 ad uploaded in 2014
    cand = coded1[pd.DatetimeIndex(ts1[coded1]) >= first2]
    ov = int(r.choice(cand))
    for k in T2:
        T2[k] = np.r_[np.asarray(T2[k]), np.asarray(T1[k])[ov]]
    ch2 = np.r_[ch2, ch1[ov]]
    ts2 = _from_ns(np.r_[_ns(ts2), _ns(ts1)[ov]])
    counts2 = np.vstack([counts2, np.floor(counts30[ov, :4] * 1.03).astype(np.int64)])
    gain2 = np.r_[gain2, gain1[ov]]
    log_m2 = np.r_[log_m2, log_m1[ov]]
    v2 = np.concatenate([vid_ids[n1:n1 + n2], [v1[ov]]])
    N2 = len(v2)

    # screening (p. 14): auto language detection on titles, manual checks (rates assumed)
    lang_true_en = r.random(N2) < 0.86
    auto_en = np.where(lang_true_en, r.random(N2) < 0.96, r.random(N2) < 0.05)
    other_langs = np.array(["es", "pt", "fr", "de", "it", "ja", "ko", "hi", "ar", "id", "und"])
    auto_lang = np.where(auto_en, "en", r.choice(other_langs, N2))
    targets_us = np.where(lang_true_en, r.random(N2) < 0.91, r.random(N2) < 0.05).astype(int)
    ctype = r.choice(["original_ad", "compilation", "bloopers", "reupload_of_older_ad"], N2,
                     p=[0.935, 0.025, 0.01, 0.03])
    privacy = r.choice(["public", "unlisted", "private", "deleted"], N2, p=[0.975, 0.013, 0.006, 0.006])
    lang_true_en[-1], targets_us[-1], ctype[-1], privacy[-1], auto_lang[-1] = True, 1, "original_ad", "public", "en"
    eligible = lang_true_en & (targets_us == 1) & (ctype == "original_ad") & (privacy == "public")
    screening = pd.DataFrame({
        "video_id": v2, "title_lang_auto": auto_lang,
        "lang_manual_check": np.where(lang_true_en, "en", "other"),
        "targets_us_market": targets_us, "content_type": ctype,
    })

    # channel subscribers at collection (not at upload!) and other API fields
    years_c = (pd.Timestamp(S2_COLLECTED) - pd.Timestamp(S1_FIRST_DAY)).days / 365.25
    tot_gain = pd.Series(gain2).groupby(ch2).sum()
    boost_c = np.zeros(n_ch)
    boost_c[tot_gain.index.to_numpy()] = tot_gain.to_numpy()
    subs_c = np.round(np.exp(hid["log_subs0"] + hid["growth"] * years_c) * (1 + boost_c)).astype(np.int64)
    total2 = counts2.sum(axis=1)
    views = np.round(np.exp(0.85 * np.log1p(total2) + 3.2 + r.normal(0, 0.8, N2)) + r.integers(50, 500, N2))
    likes = np.round(views * np.exp(r.normal(np.log(0.008), 0.5, N2)))
    dislikes = np.round(likes * np.exp(r.normal(np.log(0.07), 0.6, N2)))
    no_stats = np.isin(privacy, ["private", "deleted"])
    no_rating = (r.random(N2) < 0.03) | no_stats       # ratings hidden by the channel (assumed)
    lengths2 = T2["length"]
    videos2 = pd.DataFrame({
        "video_id": v2, "channel_id": channels["channel_id"].to_numpy()[ch2],
        "published_at_utc": _fmt(ts2), "duration_iso8601": _iso_duration(lengths2),
        "privacy_status": privacy,
        "view_count": pd.array(np.where(no_stats, np.nan, views), dtype="Int64"),
        "like_count": pd.array(np.where(no_rating, np.nan, likes), dtype="Int64"),
        "dislike_count": pd.array(np.where(no_rating, np.nan, dislikes), dtype="Int64"),
        "channel_subscribers": subs_c[ch2],
        "retrieved_at_utc": f"{S2_COLLECTED} 09:00",
    })
    scrape = pd.DataFrame({"video_id": v2, "scraped_at_utc": f"{S2_COLLECTED} 15:00",
                           **{f"shares_{p}": counts2[:, j] for j, p in enumerate(PLATFORMS[:4])}})

    # stratified draw of 512 eligible ads; keep the draw closest to 228 brands / 42 overlaps
    el = np.flatnonzero(eligible)
    cuts2 = np.quantile(total2[el], STRATA_Q)
    stratum2 = 1 + np.searchsorted(cuts2, total2, side="left")
    s1_brands = np.unique(ch1[coded1])
    ov_row = N2 - 1
    strata2 = [np.setdiff1d(el[stratum2[el] == k], [ov_row]) for k in (1, 2, 3, 4)]
    best = None
    for _ in range(8000):
        parts = []
        for k, ix in enumerate(strata2, start=1):
            take = S2_PER_STRATUM - (1 if stratum2[ov_row] == k else 0)
            parts.append(r.choice(ix, take, replace=False))
        draw = np.concatenate(parts + [[ov_row]])
        b = np.unique(ch2[draw])
        score = abs(len(b) - S2_TARGET_BRANDS) + abs(len(np.intersect1d(b, s1_brands)) - S2_OVERLAP_BRANDS)
        if best is None or score < best[0]:
            best = (score, draw)
        if score == 0:
            break
    draw2 = best[1]
    draw2 = draw2[np.lexsort((r.random(len(draw2)), stratum2[draw2]))]
    sample2 = pd.DataFrame({"video_id": v2[draw2], "stratum": stratum2[draw2],
                            "draw_order": np.arange(1, len(draw2) + 1)})
    coded2 = np.sort(draw2)

    # Study 2 coders: two coders, five-point scales; a third coder rates only the disagreements
    T2["price_level"] = T2["price"]
    frames = []
    ratings = []
    for c, lw in enumerate([-0.05, 0.08, 0.0]):
        d = rate(r, T2, coded2, "1-5", lw, sigma=0.33)
        d["price_level"] = price_rating(r, T2["price"][coded2])
        ratings.append(d)
    item_cols = ["argument", "new_product", "price_level", "emotion_overall"] + EMO_COLS + \
        ["surprise", "suspense", "drama", "narrator", "character", "plot", "surprise_location",
         "sex_appeal", "baby", "animal", "cartoon", "celebrity", "brand_location", "brand_seconds",
         "timeliness"]
    for c in range(2):
        frames.append(pd.DataFrame({"video_id": v2[coded2], "coder_id": f"S2_C{c + 1}",
                                    **{k: pd.array(ratings[c][k], dtype="Int64") for k in item_cols}}))
    adj = {}
    for k in item_cols:
        differ = ratings[0][k] != ratings[1][k]
        adj[k] = pd.array(np.where(differ, ratings[2][k], np.nan), dtype="Int64")
    adj_df = pd.DataFrame({"video_id": v2[coded2], "coder_id": "S2_C3", **adj})
    any_dis = adj_df[item_cols].notna().any(axis=1)
    frames.append(adj_df[any_dis])
    coder2 = pd.concat(frames, ignore_index=True).sort_values(["video_id", "coder_id"]).reset_index(drop=True)

    return {
        "channels.csv": channels,
        "s1_videos_tracked.csv": videos1,
        "s1_share_polls.csv": polls,
        "s1_sample_draw.csv": sample1,
        "s1_coder_ratings.csv": coder1,
        "s1_price_coding.csv": price1,
        "s2_youtube_videos.csv": videos2.sort_values("video_id").reset_index(drop=True),
        "s2_screening.csv": screening.sort_values("video_id").reset_index(drop=True),
        "s2_share_scrape.csv": scrape.sort_values("video_id").reset_index(drop=True),
        "s2_sample_draw.csv": sample2,
        "s2_coder_ratings.csv": coder2,
    }


# --------------------------------------------------------------------------- #
# 7. Codebook
# --------------------------------------------------------------------------- #
EXTENT_S1 = "0 = not at all ... 5 = very strong"
EXTENT_S2 = "1 = not at all ... 5 = very strong (3 = midpoint)"
EMO_DESC = {
    "love": "love", "pride": "pride", "courage": "courage", "joy": "joy", "triumph": "triumph",
    "warmth": "warmth", "excitement": "excitement", "sadness": "sadness", "shame": "shame",
    "fear": "fear", "humor": "humour (how funny the coder found the ad)", "anger": "anger",
    "disgust": "disgust", "hatred": "hatred", "deprivation": "deprivation", "failure": "failure",
}


def _coder_columns(scale_txt: str, study: int) -> dict:
    cols = {
        "video_id": "Synthetic video identifier (links to the video, share and sample files)",
        "coder_id": ("Coder identifier" + (" (S2_C3 = third coder who rated only items on which S2_C1 and "
                                           "S2_C2 disagreed; other cells blank)" if study == 2 else ""),
                     "S1_C1-S1_C3" if study == 1 else "S2_C1-S2_C3"),
        "argument": ("Extent of information-focused content: reasoning, factual claims, functional benefits, "
                     "offers (H1; Table 2, p. 9)", scale_txt),
        "new_product": ("Ad announces a new product or service (H2a)", "0/1"),
        "emotion_overall": ("Extent to which the ad arouses emotions in general (p. 10)", scale_txt),
    }
    if study == 2:
        cols["price_level"] = ("Price level of the advertised offer (H2b)", "1 low (packaged goods), 2 moderate (electronics, retail), 3 high (cars)")
    for e in EMOTIONS:
        cols[f"emo_{e}"] = (f"Extent to which the ad arouses {EMO_DESC[e]} (H3; Table 2)", scale_txt)
    cols.update({
        "surprise": ("Extent to which the ad departs from what a typical viewer expects (H4)", scale_txt),
        "suspense": ("Extent of suspense (H4)", scale_txt),
        "drama": ("Overall rating of drama (listed in Table 2; not the paper's dramatisation scale)", scale_txt),
        "narrator": ("Extent of a third-party narrator / voice-over / descriptive text (Table 2 calls it 'narrative'; p. 10)", scale_txt),
        "character": ("Extent to which the ad uses characters (one of the two dramatisation indicators, p. 10)", scale_txt),
        "plot": ("Extent to which the ad has a plot (the other dramatisation indicator, p. 10)", scale_txt),
        "surprise_location": ("Where the surprising outcome occurs (Table 2)", "0 none, 1 beginning, 2 middle, 3 end, 4 throughout"),
        "sex_appeal": ("Ad contains sexual appeals (p. 10)", "0/1"),
        "baby": ("A baby appears as a character (p. 10)", "0/1"),
        "animal": ("An animal appears as a character (p. 10)", "0/1"),
        "cartoon": ("A cartoon character appears (p. 10)", "0/1"),
        "celebrity": ("A celebrity appears (p. 10)", "0/1"),
        "brand_location": ("Where the brand name/logo appears (H5; p. 10)", "0 none, 1 early, 2 end, 3 intermittent (several places in the middle)"),
        "brand_seconds": ("Seconds during which the brand name/logo is shown or the brand is mentioned (H5)", "seconds"),
        "timeliness": ("Ad relates to a contemporary event, e.g. a sports event or holiday (p. 10)", "0/1"),
    })
    return cols


CODEBOOK = {
    "channels.csv": {
        "description": "One row per YouTube brand channel that appears in Study 1 (all 109 tracked channels) or in the Study 2 pool.",
        "mimics": "Researchers' list of brand channels (Web Appendix Table A1); brands replaced by synthetic labels",
        "unit": "brand channel",
        "key": ["channel_id"],
        "columns": {
            "channel_id": "Synthetic YouTube channel identifier",
            "brand_label": "Synthetic brand label (the paper treats channel = brand)",
            "product_category": ("Product category of the brand (real category, assumed assignment)", "text"),
            "s1_tracked": ("Channel was tracked in Study 1 (p. 8)", "0/1"),
            "s1_selection_route": ("Why the channel was tracked in Study 1: top-100 U.S. advertiser of 2012 with a channel, or an additional brand active on YouTube (p. 8); blank if not tracked",
                                   "top100_us_advertiser_2012 / active_youtube_brand"),
        },
    },
    "s1_videos_tracked.csv": {
        "description": "One row per ad uploaded by a tracked channel between 25 Nov 2013 and 4 Mar 2014 (the Study 1 sampling frame). Includes re-uploads of the same ad.",
        "mimics": "YouTube Data API v3 video and channel resources, pulled at upload time",
        "unit": "video ad (upload)",
        "key": ["video_id"],
        "columns": {
            "video_id": "Synthetic video identifier",
            "channel_id": "Channel that uploaded the ad (links to channels.csv)",
            "title": ("Video title (synthetic template; re-uploads repeat the title of the original upload)", "text"),
            "published_at_utc": ("Upload time", "YYYY-MM-DD HH:MM, UTC"),
            "duration_iso8601": ("Ad length as returned by the API", "ISO-8601 duration, e.g. PT1M35S = 95 s"),
            "channel_subscribers_at_upload": ("Channel subscribers when the ad was uploaded (p. 8)", "count"),
        },
    },
    "s1_share_polls.csv": {
        "description": "Cumulative number of times each ad's URL had been shared, by platform, at successive API polls. The hourly log is thinned to 11 polls per ad (about 1 h, 1-7 d, 10 d, 14 d, 21 d, 30 d and 33 d after upload).",
        "mimics": "Hourly queries of the share-count APIs of Facebook, Twitter, Google+, LinkedIn, StumbleUpon and Pinterest (p. 8)",
        "unit": "video ad x poll",
        "key": ["video_id", "polled_at_utc"],
        "columns": {
            "video_id": "Synthetic video identifier",
            "polled_at_utc": ("Time of the API poll (on the hour)", "YYYY-MM-DD HH:MM, UTC"),
            **{f"shares_{p}": (f"Cumulative shares of the ad's URL on {PLATFORM_NAMES[p]} at this poll (blank = failed API call)", "count")
               for p in PLATFORMS},
        },
    },
    "s1_sample_draw.csv": {
        "description": "The stratified random draw of Study 1: 90 ads from each of four share strata (360 ads, before duplicates were removed).",
        "mimics": "Researchers' sampling record (p. 9)",
        "unit": "drawn video ad",
        "key": ["video_id"],
        "columns": {
            "video_id": "Synthetic video identifier",
            "stratum": ("Share stratum the ad was drawn from: 1 = below the 50% quantile of 30-day shares, 2 = 50-75%, 3 = 75-90%, 4 = above 90%", "1-4"),
            "draw_order": ("Order in the draw list", "1-360"),
        },
    },
    "s1_coder_ratings.csv": {
        "description": "Content ratings of the 345 Study 1 ads, one row per ad and coder (three independent coders).",
        "mimics": "Coding sheets of three trained coders (Table 2; pp. 9-10)",
        "unit": "video ad x coder",
        "key": ["video_id", "coder_id"],
        "columns": _coder_columns(EXTENT_S1, 1),
    },
    "s1_price_coding.csv": {
        "description": "Price level of the advertised offer for the 345 Study 1 ads, rated by two coders who did not do the other coding.",
        "mimics": "Price coding sheet (p. 9)",
        "unit": "video ad x price coder",
        "key": ["video_id", "coder_id"],
        "columns": {
            "video_id": "Synthetic video identifier",
            "coder_id": ("Price coder identifier", "S1_P1, S1_P2"),
            "price_level": ("Price level of the advertised offer (H2b)", "1 low (packaged goods), 2 moderate (electronics, retail), 3 high (cars)"),
        },
    },
    "s2_youtube_videos.csv": {
        "description": "One row per ad in the Study 2 pool of randomly sampled YouTube ads uploaded January 2014 - February 2017.",
        "mimics": "YouTube Data API v3 video and channel resources (fields listed on p. 14); a single pull at data collection is assumed",
        "unit": "video ad",
        "key": ["video_id"],
        "columns": {
            "video_id": "Synthetic video identifier",
            "channel_id": "Channel that uploaded the ad (links to channels.csv)",
            "published_at_utc": ("Upload time", "YYYY-MM-DD HH:MM, UTC"),
            "duration_iso8601": ("Ad length as returned by the API", "ISO-8601 duration"),
            "privacy_status": ("Public availability of the video at collection", "public / unlisted / private / deleted"),
            "view_count": ("Total views at collection (blank if not available)", "count"),
            "like_count": ("Likes at collection (blank if hidden or not available)", "count"),
            "dislike_count": ("Dislikes at collection (blank if hidden or not available)", "count"),
            "channel_subscribers": ("Channel subscribers at collection, not at upload (timing assumed; p. 14 does not say)", "count"),
            "retrieved_at_utc": ("Time of the API pull", "YYYY-MM-DD HH:MM, UTC"),
        },
    },
    "s2_screening.csv": {
        "description": "Screening of the Study 2 pool: automated language detection on titles plus the researchers' manual checks.",
        "mimics": "Researchers' screening log (p. 14)",
        "unit": "video ad",
        "key": ["video_id"],
        "columns": {
            "video_id": "Synthetic video identifier",
            "title_lang_auto": ("Language detected automatically from the title", "ISO 639-1 code; und = undetermined"),
            "lang_manual_check": ("Language after manual verification", "en / other"),
            "targets_us_market": ("Advertised offer targets U.S. customers (manual check)", "0/1"),
            "content_type": ("Original ad or a copy/adaptation of older ads", "original_ad / compilation / bloopers / reupload_of_older_ad"),
        },
    },
    "s2_share_scrape.csv": {
        "description": "Total shares of each Study 2 ad's URL on the four major platforms, pulled once at collection (assumed; lifetime totals, not 30-day counts).",
        "mimics": "Share-count APIs of Facebook (Graph API), Twitter, Google+ and LinkedIn (p. 14)",
        "unit": "video ad",
        "key": ["video_id"],
        "columns": {
            "video_id": "Synthetic video identifier",
            "scraped_at_utc": ("Time of the API pull", "YYYY-MM-DD HH:MM, UTC"),
            "shares_facebook": ("Cumulative shares on Facebook", "count"),
            "shares_twitter": ("Cumulative shares on Twitter", "count"),
            "shares_googleplus": ("Cumulative shares on Google+", "count"),
            "shares_linkedin": ("Cumulative shares on LinkedIn", "count"),
        },
    },
    "s2_sample_draw.csv": {
        "description": "The stratified random draw of Study 2 (512 eligible ads).",
        "mimics": "Researchers' sampling record (p. 14)",
        "unit": "drawn video ad",
        "key": ["video_id"],
        "columns": {
            "video_id": "Synthetic video identifier",
            "stratum": ("Share stratum (1 = lowest ... 4 = highest; cut points assumed to be the 50/75/90% quantiles of eligible ads)", "1-4"),
            "draw_order": ("Order in the draw list", "1-512"),
        },
    },
    "s2_coder_ratings.csv": {
        "description": "Content ratings of the 512 Study 2 ads on five-point scales: two coders for every ad, plus a third coder for the items on which they disagreed.",
        "mimics": "Coding sheets (p. 14; Web Appendix Table A3)",
        "unit": "video ad x coder",
        "key": ["video_id", "coder_id"],
        "columns": _coder_columns(EXTENT_S2, 2),
    },
}


def main() -> None:
    r = ms.rng(SEED)
    for name, df in build(r).items():
        ms.save_csv(df, DATA_DIR, name, decimals=3)
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
