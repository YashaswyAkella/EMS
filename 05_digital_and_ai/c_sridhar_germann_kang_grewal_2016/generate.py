"""
Synthetic raw data for:
    Sridhar, Germann, Kang & Grewal (2016), "Relating Online, Regional, and National
    Advertising to Firm Value," Journal of Marketing, 80(4), 39-55.

What the methodology section describes (paraphrased; page/table references to the paper):
    - Kantar Media Ad$pender: yearly firm-level advertising spending, broken down into
      18 media vehicles, 2001-2012. A researcher queried Ad$pender with each Compustat
      firm name; the two sources were joined on an exact name match (pp. 43-44, fn. 5).
                                                        -> data/adspender_annual.csv
    - Compustat annual: Tobin's q items (eq. 1, p. 44), the controls (total assets, total
      debt, financial leverage) and the sales of all firms in each four-digit SIC code,
      needed for industry competitive intensity (reciprocal Herfindahl) and industry
      munificence (sales trend over the five preceding years) (p. 45). Manufacturing
      firms only (SIC 2000-3999, p. 43).
                                                        -> data/compustat_company.csv
                                                        -> data/compustat_funda_annual.csv
    - Yearly media-audience series used as alternative excluded variables in a
      robustness check (fn. 7, p. 47).                  -> data/media_audience_annual.csv

Nothing here is pre-built: students classify the 18 media into national / regional /
online, scale them by sales, compute Tobin's q, the industry measures and the
leave-one-out industry spending averages themselves.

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

TITLE = "Sridhar, Germann, Kang & Grewal (2016), Relating Online, Regional, and National Advertising to Firm Value"
SEED = 20270503
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants taken from the paper (page / table references)
# --------------------------------------------------------------------------- #
AD_YEARS = np.arange(2001, 2013)   # p. 40 and p. 44: yearly data, 2001-2012
CS_FIRST, CS_LAST = 1996, 2012     # Compustat extract; munificence needs the 5 years before 2001 (p. 45)
FY = np.arange(1996, 2014)         # internal fiscal years; 2013 is only used to build calendar-2012
#                                    spending of firms whose fiscal year does not end in December
N_SAMPLE = 662                     # p. 44: 662 firms (6,970 firm-years) in the final sample
N_SICS = 151                       # Figure 2 (p. 47): each histogram counts 151 four-digit SIC codes
N_SINGLETON_SICS = 5               # assumed: SICs with one sample firm, so no peer average exists;
#                                    reproduces the drop from 6,970 (p. 44) to N = 6,914 (Tables 4-5)
N_SHORT = 36                       # assumed: advertisers with < 3 usable years (removed, p. 44)
N_VARIANT = 18                     # assumed: Ad$pender name differs from Compustat name (lost under
#                                    the exact-name rule of fn. 5)
N_NONMFG = 44                      # assumed: advertisers outside SIC 2000-3999 (removed, p. 43)

# Figure 1, Panel A (p. 46): average spending per firm-year in USD millions, read off the plot.
# Their means are the figures quoted on p. 44 ($22.6M national, $8.0M regional, $1.6M online).
FIG1 = {
    "N": [19.3, 19.8, 21.6, 22.7, 22.7, 23.0, 23.1, 22.0, 21.4, 24.7, 24.7, 26.4],
    "R": [8.7, 9.1, 9.4, 9.6, 9.1, 8.3, 7.4, 7.1, 6.0, 6.8, 7.2, 7.5],
    "O": [0.7, 0.7, 1.0, 1.3, 1.4, 1.9, 1.5, 1.7, 2.0, 2.6, 2.7, 2.6],
}

# The 18 Ad$pender media vehicles (p. 43). The second element is the group the paper assigns
# (p. 44 and Table 2; N = national, R = regional, O = online). It is used only inside this
# generator and is NOT written to the data: classifying the media is part of the exercise.
# Third/fourth elements (assumed): share of advertisers that use the medium, base weight
# within the group. Fifth (assumed): advertiser "style" that raises the medium's share (TV-heavy,
# print-heavy, B2B, Hispanic audiences). The factor pattern of Table 2 beyond the
# national/regional split itself is not reproduced.
MEDIA = [
    ("network_tv", "N", 0.55, 3.0, "tv"),
    ("cable_tv", "N", 0.78, 2.5, "tv"),
    ("spot_tv", "R", 0.70, 3.0, "tv"),
    ("syndicated_tv", "R", 0.35, 1.0, "tv"),
    ("spanish_lang_tv", "N", 0.25, 0.6, "hisp"),
    ("network_radio", "N", 0.35, 0.5, ""),
    ("natl_spot_radio", "N", 0.45, 0.6, ""),
    ("local_radio", "R", 0.55, 1.0, ""),
    ("consumer_mags", "N", 0.80, 2.0, ""),
    ("sunday_mags", "N", 0.30, 0.4, "print"),
    ("b2b_mags", "N", 0.60, 0.8, "b2b"),
    ("local_mags", "R", 0.30, 0.3, "print"),
    ("hispanic_mags", "N", 0.15, 0.2, "hisp"),
    ("natl_newspapers", "N", 0.55, 0.7, "print"),
    ("local_newspapers", "R", 0.75, 2.0, "print"),
    ("hispanic_newspapers", "N", 0.10, 0.1, "hisp"),
    ("outdoor", "R", 0.40, 0.7, ""),
    ("internet", "O", 1.00, 1.0, ""),
]
MEDIA_COLS = [m[0] for m in MEDIA]

# Table 5, Model 1 (p. 50): the structural effects built into Tobin's q. Advertising enters
# as ln(1 + 100 * spend / sales), the scale that reproduces Table 3 (see README section 5).
B_ADV = {"N": 0.28, "R": 1.29, "O": 0.87, "NR": -0.64, "NO": -1.55, "RO": -1.70}
B_TA, B_DEBT = -5.06e-6, 3.61e-6   # Table 5, Model 1 (per USD million)
B_CI, B_MUN = 0.0179 / 10, 0.208   # Table 5, Model 1; CI is the plain 1/HHI here, whose scale is
#                                    larger than Table 3's (assumed rescaling of the coefficient)
# Endogeneity (assumed sizes, directions from Table 5): firms raise regional spending when
# unobserved performance shocks are bad (negative control-function residual); weak positive
# feedback for national and online.
LAMBDA = {"N": 0.15, "R": -3.80, "O": 0.10}
# Year effects in q (assumed; recession dips in 2002 and 2008)
TAU_Q = dict(zip(range(2001, 2013), [-0.10, -0.25, 0.00, 0.05, 0.05, 0.08, 0.10, -0.20, 0.00, 0.08, 0.05, 0.10]))

# Nominal growth common to all industries (assumed), 1997-2013; drives industry sales trends
MACRO = dict(zip(range(1997, 2014), [0.05, 0.03, 0.04, 0.05, -0.05, -0.02, 0.03, 0.06, 0.05, 0.05,
                                      0.04, 0.01, -0.11, 0.07, 0.05, 0.01, 0.02]))

# Latent log-intensity structure of advertising (all assumed). Tuned so that the variables built
# from the raw files resemble Table 3 (means, SDs, correlations) and the industry-average
# regressions resemble Table 4 (strong, positive first stage).
LAT = {
    "sd_ind": {"N": 0.90, "R": 0.65, "O": 0.95},   # SIC-level means
    "corr_ind": [[1, 0.5, 0.6], [0.5, 1, 0.35], [0.6, 0.35, 1]],
    "sd_firm": {"N": 0.95, "R": 0.60, "O": 1.20},  # firm deviations
    "corr_firm": [[1, 0.65, 0.70], [0.65, 1, 0.50], [0.70, 0.50, 1]],
    "sd_h": {"N": 0.72, "R": 0.75, "O": 0.90},     # industry-year shocks
    "rho_h": 0.6,
    "corr_h": [[1, 0.3, 0.3], [0.3, 1, 0.3], [0.3, 0.3, 1]],
    "sd_e": {"N": 0.20, "R": 0.20, "O": 0.18},     # firm-year shocks (endogenous part)
}

# Upper bound on one firm's yearly spending per media group, USD millions (assumed; keeps the
# largest synthetic advertisers within the range of the biggest real US advertisers)
CAP = {"N": 3000.0, "R": 1000.0, "O": 400.0}

# Real four-digit manufacturing SIC categories (synthetic firms are placed in them)
CORE_SICS = [2011, 2033, 2040, 2060, 2080, 2086, 2111, 2300, 2711, 2721, 2834, 2836, 2840, 2842,
             2844, 2911, 3021, 3571, 3577, 3630, 3651, 3663, 3674, 3711, 3714, 3841, 3845, 3861,
             3942, 3949]
OTHER_SICS = [2013, 2015, 2020, 2024, 2030, 2050, 2052, 2070, 2082, 2090, 2092, 2200, 2211, 2250,
              2253, 2273, 2320, 2330, 2340, 2390, 2421, 2430, 2451, 2510, 2511, 2520, 2531, 2540,
              2590, 2611, 2621, 2631, 2650, 2670, 2673, 2731, 2741, 2750, 2761, 2771, 2780, 2810,
              2820, 2821, 2833, 2835, 2851, 2860, 2870, 2890, 2891, 2950, 2990, 3011, 3050, 3060,
              3080, 3081, 3086, 3089, 3140, 3211, 3220, 3221, 3241, 3250, 3260, 3270, 3272, 3290,
              3310, 3312, 3317, 3330, 3334, 3341, 3350, 3357, 3390, 3411, 3420, 3430, 3433, 3440,
              3442, 3443, 3448, 3451, 3452, 3460, 3470, 3480, 3490, 3510, 3523, 3524, 3530, 3531,
              3532, 3533, 3537, 3540, 3550, 3555, 3559, 3560, 3561, 3562, 3564, 3567, 3569, 3570,
              3572, 3575, 3576, 3578, 3579, 3580, 3585, 3589, 3600, 3612, 3613, 3620, 3621, 3634,
              3640, 3652, 3661, 3669, 3672, 3677, 3678, 3679, 3690, 3695, 3713, 3715, 3716, 3720,
              3721, 3724, 3728, 3730, 3743, 3751, 3760, 3790, 3812, 3821, 3822, 3823, 3824, 3825,
              3826, 3827, 3829, 3842, 3843, 3844, 3851, 3873, 3910, 3911, 3944, 3950, 3960, 3990]
NONMFG_SICS = [1311, 1531, 4512, 4812, 4813, 4841, 4911, 5311, 5331, 5411, 5812, 5912, 5940,
               5990, 6021, 6311, 7011, 7370, 7372, 7812, 8062]
CONSUMER_HIGH = {2033, 2040, 2050, 2052, 2060, 2070, 2080, 2082, 2086, 2090, 2092, 2111, 2300,
                 2320, 2330, 2340, 2510, 2511, 2834, 2840, 2842, 2844, 3021, 3140, 3630, 3634,
                 3651, 3711, 3851, 3861, 3873, 3911, 3942, 3944, 3949}
CONSUMER_MID = {2011, 2013, 2015, 2020, 2024, 2030, 2200, 2211, 2250, 2253, 2273, 2670, 2673,
                2711, 2721, 2731, 2741, 2836, 2911, 3089, 3571, 3577, 3663, 3714, 3716, 3751,
                3841, 3842, 3843, 3845}
TECH = {2835, 2836, 3571, 3572, 3575, 3576, 3577, 3578, 3661, 3663, 3669, 3672, 3674, 3679,
        3695, 3812, 3823, 3825, 3826, 3829, 3841, 3845}
SUFFIXES = np.array(["INC", "CORP", "CO", "HOLDINGS INC", "INDUSTRIES INC", "GROUP INC", "LTD",
                     "INTERNATIONAL INC", "BRANDS INC", "TECHNOLOGIES INC"])
VARIANT = {"INC": "Incorporated", "CORP": "Corporation", "CO": "Company", "HOLDINGS INC": "Holdings",
           "INDUSTRIES INC": "Industries", "GROUP INC": "Group", "LTD": "Limited",
           "INTERNATIONAL INC": "Intl Inc", "BRANDS INC": "Brands", "TECHNOLOGIES INC": "Technologies"}


def consumer_score(sic: int) -> float:
    """Assumed consumer orientation of an industry (drives national and regional intensity)."""
    if sic in CONSUMER_HIGH:
        return 1.0
    if sic in CONSUMER_MID:
        return 0.4
    return -0.5


def title_case(name: str) -> str:
    """'FIRM 0042 HOLDINGS INC' -> 'Firm 0042 Holdings Inc' (Ad$pender spelling)."""
    return " ".join(w if w.isdigit() else w.capitalize() for w in name.split())


# --------------------------------------------------------------------------- #
# 2. Firms and industries
# --------------------------------------------------------------------------- #
def make_firms(r: np.random.Generator) -> tuple[pd.DataFrame, pd.DataFrame]:
    # 151 manufacturing SICs: the 30 big-advertiser SICs plus 121 others
    others = np.array(sorted(r.choice(OTHER_SICS, N_SICS - len(CORE_SICS), replace=False)))
    sics = np.sort(np.concatenate([CORE_SICS, others]))
    is_core = np.isin(sics, CORE_SICS)
    weight = r.lognormal(0.0, 1.0, N_SICS) * np.where(is_core, 4.0, 1.0)
    single = r.choice(np.where(~is_core)[0], N_SINGLETON_SICS, replace=False)
    n_samp = np.full(N_SICS, 2)
    n_samp[single] = 1
    p = weight.copy()
    p[single] = 0.0
    n_samp += r.multinomial(N_SAMPLE - n_samp.sum(), p / p.sum())

    ind = pd.DataFrame({"sic": sics, "n_sample": n_samp, "core": is_core})
    ind["cons"] = [consumer_score(s) for s in sics]
    ind["tech"] = np.isin(sics, list(TECH)).astype(float)
    # Compustat universe in each SIC: sample firms plus non-advertisers (assumed sizes)
    ind["n_other"] = np.round(1.6 * n_samp + 3 + r.poisson(2.0, N_SICS)).astype(int)
    ind["size_mu"] = 7.40 + 0.35 * ind["cons"] + r.normal(0, 1.25, N_SICS)
    ind["drift"] = r.normal(-0.016, 0.055, N_SICS)
    # year in which online advertising becomes common in the industry (assumed; earlier in tech)
    ind["adopt"] = r.integers(1999, 2010, N_SICS) - 2 * ind["tech"].to_numpy().astype(int)

    rows = []
    # sample firms
    for j, row in ind.iterrows():
        rows += [{"role": "sample", "sic": row.sic, "sic_idx": j}] * int(row.n_sample)
    # filtered-out advertisers: placed in SICs that already have >= 2 sample firms
    multi = np.where(n_samp >= 2)[0]
    pm = n_samp[multi] / n_samp[multi].sum()
    for role, n in [("short", N_SHORT), ("variant", N_VARIANT)]:
        for j in r.choice(multi, n, p=pm):
            rows.append({"role": role, "sic": int(sics[j]), "sic_idx": int(j)})
    for s in r.choice(NONMFG_SICS, N_NONMFG):
        rows.append({"role": "nonmfg", "sic": int(s), "sic_idx": -1})
    # non-advertising Compustat firms in the same SICs (needed for HHI and munificence)
    for j, row in ind.iterrows():
        rows += [{"role": "universe", "sic": row.sic, "sic_idx": j}] * int(row.n_other)
    firms = pd.DataFrame(rows)
    firms["anchor"] = (firms["role"] == "universe") & ~firms.duplicated(["role", "sic_idx"])
    firms = firms.iloc[r.permutation(len(firms))].reset_index(drop=True)  # gvkey order says nothing
    n = len(firms)
    firms["gvkey"] = ms.gvkeys(n)
    labels = r.permutation(np.arange(1, n + 1))
    firms["conm"] = [f"FIRM {k:04d} {s}" for k, s in zip(labels, r.choice(SUFFIXES, n))]
    return firms, ind


def make_spans(firms: pd.DataFrame, ind: pd.DataFrame, r: np.random.Generator) -> pd.DataFrame:
    """Years each firm is in Ad$pender (ad_start..ad_end) and in Compustat (cs_start..cs_end)."""
    n = len(firms)
    role = firms["role"].to_numpy()
    adv = role != "universe"
    ad_start = np.where(r.random(n) < 0.71, 2001, r.integers(2002, 2011, n))
    ad_end = np.where(r.random(n) < 0.80, 2012, ad_start + 2 + r.integers(0, 10, n))
    ad_end = np.minimum(ad_end, 2012)
    # sample firms in SICs with two or three sample firms keep the full span, so a peer exists
    # in every year (the drop from 6,970 to 6,914 then comes from the one-firm SICs)
    few = firms["sic_idx"].map(ind["n_sample"]).fillna(0).to_numpy()
    full = (role == "sample") & (few >= 2) & (few <= 3)
    ad_start[full], ad_end[full] = 2001, 2012
    short = role == "short"
    ad_start[short] = r.integers(2001, 2012, short.sum())
    ad_end[short] = np.minimum(ad_start[short] + r.integers(0, 2, short.sum()), 2012)

    cs_start = np.where(ad_start == 2001,
                        np.where(r.random(n) < 0.85, CS_FIRST, r.integers(1997, 2002, n)),
                        np.where(r.random(n) < 0.5, ad_start, CS_FIRST))
    cs_end = np.where(ad_end == 2012, 2012, np.where(r.random(n) < 0.7, ad_end, 2012))
    # non-advertisers: entry and exit spread over the window
    uni = ~adv
    cs_start[uni] = np.where(r.random(uni.sum()) < 0.65, CS_FIRST, r.integers(1997, 2011, uni.sum()))
    cs_end[uni] = np.where(r.random(uni.sum()) < 0.65, CS_LAST,
                           np.minimum(cs_start[uni] + 2 + r.integers(0, 12, uni.sum()), CS_LAST))
    anchor = firms["anchor"].to_numpy()  # one non-advertiser per SIC covers 1996-2012
    cs_start[anchor], cs_end[anchor] = CS_FIRST, CS_LAST
    ad_start[uni], ad_end[uni] = 0, -1
    out = firms.copy()
    out["ad_start"], out["ad_end"] = ad_start, ad_end
    out["cs_start"], out["cs_end"] = cs_start, cs_end
    # fiscal year-end month (assumed shares): Dec 72%, Sep 9%, Jun 11%, Mar 8%
    out["fyr"] = r.choice([12, 9, 6, 3], n, p=[0.72, 0.09, 0.11, 0.08])
    return out


# --------------------------------------------------------------------------- #
# 3. Size, accounting items and industry measures
# --------------------------------------------------------------------------- #
def make_size(firms: pd.DataFrame, ind: pd.DataFrame, r: np.random.Generator):
    n, T = len(firms), len(FY)
    sic_idx = firms["sic_idx"].to_numpy()
    in_mfg = sic_idx >= 0
    # industry growth paths (log level, 0 in 2006)
    n_ind = len(ind)
    growth = np.zeros((n_ind + 1, T))  # last row = non-manufacturing firms
    shocks = r.normal(0, 0.06, (n_ind + 1, T))
    drift = np.append(ind["drift"].to_numpy(), 0.0)
    for t in range(1, T):
        growth[:, t] = growth[:, t - 1] + drift + MACRO[int(FY[t])] + shocks[:, t]
    growth -= growth[:, [list(FY).index(2006)]]
    gpath = growth[np.where(in_mfg, sic_idx, n_ind)]

    role = firms["role"].to_numpy()
    size_mu = np.where(in_mfg, ind["size_mu"].reindex(sic_idx).to_numpy(), 7.6)
    w = r.normal(0, 1.15, n)
    base = size_mu + w
    base = np.where(role == "universe", size_mu - 1.3 + r.normal(0, 1.15, n), base)
    dev = ms.ar1(n, T, phi=0.85, sigma=0.07, rng_=r)
    log_ta = np.minimum(base[:, None] + gpath + dev, np.log(450_000.0))
    turnover = np.exp(np.log(0.85) + r.normal(0, 0.30, n))
    log_sale = log_ta + np.log(turnover)[:, None] + r.normal(0, 0.05, (n, T))
    return np.exp(log_ta), np.exp(log_sale), base


def industry_measures(firms: pd.DataFrame, sale: np.ndarray, ind: pd.DataFrame):
    """Reciprocal HHI and munificence by SIC and fiscal year, from the Compustat universe."""
    cover = (FY[None, :] >= firms["cs_start"].to_numpy()[:, None]) & (FY[None, :] <= firms["cs_end"].to_numpy()[:, None])
    sic_idx = firms["sic_idx"].to_numpy()
    n_ind, T = len(ind), len(FY)
    tot = np.zeros((n_ind, T))
    sq = np.zeros((n_ind, T))
    s = np.where(cover, sale, 0.0)
    for j in range(n_ind):
        m = sic_idx == j
        tot[j] = s[m].sum(0)
        sq[j] = (s[m] ** 2).sum(0)
    ci = np.where(sq > 0, tot**2 / np.where(sq > 0, sq, 1.0), np.nan)
    mun = np.full((n_ind, T), np.nan)
    x = np.arange(5.0) - 2.0
    for t in range(5, T):
        win = tot[:, t - 5:t]
        slope = (win * x).sum(1) / (x**2).sum()
        mun[:, t] = slope / win.mean(1)
    return ci, mun


# --------------------------------------------------------------------------- #
# 4. Advertising (fiscal-year intensities -> dollars -> calendar-year media)
# --------------------------------------------------------------------------- #
def make_advertising(firms, ind, sale, base_size, r):
    n, T = len(firms), len(FY)
    sic_idx = firms["sic_idx"].to_numpy()
    in_mfg = sic_idx >= 0
    role = firms["role"].to_numpy()
    adv = role != "universe"
    cons = np.where(in_mfg, ind["cons"].reindex(sic_idx).to_numpy(), 0.3)
    tech = np.where(in_mfg, ind["tech"].reindex(sic_idx).to_numpy(), 0.5)
    n_uni = (ind["n_sample"] + ind["n_other"]).to_numpy()
    z_comp = (np.log(n_uni) - np.log(n_uni).mean()) / np.log(n_uni).std()
    zc = np.where(in_mfg, z_comp[np.clip(sic_idx, 0, None)], 0.0)
    zsize = (base_size - base_size[adv].mean()) / base_size[adv].std()

    # industry means and firm deviations of the latent log intensity (assumed)
    idx = np.where(in_mfg, sic_idx, len(ind))
    mi = ms.corr_normal(len(ind) + 1, LAT["corr_ind"], r, sds=[LAT["sd_ind"][g] for g in "NRO"])
    m_ind = {g: mi[:, k] for k, g in enumerate("NRO")}
    f = ms.corr_normal(n, LAT["corr_firm"], r, sds=[LAT["sd_firm"][g] for g in "NRO"])
    firm_eff = {
        "N": 1.00 * cons + 0.00 * zc + 0.15 * zsize + m_ind["N"][idx] + f[:, 0],
        "R": 0.10 * cons + 0.15 * zsize + m_ind["R"][idx] + f[:, 1],
        "O": 0.40 * cons + 0.60 * tech + 0.05 * zsize + m_ind["O"][idx] + f[:, 2],
    }
    # industry-year shocks (AR(1) within SIC): the common component that the industry-average
    # excluded variable picks up (Table 4)
    n_ind = len(ind) + 1
    rho = LAT["rho_h"]
    hz = r.multivariate_normal(np.zeros(3), LAT["corr_h"], size=(n_ind, T))
    h = np.zeros((n_ind, T, 3))
    h[:, 0] = hz[:, 0] / np.sqrt(1 - rho**2)
    for t in range(1, T):
        h[:, t] = rho * h[:, t - 1] + hz[:, t]
    h *= np.array([LAT["sd_h"][g] for g in "NRO"]) * np.sqrt(1 - rho**2)
    # idiosyncratic firm-year shocks: the part of spending that is endogenous to q
    ez = r.normal(size=(n, T, 3))
    e = np.zeros((n, T, 3))
    e[:, 0] = ez[:, 0]
    for t in range(1, T):
        e[:, t] = 0.3 * e[:, t - 1] + np.sqrt(1 - 0.3**2) * ez[:, t]
    e *= np.array([LAT["sd_e"][g] for g in "NRO"])

    # participation: who advertises in each group; online adoption clusters by industry
    part = {}
    users_n = r.random(n) < 0.95
    users_r = r.random(n) < 0.84
    part["N"] = users_n[:, None] & (r.random((n, T)) < 0.995)
    part["R"] = users_r[:, None] & (r.random((n, T)) < 0.995)
    ind_adopt = np.append(ind["adopt"].to_numpy(), 2003)
    adopt = ind_adopt[idx] + np.round(r.normal(0, 1.0, n)).astype(int)
    part["O"] = (FY[None, :] >= adopt[:, None]) & (r.random((n, T)) < 0.995)

    # year intercepts chosen so that mean fiscal-year dollars per sample firm-year follow Figure 1
    ad_cols = np.searchsorted(FY, AD_YEARS)
    in_sample = (role == "sample")[:, None] & (FY[None, :] >= firms["ad_start"].to_numpy()[:, None]) & (
        FY[None, :] <= firms["ad_end"].to_numpy()[:, None])
    Y, Yfree, D = {}, {}, {}
    for k, g in enumerate(["N", "R", "O"]):
        lat = firm_eff[g][:, None] + h[idx, :, k] + e[:, :, k]
        z = np.where(part[g], np.exp(lat), 0.0)
        z_free = np.where(part[g], np.exp(lat - e[:, :, k]), 0.0)  # without the endogenous shock
        c = np.zeros(T)
        for _ in range(4):  # a few passes because the cap (below) binds for the largest spenders
            zc_ = soft_cap(z * np.exp(c)[None, :], sale, CAP[g])
            for t, col in enumerate(ad_cols):
                m = in_sample[:, col]
                c[col] += np.log(FIG1[g][t] / (zc_[m, col] * sale[m, col] / 100.0).mean())
            c[: ad_cols[0]] = c[ad_cols[0]]  # years outside 2001-2012 (internal only)
            c[ad_cols[-1] + 1:] = c[ad_cols[-1]]
        zc_ = soft_cap(z * np.exp(c)[None, :], sale, CAP[g])
        Y[g] = np.log1p(zc_)
        Yfree[g] = np.log1p(soft_cap(z_free * np.exp(c)[None, :], sale, CAP[g]))
        D[g] = zc_ * sale / 100.0  # USD millions, fiscal year
    styles = {
        "tv": r.normal(0, 1, n),
        "print": r.normal(0, 1, n),
        "b2b": r.normal(0, 1, n) + 1.2 * (cons < 0),
        "hisp": r.normal(0, 1, n),
    }
    return Y, Yfree, D, styles, f


def soft_cap(z: np.ndarray, sale: np.ndarray, cap: float) -> np.ndarray:
    """Keep spending (z * sale / 100, USD millions) below ``cap`` smoothly; returns z."""
    dollars = z * sale / 100.0
    return 100.0 * cap * np.tanh(dollars / cap) / sale


def calendarise(D: np.ndarray, fyr: np.ndarray) -> np.ndarray:
    """Fiscal-year dollars -> calendar-year dollars (Ad$pender reports calendar years)."""
    C = D.copy()
    nxt = np.concatenate([D[:, 1:], D[:, -1:]], axis=1)
    prv = np.concatenate([D[:, :1], D[:, :-1]], axis=1)
    m9, m6, m3 = fyr == 9, fyr == 6, fyr == 3
    C[m9] = 0.75 * D[m9] + 0.25 * nxt[m9]
    C[m6] = 0.50 * D[m6] + 0.50 * nxt[m6]
    C[m3] = 0.25 * prv[m3] + 0.75 * D[m3]
    return C


# --------------------------------------------------------------------------- #
# 5. Assemble the raw files
# --------------------------------------------------------------------------- #
def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    firms, ind = make_firms(r)
    firms = make_spans(firms, ind, r)
    n, T = len(firms), len(FY)
    ta, sale, base_size = make_size(firms, ind, r)
    ci, mun = industry_measures(firms, sale, ind)
    Y, Yfree, D, styles, f_adv = make_advertising(firms, ind, sale, base_size, r)

    role = firms["role"].to_numpy()
    sic_idx = firms["sic_idx"].to_numpy()
    in_mfg = sic_idx >= 0
    adv = role != "universe"
    fyr = firms["fyr"].to_numpy()

    # ---- balance-sheet items (ratios assumed; debt rises with size so that the SD of debt
    #      and its correlation with assets resemble Table 3)
    log_ta = np.log(ta)
    debt_base = r.beta(2.0, 8.0, n) + 0.22 * ms.logistic(2.0 * (log_ta.mean(1) - 10.8))
    debt_ratio = np.clip(debt_base[:, None] + r.normal(0, 0.03, (n, T)), 0.0, 0.85)
    st_share = r.beta(2.0, 6.0, n)
    debt = ta * debt_ratio
    dlc = debt * st_share[:, None]
    dltt = debt - dlc
    has_ps = r.random(n) < 0.15
    pstk = np.where(has_ps[:, None], ta * r.uniform(0.004, 0.03, n)[:, None], 0.0)
    other_liab = np.clip(r.normal(0.27, 0.07, n)[:, None] + r.normal(0, 0.02, (n, T)), 0.08, 0.6)
    lt = np.minimum(ta * np.clip(debt_ratio + other_liab, 0.1, 0.92), 0.96 * ta - pstk)  # equity >= 4% of assets
    # about 2% of firm-years with book equity close to zero (half of them negative), which
    # produces the extreme leverage values behind the large SD in Table 3 (assumed mechanism)
    near0 = r.random((n, T)) < 0.02
    eq_small = (np.where(r.random((n, T)) < 0.5, -1, 1) * np.maximum(debt, 0.05 * ta)
                / r.uniform(8.0, 110.0, (n, T)))
    lt = np.where(near0, ta - pstk - eq_small, lt)
    ceq = ta - lt - pstk
    ca_ratio = np.clip(r.normal(0.44, 0.10, n), 0.15, 0.8)
    act = ta * np.clip(ca_ratio[:, None] + r.normal(0, 0.02, (n, T)), 0.1, 0.85)
    lct = ta * np.clip(r.normal(0.22, 0.06, n)[:, None] + r.normal(0, 0.015, (n, T)), 0.05, 0.6)
    invt = act * np.clip(r.normal(0.32, 0.10, n)[:, None] + r.normal(0, 0.02, (n, T)), 0.02, 0.8)

    # ---- Tobin's q (structural equation, fiscal years)
    # firm level of q (assumed): slightly higher for firms with high national/online propensity
    # and in faster-growing industries (Table 3 correlations); not correlated with regional
    drift_dev = np.where(in_mfg, ind["drift"].reindex(sic_idx).to_numpy() - ind["drift"].mean(), 0.0)
    alpha = (0.25 + ms.lognormal_mean_sd(1.13, 0.80, n, r) + 0.02 * f_adv[:, 0] / f_adv[:, 0].std()
             + 0.20 * f_adv[:, 2] / f_adv[:, 2].std() + 2.0 * drift_dev)
    v = ms.ar1(n, T, phi=0.5, sigma=0.21, rng_=r)
    tau = np.array([TAU_Q.get(int(y), 0.0) for y in FY])
    ci_f = np.where(in_mfg[:, None], np.nan_to_num(ci[np.clip(sic_idx, 0, None)]), 0.0)
    mun_f = np.where(in_mfg[:, None], np.nan_to_num(mun[np.clip(sic_idx, 0, None)]), 0.0)
    N, R, O = Y["N"], Y["R"], Y["O"]
    adv_part = (B_ADV["N"] * N + B_ADV["R"] * R + B_ADV["O"] * O + B_ADV["NR"] * N * R
                + B_ADV["NO"] * N * O + B_ADV["RO"] * R * O)
    endo = sum(LAMBDA[g] * (Y[g] - Yfree[g]) for g in ["N", "R", "O"])
    window = (FY >= 2001) & (FY <= 2012)
    q = alpha[:, None] + tau[None, :] + B_TA * ta + B_DEBT * debt + B_CI * ci_f + B_MUN * mun_f + v
    q = q + np.where(adv[:, None] & window[None, :], adv_part + endo, 0.0)
    debt_cp = lct - act + invt + dltt          # Chung & Pruitt (1994) debt term
    mve = np.maximum(np.maximum(q, 0.15) * ta - pstk - debt_cp, 0.02 * ta)
    csho = np.exp(r.normal(np.log(ta.mean(1) / 25.0), 0.6, n))[:, None] * np.exp(
        np.cumsum(r.normal(0.005, 0.03, (n, T)), axis=1))
    prcc = mve / csho

    # ---- Compustat files
    cover = (FY[None, :] >= firms["cs_start"].to_numpy()[:, None]) & (FY[None, :] <= firms["cs_end"].to_numpy()[:, None])
    ii, tt = np.nonzero(cover)
    fy = FY[tt]
    fm = fyr[ii]
    dd_year = np.where(fm <= 5, fy + 1, fy)
    month_end = {12: "12-31", 9: "09-30", 6: "06-30", 3: "03-31"}
    funda = pd.DataFrame({
        "gvkey": firms["gvkey"].to_numpy()[ii],
        "datadate": [f"{y}-{month_end[m]}" for y, m in zip(dd_year, fm)],
        "fyear": fy,
        "fyr": fm,
        "at": ta[ii, tt],
        "sale": sale[ii, tt],
        "lt": lt[ii, tt],
        "ceq": ceq[ii, tt],
        "dltt": dltt[ii, tt],
        "dlc": dlc[ii, tt],
        "act": act[ii, tt],
        "lct": lct[ii, tt],
        "invt": invt[ii, tt],
        "pstkl": pstk[ii, tt],
        "csho": csho[ii, tt],
        "prcc_f": prcc[ii, tt],
    })
    # missing items (assumed rates): preferred stock and short-term debt often blank in raw
    # Compustat; a few prices and inventories missing; firms with short spans are left complete
    span_len = (firms["ad_end"] - firms["ad_start"] + 1).to_numpy()[ii]
    n_peer = firms["sic_idx"].map(ind["n_sample"]).fillna(0).to_numpy()[ii]
    long_adv = adv[ii] & (span_len >= 5) & (n_peer >= 3)  # keep peers intact in small SICs
    k = len(funda)
    funda.loc[r.random(k) < 0.25, "pstkl"] = np.nan
    funda.loc[r.random(k) < 0.02, "dlc"] = np.nan
    funda.loc[(r.random(k) < 0.009) & (long_adv | ~adv[ii]), "prcc_f"] = np.nan
    funda.loc[(r.random(k) < 0.004) & (long_adv | ~adv[ii]), "invt"] = np.nan
    funda = funda.sort_values(["gvkey", "fyear"]).reset_index(drop=True)

    company = firms[["gvkey", "conm", "sic"]].sort_values("gvkey").reset_index(drop=True)

    # ---- Ad$pender: calendar-year spending by media, USD thousands
    C = {g: calendarise(D[g], fyr) for g in ["N", "R", "O"]}
    in_ad = adv[:, None] & (FY[None, :] >= firms["ad_start"].to_numpy()[:, None]) & (
        FY[None, :] <= firms["ad_end"].to_numpy()[:, None]) & np.isin(FY, AD_YEARS)[None, :]
    ai, at_ = np.nonzero(in_ad)
    m_obs = len(ai)
    spend = np.zeros((m_obs, len(MEDIA)))
    style_mult = np.ones((n, len(MEDIA)))
    uses = np.zeros((n, len(MEDIA)), dtype=bool)
    for c, (name, grp, p_use, w, sty) in enumerate(MEDIA):
        uses[:, c] = r.random(n) < p_use
        if sty == "tv":
            style_mult[:, c] = np.exp(0.9 * styles["tv"] - 0.2 * styles["print"])
        elif sty == "print":
            style_mult[:, c] = np.exp(0.9 * styles["print"] - 0.3 * styles["tv"])
        elif sty == "b2b":
            style_mult[:, c] = np.exp(1.0 * styles["b2b"])
        elif sty == "hisp":
            style_mult[:, c] = np.exp(0.8 * styles["hisp"])
        style_mult[:, c] *= w
    for grp in ["N", "R", "O"]:
        cols = [c for c, m in enumerate(MEDIA) if m[1] == grp]
        u = uses[:, cols].copy()
        none = ~u.any(1)
        top = np.argmax(style_mult[:, cols], axis=1)  # firms using none of the group's media
        u[none, top[none]] = True                      # get their highest-weight medium
        wts = np.where(u, style_mult[:, cols], 0.0)[ai] * r.lognormal(0, 0.25, (m_obs, len(cols)))
        shares = wts / wts.sum(1, keepdims=True)
        spend[:, cols] = shares * (C[grp][ai, at_] * 1000.0)[:, None]  # USD thousands
    spend = np.round(spend, 1)
    keep = spend.sum(1) > 0
    ads = pd.DataFrame(spend[keep], columns=MEDIA_COLS)
    ads = ads.where(ads > 0)  # Ad$pender leaves a cell blank when nothing was measured
    names = firms["conm"].to_numpy()[ai[keep]]
    names = np.array([title_case(x) for x in names], dtype=object)
    var_mask = (role[ai[keep]] == "variant")
    for i in np.where(var_mask)[0]:
        nm = firms["conm"].to_numpy()[ai[keep][i]]
        stem, suf = nm[:9], nm[10:]
        names[i] = title_case(stem) + " " + VARIANT[suf]
    ads.insert(0, "year", FY[at_[keep]])
    ads.insert(0, "advertiser", names)
    ads["total_000"] = np.round(spend[keep].sum(1), 1)
    ads = ads.sort_values(["advertiser", "year"]).reset_index(drop=True)

    # ---- Media-audience series (fn. 7): synthetic values, plausible trends (assumed)
    t = np.arange(len(AD_YEARS))
    aud = pd.DataFrame({
        "year": AD_YEARS,
        "natl_newspaper_circ_m": 5.6 - 0.09 * t + r.normal(0, 0.05, len(t)),
        "cable_news_primetime_viewers_m": 2.1 + 0.08 * t + r.normal(0, 0.12, len(t)),
        "radio_weekly_reach_pct": 94.0 - 0.18 * t + r.normal(0, 0.3, len(t)),
        "local_newspaper_readership_pct": 51.0 - 1.5 * t + r.normal(0, 0.8, len(t)),
        "local_tv_news_viewership_pct": 56.0 - 0.8 * t + r.normal(0, 1.0, len(t)),
        "internet_penetration_pct": 58.0 + 2.5 * t + r.normal(0, 0.8, len(t)),
    })
    return {
        "adspender_annual.csv": ads,
        "compustat_company.csv": company,
        "compustat_funda_annual.csv": funda,
        "media_audience_annual.csv": aud,
    }


MEDIA_DESC = {
    "network_tv": "Network television",
    "cable_tv": "Cable television",
    "spot_tv": "Spot (local-market) television",
    "syndicated_tv": "Syndicated television",
    "spanish_lang_tv": "Spanish-language network television",
    "network_radio": "Network radio",
    "natl_spot_radio": "National spot radio",
    "local_radio": "Local radio",
    "consumer_mags": "Consumer (national, business-to-consumer) magazines",
    "sunday_mags": "Sunday magazines (newspaper supplements)",
    "b2b_mags": "Business-to-business magazines",
    "local_mags": "Local magazines",
    "hispanic_mags": "Hispanic magazines",
    "natl_newspapers": "National newspapers",
    "local_newspapers": "Local newspapers",
    "hispanic_newspapers": "Hispanic newspapers",
    "outdoor": "Outdoor (billboards)",
    "internet": "Internet (display and search)",
}

CODEBOOK = {
    "adspender_annual.csv": {
        "description": ("One row per advertiser and calendar year with measured media spending, "
                        "broken down into 18 media vehicles. Rows exist only for years in which "
                        "the advertiser had some measured spending."),
        "mimics": "Kantar Media Ad$pender, annual report by parent company and media type",
        "unit": "advertiser-calendar year",
        "key": ["advertiser", "year"],
        "columns": {
            "advertiser": "Parent-company name as spelled in Ad$pender (the only link to Compustat: match on conm)",
            "year": "Calendar year of the spending",
            **{c: (f"{MEDIA_DESC[c]} spending; blank = nothing measured (zero)", "USD thousands")
               for c in MEDIA_COLS},
            "total_000": ("Total measured media spending across the 18 vehicles", "USD thousands"),
        },
    },
    "compustat_company.csv": {
        "description": ("One row per Compustat firm in the extract: advertisers returned by the "
                        "Ad$pender queries plus all other firms in the same four-digit SIC codes."),
        "mimics": "Compustat company header (names replaced by synthetic labels)",
        "unit": "firm",
        "key": ["gvkey"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key (links to compustat_funda_annual.csv)",
            "conm": "Company name in Compustat style (upper case); match to Ad$pender advertiser",
            "sic": ("Primary four-digit SIC code (header)", "SIC code"),
        },
    },
    "compustat_funda_annual.csv": {
        "description": ("One row per firm and fiscal year with the accounting and market items "
                        "needed for Tobin's q, the controls and the industry sales measures."),
        "mimics": "Compustat North America Fundamentals Annual (industrial format)",
        "unit": "firm-fiscal year",
        "key": ["gvkey", "fyear"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "datadate": ("Fiscal year-end date", "YYYY-MM-DD"),
            "fyear": "Fiscal year (Compustat convention: year-ends in Jan-May belong to the previous fyear)",
            "fyr": ("Fiscal year-end month", "1-12"),
            "at": ("Total assets", "USD millions"),
            "sale": ("Net sales", "USD millions"),
            "lt": ("Total liabilities", "USD millions"),
            "ceq": ("Common (book) equity; can be negative", "USD millions"),
            "dltt": ("Long-term debt", "USD millions"),
            "dlc": ("Debt in current liabilities (blank when not reported)", "USD millions"),
            "act": ("Total current assets", "USD millions"),
            "lct": ("Total current liabilities", "USD millions"),
            "invt": ("Total inventories", "USD millions"),
            "pstkl": ("Preferred stock, liquidating value (blank when not reported)", "USD millions"),
            "csho": ("Common shares outstanding at fiscal year-end", "millions of shares"),
            "prcc_f": ("Closing share price at fiscal year-end", "USD per share"),
        },
    },
    "media_audience_annual.csv": {
        "description": ("One row per year with US media-audience indicators of the kind used as "
                        "alternative excluded variables (synthetic values)."),
        "mimics": "Annual media-usage report (Pew Research Center, State of the News Media), synthetic values",
        "unit": "year",
        "key": ["year"],
        "columns": {
            "year": "Calendar year",
            "natl_newspaper_circ_m": ("Average daily circulation of national newspapers", "millions of copies"),
            "cable_news_primetime_viewers_m": ("Average prime-time cable news audience", "millions of viewers"),
            "radio_weekly_reach_pct": ("Share of adults reached by radio in an average week", "percent"),
            "local_newspaper_readership_pct": ("Share of adults who read a local newspaper on a given day", "percent"),
            "local_tv_news_viewership_pct": ("Share of adults who watch local TV news regularly", "percent"),
            "internet_penetration_pct": ("Share of adults who use the internet", "percent"),
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    files = build(r)
    decimals = {
        "adspender_annual.csv": 1,
        "compustat_company.csv": 0,
        "compustat_funda_annual.csv": 3,
        "media_audience_annual.csv": 2,
    }
    for name, df in files.items():
        ms.save_csv(df, DATA_DIR, name, decimals=decimals[name])
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
