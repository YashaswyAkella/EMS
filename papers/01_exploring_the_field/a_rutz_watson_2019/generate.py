"""
Synthetic raw data for

    Rutz, O. J., & Watson, G. F., IV (2019). Endogeneity and marketing strategy research:
    an overview. Journal of the Academy of Marketing Science, 47(3), 479-498.

The paper is a methods review. Apart from the Web of Science keyword counts behind
its Fig. 1 it analyses no data. This script therefore builds an OPERATIONALISATION
dataset around the paper's running example (a researcher asks whether online
advertising raises sales, p. 482) with a KNOWN data-generating process (DGP), so
that every source of endogeneity in Table 1 and every remedy in Tables 2-3 can be
confronted with the truth:

    wos_query_hits.csv, wos_journal_totals.csv     Fig. 1 (p. 480): the 5x rise
    firms.csv, financials_annual.csv               firm-year panel of online retailers
    competitor_price_index.csv                     the omitted variable z (Eqs. 1.1-1.3, p. 483)
    ad_tracker_quarterly.csv                       ad spend measured with error (Eqs. 3.1-3.3, p. 484)
    markets.csv, keyword_cpc_quarterly.csv,        candidate instruments: ad costs in the own,
    auction_policy_changes.csv                     adjacent and distant market (Eqs. 4.1-4.5, pp. 487-488)
    platform_vendors.csv, vendor_client_history.csv,
    loyalty_announcements.csv                      self-selection into a loyalty programme
                                                   (p. 487; control function p. 488; fn. 13)
    geo_experiment.csv                             a field experiment with competitor response
                                                   (Eqs. 8.1-8.6, pp. 490-492)
    true_parameters.csv, answer_key_firm_year.csv  the truth (do not use in estimation)

Everything is synthetic: firms, markets, vendors, advertisers and WoS records are
invented. Journal names, US census regions, SIC codes and product categories are
real categories only.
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

TITLE = "Rutz & Watson (2019), Endogeneity and Marketing Strategy Research: An Overview"
SEED = 20270177
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants
# --------------------------------------------------------------------------- #
# Stated in the paper (Fig. 1, p. 480): six journals, 1997-2017, keyword search on
# seven endogeneity terms excluding "structural equation model"; mentions rose 5x
# (abstract; p. 479).  Everything else below is ASSUMED (the paper has no data).
WOS_YEARS = np.arange(1997, 2018)
JOURNALS = [  # WoS source title, abbreviation, total articles 1997 -> 2017 (assumed)
    ("MARKETING SCIENCE", "MS", 50, 95),
    ("JOURNAL OF MARKETING RESEARCH", "JMR", 45, 80),
    ("JOURNAL OF MARKETING", "JM", 32, 62),
    ("JOURNAL OF CONSUMER RESEARCH", "JCR", 42, 115),
    ("JOURNAL OF RETAILING", "JR", 22, 38),
    ("JOURNAL OF THE ACADEMY OF MARKETING SCIENCE", "JAMS", 30, 62),
]
SEARCH_TERMS = ["endogeneity", "instrumental variable", "latent instrumental variable",
                "control function", "structural model", "field experiment", "copula"]
EXCLUDE_TERM = "structural equation model"

YEARS = np.arange(2008, 2020)    # fiscal years in the panel
BURN = 6                         # simulated pre-sample years 2002-2007 (not written)
N_FIRMS = 560
VERTICALS = ["Apparel & accessories", "Consumer electronics", "Home & garden",
             "Travel & lodging", "Beauty & personal care", "Sporting goods"]
V_SHARE = [0.22, 0.16, 0.18, 0.14, 0.15, 0.15]
V_SIC = [5651, 5731, 5712, 4724, 5999, 5941]           # vertical-specific SIC (real codes)
V_MARGIN = [0.44, 0.21, 0.36, 0.62, 0.58, 0.37]        # mean gross margin
V_CPC = [0.55, 0.70, 0.80, 1.10, 0.65, 0.60]           # USD per click in 2008
REGIONS = ["Northeast", "Midwest", "South", "West"]    # US census regions (real categories)
N_MARKETS = 24                                         # 6 per region, 3 adjacent pairs per region

# The data-generating process.  Every number here is written to true_parameters.csv.
TRUE = {
    # sales equation: log S = alpha_i + tau_t + beta*log X + gamma*cp + delta*LP + eps
    "beta_ad": 0.10, "gamma_cp": 0.40, "delta_lp": 0.05, "lambda_q": 0.35,
    "size_mean": 5.0, "size_sd": 1.2, "corr_size_q": 0.30,
    # error: eps = d (market x vertical demand, AR1) + e (firm, AR1) + g_i * post2015
    "rho_d": 0.30, "sd_d": 0.04, "rho_e": 0.50, "sd_e": 0.07, "sd_g": 0.06,
    # ad budget: log X = kappa_i + kappa_t + h(xi);  xi = index below;  h convex
    "w_cost": -0.55, "w_cp": 0.25, "w_news": 0.25, "w_news_lag": 0.15, "w_other": 0.74, "rho_other": 0.50,
    "h_slope_low": 0.06, "h_slope_high": 0.42, "h_kink_sharpness": 3.0,
    "sd_cost_std": 0.142, "sd_cp_std": 0.0875, "sd_news_std": 0.10,
    "optimism": 1.30, "sd_logk": 0.25, "theta_q": 0.15, "digital_shift": 0.025,
    # ad costs (log CPC): region + adjacent-pair + market + omega*d + policy change
    "sd_cpc_region": 0.035, "rho_cpc_region": 0.30, "sd_cpc_pair": 0.10, "rho_cpc_pair": 0.50,
    "sd_cpc_market": 0.05, "omega_cpc_demand": 1.00, "policy_effect": 0.07,
    # competitor prices (log index, market x vertical, AR1)
    "rho_cp": 0.60, "sd_cp": 0.07,
    # measurement error in the ad tracker
    "cov_search": 0.85, "cov_display": 0.65, "cov_social": 0.45,
    "me_firm_year": 0.30, "me_channel_year": 0.20, "me_quarter": 0.20,
    # loyalty programme launch decision in 2014 (probit index)
    "pi_const": -0.95, "pi_module": 1.10, "pi_size": 0.30, "pi_pregrowth": 0.25, "pi_quality": 0.30,
    "rho_v_g": 0.60,
    # geo experiment
    "exp_comp_effect": -0.08, "exp_comp_lift": 0.80,
    "exp_resp_control": 0.05, "exp_resp_50": 0.30, "exp_resp_100": 0.50,
}

MONTH_W = np.array([.070, .065, .075, .075, .080, .075, .075, .080, .080, .090, .120, .115])


# --------------------------------------------------------------------------- #
# 2. Helpers
# --------------------------------------------------------------------------- #
def ar1_draws(r, shape, rho, sd):
    """Stationary AR(1) along the last axis."""
    x = np.zeros(shape)
    x[..., 0] = r.normal(0, sd / np.sqrt(1 - rho ** 2), shape[:-1])
    for t in range(1, shape[-1]):
        x[..., t] = rho * x[..., t - 1] + r.normal(0, sd, shape[:-1])
    return x


def h_raw(xi):
    a, b, k = TRUE["h_slope_low"], TRUE["h_slope_high"], TRUE["h_kink_sharpness"]
    return a * xi + (b - a) * np.logaddexp(0.0, k * xi) / k


_Z = np.linspace(-9, 9, 36001)
_PDF = np.exp(-_Z ** 2 / 2) / np.sqrt(2 * np.pi)
H_MEAN = float(np.sum(h_raw(_Z) * _PDF) * (_Z[1] - _Z[0]))


def h(xi):
    """Convex, monotone response of log ad spend to the budget index (mean zero)."""
    return h_raw(xi) - H_MEAN


def qlabel(year, q):
    return f"{int(year)}Q{int(q)}"


# --------------------------------------------------------------------------- #
# 3. Fig. 1: Web of Science query hits and journal totals
# --------------------------------------------------------------------------- #
def wos_files(r):
    T = len(WOS_YEARS)
    frac = (WOS_YEARS - 1997) / 20.0
    # Fig. 1 total per year: 3-year averages rise ~5x (abstract), i.e. 6^(0.9) over 1997-99 -> 2015-17
    n_year = np.round(7.0 * 6.0 ** frac * np.exp(r.normal(0, 0.06, T))).astype(int)
    share0 = np.array([.34, .30, .12, .08, .08, .08])
    share1 = np.array([.27, .24, .18, .10, .10, .11])
    alloc = np.column_stack([r.multinomial(n_year[k], share0 + (share1 - share0) * frac[k]) for k in range(T)])
    records, totals = [], []
    rid = 0

    def new_ut():
        nonlocal rid
        rid += 1
        return f"SYN-WOS-{rid:06d}"

    for j, (src, ab, n0, n1) in enumerate(JOURNALS):
        for k, y in enumerate(WOS_YEARS):
            n_art = int(r.poisson(n0 + (n1 - n0) * frac[k]))
            n_rev = int(r.poisson(1.2 if ab in ("JAMS", "JR", "JM") else 0.3))
            n_oth = int(r.poisson(4 if ab in ("MS", "JMR", "JCR") else 2.5))
            totals.append({"source_title": src, "publication_year": int(y), "n_article": n_art,
                           "n_review": n_rev, "n_other_doc_types": n_oth})
            n_endo = int(alloc[j, k])
            for _ in range(n_endo):  # records that belong in Fig. 1
                dt = r.choice(["Article", "Article", "Article", "Article; Proceedings Paper", "Review"],
                              p=[.32, .32, .31, .03, .02])
                w = np.array([
                    1.0 + 0.10 * (y - 1997),                              # endogeneity
                    1.5,                                                  # instrumental variable
                    0.25 if y >= 2005 else 0.0,                           # LIV
                    0.45 if y >= 2005 else 0.0,                           # control function
                    2.0 if ab in ("MS", "JMR") else 0.6,                  # structural model
                    (2.5 if ab == "JCR" else 1.0 if ab == "JM" else 0.6) * (1.6 if y >= 2008 else 1.0),
                    0.45 if y >= 2012 else (0.15 if y >= 2010 else 0.0),  # copula
                ])
                n_terms = int(r.choice([1, 2, 3], p=[.60, .30, .10]))
                terms = r.choice(len(SEARCH_TERMS), size=min(n_terms, int((w > 0).sum())), replace=False, p=w / w.sum())
                ut = new_ut()
                for t_ in sorted(terms):
                    records.append((SEARCH_TERMS[t_], ut, src, int(y), dt))
            # SEM papers: retrieved by "structural model" and/or endogeneity terms, removed by NOT
            sem_mean = {"JAMS": 6 + 4 * frac[k], "JR": 3 + 2 * frac[k], "JM": 4 + 3 * frac[k],
                        "JMR": 2 + frac[k], "JCR": 1 + frac[k], "MS": 0.3}[ab]
            for _ in range(int(r.poisson(sem_mean))):
                ut = new_ut()
                dt = "Article" if r.random() < .97 else "Review"
                records.append((EXCLUDE_TERM, ut, src, int(y), dt))
                if r.random() < .45:
                    records.append(("structural model", ut, src, int(y), dt))
                if r.random() < (.08 if y >= 2010 else .02):
                    records.append(("endogeneity", ut, src, int(y), dt))
                if r.random() < .03:
                    records.append(("instrumental variable", ut, src, int(y), dt))
            # editorials, corrections, book reviews that mention a search term
            for _ in range(int(r.poisson(0.30))):
                ut = new_ut()
                dt = r.choice(["Editorial Material", "Correction", "Book Review"], p=[.6, .25, .15])
                records.append((SEARCH_TERMS[int(r.choice([0, 1, 4, 5]))], ut, src, int(y), dt))
    hits = pd.DataFrame(records, columns=["query_term", "ut", "source_title", "publication_year", "document_type"])
    # export order: by query, then most recent first (as a WoS export)
    hits = hits.sort_values(["query_term", "publication_year", "ut"], ascending=[True, False, True]).reset_index(drop=True)
    # a journal-year total cannot be smaller than the records of that type in the hits
    totals = pd.DataFrame(totals)
    seen = hits.drop_duplicates("ut")
    for col, types in [("n_review", ["Review"]), ("n_other_doc_types", ["Editorial Material", "Correction", "Book Review"])]:
        n = seen[seen["document_type"].isin(types)].groupby(["source_title", "publication_year"]).size().rename("n").reset_index()
        found = totals[["source_title", "publication_year"]].merge(n, how="left")["n"].fillna(0).astype(int)
        totals[col] = np.maximum(totals[col], found.values)
    return hits, totals


# --------------------------------------------------------------------------- #
# 4. Markets, firms and the latent panel
# --------------------------------------------------------------------------- #
def market_table(r):
    mid = [f"M{m + 1:02d}" for m in range(N_MARKETS)]
    region = np.repeat(np.arange(4), 6)
    pair = np.arange(N_MARKETS) // 2
    adj = np.array([m + 1 if m % 2 == 0 else m - 1 for m in range(N_MARKETS)])
    # distant = a market in the same region but in the next adjacent pair (cyclic)
    dist = np.array([(m // 6) * 6 + ((m % 6) + 2) % 6 for m in range(N_MARKETS)])
    pop = np.round(ms.lognormal_mean_sd(2.2, 1.4, N_MARKETS, r), 2)
    mk = pd.DataFrame({
        "market_id": mid, "census_region": [REGIONS[i] for i in region],
        "adjacent_market_id": [mid[a] for a in adj], "distant_market_id": [mid[d] for d in dist],
        "households_m": pop,
    })
    return mk, region, pair, adj, dist, pop


def latent_panel(r, region, pair, pop):
    """Draw firm traits and all shocks, then simulate log sales and log ad spend."""
    N, TT = N_FIRMS, len(YEARS) + BURN
    yrs_all = np.arange(YEARS[0] - BURN, YEARS[-1] + 1)
    V = len(VERTICALS)

    # firm traits
    mk = r.choice(N_MARKETS, size=N, p=pop / pop.sum())
    vt = r.choice(V, size=N, p=V_SHARE)
    q = r.normal(size=N)
    c = TRUE["corr_size_q"]
    a = TRUE["size_mean"] + TRUE["size_sd"] * (c * q + np.sqrt(1 - c ** 2) * r.normal(size=N))
    a = np.clip(a, 2.8, 8.8)                               # listed firms: 2008 sales of roughly USD 15M-6.5B
    marg = np.clip(np.array(V_MARGIN)[vt] + r.normal(0, 0.04, N), 0.12, 0.85)
    logk = np.log(TRUE["optimism"] * TRUE["beta_ad"] * marg) + r.normal(0, TRUE["sd_logk"], N)
    g = r.normal(0, TRUE["sd_g"], N)

    # shocks
    d = ar1_draws(r, (N_MARKETS, V, TT), TRUE["rho_d"], TRUE["sd_d"])
    cp = ar1_draws(r, (N_MARKETS, V, TT), TRUE["rho_cp"], TRUE["sd_cp"])
    c_reg = ar1_draws(r, (4, V, TT), TRUE["rho_cpc_region"], TRUE["sd_cpc_region"])
    c_pair = ar1_draws(r, (N_MARKETS // 2, V, TT), TRUE["rho_cpc_pair"], TRUE["sd_cpc_pair"])
    c_mkt = r.normal(0, TRUE["sd_cpc_market"], (N_MARKETS, V, TT))
    e = ar1_draws(r, (N, TT), TRUE["rho_e"], TRUE["sd_e"])
    nu = ar1_draws(r, (N, TT), TRUE["rho_other"], np.sqrt(1 - TRUE["rho_other"] ** 2))  # N(0,1) marginal

    # platform policy change (raises CPC): staggered quarter, 2013Q2-2016Q3
    pol_q = r.integers(0, 14, N_MARKETS)                 # quarters after 2013Q1
    pol_year = 2013 + (pol_q + 1) // 4
    pol_qtr = (pol_q + 1) % 4 + 1
    # quarterly policy indicator -> annual exposure (share of quarters after the change)
    expo = np.zeros((N_MARKETS, TT))
    for m in range(N_MARKETS):
        for t, y in enumerate(yrs_all):
            expo[m, t] = np.mean([(y > pol_year[m]) or (y == pol_year[m] and qq >= pol_qtr[m]) for qq in (1, 2, 3, 4)])
    cpc_noreform = c_reg[region] + c_pair[pair] + c_mkt + TRUE["omega_cpc_demand"] * d
    cpc_annual = cpc_noreform + TRUE["policy_effect"] * expo[:, None, :]

    return dict(mk=mk, vt=vt, q=q, a=a, marg=marg, logk=logk, g=g, d=d, cp=cp, c_reg=c_reg,
                c_pair=c_pair, c_mkt=c_mkt, e=e, nu=nu, pol_year=pol_year, pol_qtr=pol_qtr,
                expo=expo, cpc_noreform=cpc_noreform, cpc_annual=cpc_annual, yrs_all=yrs_all)


def simulate(L, D):
    """Sales and ad spend for given loyalty-programme decisions D (0/1 per firm)."""
    N, TT = N_FIRMS, len(L["yrs_all"])
    yrs = L["yrs_all"]
    tau = 0.10 * (yrs - 2008) - 0.08 * (yrs == 2009) - 0.03 * (yrs == 2010)
    kap = tau + TRUE["digital_shift"] * (yrs - 2008)
    post = (yrs >= 2015).astype(float)
    alpha = L["a"] + TRUE["lambda_q"] * L["q"]
    target = L["logk"] + TRUE["theta_q"] * L["q"]          # mean log(ad/sales) the firm aims for
    pan = slice(BURN, TT)
    kappa_i = (target + alpha + tau[pan].mean()) / (1 - TRUE["beta_ad"]) - kap[pan].mean()
    cp_i = L["cp"][L["mk"], L["vt"]]
    d_i = L["d"][L["mk"], L["vt"]]
    cost_i = L["cpc_annual"][L["mk"], L["vt"]]
    LP = D[:, None] * post[None, :]
    eps = d_i + L["e"] + L["g"][:, None] * post[None, :]
    news = TRUE["gamma_cp"] * cp_i + TRUE["delta_lp"] * LP + eps
    news_lag = np.column_stack([np.zeros(N), news[:, :-1]])
    xi = (TRUE["w_cost"] * cost_i / TRUE["sd_cost_std"] + TRUE["w_cp"] * cp_i / TRUE["sd_cp_std"]
          + TRUE["w_news"] * news / TRUE["sd_news_std"] + TRUE["w_news_lag"] * news_lag / TRUE["sd_news_std"]
          + TRUE["w_other"] * L["nu"])
    lX = kappa_i[:, None] + kap[None, :] + h(xi)
    lS = alpha[:, None] + tau[None, :] + TRUE["beta_ad"] * lX + TRUE["gamma_cp"] * cp_i + TRUE["delta_lp"] * LP + eps
    return dict(lS=lS, lX=lX, xi=xi, eps=eps, d_i=d_i, LP=LP, cp_i=cp_i, cost_i=cost_i)


# --------------------------------------------------------------------------- #
# 5. Build all raw files
# --------------------------------------------------------------------------- #
def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    out: dict[str, pd.DataFrame] = {}
    # independent streams so that the three blocks do not share random draws
    r_wos, r_exp, r = [np.random.default_rng(int(s)) for s in r.integers(0, 2 ** 31 - 1, size=3)]
    hits, totals = wos_files(r_wos)
    out["wos_query_hits.csv"] = hits
    out["wos_journal_totals.csv"] = totals

    markets, region, pair, adj, dist, pop = market_table(r)
    out["markets.csv"] = markets
    L = latent_panel(r, region, pair, pop)
    N, V = N_FIRMS, len(VERTICALS)
    yrs_all = L["yrs_all"]
    T0 = BURN                                              # index of fiscal 2008

    # ---- firm header: identities, life span, fiscal year end -------------------
    gv = ms.gvkeys(N)
    fyr = np.where(r.random(N) < 0.22, 1, 12)
    first = np.full(N, 2008)
    late = r.random(N) < 0.12
    first[late] = r.integers(2009, 2012, late.sum())
    last = np.full(N, 2019)
    u = r.random(N)
    early_exit = (u < 0.03) & ~late
    last[early_exit] = r.integers(2012, 2014, early_exit.sum())
    late_exit = (u >= 0.03) & (u < 0.09)
    last[late_exit] = r.integers(2016, 2019, late_exit.sum())
    sic = np.where((r.random(N) < 0.6) & (L["vt"] != 3), 5961, np.array(V_SIC)[L["vt"]])
    firms = pd.DataFrame({
        "gvkey": gv, "conm": [f"E-RETAILER {i + 1:04d} INC" for i in range(N)],
        "vertical": [VERTICALS[v] for v in L["vt"]], "sic": sic,
        "home_market_id": markets["market_id"].values[L["mk"]], "fyr": fyr,
        "first_fyear": first, "last_fyear": last,
    })

    # ---- loyalty programme decision (needs pre-period sales from a no-LP run) ----
    base = simulate(L, np.zeros(N))
    i11, i13 = T0 + 3, T0 + 5
    pre_growth = base["lS"][:, i13] - base["lS"][:, i11]
    pg_std = (pre_growth - pre_growth.mean()) / pre_growth.std()

    tiers = np.array(["enterprise", "enterprise", "mid-market", "mid-market", "mid-market", "SMB", "SMB", "SMB"])
    release = ["2014-02-17", "2016-09-12", "2014-04-07", "2017-03-20", "", "2014-03-03", "2014-05-12", "2018-06-04"]
    has_mod = np.array([rel != "" and rel <= "2014-06-30" for rel in release])
    size_rank = pd.Series(L["a"]).rank(pct=True).values
    p_tier = np.where(size_rank[:, None] < 1 / 3, [.05, .25, .70],
                      np.where(size_rank[:, None] < 2 / 3, [.20, .50, .30], [.60, .35, .05]))
    tier_pick = np.array([r.choice(3, p=p) for p in p_tier])
    tier_members = {0: [0, 1], 1: [2, 3, 4], 2: [5, 6, 7]}
    vendor14 = np.array([r.choice(tier_members[t]) for t in tier_pick])
    module = has_mod[vendor14].astype(float)

    rv = TRUE["rho_v_g"]
    v = rv * L["g"] / TRUE["sd_g"] + np.sqrt(1 - rv ** 2) * r.normal(size=N)
    dstar = (TRUE["pi_const"] + TRUE["pi_module"] * module
             + TRUE["pi_size"] * (L["a"] - TRUE["size_mean"]) / TRUE["size_sd"]
             + TRUE["pi_pregrowth"] * pg_std + TRUE["pi_quality"] * L["q"] + v)
    alive14 = (first <= 2014) & (last >= 2014)
    D = ((dstar > 0) & alive14).astype(float)
    S = simulate(L, D)

    # ---- financials (Compustat-style) ----------------------------------------
    rows = []
    turnover = np.clip(r.normal(1.6, 0.4, N), 0.6, 3.0)
    sales_per_emp = np.clip(r.normal(0.45, 0.12, N), 0.15, 1.0)   # USD M per employee
    for i in range(N):
        for t, y in enumerate(yrs_all):
            if y < first[i] or y > last[i]:
                continue
            sale = float(np.exp(S["lS"][i, t]))
            xad = float(np.exp(S["lX"][i, t]))
            m_it = np.clip(L["marg"][i] + r.normal(0, 0.015), 0.05, 0.9)
            dd = f"{y}-12-31" if fyr[i] == 12 else f"{y + 1}-01-31"
            rows.append({"gvkey": gv[i], "fyear": int(y), "datadate": dd, "fyr": int(fyr[i]),
                         "sale": sale, "cogs": sale * (1 - m_it), "xad": xad,
                         "at": sale / turnover[i] * np.exp(r.normal(0, 0.08)),
                         "emp": sale / sales_per_emp[i] / 1000 * np.exp(r.normal(0, 0.05))})
    fin = pd.DataFrame(rows)
    # advertising is not always reported (missing, not zero); smaller firms report less often
    small = fin["gvkey"].map(dict(zip(gv, size_rank))).values
    miss_xad = r.random(len(fin)) < (0.20 - 0.18 * small)
    fin.loc[miss_xad, "xad"] = np.nan
    fin.loc[r.random(len(fin)) < 0.04, "emp"] = np.nan
    for c_ in ["sale", "cogs", "xad", "at"]:
        fin[c_] = fin[c_].round(3)
    fin["emp"] = fin["emp"].round(3)
    out["firms.csv"] = firms
    out["financials_annual.csv"] = fin

    # ---- competitor price index and keyword CPC (quarterly, market x vertical) --
    qrows_cp, qrows_cpc = [], []
    seas_cpc = np.array([-0.06, -0.04, -0.02, 0.12])
    seas_cp = np.array([0.00, 0.01, 0.00, -0.03])
    rebase = r.random((N_MARKETS, V)) < 0.15
    mids = markets["market_id"].values
    for m in range(N_MARKETS):
        for vv in range(V):
            base_cp = None
            n_prod = int(r.integers(25, 60))
            for t in range(T0, len(yrs_all)):
                y = int(yrs_all[t])
                dev_cp = r.normal(0, 0.015, 4); dev_cp -= dev_cp.mean()
                dev_cpc = r.normal(0, 0.03, 4); dev_cpc -= dev_cpc.mean()
                n_prod += int(r.integers(0, 4))
                for qq in range(4):
                    lcp = 0.015 * (y - 2008 + qq / 4) + L["cp"][m, vv, t] + seas_cp[qq] + dev_cp[qq]
                    if base_cp is None:
                        base_cp = lcp
                    pol = TRUE["policy_effect"] * float((y > L["pol_year"][m]) or (y == L["pol_year"][m] and qq + 1 >= L["pol_qtr"][m]))
                    lcpc = (np.log(V_CPC[vv]) + 0.04 * (y - 2008) + seas_cpc[qq]
                            + L["cpc_noreform"][m, vv, t] + pol + dev_cpc[qq])
                    qrows_cpc.append({"market_id": mids[m], "vertical": VERTICALS[vv], "quarter": qlabel(y, qq + 1),
                                      "avg_cpc_usd": float(np.exp(lcpc))})
                    idx = 100 * np.exp(lcp - base_cp)
                    if rebase[m, vv] and (y, qq) >= (2014, 0):
                        if (y, qq) == (2014, 0):
                            qrows_cp.append({"market_id": mids[m], "vertical": VERTICALS[vv], "quarter": qlabel(y, 1),
                                             "base_period": "2008Q1", "price_index": idx, "n_products_tracked": n_prod})
                            rebase_level = idx
                        qrows_cp.append({"market_id": mids[m], "vertical": VERTICALS[vv], "quarter": qlabel(y, qq + 1),
                                         "base_period": "2014Q1", "price_index": 100 * idx / rebase_level,
                                         "n_products_tracked": n_prod})
                    else:
                        qrows_cp.append({"market_id": mids[m], "vertical": VERTICALS[vv], "quarter": qlabel(y, qq + 1),
                                         "base_period": "2008Q1", "price_index": idx, "n_products_tracked": n_prod})
    cpx = pd.DataFrame(qrows_cp)
    cpx["price_index"] = cpx["price_index"].round(2)
    cpc = pd.DataFrame(qrows_cpc)
    low = r.random(len(cpc)) < 0.015
    cpc["avg_cpc_usd"] = cpc["avg_cpc_usd"].round(3)
    cpc.loc[low, "avg_cpc_usd"] = np.nan
    cpc["volume_flag"] = np.where(low, "insufficient volume", "ok")
    out["competitor_price_index.csv"] = cpx
    out["keyword_cpc_quarterly.csv"] = cpc

    pol = []
    for m in range(N_MARKETS):
        eff_month = 3 * (int(L["pol_qtr"][m]) - 1) + 1
        eff = pd.Timestamp(year=int(L["pol_year"][m]), month=eff_month, day=1)
        ann = eff - pd.Timedelta(days=int(r.integers(30, 75)))
        pol.append({"market_id": mids[m], "announce_date": ann.strftime("%Y-%m-%d"),
                    "effective_date": eff.strftime("%Y-%m-%d"),
                    "change": "minimum bid floor raised for retail search keywords"})
    out["auction_policy_changes.csv"] = pd.DataFrame(pol).sort_values("effective_date", key=lambda s: s.astype(object)).reset_index(drop=True)

    # ---- ad tracker: advertiser x calendar quarter x channel ------------------
    n_adv = np.where(r.random(N) < 0.15, 2, 1)
    sub_share = r.uniform(0.15, 0.40, N)
    tilt = r.dirichlet([8, 4, 3], N)  # firm channel tilt (search, display, social)
    adv_rows = []
    adv_id = 0
    adv_ids = {}
    for i in range(N):
        adv_ids[i] = []
        for k in range(n_adv[i]):
            adv_id += 1
            adv_ids[i].append(f"ADV{adv_id:05d}")
    cov = np.array([TRUE["cov_search"], TRUE["cov_display"], TRUE["cov_social"]])
    chans = ["search", "display", "social"]
    for i in range(N):
        start_y = max(2008, first[i] - 2)
        # monthly true spend on the calendar grid 2007-01 .. 2019-12
        months = {}
        for t in range(T0 - 1, len(yrs_all)):
            fy = int(yrs_all[t])
            X = float(np.exp(S["lX"][i, t]))
            for mo in range(12):
                cal_m = mo + 1 if fyr[i] == 12 else (mo + 2 if mo < 11 else 1)
                cal_y = fy if (fyr[i] == 12 or mo < 11) else fy + 1
                months[(cal_y, cal_m)] = X * MONTH_W[cal_m - 1] / MONTH_W.sum()
        for y in range(start_y, last[i] + 1):
            soc = 0.04 + 0.025 * (y - 2008)
            disp = 0.28 - 0.01 * (y - 2008)
            sh = np.array([1 - soc - disp, disp, soc]) * tilt[i] / (np.array([8, 4, 3]) / 15)
            sh = sh / sh.sum()
            eta_y = r.normal(0, TRUE["me_firm_year"])
            eta_c = r.normal(0, TRUE["me_channel_year"], 3)
            for qq in range(4):
                spend_q = sum(months.get((y, 3 * qq + mm + 1), 0.0) for mm in range(3))
                for c_ in range(3):
                    if c_ == 2 and y < 2010:
                        continue  # social not tracked before 2010
                    for k, aid in enumerate(adv_ids[i]):
                        bshare = 1.0 if n_adv[i] == 1 else (1 - sub_share[i] if k == 0 else sub_share[i])
                        est = (spend_q * sh[c_] * bshare * cov[c_]
                               * np.exp(eta_y + eta_c[c_] + r.normal(0, TRUE["me_quarter"])))
                        adv_rows.append((aid, gv[i], qlabel(y, qq + 1), chans[c_], round(est * 1000, 1)))
    trk = pd.DataFrame(adv_rows, columns=["advertiser_id", "parent_gvkey", "quarter", "channel", "est_spend_usd_k"])
    out["ad_tracker_quarterly.csv"] = trk

    # ---- vendors, client history, loyalty announcements ----------------------
    out["platform_vendors.csv"] = pd.DataFrame({
        "vendor_id": [f"V{k + 1:02d}" for k in range(8)], "vendor_tier": tiers,
        "loyalty_module_release_date": release,
    })
    vh = []
    for i in range(N):
        s0 = int(min(first[i], 2008) - r.integers(0, 7))
        if r.random() < 0.10 and last[i] >= 2016:
            sw = int(r.integers(2015, 2018))
            choices = [k for k in range(8) if k != vendor14[i]]
            new_v = int(r.choice(choices))
            vh.append({"gvkey": gv[i], "vendor_id": f"V{vendor14[i] + 1:02d}", "start_year": s0, "end_year": sw})
            vh.append({"gvkey": gv[i], "vendor_id": f"V{new_v + 1:02d}", "start_year": sw + 1, "end_year": np.nan})
        else:
            vh.append({"gvkey": gv[i], "vendor_id": f"V{vendor14[i] + 1:02d}", "start_year": s0,
                       "end_year": float(last[i]) if last[i] < 2019 else np.nan})
    vhd = pd.DataFrame(vh)
    vhd["end_year"] = vhd["end_year"].astype("Int64")
    out["vendor_client_history.csv"] = vhd

    ann = []
    for i in np.where(D == 1)[0]:
        launch = pd.Timestamp("2014-07-01") + pd.Timedelta(days=int(r.integers(0, 168)))
        if r.random() < 0.30:
            pre = launch - pd.Timedelta(days=int(r.integers(60, 150)))
            ann.append((gv[i], pre, "pre-announcement", "trade press"))
        ann.append((gv[i], launch, "launch", "press release"))
        if r.random() < 0.05:
            ann.append((gv[i], launch + pd.Timedelta(days=int(r.integers(1, 4))), "launch", "trade press"))
    never = np.where((D == 0) & alive14)[0]
    for i in r.choice(never, size=max(1, int(0.02 * len(never))), replace=False):
        pre = pd.Timestamp("2014-03-01") + pd.Timedelta(days=int(r.integers(0, 120)))
        ann.append((gv[i], pre, "pre-announcement", "trade press"))
    annd = pd.DataFrame(ann, columns=["gvkey", "date", "event_type", "source"]).sort_values(["date", "gvkey"]).reset_index(drop=True)
    annd.insert(0, "announcement_id", [f"LA{k + 1:04d}" for k in range(len(annd))])
    annd["date"] = annd["date"].dt.strftime("%Y-%m-%d")
    out["loyalty_announcements.csv"] = annd

    # ---- geo field experiment (separate partner retailer) ---------------------
    out["geo_experiment.csv"] = geo_experiment(r_exp)

    # ---- truth ----------------------------------------------------------------
    ak = []
    for i in range(N):
        for t, y in enumerate(yrs_all):
            if y < first[i] or y > last[i]:
                continue
            ak.append({"gvkey": gv[i], "fyear": int(y), "quality_q": L["q"][i], "growth_shift_g": L["g"][i],
                       "demand_shock_market_d": S["d_i"][i, t], "demand_shock_firm_e": L["e"][i, t],
                       "error_total_eps": S["eps"][i, t], "budget_index_xi": S["xi"][i, t],
                       "log_adspend_true": S["lX"][i, t], "log_sales_true": S["lS"][i, t],
                       "log_sales_without_lp": base["lS"][i, t], "lp_active": int(S["LP"][i, t]),
                       "module_available_2014": int(module[i]), "launched_lp_2014": int(D[i]),
                       "cost_index_own_market": S["cost_i"][i, t], "competitor_price_log": S["cp_i"][i, t]})
    akd = pd.DataFrame(ak)
    out["answer_key_firm_year.csv"] = akd
    adopt_post = (akd["launched_lp_2014"] == 1) & (akd["fyear"] >= 2015)
    att = float((akd.loc[adopt_post, "log_sales_true"] - akd.loc[adopt_post, "log_sales_without_lp"]).mean())
    out["true_parameters.csv"] = true_parameter_table(att, D, alive14)
    return out


def geo_experiment(r):
    G, W, PRE = 210, 12, 4
    hh = np.round(ms.lognormal_mean_sd(180, 140, G, r), 1)            # households, thousands
    # blocked randomisation: geos sorted by size, arms randomised within blocks of three
    order = np.argsort(hh)
    block = np.empty(G, dtype=int)
    arm = np.empty(G, dtype=object)
    for b in range(G // 3):
        idx = order[3 * b:3 * b + 3]
        block[idx] = b + 1
        arm[idx] = r.permutation(["control", "spend +50%", "spend +100%"])
    mult = pd.Series(arm).map({"control": 1.0, "spend +50%": 1.5, "spend +100%": 2.0}).values
    p_resp = pd.Series(arm).map({"control": TRUE["exp_resp_control"], "spend +50%": TRUE["exp_resp_50"],
                                 "spend +100%": TRUE["exp_resp_100"]}).values
    respond = r.random(G) < p_resp
    a_g = r.normal(0, 0.15, G)
    b_w = r.normal(0, 0.03, W)
    weeks = pd.Timestamp("2019-03-04") + pd.to_timedelta(7 * np.arange(W), unit="D")
    rows = []
    for g_ in range(G):
        base_spend = 20.0 * hh[g_]                                      # USD per week (0.02 per household)
        for w in range(W):
            test = w >= PRE
            planned = base_spend * (mult[g_] if test else 1.0)
            delivered = planned * np.exp(r.normal(0, 0.05))
            comp = 100 * np.exp(r.normal(0, 0.05)) * (1 + TRUE["exp_comp_lift"] if (respond[g_] and w >= PRE + 2) else 1.0)
            ls = (np.log(400.0 * hh[g_]) + a_g[g_] + b_w[w] + TRUE["beta_ad"] * np.log(delivered / base_spend)
                  + TRUE["exp_comp_effect"] * np.log(comp / 100) + r.normal(0, 0.05))
            rows.append({"geo_id": f"G{g_ + 1:03d}", "block_id": int(block[g_]), "households_k": hh[g_],
                         "week_start": weeks[w].strftime("%Y-%m-%d"),
                         "phase": "test" if test else "pre", "arm": arm[g_], "planned_spend_usd": round(planned, 2),
                         "delivered_spend_usd": round(delivered, 2), "sales_usd": round(float(np.exp(ls)), 2),
                         "competitor_ad_index": round(comp, 1)})
    df = pd.DataFrame(rows)
    df.loc[r.random(len(df)) < 0.10, "competitor_ad_index"] = np.nan
    return df


def true_parameter_table(att, D, alive14):
    T = TRUE
    rows = [
        ("beta_ad", T["beta_ad"], "sales", "Elasticity of sales with respect to online ad spend: the target of every estimator", "running example p. 482; Eqs. 1.1, 4.1, 5.1, 7.1"),
        ("gamma_cp", T["gamma_cp"], "sales", "Elasticity of sales with respect to the competitor price index (the omitted z)", "Eq. 1.1 (z = competitor pricing), p. 483"),
        ("delta_lp", T["delta_lp"], "sales", "Direct effect of an active loyalty programme on log sales", "p. 487; fn. 13"),
        ("lp_att_total", round(att, 4), "sales", "Average effect on log sales of adopters in 2015-2019 including the ad-budget response (from the counterfactual run)", "p. 487; fn. 13"),
        ("lambda_q", T["lambda_q"], "sales", "Effect of unobserved firm quality q (sd 1) on the log sales level", "omitted variable, p. 483"),
        ("size_mean", T["size_mean"], "sales", "Mean of the log sales scale of firms (USD millions)", "assumed"),
        ("size_sd", T["size_sd"], "sales", "SD of the log sales scale across firms", "assumed"),
        ("corr_size_q", T["corr_size_q"], "sales", "Correlation of firm scale with quality", "assumed"),
        ("rho_d", T["rho_d"], "error", "AR(1) coefficient of the market x vertical demand shock d", "assumed"),
        ("sd_d", T["sd_d"], "error", "Innovation SD of d", "assumed"),
        ("rho_e", T["rho_e"], "error", "AR(1) coefficient of the firm demand shock e (why lagged spend is not a valid instrument)", "p. 487 (lagged values)"),
        ("sd_e", T["sd_e"], "error", "Innovation SD of e", "assumed"),
        ("sd_g", T["sd_g"], "error", "SD of the firm-specific sales shift g that starts in 2015 (drives self-selection)", "self-selection, p. 487"),
        ("w_cost", T["w_cost"], "ad budget", "Loading of the budget index on own-market ad costs (standardised log CPC)", "pp. 487-488 (ad-cost instruments)"),
        ("w_cp", T["w_cp"], "ad budget", "Loading on the standardised competitor price index", "Eq. 1.1, p. 483"),
        ("w_news", T["w_news"], "ad budget", "Loading on same-year non-advertising sales news (gamma*cp + delta*LP + eps)", "simultaneity, Eq. 2.1, p. 483"),
        ("w_news_lag", T["w_news_lag"], "ad budget", "Loading on last year's sales news (budget feedback)", "simultaneity, p. 483"),
        ("w_other", T["w_other"], "ad budget", "Loading on an exogenous N(0,1) budget shock", "assumed"),
        ("rho_other", T["rho_other"], "ad budget", "AR(1) coefficient of that exogenous budget shock", "assumed"),
        ("h_slope_low", T["h_slope_low"], "ad budget", "Slope of log ad spend in the index below zero (convex response)", "copula/LIV need non-normal x, pp. 489-490"),
        ("h_slope_high", T["h_slope_high"], "ad budget", "Slope of log ad spend in the index above zero", "pp. 489-490"),
        ("h_kink_sharpness", T["h_kink_sharpness"], "ad budget", "Smoothness of the kink: h(xi) = a*xi + (b-a)*log(1+exp(k*xi))/k, centred", "assumed"),
        ("sd_cost_std", T["sd_cost_std"], "ad budget", "Constant used to standardise the cost index in xi", "assumed"),
        ("sd_cp_std", T["sd_cp_std"], "ad budget", "Constant used to standardise the competitor price in xi", "assumed"),
        ("sd_news_std", T["sd_news_std"], "ad budget", "Constant used to standardise sales news in xi", "assumed"),
        ("optimism", T["optimism"], "ad budget", "Managers set ad/sales = optimism x beta x gross margin (Dorfman-Steiner with an inflated elasticity)", "structural models, pp. 492-493"),
        ("sd_logk", T["sd_logk"], "ad budget", "SD of firm deviations from that ad/sales rule (log)", "assumed"),
        ("theta_q", T["theta_q"], "ad budget", "Effect of quality q on the log ad/sales target", "omitted variable, p. 483"),
        ("digital_shift", T["digital_shift"], "ad budget", "Yearly growth of log ad spend over and above sales (common to all firms)", "assumed"),
        ("sd_cpc_region", T["sd_cpc_region"], "ad costs", "Innovation SD of the census-region CPC component (shared with the distant market)", "weak instrument"),
        ("rho_cpc_region", T["rho_cpc_region"], "ad costs", "AR(1) of the region component", "assumed"),
        ("sd_cpc_pair", T["sd_cpc_pair"], "ad costs", "Innovation SD of the CPC component shared by adjacent markets", "p. 487 (Seattle/Portland logic)"),
        ("rho_cpc_pair", T["rho_cpc_pair"], "ad costs", "AR(1) of the adjacent-pair component", "assumed"),
        ("sd_cpc_market", T["sd_cpc_market"], "ad costs", "SD of the market-specific CPC noise", "assumed"),
        ("omega_cpc_demand", T["omega_cpc_demand"], "ad costs", "Loading of own-market CPC on the local demand shock d (makes own-market CPC an invalid instrument)", "exclusion restriction, p. 487"),
        ("policy_effect", T["policy_effect"], "ad costs", "Jump in log CPC after the platform's bid-floor change (weak but valid instrument)", "assumed"),
        ("rho_cp", T["rho_cp"], "competitor prices", "AR(1) of the log competitor price index", "assumed"),
        ("sd_cp", T["sd_cp"], "competitor prices", "Innovation SD of the log competitor price index", "assumed"),
        ("cov_search", T["cov_search"], "tracker", "Share of true search spend the tracker captures", "measurement error, p. 484"),
        ("cov_display", T["cov_display"], "tracker", "Share of true display spend captured", "p. 484"),
        ("cov_social", T["cov_social"], "tracker", "Share of true social spend captured (not tracked before 2010)", "p. 484"),
        ("me_firm_year", T["me_firm_year"], "tracker", "SD of the log error common to a firm-year", "Eq. 3.2"),
        ("me_channel_year", T["me_channel_year"], "tracker", "SD of the log error by firm-year-channel", "Eq. 3.2"),
        ("me_quarter", T["me_quarter"], "tracker", "SD of the log error by advertiser-quarter-channel", "Eq. 3.2"),
        ("pi_const", T["pi_const"], "selection", "Probit constant of the 2014 launch decision", "fn. 13"),
        ("pi_module", T["pi_module"], "selection", "Effect of the vendor's loyalty module being available by mid-2014 (excluded from sales)", "exclusion restriction"),
        ("pi_size", T["pi_size"], "selection", "Effect of standardised firm scale", "fn. 13 (firm size)"),
        ("pi_pregrowth", T["pi_pregrowth"], "selection", "Effect of standardised 2011-2013 sales growth", "assumed"),
        ("pi_quality", T["pi_quality"], "selection", "Effect of unobserved quality q", "assumed"),
        ("rho_v_g", T["rho_v_g"], "selection", "Correlation between the selection error and the post-2015 sales shift g", "self-selection, p. 487"),
        ("share_launched", round(float(D[alive14].mean()), 4), "selection", "Share of firms alive in 2014 that launched a programme", "realised"),
        ("exp_tau_50", round(T["beta_ad"] * np.log(1.5), 4), "experiment", "True effect of +50% spend on log weekly sales (no competitor response)", "Eq. 8.1"),
        ("exp_tau_100", round(T["beta_ad"] * np.log(2.0), 4), "experiment", "True effect of +100% spend on log weekly sales (no competitor response)", "Eq. 8.1"),
        ("exp_comp_effect", T["exp_comp_effect"], "experiment", "Elasticity of partner sales with respect to the competitor's ad index", "p. 491-492 (competitor response)"),
        ("exp_comp_lift", T["exp_comp_lift"], "experiment", "Proportional rise in competitor ads in responding geos from test week 3", "p. 491-492"),
        ("exp_resp_control", T["exp_resp_control"], "experiment", "Probability a control geo sees a competitor response", "assumed"),
        ("exp_resp_50", T["exp_resp_50"], "experiment", "Probability for a +50% geo", "assumed"),
        ("exp_resp_100", T["exp_resp_100"], "experiment", "Probability for a +100% geo", "assumed"),
        ("wos_growth_factor", 5.0, "Fig. 1", "Expected ratio of the 2015-17 to the 1997-99 average of Fig. 1 counts (the paper's 5x)", "abstract; p. 479"),
    ]
    return pd.DataFrame(rows, columns=["parameter", "value", "block", "description", "paper_anchor"])


# --------------------------------------------------------------------------- #
# 6. Codebook
# --------------------------------------------------------------------------- #
CODEBOOK = {
    "wos_query_hits.csv": {
        "description": "One row per record returned by one Web of Science topic query (one query per term). A record hit by several queries appears several times.",
        "mimics": "Web of Science Core Collection exports, six marketing journals, 1997-2017 (Fig. 1, p. 480)",
        "unit": "query term x record",
        "key": ["query_term", "ut"],
        "columns": {
            "query_term": {"desc": "Phrase searched in the topic field (the seven search terms plus the excluded 'structural equation model')", "values": "8 phrases"},
            "ut": "Synthetic accession number (SYN-WOS-nnnnnn); identifies a record across queries",
            "source_title": "Journal, as WoS prints it",
            "publication_year": ("Publication year", "year"),
            "document_type": {"desc": "WoS document type, as WoS prints it; 'Article; Proceedings Paper' is one type, not two", "values": "Article, Review, 'Article; Proceedings Paper', Editorial Material, Correction, Book Review"},
        },
    },
    "wos_journal_totals.csv": {
        "description": "Number of records per journal and year, by document type (denominator for Fig. 1, panel b).",
        "mimics": "Web of Science 'analyse results' by source and year",
        "unit": "journal-year",
        "key": ["source_title", "publication_year"],
        "columns": {
            "source_title": "Journal, as WoS prints it",
            "publication_year": ("Publication year", "year"),
            "n_article": ("Records with document type Article", "count"),
            "n_review": ("Records with document type Review", "count"),
            "n_other_doc_types": ("Editorials, corrections, book reviews and other items", "count"),
        },
    },
    "markets.csv": {
        "description": "Synthetic local search-advertising markets, the adjacent market they are paired with and a distant market in the same census region.",
        "mimics": "A researcher-built market list (the Seattle/Portland logic, p. 487)",
        "unit": "market",
        "key": ["market_id"],
        "columns": {
            "market_id": "Synthetic market code",
            "census_region": "US census region (real category)",
            "adjacent_market_id": "Neighbouring market whose ad costs share regional shocks",
            "distant_market_id": "Market in the same region but a different pair",
            "households_m": ("Households in the market", "millions"),
        },
    },
    "firms.csv": {
        "description": "Header of the synthetic online retailers in the panel.",
        "mimics": "Compustat company header, plus two columns coded by the researcher (vertical, home_market_id)",
        "unit": "firm",
        "key": ["gvkey"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "conm": "Synthetic company name",
            "vertical": "Product category (real category)",
            "sic": "SIC code (real codes; 5961 = catalog and mail-order houses)",
            "home_market_id": "Market where the firm buys most of its search advertising (links to markets.csv)",
            "fyr": {"desc": "Fiscal year-end month", "values": "12 = December, 1 = January"},
            "first_fyear": ("First fiscal year in the database (listing)", "year"),
            "last_fyear": ("Last fiscal year in the database (delisting or 2019)", "year"),
        },
    },
    "financials_annual.csv": {
        "description": "Annual fundamentals. fyear follows the Compustat rule (a January year-end belongs to the previous fiscal year).",
        "mimics": "Compustat Fundamentals Annual",
        "unit": "firm-fiscal year",
        "key": ["gvkey", "fyear"],
        "columns": {
            "gvkey": "Synthetic firm key",
            "fyear": ("Fiscal year", "year"),
            "datadate": "Fiscal year-end date",
            "fyr": "Fiscal year-end month",
            "sale": ("Net sales", "USD millions"),
            "cogs": ("Cost of goods sold", "USD millions"),
            "xad": ("Advertising expense as reported (online only for these firms); missing when not disclosed", "USD millions"),
            "at": ("Total assets", "USD millions"),
            "emp": ("Employees", "thousands"),
        },
    },
    "competitor_price_index.csv": {
        "description": "Price index of the main competitors' products, by market, category and quarter. Cells re-based in 2014 carry two rows for 2014Q1 (old and new base).",
        "mimics": "A price-tracking vendor's competitor price index",
        "unit": "market x vertical x quarter x base",
        "key": ["market_id", "vertical", "quarter", "base_period"],
        "columns": {
            "market_id": "Market code",
            "vertical": "Product category",
            "quarter": "Calendar quarter (YYYYQn)",
            "base_period": "Quarter in which the index equals 100",
            "price_index": ("Competitor price index", "base period = 100"),
            "n_products_tracked": ("Number of competitor products in the basket", "count"),
        },
    },
    "keyword_cpc_quarterly.csv": {
        "description": "Average cost per click for the category's retail keywords, by market and quarter.",
        "mimics": "A search-advertising platform's keyword planner / auction report",
        "unit": "market x vertical x quarter",
        "key": ["market_id", "vertical", "quarter"],
        "columns": {
            "market_id": "Market code",
            "vertical": "Product category",
            "quarter": "Calendar quarter (YYYYQn)",
            "avg_cpc_usd": ("Average cost per click; missing when search volume was too low to report", "USD"),
            "volume_flag": {"desc": "Reporting flag", "values": "ok; insufficient volume"},
        },
    },
    "auction_policy_changes.csv": {
        "description": "Dates on which the search platform raised its minimum bid in each market.",
        "mimics": "Platform policy announcements compiled by the researcher",
        "unit": "market",
        "key": ["market_id"],
        "columns": {
            "market_id": "Market code",
            "announce_date": "Date the change was announced",
            "effective_date": "Date the change took effect",
            "change": "Description of the change",
        },
    },
    "ad_tracker_quarterly.csv": {
        "description": "Estimated online ad spend by advertiser (brand), calendar quarter and channel. Estimates, not invoices: coverage is partial and noisy; social is tracked from 2010.",
        "mimics": "A third-party ad-intelligence tracker",
        "unit": "advertiser x quarter x channel",
        "key": ["advertiser_id", "quarter", "channel"],
        "columns": {
            "advertiser_id": "Tracker's advertiser (brand) code; some firms have two brands",
            "parent_gvkey": "Parent firm (links to firms.csv)",
            "quarter": "Calendar quarter (YYYYQn)",
            "channel": {"desc": "Ad channel", "values": "search; display; social"},
            "est_spend_usd_k": ("Estimated spend", "USD thousands"),
        },
    },
    "platform_vendors.csv": {
        "description": "E-commerce platform vendors and the date each released a loyalty-programme module.",
        "mimics": "Vendor press releases compiled by the researcher",
        "unit": "vendor",
        "key": ["vendor_id"],
        "columns": {
            "vendor_id": "Synthetic vendor code",
            "vendor_tier": {"desc": "Market segment the vendor serves", "values": "enterprise; mid-market; SMB"},
            "loyalty_module_release_date": "Release date of the loyalty module (blank = not released by 2019)",
        },
    },
    "vendor_client_history.csv": {
        "description": "Which platform vendor each firm used, by spell.",
        "mimics": "Vendor client lists / technology-usage database",
        "unit": "firm x vendor spell",
        "key": ["gvkey", "vendor_id", "start_year"],
        "columns": {
            "gvkey": "Synthetic firm key",
            "vendor_id": "Vendor code",
            "start_year": ("First year on this vendor", "year"),
            "end_year": ("Last year on this vendor (blank = still a client at the end of 2019)", "year"),
        },
    },
    "loyalty_announcements.csv": {
        "description": "News items about firms' loyalty programmes: pre-announcements and launches, from two sources.",
        "mimics": "Press releases and trade-press items (event data)",
        "unit": "news item",
        "key": ["announcement_id"],
        "columns": {
            "announcement_id": "Item identifier",
            "gvkey": "Synthetic firm key",
            "date": "Date of the item",
            "event_type": {"desc": "Type of item", "values": "pre-announcement; launch"},
            "source": {"desc": "Source", "values": "press release; trade press"},
        },
    },
    "geo_experiment.csv": {
        "description": "Weekly results of a geo experiment by one partner retailer (not in the panel): 4 pre-weeks, then 8 weeks in which geos got baseline, +50% or +100% online spend.",
        "mimics": "A field experiment export (Eqs. 8.1-8.6, pp. 490-492)",
        "unit": "geo-week",
        "key": ["geo_id", "week_start"],
        "columns": {
            "geo_id": "Synthetic geographic unit",
            "block_id": "Randomisation block: three geos of similar size, one per arm",
            "households_k": ("Households in the geo", "thousands"),
            "week_start": "Monday of the week",
            "phase": {"desc": "Experiment phase", "values": "pre; test"},
            "arm": {"desc": "Randomised arm", "values": "control; spend +50%; spend +100%"},
            "planned_spend_usd": ("Planned online ad spend", "USD"),
            "delivered_spend_usd": ("Spend the platform actually delivered", "USD"),
            "sales_usd": ("Partner's online sales in the geo", "USD"),
            "competitor_ad_index": ("Main competitor's ad activity from a monitoring service; missing when not observed", "pre-period mean = 100"),
        },
    },
    "true_parameters.csv": {
        "description": "The parameters of the data-generating process. ANSWER KEY: use it to grade estimators, never as data.",
        "mimics": "Nothing (simulation truth)",
        "unit": "parameter",
        "key": ["parameter"],
        "columns": {
            "parameter": "Parameter name (see README, Section 5)",
            "value": "True value",
            "block": "Part of the DGP the parameter belongs to",
            "description": "What the parameter means",
            "paper_anchor": "Where in the paper the mechanism is discussed",
        },
    },
    "answer_key_firm_year.csv": {
        "description": "Latent components of the DGP for every firm-year in financials_annual.csv. ANSWER KEY: unobservable in real data.",
        "mimics": "Nothing (simulation truth)",
        "unit": "firm-fiscal year",
        "key": ["gvkey", "fyear"],
        "columns": {
            "gvkey": "Synthetic firm key",
            "fyear": ("Fiscal year", "year"),
            "quality_q": "Unobserved firm quality (omitted variable)",
            "growth_shift_g": "Firm-specific sales shift from 2015 on (unobserved; drives self-selection)",
            "demand_shock_market_d": "Market x vertical demand shock in the sales equation",
            "demand_shock_firm_e": "Firm demand shock in the sales equation",
            "error_total_eps": "Total sales-equation error d + e + g x post",
            "budget_index_xi": "Index that drives ad spend through the convex h()",
            "log_adspend_true": "True log ad spend (USD millions); equals log(xad) when xad is reported",
            "log_sales_true": "Log sales (USD millions); equals log(sale)",
            "log_sales_without_lp": "Counterfactual log sales had the firm not launched a loyalty programme",
            "lp_active": "1 if the firm's loyalty programme is active in this fiscal year",
            "module_available_2014": "1 if the firm's 2014 vendor had released its loyalty module by 30 June 2014",
            "launched_lp_2014": "1 if the firm launched a programme in 2014",
            "cost_index_own_market": "Annual own-market log CPC deviation used in the DGP",
            "competitor_price_log": "Annual log competitor price (DGP scale)",
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    for name, d in build(r).items():
        ms.save_csv(d, DATA_DIR, name, decimals=4)
    ms.write_documentation(
        PAPER_DIR, DATA_DIR, CODEBOOK, TITLE,
        purpose="show the *structure* of the raw data"
                " one would need to apply the paper's ideas (the paper itself analyses no firm data)",
    )


if __name__ == "__main__":
    main()
