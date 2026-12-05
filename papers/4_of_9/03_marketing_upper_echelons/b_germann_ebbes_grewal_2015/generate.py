"""
Synthetic raw data for:
    Germann, F., Ebbes, P., & Grewal, R. (2015), "The Chief Marketing Officer Matters!"
    Journal of Marketing, 79(3), 1-22.

What the methodology section describes (paraphrased; page/table references to the paper):
    - Compustat for all listed firms: the screen (sales of at least $250M in 2002, firms reporting
      both R&D and advertising), Tobin's q, ROA, sales growth, employees; every ratio is taken
      relative to the median of its two-digit SIC industry, and market concentration is an
      industry HHI (Table 1; pp. 3, 11; Table 3 notes)
                                                    -> data/compustat_company.csv
                                                    -> data/compustat_funda_annual.csv
    - Compustat Segments: all primary two-digit SIC codes in which a sample firm operates, year by
      year, for the peer-CMO-prevalence instrument (p. 8, fn. 8); diversification follows
      Nath and Mahajan (p. 11)                      -> data/compustat_segments.csv
    - Executive officers listed in 10-Ks and proxy statements (EDGAR): CMO presence (an officer
      whose title contains "marketing", p. 3) and COO presence (p. 11)
                                                    -> data/tmt_officer_listings.csv
    - CEO information from proxy statements, Bloomberg and Capital IQ: CEO tenure and outsider
      CEO (p. 11)                                   -> data/ceo_profiles.csv
    - Corporate branding coded as in Nath and Mahajan (p. 11)
                                                    -> data/branding_codes.csv
    - CRSP monthly returns, the CRSP-Compustat link and the Fama-French/momentum factors for the
      calendar-time portfolio behind Jensen's alpha (pp. 14-16)
                                                    -> data/crsp_monthly.csv, data/ccm_link.csv,
                                                       data/ff3_factors_monthly.csv,
                                                       data/momentum_factor_monthly.csv

Run from anywhere:
    python generate.py
It writes data/*.csv, data/codebook.csv and DATA_DICTIONARY.md next to this file.
"""
from __future__ import annotations

import calendar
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

TITLE = "Germann, Ebbes & Grewal (2015), The Chief Marketing Officer Matters!"
SEED = 313
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants (paper references; everything marked "assumed" is ours)
# --------------------------------------------------------------------------- #
FUNDA_YEARS = list(range(1999, 2012))  # 1999 is needed for q(t-1) and 2000 sales growth
YEARS = list(range(2000, 2012))        # 12-year window 2000-2011 (Table 1; p. 11)
SALES_SCREEN = 250.0                   # sales of at least $250M in 2002 (Table 1)
NM_IND = (73, 35, 36, 28, 38, 30, 34, 25, 26, 33)  # Nath & Mahajan's industries (their fn. 7)
ADDED_IND = (20, 37, 39)               # industries named on p. 11 as excluded by N&M (assumed: only these)
TECH = (73, 35, 36, 38, 28)

# Sample sizes (Table 1): Sample 1 = 123 firms x 5 years = 615; Sample 2 = 155 x 5 = 775;
# Sample 3 = 1,258 and Sample 4 = 1,604 firm-years in 2000-2011. Post-2004 complete firm-years:
POST_TARGET = {"nm": 1258 - 615, "added": 1604 - 1258 - 32 * 5}

# sic2: (label, n_sample, n_near_miss, n_large_nonreporters, n_other, rd_ref, ad_ref, q_mult,
#        roa_adj_shift, hhi_target, sic4 list, related two-digit codes for other segments)
# Firm counts by industry are assumed (the split is in the paper's Web Appendix, Tables WA1-WA2);
# the totals (123 + 32 = 155) are from Table 1.
IND = {
    73: ("Business services", 26, 6, 18, 230, 0.14, 0.015, 1.30, 0.03, 0.018,
         [7372, 7373, 7370, 7371, 7374, 7379, 7389], [35, 36, 38, 48, 87, 27, 82, 78, 70, 59, 72, 79]),
    35: ("Industrial machinery and equipment", 24, 5, 16, 180, 0.06, 0.008, 1.05, 0.01, 0.030,
         [3571, 3572, 3576, 3577, 3559, 3561, 3585, 3550], [36, 38, 73, 34, 50, 33, 37, 87]),
    36: ("Electrical and electronic equipment", 20, 5, 14, 200, 0.10, 0.009, 1.15, 0.02, 0.028,
         [3674, 3661, 3663, 3679, 3672, 3630, 3690], [35, 38, 73, 48, 37, 50, 34, 87]),
    28: ("Chemicals and allied products", 20, 5, 16, 280, 0.28, 0.020, 1.45, 0.04, 0.021,
         [2834, 2836, 2835, 2821, 2851, 2844, 2860], [20, 38, 51, 87, 30, 29, 80, 26, 13, 49]),
    38: ("Instruments and related products", 15, 4, 10, 170, 0.11, 0.012, 1.30, 0.02, 0.021,
         [3841, 3845, 3826, 3829, 3861, 3842, 3823], [36, 35, 28, 73, 50, 80, 87, 39]),
    30: ("Rubber and miscellaneous plastic products", 5, 1, 4, 45, 0.020, 0.012, 0.85, 0.00, 0.050,
         [3089, 3081, 3011, 3060], [28, 26, 39, 34, 50, 37]),
    34: ("Fabricated metal products", 5, 1, 4, 50, 0.015, 0.008, 0.85, 0.00, 0.040,
         [3490, 3420, 3411, 3440], [35, 33, 37, 30, 50, 15]),
    25: ("Furniture and fixtures", 4, 1, 2, 25, 0.015, 0.020, 0.90, 0.00, 0.120,
         [2520, 2511, 2531], [24, 34, 39, 50, 26, 57]),
    26: ("Paper and allied products", 2, 1, 3, 30, 0.012, 0.010, 0.80, 0.00, 0.140,
         [2621, 2650, 2670], [27, 28, 30, 24, 51, 8]),
    33: ("Primary metal industries", 2, 1, 4, 40, 0.010, 0.004, 0.75, 0.00, 0.100,
         [3312, 3350, 3360], [34, 35, 36, 50, 37, 10]),
    20: ("Food and kindred products", 14, 4, 12, 85, 0.010, 0.035, 1.00, -0.01, 0.040,
         [2000, 2030, 2040, 2060, 2080, 2090, 2070], [51, 28, 54, 58, 21, 2, 9, 26, 53]),
    37: ("Transportation equipment", 11, 3, 10, 65, 0.025, 0.008, 0.85, 0.00, 0.160,
         [3711, 3714, 3720, 3724, 3728, 3760, 3716], [35, 36, 34, 38, 75, 33, 45, 47, 40]),
    39: ("Miscellaneous manufacturing industries", 7, 2, 3, 40, 0.025, 0.040, 0.95, 0.00, 0.080,
         [3949, 3944, 3911, 3990, 3931], [30, 50, 59, 27, 38, 23, 25]),
}

# Year paths of the (assumed) industry medians and of the market
Q_MED = {1999: 2.10, 2000: 1.80, 2001: 1.45, 2002: 1.15, 2003: 1.40, 2004: 1.50, 2005: 1.45,
         2006: 1.50, 2007: 1.45, 2008: 0.95, 2009: 1.15, 2010: 1.30, 2011: 1.20}
TECH_Q_BUBBLE = {1999: 1.45, 2000: 1.25, 2001: 1.05}
ROA_MED = {1999: 0.02, 2000: 0.01, 2001: -0.02, 2002: -0.02, 2003: 0.01, 2004: 0.02, 2005: 0.03,
           2006: 0.03, 2007: 0.03, 2008: -0.01, 2009: 0.00, 2010: 0.03, 2011: 0.03}
GROWTH_MED = {1999: 0.08, 2000: 0.12, 2001: -0.04, 2002: -0.02, 2003: 0.05, 2004: 0.10, 2005: 0.09,
              2006: 0.10, 2007: 0.09, 2008: 0.03, 2009: -0.10, 2010: 0.10, 2011: 0.08}
TECH_GROWTH_SHIFT = {1999: 0.04, 2000: 0.08, 2001: -0.10, 2002: -0.06}
MKT_ANNUAL = {1999: 0.20, 2000: -0.11, 2001: -0.13, 2002: -0.22, 2003: 0.29, 2004: 0.11, 2005: 0.06,
              2006: 0.15, 2007: 0.05, 2008: -0.38, 2009: 0.28, 2010: 0.17, 2011: 0.00}
RF_ANNUAL = {1999: 4.7, 2000: 5.8, 2001: 3.8, 2002: 1.6, 2003: 1.0, 2004: 1.4, 2005: 3.1, 2006: 4.8,
             2007: 4.4, 2008: 1.4, 2009: 0.15, 2010: 0.13, 2011: 0.05}  # percent per year

# CMO prevalence by year among Sample 4 firms: 35% in 2000, 37% in 2011, range 32-40% (p. 11);
# the intermediate years are assumed.
CMO_SHARE = {2000: 0.35, 2001: 0.34, 2002: 0.33, 2003: 0.34, 2004: 0.35, 2005: 0.37, 2006: 0.38,
             2007: 0.40, 2008: 0.39, 2009: 0.37, 2010: 0.36, 2011: 0.37}
# Latent CMO propensity: firm effect, industry "fashion" (the source of the instrument's relevance),
# a transitory trouble shock that also lowers q (negative selection), AR(1) and white noise. Assumed.
CMO = dict(a_firm=0.70, a_innov=0.45, a_ind=0.80, a_shock=0.40, a_ar=0.40, a_iid=0.25, phi_shock=0.70,
           phi_ar=0.80, fashion_level_sd=0.60, fashion_amp=2.00, fashion_ar_sd=0.30)
IND_CMO_LEVEL = {73: 0.6, 38: 0.3, 35: 0.0, 36: -0.1, 28: -0.7, 20: 0.4, 39: 0.3, 37: -0.3}

# Tobin's q (industry-adjusted) data-generating process. Assumed magnitudes; signs follow Table 6.
QP = dict(q0=0.04, cmo=0.60, shock=0.60, sel_between=0.00, diff=5.5, innov_b=5.0, innov_w=-0.5, emp_b=0.07, emp_w=-0.55,
          roa_b=6.0, roa_w=1.8, sg_b=3.0, sg_w=1.1, tenure=0.002, coo=0.15, div=-0.25, outs=-0.06,
          a_sd=0.70, a_skew=1.80, eps_sd=0.50, eps_phi=0.30)
# common year shifts of the sample firms' industry-adjusted q (large firms vs. industry medians;
# assumed, roughly following the yearly means in Table 4) and the dot-com dispersion of tech firms
Q_YEAR = {1999: 1.50, 2000: 0.75, 2001: 0.40, 2002: 0.10, 2003: 0.15, 2004: 0.00, 2005: -0.10, 2006: -0.15,
          2007: -0.15, 2008: -0.05, 2009: -0.10, 2010: -0.10, 2011: -0.10}
TECH_A_SCALE = {1999: 2.0, 2000: 1.3, 2001: 1.1}
TECH_1999_SHOCK = (0.9, 1.1)  # lognormal (mu, sigma) of an extra, non-persistent 1999 valuation shock

# Firm-level latent traits of the candidate firms and their correlations (roughly Table 3,
# inflated for binary or noisy measures; assumed).
VARS = ["cmo", "innov", "diff", "brand", "div", "ten", "outs", "emp", "coo", "roa", "sg", "alpha"]
R_LAT = {
    ("cmo", "innov"): .00, ("cmo", "alpha"): .00, ("cmo", "brand"): .08, ("cmo", "emp"): .05,
    ("cmo", "coo"): -.04, ("cmo", "roa"): -.04, ("cmo", "diff"): -.03,
    ("innov", "diff"): -.45, ("innov", "brand"): .12, ("innov", "div"): -.18, ("innov", "emp"): -.40,
    ("innov", "roa"): -.65, ("innov", "alpha"): .10, ("innov", "sg"): .06,
    ("diff", "brand"): -.35, ("diff", "ten"): -.20, ("diff", "outs"): .22, ("diff", "emp"): .10,
    ("diff", "roa"): .12, ("diff", "coo"): .08,
    ("brand", "div"): -.17, ("brand", "ten"): .24, ("brand", "emp"): -.08,
    ("div", "emp"): .45, ("div", "alpha"): -.10, ("div", "sg"): -.08, ("div", "coo"): -.09, ("div", "outs"): .10,
    ("ten", "outs"): -.15, ("ten", "emp"): -.14, ("ten", "coo"): .13,
    ("outs", "emp"): -.10, ("outs", "roa"): -.10,
    ("emp", "roa"): .30, ("emp", "sg"): -.25,
    ("roa", "sg"): .18, ("roa", "alpha"): .10,
    ("sg", "alpha"): .40,
}

NEAR_MODES = (["late_entry"] * 6 + ["early_exit"] * 6 + ["xad_gap"] * 7 + ["tmt_gap"] * 5
              + ["no_ceo_date"] * 4 + ["brand_unclassified"] * 5 + ["price_gap"] * 3 + ["xrd_gap"] * 3)

SEG_NAMES = ["Industrial Products", "Specialty Products", "Systems", "Components", "Services",
             "Consumer Products", "Medical Products", "Software Solutions", "Performance Materials",
             "Packaging", "Instruments", "Networks", "Energy Products", "Electronics", "Imaging",
             "Diagnostics", "Enterprise Solutions", "Process Equipment", "Coatings", "Controls",
             "Food Ingredients", "Aerospace", "Leisure Products", "Distribution", "Financial Services"]
REGIONS = ["North America", "Europe", "Asia Pacific", "International", "Latin America"]

TITLES = {
    "CEO": ["Chairman and Chief Executive Officer", "President and Chief Executive Officer",
            "Chairman, President and Chief Executive Officer", "Chief Executive Officer",
            "Chief Executive Officer and Director"],
    "CFO": ["Senior Vice President and Chief Financial Officer",
            "Executive Vice President and Chief Financial Officer", "Chief Financial Officer",
            "Vice President, Finance and Chief Financial Officer"],
    "COO": ["President and Chief Operating Officer", "Executive Vice President and Chief Operating Officer",
            "Chief Operating Officer", "Senior Vice President and Chief Operating Officer"],
    "CMO": ["Vice President, Marketing", "Senior Vice President, Marketing", "Executive Vice President, Marketing",
            "Senior Vice President, Sales and Marketing", "Vice President, Marketing and Business Development",
            "Senior Vice President, Global Marketing", "Executive Vice President, Worldwide Marketing",
            "Vice President, Marketing and Communications", "Group Vice President, Marketing"],
    "CMO_TITLED": ["Senior Vice President and Chief Marketing Officer",
                   "Executive Vice President and Chief Marketing Officer", "Chief Marketing Officer",
                   "Chief Marketing and Strategy Officer"],
    "SALES": ["Vice President, Sales", "Senior Vice President, Worldwide Sales", "Executive Vice President, Sales",
              "Senior Vice President, Sales and Customer Service", "Chief Customer Officer"],
    "GC": ["Vice President, General Counsel and Secretary", "Senior Vice President, General Counsel",
           "General Counsel and Corporate Secretary"],
    "RD": ["Senior Vice President, Research and Development", "Chief Technology Officer",
           "Vice President, Engineering", "Executive Vice President and Chief Scientific Officer"],
    "HR": ["Senior Vice President, Human Resources", "Vice President, Human Resources",
           "Chief Human Resources Officer"],
    "OPS": ["Senior Vice President, Operations", "Vice President, Manufacturing",
            "Executive Vice President, Global Operations", "Vice President, Supply Chain"],
    "CTRL": ["Vice President and Controller", "Corporate Controller and Chief Accounting Officer",
             "Vice President and Treasurer"],
    "STRAT": ["Senior Vice President, Corporate Development", "Vice President, Strategic Planning"],
    "COMM": ["Vice President, Corporate Communications", "Vice President, Investor Relations"],
    "IT": ["Vice President and Chief Information Officer", "Chief Information Officer"],
}
DIV_TITLES = ["President, {s} Group", "Executive Vice President and President, {s} Division",
              "Senior Vice President and General Manager, {s}"]
OTHER_ROLES = ["GC", "CTRL", "RD", "HR", "OPS", "SALES", "STRAT", "IT", "COMM", "DIV", "DIV", "OPS", "SALES"]
CEO_SOURCES = ["Proxy statement", "Bloomberg executive profile", "Capital IQ professional record",
               "10-K executive officers section"]


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #
def datadate(fyear: int, fyr: int) -> str:
    """Compustat convention: fiscal years ending Jan-May belong to the previous fyear."""
    cal_year = fyear + 1 if fyr <= 5 else fyear
    return f"{cal_year}-{fyr:02d}-{calendar.monthrange(cal_year, fyr)[1]:02d}"


def fye_index(fyear: int, fyr: int) -> int:
    """Month counter (year * 12 + month - 1) of a fiscal year's closing month."""
    cal_year = fyear + 1 if fyr <= 5 else fyear
    return cal_year * 12 + fyr - 1


def month_str(k: int) -> tuple[int, int]:
    return k // 12, k % 12 + 1


def last_trading_day(year: int, month: int) -> str:
    d = calendar.monthrange(year, month)[1]
    while calendar.weekday(year, month, d) >= 5:
        d -= 1
    return f"{year}-{month:02d}-{d:02d}"


def latent_corr() -> np.ndarray:
    c = np.eye(len(VARS))
    for (a, b), v in R_LAT.items():
        i, j = VARS.index(a), VARS.index(b)
        c[i, j] = c[j, i] = v
    return ms.nearest_psd(c)


def ar_path(r, n, phi, start_sd=1.0):
    """Unit-variance stationary AR(1) of length n."""
    x = np.empty(n)
    x[0] = start_sd * r.normal()
    for t in range(1, n):
        x[t] = phi * x[t - 1] + np.sqrt(1 - phi ** 2) * r.normal()
    return x


def hhi_scale(cand_sales: np.ndarray, other_sales: np.ndarray, target: float, cap) -> float:
    """Scale factor for non-candidate firms' sales (each capped at `cap`, a scalar or one cap per
    firm) that brings the industry HHI closest to target."""
    f1, f2 = cand_sales.sum(), (cand_sales ** 2).sum()
    grid = np.exp(np.linspace(np.log(0.05), np.log(60.0), 700))
    o = np.minimum(np.outer(grid, other_sales), cap)
    hhi = (f2 + (o ** 2).sum(axis=1)) / (f1 + o.sum(axis=1)) ** 2
    return float(grid[np.argmin(np.abs(hhi - target))])


# --------------------------------------------------------------------------- #
# 2. Candidate firms: every firm that passes the Compustat screens in 2002
# --------------------------------------------------------------------------- #
def build_candidates(r: np.random.Generator) -> pd.DataFrame:
    rows = []
    for sic2, spec in IND.items():
        for role, n in (("sample", spec[1]), ("near", spec[2])):
            rows += [{"sic2": sic2, "role": role, "group": "nm" if sic2 in NM_IND else "added"}] * n
    cand = pd.DataFrame(rows)
    n = len(cand)
    z = ms.corr_normal(n, latent_corr(), r)
    for k, v in enumerate(VARS):
        cand["z_" + v] = z[:, k]
    cand["sic"] = [int(r.choice(IND[s][10])) for s in cand.sic2]
    cand["fyr"] = r.choice([12] * 8 + [3, 6, 9, 1, 10, 5], size=n)
    cand["mode"] = ""
    near = np.where(cand.role == "near")[0]
    cand.loc[near, "mode"] = r.permutation(np.array(NEAR_MODES))
    cand["first_fy"] = 1999
    cand.loc[cand["mode"] == "late_entry", "first_fy"] = r.choice([2000, 2001], size=(cand["mode"] == "late_entry").sum())

    # complete-data years after 2004 for the sample firms, hitting Table 1's firm-year counts exactly
    cand["last_ok"] = 2011
    cand["gap_year"] = 0
    cand["gap_kind"] = ""
    for grp, target in POST_TARGET.items():
        idx = np.where((cand.role == "sample") & (cand.group == grp))[0]
        last = np.where(r.random(len(idx)) < 0.62, 2011, r.integers(2004, 2011, len(idx)))
        gap = np.zeros(len(idx), dtype=int)
        for k in range(len(idx)):
            if last[k] >= 2007 and r.random() < 0.12:
                gap[k] = int(r.integers(2005, last[k]))

        def total():
            return int(np.sum(last - 2004) - np.sum(gap > 0))
        while total() != target:
            k = int(r.integers(len(idx)))
            if total() < target and last[k] < 2011:
                last[k] += 1
            elif total() > target and last[k] > 2004:
                last[k] -= 1
                if gap[k] >= last[k]:
                    gap[k] = 0
        cand.loc[idx, "last_ok"] = last
        cand.loc[idx, "gap_year"] = gap
        cand.loc[idx[gap > 0], "gap_kind"] = r.choice(["xad_missing", "tmt_missing"], size=int((gap > 0).sum()))
    # near-miss firms: they fail one completeness check in 1999-2004; survival afterwards as above
    for i in near:
        if cand.at[i, "mode"] == "early_exit":
            cand.at[i, "last_ok"] = int(r.choice([2002, 2003]))
        else:
            cand.at[i, "last_ok"] = 2011 if r.random() < 0.6 else int(r.integers(2004, 2011))
    # after the last complete year a firm may appear once more in Compustat (acquired before filing)
    cand["trail"] = ((cand.last_ok < 2011) & (r.random(n) < 0.5)).astype(int)
    cand["last_fy"] = cand.last_ok + cand.trail
    return cand


def sample_years(f) -> list[int]:
    """Firm-years that belong to Sample 4 for a sample firm (complete data)."""
    if f.role != "sample":
        return []
    yrs = [t for t in YEARS if t <= f.last_ok and t != f.gap_year]
    return yrs


# --------------------------------------------------------------------------- #
# 3. Segment structure (diversification and the codes behind the instrument)
# --------------------------------------------------------------------------- #
def build_segment_paths(r, cand):
    """Business-segment slots per firm and year: list of (sid, name, sic4, share)."""
    paths = {}
    lat = {}
    for i, f in cand.iterrows():
        lat[i] = 1.15 * f.z_div + 0.55 * ar_path(r, len(FUNDA_YEARS), 0.85)
    allv = np.concatenate([v for v in lat.values()])
    cut = float(np.quantile(allv, 1 - 0.47))
    for i, f in cand.iterrows():
        sic2 = int(f.sic2)
        rel = IND[sic2][11]
        names = list(r.choice(SEG_NAMES, 6, replace=False))
        slots = [{"sid": 1, "name": names[0], "sic4": int(f.sic)}]
        for k in range(1, 6):
            if r.random() < 0.78:
                code = int(r.choice(rel))
            else:
                code = sic2
            sic4 = code * 100 + int(r.choice([0, 10, 20, 30, 40, 50, 60, 70, 80, 90]))
            if code == sic2 and sic4 == int(f.sic):
                sic4 = code * 100 + 99
            slots.append({"sid": k + 1, "name": names[k], "sic4": sic4})
        w0 = r.uniform(0.45, 0.80)
        base_w = r.dirichlet(np.full(5, 1.5))
        m = 0
        active = []
        yp = {}
        for t_i, t in enumerate(FUNDA_YEARS):
            div = lat[i][t_i] > cut
            if div:
                if m == 0:
                    m = int(r.choice([1, 2, 3], p=[0.55, 0.30, 0.15]))
                    active = list(range(1, m + 1))
                elif r.random() < 0.10:
                    m = int(np.clip(m + r.choice([-1, 1]), 1, 4))
                    active = active[:m] if len(active) >= m else active + [k for k in range(1, 6) if k not in active][:m - len(active)]
                if r.random() < 0.06 and len(active) < 5:  # a segment is re-coded / replaced
                    spare = [k for k in range(1, 6) if k not in active]
                    active[int(r.integers(len(active)))] = spare[0]
            else:
                m = 0
                active = []
            ws = [w0] + [(1 - w0) * base_w[k - 1] for k in active]
            ws = np.array(ws) * np.exp(0.10 * r.normal(size=len(ws)))
            ws = ws / ws.sum()
            yp[t] = [(slots[0]["sid"], slots[0]["name"], slots[0]["sic4"], float(ws[0]))] + [
                (slots[k]["sid"], slots[k]["name"], slots[k]["sic4"], float(ws[j + 1])) for j, k in enumerate(active)]
        paths[i] = yp
    return paths


# --------------------------------------------------------------------------- #
# 4. CEO paths (monthly), COO presence
# --------------------------------------------------------------------------- #
def build_ceo_paths(r, cand):
    """Per firm: list of CEO spells (start/end month counters, joined year, founder) and, per fiscal
    year, the CEO in office at fiscal year-end and the CEO named in the filing."""
    out = {}
    for i, f in cand.iterrows():
        fyr = int(f.fyr)
        founder = r.random() < 0.015
        p_out = float(ms.logistic(-0.95 + 0.80 * f.z_outs))
        outsider0 = founder or (r.random() < p_out)
        if founder:
            ten0 = int(r.integers(150, 330))
        else:
            ten0 = int(np.clip(np.exp(np.log(46) + 0.45 * f.z_ten - (0.35 if outsider0 else 0.0)
                                      + 0.80 * r.normal()), 1, 360))
        fye0 = fye_index(1999, fyr)
        start0 = fye0 - ten0 + 1
        y0 = month_str(start0)[0]
        joined0 = y0 if outsider0 else y0 - int(r.integers(2, 26))
        spells = [{"start": start0, "end": None, "founder": founder, "joined": joined0}]
        at_fye, in_filing = {}, {}
        pending_after_fye = None
        for t in FUNDA_YEARS:
            fye = fye_index(t, fyr)
            if t > 1999:
                cur = spells[-1]
                cur_out = cur["joined"] == month_str(cur["start"])[0]
                haz = 0.03 if cur["founder"] else (0.15 if cur_out else 0.105) * np.exp(-0.40 * f.z_ten)
                if pending_after_fye is not None:
                    pending_after_fye = None
                elif r.random() < haz:
                    if r.random() < 0.06 and t < 2011:  # successor starts after year-end, before the filing
                        s_month = fye + int(r.integers(1, 3))
                        pending_after_fye = s_month
                    else:
                        s_month = fye - int(r.integers(0, 12))
                    cur["end"] = s_month - 1
                    outsider = r.random() < p_out
                    sy = month_str(s_month)[0]
                    spells.append({"start": s_month, "end": None, "founder": False,
                                   "joined": sy if outsider else sy - int(r.integers(2, 22))})
            # CEO in office at fiscal year-end
            k_fye = max(k for k, s in enumerate(spells) if s["start"] <= fye)
            at_fye[t] = k_fye
            in_filing[t] = len(spells) - 1 if (pending_after_fye is not None and t > 1999) else k_fye
        out[i] = {"spells": spells, "at_fye": at_fye, "in_filing": in_filing}
    return out


def ceo_vars(path, t, fyr):
    s = path["spells"][path["at_fye"][t]]
    fye = fye_index(t, fyr)
    tenure = fye - s["start"] + 1
    outsider = int(s["joined"] == month_str(s["start"])[0])
    return tenure, outsider


# --------------------------------------------------------------------------- #
# 5. Industry "fashion" in CMO presence (assumed; drives the peer instrument)
# --------------------------------------------------------------------------- #
def build_fashion(r):
    codes = sorted(set(IND) | {c for spec in IND.values() for c in spec[11]})
    fash = {}
    T = len(FUNDA_YEARS)
    for j in codes:
        lev = IND_CMO_LEVEL.get(j, 0.0) + CMO["fashion_level_sd"] * r.normal()
        amp = r.uniform(0.5, 1.0) * CMO["fashion_amp"] * (1 if r.random() < 0.5 else -1)
        mid = r.uniform(2, 10)
        ar = 0.0
        path = []
        for t in range(T):
            ar = 0.6 * ar + CMO["fashion_ar_sd"] * r.normal()
            path.append(lev + amp * np.tanh((t - mid) / 2.5) + ar)
        fash[j] = np.array(path)
    return fash


# --------------------------------------------------------------------------- #
# 6. Universe of other Compustat firms (industry medians, HHI)
# --------------------------------------------------------------------------- #
def build_others(r):
    meta, rows = [], []
    k = 0
    for sic2, spec in IND.items():
        rd_ref, ad_ref, q_mult = spec[5], spec[6], spec[7]
        tech = sic2 in TECH
        p_rd = 0.92 if tech else (0.45 if sic2 == 20 else 0.65)
        for kind, n in (("nonreport", spec[3]), ("other", spec[4])):
            for _ in range(n):
                z_size = r.normal()
                if kind == "nonreport":
                    log_s02 = np.log(SALES_SCREEN) + 0.15 + abs(1.2 * z_size)
                    start, end = 1999 if r.random() < 0.85 else int(r.integers(2000, 2003)), 2011
                    if r.random() < 0.35:
                        end = int(r.integers(2004, 2011))
                    miss = r.choice(["xad", "xrd", "both"], p=[0.6, 0.25, 0.15])
                    rep_rd, rep_ad = miss == "xad", miss == "xrd"
                else:
                    log_s02 = min(np.log(45 if tech else 110) + 1.5 * z_size, np.log(235))
                    start = 1999 if r.random() < 0.6 else int(r.integers(2000, 2012))
                    end = 2011 if r.random() < 0.55 else int(r.integers(start, 2012))
                    rep_rd, rep_ad = r.random() < p_rd, r.random() < 0.38
                meta.append({"tmp": k, "sic2": sic2, "sic": int(r.choice(spec[10])), "kind": kind,
                             "log_s02": log_s02, "z_size": z_size})
                fyr = int(r.choice([12] * 8 + [3, 6, 9, 1, 10, 5]))
                rd_level = np.log(rd_ref) - 0.30 * z_size + 1.0 * r.normal()
                ad_level = np.log(ad_ref) + 0.9 * r.normal()
                at_turn = np.exp(np.log(0.75 if sic2 in (28, 73) else 1.05) + 0.40 * r.normal())
                lev = float(np.clip(0.2 + 0.12 * r.normal(), 0.0, 0.7))
                price = np.exp(np.log(14) + 0.9 * r.normal())
                roa_f = (-0.05 if tech else -0.01) + 0.10 * r.normal() + 0.03 * z_size
                spe = np.exp(np.log(200.0) + 0.45 * r.normal())  # USD M of sales per thousand employees
                qf = 0.40 * r.normal()
                g_f = 0.05 * r.normal()
                has_mkt = r.random() > 0.08
                g = {t: GROWTH_MED[t] + (TECH_GROWTH_SHIFT.get(t, 0.0) if tech else 0.0) + g_f + 0.22 * r.normal()
                     for t in FUNDA_YEARS}
                log_s = {2002: log_s02}
                for t in range(2003, 2012):
                    log_s[t] = log_s[t - 1] + np.log(max(1 + g[t], 0.2))
                for t in range(2001, 1998, -1):
                    log_s[t] = log_s[t + 1] - np.log(max(1 + g[t + 1], 0.2))
                csho = np.nan
                for t in range(start, end + 1):
                    sale = float(np.exp(log_s[t]))
                    at = sale / at_turn * np.exp(0.08 * r.normal())
                    debt = lev * at
                    dlc = debt * r.uniform(0.05, 0.4)
                    q = Q_MED[t] * (TECH_Q_BUBBLE.get(t, 1.0) if tech else 1.0) * q_mult * np.exp(qf + 0.25 * r.normal())
                    mv = max(q * at - debt, 0.05 * at)
                    if np.isnan(csho):
                        csho = mv / price
                    csho_t = csho * np.exp(0.03 * r.normal())
                    rows.append({
                        "tmp": k, "fyear": t, "fyr": fyr, "sale": sale, "at": at,
                        "xrd": float(np.exp(rd_level + 0.15 * r.normal())) * sale if rep_rd else np.nan,
                        "xad": float(np.exp(ad_level + 0.15 * r.normal())) * sale if rep_ad else np.nan,
                        "emp": sale / spe * np.exp(0.05 * r.normal()),
                        "ni": (ROA_MED[t] + roa_f + 0.06 * r.normal()) * at,
                        "prcc_f": mv / csho_t if has_mkt else np.nan, "csho": csho_t if has_mkt else np.nan,
                        "dltt": debt - dlc, "dlc": dlc,
                        "pstk": 0.0 if r.random() < 0.9 else at * r.uniform(0.005, 0.04),
                    })
                k += 1
    return pd.DataFrame(meta), pd.DataFrame(rows)


def industry_medians(meta, of):
    tmp = of.merge(meta[["tmp", "sic2"]], on="tmp").sort_values(["tmp", "fyear"])
    prev = tmp.groupby("tmp")["sale"].shift(1)
    prev_y = tmp.groupby("tmp")["fyear"].shift(1)
    tmp = tmp.assign(rd=tmp.xrd / tmp.sale, ad=tmp.xad / tmp.sale, roa=tmp.ni / tmp["at"],
                     g=np.where(prev_y == tmp.fyear - 1, tmp.sale / prev - 1, np.nan),
                     q=(tmp.prcc_f * tmp.csho + tmp.pstk + tmp.dltt + tmp.dlc) / tmp["at"])
    med = tmp.groupby(["sic2", "fyear"])[["rd", "ad", "roa", "g", "q"]].median()
    return med


# --------------------------------------------------------------------------- #
# 7. The candidate firms' panel: CMO, q and the Compustat items behind every ratio
# --------------------------------------------------------------------------- #
def build_panel(r, cand, seg_paths, ceo_paths, fash, med):
    n = len(cand)
    T = len(FUNDA_YEARS)
    # ---- CMO propensity -----------------------------------------------------------------------
    shock = np.array([ar_path(r, T, CMO["phi_shock"]) for _ in range(n)])
    arp = np.array([ar_path(r, T, CMO["phi_ar"]) for _ in range(n)])
    iid = r.normal(size=(n, T))
    expo = np.zeros((n, T))
    for i in range(n):
        for t_i, t in enumerate(FUNDA_YEARS):
            segs = seg_paths[i][t]
            expo[i, t_i] = sum(s[3] * fash[s[2] // 100][t_i] for s in segs)
    lat = (CMO["a_firm"] * cand["z_cmo"].to_numpy()[:, None] + CMO["a_innov"] * cand["z_innov"].to_numpy()[:, None]
           + CMO["a_ind"] * expo + CMO["a_shock"] * shock
           + CMO["a_ar"] * arp + CMO["a_iid"] * iid)
    cmo = np.zeros((n, T), dtype=int)
    in_s4 = np.zeros((n, T), dtype=bool)
    for i, f in cand.iterrows():
        for t in sample_years(f):
            in_s4[i, FUNDA_YEARS.index(t)] = True
    for t_i, t in enumerate(FUNDA_YEARS):
        tt = max(t, 2000)
        ref = lat[in_s4[:, FUNDA_YEARS.index(tt)], FUNDA_YEARS.index(tt)] if t >= 2000 else lat[in_s4[:, 1], 0]
        n_on = int(round(CMO_SHARE[tt] * len(ref)))
        cut = np.sort(ref)[::-1][n_on - 1] - 1e-9 if n_on > 0 else np.inf
        cmo[:, t_i] = (lat[:, t_i] > cut).astype(int)

    # ---- COO presence -------------------------------------------------------------------------
    coo_lat = 0.85 * cand["z_coo"].to_numpy()[:, None] + 0.50 * np.array([ar_path(r, T, 0.75) for _ in range(n)])
    coo = (coo_lat > np.quantile(coo_lat, 1 - 0.29)).astype(int)

    # ---- firm-level levels of the ratios --------------------------------------------------------
    z = cand
    rd_shift = {28: -0.95, 73: -0.65, 36: -0.60, 38: -0.60, 35: -0.55}
    rows = []
    a_raw = np.exp(QP["a_skew"] * z["z_alpha"].to_numpy())
    a_eff = QP["a_sd"] * (a_raw - a_raw.mean()) / a_raw.std() - QP["sel_between"] * z["z_cmo"].to_numpy()
    bubble = {}
    # dot-com outliers: smaller software/electronics firms (the size half below the median)
    techs = np.where((cand.role == "sample") & cand.sic2.isin([73, 36]) & (cand.z_emp < 0))[0]
    top = techs[np.argsort(-a_eff[techs])][:4]
    for k, i in enumerate(top):
        bubble[i] = [77.0, 24.0, 19.0, 16.5][k]
    sg_jump = int(np.setdiff1d(np.where((cand.role == "sample") & (cand.sic2 == 73))[0], top)[0])
    bubble_growth = dict(zip(top, [1.4, 1.0, 0.8, 0.6]))
    big_loss = int(np.setdiff1d(np.where((cand.role == "sample") & (cand.sic2 == 36))[0], top)[1])
    for i, f in cand.iterrows():
        sic2 = int(f.sic2)
        rd_ref, ad_ref = IND[sic2][5], IND[sic2][6]
        tech = sic2 in TECH
        disp = 0.60 if sic2 == 28 else 0.95
        rd_lvl = np.log(rd_ref) + rd_shift.get(sic2, -0.40) + disp * f.z_innov
        ad_lvl = np.log(ad_ref) + 0.35 + 0.85 * f.z_diff
        mu_roa = 0.080 + 0.08 * f.z_roa + IND[sic2][8]
        mu_sg = 0.015 + 0.06 * f.z_sg
        z_e = float(np.clip(f.z_emp, -2.6, 2.6))
        lnemp02 = 2.20 + 1.50 * z_e - 0.04 * (z_e ** 2 - 1)  # ln(employees, thousands); Table 3 max 6.14
        log_spe = np.log(300.0) + 0.40 * r.normal()  # USD M of sales per thousand employees
        log_s02 = max(lnemp02 + log_spe, np.log(SALES_SCREEN) + r.uniform(0.05, 0.5))
        lnemp02 = log_s02 - log_spe
        turn = np.exp(np.log(0.85) + 0.30 * r.normal())
        lev = float(np.clip(0.22 + 0.10 * r.normal(), 0.02, 0.55))
        dlc_sh = r.uniform(0.05, 0.35)
        has_pref = r.random() < 0.10
        price02 = np.exp(np.log(30) + 0.5 * r.normal())
        common = r.normal(size=T)  # shared shock: good years raise both profitability and growth
        roa_ar = 0.85 * ar_path(r, T, 0.5) + 0.53 * common
        sg_e = 0.19 * (0.85 * r.standard_t(5, size=T) / np.sqrt(5 / 3) + 0.53 * common)
        innov_w = 0.012 * ar_path(r, T, 0.6)
        diff_w = 0.004 * ar_path(r, T, 0.6)
        emp_w = 0.04 * ar_path(r, T, 0.7)
        eps = QP["eps_sd"] * ar_path(r, T, QP["eps_phi"])
        g = {}
        for t_i, t in enumerate(FUNDA_YEARS):
            g_med = med.loc[(sic2, t), "g"] if t > 1999 else GROWTH_MED[t] + (TECH_GROWTH_SHIFT.get(t, 0) if tech else 0)
            adj = mu_sg + sg_e[t_i]
            if i == sg_jump and t == 2000:
                adj = 2.42
            if i in bubble_growth and t == 2000:
                adj = adj + bubble_growth[i]
            g[t] = (g_med, adj)
        log_s = {2002: log_s02}
        for t in range(2003, 2012):
            log_s[t] = log_s[t - 1] + np.log(max(1 + g[t][0] + g[t][1], 0.15))
        for t in range(2001, 1998, -1):
            log_s[t] = log_s[t + 1] - np.log(max(1 + g[t + 1][0] + g[t + 1][1], 0.15))
        lnemp = {t: lnemp02 + 0.4 * (log_s[t] - log_s02) + emp_w[t_i] for t_i, t in enumerate(FUNDA_YEARS)}
        lnemp_bar = np.mean(list(lnemp.values()))
        div_bar = np.mean([len(seg_paths[i][t]) > 1 for t in FUNDA_YEARS])
        csho = None
        for t_i, t in enumerate(FUNDA_YEARS):
            if t < f.first_fy or t > f.last_fy:
                continue
            rd_med, ad_med = med.loc[(sic2, t), "rd"], med.loc[(sic2, t), "ad"]
            roa_med, q_med = med.loc[(sic2, t), "roa"], med.loc[(sic2, t), "q"]
            rd_int = max(np.exp(rd_lvl) + innov_w[t_i], 0.002)
            ad_int = max(np.exp(ad_lvl) + diff_w[t_i], 0.0005)
            innov_adj, diff_adj = rd_int - rd_med, ad_int - ad_med
            mu_innov = np.exp(rd_lvl) - rd_med
            roa_adj = mu_roa + 0.07 * roa_ar[t_i] - (0.35 * r.exponential() if r.random() < 0.05 else 0.0)
            if i == big_loss and t == 2002:
                roa_adj = -2.1
            sg_adj = g[t][1]
            tenure, outs = ceo_vars(ceo_paths[i], t, int(f.fyr))
            div = int(len(seg_paths[i][t]) > 1)
            a_t = a_eff[i] * (TECH_A_SCALE.get(t, 1.0) if tech else 1.0)
            q_adj = (QP["q0"] + Q_YEAR[t] + a_t + QP["cmo"] * cmo[i, t_i] - QP["shock"] * shock[i, t_i]
                     + QP["diff"] * diff_adj + QP["innov_b"] * mu_innov + QP["innov_w"] * (innov_adj - mu_innov)
                     + QP["emp_b"] * (lnemp_bar - 2.1) + QP["emp_w"] * (lnemp[t] - lnemp_bar)
                     + QP["roa_b"] * (mu_roa - 0.07) + QP["roa_w"] * max(roa_adj - mu_roa, -1.0)
                     + QP["sg_b"] * (mu_sg - 0.02) + QP["sg_w"] * min(sg_adj - mu_sg, 1.0)
                     + QP["tenure"] * (tenure - 87) + QP["coo"] * coo[i, t_i] + QP["div"] * div_bar
                     + QP["outs"] * outs + eps[t_i])
            if tech and t == 1999:  # the 1999 valuation spike was concentrated in smaller tech firms
                q_adj += (1.0 if f.z_emp < 0 else 0.3) * (
                    float(np.exp(TECH_1999_SHOCK[0] + TECH_1999_SHOCK[1] * r.normal())) - 3.0)
            if i in bubble and t == 1999:
                q_adj = bubble[i] + 0.3 * r.normal()
            if i in bubble and t == 2000:
                q_adj = 12.9 if bubble[i] > 50 else q_adj + 0.08 * bubble[i] + 1.0
            sale = float(np.exp(log_s[t]))
            at = sale / turn * np.exp(0.05 * r.normal())
            debt = lev * at
            pstk = at * 0.02 if has_pref else 0.0
            q_raw = max(q_med + q_adj, lev + 0.12)
            mve = max(q_raw * at - debt - pstk, 0.03 * at)
            if csho is None:
                csho = mve / price02 * np.exp(0.2 * r.normal())
            else:
                csho = csho * np.exp(-0.015 + 0.03 * r.normal())  # net buybacks (assumed)
            rows.append({
                "i": i, "fyear": t, "sale": sale, "at": at, "xrd": rd_int * sale, "xad": ad_int * sale,
                "emp": float(np.exp(lnemp[t])), "ni": (roa_med + roa_adj) * at,
                "prcc_f": mve / csho, "csho": csho, "dltt": debt * (1 - dlc_sh), "dlc": debt * dlc_sh, "pstk": pstk,
                "cmo": cmo[i, t_i], "coo": coo[i, t_i], "tenure": tenure, "outs": outs, "div": div,
            })
    return pd.DataFrame(rows), cmo, coo


# --------------------------------------------------------------------------- #
# 8. Officer listings, CEO profiles, branding codes
# --------------------------------------------------------------------------- #
def build_tmt(r, cand, panel, ceo_paths, seg_paths):
    rt = ms.rng(SEED + 7)  # separate stream for titles and other cosmetics
    rows = []
    ceo_ids = {}
    next_id = [300001]

    def new_id():
        next_id[0] += 1
        return next_id[0] - 1

    pan = panel.set_index(["i", "fyear"])
    decoy_firms = set(np.where(cand.role == "sample")[0][[7, 61]].tolist())
    for i, f in cand.iterrows():
        gk = int(f.gvkey)
        path = ceo_paths[i]
        for k in range(len(path["spells"])):
            ceo_ids[(i, k)] = new_id()
        team = {}
        segn = [s[1] for s in seg_paths[i][2005]] + list(rt.choice(SEG_NAMES, 3, replace=False))
        cmo_id, cmo_title = None, None
        coo_id = None
        size0 = int(np.clip(round(9.6 + 3.0 * rt.normal()), 5, 18))
        tmt_years = [t for t in YEARS if f.first_fy <= t <= f.last_ok]
        if f["mode"] == "tmt_gap":
            tmt_years.remove(int(rt.choice([t for t in tmt_years if t <= 2004])))
        if f.gap_kind == "tmt_missing":
            tmt_years.remove(int(f.gap_year))
        for t in tmt_years:
            p = pan.loc[(i, t)]
            # CEO (as named in the filing)
            k_ceo = path["in_filing"][t]
            ceo_id = ceo_ids[(i, k_ceo)]
            if "CEO" not in team or team["CEO"][0] != ceo_id:
                # insider successor: often the former COO
                if coo_id is not None and k_ceo > 0 and path["spells"][k_ceo]["joined"] < month_str(path["spells"][k_ceo]["start"])[0] \
                        and r.random() < 0.4 and (i, k_ceo, "promoted") not in ceo_ids:
                    ceo_ids[(i, k_ceo)] = coo_id
                    ceo_ids[(i, k_ceo, "promoted")] = 1
                    ceo_id = coo_id
                    coo_id = None
                    team.pop("COO", None)
                team["CEO"] = (ceo_id, str(rt.choice(TITLES["CEO"])))
            # COO
            if p.coo and coo_id is None:
                coo_id = new_id()
                team["COO"] = (coo_id, str(rt.choice(TITLES["COO"])))
            elif not p.coo and coo_id is not None:
                team.pop("COO", None)
                coo_id = None
            # CMO: formal CMO titles become more common over time (assumed)
            if p.cmo:
                if cmo_id is None or r.random() < 0.28:
                    cmo_id = new_id()
                    titled = rt.random() < 0.15 + 0.03 * (t - 2000)
                    cmo_title = str(rt.choice(TITLES["CMO_TITLED"] if titled else TITLES["CMO"]))
                team["CMO"] = (cmo_id, cmo_title)
            else:
                team.pop("CMO", None)
                cmo_id = None
            # CFO and the rest of the team
            if "CFO" not in team or r.random() < 0.08:
                team["CFO"] = (new_id(), str(rt.choice(TITLES["CFO"])))
            others = [k for k in team if k.startswith("X")]
            for k in others:
                if r.random() < 0.10:
                    team.pop(k)
            n_target = int(np.clip(size0 + r.integers(-1, 2), 4, 20))
            while len(team) < n_target:
                role = str(rt.choice(OTHER_ROLES))
                if role == "DIV":
                    title = str(rt.choice(DIV_TITLES)).format(s=str(rt.choice(segn)))
                else:
                    title = str(rt.choice(TITLES[role]))
                team[f"X{new_id()}"] = (next_id[0] - 1, title)
            # two firms have a division called "Marketing Services" (a business unit, not a CMO)
            if i in decoy_firms and not p.cmo and "DECOY" not in team:
                team["DECOY"] = (new_id(), "President, Marketing Services Division")
            order = (["CEO", "COO", "CFO"] + (["CMO"] if "CMO" in team else [])
                     + sorted([k for k in team if k not in ("CEO", "COO", "CFO", "CMO")]))
            order = [k for k in order if k in team]
            u = rt.random()
            sources = ["10-K"] if u < 0.80 else (["DEF 14A"] if u < 0.90 else ["10-K", "DEF 14A"])
            for src in sources:
                for pos, k in enumerate(order, start=1):
                    eid, title = team[k]
                    if src == "DEF 14A" and rt.random() < 0.5:
                        title = (title.replace("Senior Vice President", "Sr. Vice President")
                                 .replace("Executive Vice President", "Exec. Vice President")
                                 .replace("Marketing", "Mktg."))
                    rows.append({"gvkey": gk, "fyear": t, "filing_type": src, "exec_id": eid,
                                 "listing_order": pos, "title": title})
    listings = pd.DataFrame(rows).drop_duplicates(["gvkey", "fyear", "filing_type", "exec_id"])
    return listings, ceo_ids


def build_ceo_profiles(r, cand, ceo_paths, ceo_ids):
    rows = []
    for i, f in cand.iterrows():
        path = ceo_paths[i]
        last_month = fye_index(int(f.last_fy), int(f.fyr)) + 3
        for k, s in enumerate(path["spells"]):
            if s["start"] > last_month:
                continue
            eid = ceo_ids[(i, k)]
            sy, sm = month_str(s["start"])
            end = s["end"] if s["end"] is not None and s["end"] <= last_month else None
            ey, em = month_str(end) if end is not None else (np.nan, np.nan)
            month_known = (s["start"] >= 1997 * 12) or (r.random() > 0.25)
            if f["mode"] == "no_ceo_date" and k == len([x for x in path["spells"] if x["start"] <= fye_index(2004, int(f.fyr))]) - 1:
                sy, month_known = np.nan, False
            rows.append({"gvkey": int(f.gvkey), "exec_id": eid, "ceo_start_year": sy,
                         "ceo_start_month": sm if month_known else np.nan,
                         "ceo_end_year": ey, "ceo_end_month": em,
                         "joined_firm_year": s["joined"],
                         "founder": int(s["founder"]), "source": str(r.choice(CEO_SOURCES, p=[.45, .2, .25, .1]))})
    out = pd.DataFrame(rows).drop_duplicates(["gvkey", "exec_id"], keep="last")
    for c in ["ceo_start_year", "ceo_start_month", "ceo_end_year", "ceo_end_month", "joined_firm_year"]:
        out[c] = out[c].astype("Int64")
    return out


def build_branding(r, cand):
    rows = []
    z = cand["z_brand"].to_numpy()
    cut = np.quantile(z[cand.role == "sample"], 1 - 0.43)
    for i, f in cand.iterrows():
        if f["mode"] == "brand_unclassified":
            code = "insufficient_information"
        elif z[i] > cut:
            code = "corporate"
        else:
            code = "house_of_brands" if r.random() < 0.5 else "mixed"
        rows.append({"gvkey": int(f.gvkey), "brand_code": code,
                     "main_source": str(r.choice(["10-K business description", "Company website",
                                                  "Analyst and media reports"], p=[.5, .3, .2]))})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# 9. Segments file (as first reported, restated, geographic)
# --------------------------------------------------------------------------- #
def build_segments(r, cand, seg_paths, funda_c):
    rows = []
    fz = funda_c.set_index(["i", "fyear"])
    for i, f in cand.iterrows():
        geo = r.random() < 0.35
        for t in YEARS:
            if (i, t) not in fz.index:
                continue
            sale = fz.loc[(i, t), "sale"]
            dd = datadate(t, int(f.fyr))
            nxt = datadate(t + 1, int(f.fyr))
            tot = sale * r.uniform(0.96, 1.0)
            versions = [dd] + ([nxt] if (t < f.last_fy and r.random() < 0.5) else [])
            for v, src in enumerate(versions):
                for sid, name, sic4, sh in seg_paths[i][t]:
                    s_sales = tot * sh * (np.exp(0.03 * r.normal()) if v else 1.0)
                    s_sic = sic4
                    if v and r.random() < 0.03:
                        s_sic = sic4 // 100 * 100 + 99
                    rows.append({"gvkey": int(f.gvkey), "datadate": dd, "srcdate": src, "stype": "BUSSEG",
                                 "sid": sid, "snms": name, "sics1": s_sic, "sales": s_sales})
                if geo and v == 0:
                    regs = list(r.choice(REGIONS, int(r.integers(2, 4)), replace=False))
                    w = r.dirichlet(np.full(len(regs), 2.0)) * tot
                    for k, rg in enumerate(regs):
                        rows.append({"gvkey": int(f.gvkey), "datadate": dd, "srcdate": src, "stype": "GEOSEG",
                                     "sid": 10 + k, "snms": rg, "sics1": np.nan, "sales": float(w[k])})
    out = pd.DataFrame(rows)
    out["sics1"] = out["sics1"].astype("Int64")
    return out


# --------------------------------------------------------------------------- #
# 10. Stock market files: factors, CRSP monthly, link table
# --------------------------------------------------------------------------- #
def build_factors(r):
    months = [(y, m) for y in FUNDA_YEARS for m in range(1, 13)]
    rows = []
    for y in FUNDA_YEARS:
        rf = RF_ANNUAL[y] / 12.0
        mk = r.normal(0, 4.2, 12)
        mk = mk - mk.mean() + (100 * np.log(1 + MKT_ANNUAL[y]) - RF_ANNUAL[y]) / 12.0
        smb = r.normal(0.2, 3.0, 12)
        hml = r.normal(0.3, 3.0, 12)
        umd = r.normal(0.6, 4.5, 12)
        for m in range(12):
            rows.append({"yyyymm": y * 100 + m + 1, "mkt_rf": mk[m], "smb": smb[m], "hml": hml[m],
                         "rf": rf + 0.02 * r.normal(), "mom": umd[m]})
    df = pd.DataFrame(rows)
    df["rf"] = df["rf"].clip(lower=0.0)
    assert len(df) == len(months)
    return df


def _firm_specs(r, cand, funda_c):
    """Per security: months covered, factor loadings, idiosyncratic shocks and the fiscal year-end
    price anchors taken from Compustat (so CRSP and Compustat prices agree at year-ends)."""
    fz = funda_c.set_index(["i", "fyear"])
    specs = []
    for i, f in cand.iterrows():
        fyr = int(f.fyr)
        yrs = [t for t in FUNDA_YEARS if (i, t) in fz.index]
        tech = int(f.sic2) in TECH
        first_fye = fye_index(yrs[0], fyr)
        m0 = max(first_fye - 11, 1999 * 12)
        last_m = 2011 * 12 + 11 if f.last_fy == 2011 else fye_index(int(f.last_fy), fyr) + int(r.integers(1, 6))
        last_m = min(last_m, 2011 * 12 + 11)
        anchors = {}
        for t in yrs:
            if fye_index(t, fyr) <= last_m:
                anchors[fye_index(t, fyr)] = (float(fz.loc[(i, t), "prcc_true"]), float(fz.loc[(i, t), "csho_true"]))
        months = list(range(m0, last_m + 1))
        specs.append({
            "i": i, "gvkey": int(f.gvkey), "role": f.role, "months": months, "anchors": anchors,
            "b": np.array([1.0 + (0.30 if tech else 0.0) + 0.30 * r.normal(), 0.1 + 0.4 * r.normal(),
                           (-0.3 if tech else 0.2) + 0.4 * r.normal(), 0.2 * r.normal()]),
            "e": (0.05 + (0.03 if tech else 0.0) + 0.015 * abs(r.normal())) * r.normal(size=len(months)),
            "dy": 0.0 if (tech and r.random() < 0.6) else r.uniform(0.005, 0.03),
            "last_fy": int(f.last_fy),
        })
    return specs


def _bridged_log_changes(sp, fac):
    """Monthly log price changes: factor model plus noise, shifted within each fiscal year so the
    price path hits the fiscal year-end anchors exactly."""
    months = sp["months"]
    g = np.zeros(len(months))
    for k, mm in enumerate(months):
        y, mo = month_str(mm)
        fr = fac[y * 100 + mo]
        x = (fr[4] + sp["b"] @ fr[:4]) / 100.0 + sp["e"][k]
        g[k] = np.log(max(1 + x, 0.05))
    keys = sorted(sp["anchors"])
    pos = {mm: k for k, mm in enumerate(months)}
    for a, b in zip(keys[:-1], keys[1:]):
        ka, kb = pos[a], pos[b]
        seg = g[ka + 1:kb + 1]
        target = np.log(sp["anchors"][b][0] / sp["anchors"][a][0])
        g[ka + 1:kb + 1] = seg + (target - seg.sum()) / len(seg)
    logp = np.zeros(len(months))
    k0 = pos[keys[0]]
    logp[k0] = np.log(sp["anchors"][keys[0]][0])
    for k in range(k0 + 1, len(months)):
        logp[k] = logp[k - 1] + g[k]
    for k in range(k0 - 1, -1, -1):
        logp[k] = logp[k + 1] - g[k + 1]
    sh = np.interp(months, keys, [sp["anchors"][k][1] * 1000.0 for k in keys])
    return g, np.exp(logp), sh


def build_crsp(r, cand, funda_c, factors):
    """Two passes: (1) returns under provisional factors; (2) the market factor is replaced by the
    value-weighted excess return of the synthetic stocks (plus noise) and returns are rebuilt."""
    specs = _firm_specs(r, cand, funda_c)
    fac_df = factors.set_index("yyyymm")

    def fac_map(df):
        return {int(k): np.array([v.mkt_rf, v.smb, v.hml, v.mom, v.rf]) for k, v in df.iterrows()}
    fac = fac_map(fac_df)
    num, den = {}, {}
    for sp in specs:
        g, price, sh = _bridged_log_changes(sp, fac)
        mcap = price * sh
        for k in range(1, len(sp["months"])):
            mm = sp["months"][k]
            ret = np.exp(g[k]) * (1 + sp["dy"] / 12.0) - 1
            num[mm] = num.get(mm, 0.0) + mcap[k - 1] * ret
            den[mm] = den.get(mm, 0.0) + mcap[k - 1]
    for yyyymm in fac_df.index:
        mm = (yyyymm // 100) * 12 + yyyymm % 100 - 1
        if mm in den:
            vw = 100.0 * num[mm] / den[mm]
            fac_df.loc[yyyymm, "mkt_rf"] = vw - fac_df.loc[yyyymm, "rf"] + 0.6 * r.normal()
    fac = fac_map(fac_df)
    links, rows = [], []
    perm = ms.permnos(len(cand) + 6, start=71001, rng_=r)
    extra = 0
    for sp in specs:
        g, price, sh = _bridged_log_changes(sp, fac)
        permno = int(perm[sp["i"]])
        for k, mm in enumerate(sp["months"]):
            y, mo = month_str(mm)
            ret = np.nan if k == 0 else float(np.exp(g[k]) * (1 + sp["dy"] / 12.0) - 1)
            prc = float(price[k])
            if r.random() < 0.01:
                prc = -prc  # CRSP: a negative price is a bid/ask average (no trade that day)
            rows.append({"permno": permno, "date": last_trading_day(y, mo), "ret": ret, "prc": prc,
                         "shrout": int(round(sh[k]))})
        y0, mo0 = month_str(sp["months"][0])
        end_str = "E" if sp["last_fy"] == 2011 else last_trading_day(*month_str(sp["months"][-1]))
        links.append({"gvkey": sp["gvkey"], "lpermno": permno, "linktype": "LC" if r.random() < 0.9 else "LU",
                      "linkprim": "P", "linkdt": f"{y0}-{mo0:02d}-01", "linkenddt": end_str})
        if extra < 3 and sp["role"] == "sample" and r.random() < 0.03:  # a second, non-primary share class
            p2 = int(perm[len(cand) + extra])
            extra += 1
            for k, mm in enumerate(sp["months"]):
                y, mo = month_str(mm)
                rows.append({"permno": p2, "date": last_trading_day(y, mo),
                             "ret": np.nan if k == 0 else float(np.exp(g[k] + 0.01 * r.normal()) - 1),
                             "prc": float(price[k] * 0.97), "shrout": int(round(sh[k] * 0.15))})
            links.append({"gvkey": sp["gvkey"], "lpermno": p2, "linktype": "LC", "linkprim": "J",
                          "linkdt": f"{y0}-{mo0:02d}-01", "linkenddt": end_str})
    return pd.DataFrame(rows), pd.DataFrame(links), fac_df.reset_index()


# --------------------------------------------------------------------------- #
# 11. Assemble
# --------------------------------------------------------------------------- #
def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    cand = build_candidates(r)
    seg_paths = build_segment_paths(r, cand)
    ceo_paths = build_ceo_paths(r, cand)
    fash = build_fashion(r)
    meta, of = build_others(r)
    med = industry_medians(meta, of)
    panel, cmo, coo = build_panel(r, cand, seg_paths, ceo_paths, fash, med)

    # ---- keys: candidates first, then the rest of the universe (shuffled) --------------------
    n_c, n_o = len(cand), len(meta)
    keys = ms.gvkeys(n_c + n_o, start=920001)
    perm = r.permutation(n_c + n_o)
    cand["gvkey"] = keys[perm[:n_c]]
    meta["gvkey"] = keys[perm[n_c:]]

    # ---- HHI calibration: rescale the other firms' sales levels within each industry ----------
    s02 = panel[panel.fyear == 2002].merge(cand[["sic2"]], left_on="i", right_index=True)
    of = of.merge(meta[["tmp", "sic2"]], on="tmp")
    for sic2, spec in IND.items():
        cs = s02.loc[s02.sic2 == sic2, "sale"].to_numpy()
        sel = of.sic2 == sic2
        m = sel & (of.fyear == 2002)
        os_ = of.loc[m, "sale"].to_numpy()
        # no other firm may exceed `cap` in any year: cap its peak-year sales, not only 2002 sales
        cap = float(np.max(cs) * (3.0 if spec[9] > 0.1 else 1.2))
        smax = of.loc[sel].groupby("tmp")["sale"].max()
        firms = of.loc[m, "tmp"].to_numpy()
        c = hhi_scale(cs, os_, spec[9], os_ * cap / smax.loc[firms].to_numpy())
        mult = of.loc[sel, "tmp"].map(np.minimum(c, cap / smax)).to_numpy()
        for col in ["sale", "at", "xrd", "xad", "emp", "ni", "dltt", "dlc", "pstk", "csho"]:
            of.loc[sel, col] = of.loc[sel, col].to_numpy() * mult
    # other firms that end up above the screen and report both items become non-reporters
    big = of[(of.fyear == 2002) & (of.sale >= SALES_SCREEN) & of.xrd.notna() & of.xad.notna()]["tmp"]
    of.loc[of.tmp.isin(big), "xad"] = np.nan

    # ---- Compustat files -------------------------------------------------------------------------
    fc = panel.merge(cand[["gvkey", "fyr", "mode", "gap_year", "gap_kind", "trail", "last_ok", "first_fy"]],
                     left_on="i", right_index=True)
    fc["prcc_true"] = fc["prcc_f"]
    fc["csho_true"] = fc["csho"]
    # near-miss gaps and sample-firm gaps in Compustat items
    for i, f in cand.iterrows():
        sel = fc.i == i
        if f["mode"] in ("xad_gap", "xrd_gap", "price_gap"):
            yr = int(r.choice([1999, 2000, 2001, 2002, 2003, 2004] if f["mode"] == "price_gap" else [2000, 2001, 2003, 2004]))
            col = {"xad_gap": ["xad"], "xrd_gap": ["xrd"], "price_gap": ["prcc_f", "csho"]}[f["mode"]]
            fc.loc[sel & (fc.fyear == yr), col] = np.nan
        if f.gap_kind == "xad_missing":
            fc.loc[sel & (fc.fyear == f.gap_year), "xad"] = np.nan
        if f.trail and r.random() < 0.5:
            fc.loc[sel & (fc.fyear == f.last_fy), ["prcc_f", "csho"]] = np.nan
    fc["datadate"] = [datadate(int(t), int(m)) for t, m in zip(fc.fyear, fc.fyr)]
    of = of.merge(meta[["tmp", "gvkey"]], on="tmp")
    of["datadate"] = [datadate(int(t), int(m)) for t, m in zip(of.fyear, of.fyr)]
    cols = ["gvkey", "fyear", "datadate", "fyr", "sale", "at", "xrd", "xad", "emp", "ni", "prcc_f", "csho",
            "dltt", "dlc", "pstk"]
    funda = pd.concat([fc[cols], of[cols]], ignore_index=True).sort_values(["gvkey", "fyear"]).reset_index(drop=True)
    comp = pd.concat([
        pd.DataFrame({"gvkey": cand.gvkey, "sic": cand.sic}),
        pd.DataFrame({"gvkey": meta.gvkey, "sic": meta.sic}),
    ], ignore_index=True)
    span = funda.groupby("gvkey").fyear.agg(["min", "max"]).rename(columns={"min": "first_fyear", "max": "last_fyear"})
    comp = comp.merge(span, left_on="gvkey", right_index=True).sort_values("gvkey").reset_index(drop=True)
    comp.insert(1, "conm", [f"FIRM {g} INC" if g % 3 else f"FIRM {g} CORP" for g in comp.gvkey])

    # ---- hand-collected and market files ------------------------------------------------------------
    listings, ceo_ids = build_tmt(r, cand, panel, ceo_paths, seg_paths)
    profiles = build_ceo_profiles(r, cand, ceo_paths, ceo_ids)
    branding = build_branding(r, cand)
    segments = build_segments(r, cand, seg_paths, fc)
    factors = build_factors(ms.rng(SEED + 11))
    crsp, link, factors = build_crsp(ms.rng(SEED + 13), cand, fc, factors)
    ff3 = factors[["yyyymm", "mkt_rf", "smb", "hml", "rf"]]
    mom = factors[["yyyymm", "mom"]]
    return {
        "compustat_company.csv": comp,
        "compustat_funda_annual.csv": funda,
        "compustat_segments.csv": segments.sort_values(["gvkey", "datadate", "srcdate", "stype", "sid"]),
        "tmt_officer_listings.csv": listings.sort_values(["gvkey", "fyear", "filing_type", "listing_order"]),
        "ceo_profiles.csv": profiles.sort_values(["gvkey", "exec_id"]),
        "branding_codes.csv": branding.sort_values("gvkey"),
        "crsp_monthly.csv": crsp.sort_values(["permno", "date"]),
        "ccm_link.csv": link.sort_values(["gvkey", "lpermno"]),
        "ff3_factors_monthly.csv": ff3,
        "momentum_factor_monthly.csv": mom,
    }


# --------------------------------------------------------------------------- #
# 12. Codebook
# --------------------------------------------------------------------------- #
CODEBOOK = {
    "compustat_company.csv": {
        "description": "One row per firm in the Compustat extract (all firms in the 13 industries, not only the sample).",
        "mimics": "Compustat company header (names synthetic)",
        "unit": "firm",
        "key": ["gvkey"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key (links every file)",
            "conm": "Synthetic company name",
            "sic": ("Current (header) four-digit SIC code; its first two digits give the principal two-digit SIC", "SIC code"),
            "first_fyear": "First fiscal year with a record in compustat_funda_annual.csv",
            "last_fyear": "Last fiscal year with a record in compustat_funda_annual.csv",
        },
    },
    "compustat_funda_annual.csv": {
        "description": "One row per firm and fiscal year, 1999-2011, for every firm in the extract.",
        "mimics": "Compustat Fundamentals Annual (industrial format, consolidated)",
        "unit": "firm-fiscal year",
        "key": ["gvkey", "fyear"],
        "columns": {
            "gvkey": "Firm key",
            "fyear": "Fiscal year (Compustat convention: years ending January-May belong to the previous year)",
            "datadate": ("Fiscal year-end date", "YYYY-MM-DD"),
            "fyr": ("Fiscal year-end month", "1-12"),
            "sale": ("Net sales", "USD millions"),
            "at": ("Total assets", "USD millions"),
            "xrd": ("Research and development expense; missing when not reported", "USD millions"),
            "xad": ("Advertising expense; missing when not reported", "USD millions"),
            "emp": ("Employees", "thousands"),
            "ni": ("Net income", "USD millions"),
            "prcc_f": ("Share price at fiscal year-end", "USD"),
            "csho": ("Common shares outstanding", "millions"),
            "dltt": ("Long-term debt", "USD millions"),
            "dlc": ("Debt in current liabilities", "USD millions"),
            "pstk": ("Preferred stock (carrying value)", "USD millions"),
        },
    },
    "compustat_segments.csv": {
        "description": "One row per segment record: business (BUSSEG) and geographic (GEOSEG) segments of the "
                       "candidate firms, 2000-2011, as first reported and, for many years, as restated in the "
                       "following year's filing.",
        "mimics": "Compustat Historical Segments",
        "unit": "firm-fiscal year-source filing-segment",
        "key": ["gvkey", "datadate", "srcdate", "stype", "sid"],
        "columns": {
            "gvkey": "Firm key",
            "datadate": ("Fiscal year-end the segment data refer to", "YYYY-MM-DD"),
            "srcdate": ("Fiscal year-end of the filing the record comes from (later than datadate = restated)", "YYYY-MM-DD"),
            "stype": ("Segment type", "BUSSEG = business segment; GEOSEG = geographic segment"),
            "sid": "Segment identifier within the firm (stable over time)",
            "snms": "Segment name",
            "sics1": ("Primary SIC code of the segment (business segments only)", "four-digit SIC"),
            "sales": ("Segment sales", "USD millions"),
        },
    },
    "tmt_officer_listings.csv": {
        "description": "One row per executive officer named in a firm's annual filing (10-K list of executive "
                       "officers or proxy statement), fiscal years 2000-2011, for the firms that pass the Compustat screens.",
        "mimics": "Executive-officer sections of 10-K filings and DEF 14A proxy statements on EDGAR (hand-collected)",
        "unit": "firm-fiscal year-filing-executive",
        "key": ["gvkey", "fyear", "filing_type", "exec_id"],
        "columns": {
            "gvkey": "Firm key",
            "fyear": "Fiscal year the filing covers",
            "filing_type": ("Filing the list was taken from", "10-K or DEF 14A"),
            "exec_id": "Synthetic person identifier (stable across years and filings; links to ceo_profiles.csv)",
            "listing_order": "Order in which the officer is listed in the filing",
            "title": "Officer title as printed in the filing",
        },
    },
    "ceo_profiles.csv": {
        "description": "One row per CEO spell of the candidate firms: when the person became and stopped being "
                       "CEO, and when the person first joined the firm.",
        "mimics": "CEO biographical information from proxy statements, Bloomberg and Capital IQ (hand-collected)",
        "unit": "firm-CEO",
        "key": ["gvkey", "exec_id"],
        "columns": {
            "gvkey": "Firm key",
            "exec_id": "Person identifier (as in tmt_officer_listings.csv)",
            "ceo_start_year": "Year the person became CEO of this firm (missing if not found)",
            "ceo_start_month": ("Month the person became CEO (missing when the source gives only the year)", "1-12"),
            "ceo_end_year": "Year the CEO spell ended (missing if still CEO at the end of the data or of the firm's records)",
            "ceo_end_month": ("Month the CEO spell ended", "1-12"),
            "joined_firm_year": "Year the person first joined the firm in any role (equal to ceo_start_year when hired as CEO)",
            "founder": ("Person founded the firm", "1 = yes, 0 = no"),
            "source": "Where the information was found",
        },
    },
    "branding_codes.csv": {
        "description": "One row per candidate firm: branding strategy coded from company materials (one code per firm).",
        "mimics": "Hand coding of branding strategy following Nath and Mahajan (2008)",
        "unit": "firm",
        "key": ["gvkey"],
        "columns": {
            "gvkey": "Firm key",
            "brand_code": ("Branding strategy", "corporate; house_of_brands; mixed; insufficient_information"),
            "main_source": "Main material used for the code",
        },
    },
    "crsp_monthly.csv": {
        "description": "One row per security and month, January 1999 to December 2011, for the securities of the "
                       "candidate firms.",
        "mimics": "CRSP Monthly Stock File (msf)",
        "unit": "security-month",
        "key": ["permno", "date"],
        "columns": {
            "permno": "Synthetic CRSP-style security key (link to gvkey through ccm_link.csv)",
            "date": ("Last trading day of the month", "YYYY-MM-DD"),
            "ret": ("Holding-period return including dividends; missing in a security's first month", "decimal"),
            "prc": ("Closing price; a negative value is the bid/ask average when there was no trade", "USD"),
            "shrout": ("Shares outstanding", "thousands"),
        },
    },
    "ccm_link.csv": {
        "description": "One row per link between a Compustat firm and a CRSP security over a date range.",
        "mimics": "CRSP/Compustat Merged link table (ccmxpf_linktable)",
        "unit": "firm-security link",
        "key": ["gvkey", "lpermno", "linkdt"],
        "columns": {
            "gvkey": "Firm key",
            "lpermno": "Linked CRSP permno",
            "linktype": ("Link type", "LC = link research complete; LU = unresearched link"),
            "linkprim": ("Primary-link marker", "P = primary; C = primary (Compustat); J = secondary share class"),
            "linkdt": ("First date the link is valid", "YYYY-MM-DD"),
            "linkenddt": ("Last date the link is valid", "YYYY-MM-DD, or E = still valid"),
        },
    },
    "ff3_factors_monthly.csv": {
        "description": "One row per month, 1999-2011: market, size and value factors and the risk-free rate.",
        "mimics": "Fama-French three-factor file (Kenneth French data library); values synthetic",
        "unit": "month",
        "key": ["yyyymm"],
        "columns": {
            "yyyymm": ("Month", "YYYYMM"),
            "mkt_rf": ("Market return minus the risk-free rate", "percent per month"),
            "smb": ("Small-minus-big size factor", "percent per month"),
            "hml": ("High-minus-low book-to-market factor", "percent per month"),
            "rf": ("One-month risk-free rate", "percent per month"),
        },
    },
    "momentum_factor_monthly.csv": {
        "description": "One row per month, 1999-2011: the momentum factor (a separate file in the data library).",
        "mimics": "Momentum factor file (Kenneth French data library); values synthetic",
        "unit": "month",
        "key": ["yyyymm"],
        "columns": {
            "yyyymm": ("Month", "YYYYMM"),
            "mom": ("Momentum (up-minus-down) factor", "percent per month"),
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    for name, df in build(r).items():
        dec = {"ret": 6, "prc": 4} if name == "crsp_monthly.csv" else (2 if "factor" in name else 3)
        ms.save_csv(df, DATA_DIR, name, decimals=dec)
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
