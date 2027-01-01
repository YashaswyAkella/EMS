"""
Synthetic raw data for:
    Beichert, M., Bayerl, A., Goldenberg, J., & Lanz, A. (2024), "Revenue Generation Through
    Influencer Marketing," Journal of Marketing, 88(4), 40-63.

Built from the open-access full text of the article. The web appendices (A-L), which describe how
reach and influencer cost were imputed (E, F) and how the field studies were run (J-L), were not
consulted; everything they would specify is an assumption here.

What the paper describes (paraphrased; journal page numbers):
    - A European direct-to-consumer fashion firm supplies 2,808 influencer-specific discount codes
      created 2018-2021, each shared in one sponsored Instagram feed posting by one of 1,698
      influencers; all sales made with a code are attributed to it (pp. 46-47)
                                              -> data/code_registry.csv, data/influencer_crm.csv,
                                                 data/shop_sales_daily.csv
    - Followers on the posting day, engagement on the five postings before the sponsored posting,
      and the sponsored posting's own likes, comments and replies (pp. 46-47; Table 2)
                                              -> data/instagram_posts.csv
    - Profile, audience and image controls (Table 2, pp. 48-49)
                                              -> data/profile_snapshots.csv, data/audience_reports.csv,
                                                 data/image_features.csv
    - Reach and payment are not observed; they are inferred from industry sources (p. 46)
                                              -> data/industry_benchmarks.csv
    - LIWC on translated follower comments and influencer replies of the five earlier postings
      (pp. 52-53; Table 4)                    -> data/comment_liwc.csv
    - Three field studies run with two influencer-marketing platforms (pp. 54-55; Table 5;
      Appendix D, p. 61)                      -> data/field_outreach.csv, data/field_campaign.csv,
                                                 data/field_orders.csv

Run from anywhere:
    python generate.py
It writes data/*.csv, data/codebook.csv and DATA_DICTIONARY.md next to this file.
"""
from __future__ import annotations

import string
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

TITLE = "Beichert, Bayerl, Goldenberg & Lanz (2024), Revenue Generation Through Influencer Marketing"
SEED = 20270213
FIELD_SEED = 20270241  # separate stream for the three field studies (few orders per cell)
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants taken from the paper
# --------------------------------------------------------------------------- #
N_CODES = 2808            # codes / sponsored postings in the analysis (p. 46)
N_INF = 1698              # influencers (p. 46)
START, END = "2018-01-08", "2021-12-22"   # codes created 2018-2021 (p. 46)
F_MIN, F_MAX = 1219, 1399480              # followers on the posting day (Table 2)
# Field studies (Table 5, p. 54; Appendix D, p. 61): contacted / accepted in time / posted / insights
FIELD = {
    1: {"low": (1472, 70, 68, 68), "high": (1763, 73, 70, 19)},
    2: {"low": (5272, 70, 60, 60), "high": (4557, 70, 54, 54)},
    3: {"low": (810, 56, 36, 24), "high": (1177, 43, 31, 23)},
}
FIELD_MEAN_F = {1: {"low": 1009, "high": 57450}, 2: {"low": 1863, "high": 71459}, 3: {"low": 11481, "high": 50142}}
FIELD_DATES = {  # contact, acceptance deadline, posting window, insights deadline (Appendix D)
    1: ("2020-06-09", "2020-06-11", ("2020-06-11", "2020-06-13"), "2020-06-28"),
    2: ("2020-10-14", "2020-10-18", ("2020-10-18", "2020-10-25"), "2020-10-31"),
    3: ("2021-05-18", "2021-05-28", ("2021-06-11", "2021-06-26"), "2021-07-14"),
}

# --------------------------------------------------------------------------- #
# 2. Assumed structure (calibrated to Table 2, Table 3 and Appendix C; see README)
# --------------------------------------------------------------------------- #
N_CODES_2022, N_NEW_INF_2022 = 45, 12      # codes created in early 2022 (outside the window)
N_UNPOSTED, N_UNPOSTED_ONLY = 110, 64      # codes never shared; influencers who never posted
N_INTERNAL = 12                            # staff / test codes
L_MODE, SIG_LO, SIG_HI = 9.68, 1.20, 1.42  # split-normal log followers at the first posting
AREAS = ["Benelux", "DACH", "Mediterranean", "Nordic", "Other"]
AREA_P = [0.21, 0.38, 0.17, 0.15, 0.09]
AREA_COUNTRIES = {
    "Benelux": (["NL", "BE", "LU"], [0.62, 0.35, 0.03]),
    "DACH": (["DE", "AT", "CH"], [0.74, 0.13, 0.13]),
    "Mediterranean": (["IT", "ES", "PT", "GR", "HR"], [0.40, 0.34, 0.12, 0.08, 0.06]),
    "Nordic": (["SE", "DK", "NO", "FI"], [0.38, 0.26, 0.20, 0.16]),
    "Other": (["PL", "FR", "GB", "CZ", "IE"], [0.32, 0.25, 0.20, 0.13, 0.10]),
}
# mediation structure (log scale; Table 3 and Appendix C give the targets)
A1 = -0.175               # log follower engagement on log followers, holding the controls
B1, B2, C_DIR = 0.615, 30.0, -0.205   # log revenue per follower on log FE, IE and log followers
SIG_FE, SIG_RPF, SIG_RE = 0.45, 1.24, 0.62  # residual SDs (posting level) and influencer effect
RPF_ICPT = -3.26          # intercept of log revenue per follower (sets the level; Table 2 means)
AOV_EUR, UNITS_PER_ORDER = 115.0, 4.2   # revenue per buyer about EUR 110-119 (p. 47 fn. 1), item price EUR 27-28 (p. 51)
# industry rate card (assumed; Web Appendices E and F not consulted)
REACH_A, REACH_E = 0.29, -0.12         # reach share = A * (followers / 10,000)^E
PRICE_A, PRICE_E = 12.3, -0.15         # EUR per 1,000 followers = A * (followers / 10,000)^E


def _split_normal(r: np.random.Generator, n: int, mode: float, s_lo: float, s_hi: float) -> np.ndarray:
    z = r.normal(size=n)
    side = r.random(n) < s_lo / (s_lo + s_hi)
    return np.where(side, mode - np.abs(z) * s_lo, mode + np.abs(z) * s_hi)


def _codes(r: np.random.Generator, n: int, used: set) -> list[str]:
    """Random 5-character code stems (letters and digits, no real names)."""
    alphabet = np.array(list(string.ascii_uppercase.replace("O", "").replace("I", "") + "23456789"))
    out = []
    while len(out) < n:
        s = "".join(r.choice(alphabet, 5))
        if s not in used and not s.isalpha():
            used.add(s)
            out.append(s)
    return out


def _clip(x, lo, hi):
    return np.clip(x, lo, hi)


def _days(d: str) -> int:
    return int((pd.Timestamp(d) - pd.Timestamp("2018-01-01")).days)


def _date(day: np.ndarray) -> np.ndarray:
    return (pd.Timestamp("2018-01-01") + pd.to_timedelta(np.asarray(day, float), unit="D")).strftime("%Y-%m-%d").to_numpy()


def _stamp(day_float: np.ndarray) -> np.ndarray:
    ts = pd.Timestamp("2018-01-01") + pd.to_timedelta(np.asarray(day_float, float) * 86400, unit="s")
    return ts.strftime("%Y-%m-%d %H:%M").to_numpy()


def _season(month: np.ndarray) -> np.ndarray:
    return np.select([np.isin(month, [12, 1, 2]), np.isin(month, [3, 4, 5]), np.isin(month, [6, 7, 8])],
                     ["winter", "spring", "summer"], "fall")


# --------------------------------------------------------------------------- #
# 3. Build the raw files
# --------------------------------------------------------------------------- #
def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    # ------------------------------------------------------------------ influencers and postings
    n_inf_all = N_INF + N_NEW_INF_2022
    k = r.geometric(1 - 0.39, N_INF)
    k = np.minimum(k, 12)
    while k.sum() != N_CODES:                       # postings per influencer, exactly 2,808
        i = r.integers(N_INF)
        if k.sum() > N_CODES and k[i] > 1:
            k[i] -= 1
        elif k.sum() < N_CODES and k[i] < 12:
            k[i] += 1
    inf_area = r.choice(len(AREAS), n_inf_all, p=AREA_P)
    home = np.array([r.choice(AREA_COUNTRIES[AREAS[a]][0], p=AREA_COUNTRIES[AREAS[a]][1]) for a in inf_area], dtype=object)
    L0 = _clip(_split_normal(r, n_inf_all, L_MODE, SIG_LO, SIG_HI), np.log(F_MIN), np.log(F_MAX))
    growth = r.normal(0.12, 0.20, n_inf_all)       # log follower growth per year
    psi = r.normal(size=n_inf_all)                  # closeness of the community (latent)
    rho = np.exp(2.15 + 0.30 * psi + r.normal(0, 0.75, n_inf_all))   # replies per post (influencer habit)
    lam = np.exp(r.normal(np.log(0.33), 0.5, n_inf_all)).clip(0.05, 2.0)  # posts per day
    re_rpf = r.normal(0, SIG_RE, n_inf_all)         # influencer component of revenue per follower

    # posting dates (days since 2018-01-01), 2,808 in 2018-2021 plus 45 in early 2022
    lo, hi = _days(START), _days(END)
    inf_of, day_of = [], []
    for i in range(N_INF):
        d = np.sort(r.uniform(lo, hi, k[i]))
        for j in range(1, len(d)):
            d[j] = max(d[j], d[j - 1] + 4 + r.integers(0, 20))
        d = np.where(d > hi, hi - r.uniform(0, 60, len(d)), d)
        d = np.sort(d)
        for j in range(1, len(d)):
            d[j] = max(d[j], d[j - 1] + 3)
        inf_of += [i] * len(d)
        day_of += list(d)
    extra_inf = np.concatenate([r.choice(N_INF, N_CODES_2022 - N_NEW_INF_2022, replace=False), np.arange(N_INF, n_inf_all)])
    inf_of += list(extra_inf)
    day_of += list(r.uniform(_days("2022-01-05"), _days("2022-03-28"), N_CODES_2022))
    inf_of, day_of = np.array(inf_of), np.array(day_of)
    order = np.lexsort((day_of, inf_of))
    inf_of, day_of = inf_of[order], day_of[order]
    nP = len(inf_of)
    in_window = day_of <= hi + 5
    hour_w = np.array([1, .6, .3, .2, .2, .4, 1.2, 2.2, 3.2, 3.6, 3.8, 4.2, 5.2, 5.4, 5.0,
                       4.8, 5.2, 5.8, 6.6, 7.2, 7.0, 5.6, 3.8, 2.2])
    hour = r.choice(np.arange(24), nP, p=hour_w / hour_w.sum())
    tpost = np.floor(day_of) + (hour + r.random(nP)) / 24
    first_day = pd.Series(tpost).groupby(inf_of).transform("min").to_numpy()
    L = _clip(L0[inf_of] + growth[inf_of] * (tpost - first_day) / 365.25 + r.normal(0, 0.02, nP), np.log(F_MIN), np.log(F_MAX))
    F = np.round(np.exp(L)).astype(int)
    Lc = L - 9.9
    ps = psi[inf_of]

    # ------------------------------------------------------------------ profile, audience, posting controls
    following = np.round(np.exp(_clip(6.79 - 0.18 * np.maximum(Lc, 0) ** 2 - 0.03 * np.minimum(Lc, 0) ** 2 + r.normal(0, 0.84, nP), np.log(15), np.log(7502)))).astype(int)
    media_count = np.round(np.exp(_clip(6.15 + 0.33 * Lc + r.normal(0, 0.78, nP), np.log(7), np.log(5962)))).astype(int)
    acct_age = _clip(r.normal(1690 + 55 * Lc, 690, nP), 1, 3769).round()
    first_post_day = np.floor(tpost) - acct_age
    n_sponsored = np.round(np.expm1(_clip(3.95 + 0.42 * Lc + r.normal(0, 1.15, nP), 0, np.log1p(1615)))).astype(int)
    n_brand = 1 + r.negative_binomial(0.55, 0.55 / (0.55 + np.exp(2.30 + 0.22 * Lc - 0.08 * Lc**2)))
    n_brand = np.minimum(n_brand, 254)
    beauty_inf = _clip(r.normal(2.167, 0.33, n_inf_all), 1.213, 3.442)
    age_f = _clip(r.normal(27.2 + 0.45 * Lc - 0.30 * Lc**2, 2.6, nP), 20, 36)
    female = _clip(ms.logistic(0.47 + 0.06 * Lc + r.normal(0, 0.75, nP)), 0.07, 0.976)
    cauc = _clip(ms.logistic(1.62 - 0.10 * Lc + r.normal(0, 0.55, nP)), 0.414, 0.976)
    fashion_rank = np.minimum(1 + r.poisson(np.exp(-1.00 + 0.25 * Lc + r.normal(0, 0.7, nP))), 10)
    home_share = _clip(r.normal(0.395 - 0.03 * Lc, 0.165, nP), 0, 0.936)
    geo_gini = _clip(r.normal(0.468 - 0.026 * Lc, 0.10, nP), 0.04, 0.725)
    activity = _clip(r.normal(0.625 - 0.045 * Lc + 0.025 * Lc**2, 0.15, nP), 0.12, 0.96)
    disc_logit = 0.15 * Lc + r.normal(0, 1, nP)
    disc = np.select([disc_logit < -0.95, disc_logit < 0.85, disc_logit < 1.75], [0.15, 0.20, 0.25], 0.30)
    cap_len = np.round(np.exp(_clip(5.58 + 0.06 * Lc - 0.06 * Lc**2 + r.normal(0, 0.80, nP), np.log(19), np.log(4732)))).astype(int)
    tone_ad = np.round(_clip(1 + 98 * r.beta(2.0 + 0.10 * Lc, 1.55, nP), 7, 99), 2)
    file_kb = np.round(np.exp(r.normal(np.log(185), 0.45, nP)), 1)
    balance = np.round(_clip(r.normal(114.3, 21, nP), 32, 177), 2)
    clarity = np.round(_clip(r.beta(2.9, 3.6, nP), 0.019, 0.984), 3)
    sharp = np.round(np.exp(_clip(r.normal(7.49, 0.70, nP), np.log(102), np.log(15269))), 1)
    n_faces = np.where(r.random(nP) < ms.logistic(1.42 + 0.10 * Lc), 1 + (r.random(nP) < 0.18), 0)
    area_post = inf_area[inf_of]
    month = pd.to_datetime(_date(np.floor(tpost))).month.to_numpy()
    season = _season(month)
    tod = np.select([hour < 6, hour < 12, hour < 17], ["night", "morning", "afternoon"], "evening")

    # ------------------------------------------------------------------ the five earlier postings (and a few more)
    # organic timeline per influencer: for every sponsored posting, scrape back until six non-sponsored
    # postings are found (or the previous focal posting is reached); some are other brands' paid posts
    feed_rows = []
    prev_lists = []                                   # indices (in feed_rows) of the 5 earlier organic posts
    by_inf = pd.Series(np.arange(nP)).groupby(inf_of).apply(list)
    comment_share_prev = ms.logistic(-4.09 - 0.50 * Lc + 0.35 * ps + r.normal(0, 0.3, nP))
    for i, idx in by_inf.items():
        organic = []                                   # (time, other_brand_paid)
        for s_pos, p in enumerate(idx):
            t = tpost[p]
            stop = tpost[idx[s_pos - 1]] if s_pos > 0 else -np.inf
            got = 0
            while got < 6:
                t -= r.exponential(1 / lam[i]) + 0.02
                if t <= stop:
                    break
                paid = r.random() < 0.06
                organic.append((t, paid, p))
                got += 0 if paid else 1
        organic.sort()
        times = np.array([o[0] for o in organic])
        paid = np.array([o[1] for o in organic])
        base = len(feed_rows)
        for t_, pd_ in zip(times, paid):
            feed_rows.append((i, t_, bool(pd_), -1))
        for p in idx:
            ok = np.where((times < tpost[p]) & (~paid))[0]
            prev_lists.append((p, [base + j for j in ok[-5:]]))
    n_org = len(feed_rows)
    o_inf = np.array([f[0] for f in feed_rows])
    o_t = np.array([f[1] for f in feed_rows])
    o_paid = np.array([f[2] for f in feed_rows])
    prev_of = dict(prev_lists)
    # followers at each earlier posting (time-varying), engagement on it
    host = np.full(n_org, -1)
    for p, lst in prev_of.items():
        host[lst] = p
    # posts not in any five-post window inherit the nearest later focal posting of the influencer
    nxt = pd.DataFrame({"i": np.concatenate([o_inf, inf_of]), "t": np.concatenate([o_t, tpost]),
                        "p": np.concatenate([host, np.arange(nP)]), "focal": np.r_[np.zeros(n_org), np.ones(nP)]})
    nxt = nxt.sort_values(["i", "t"], ascending=[True, False])
    nxt["pf"] = nxt["p"].where(nxt["focal"] == 1).groupby(nxt["i"]).ffill()
    nxt = nxt[nxt.focal == 0].sort_index()
    host_all = np.where(host >= 0, host, nxt["pf"].to_numpy()).astype(int)
    o_L = L[host_all] - growth[o_inf] * (tpost[host_all] - o_t) / 365.25 + r.normal(0, 0.004, n_org)
    o_F = np.round(np.exp(o_L)).astype(int)

    # true follower engagement of the influencer around each focal posting (log scale)
    lfe = (-2.92 + A1 * Lc + 0.30 * ps + 1.60 * (activity - 0.65) - 0.10 * (np.log(following) - 6.6)
           - 0.12 * (np.log1p(n_sponsored) - 3.9) - 0.04 * (age_f - 27) + 0.35 * (cauc - 0.82)
           + 0.20 * (geo_gini - 0.47) + 0.18 * (area_post == 1) + 0.14 * (area_post == 3) + r.normal(0, SIG_FE, nP))
    o_lfe = lfe[host_all] + r.normal(0, 0.45, n_org) + np.where(o_paid, -0.25, 0)
    o_eng = np.maximum(1, np.round(o_F * np.exp(o_lfe))).astype(int)
    o_cs = _clip(comment_share_prev[host_all] * np.exp(r.normal(0, 0.35, n_org)), 0.001, 0.6)
    o_comments = r.binomial(o_eng, o_cs)
    o_likes = o_eng - o_comments
    o_replies = np.minimum(r.negative_binomial(1.2, 1.2 / (1.2 + rho[o_inf])), np.ceil(1.6 * o_comments + 1)).astype(int)
    tone_inf = 45 + 12 * r.exponential(1.0, n_inf_all)
    o_caption_tone = np.round(_clip(r.normal(tone_inf[o_inf] + 1.5 * Lc[host_all] - 3, 15, n_org), 1, 99), 2)
    o_cap_len = np.round(np.exp(_clip(5.3 + r.normal(0, 0.85, n_org), np.log(5), np.log(2200)))).astype(int)

    # mediators exactly as the paper defines them (five earlier postings, means over means)
    FE = np.zeros(nP)
    IE = np.zeros(nP)
    for p in range(nP):
        lst = prev_of[p]
        FE[p] = (o_likes[lst] + o_comments[lst]).sum() / o_F[lst].sum()
        IE[p] = o_replies[lst].sum() / o_F[lst].sum()

    # sponsored posting's own engagement
    ratio = np.exp(-0.20 - 0.053 * Lc + r.normal(0, 0.52, nP))
    e_ad = np.maximum(80, np.round(F * FE * ratio)).astype(int)
    lc_ad = 3.74 + 0.33 * Lc + 0.70 * (np.log(FE) + 2.75) + r.normal(0, 0.71, nP)
    comments_ad = np.minimum(r.poisson(np.exp(lc_ad)), e_ad // 2)
    likes_ad = np.maximum(75, e_ad - comments_ad)
    replies_ad = np.minimum(r.negative_binomial(1.0, 1.0 / (1.0 + 9.0 * rho[inf_of] ** 0.25)), np.ceil(1.5 * comments_ad + 1)).astype(int)

    # ------------------------------------------------------------------ revenue through the code
    comp = FE - (likes_ad + comments_ad) / F
    log_rpf = (RPF_ICPT + C_DIR * Lc + B1 * (np.log(FE) + 2.6) + B2 * (IE - 0.001) + re_rpf[inf_of]
               - 0.15 * (np.log(following) - 6.6) + 0.12 * (np.log(n_brand) - 1.6) - 0.06 * (np.log1p(n_sponsored) - 3.9)
               + 0.04 * (age_f - 27) + 0.95 * (female - 0.6) - 0.05 * (fashion_rank - 1.5) + 1.0 * (geo_gini - 0.47)
               + 0.15 * (home_share - 0.4) + 0.20 * (activity - 0.65) - 7.0 * (disc - 0.2) + 0.05 * (np.log(sharp) - 7.5)
               - 2.5 * comp
               + np.select([area_post == 1, area_post == 2, area_post == 3, area_post == 4], [0.20, -0.95, 0.60, -0.80], 0.0)
               + np.select([tod == "night", tod == "morning", tod == "evening"], [0.5, 0.08, -0.04], 0.0)
               + np.select([season == "summer", season == "winter", season == "spring"], [-0.17, -0.22, 0.05], 0.0)
               + r.normal(0, SIG_RPF, nP))
    log_rpf = np.minimum(log_rpf, np.log(20.0))
    target_rev = np.exp(log_rpf) * F
    aov = AOV_EUR * np.exp(r.normal(0, 0.12, nP)) * (1 - disc) / 0.8
    n_orders = np.maximum(1, r.poisson(target_rev / aov))
    _TRUTH.update(dict(FE=FE, IE=IE, L=L, log_rpf=log_rpf))

    # ------------------------------------------------------------------ identifiers
    used: set = set()
    stems = _codes(r, nP + N_UNPOSTED + N_INTERNAL, used)
    code = np.array([f"{s}{int(d * 100)}" for s, d in zip(stems[:nP], disc)], dtype=object)
    inf_id = np.array(ms.ids("INF", n_inf_all + N_UNPOSTED_ONLY, width=4), dtype=object)
    inf_id = inf_id[r.permutation(len(inf_id))]
    post_focal_id = np.array(ms.ids("P", nP, width=6), dtype=object)

    # ------------------------------------------------------------------ shop: orders aggregated by code and day
    tot = int(n_orders.sum())
    owner = np.repeat(np.arange(nP), n_orders)
    created = np.floor(tpost) - r.integers(2, 22, nP)
    created = np.where(in_window, np.maximum(created, _days("2018-01-02")), np.maximum(created, _days("2022-01-02")))
    leak = r.random(nP) < 0.06
    u = r.random(tot)
    off = np.where(u < 0.86, np.floor(r.exponential(1.4, tot)),
                   np.where(u < 0.985, r.integers(7, 61, tot), -r.integers(1, 8, tot)))
    late = leak[owner] & (r.random(tot) < 0.25)
    off = np.where(late, r.integers(60, 400, tot), off)
    oday = np.maximum(np.floor(tpost[owner]) + off, created[owner])
    val = aov[owner] * np.exp(r.normal(-0.18, 0.6, tot))
    units = 1 + r.poisson(UNITS_PER_ORDER - 1, tot)
    sales = pd.DataFrame({"p": owner, "day": oday, "orders": 1, "units": units, "net": val})
    # unposted codes that leaked, and internal codes
    unp_n = r.poisson(0.4, N_UNPOSTED)
    unposted_created = r.uniform(lo, hi, N_UNPOSTED).round()
    int_created = r.uniform(lo, hi, N_INTERNAL).round()
    extra = []
    for j in range(N_UNPOSTED):
        for _ in range(unp_n[j]):
            extra.append((nP + j, unposted_created[j] + r.integers(0, 200), 1, 1 + r.poisson(2.5), AOV_EUR * np.exp(r.normal(-0.4, 0.6))))
    for j in range(N_INTERNAL):
        for _ in range(r.integers(1, 6)):
            extra.append((nP + N_UNPOSTED + j, int_created[j] + r.integers(0, 30), 1, 1 + r.poisson(0.5), 20 * np.exp(r.normal(0, 0.8))))
    sales = pd.concat([sales, pd.DataFrame(extra, columns=sales.columns)], ignore_index=True)
    disc_all = np.r_[disc, r.choice([0.15, 0.2, 0.25], N_UNPOSTED), np.full(N_INTERNAL, 0.5)]
    code_all = np.r_[code, np.array([f"{s}{int(d * 100)}" for s, d in zip(stems[nP:nP + N_UNPOSTED], disc_all[nP:nP + N_UNPOSTED])], dtype=object),
                     np.array([f"TEST{s}" for s in stems[nP + N_UNPOSTED:]], dtype=object)]
    daily = sales.groupby(["p", "day"], as_index=False).agg(orders=("orders", "sum"), units=("units", "sum"), net=("net", "sum"))
    daily["net"] = daily["net"].round(2)
    dd = disc_all[daily["p"].to_numpy()]
    daily["disc_amt"] = (daily["net"] * dd / (1 - dd)).round(2)
    shop = pd.DataFrame({
        "code": code_all[daily["p"].to_numpy()],
        "order_date": _date(daily["day"].to_numpy()),
        "orders": daily["orders"].astype(int),
        "units": daily["units"].astype(int),
        "gross_merch_value_eur": (daily["net"] + daily["disc_amt"]).round(2),
        "discount_eur": daily["disc_amt"],
        "net_revenue_eur": daily["net"],
    }).sort_values(["order_date", "code"]).reset_index(drop=True)

    # ------------------------------------------------------------------ firm: code registry and influencer CRM
    unposted_inf = np.r_[r.choice(N_INF, N_UNPOSTED - N_UNPOSTED_ONLY), n_inf_all + np.arange(N_UNPOSTED_ONLY)]
    reg = pd.DataFrame({
        "code_id": "",
        "code": code_all,
        "influencer_id": np.r_[inf_id[inf_of], inf_id[unposted_inf], np.full(N_INTERNAL, "", dtype=object)],
        "code_type": ["influencer"] * (nP + N_UNPOSTED) + ["internal test"] * N_INTERNAL,
        "created_date": _date(np.r_[created, unposted_created, int_created]),
        "discount_pct": np.round(disc_all * 100).astype(int),
        "campaign_area": np.r_[np.array(AREAS, dtype=object)[area_post], np.array(AREAS, dtype=object)[inf_area[np.minimum(unposted_inf, n_inf_all - 1)]],
                               np.full(N_INTERNAL, "", dtype=object)],
        "post_id": np.r_[post_focal_id, np.full(N_UNPOSTED + N_INTERNAL, "", dtype=object)],
    })
    reg = reg.sort_values(["created_date", "code"]).reset_index(drop=True)
    reg["code_id"] = ms.ids("C", len(reg), width=5)
    n_crm = n_inf_all + N_UNPOSTED_ONLY
    first_code_day = pd.Series(np.r_[created, unposted_created[: N_UNPOSTED]]).groupby(np.r_[inf_of, unposted_inf]).min()
    onboard = np.array([first_code_day.get(i, lo) for i in range(n_crm)]) - r.integers(5, 60, n_crm)
    L_crm = np.r_[L0, _split_normal(r, N_UNPOSTED_ONLY, L_MODE, SIG_LO, SIG_HI)] - r.normal(0.08, 0.10, n_crm)
    crm_area = np.r_[inf_area, r.choice(len(AREAS), N_UNPOSTED_ONLY, p=AREA_P)]
    never = dict(zip(inf_id[n_inf_all:n_crm], np.array(AREAS, dtype=object)[crm_area[n_inf_all:]]))
    reg["campaign_area"] = reg["influencer_id"].map(never).fillna(reg["campaign_area"])  # influencers who never posted
    crm_home = np.r_[home, np.array([r.choice(AREA_COUNTRIES[AREAS[a]][0]) for a in crm_area[n_inf_all:]], dtype=object)]
    crm = pd.DataFrame({
        "influencer_id": inf_id[:n_crm],
        "home_country": crm_home,
        "onboarding_date": _date(np.maximum(onboard, lo - 30)),
        "handled_by": np.where(np.exp(_clip(L_crm, 7, 14.2)) > 60000, "account manager", "platform (automated)"),
        "followers_at_onboarding": np.round(np.exp(_clip(L_crm, np.log(900), np.log(F_MAX)))).astype(int),
        "beauty_score_profile": np.round(np.r_[beauty_inf, _clip(r.normal(2.167, 0.33, N_UNPOSTED_ONLY), 1.213, 3.442)], 3),
    }).sort_values("influencer_id").reset_index(drop=True)

    # ------------------------------------------------------------------ Instagram posts (focal + earlier)
    o_post_id = np.array(ms.ids("Q", n_org, width=6), dtype=object)
    posts = pd.DataFrame({
        "post_id": np.r_[post_focal_id, o_post_id],
        "influencer_id": np.r_[inf_id[inf_of], inf_id[o_inf]],
        "posted_at_local": np.r_[_stamp(tpost), _stamp(o_t)],
        "focal_code_post": np.r_[np.ones(nP, int), np.zeros(n_org, int)],
        "paid_partnership_label": np.r_[np.ones(nP, int), o_paid.astype(int)],
        "followers_at_post": np.r_[F, o_F],
        "likes": np.r_[likes_ad, o_likes],
        "comments": np.r_[comments_ad, o_comments],
        "replies_by_influencer": np.r_[replies_ad, o_replies],
        "caption_chars": np.r_[cap_len, o_cap_len],
        "caption_tone_liwc": np.r_[tone_ad, o_caption_tone],
    })
    posts = posts.sort_values(["influencer_id", "posted_at_local"]).reset_index(drop=True)

    # ------------------------------------------------------------------ provider snapshots and reports
    snaps = pd.DataFrame({
        "post_id": post_focal_id,
        "snapshot_date": _date(np.floor(tpost)),
        "following": following,
        "media_count": media_count,
        "first_post_date": _date(first_post_day),
        "n_sponsored_posts": n_sponsored,
        "n_posts_mentioning_brand": n_brand,
    })
    audience = pd.DataFrame({
        "post_id": post_focal_id,
        "report_date": _date(np.floor(tpost) - r.integers(0, 11, nP)),
        "follower_mean_age": np.round(age_f, 1),
        "share_female": np.round(female, 3),
        "share_caucasian": np.round(cauc, 3),
        "share_home_country": np.round(home_share, 3),
        "fashion_interest_rank": fashion_rank,
        "geo_concentration_gini": np.round(geo_gini, 3),
        "follower_activity_score": np.round(activity, 3),
    })
    image = pd.DataFrame({
        "post_id": post_focal_id,
        "file_size_kb": file_kb,
        "visual_balance": balance,
        "colour_clarity": clarity,
        "sharpness": sharp,
        "n_faces": n_faces.astype(int),
    })

    # ------------------------------------------------------------------ LIWC output for earlier postings
    cats = ["wc", "wps", "tone", "authentic", "ppron", "social", "affect", "emo_pos", "affiliation", "netspeak"]
    fw = ["prep", "article", "auxverb", "adverb", "conj", "ipron", "negate"]
    base_f = dict(wc=6.0, wps=5.2, tone=74, authentic=38, ppron=8.5, social=15.0, affect=12.0, emo_pos=9.0, affiliation=3.2, netspeak=6.0)
    slope_f = dict(wc=-0.10, wps=-0.07, tone=-0.5, authentic=-1.5, ppron=-0.45, social=-1.0, affect=-0.15, emo_pos=-0.25, affiliation=-0.04, netspeak=-0.09)
    base_i = dict(wc=7.5, wps=6.0, tone=80, authentic=33, ppron=10.0, social=20.0, affect=13.0, emo_pos=10.0, affiliation=4.0, netspeak=7.0)
    slope_i = dict(wc=0.0, wps=0.0, tone=-1.9, authentic=0.0, ppron=0.0, social=-2.5, affect=0.0, emo_pos=0.6, affiliation=0.1, netspeak=0.6)
    noise = dict(wc=1.6, wps=1.5, tone=14, authentic=16, ppron=3.0, social=5.0, affect=4.5, emo_pos=4.0, affiliation=1.8, netspeak=3.5)
    fw_base = dict(prep=6.0, article=2.2, auxverb=4.2, adverb=3.1, conj=2.6, ipron=2.3, negate=0.7)
    oLc = np.log(o_F) - 9.9
    liwc = []
    for who, n_texts, base, slope in (("followers", o_comments, base_f, slope_f), ("influencer", o_replies, base_i, slope_i)):
        keep = n_texts > 0
        m = int(keep.sum())
        shrink = 1 / np.sqrt(np.minimum(n_texts[keep], 30))
        d = {"post_id": o_post_id[keep], "author_group": who, "n_texts": n_texts[keep]}
        for c in cats:
            loud = 4.0 if (who == "influencer" and c in ("authentic", "affect", "ppron")) else 1.0
            v = base[c] + slope[c] * oLc[keep] + loud * noise[c] * (0.55 + 0.45 * shrink * 3) * r.normal(size=m) * 0.5
            d[c] = np.round(np.maximum(v, 1 if c in ("wc", "wps") else 0), 1)
        d["tone"] = np.clip(d["tone"], 1, 99)
        d["authentic"] = np.clip(d["authentic"], 1, 99)
        liwc.append(pd.DataFrame(d))
    liwc_f, liwc_i = liwc
    # function words: replies imitate the followers' style less as the account grows (language-style matching)
    idx_of = {pid: j for j, pid in enumerate(o_post_id)}
    jf = np.array([idx_of[x] for x in liwc_f.post_id])
    ji = np.array([idx_of[x] for x in liwc_i.post_id])
    for c in fw:
        style_inf = fw_base[c] * np.exp(r.normal(0, 0.30, n_inf_all))
        gap_inf = r.normal(0, 1, n_inf_all)
        sd_gap = np.clip(0.29 + 0.025 * oLc, 0.15, None) * np.exp(r.normal(0, 0.5, n_inf_all) - 0.125)[o_inf]
        style_f = style_inf[o_inf] * np.exp(r.normal(0, 0.22, n_org))
        style_i = style_inf[o_inf] * np.exp(sd_gap * gap_inf[o_inf] + r.normal(0, 0.22, n_org))
        liwc_f[c] = np.round(style_f[jf], 2)
        liwc_i[c] = np.round(style_i[ji], 2)
    comment_liwc = pd.concat([liwc_f, liwc_i], ignore_index=True)
    comment_liwc = comment_liwc.sort_values(["post_id", "author_group"]).reset_index(drop=True)

    # ------------------------------------------------------------------ industry rate card (assumed)
    edges = np.array([1000, 2500, 5000, 10000, 25000, 50000, 100000, 250000, 500000, 1000000, 2000000])
    mid = np.sqrt(edges[:-1] * edges[1:])
    bench = pd.DataFrame({
        "followers_from": edges[:-1],
        "followers_to": edges[1:] - 1,
        "reach_share_feed_post": np.round(REACH_A * (mid / 1e4) ** REACH_E, 3),
        "price_per_1000_followers_eur": np.round(PRICE_A * (mid / 1e4) ** PRICE_E, 2),
        "source": "synthetic industry benchmark report (median of reported rates)",
    })

    # ------------------------------------------------------------------ field studies (own random stream)
    r = ms.rng(FIELD_SEED)
    out_rows, camp_rows, ord_rows = [], [], []
    ccount = 0
    order_n = {1: {"low": 13, "high": 5}, 2: {"low": 17, "high": 9}, 3: {"low": 14, "high": 2}}
    for s in (1, 2, 3):
        c_day, acc_day, (p0, p1), ins_day = FIELD_DATES[s]
        cur = "GBP" if s == 3 else "EUR"
        for tier in ("low", "high"):
            n_con, n_acc, n_post, n_ins = FIELD[s][tier]
            mf = FIELD_MEAN_F[s][tier]
            if tier == "low" and s < 3:
                lf = r.normal(np.log(mf) - 0.06, 0.35, n_con)
            elif tier == "low":
                lf = np.log(10000) + r.exponential(np.log(mf / 10000) * 0.9, n_con)
            else:
                lf = np.log(mf) - 0.33 + r.exponential(0.25, n_con) + r.normal(0, 0.2, n_con)
            fol = np.round(np.exp(lf)).astype(int)
            resp_u = r.random(n_con)
            p_acc = (n_acc * 1.35) / n_con
            responded = resp_u < p_acc
            n_resp = int(responded.sum())
            if n_resp < n_acc:
                responded[np.where(~responded)[0][: n_acc - n_resp]] = True
            resp_time = np.where(responded, _days(c_day) + 0.3 + r.exponential(1.2 if s < 3 else 4.0, n_con), np.nan)
            ranks = np.argsort(np.where(responded, resp_time, np.inf))
            accepted = np.zeros(n_con, bool)
            accepted[ranks[:n_acc]] = True
            declined = (~responded) & (r.random(n_con) < 0.18)
            status = np.where(accepted, "accepted", np.where(responded, "accepted - slots full",
                                                             np.where(declined, "declined", "no response")))
            resp_time = np.where(declined, _days(c_day) + 0.5 + r.exponential(2.0, n_con), resp_time)
            cid = [f"S{s}{'L' if tier == 'low' else 'H'}{ccount + j + 1:05d}" for j in range(n_con)]
            ccount += n_con
            for j in range(n_con):
                out_rows.append({"study": s, "tier": tier, "contact_id": cid[j], "followers_at_contact": fol[j],
                                 "contacted_date": c_day, "response": status[j],
                                 "response_date": _date([np.floor(resp_time[j])])[0] if not np.isnan(resp_time[j]) else ""})
            acc_idx = np.where(accepted)[0]
            posted = np.zeros(len(acc_idx), bool)
            posted[r.choice(len(acc_idx), n_post, replace=False)] = True
            ins = np.zeros(len(acc_idx), bool)
            ins[r.choice(np.where(posted)[0], n_ins, replace=False)] = True
            tday0, tday1 = _days(p0), _days(p1)
            story_day = r.uniform(tday0, tday1 + 0.99, len(acc_idx))
            stamp = _stamp(story_day)
            f_post = np.round(fol[acc_idx] * np.exp(r.normal(0.005, 0.01, len(acc_idx)))).astype(int)
            views = np.round(f_post * _clip(np.exp(r.normal(np.log(0.20 if tier == "low" else 0.07), 0.35, len(acc_idx))), 0.01, 0.9)).astype(int)
            if s == 1:
                comp_amt = np.where(f_post < (1000 if tier == "low" else 50000), 10 if tier == "low" else 30, 20 if tier == "low" else 60)
            else:
                comp_amt = np.full(len(acc_idx), {2: {"low": 20, "high": 60}, 3: {"low": 250, "high": 850}}[s][tier])
            stems_f = _codes(r, len(acc_idx), used)
            track = [f"{x}{s}" if s < 3 else f"lnk-{x.lower()}" for x in stems_f]
            for j, a in enumerate(acc_idx):
                camp_rows.append({"study": s, "tier": tier, "contact_id": cid[a], "tracking_id": track[j],
                                  "posted_story": int(posted[j]), "story_posted_at": stamp[j] if posted[j] else "",
                                  "followers_at_posting": f_post[j],
                                  "story_views_screenshot": views[j] if ins[j] else np.nan,
                                  "compensation": comp_amt[j], "currency": cur,
                                  "commission_pct": 10 if s == 3 else 0})
            # orders: a handful per cell, more likely for larger accounts within the cell
            pidx = np.where(posted)[0]
            w = f_post[pidx] ** 0.3
            first = r.choice(pidx, min(len(pidx), int(round(order_n[s][tier] * 0.92))), replace=False, p=w / w.sum())
            buyers = np.r_[first, r.choice(first, order_n[s][tier] - len(first))]
            for b in buyers:
                # hours from the story to the order (assumed; Study 1 codes were valid for two days, p. 54)
                lag_h = ((1, 8, 24) if s == 1 else (1, 3, 8, 16, 24, 48))[r.integers(0, 3 if s == 1 else 6)]
                odate = np.floor(min(story_day[b] + lag_h / 24, tday1 + 0.99))  # not after the posting window
                aov_f = 27.0 if s == 3 else (40.0 if tier == "low" else 45.0)
                ord_rows.append({"study": s, "tracking_id": track[b], "order_date": _date([odate])[0],
                                 "units": int(1 + r.poisson(0.5 if s < 3 else 1.6)),
                                 "revenue": round(float(aov_f * np.exp(r.normal(0, 0.3))), 2), "currency": cur})
    field_out = pd.DataFrame(out_rows)
    field_camp = pd.DataFrame(camp_rows)
    field_camp["story_views_screenshot"] = field_camp["story_views_screenshot"].astype("Int64")
    field_ord = pd.DataFrame(ord_rows).sort_values(["study", "order_date", "tracking_id"]).reset_index(drop=True)
    field_ord.insert(0, "order_id", ms.ids("FO", len(field_ord), width=4))

    return {
        "code_registry.csv": reg,
        "influencer_crm.csv": crm,
        "shop_sales_daily.csv": shop,
        "instagram_posts.csv": posts,
        "profile_snapshots.csv": snaps,
        "audience_reports.csv": audience,
        "image_features.csv": image,
        "comment_liwc.csv": comment_liwc,
        "industry_benchmarks.csv": bench,
        "field_outreach.csv": field_out,
        "field_campaign.csv": field_camp,
        "field_orders.csv": field_ord,
    }


_TRUTH: dict = {}  # latent quantities kept for maintainers' calibration checks (not saved)

EUR = "EUR"
YN = "1 = yes, 0 = no"
DATE = "YYYY-MM-DD"
PCT_WORDS = "% of words (median over texts)"

CODEBOOK = {
    "code_registry.csv": {
        "description": "One row per discount code in the firm's code system, exported before any filtering: codes shared "
        "by influencers in 2018-2021, codes created in early 2022, codes that were never posted and internal test codes.",
        "mimics": "Firm's discount-code register (p. 46)",
        "unit": "discount code",
        "key": ["code_id"],
        "columns": {
            "code_id": "Register row ID (synthetic)",
            "code": "Code typed at checkout: five random characters plus the discount in percent; internal codes start with TEST",
            "influencer_id": "Influencer the code was issued to (empty for internal test codes)",
            "code_type": ("Type of code", "influencer / internal test"),
            "created_date": ("Date the code was created in the shop system", DATE),
            "discount_pct": ("Discount the code gives on the order", "percent"),
            "campaign_area": ("Market area the campaign was booked for (empty for internal codes)",
                              "Benelux / DACH / Mediterranean / Nordic / Other"),
            "post_id": "Sponsored feed posting that shared the code (join to instagram_posts); empty if never posted",
        },
    },
    "influencer_crm.csv": {
        "description": "One row per influencer in the firm's influencer-relations system, including influencers whose "
        "codes were never posted or who only joined in 2022.",
        "mimics": "Firm's influencer CRM export",
        "unit": "influencer",
        "key": ["influencer_id"],
        "columns": {
            "influencer_id": "Synthetic influencer ID",
            "home_country": ("Country the influencer lives in", "ISO 3166-1 alpha-2"),
            "onboarding_date": ("Date the influencer was registered", DATE),
            "handled_by": ("Who manages the relationship", "account manager / platform (automated)"),
            "followers_at_onboarding": ("Followers recorded at registration and never updated", "count"),
            "beauty_score_profile": ("Facial-attractiveness score from an image model (Table 2, 'beauty score'). In the paper the authors "
                                     "trained the model themselves; storing the score in the CRM and scoring the profile photo are assumptions",
                                     "score, about 1.2-3.4; higher = more attractive"),
        },
    },
    "shop_sales_daily.csv": {
        "description": "One row per discount code and day with at least one order placed with that code. Covers every "
        "code in the register, including codes outside the study window, unposted codes and internal codes.",
        "mimics": "Online-shop order export aggregated by code and order date (p. 46)",
        "unit": "code-day",
        "key": ["code", "order_date"],
        "columns": {
            "code": "Discount code entered at checkout (join to code_registry.code)",
            "order_date": ("Date the orders were placed", DATE),
            "orders": ("Orders placed with the code that day", "count"),
            "units": ("Items in those orders", "count"),
            "gross_merch_value_eur": ("Value of the items before the code discount", EUR),
            "discount_eur": ("Discount granted through the code", EUR),
            "net_revenue_eur": ("Revenue after the discount (gross minus discount)", EUR),
        },
    },
    "instagram_posts.csv": {
        "description": "One row per Instagram feed posting collected for the influencers: every posting that shared a "
        "code (focal) and the earlier postings scraped back from each focal posting (organic postings and other brands' "
        "paid partnerships).",
        "mimics": "Instagram posting data from a social-media data provider (pp. 46-47; Table 2)",
        "unit": "Instagram feed posting",
        "key": ["post_id"],
        "columns": {
            "post_id": "Posting ID: P... = posting that shared a code, Q... = earlier posting",
            "influencer_id": "Influencer who published the posting",
            "posted_at_local": ("Publication time in the influencer's local time", "YYYY-MM-DD HH:MM"),
            "focal_code_post": ("Posting shared one of the firm's discount codes", YN),
            "paid_partnership_label": ("Posting carries the paid-partnership label (sponsored by any brand)", YN),
            "followers_at_post": ("Followers on the day of the posting", "count"),
            "likes": ("Likes on the posting", "count"),
            "comments": ("Comments written by other users", "count"),
            "replies_by_influencer": ("Replies the influencer wrote under the posting", "count"),
            "caption_chars": ("Length of the caption", "characters"),
            "caption_tone_liwc": ("LIWC tone of the caption", "0-100"),
        },
    },
    "profile_snapshots.csv": {
        "description": "One row per focal posting: the influencer's profile as captured by the data provider on the posting day.",
        "mimics": "Profile snapshot from a social-media data provider (Table 2)",
        "unit": "focal posting",
        "key": ["post_id"],
        "columns": {
            "post_id": "Focal posting the snapshot belongs to",
            "snapshot_date": ("Date of the snapshot", DATE),
            "following": ("Accounts the influencer follows", "count"),
            "media_count": ("Postings on the profile so far", "count"),
            "first_post_date": ("Date of the account's first posting", DATE),
            "n_sponsored_posts": ("Sponsored postings the influencer had published so far", "count"),
            "n_posts_mentioning_brand": ("Earlier postings that mention the focal brand", "count"),
        },
    },
    "audience_reports.csv": {
        "description": "One row per focal posting: follower demographics and activity from the latest audience report "
        "pulled before the posting.",
        "mimics": "Audience-analytics report from an influencer-marketing tool (Table 2)",
        "unit": "focal posting",
        "key": ["post_id"],
        "columns": {
            "post_id": "Focal posting the report belongs to",
            "report_date": ("Date the report was pulled", DATE),
            "follower_mean_age": ("Average age of the followers", "years"),
            "share_female": ("Share of female followers", "0-1"),
            "share_caucasian": ("Share of followers classified as Caucasian", "0-1"),
            "share_home_country": ("Share of followers living in the influencer's home country", "0-1"),
            "fashion_interest_rank": ("Rank of fashion among the followers' interests", "1 = top interest, 10 = lowest"),
            "geo_concentration_gini": ("Geographic concentration of the followers around the influencer",
                                       "Gini, 0 = spread out, 1 = concentrated"),
            "follower_activity_score": ("Score of how active the followers are (liking, commenting, time on platform); in the paper it "
                                        "comes from the Instagram API (Table 2)", "0-1"),
        },
    },
    "image_features.csv": {
        "description": "One row per focal posting: metrics computed from the posted image.",
        "mimics": "Image-analysis output for the sponsored posting (Table 2)",
        "unit": "focal posting",
        "key": ["post_id"],
        "columns": {
            "post_id": "Focal posting the image belongs to",
            "file_size_kb": ("Size of the image file, the paper's proxy for visual complexity", "kilobytes"),
            "visual_balance": ("Symmetry-based balance measure (Euclidean distance)", "index"),
            "colour_clarity": ("How clear (vs. dull) the colours are", "0-1"),
            "sharpness": ("Amount of detail in the image", "index"),
            "n_faces": ("Faces detected in the image", "count"),
        },
    },
    "comment_liwc.csv": {
        "description": "One row per earlier posting and author group: LIWC-22 scores (median over texts) of the translated "
        "follower comments or of the influencer's replies. Postings without any comment or reply have no row.",
        "mimics": "LIWC-22 output on translated comments and replies (pp. 52-53; Table 4)",
        "unit": "earlier posting x author group",
        "key": ["post_id", "author_group"],
        "columns": {
            "post_id": "Earlier posting (Q...) the texts were written under",
            "author_group": ("Who wrote the texts", "followers / influencer"),
            "n_texts": ("Comments or replies analysed", "count"),
            "wc": ("Word count", "words per text (median)"),
            "wps": ("Words per sentence", "median over texts"),
            "tone": ("Emotional tone", "0-100"),
            "authentic": ("Authenticity", "0-100"),
            "ppron": ("Personal pronouns", PCT_WORDS),
            "social": ("Social processes", PCT_WORDS),
            "affect": ("Affect", PCT_WORDS),
            "emo_pos": ("Positive emotion", PCT_WORDS),
            "affiliation": ("Affiliation", PCT_WORDS),
            "netspeak": ("Internet slang and emoticons", PCT_WORDS),
            "prep": ("Prepositions (function word)", PCT_WORDS),
            "article": ("Articles (function word)", PCT_WORDS),
            "auxverb": ("Auxiliary verbs (function word)", PCT_WORDS),
            "adverb": ("Adverbs (function word)", PCT_WORDS),
            "conj": ("Conjunctions (function word)", PCT_WORDS),
            "ipron": ("Impersonal pronouns (function word)", PCT_WORDS),
            "negate": ("Negations (function word)", PCT_WORDS),
        },
    },
    "industry_benchmarks.csv": {
        "description": "One row per follower bracket of an industry benchmark report: typical reach share of a feed "
        "posting and typical fee per 1,000 followers.",
        "mimics": "Industry sources used to infer reach and payment (p. 46; the paper's Web Appendices E-F were not consulted)",
        "unit": "follower bracket",
        "key": ["followers_from"],
        "columns": {
            "followers_from": ("Lower bound of the bracket", "followers"),
            "followers_to": ("Upper bound of the bracket", "followers"),
            "reach_share_feed_post": ("Typical share of followers who see a feed posting", "0-1"),
            "price_per_1000_followers_eur": ("Typical fee for one feed posting per 1,000 followers", EUR),
            "source": "Source label",
        },
    },
    "field_outreach.csv": {
        "description": "One row per influencer invited through an influencer-marketing platform in the three field "
        "studies, with the response.",
        "mimics": "Platform outreach logs, Studies 1-3 (pp. 54-55; Table 5; Appendix D)",
        "unit": "invited influencer",
        "key": ["contact_id"],
        "columns": {
            "study": ("Field study", "1, 2, 3"),
            "tier": ("Follower tier invited", "low = bottom 25%, high = top 25% of the platform's influencers"),
            "contact_id": "Platform contact ID (synthetic)",
            "followers_at_contact": ("Followers when invited", "count"),
            "contacted_date": ("Date of the invitation", DATE),
            "response": ("Response", "accepted / accepted - slots full / declined / no response"),
            "response_date": ("Date of the response (empty if none)", DATE),
        },
    },
    "field_campaign.csv": {
        "description": "One row per influencer who got a campaign slot: tracking ID, whether the story was posted, "
        "followers, story views from the insights screenshot (if one was sent) and the agreed payment.",
        "mimics": "Platform campaign records and insights screenshots (Table 5; Appendix D)",
        "unit": "influencer with a slot",
        "key": ["contact_id"],
        "columns": {
            "study": ("Field study", "1, 2, 3"),
            "tier": ("Follower tier", "low / high"),
            "contact_id": "Platform contact ID (join to field_outreach)",
            "tracking_id": "Tracking code (Studies 1-2) or tracking link (Study 3) given to the influencer",
            "posted_story": ("Influencer posted the campaign story (Study 3: the first of three stories)", YN),
            "story_posted_at": ("Time the (first) story went live; empty if not posted", "YYYY-MM-DD HH:MM"),
            "followers_at_posting": ("Followers on the posting day", "count"),
            "story_views_screenshot": ("Story views from the insights screenshot; empty if no screenshot was sent", "count"),
            "compensation": ("Value of the store voucher given as compensation (amounts follow Appendix D; Table 5 differs)", "units of `currency`"),
            "currency": ("Currency of fee and revenue", "EUR / GBP"),
            "commission_pct": ("Commission on revenue through the link (Study 3)", "percent"),
        },
    },
    "field_orders.csv": {
        "description": "One row per order placed through a field-study tracking code or link.",
        "mimics": "Shop order export for the field-study tracking codes (pp. 54-55)",
        "unit": "order",
        "key": ["order_id"],
        "columns": {
            "order_id": "Order ID (synthetic)",
            "study": ("Field study", "1, 2, 3"),
            "tracking_id": "Tracking code or link used (join to field_campaign)",
            "order_date": ("Date of the order", DATE),
            "units": ("Items in the order", "count"),
            "revenue": ("Order revenue", "units of `currency`"),
            "currency": ("Currency", "EUR / GBP"),
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    for name, df in build(r).items():
        ms.save_csv(df, DATA_DIR, name, decimals=None)
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
