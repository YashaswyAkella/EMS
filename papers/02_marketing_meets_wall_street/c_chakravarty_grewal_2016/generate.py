"""
Synthetic raw data for:
    Chakravarty, A., & Grewal, R. (2016), "Analyst Earning Forecasts and Advertising and R&D
    Budgets: Role of Agency Theoretic Monitoring and Bonding Costs," Journal of Marketing
    Research, 53(4), 580-596.

What the methodology section describes (paraphrased; journal page numbers):
    - Technology manufacturers with SIC 3570-3695, 2001-2009; firms below the 1st or above the
      99th percentile of total assets and firms with nonmanufacturing business units excluded;
      at least four years of complete quarterly data; 515 firms, about 30 quarters each (p. 585)
            -> data/compustat_company.csv, data/compustat_quarterly.csv, data/compustat_segments.csv
    - I/B/E/S individual EPS forecasts (consensus = median of the forecasts issued just after the
      previous quarter's earnings release; dispersion = their SD scaled by price; analyst
      management = change in the median before the release) (pp. 585-587)
            -> data/ibes_detail.csv, data/ibes_actuals.csv, data/ibes_crsp_link.csv
    - CEO bonus and equity pay from ExecuComp or proxy statements (DEF 14A) (p. 585)
            -> data/execucomp_annual.csv, data/proxy_comp_handcollected.csv
    - CEO output/throughput experience coded from biographies in 10-K/10-Q/DEF 14A and
      Capital IQ (p. 586)                -> data/ceo_bios.csv
    - Quarterly advertising budgets from Kantar Media (p. 585)  -> data/kantar_ad_spend.csv
    - Stock returns for past performance (p. 586) and for the long-term analysis (p. 590)
            -> data/crsp_monthly.csv, data/ccm_link.csv, data/ff_factors_monthly.csv
      (SIMPLIFICATION: the paper uses daily returns for the stock-return measures of the long-term
      analysis; daily data for ~650 firms over nine years would exceed the repository's file-size
      limit, so monthly returns are provided instead; see README Section 5.)

Everything else (parameters, effect sizes, quirks) is assumed and documented in README.md.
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

TITLE = "Chakravarty & Grewal (2016), Analyst Earning Forecasts and Advertising and R&D Budgets"
SEED = 20270203
PAPER_DIR, DATA_DIR = ms.paths(__file__)
_TRUTH: list = []                     # latent quantities kept for the maintainers' calibration checks (not saved)

# --------------------------------------------------------------------------- #
# 1. Design constants (paper references; everything else is assumed)
# --------------------------------------------------------------------------- #
FY_FIRST, FY_LAST = 2000, 2009        # sample 2001-2009 (p. 585); FY2000 only provides the t-4 lags
N_CORE = 520                          # firms meant to survive the filters (paper: 515, p. 585)
N_NONMFG = 70                         # firms with a nonmanufacturing segment (filter, p. 585; count assumed)
N_SHORT = 30                          # firms with too few complete quarters (filter, p. 585; count assumed)
N_OUTSIC = 15                         # firms just outside SIC 3570-3695 (assumed)
N_EXTREME = 14                        # very small or very large firms (size filter, p. 585; count assumed)
N_PRIVATE_ADV = 25                    # advertisers in the Kantar file that are not in Compustat (assumed)
TAX = 0.35

SIC_IN = [(3570, 2), (3571, 4), (3572, 4), (3575, 1), (3576, 6), (3577, 8), (3578, 1), (3579, 1),
          (3600, 1), (3612, 2), (3620, 2), (3630, 1), (3640, 2), (3651, 3), (3652, 1), (3661, 6),
          (3663, 9), (3669, 3), (3670, 1), (3672, 5), (3674, 18), (3677, 2), (3678, 2), (3679, 7),
          (3690, 2), (3695, 2)]
SIC_OUT = [3559, 3699, 3812, 3825, 3826, 3714, 3829, 3845]
SIC_SEG_MFG = [3559, 3612, 3663, 3674, 3679, 3812, 3825, 3826, 3577, 3576]
SIC_NONMFG = [7372, 7373, 7379, 5045, 8711, 6141]
FYR_CHOICES = [12] * 65 + [9] * 10 + [6] * 9 + [3] * 8 + [1] * 4 + [10] * 2 + [4] * 2

# Year effects (assumed): technology downturn 2001-2003 and recession 2008-2009
SALES_YEAR = {2000: .05, 2001: -.10, 2002: -.16, 2003: -.10, 2004: -.02, 2005: .02, 2006: .05,
              2007: .07, 2008: .02, 2009: -.12}
RD_YEAR = {2000: -.05, 2001: .06, 2002: .10, 2003: .06, 2004: 0, 2005: -.02, 2006: -.03,
           2007: -.03, 2008: 0, 2009: .06}
AD_YEAR = {2000: .10, 2001: -.05, 2002: -.12, 2003: -.08, 2004: 0, 2005: .02, 2006: .04,
           2007: .05, 2008: -.02, 2009: -.15}

# Budget responses (assumed; only the signs follow Table 2, p. 589)
K_AF_RD, K_AF_AD = 0.04, 0.09         # cut in the log budget ratio per within-firm SD of the forecast
MOD = {"BE": 0.60, "OFE": -0.80, "TFE": 0.70, "MRI": -0.40, "AFD": -0.10}   # shifts of the cut propensity
K_OCF_RD, K_OCF_AD = 0.025, 0.04      # lagged operating cash flow raises budgets
K_PP_RD = -0.03                       # beating the industry in t-1 lowers unanticipated R&D
GAP_WINDOW = 0.04                     # managers close shortfalls of up to 4 cents by cutting budgets
BE_CAP = 2.0                          # bonus/equity ratios above 2 (or with zero equity) act like 2

# Long-run consequences of a quarter with real activity management (assumed; signs follow Table 4, p. 591)
SALES_PATH = {5: -.03, 6: -.07, 7: -.06, 8: -.03, 9: -.01}            # log sales, quarters after
WC_SHOCK = {4: .02, 5: .02, 6: .02}                                     # SD of lasting working-capital shocks (x assets)
IDIO_MULT = {0: .85, 4: 1.2, 5: 1.2, 6: 1.2}                            # idiosyncratic volatility multiplier
SR_PATH = {0: 5.0, 6: -3.0, 7: -3.0}                                    # abnormal return (%), quarter's last month

ERC = 300                                                              # return response (%) to the surprise / price

# CEO experience shares (p. 586, footnote 8)
P_OFE, P_MKT, P_RD = .49, .33, .35
P_TFE, P_TFE_PARTS = .73, {"fin": .21, "legal": .05, "ops": .42, "adm": .28}

MEDIA = ["network_tv", "cable_tv", "spot_tv", "magazines", "newspapers", "internet_display", "radio", "outdoor"]
LEGAL = ["INC", "CORP", "CO", "TECHNOLOGIES INC", "SYSTEMS INC", "HOLDINGS INC", "LTD"]
KANTAR_SUFFIX = ["Corp", "Inc", "Technologies", "Systems", "(Parent)"]


# --------------------------------------------------------------------------- #
# 2. Helpers
# --------------------------------------------------------------------------- #
def fiscal_calendar(fyr: int) -> pd.DataFrame:
    """Fiscal quarters FY_FIRST..FY_LAST (Compustat convention: FYs ending Jan-May belong to the prior year)."""
    rows = []
    for fy in range(FY_FIRST, FY_LAST + 1):
        end_year = fy if fyr >= 6 else fy + 1
        fy_end = pd.Timestamp(year=end_year, month=fyr, day=1) + pd.offsets.MonthEnd(0)
        for k in range(1, 5):
            dd = (fy_end - pd.DateOffset(months=3 * (4 - k))) + pd.offsets.MonthEnd(0)
            rows.append({"fyearq": fy, "fqtr": k, "datadate": dd})
    return pd.DataFrame(rows)


def ar(n: int, phi: float, sd: float, r: np.random.Generator) -> np.ndarray:
    x = np.empty(n)
    x[0] = r.normal(0, sd)
    e = r.normal(0, sd * np.sqrt(1 - phi**2), n)
    for t in range(1, n):
        x[t] = phi * x[t - 1] + e[t]
    return x


def solve_q(p_cond: np.ndarray) -> np.ndarray:
    """Bernoulli probabilities q such that, conditional on at least one success, P(k) = p_cond[k]."""
    q = p_cond.copy()
    for _ in range(500):
        q = p_cond * (1 - np.prod(1 - q))
    return q


def bio_text(flags: dict, r: np.random.Generator, mba: bool, phd: bool, start_year: int) -> str:
    """Synthetic biography assembled from neutral fragments (no names). Some fragments are keyword traps."""
    parts = [f"Has served as chief executive officer since {start_year}."]
    if phd:
        edu = [str(r.choice(["holds a Ph.D. in electrical engineering", "earned a doctorate in physics",
                             "holds a Ph.D. in materials science"]))]
    else:
        edu = [str(r.choice(["holds a B.S. in electrical engineering", "holds a bachelor's degree in computer science",
                             "earned a B.A. in economics", "holds a B.S. in mechanical engineering"]))]
    if mba:
        edu.append(str(r.choice(["a Master of Business Administration", "an M.B.A. from a state university",
                                 "a master's degree in business administration"])))
    parts.append("The executive " + " and ".join(edu) + ".")
    roles = []
    if flags["mkt"]:
        roles.append(str(r.choice(["led worldwide sales and marketing", "was senior vice president of marketing",
                                   "headed the North American sales organization",
                                   "managed key customer relationships for the enterprise division"])))
    if flags["rd"]:
        roles.append(str(r.choice(["ran the company's R&D laboratories", "was vice president of research and development",
                                   "led R&D for the semiconductor group", "directed engineering and R&D programs"])))
    if flags["fin"]:
        roles.append(str(r.choice(["served as chief financial officer", "was corporate controller and head of accounting",
                                   "worked in corporate finance at an investment bank", "led treasury and finance"])))
    if flags["legal"]:
        roles.append(str(r.choice(["served as general counsel and head of the legal department",
                                   "practiced corporate law before joining the legal team"])))
    if flags["ops"]:
        roles.append(str(r.choice(["was executive vice president of operations", "managed global manufacturing operations",
                                   "ran production and supply chain", "oversaw wafer fabrication and production"])))
    if flags["adm"]:
        roles.append(str(r.choice(["served as chief administrative officer", "led administration and human resources",
                                   "was responsible for corporate administration"])))
    if not roles:
        roles.append(str(r.choice(["founded two start-ups in the networking space", "was a partner at a venture capital firm",
                                   "held general management positions at a peer company"])))
    r.shuffle(roles)
    parts.append("Before becoming CEO, the executive " + "; ".join(roles) + ".")
    if r.random() < 0.25:
        parts.append(str(r.choice(["Serves on the board of a regional wholesale distributor.",
                                   "Is a member of the finance committee of a non-profit hospital.",
                                   "Completed an executive program in operations research.",
                                   "Is a director of a software company that sells to retailers."])))
    return " ".join(parts)


# --------------------------------------------------------------------------- #
# 3. Build
# --------------------------------------------------------------------------- #
def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    # ---------------- market factors (monthly, percent) ----------------
    months = ms.month_ends("1998-01-01", "2010-12-31")
    nm = len(months)
    yrs_m = months.year.values
    mpos_d = {d: i for i, d in enumerate(months)}

    def mpos(ts) -> int:
        return mpos_d[pd.Timestamp(ts) + pd.offsets.MonthEnd(0)]

    vol = np.where((yrs_m >= 2000) & (yrs_m <= 2002), 6.0, np.where(yrs_m >= 2008, 5.5, 4.0))
    z = ms.corr_normal(nm, [[1, .2, -.3, -.3], [.2, 1, -.2, .1], [-.3, -.2, 1, -.1], [-.3, .1, -.1, 1]], r)
    mkt, smb, hml, umd = 0.5 + vol * z[:, 0], 0.2 + 3.0 * z[:, 1], 0.3 + 3.0 * z[:, 2], 0.6 + 4.5 * z[:, 3]
    rf_y = {1998: 4.8, 1999: 4.7, 2000: 5.9, 2001: 3.4, 2002: 1.6, 2003: 1.0, 2004: 1.4, 2005: 3.2,
            2006: 4.8, 2007: 4.4, 2008: 1.4, 2009: 0.15, 2010: 0.1}
    rf = np.array([rf_y[y] for y in yrs_m]) / 12
    vol_adj = np.where((yrs_m >= 2000) & (yrs_m <= 2002), 1.3, np.where(yrs_m >= 2008, 1.15, 1.0))

    # ---------------- firms ----------------
    types = (["core"] * N_CORE + ["nonmfg"] * N_NONMFG + ["short"] * N_SHORT + ["outsic"] * N_OUTSIC
             + ["extreme"] * N_EXTREME)
    nf = len(types)
    nums = r.permutation(nf) + 1
    gv = r.permutation(ms.gvkeys(nf))
    pn = ms.permnos(nf, rng_=r)
    sic_codes = np.array([s for s, _ in SIC_IN])
    sic_p = np.array([w for _, w in SIC_IN], float)
    sic_p /= sic_p.sum()
    firms = []
    for k, ty in enumerate(types):
        f = {"type": ty, "num": int(nums[k]), "gvkey": int(gv[k]), "permno": int(pn[k]), "ticker": f"T{int(nums[k]):04d}"}
        f["sic"] = int(r.choice(SIC_OUT)) if ty == "outsic" else int(r.choice(sic_codes, p=sic_p))
        f["fyr"] = int(r.choice(FYR_CHOICES))
        if ty == "extreme":
            f["lnta0"] = float(r.uniform(-0.6, 0.7)) if k % 2 == 0 else float(r.uniform(10.4, 11.2))
        else:
            f["lnta0"] = float(np.clip(r.normal(4.6, 1.6), 1.7, 9.7))
        if ty == "short" and r.random() < 0.6:
            s0 = int(r.integers(4, 28))
            f["span"], f["sparse"] = (s0, min(39, s0 + int(r.integers(6, 15)))), False
        elif ty == "short":
            f["span"], f["sparse"] = (0, 39), True          # listed throughout but thin analyst coverage
        else:
            s0 = 0 if r.random() < 0.82 else int(r.integers(1, 15))
            e0 = 39 if r.random() < 0.85 else int(r.integers(s0 + 22, 39))
            f["span"], f["sparse"] = (s0, e0), False
        cal = fiscal_calendar(f["fyr"])
        f["fy_end"] = dict(zip(cal[cal.fqtr == 4].fyearq, cal[cal.fqtr == 4].datadate))
        f["cal"] = cal.iloc[f["span"][0]:f["span"][1] + 1].reset_index(drop=True)
        f["m0"] = 0 if f["span"][0] == 0 else mpos(f["cal"].datadate.iloc[0] - pd.DateOffset(months=2))
        f["m1"] = mpos(f["cal"].datadate.iloc[-1])
        firms.append(f)

    for f in firms:   # firm-level traits (assumed)
        f["sales_ta"] = float(np.exp(r.normal(np.log(0.22), 0.30)))
        f["cogs_s"] = float(r.uniform(0.53, 0.68))
        f["oth_s"] = float(r.uniform(0.10, 0.22))
        f["m_rd"] = float(np.clip(np.exp(r.normal(np.log(0.105), 0.50)), 0.015, 0.45))
        f["adv"] = bool(r.random() < 0.85)
        f["m_ad"] = float(np.clip(np.exp(r.normal(np.log(0.008), 0.9)), 0.0005, 0.08)) if f["adv"] else 0.0
        f["measured"] = float(r.uniform(0.6, 0.95))
        f["m2b"] = float(np.exp(r.normal(np.log(1.0), 0.40)))
        f["price0"] = float(r.uniform(4, 25))
        f["load"] = (r.normal(1.5, .4), r.normal(.6, .4), r.normal(-.3, .4), r.normal(-.1, .2))
        f["idio"] = float(np.exp(r.normal(np.log(12.0), 0.35)))
        f["lam_an"] = float(np.clip(np.exp(1.7 + 0.25 * (f["lnta0"] - 5.0)), 2.5, 15)) * (0.3 if f["sparse"] else 1)
        f["disp"] = float(np.exp(r.normal(np.log(0.0025), 0.7)))
        f["bias"] = float(r.normal(0.002, 0.008))
        f["execucomp"] = bool(f["lnta0"] > 5.5 or r.random() < 0.15)
        f["ca_ta"], f["cl_ta"] = float(r.uniform(.35, .65)), float(r.uniform(.12, .30))

    # ---------------- CEOs: spells, experience flags, biographies ----------------
    tfe_keys = list(P_TFE_PARTS)
    q_tfe = solve_q(np.array([P_TFE_PARTS[k] / P_TFE for k in tfe_keys]))
    p_mkt_only, p_rd_only = (P_OFE - P_RD) / P_OFE, (P_OFE - P_MKT) / P_OFE
    bio_rows, counter = [], 0
    for f in firms:
        starts = []
        y, mth = int(r.integers(1985, 2001)), int(r.integers(1, 13))
        while y <= FY_LAST:
            starts.append(pd.Timestamp(year=y, month=mth, day=1))
            y, mth = y + int(r.integers(3, 15)), int(r.integers(1, 13))
        spells = []
        for j, begin in enumerate(starts):
            counter += 1
            end = starts[j + 1] - pd.Timedelta(days=1) if j + 1 < len(starts) else pd.NaT
            flags = dict.fromkeys(["mkt", "rd"] + tfe_keys, False)
            if r.random() < P_OFE:
                u = r.random()
                flags["mkt"] = bool(u < p_mkt_only or u >= p_mkt_only + p_rd_only)
                flags["rd"] = bool(u >= p_mkt_only)
            if r.random() < P_TFE:
                while not any(flags[k] for k in tfe_keys):
                    for k, q in zip(tfe_keys, q_tfe):
                        flags[k] = bool(r.random() < q)
            cid = f"X{counter:05d}" if f["execucomp"] else f"H{counter:05d}"
            mba = bool(r.random() < 0.38)
            phd = bool((not mba) and flags["rd"] and r.random() < 0.5)
            text = bio_text(flags, r, mba, phd, begin.year)
            spells.append({"ceo_id": cid, "begin": begin, "end": end, "ofe": int(flags["mkt"] or flags["rd"]),
                           "tfe": int(any(flags[k] for k in tfe_keys))})
            if pd.isna(end) or end >= pd.Timestamp("2000-01-01"):
                bio_rows.append({"ceo_id": cid, "gvkey": f["gvkey"], "ceo_start": begin, "ceo_end": end,
                                 "bio_source": str(r.choice(["10-K", "DEF 14A", "DEF 14A", "Capital IQ"])),
                                 "bio_text": text})
        f["ceos"] = spells

    def ceo_at(f: dict, date: pd.Timestamp) -> dict:
        for c in f["ceos"]:
            if c["begin"] <= date and (pd.isna(c["end"]) or date <= c["end"]):
                return c
        return f["ceos"][-1]

    tenure = []
    for f in firms:
        dd = [d for d in f["cal"].datadate if d.year >= 2001] or list(f["cal"].datadate)
        tenure.append(np.mean([(d - ceo_at(f, d)["begin"]).days / 365.25 for d in dd]))
    tz = ms.zscore(np.array(tenure))
    qz = ms.zscore(np.log([f["m2b"] for f in firms]))
    for i, f in enumerate(firms):   # firm-level response strength (Table 5 pattern: higher q, longer tenure)
        f["theta"] = float(1.0 + 0.45 * qz[i] + 0.45 * tz[i] + r.normal(0, 0.30))

    # ---------------- CEO pay (annual) ----------------
    exe_rows, proxy_rows, be_by = [], [], {}
    for f in firms:
        bonus_lvl = np.exp(r.normal(np.log(450), 0.5))
        eq_lvl = np.exp(r.normal(np.log(1000), 0.5)) * np.exp(0.25 * (f["lnta0"] - 5))
        sal_lvl = np.exp(r.normal(np.log(450), 0.3)) * np.exp(0.12 * (f["lnta0"] - 5))
        others = [(f"X{900000 + 10 * f['num'] + j:07d}", str(r.choice(
            ["Chief Financial Officer", "Executive Vice President", "Senior Vice President, Operations",
             "Senior Vice President, Worldwide Sales", "Chief Technology Officer"])), r.uniform(0.3, 0.6)) for j in range(4)]
        for fy in sorted(set(f["cal"].fyearq)):
            ceo = ceo_at(f, f["fy_end"][fy])
            cyc = {2001: -.6, 2002: -.5, 2003: -.2, 2008: -.3, 2009: -.5}.get(fy, 0)
            bonus = 0.0 if r.random() < (0.15 - cyc * 0.2) else bonus_lvl * np.exp(cyc + r.normal(0, 0.35))
            equity = 0.0 if r.random() < 0.04 else eq_lvl * np.exp(r.normal(0, 0.35))
            opt_share = 0.8 if fy <= 2005 else 0.45
            stock, opts = equity * (1 - opt_share), equity * opt_share
            salary = sal_lvl * np.exp(r.normal(0, 0.08))
            noneq = bonus * r.uniform(0.6, 0.95) if fy >= 2006 else np.nan   # post-2006 format splits cash incentives
            bonus_col = bonus - noneq if fy >= 2006 else bonus
            be_by[(f["gvkey"], fy)] = bonus / equity if equity > 0 else np.nan
            if f["execucomp"]:
                people = [(ceo["ceo_id"], "Chief Executive Officer", 1.0)] + others
                for j, (eid, title, scale) in enumerate(people):
                    row = {"gvkey": f["gvkey"], "year": fy, "execid": eid, "ceoann": "CEO" if j == 0 else np.nan,
                           "title": title, "salary": salary * scale, "bonus": bonus_col * scale,
                           "noneq_incent": noneq * scale,
                           "rstkgrnt": stock * scale if fy <= 2005 else np.nan,
                           "option_awards_blk_value": opts * scale if fy <= 2005 else np.nan,
                           "stock_awards_fv": stock * scale if fy >= 2006 else np.nan,
                           "option_awards_fv": opts * scale if fy >= 2006 else np.nan}
                    row["tdc1"] = (salary + bonus + equity) * scale * r.uniform(1.0, 1.08)
                    exe_rows.append(row)
            else:
                proxy_rows.append({"gvkey": f["gvkey"], "fiscal_year": fy, "ceo_id": ceo["ceo_id"],
                                   "salary_usd": round(salary * 1000, -2), "bonus_usd": round(bonus * 1000, -2),
                                   "stock_awards_usd": round(stock * 1000, -2), "option_awards_usd": round(opts * 1000, -2),
                                   "filing_date": f["fy_end"][fy] + pd.Timedelta(days=int(r.integers(60, 120)))})
    be_vals = np.minimum(np.array([v for v in be_by.values() if np.isfinite(v)]), BE_CAP)
    be_mu, be_sd = float(be_vals.mean()), float(be_vals.std())

    # ---------------- base monthly returns and past-performance dummy ----------------
    load = np.array([f["load"] for f in firms])
    sysret = rf[None, :] + load[:, [0]] * mkt + load[:, [1]] * smb + load[:, [2]] * hml + load[:, [3]] * umd
    zid = r.standard_t(5, size=(nf, nm)) / np.sqrt(5 / 3)
    sig0 = np.array([f["idio"] for f in firms])[:, None] * vol_adj[None, :]
    listed = np.zeros((nf, nm), bool)
    for i, f in enumerate(firms):
        listed[i, f["m0"]:f["m1"] + 1] = True
    g = np.log1p(np.clip((sysret + sig0 * zid) / 100, -0.95, None))
    g[~listed] = np.nan
    r3 = np.full((nf, nm), np.nan)
    r3[:, 2:] = np.expm1(g[:, 2:] + g[:, 1:-1] + g[:, :-2])
    sic3 = np.array([f["sic"] // 10 for f in firms])
    pp_base = np.zeros((nf, nm))
    for grp in np.unique(sic3):
        idx = np.where(sic3 == grp)[0]
        sub = r3[idx]
        ok = np.isfinite(sub)
        cnt = ok.sum(axis=0)
        avg = np.where(cnt > 1, np.where(ok, sub, 0).sum(axis=0) / np.maximum(cnt, 1), np.inf)
        pp_base[idx] = (sub > avg[None, :]).astype(float)

    # ---------------- firm-quarter simulation ----------------
    comp_q, ibes_det, ibes_act, kantar_rows, crsp_rows, seg_rows = [], [], [], [], [], []
    for i, f in enumerate(firms):
        cal = f["cal"]
        n = len(cal)
        fy_arr = cal.fyearq.values
        dd = cal.datadate
        lnta = f["lnta0"] + 0.012 * np.arange(n) + ar(n, 0.9, 0.05, r)
        ta = np.exp(lnta)
        seas = np.array([0.95, 0.98, 1.0, 1.07])[cal.fqtr.values - 1]
        eps_s = ar(n, 0.5, 0.07, r)
        macro = np.array([SALES_YEAR[y] for y in fy_arr])
        yr_rd = np.array([RD_YEAR[y] for y in fy_arr])
        yr_ad = np.array([AD_YEAR[y] for y in fy_arr])
        shares = f["m2b"] * ta[0] / f["price0"] * np.exp(np.cumsum(r.normal(0.005, 0.01, n)))
        anchor_q = f["m2b"] * ta / shares                 # fundamental value per share
        sales_plan = f["sales_ta"] * ta * seas * np.exp(macro + 0.5 * np.r_[0, eps_s[:-1]])
        margin_norm = 1 - f["cogs_s"] - f["oth_s"] - f["m_rd"] * np.exp(yr_rd) - f["m_ad"] * np.exp(yr_ad)
        af_noise = r.normal(0, 0.012, n)
        special = np.where(r.random(n) < 0.12, np.abs(r.normal(0.03, 0.03, n)), 0.0)
        n_an = np.where(np.arange(n) >= 1, r.poisson(f["lam_an"], n), 0)
        fc_noise = [r.normal(0, f["disp"] * anchor_q[t - 1], n_an[t]) if n_an[t] > 0 else np.array([]) for t in range(n)]
        # the manager's yardstick: typical level and spread of this firm's consensus (approximation, first pass)
        pre_n = sales_plan * margin_norm - 0.008 * ta
        af0 = np.where(pre_n > 0, pre_n * (1 - TAX), pre_n) / shares + f["bias"] + af_noise
        cons0 = np.array([np.median(np.round(af0[t] + fc_noise[t], 2)) if n_an[t] > 0 else af0[t] for t in range(n)])
        af_mu, af_sd = cons0.mean(), cons0.std() + 1e-6

        sales, cogs, oth, rd, ad = (np.zeros(n) for _ in range(5))
        lb_rd, lb_ad, eps, street, cons = (np.zeros(n) for _ in range(5))
        plan_rd, plan_ad, wc_level = np.zeros(n), np.zeros(n), 0.0
        act, lct, ocf = np.zeros(n), np.zeros(n), np.zeros(n)
        ream = np.zeros(n, bool)
        fc_first = [np.array([])] * n
        sales_fx, wc_sd = np.zeros(n + 12), np.zeros(n + 12)
        idio_fx, sr_add = np.ones(n + 12), np.zeros(n + 12)
        zafd = (np.log(f["disp"]) - np.log(0.0025)) / 0.7
        for t in range(n):
            fy = int(fy_arr[t])
            ceo = ceo_at(f, dd.iloc[t])
            # anticipated log budget ratios: firm level, persistence to t-4 and year effects (Eqs. 1-2)
            dev_rd = 0.7 * (plan_rd[t - 4] - np.log(f["m_rd"]) - yr_rd[t - 4]) if t >= 4 else r.normal(0, 0.08)
            base_rd = np.log(f["m_rd"]) + yr_rd[t] + dev_rd
            base_ad = -np.inf
            if f["adv"]:
                dev_ad = 0.5 * (plan_ad[t - 4] - np.log(f["m_ad"]) - yr_ad[t - 4]) if t >= 4 else r.normal(0, 0.15)
                base_ad = np.log(f["m_ad"]) + yr_ad[t] + dev_ad
            # analysts' forecasts for t, issued right after the t-1 release: they know the planned budgets
            # and any sales dip already under way, but not the manager's reaction to their own forecast
            pre_a = (sales_plan[t] * (np.exp(sales_fx[t]) * (1 - f["cogs_s"]) - f["oth_s"] - np.exp(base_rd)
                                      - np.exp(base_ad)) - 0.008 * ta[t])
            af_lat = (pre_a * (1 - TAX) if pre_a > 0 else pre_a) / shares[t] + f["bias"] + af_noise[t]
            if n_an[t] > 0:
                fc_first[t] = np.round(af_lat + fc_noise[t], 2)
                cons[t] = float(np.median(fc_first[t]))
            else:
                cons[t] = round(af_lat, 2)
            sales[t] = f["sales_ta"] * ta[t] * seas[t] * np.exp(macro[t] + eps_s[t] + sales_fx[t])
            cogs[t] = sales[t] * f["cogs_s"] * np.exp(r.normal(0, 0.02))
            oth[t] = sales_plan[t] * f["oth_s"] * np.exp(r.normal(0, 0.04))
            # moderators of the response to the consensus forecast
            be = be_by.get((f["gvkey"], fy), np.nan)
            zbe = ((min(be, BE_CAP) if np.isfinite(be) else BE_CAP) - be_mu) / be_sd
            mri = (oth[t - 1] + rd[t - 1] + ad[t - 1]) / ta[t - 1] if t >= 1 else 0.064
            zmri = (mri - 0.064) / 0.025
            theta = max(0.0, f["theta"] + MOD["BE"] * zbe + MOD["OFE"] * ceo["ofe"] + MOD["TFE"] * ceo["tfe"]
                        + MOD["MRI"] * zmri + MOD["AFD"] * zafd)
            zaf = float(np.clip((cons[t] - af_mu) / af_sd, -3, 3))
            zocf = (ocf[t - 1] / ta[t - 1] - 0.015) / 0.02 if t >= 1 else 0.0
            pp = pp_base[i, mpos(dd.iloc[t - 1])] if t >= 1 else 0.5
            e_rd, e_ad = r.normal(0, 0.09), r.normal(0, 0.22)
            plan_rd[t], plan_ad[t] = base_rd + e_rd, base_ad + e_ad     # next year's budgets build on the plan
            u_rd = e_rd - K_AF_RD * theta * zaf + K_OCF_RD * zocf + K_PP_RD * (pp - 0.5)
            u_ad = e_ad - K_AF_AD * theta * zaf + K_OCF_AD * zocf
            rd0 = sales_plan[t] * np.exp(base_rd + u_rd)
            ad0 = sales_plan[t] * np.exp(base_ad + u_ad) if f["adv"] else 0.0
            other = r.normal(0, 0.002) * ta[t]
            pre0 = sales[t] - cogs[t] - oth[t] - rd0 - ad0 - 0.008 * ta[t] + other
            street0 = (pre0 * (1 - TAX) if pre0 > 0 else pre0) / shares[t] + special[t]
            gap = cons[t] - street0
            extra = 0.0
            if 0 < gap < GAP_WINDOW and r.random() < min(0.9, 0.35 * theta):   # quarter-end cut to close the gap
                extra = min(gap * shares[t] / (1 - TAX) * r.uniform(1.0, 1.3), 0.25 * (rd0 + ad0))
            w_rd = rd0 / (rd0 + ad0)
            rd[t], ad[t] = rd0 - extra * w_rd, ad0 - extra * (1 - w_rd)
            lb_rd[t] = np.log(rd[t] / sales_plan[t])
            lb_ad[t] = np.log(ad[t] / sales_plan[t]) if f["adv"] else 0.0
            pre = pre0 + extra
            eps[t] = (pre * (1 - TAX) if pre > 0 else pre) / shares[t]
            street[t] = eps[t] + special[t]
            wc_level += r.normal(0, wc_sd[t]) * ta[t]                   # lasting working-capital disruptions
            act[t] = f["ca_ta"] * ta[t] * np.exp(r.normal(0, 0.01)) + wc_level
            lct[t] = f["cl_ta"] * ta[t] * np.exp(r.normal(0, 0.01))
            dwc = (act[t] - lct[t]) - (act[t - 1] - lct[t - 1]) if t >= 1 else 0.0
            ocf[t] = sales[t] - cogs[t] - oth[t] - rd[t] - ad[t] - dwc
            # real activity management: meet/beat the consensus AND an unanticipated budget decrease
            cut = (lb_rd[t] - base_rd < 0) or (f["adv"] and lb_ad[t] - base_ad < 0)
            if round(street[t], 2) >= round(cons[t], 2) and cut:
                ream[t] = True
                for L, v in SALES_PATH.items():
                    sales_fx[t + L] += v
                for L, v in WC_SHOCK.items():
                    wc_sd[t + L] = max(wc_sd[t + L], v)
                for L, v in IDIO_MULT.items():
                    idio_fx[t + L] *= v
                for L, v in SR_PATH.items():
                    sr_add[t + L] += v
        _TRUTH.append(pd.DataFrame({"gvkey": f["gvkey"], "datadate": dd, "ream": ream, "cons": cons,
                                    "street": street, "theta_f": f["theta"]}))

        # ---------------- monthly returns and prices ----------------
        m0, m1 = f["m0"], f["m1"]
        mm = np.arange(m0, m1 + 1)
        qpos = np.array([mpos(d) for d in dd])
        q_of_m = np.searchsorted(qpos, mm, side="left")
        inq = (q_of_m < n) & (mm >= qpos[np.minimum(q_of_m, n - 1)] - 2)
        fx = np.where(inq, idio_fx[np.minimum(q_of_m, n - 1)], 1.0)
        qq = np.clip(q_of_m, 0, n - 1)
        anchor = anchor_q[qq]
        news = np.zeros(len(mm))
        rdq = dd + pd.to_timedelta(r.integers(20, 46, n), unit="D")
        for t in range(n):
            am = mpos(rdq.iloc[t]) if (rdq.iloc[t] + pd.offsets.MonthEnd(0)) in mpos_d else -1
            if m0 <= am <= m1:
                news[am - m0] += ERC * (street[t] - cons[t]) / anchor[am - m0]
            news[qpos[t] - m0] += sr_add[t]
        ret = np.zeros(len(mm))
        logp = np.log(anchor[0]) + r.normal(0, 0.2)
        price = np.zeros(len(mm))
        for j, m in enumerate(mm):
            pull = -3.0 * (logp - np.log(anchor[j]))      # percent per month, keeps prices near fundamentals
            ret[j] = np.clip(sysret[i, m] + sig0[i, m] * fx[j] * zid[i, m] + pull + news[j], -80, 250)
            logp += np.log1p(ret[j] / 100)
            price[j] = np.exp(logp)
        prccq = price[qpos - m0]

        # ---------------- Compustat quarterly ----------------
        ocf_cfs = (ocf + 0.008 * ta) * np.exp(r.normal(0, 0.05, n))
        comp_q.append(pd.DataFrame({
            "gvkey": f["gvkey"], "datadate": dd, "fyearq": cal.fyearq, "fqtr": cal.fqtr, "fyr": f["fyr"],
            "rdq": rdq, "saleq": sales, "cogsq": cogs, "xsgaq": oth + rd + ad, "xrdq": rd,
            "niq": eps * shares, "epspxq": np.round(eps, 2), "cshoq": shares, "prccq": prccq,
            "atq": ta, "actq": act, "lctq": lct,
            "dlttq": ta * float(r.uniform(0, 0.25)) * np.exp(r.normal(0, 0.05, n)),
            "dlcq": ta * float(r.uniform(0, 0.05)) * np.exp(r.normal(0, 0.2, n)),
            "ceqq": ta * float(r.uniform(0.45, 0.75)) * np.exp(r.normal(0, 0.03, n)),
            "oancfy": pd.Series(ocf_cfs).groupby(cal.fyearq.values).cumsum().values,
        }))

        # ---------------- I/B/E/S ----------------
        shift = r.choice([0] * 17 + [1, 1, -1], n)
        for t in range(n):
            ibes_act.append((f["ticker"], dd.iloc[t], "QTR", rdq.iloc[t] + pd.Timedelta(days=int(shift[t])),
                             round(float(street[t]), 2)))
            disp_abs = f["disp"] * anchor_q[t - 1] if t >= 1 else 0.0
            for a, first in enumerate(fc_first[t]):
                aid = f"A{(f['num'] * 7 + a * 131) % 9973:05d}"
                broker = f"B{(f['num'] + a * 17) % 211:04d}"
                d0 = rdq.iloc[t - 1] + pd.Timedelta(days=int(r.integers(0, 7)))
                ibes_det.append((f["ticker"], broker, aid, 6, dd.iloc[t], d0, float(first)))
                if t >= 2 and r.random() < 0.15:     # older forecast for quarter t made a quarter earlier (FPI 7)
                    d_early = rdq.iloc[t - 2] + pd.Timedelta(days=int(r.integers(1, 50)))
                    ibes_det.append((f["ticker"], broker, aid, 7, dd.iloc[t], d_early,
                                     round(float(first + 0.02 + r.normal(0, disp_abs)), 2)))
                if r.random() < 0.30:                # a revision during the quarter
                    span_days = max(12, (rdq.iloc[t] - rdq.iloc[t - 1]).days - 3)
                    d1 = rdq.iloc[t - 1] + pd.Timedelta(days=int(r.integers(9, span_days)))
                    rev = first + 0.5 * (street[t] - first) - 0.002 + r.normal(0, 0.5 * disp_abs)
                    ibes_det.append((f["ticker"], broker, aid, 6, dd.iloc[t], d1, round(float(rev), 2)))

        # ---------------- Kantar (calendar quarters, wide by media type) ----------------
        if f["adv"]:
            chosen = np.sort(r.choice(len(MEDIA), int(r.integers(2, 6)), replace=False))
            mix = r.dirichlet(np.ones(len(chosen)) * 1.5)
            spend_m = {}
            for t in range(n):
                for j in range(3):
                    mo = months[qpos[t] - j]
                    spend_m[mo] = spend_m.get(mo, 0.0) + ad[t] * f["measured"] / 3
            by_q = {}
            for mo in sorted(spend_m):
                key = f"{mo.year}Q{(mo.month - 1) // 3 + 1}"
                by_q[key] = by_q.get(key, 0.0) + spend_m[mo]
            for key in sorted(by_q):
                vals = by_q[key] * mix * np.exp(r.normal(0, 0.15, len(chosen))) * 1000    # USD thousands
                vals = np.where(vals < 5, 0.0, vals)
                if vals.sum() == 0:
                    continue
                row = {"parent": f"Firm {f['num']:04d} {KANTAR_SUFFIX[f['num'] % len(KANTAR_SUFFIX)]}", "quarter": key}
                row.update({m: 0.0 for m in MEDIA})
                row.update({MEDIA[c]: float(v) for c, v in zip(chosen, vals)})
                kantar_rows.append(row)

        # ---------------- segments (annual) ----------------
        fy_rows = cal[cal.fqtr == 4]
        n_seg = int(r.choice([1, 1, 2, 2, 3]))
        seg_sics = [f["sic"]] + [int(x) for x in r.choice(SIC_SEG_MFG, n_seg - 1)]
        nonmfg_years = set()
        if f["type"] == "nonmfg":
            ys = sorted(int(y) for y in fy_rows.fyearq)
            if ys:
                nonmfg_years = set(ys[int(r.integers(0, max(1, len(ys) - 1))):]) if r.random() < 0.6 else set(ys)
        for _, row in fy_rows.iterrows():
            fy = int(row.fyearq)
            annual = float(sales[(cal.fyearq == fy).values].sum())
            sics = seg_sics + ([int(r.choice(SIC_NONMFG))] if fy in nonmfg_years else [])
            w = r.dirichlet(np.ones(len(sics)) * 3)
            for j, sc in enumerate(sics):
                seg_rows.append({"gvkey": f["gvkey"], "datadate": row.datadate, "stype": "BUSSEG", "sid": j + 1,
                                 "snms": f"Segment {j + 1}", "sics1": sc, "sales": annual * w[j] * r.uniform(1.0, 1.04)})
            dom = r.uniform(0.4, 0.8)
            for j, (reg, share) in enumerate([("United States", dom), ("Foreign", 1 - dom)]):
                seg_rows.append({"gvkey": f["gvkey"], "datadate": row.datadate, "stype": "GEOSEG", "sid": j + 1,
                                 "snms": reg, "sics1": np.nan, "sales": annual * share})

        # ---------------- CRSP monthly ----------------
        prc = price.copy()
        neg = r.random(len(prc)) < (0.10 if f["lnta0"] < 3 else 0.01)    # bid/ask midpoints are negative
        prc[neg] = -prc[neg]
        miss = r.random(len(prc)) < 0.003
        q_sh = np.minimum(q_of_m, n - 1)
        for j, m in enumerate(mm):
            crsp_rows.append((f["permno"], months[m], np.nan if miss[j] else ret[j] / 100, prc[j], shares[q_sh[j]] * 1000))

    # ---------------- private advertisers (not in Compustat) ----------------
    for k in range(N_PRIVATE_ADV):
        lvl = np.exp(r.normal(np.log(800), 1.0))
        chosen = np.sort(r.choice(len(MEDIA), int(r.integers(1, 4)), replace=False))
        for y in range(1999, 2011):
            for qq in range(1, 5):
                vals = lvl * r.dirichlet(np.ones(len(chosen))) * np.exp(r.normal(0, 0.3))
                row = {"parent": f"Firm {nf + 1 + k:04d} {KANTAR_SUFFIX[k % len(KANTAR_SUFFIX)]}", "quarter": f"{y}Q{qq}"}
                row.update({m: 0.0 for m in MEDIA})
                row.update({MEDIA[c]: float(v) for c, v in zip(chosen, vals)})
                kantar_rows.append(row)

    # ---------------- assemble tables ----------------
    company = pd.DataFrame([{
        "gvkey": f["gvkey"], "conm": f"FIRM {f['num']:04d} {LEGAL[(f['num'] * 3) % len(LEGAL)]}", "sic": f["sic"],
        "ipodate": (months[f["m0"]] - pd.offsets.MonthBegin(1)).strftime("%Y-%m-%d") if f["span"][0] > 0 else np.nan}
        for f in firms]).sort_values("gvkey").reset_index(drop=True)

    cq = pd.concat(comp_q, ignore_index=True)
    for col, rate in [("xrdq", 0.01), ("xsgaq", 0.01), ("cogsq", 0.005), ("actq", 0.01), ("lctq", 0.01),
                      ("prccq", 0.01), ("oancfy", 0.02), ("dlcq", 0.05)]:
        cq.loc[r.random(len(cq)) < rate, col] = np.nan
    cq = cq.sort_values(["gvkey", "datadate"]).reset_index(drop=True)
    for c in ["datadate", "rdq"]:
        cq[c] = pd.to_datetime(cq[c]).dt.strftime("%Y-%m-%d")

    det = pd.DataFrame(ibes_det, columns=["ticker", "estimator", "analys", "fpi", "fpedats", "anndats", "value"])
    det = det.drop_duplicates(["ticker", "analys", "fpi", "fpedats", "anndats"], keep="last")
    for c in ["fpedats", "anndats"]:
        det[c] = pd.to_datetime(det[c]).dt.strftime("%Y-%m-%d")
    det = det.sort_values(["ticker", "fpedats", "anndats", "analys", "fpi"]).reset_index(drop=True)
    acts = pd.DataFrame(ibes_act, columns=["ticker", "pends", "pdicity", "anndats", "value"])
    for c in ["pends", "anndats"]:
        acts[c] = pd.to_datetime(acts[c]).dt.strftime("%Y-%m-%d")
    acts = acts.sort_values(["ticker", "pends"]).reset_index(drop=True)

    kantar = pd.DataFrame(kantar_rows)
    kantar = kantar[kantar.quarter.str[:4].astype(int).between(1999, 2010)]
    kantar = kantar.sort_values(["parent", "quarter"]).reset_index(drop=True)

    seg = pd.DataFrame(seg_rows)
    seg["datadate"] = pd.to_datetime(seg["datadate"]).dt.strftime("%Y-%m-%d")
    seg["sics1"] = seg["sics1"].astype("Int64")
    seg = seg.sort_values(["gvkey", "datadate", "stype", "sid"]).reset_index(drop=True)

    crsp = pd.DataFrame(crsp_rows, columns=["permno", "date", "ret", "prc", "shrout"])
    crsp["date"] = pd.to_datetime(crsp["date"]).dt.strftime("%Y-%m-%d")
    crsp = crsp.sort_values(["permno", "date"]).reset_index(drop=True)

    ccm = pd.DataFrame([{
        "gvkey": f["gvkey"], "lpermno": f["permno"], "linktype": "LC" if f["num"] % 5 else "LU", "linkprim": "P",
        "linkdt": (months[f["m0"]] - pd.offsets.MonthBegin(1)).strftime("%Y-%m-%d") if f["span"][0] > 0 else "1990-01-01",
        "linkenddt": np.nan if f["span"][1] == 39 else months[f["m1"]].strftime("%Y-%m-%d")}
        for f in firms]).sort_values("gvkey").reset_index(drop=True)
    il = pd.DataFrame([{
        "ticker": f["ticker"], "permno": f["permno"], "sdate": months[f["m0"]].strftime("%Y-%m-%d"),
        "edate": months[f["m1"]].strftime("%Y-%m-%d"), "score": 1 if f["num"] % 13 else 2}
        for f in firms]).sort_values("ticker").reset_index(drop=True)

    exe = pd.DataFrame(exe_rows)[["gvkey", "year", "execid", "ceoann", "title", "salary", "bonus", "noneq_incent",
                                  "rstkgrnt", "option_awards_blk_value", "stock_awards_fv", "option_awards_fv", "tdc1"]]
    exe = exe.sort_values(["gvkey", "year", "execid"]).reset_index(drop=True)
    prox = pd.DataFrame(proxy_rows)
    prox["filing_date"] = pd.to_datetime(prox["filing_date"]).dt.strftime("%Y-%m-%d")
    prox = prox.sort_values(["gvkey", "fiscal_year"]).reset_index(drop=True)
    bios = pd.DataFrame(bio_rows)
    for c in ["ceo_start", "ceo_end"]:
        bios[c] = pd.to_datetime(bios[c]).dt.strftime("%Y-%m-%d")
    bios = bios.sort_values(["gvkey", "ceo_start"]).reset_index(drop=True)

    ff = pd.DataFrame({"date": months.strftime("%Y-%m-%d"), "mkt_rf": mkt, "smb": smb, "hml": hml, "rf": rf, "umd": umd})

    return {
        "compustat_company.csv": company,
        "compustat_quarterly.csv": cq,
        "compustat_segments.csv": seg,
        "ibes_detail.csv": det,
        "ibes_actuals.csv": acts,
        "ibes_crsp_link.csv": il,
        "ccm_link.csv": ccm,
        "crsp_monthly.csv": crsp,
        "ff_factors_monthly.csv": ff,
        "execucomp_annual.csv": exe,
        "proxy_comp_handcollected.csv": prox,
        "ceo_bios.csv": bios,
        "kantar_ad_spend.csv": kantar,
    }


# --------------------------------------------------------------------------- #
# 4. Codebook
# --------------------------------------------------------------------------- #
USD_M = "USD millions"
MEDIA_LABEL = {"network_tv": "network television", "cable_tv": "cable television", "spot_tv": "spot (local) television",
               "magazines": "magazines", "newspapers": "newspapers", "internet_display": "internet display",
               "radio": "radio", "outdoor": "outdoor"}
CODEBOOK = {
    "compustat_company.csv": {
        "description": "Header record of every firm in the extract (technology manufacturers plus some firms just outside the SIC range).",
        "mimics": "Compustat company file",
        "unit": "firm",
        "key": ["gvkey"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "conm": "Company name (Compustat spelling)",
            "sic": "Header four-digit SIC code",
            "ipodate": "IPO date (blank if listed before the extract starts)",
        },
    },
    "compustat_quarterly.csv": {
        "description": "Fiscal-quarter income-statement and balance-sheet items, fiscal years 2000-2009.",
        "mimics": "Compustat Fundamentals Quarterly (fundq)",
        "unit": "firm-fiscal quarter",
        "key": ["gvkey", "datadate"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "datadate": "Fiscal quarter-end date",
            "fyearq": "Fiscal year (fiscal years ending January-May belong to the previous calendar year)",
            "fqtr": {"desc": "Fiscal quarter", "values": "1-4"},
            "fyr": {"desc": "Fiscal year-end month", "values": "1-12"},
            "rdq": "Report date of quarterly earnings",
            "saleq": ("Net sales", USD_M),
            "cogsq": ("Cost of goods sold", USD_M),
            "xsgaq": ("Selling, general and administrative expense; INCLUDES R&D and advertising, as in Compustat", USD_M),
            "xrdq": ("Research and development expense", USD_M),
            "niq": ("Net income", USD_M),
            "epspxq": ("EPS (basic) excluding extraordinary items, GAAP basis", "USD per share"),
            "cshoq": ("Common shares outstanding", "millions"),
            "prccq": ("Share price at quarter end", "USD"),
            "atq": ("Total assets", USD_M),
            "actq": ("Current assets", USD_M),
            "lctq": ("Current liabilities", USD_M),
            "dlttq": ("Long-term debt", USD_M),
            "dlcq": ("Debt in current liabilities", USD_M),
            "ceqq": ("Common equity", USD_M),
            "oancfy": ("Net cash flow from operating activities (cash-flow statement), YEAR-TO-DATE", USD_M),
        },
    },
    "compustat_segments.csv": {
        "description": "Business and geographic segments reported in each annual report.",
        "mimics": "Compustat Segments (historical segments file)",
        "unit": "firm-fiscal year-segment",
        "key": ["gvkey", "datadate", "stype", "sid"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "datadate": "Fiscal year-end date",
            "stype": {"desc": "Segment type", "values": "BUSSEG = business segment, GEOSEG = geographic segment"},
            "sid": "Segment identifier within firm, year and type",
            "snms": "Segment name",
            "sics1": "Primary SIC code of the business segment (blank for geographic segments)",
            "sales": ("Segment sales (business segments can include intersegment sales)", USD_M),
        },
    },
    "ibes_detail.csv": {
        "description": "Every individual quarterly EPS forecast: one row per analyst, target quarter, forecast period and forecast date.",
        "mimics": "I/B/E/S Detail History (unadjusted), quarterly EPS",
        "unit": "analyst forecast",
        "key": ["ticker", "analys", "fpi", "fpedats", "anndats"],
        "columns": {
            "ticker": "Synthetic I/B/E/S ticker",
            "estimator": "Brokerage code",
            "analys": "Analyst code",
            "fpi": {"desc": "Forecast period indicator", "values": "6 = next quarter to be reported, 7 = the quarter after"},
            "fpedats": "End date of the fiscal quarter being forecast",
            "anndats": "Date the forecast was issued",
            "value": ("Forecast EPS", "USD per share"),
        },
    },
    "ibes_actuals.csv": {
        "description": "Actual quarterly EPS on the I/B/E/S ('street') basis with the announcement date.",
        "mimics": "I/B/E/S Actuals (unadjusted)",
        "unit": "firm-fiscal quarter",
        "key": ["ticker", "pends"],
        "columns": {
            "ticker": "Synthetic I/B/E/S ticker",
            "pends": "Fiscal period end date",
            "pdicity": {"desc": "Periodicity", "values": "QTR"},
            "anndats": "Announcement date of the actual (can differ by a day from Compustat rdq)",
            "value": ("Actual EPS on the street basis (excludes some special items, so can differ from Compustat GAAP EPS)",
                      "USD per share"),
        },
    },
    "ibes_crsp_link.csv": {
        "description": "Map from I/B/E/S tickers to CRSP permnos with a match-quality score.",
        "mimics": "WRDS I/B/E/S-CRSP link table",
        "unit": "ticker-permno link",
        "key": ["ticker", "permno"],
        "columns": {
            "ticker": "Synthetic I/B/E/S ticker",
            "permno": "Synthetic CRSP permno",
            "sdate": "First date of the match",
            "edate": "Last date of the match",
            "score": {"desc": "Match quality", "values": "1 = best (identifiers and names agree), 2 = good (simplified; "
                                                          "the real WRDS link table runs from 0 = best to 6)"},
        },
    },
    "ccm_link.csv": {
        "description": "Links between Compustat gvkeys and CRSP permnos.",
        "mimics": "CRSP/Compustat Merged link history",
        "unit": "link period",
        "key": ["gvkey", "lpermno"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "lpermno": "Linked CRSP permno",
            "linktype": {"desc": "Link type", "values": "LC, LU"},
            "linkprim": {"desc": "Primary-link flag", "values": "P"},
            "linkdt": "First date of the link",
            "linkenddt": "Last date of the link (blank = still active at the end of the data)",
        },
    },
    "crsp_monthly.csv": {
        "description": "Monthly returns, prices and shares outstanding, 1998-2010 (monthly instead of the paper's daily data; see README).",
        "mimics": "CRSP monthly stock file (msf)",
        "unit": "security-month",
        "key": ["permno", "date"],
        "columns": {
            "permno": "Synthetic CRSP permno",
            "date": "Month-end date",
            "ret": ("Monthly holding-period return", "decimal"),
            "prc": ("Month-end price; NEGATIVE when it is a bid/ask midpoint", "USD"),
            "shrout": ("Shares outstanding", "thousands"),
        },
    },
    "ff_factors_monthly.csv": {
        "description": "Monthly Fama-French and momentum factors.",
        "mimics": "Kenneth French data library, monthly factors",
        "unit": "month",
        "key": ["date"],
        "columns": {
            "date": "Month-end date",
            "mkt_rf": ("Market excess return", "percent"),
            "smb": ("Size factor", "percent"),
            "hml": ("Value factor", "percent"),
            "rf": ("One-month T-bill return", "percent"),
            "umd": ("Momentum factor", "percent"),
        },
    },
    "execucomp_annual.csv": {
        "description": "Annual pay of the five highest-paid executives of firms covered by ExecuComp; the reporting format changed in fiscal 2006.",
        "mimics": "ExecuComp Annual Compensation (anncomp)",
        "unit": "executive-fiscal year",
        "key": ["gvkey", "year", "execid"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "year": "Fiscal year",
            "execid": "Synthetic executive identifier (CEOs match ceo_bios.ceo_id)",
            "ceoann": "'CEO' for the executive who was CEO at fiscal year end, blank otherwise",
            "title": "Generic job title",
            "salary": ("Salary", "USD thousands"),
            "bonus": ("Bonus (from 2006 only the discretionary part)", "USD thousands"),
            "noneq_incent": ("Non-equity incentive plan pay (2006 onward only)", "USD thousands"),
            "rstkgrnt": ("Restricted stock granted (up to 2005 only)", "USD thousands"),
            "option_awards_blk_value": ("Options granted, Black-Scholes value (up to 2005 only)", "USD thousands"),
            "stock_awards_fv": ("Stock awards, grant-date fair value (2006 onward only)", "USD thousands"),
            "option_awards_fv": ("Option awards, grant-date fair value (2006 onward only)", "USD thousands"),
            "tdc1": ("Total compensation", "USD thousands"),
        },
    },
    "proxy_comp_handcollected.csv": {
        "description": "CEO pay hand-collected from proxy statements for firms that ExecuComp does not cover.",
        "mimics": "SEC DEF 14A summary compensation tables (hand-collected)",
        "unit": "firm-fiscal year (CEO only)",
        "key": ["gvkey", "fiscal_year"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "fiscal_year": "Fiscal year",
            "ceo_id": "Synthetic CEO identifier (matches ceo_bios.ceo_id)",
            "salary_usd": ("Salary", "USD (not thousands)"),
            "bonus_usd": ("Cash bonus including performance-based cash pay", "USD"),
            "stock_awards_usd": ("Stock awards", "USD"),
            "option_awards_usd": ("Option awards", "USD"),
            "filing_date": "Proxy filing date",
        },
    },
    "ceo_bios.csv": {
        "description": "One row per CEO spell active in 2000-2009, with a synthetic biography to be keyword-coded.",
        "mimics": "CEO biographies from 10-K, DEF 14A and Capital IQ",
        "unit": "CEO spell",
        "key": ["ceo_id"],
        "columns": {
            "ceo_id": "Synthetic CEO identifier (X... = firm covered by ExecuComp, H... = hand-collected)",
            "gvkey": "Synthetic Compustat-style firm key",
            "ceo_start": "Date the executive became CEO",
            "ceo_end": "Last day as CEO (blank = still CEO at the end of the data)",
            "bio_source": "Where the biography was found",
            "bio_text": "Biography text (synthetic; no names)",
        },
    },
    "kantar_ad_spend.csv": {
        "description": "Measured-media advertising spend by parent company and CALENDAR quarter, one column per media type; quarters without measured spend are absent.",
        "mimics": "Kantar Media (Ad$pender-style) quarterly report",
        "unit": "parent company-calendar quarter",
        "key": ["parent", "quarter"],
        "columns": {
            "parent": "Parent-company name as spelled by the ad tracker",
            "quarter": "Calendar quarter (YYYYQn)",
            **{m: (f"Estimated spend in {MEDIA_LABEL[m]}", "USD thousands") for m in MEDIA},
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    files = build(r)
    dec = {"crsp_monthly.csv": {"ret": 5, "prc": 3, "shrout": 0}, "ff_factors_monthly.csv": 3,
           "compustat_quarterly.csv": 3, "compustat_segments.csv": 2, "ibes_detail.csv": 2, "ibes_actuals.csv": 2,
           "execucomp_annual.csv": 1, "proxy_comp_handcollected.csv": 0, "kantar_ad_spend.csv": 1}
    for name, df in files.items():
        ms.save_csv(df, DATA_DIR, name, decimals=dec.get(name, 3))
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
