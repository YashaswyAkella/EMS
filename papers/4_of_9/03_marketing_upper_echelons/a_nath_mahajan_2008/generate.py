"""
Synthetic raw data for:
    Nath, P., & Mahajan, V. (2008), "Chief Marketing Officers: A Study of Their Presence in
    Firms' Top Management Teams," Journal of Marketing, 72(1), 65-81.

What the methodology section describes (paraphrased; page/table references to the paper):
    - Compustat for ALL listed firms: the sales screen (>= $250M in 2002), R&D and advertising
      intensity, employees, profits, sales growth and Tobin's q; industry medians and the HHI are
      computed over every Compustat firm in the two-digit SIC (pp. 70-72)
                                                   -> data/compustat_company.csv
                                                   -> data/compustat_funda_annual.csv
    - Compustat segment sales for the entropy measure of diversification (p. 71)
                                                   -> data/compustat_segments.csv
    - Executive officers listed in 10-K / proxy filings, 2000-2004: the TMT, CMO presence
      (a title containing "marketing"), COO presence, divisional heads (pp. 71-72)
                                                   -> data/tmt_officer_listings.csv
    - Biographies coded by trained research assistants: functional experience, years in the firm
      before becoming CEO, CEO tenure (pp. 71-72) -> data/executive_career_spells.csv
    - Branding strategy coded independently by two coders, then discussed, residual
      disagreements resolved by a researcher (p. 71)
                                                   -> data/branding_strategy_codes.csv
    - Consumer profile (B2C / B2B / mixed) coded from the 10-K business description (p. 72)
                                                   -> data/customer_profile_codes.csv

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

TITLE = "Nath & Mahajan (2008), Chief Marketing Officers in Top Management Teams"
SEED = 20270332
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants (paper references; everything marked "assumed" is ours)
# --------------------------------------------------------------------------- #
FUNDA_YEARS = list(range(1998, 2005))  # 1998 is needed for 1999 sales growth (Table 3, note d)
TMT_YEARS = list(range(2000, 2005))    # observation period 2000-2004 (p. 70)
SALES_SCREEN = 250.0                   # sales of at least $250M in fiscal 2002 (p. 70)

# Two-digit SIC industries of the final sample with their firm counts (p. 70, footnote 7).
# Everything else in each tuple is assumed: number of other Compustat firms, reference R&D/sales
# and advertising/sales medians, an industry shift in CMO propensity (roughly reproducing the
# industry CMO rates in footnote 12), a target HHI (p. 79 says .02 for SIC 28, .04 for SIC 73,
# range .02-.18), and plausible four-digit SICs.
#        sic2: (label, n_sample, n_near_miss, n_other, rd_ref, ad_ref, cmo_shift, hhi, sic4)
IND = {
    73: ("Business services", 38, 3, 300, 0.120, 0.012, 0.55, 0.026,
         [7372, 7373, 7370, 7371, 7374, 7379, 7389]),
    35: ("Industrial machinery and equipment", 37, 3, 260, 0.050, 0.008, 0.00, 0.030,
         [3571, 3572, 3576, 3577, 3559, 3561, 3585, 3550]),
    36: ("Electrical and electronic equipment", 29, 2, 300, 0.090, 0.008, -0.05, 0.030,
         [3674, 3661, 3663, 3679, 3672, 3630, 3690]),
    28: ("Chemicals and allied products", 21, 2, 520, 0.150, 0.020, -0.85, 0.020,
         [2834, 2836, 2835, 2821, 2851, 2844, 2860]),
    38: ("Instruments and related products", 19, 2, 260, 0.090, 0.010, 0.40, 0.028,
         [3841, 3845, 3826, 3829, 3861, 3842, 3823]),
    30: ("Rubber and miscellaneous plastic products", 7, 1, 90, 0.018, 0.010, -0.20, 0.060,
         [3089, 3081, 3011, 3060]),
    34: ("Fabricated metal products", 6, 0, 90, 0.012, 0.007, -0.35, 0.060, [3490, 3420, 3411, 3440]),
    25: ("Furniture and fixtures", 4, 0, 45, 0.012, 0.020, -0.35, 0.120, [2520, 2511, 2531]),
    26: ("Paper and allied products", 3, 0, 60, 0.010, 0.010, -0.30, 0.085, [2621, 2650, 2670]),
    33: ("Primary metal industries", 3, 0, 75, 0.008, 0.004, -0.30, 0.070, [3312, 3350, 3360]),
}
# Industries that do not report R&D (removed by the paper's innovation filter, p. 70). Assumed sizes.
RETAIL = {
    53: ("General merchandise stores", 50, [5311, 5331, 5399]),
    54: ("Food stores", 45, [5411, 5412]),
    58: ("Eating and drinking places", 70, [5812]),
    59: ("Miscellaneous retail", 80, [5912, 5940, 5990, 5961]),
}
TECH = (73, 35, 36, 38, 28)

# Year effects for the whole universe (assumed; the dot-com bust hits 2001-2002).
GROWTH_MED = {1999: 0.08, 2000: 0.12, 2001: -0.05, 2002: -0.02, 2003: 0.05, 2004: 0.10}
TECH_GROWTH_SHIFT = {1999: 0.04, 2000: 0.08, 2001: -0.10, 2002: -0.06, 2003: 0.0, 2004: 0.02}
Q_MED = {1998: 1.9, 1999: 2.4, 2000: 2.0, 2001: 1.5, 2002: 1.2, 2003: 1.5, 2004: 1.6}
ROA_MED = {1998: 0.03, 1999: 0.03, 2000: 0.02, 2001: -0.01, 2002: -0.01, 2003: 0.01, 2004: 0.03}

# Firm-level latent traits of the hand-coded frame firms. Correlations follow Table 1 (p. 73),
# inflated where the observed measure is binary, zero-inflated or noisy.
VARS = ["innov", "diff", "brand", "div", "mktg", "gm", "outsider", "size", "tenure", "coo",
        "divis", "prior", "b2c"]
R_TABLE1 = {
    ("innov", "diff"): -.05, ("innov", "brand"): .45, ("innov", "div"): -.15, ("innov", "mktg"): .07,
    ("innov", "gm"): -.13, ("innov", "outsider"): .01, ("innov", "size"): -.15, ("innov", "tenure"): -.07,
    ("innov", "coo"): -.09, ("innov", "divis"): .04, ("innov", "prior"): .04, ("innov", "b2c"): -.24,
    ("diff", "brand"): -.09, ("diff", "div"): .06, ("diff", "mktg"): .15, ("diff", "gm"): .03,
    ("diff", "outsider"): .12, ("diff", "size"): .07, ("diff", "tenure"): -.12, ("diff", "coo"): .08,
    ("diff", "divis"): .02, ("diff", "prior"): .12, ("diff", "b2c"): .43,
    ("brand", "div"): -.33, ("brand", "mktg"): .03, ("brand", "gm"): -.10, ("brand", "outsider"): .05,
    ("brand", "size"): -.32, ("brand", "tenure"): .11, ("brand", "coo"): .06, ("brand", "divis"): -.08,
    ("brand", "prior"): .07, ("brand", "b2c"): -.42,
    ("div", "mktg"): -.15, ("div", "gm"): .04, ("div", "outsider"): .04, ("div", "size"): .43,
    ("div", "tenure"): -.13, ("div", "coo"): -.07, ("div", "divis"): .21, ("div", "prior"): -.13,
    ("div", "b2c"): .19,
    ("mktg", "gm"): .04, ("mktg", "outsider"): -.05, ("mktg", "size"): -.07, ("mktg", "tenure"): -.04,
    ("mktg", "coo"): .03, ("mktg", "divis"): .08, ("mktg", "prior"): .10, ("mktg", "b2c"): .13,
    ("gm", "outsider"): -.01, ("gm", "size"): .17, ("gm", "tenure"): .05, ("gm", "coo"): .05,
    ("gm", "divis"): .10, ("gm", "prior"): -.12, ("gm", "b2c"): .04,
    ("outsider", "size"): -.05, ("outsider", "tenure"): -.05, ("outsider", "coo"): .03,
    ("outsider", "divis"): .02, ("outsider", "prior"): .00, ("outsider", "b2c"): .08,
    ("size", "tenure"): -.10, ("size", "coo"): .05, ("size", "divis"): .19, ("size", "prior"): -.08,
    ("size", "b2c"): .18,
    ("tenure", "coo"): .13, ("tenure", "divis"): -.08, ("tenure", "prior"): -.02, ("tenure", "b2c"): -.18,
    ("coo", "divis"): -.09, ("coo", "prior"): .07, ("coo", "b2c"): .02,
    ("divis", "prior"): -.08, ("divis", "b2c"): .05,
    ("prior", "b2c"): -.03,
}
INFLATE = {"brand": 1.25, "outsider": 1.25, "coo": 1.25, "b2c": 1.15, "div": 1.15, "mktg": 1.5,
           "gm": 1.3, "prior": 1.0, "divis": 1.1}

# CMO propensity (latent index; signs follow Table 2, magnitudes assumed and tuned).
# The cut-off is set so that 42% of frame firm-years have a CMO (p. 70: 39%-44% by year); the
# firm-level spread and AR(1) noise reproduce the persistence on p. 70 (25% always, 41% never).
CMO = {"innov": 0.55, "diff": 0.60, "brand": 1.00, "div": -0.15, "div_x_size": 0.70, "mktg": 0.75,
       "gm": -0.80, "outsider": 1.10, "size": 0.15, "tenure": -0.10, "coo": -0.30, "divis": -0.10,
       "b2c": -0.70, "firm_sd": 1.40, "ar_phi": 0.60, "ar_sd": 0.80, "share": 0.42}
CMO_YEAR = {2000: 0.0, 2001: 0.03, 2002: 0.10, 2003: -0.03, 2004: -0.12}

SEG_NAMES = ["Industrial Products", "Specialty Products", "Systems", "Components", "Services",
             "Consumer Products", "Medical Products", "Software Solutions", "Performance Materials",
             "Packaging", "Instruments", "Networks", "Energy Products", "Electronics", "Imaging",
             "Diagnostics", "Enterprise Solutions", "Process Equipment", "Coatings", "Controls"]
REGIONS = ["North America", "Europe", "Asia Pacific", "International", "Latin America", "Americas"]
OTHER_SIC2_FOR_SEGMENTS = [20, 27, 28, 30, 34, 35, 36, 37, 38, 50, 73, 87]

# Officer titles by internal role (synthetic templates; the CMO rule is applied by students)
TITLES = {
    "CEO": ["Chairman and Chief Executive Officer", "President and Chief Executive Officer",
            "Chairman, President and Chief Executive Officer", "Chief Executive Officer",
            "Chief Executive Officer and Director"],
    "CFO": ["Senior Vice President and Chief Financial Officer",
            "Executive Vice President and Chief Financial Officer",
            "Vice President, Finance and Chief Financial Officer", "Chief Financial Officer",
            "Vice President and Chief Financial Officer"],
    "FIN": ["Vice President, Finance and Treasurer", "Senior Vice President, Finance"],
    "COO": ["President and Chief Operating Officer", "Executive Vice President and Chief Operating Officer",
            "Chief Operating Officer"],
    "CMO": ["Vice President, Marketing", "Senior Vice President, Marketing", "Executive Vice President, Marketing",
            "Senior Vice President, Sales and Marketing", "Vice President, Marketing and Business Development",
            "Vice President, Corporate Marketing", "Senior Vice President, Global Marketing",
            "Executive Vice President, Worldwide Marketing", "Senior Vice President, Corporate Branding",
            "Sr. VP Sales & Mktg.", "VICE PRESIDENT, MARKETING"],
    "CMO_TITLED": ["Senior Vice President and Chief Marketing Officer",
                   "Executive Vice President and Chief Marketing Officer", "Chief Marketing Officer",
                   "Vice President, Marketing and Chief Marketing Officer"],
    "SALES": ["Vice President, Sales", "Senior Vice President, Worldwide Sales", "Executive Vice President, Sales",
              "Vice President, Domestic Sales", "Senior Vice President, Sales and Customer Service"],
    "GC": ["Vice President, General Counsel and Secretary", "Senior Vice President, General Counsel",
           "General Counsel and Corporate Secretary"],
    "RD": ["Senior Vice President, Research and Development", "Chief Technology Officer",
           "Vice President, Engineering", "Executive Vice President and Chief Scientific Officer"],
    "HR": ["Senior Vice President, Human Resources", "Vice President, Human Resources",
           "Chief Human Resources Officer"],
    "IT": ["Vice President and Chief Information Officer", "Chief Information Officer"],
    "OPS": ["Senior Vice President, Operations", "Vice President, Manufacturing",
            "Senior Vice President, Global Operations", "Vice President, Supply Chain"],
    "CTRL": ["Vice President and Controller", "Corporate Controller and Chief Accounting Officer",
             "Vice President and Treasurer", "Treasurer"],
    "STRAT": ["Senior Vice President, Corporate Development", "Vice President, Strategic Planning",
              "Vice President, Business Development"],
    "COMM": ["Vice President, Corporate Communications", "Vice President, Investor Relations"],
    "PRES": ["President"],
}
DIV_TITLES = ["President, {s} Group", "Executive Vice President and President, {s} Division",
              "Group Vice President, {s}", "Senior Vice President and General Manager, {s}"]
REG_TITLES = ["President, {r} Operations", "Executive Vice President, {r}"]
# Function codes used by the (synthetic) research assistants when coding biographies
ROLE_FUNCTION = {"CEO": "general_mgmt_top", "COO": "general_mgmt_top", "PRES": "general_mgmt_top",
                 "DIV": "general_mgmt_unit", "CFO": "finance", "FIN": "finance", "CMO": "marketing",
                 "SALES": "sales", "GC": "legal", "RD": "rnd_engineering", "HR": "human_resources",
                 "IT": "information_technology", "OPS": "operations", "CTRL": "accounting",
                 "STRAT": "strategy_bd", "COMM": "communications"}
MKT_FUNCS = ["marketing", "sales", "brand_management", "advertising", "customer_service"]
OTHER_ROLES = ["GC", "CTRL", "RD", "HR", "OPS", "SALES", "STRAT", "IT", "COMM", "OPS", "RD", "SALES"]
OTHER_ROLE_W = np.array([.14, .11, .11, .09, .09, .09, .07, .06, .04, .07, .06, .07])


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #
def datadate(fyear: int, fyr: int) -> str:
    """Compustat convention: fiscal years ending Jan-May belong to the previous fyear."""
    cal_year = fyear + 1 if fyr <= 5 else fyear
    return f"{cal_year}-{fyr:02d}-{calendar.monthrange(cal_year, fyr)[1]:02d}"


def segment_structure(r, n_seg, evenness):
    shares = r.dirichlet(np.full(n_seg, evenness))
    return np.sort(shares)[::-1]


def latent_corr() -> np.ndarray:
    k = len(VARS)
    c = np.eye(k)
    for (a, b), v in R_TABLE1.items():
        i, j = VARS.index(a), VARS.index(b)
        v = v * INFLATE.get(a, 1.0) * INFLATE.get(b, 1.0)
        c[i, j] = c[j, i] = float(np.clip(v, -0.85, 0.85))
    return ms.nearest_psd(c)


def top_share(x: np.ndarray, share: float) -> np.ndarray:
    """1 for the top `share` of x (rank-based, so the share is exact)."""
    n_on = int(round(share * len(x)))
    out = np.zeros(len(x), dtype=int)
    out[np.argsort(-x)[:n_on]] = 1
    return out


def hhi_scale(frame_sales: np.ndarray, other_sales: np.ndarray, target: float, cap: float) -> float:
    """Scale factor for non-frame firms' sales (each capped at `cap`) that brings the industry
    HHI closest to target."""
    f1, f2 = frame_sales.sum(), (frame_sales ** 2).sum()
    grid = np.exp(np.linspace(np.log(0.1), np.log(80.0), 600))
    o = np.minimum(np.outer(grid, other_sales), cap)
    hhi = (f2 + (o ** 2).sum(axis=1)) / (f1 + o.sum(axis=1)) ** 2
    return float(grid[np.argmin(np.abs(hhi - target))])


# --------------------------------------------------------------------------- #
# 2. Frame firms (the firms the authors would hand-code) and their traits
# --------------------------------------------------------------------------- #
def frame_firms(r: np.random.Generator) -> pd.DataFrame:
    rows = []
    for sic2, (lab, n_s, n_nm, *_rest) in IND.items():
        sic4s = IND[sic2][8]
        for j in range(n_s + n_nm):
            rows.append({"sic2": sic2, "sic": int(r.choice(sic4s)), "role": "sample" if j < n_s else "near_miss"})
    fr = pd.DataFrame(rows)
    n = len(fr)
    z = ms.corr_normal(n, latent_corr(), r)
    for k, v in enumerate(VARS):
        fr["z_" + v] = z[:, k]
    fr["brand"] = top_share(fr["z_brand"].to_numpy(), 0.53)
    fr["b2c_mixed"] = top_share(fr["z_b2c"].to_numpy(), 0.43)
    fr["b2c_pure"] = top_share(fr["z_b2c"].to_numpy(), 0.09)
    fr["coo0"] = top_share(fr["z_coo"].to_numpy(), 0.31)
    fr["outsider0"] = top_share(fr["z_outsider"].to_numpy(), 0.32)
    # diversification: ~55% single-segment firms (p. 71: "a large proportion ... zero")
    fr["diversified"] = top_share(fr["z_div"].to_numpy(), 0.45)
    fr["log_emp02"] = 8.50 + 1.40 * fr["z_size"]
    fr["divis_share"] = np.maximum(0.0, 0.155 + 0.18 * fr["z_divis"])
    fr["tmt_size"] = np.clip(np.round(8.9 + 4.4 * (0.85 * r.normal(size=n) + 0.3 * fr["z_size"])), 4, 25).astype(int)
    fr["p_mktg"] = ms.logistic(-3.4 + 1.35 * fr["z_mktg"])
    # divisional heads already count as general-management experience; other officers in
    # divisionalised firms are less likely to have it (keeps Table 1's modest r = .27)
    fr["p_gm"] = ms.logistic(-1.05 + 1.10 * fr["z_gm"] - 3.0 * (fr["divis_share"] - 0.155))
    # business-segment structure (number of segments and base sales shares) -> entropy
    q85, q95 = np.quantile(fr["z_div"], 0.85), np.quantile(fr["z_div"], 0.95)
    structs, ent = [], []
    for zd, dv in zip(fr["z_div"], fr["diversified"]):
        n_seg = 1 if dv == 0 else 2 + int(zd > q85) + int(zd > q95)
        base = segment_structure(r, n_seg, 0.9 + 0.6 * max(zd, 0)) if n_seg > 1 else np.array([1.0])
        structs.append(base)
        ent.append(float(-(base * np.log(base)).sum()))
    fr["seg_base"] = pd.Series(structs, index=fr.index, dtype=object)
    fr["entropy"] = ent
    # performance traits (assumed DGP for Table 3; there is no CMO term anywhere, and the growth
    # factor is independent of the traits that drive CMO presence)
    fr["roa_firm"] = 0.055 + 0.06 * r.normal(size=n)
    fr["growth_firm"] = (0.05 + 0.10 * r.normal(size=n) - 0.12 * (fr["entropy"] - 0.30)
                         - 1.0 * (fr["roa_firm"] - 0.055))
    tech = fr["sic2"].isin([73, 36, 38, 28]).to_numpy()
    fr["q_bubble"] = (np.exp(1.0 * r.normal(size=n)) - np.exp(0.5)) * np.where(tech, 1.2, 0.45)
    return fr


# --------------------------------------------------------------------------- #
# 3. Compustat-style universe: company header + annual fundamentals
# --------------------------------------------------------------------------- #
def build_ceo_paths(r: np.random.Generator, fr: pd.DataFrame) -> dict:
    """CEO tenure in 2000, outsider status and CEO changes (a change in ~10.6% of firm-years, p. 77)."""
    paths = {}
    for i, f in fr.iterrows():
        if r.random() < 0.18:
            ten0 = int(r.integers(8, 33))
        else:
            ten0 = int(np.floor(r.exponential(3.4) * np.exp(0.25 * f.z_tenure)))
        path = {2000: {"new": False, "outsider": int(f.outsider0), "start": 2000 - ten0}}
        for t in TMT_YEARS[1:]:
            if r.random() < 0.10:
                outs = int(r.random() < ms.logistic(-0.8 + 1.0 * f.z_outsider))
                path[t] = {"new": True, "outsider": outs, "start": t}
            else:
                path[t] = dict(path[t - 1], new=False)
        paths[i] = path
    return paths


def sales_path(log_s02: float, growth: dict) -> dict:
    log_s = {2002: log_s02}
    for t in (2003, 2004):
        log_s[t] = log_s[t - 1] + np.log1p(max(growth[t], -0.7))
    for t in (2001, 2000, 1999, 1998):
        log_s[t] = log_s[t + 1] - np.log1p(max(growth[t + 1], -0.7))
    return log_s


def build_compustat(r: np.random.Generator, fr: pd.DataFrame, ceo_paths: dict):
    n_fr = len(fr)
    # ---- frame firm sizes (they all pass the 2002 sales screen) ---------------------------
    log_spe = np.log(0.24) + 0.40 * r.normal(size=n_fr)                     # sales per employee, $M
    log_s02 = fr["log_emp02"].to_numpy() + log_spe                          # log sales ($M), 2002
    floor = np.log(SALES_SCREEN) + r.uniform(0.05, 0.6, n_fr)
    fr["log_sale02"] = np.maximum(log_s02, floor)
    fr["fyr"] = r.choice([12] * 7 + [3, 6, 9, 1, 10], size=n_fr)
    fr["first_year"] = 1998
    sample_idx = np.where(fr["role"] == "sample")[0]
    late = r.choice(sample_idx, 2, replace=False)                           # Table 3: N = 165 for growth
    fr.loc[late, "first_year"] = 1999
    no_mkt = r.choice(np.setdiff1d(sample_idx, late), 11, replace=False)    # Table 3: N = 156 for q

    # ---- other Compustat firms in the same and in retail industries ----------------------
    others = []
    for sic2, spec in list(IND.items()) + list(RETAIL.items()):
        retail = sic2 in RETAIL
        n_other = spec[1] if retail else spec[3]
        sic4s = spec[2] if retail else spec[8]
        mu = np.log(260) if retail else (np.log(45) if sic2 in TECH else np.log(150))
        sd = 1.4 if retail else (1.6 if sic2 in TECH else 1.4)
        for _ in range(n_other):
            z_size = r.normal()
            others.append({"sic2": sic2, "sic": int(r.choice(sic4s)), "log_s02": mu + sd * z_size,
                           "size_c_raw": sd * z_size, "retail": retail})
    ot = pd.DataFrame(others)
    # HHI calibration: cap and rescale non-frame firms' sales within each industry (assumed targets)
    for sic2, spec in IND.items():
        fs = np.exp(fr.loc[fr.sic2 == sic2, "log_sale02"].to_numpy())
        m = (ot.sic2 == sic2).to_numpy()
        cap = np.log(np.sort(fs)[-2])          # no single non-frame giant dominates the industry
        c = hhi_scale(fs, np.exp(ot.loc[m, "log_s02"].to_numpy()), spec[7], float(np.exp(cap)))
        ot.loc[m, "log_s02"] = np.minimum(ot.loc[m, "log_s02"] + np.log(c), cap)

    other_rows = []
    for k, o in ot.iterrows():
        sic2 = int(o.sic2)
        start = 1998 if r.random() < 0.7 else int(r.integers(1999, 2004))
        end = 2004 if r.random() < 0.8 else int(r.integers(max(start, 2000), 2004))
        fyr = int(r.choice([12] * 7 + [3, 6, 9, 1, 10]))
        rd_ref, ad_ref = (np.nan, 0.03) if o.retail else (IND[sic2][4], IND[sic2][5])
        # R&D intensity falls with (pre-rescaling) size: small firms are the R&D-heavy ones
        rd_level = np.nan if o.retail else np.log(rd_ref) - 0.30 * o.size_c_raw + 1.0 * r.normal()
        ad_level = np.log(ad_ref) + 0.9 * r.normal()
        reports_xrd = (not o.retail) and r.random() > 0.12
        reports_xad = r.random() < (0.55 if o.retail else 0.38)
        has_mkt = r.random() > 0.08
        at_turn = np.exp(np.log(1.6 if sic2 in (28, 73) else 1.1) + 0.45 * r.normal())
        lev = np.clip(0.2 + 0.12 * r.normal(), 0, 0.7)
        price = np.exp(np.log(12) + 0.9 * r.normal())
        roa_f = (0.0 if o.retail else -0.03) + 0.10 * r.normal() + 0.03 * o.size_c_raw
        spe = np.exp(np.log(0.15 if o.retail else 0.22) + 0.45 * r.normal())
        qf = 0.35 * r.normal()
        g_f = 0.05 * r.normal()
        gg = {t: GROWTH_MED[t] + (TECH_GROWTH_SHIFT[t] if sic2 in TECH else 0.0) + g_f + 0.22 * r.normal()
              for t in range(1999, 2005)}
        log_s = sales_path(o.log_s02, gg)
        csho = np.nan
        for t in range(start, end + 1):
            sale = float(np.exp(log_s[t]))
            at = sale * at_turn * np.exp(0.08 * r.normal())
            ni = (ROA_MED[t] + roa_f + 0.06 * r.normal()) * at
            debt = lev * at
            dlc = debt * r.uniform(0.05, 0.4)
            q = Q_MED[t] * (1.25 if sic2 in (73, 36, 38, 28) else 0.85) * np.exp(qf + 0.25 * r.normal())
            mv = max(q * at - debt, 0.05 * at)
            if np.isnan(csho):
                csho = mv / price
            csho_t = csho * np.exp(0.03 * r.normal())
            other_rows.append({
                "gvkey_tmp": n_fr + k, "fyear": t, "fyr": fyr, "sale": sale, "at": at,
                "xrd": float(np.exp(rd_level + 0.15 * r.normal())) * sale if reports_xrd else np.nan,
                "xad": float(np.exp(ad_level + 0.15 * r.normal())) * sale if reports_xad else np.nan,
                "emp": sale / spe / 1000.0, "ni": ni, "oiadp": ni + at * (0.04 + 0.03 * r.normal()),
                "prcc_f": mv / csho_t if has_mkt else np.nan, "csho": csho_t if has_mkt else np.nan,
                "dltt": debt - dlc, "dlc": dlc, "act": at * r.uniform(0.3, 0.7), "lct": at * r.uniform(0.15, 0.45),
                "pstk": 0.0 if r.random() < 0.9 else at * r.uniform(0.005, 0.05),
            })
    of = pd.DataFrame(other_rows)
    # industry-year medians among the other firms (close to the medians over all firms)
    of = of.sort_values(["gvkey_tmp", "fyear"])
    prev = of.groupby("gvkey_tmp")["sale"].shift(1)
    tmp = of.assign(sic2=of["gvkey_tmp"].map(dict(zip(n_fr + np.arange(len(ot)), ot["sic2"]))),
                    rd=of.xrd / of.sale, ad=of.xad / of.sale, roa=of.ni / of["at"], g=of.sale / prev - 1)
    med = tmp.groupby(["sic2", "fyear"])[["rd", "ad", "roa", "g"]].median()
    q_med = (tmp.assign(q=(tmp.prcc_f * tmp.csho + tmp.dltt + tmp.dlc) / tmp["at"])
             .groupby(["sic2", "fyear"])["q"].median())

    # ---- frame firms: ratios from latent traits; q from the realised, industry-adjusted ratios
    rd_shift = {28: -1.30, 73: -0.85, 36: -0.60, 38: -0.55, 35: -0.55}
    funda_rows = []
    for i, f in fr.iterrows():
        sic2 = int(f.sic2)
        rd_ref, ad_ref = IND[sic2][4], IND[sic2][5]
        rd_level = np.log(rd_ref) + rd_shift.get(sic2, -0.50) + 1.0 * f.z_innov
        ad_level = np.log(ad_ref) + 0.05 + 0.95 * f.z_diff + 0.30 * f.b2c_mixed
        at_turn = np.exp(np.log(1.05) + 0.30 * r.normal())
        lev = np.clip(0.18 + 0.10 * r.normal(), 0.0, 0.55)
        price02 = np.exp(np.log(28) + 0.5 * r.normal())
        g = {}
        for t in range(1999, 2005):
            shift = TECH_GROWTH_SHIFT[t] if sic2 in TECH else 0.0
            jump = 0.60 * r.uniform(0.3, 1.0) if r.random() < 0.07 else 0.0   # acquisitions
            g[t] = GROWTH_MED[t] + shift + f.growth_firm + 0.32 * r.normal() + jump
        log_s = sales_path(f.log_sale02, g)
        yrs = [t for t in FUNDA_YEARS if t >= f.first_year]
        rd_r = {t: float(np.exp(rd_level + 0.12 * r.normal())) for t in yrs}
        ad_r = {t: float(np.exp(ad_level + 0.15 * r.normal())) for t in yrs}
        roa = {t: ROA_MED[t] + f.roa_firm + 0.035 * r.normal() for t in yrs}
        obs = [t for t in TMT_YEARS]
        rd_dev = np.mean([rd_r[t] - med.loc[(sic2, t), "rd"] for t in obs])
        ad_dev = np.mean([ad_r[t] - med.loc[(sic2, t), "ad"] for t in obs])
        roa_dev = np.mean([roa[t] - med.loc[(sic2, t), "roa"] for t in obs])
        g_dev = np.mean([g[t] - med.loc[(sic2, t), "g"] for t in obs])
        outs = np.mean([ceo_paths[i][t]["outsider"] for t in obs])
        # Tobin's q (assumed DGP with the signs of Table 3, Model 1a); no CMO term
        q_dev = (0.25 + 5.5 * rd_dev + 10.0 * ad_dev - 0.60 * outs + 0.23 * (f.log_emp02 - 8.50)
                 + 2.4 * roa_dev + 2.8 * g_dev + 0.85 * r.normal())
        csho0 = np.nan
        for t in yrs:
            sale = float(np.exp(log_s[t]))
            emp = float(np.exp(f.log_emp02 + 0.75 * (log_s[t] - f.log_sale02) + 0.04 * r.normal()))
            at = sale * at_turn * np.exp(0.06 * r.normal())
            debt = lev * at
            dlc = debt * r.uniform(0.05, 0.3)
            q = q_med.loc[(sic2, t)] + q_dev + 0.35 * r.normal()
            if t <= 1999:  # late-1990s valuations: large idiosyncratic swings
                q += f.q_bubble * (1.0 if t == 1999 else 0.6)
            q = max(q, 0.45)
            mv = max(q * at - debt, 0.08 * at)
            if np.isnan(csho0):
                csho0 = mv / price02 * np.exp(0.3 * r.normal())
            csho = csho0 * (1 + 0.015 * (t - 1998)) * np.exp(0.02 * r.normal())
            ni = roa[t] * at
            funda_rows.append({
                "gvkey_tmp": i, "fyear": t, "fyr": int(f.fyr), "sale": sale, "at": at,
                "xrd": rd_r[t] * sale, "xad": ad_r[t] * sale, "emp": emp / 1000.0, "ni": ni,
                "oiadp": ni + at * (0.035 + 0.02 * r.normal()), "prcc_f": mv / csho, "csho": csho,
                "dltt": debt - dlc, "dlc": dlc, "act": at * r.uniform(0.35, 0.6), "lct": at * r.uniform(0.18, 0.35),
                "pstk": 0.0 if r.random() < 0.93 else at * r.uniform(0.005, 0.03),
            })
    ff = pd.DataFrame(funda_rows)
    # scattered single unreported years for some sample firms (Model 1 has 645 of 668 firm-years)
    cand = ff.index[ff["gvkey_tmp"].isin(sample_idx) & ff["fyear"].between(2000, 2003)].to_numpy()
    gaps = r.choice(cand, 23, replace=False)
    ff.loc[gaps[:15], "xad"] = np.nan
    ff.loc[gaps[15:], "xrd"] = np.nan
    ff.loc[ff["gvkey_tmp"].isin(no_mkt), ["prcc_f", "csho"]] = np.nan

    # Large non-frame firms in R&D-reporting industries must fail the "no missing data" screen
    s02 = of[of.fyear == 2002].set_index("gvkey_tmp")["sale"]
    big = s02[s02 >= SALES_SCREEN].index
    for g_id in big:
        if ot.loc[g_id - n_fr, "retail"]:
            continue
        rows = (of.gvkey_tmp == g_id).to_numpy()
        if r.random() < 0.82:
            of.loc[rows, "xad"] = np.nan      # never reports advertising
        else:
            of.loc[rows, "xrd"] = np.nan      # never reports R&D
    funda = pd.concat([ff, of], ignore_index=True)

    # identifiers: shuffle so that frame firms are not recognisable from their keys
    n_all = n_fr + len(ot)
    keys = r.permutation(ms.gvkeys(n_all))
    funda["gvkey"] = keys[funda["gvkey_tmp"].to_numpy()]
    funda["datadate"] = [datadate(int(y), int(m)) for y, m in zip(funda.fyear, funda.fyr)]
    funda = funda.sort_values(["gvkey", "fyear"]).reset_index(drop=True)

    comp = pd.concat([
        pd.DataFrame({"gvkey_tmp": np.arange(n_fr), "sic": fr["sic"].to_numpy()}),
        pd.DataFrame({"gvkey_tmp": n_fr + np.arange(len(ot)), "sic": ot["sic"].to_numpy()}),
    ], ignore_index=True)
    comp["gvkey"] = keys[comp["gvkey_tmp"].to_numpy()]
    comp = comp.sort_values("gvkey").reset_index(drop=True)
    comp["conm"] = [f"FIRM {k:06d} CORP" for k in comp["gvkey"]]
    comp["first_fyear"] = comp["gvkey"].map(funda.groupby("gvkey")["fyear"].min())
    comp["last_fyear"] = comp["gvkey"].map(funda.groupby("gvkey")["fyear"].max())
    comp = comp[comp["first_fyear"].notna()]
    fr["gvkey"] = keys[np.arange(n_fr)]
    funda_out = funda[["gvkey", "fyear", "datadate", "fyr", "sale", "at", "xrd", "xad", "emp", "ni", "oiadp",
                       "prcc_f", "csho", "dltt", "dlc", "act", "lct", "pstk"]]
    comp_out = comp[["gvkey", "conm", "sic", "first_fyear", "last_fyear"]].astype(
        {"first_fyear": int, "last_fyear": int})
    big_other_keys = keys[np.array(list(big), dtype=int)] if len(big) else np.array([], dtype=int)
    return comp_out, funda_out, big_other_keys


# --------------------------------------------------------------------------- #
# 4. Business and geographic segments
# --------------------------------------------------------------------------- #
def build_segments(r, fr, funda, big_other_keys, comp):
    sic_of = comp.set_index("gvkey")["sic"]
    rows = []
    frame_keys = fr["gvkey"].to_numpy()
    frame_base = dict(zip(fr["gvkey"], fr["seg_base"]))
    all_keys = list(frame_keys) + [k for k in big_other_keys]
    for gk in all_keys:
        sic4 = int(sic_of[gk])
        sic2 = sic4 // 100
        if gk in frame_base:
            base = frame_base[gk]
            n_seg = len(base)
        else:
            n_seg = int(r.choice([1, 1, 1, 2, 2, 3, 4]))
            base = segment_structure(r, n_seg, 1.5) if n_seg > 1 else np.array([1.0])
        seg_sics = [sic4]
        for s in range(1, n_seg):
            if r.random() < 0.5:
                seg_sics.append(sic2 * 100 + int(r.integers(10, 99)))
            else:
                o2 = int(r.choice([x for x in OTHER_SIC2_FOR_SEGMENTS if x != sic2]))
                seg_sics.append(o2 * 100 + int(r.integers(10, 99)))
        names = list(r.choice(SEG_NAMES, n_seg, replace=False))
        fy = funda[(funda.gvkey == gk) & funda.fyear.between(2000, 2004)]
        n_geo = int(r.choice([0, 2, 3, 4], p=[0.25, 0.35, 0.25, 0.15]))
        geo_base = segment_structure(r, n_geo, 2.0) if n_geo else None
        geo_names = ["United States"] + list(r.choice(["Europe", "Asia Pacific", "Canada", "Latin America",
                                                       "Other International"], max(n_geo - 1, 0), replace=False))
        for _, row in fy.iterrows():
            shares = base if n_seg == 1 else r.dirichlet(base * 120)
            dd = row["datadate"]
            versions = [(dd, 0.0)]
            if row["fyear"] < 2004 and r.random() < 0.6:
                nxt = funda[(funda.gvkey == gk) & (funda.fyear == row["fyear"] + 1)]
                if len(nxt):
                    versions.append((nxt["datadate"].iloc[0], 0.02))
            for src, noise in versions:
                tot = row["sale"] * r.uniform(0.97, 1.07)
                for s in range(n_seg):
                    rows.append({"gvkey": gk, "datadate": dd, "srcdate": src, "stype": "BUSSEG", "sid": s + 1,
                                 "snms": names[s], "sics1": seg_sics[s],
                                 "sales": tot * shares[s] * np.exp(noise * r.normal())})
                if n_geo:
                    gsh = r.dirichlet(geo_base * 150)
                    for s in range(n_geo):
                        rows.append({"gvkey": gk, "datadate": dd, "srcdate": src, "stype": "GEOSEG",
                                     "sid": 50 + s + 1, "snms": geo_names[s], "sics1": np.nan,
                                     "sales": tot * gsh[s] * np.exp(noise * r.normal())})
    seg = pd.DataFrame(rows).sort_values(["gvkey", "datadate", "srcdate", "stype", "sid"]).reset_index(drop=True)
    seg["sics1"] = seg["sics1"].astype("Int64")
    return seg


# --------------------------------------------------------------------------- #
# 5. CEO paths, CMO presence, officer listings and coded biographies
# --------------------------------------------------------------------------- #
class ExecFactory:
    def __init__(self, r):
        self.r = r
        self.next_id = 100001
        self.execs = {}

    def new(self, gvkey, role, year, title, p_mktg, p_gm, insider, years_in_role=0, outsider_ceo=None):
        r = self.r
        eid = self.next_id
        self.next_id += 1
        func = ROLE_FUNCTION[role]
        mktg = func in MKT_FUNCS or r.random() < p_mktg
        gm = func.startswith("general_mgmt") or r.random() < p_gm
        e = {"exec_id": eid, "gvkey": gvkey, "role": role, "title": title, "role_start": year - years_in_role,
             "mktg": mktg, "gm": gm, "insider": insider, "bio": True if role == "CEO" else r.random() > 0.05,
             "spells": []}
        self._history(e, outsider_ceo)
        e["spells"].append({"focal": 1, "function": func, "ceo": int(role == "CEO"), "start": e["role_start"],
                            "end": None})
        self.execs[eid] = e
        return e

    def _history(self, e, outsider_ceo):
        """Prior career spells, written backwards from the start of the current role."""
        r = self.r
        t = e["role_start"]
        func_now = ROLE_FUNCTION[e["role"]]
        need_mkt = e["mktg"] and func_now not in MKT_FUNCS
        need_gm = e["gm"] and not func_now.startswith("general_mgmt")
        n_prior = int(r.choice([0, 1, 1, 2, 2, 3]))
        focal_ok = e["insider"] and not (e["role"] == "CEO" and outsider_ceo)
        n_focal = int(r.integers(1, 3)) if focal_ok else 0
        n_prior = max(n_prior, n_focal, int(need_mkt) + int(need_gm))
        spells = []
        for k in range(n_prior):
            length = int(r.geometric(0.24))
            focal = k < n_focal
            if need_mkt:
                func = str(r.choice(MKT_FUNCS, p=[.38, .37, .10, .05, .10]))
                need_mkt = False
            elif need_gm:
                func = "general_mgmt_unit"
                need_gm = False
            elif r.random() < 0.6:
                func = func_now if not func_now.startswith("general_mgmt") else str(
                    r.choice(["finance", "operations", "rnd_engineering", "strategy_bd", "legal"]))
            else:
                func = str(r.choice(["finance", "operations", "rnd_engineering", "consulting", "strategy_bd",
                                     "accounting", "other"]))
            if func in MKT_FUNCS and not e["mktg"]:
                func = "operations"
            if func.startswith("general_mgmt") and not e["gm"]:
                func = "strategy_bd"
            spells.append({"focal": int(focal), "function": func, "ceo": 0, "start": t - length, "end": t - 1})
            t -= length
        e["spells"] = spells[::-1]


def build_tmt(r, fr, ceo_paths):
    fac = ExecFactory(r)
    rt = ms.rng(SEED + 7)  # separate stream for titles and listing cosmetics (keeps the DGP stable)
    listing_rows = []
    # ---- pass 1: latent CMO propensity for every frame firm ------------------------------------
    ystar = {}
    for i, f in fr.iterrows():
        gk = int(f.gvkey)
        path = ceo_paths[i]
        ent = f.entropy
        size_c = (f.log_emp02 - 8.50) / 1.40
        div_c = (ent - 0.30) / 0.42
        eta = (IND[int(f.sic2)][6] + CMO["innov"] * f.z_innov + CMO["diff"] * f.z_diff + CMO["brand"] * f.brand
               + CMO["div"] * div_c + CMO["div_x_size"] * div_c * size_c + CMO["mktg"] * f.z_mktg
               + CMO["gm"] * f.z_gm + CMO["size"] * size_c + CMO["tenure"] * f.z_tenure + CMO["coo"] * f.coo0
               + CMO["divis"] * f.z_divis + CMO["b2c"] * f.b2c_mixed + CMO["firm_sd"] * r.normal())
        e_t = r.normal() * CMO["ar_sd"] / np.sqrt(1 - CMO["ar_phi"] ** 2)
        ys = {}
        for t in TMT_YEARS:
            if t > 2000:
                e_t = CMO["ar_phi"] * e_t + CMO["ar_sd"] * r.normal()
            ys[t] = eta + CMO["outsider"] * path[t]["outsider"] + CMO_YEAR[t] + e_t
        ystar[gk] = ys
    cut = float(np.quantile([v for ys in ystar.values() for v in ys.values()], 1 - CMO["share"]))

    # ---- pass 2: officer listings, consistent with the CEO path and CMO presence ---------------
    for i, f in fr.iterrows():
        gk = int(f.gvkey)
        ceo_path = ceo_paths[i]
        cmo = {t: int(ystar[gk][t] > cut) for t in TMT_YEARS}
        # ---- officer listings year by year ----------------------------------------------------
        size0 = int(f.tmt_size)
        team = []
        coo_on = bool(f.coo0)
        seg_names = list(rt.choice(SEG_NAMES, 6, replace=False))
        regs = list(rt.choice(REGIONS, 3, replace=False))
        fin_gap_year = int(r.choice(TMT_YEARS[1:])) if r.random() < 0.13 else None

        def title_for(role, t):
            if role == "CMO":  # the formal CMO title becomes more common over time (p. 70)
                titled = rt.random() < 0.12 + 0.045 * (t - 2000)
                return str(rt.choice(TITLES["CMO_TITLED"] if titled else TITLES["CMO"]))
            if role == "DIV":
                if rt.random() < 0.7:
                    return str(rt.choice(DIV_TITLES)).format(s=str(rt.choice(seg_names)))
                return str(rt.choice(REG_TITLES)).format(r=str(rt.choice(regs)))
            if role == "CFO" and rt.random() < 0.032:
                return str(rt.choice(TITLES["FIN"]))
            return str(rt.choice(TITLES[role]))

        def add(role, t, years_in_role=0, insider=None, outsider_ceo=None):
            if insider is None:
                insider = r.random() < 0.55
            e = fac.new(gk, role, t, title_for(role, t), f.p_mktg, f.p_gm, insider, years_in_role, outsider_ceo)
            team.append(e)
            return e

        for t in TMT_YEARS:
            n_target = int(np.clip(size0 + r.integers(-1, 2), 4, 25))
            cp = ceo_path[t]
            # CEO
            ceo = next((e for e in team if e["role"] == "CEO"), None)
            if t == 2000:
                add("CEO", t, years_in_role=t - cp["start"], insider=not cp["outsider"], outsider_ceo=cp["outsider"])
            elif cp["new"]:
                ceo["spells"][-1]["end"] = t - 1
                team.remove(ceo)
                succ = None
                if not cp["outsider"]:
                    pool = [e for e in team if e["role"] in ("COO", "DIV", "CFO", "PRES")]
                    if pool and r.random() < 0.7:
                        pool.sort(key=lambda e: {"COO": 0, "PRES": 1, "DIV": 2, "CFO": 3}[e["role"]])
                        succ = pool[0]
                if succ is not None:
                    succ["spells"][-1]["end"] = t - 1
                    succ["spells"].append({"focal": 1, "function": "general_mgmt_top", "ceo": 1, "start": t,
                                           "end": None})
                    succ["gm"] = True
                    succ["bio"] = True
                    succ["role"] = "CEO"
                    succ["title"] = str(rt.choice(TITLES["CEO"]))
                    if r.random() < 0.5:
                        coo_on = False
                else:
                    add("CEO", t, 0, insider=not cp["outsider"], outsider_ceo=cp["outsider"])
            # ordinary turnover of the other officers
            if t > 2000:
                for e in list(team):
                    if e["role"] in ("CEO", "CMO"):
                        continue
                    if r.random() < 0.09:
                        e["spells"][-1]["end"] = t - 1
                        team.remove(e)
            # finance executive (97.2% of firm-years, p. 70): some firms have a one-year vacancy
            if t == fin_gap_year:
                for e in [e for e in team if e["role"] in ("CFO", "FIN")]:
                    e["spells"][-1]["end"] = t - 1
                    team.remove(e)
            has_fin = any(e["role"] in ("CFO", "FIN") for e in team)
            if not has_fin and t != fin_gap_year:
                add("CFO", t, years_in_role=int(r.integers(0, 7)) if t == 2000 else 0)
            # COO
            coo = next((e for e in team if e["role"] == "COO"), None)
            if coo_on and coo is None:
                add("COO", t, years_in_role=int(r.integers(0, 6)) if t == 2000 else 0)
            # CMO
            cmo_now = next((e for e in team if e["role"] == "CMO"), None)
            if cmo[t] and cmo_now is None:
                sales = next((e for e in team if e["role"] == "SALES"), None)
                if t > 2000 and sales is not None and r.random() < 0.35:
                    sales["spells"][-1]["end"] = t - 1
                    sales["spells"].append({"focal": 1, "function": "marketing", "ceo": 0, "start": t, "end": None})
                    sales["role"] = "CMO"
                    sales["title"] = title_for("CMO", t)
                else:
                    add("CMO", t, years_in_role=int(r.integers(0, 5)) if t == 2000 else 0)
            elif not cmo[t] and cmo_now is not None:
                cmo_now["spells"][-1]["end"] = t - 1
                team.remove(cmo_now)
            elif cmo[t] and cmo_now is not None:
                if r.random() < 0.10:  # CMO churn: replaced by a new CMO
                    cmo_now["spells"][-1]["end"] = t - 1
                    team.remove(cmo_now)
                    add("CMO", t)
                elif "Chief Marketing" not in cmo_now["title"] and rt.random() < 0.06:
                    cmo_now["title"] = str(rt.choice(TITLES["CMO_TITLED"]))
            # divisional heads and other roles up to the target size
            n_div_target = int(round(f.divis_share * n_target))
            n_div = sum(e["role"] == "DIV" for e in team)
            for _ in range(max(0, n_div_target - n_div)):
                add("DIV", t, years_in_role=int(r.integers(0, 6)) if t == 2000 else 0)
            while len(team) < n_target:
                role = str(r.choice(OTHER_ROLES, p=OTHER_ROLE_W / OTHER_ROLE_W.sum()))
                if role in ("GC", "CTRL", "HR", "IT", "COMM") and any(e["role"] == role for e in team):
                    role = "OPS"
                add(role, t, years_in_role=int(r.integers(0, 6)) if t == 2000 else 0)
            # firm-year listing (10-K by default; proxy when the 10-K incorporates it by reference)
            order = sorted(team, key=lambda e: ({"CEO": 0, "PRES": 1, "COO": 2, "CFO": 3, "FIN": 3}.get(e["role"], 5),
                                                rt.random()))
            u = rt.random()
            sources = ["10-K"] if u < 0.78 else (["DEF 14A"] if u < 0.90 else ["10-K", "DEF 14A"])
            for src in sources:
                for pos, e in enumerate(order, start=1):
                    title = e["title"]
                    if src == "DEF 14A" and rt.random() < 0.5:
                        title = title.replace("Senior Vice President", "Sr. Vice President").replace(
                            "Executive Vice President", "Exec. Vice President")
                    listing_rows.append({"gvkey": gk, "fyear": t, "filing_type": src, "exec_id": e["exec_id"],
                                         "listing_order": pos, "title": title})
    listings = pd.DataFrame(listing_rows)

    spell_rows = []
    sources = ["10-K biography", "Proxy biography", "Bloomberg profile", "D&B Reference Book", "Company website"]
    for eid, e in fac.execs.items():
        if not e["bio"]:
            continue
        src = str(r.choice(sources, p=[.35, .20, .25, .10, .10]))
        for k, s in enumerate(e["spells"], start=1):
            spell_rows.append({"exec_id": eid, "spell_no": k, "employer": "focal firm" if s["focal"] else "other company",
                               "function_code": s["function"], "ceo_position": s["ceo"], "start_year": s["start"],
                               "end_year": s["end"] if s["end"] is not None else np.nan, "bio_source": src})
    spells = pd.DataFrame(spell_rows)
    spells["end_year"] = spells["end_year"].astype("Int64")
    return listings, spells


# --------------------------------------------------------------------------- #
# 6. Hand-coded firm attributes: branding strategy (two coders) and customer profile
# --------------------------------------------------------------------------- #
def build_codings(r, fr):
    """Coder-level branding codes with the agreement rates on p. 71 (80.5% before, 93.4% after
    discussion) and the customer-profile code from the 10-K business description (p. 72)."""
    near = fr[fr.role == "near_miss"].index.to_numpy()
    no_brand = near[:8].tolist()
    no_profile = near[8:].tolist()
    codes = ["corporate", "house_of_brands", "mixed"]
    codable = [i for i in fr.index if i not in no_brand]
    n_dis1 = int(round((1 - 0.805) * len(codable)))
    n_dis2 = int(round((1 - 0.934) * len(codable)))
    dis1 = list(r.choice(codable, n_dis1, replace=False))
    dis2 = dis1[:n_dis2]
    rows, prof = [], []
    for i, f in fr.iterrows():
        gk = int(f.gvkey)
        if i in no_brand:
            for rnd in (1, 2):
                for coder in ("AUTHOR", "RA"):
                    rows.append({"gvkey": gk, "round": rnd, "coder": coder, "brand_code": "insufficient_information"})
        else:
            truth = "corporate" if f.brand else ("house_of_brands" if r.random() < 0.35 else "mixed")
            wrong = str(r.choice([c for c in codes if c != truth]))
            if i in dis1:
                pair = (truth, wrong) if r.random() < 0.5 else (wrong, truth)
            else:
                pair = (truth, truth) if r.random() < 0.97 else (wrong, wrong)
            rows += [{"gvkey": gk, "round": 1, "coder": "AUTHOR", "brand_code": pair[0]},
                     {"gvkey": gk, "round": 1, "coder": "RA", "brand_code": pair[1]}]
            if i in dis2:
                r2 = pair
            elif i in dis1:
                agreed = truth if r.random() < 0.85 else wrong
                r2 = (agreed, agreed)
            else:
                r2 = pair
            rows += [{"gvkey": gk, "round": 2, "coder": "AUTHOR", "brand_code": r2[0]},
                     {"gvkey": gk, "round": 2, "coder": "RA", "brand_code": r2[1]}]
            if r2[0] != r2[1]:
                rows.append({"gvkey": gk, "round": 3, "coder": "RESEARCHER",
                             "brand_code": truth if r.random() < 0.9 else wrong})
        if i in no_profile:
            prof_code = "unclear"
        else:
            prof_code = "B2C" if f.b2c_pure else ("mixed" if f.b2c_mixed else "B2B")
        prof.append({"gvkey": gk, "tenk_fyear": 2002, "customer_profile": prof_code})
    brand = pd.DataFrame(rows).sort_values(["gvkey", "round", "coder"]).reset_index(drop=True)
    profile = pd.DataFrame(prof).sort_values("gvkey").reset_index(drop=True)
    return brand, profile


# --------------------------------------------------------------------------- #
# 7. Assemble
# --------------------------------------------------------------------------- #
def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    fr = frame_firms(r)
    ceo_paths = build_ceo_paths(r, fr)
    comp, funda, big_other_keys = build_compustat(r, fr, ceo_paths)
    seg = build_segments(r, fr, funda, big_other_keys, comp)
    listings, spells = build_tmt(r, fr, ceo_paths)
    brand, profile = build_codings(r, fr)
    return {
        "compustat_company.csv": comp,
        "compustat_funda_annual.csv": funda,
        "compustat_segments.csv": seg,
        "tmt_officer_listings.csv": listings,
        "executive_career_spells.csv": spells,
        "branding_strategy_codes.csv": brand,
        "customer_profile_codes.csv": profile,
    }


CODEBOOK = {
    "compustat_company.csv": {
        "description": "One row per firm in the Compustat-style universe (all industries used for medians and HHI).",
        "mimics": "Compustat North America company header (names replaced by synthetic labels)",
        "unit": "firm",
        "key": ["gvkey"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key (links every file)",
            "conm": "Synthetic company name",
            "sic": ("Primary four-digit SIC code; the first two digits give the paper's industry", "SIC code"),
            "first_fyear": "First fiscal year with data in compustat_funda_annual.csv",
            "last_fyear": "Last fiscal year with data in compustat_funda_annual.csv",
        },
    },
    "compustat_funda_annual.csv": {
        "description": ("One row per firm and fiscal year, 1998-2004, for every firm in the universe "
                        "(not only the sample). Items are missing when the firm did not report them."),
        "mimics": "Compustat North America Fundamentals Annual",
        "unit": "firm-fiscal year",
        "key": ["gvkey", "fyear"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "fyear": "Fiscal year (Compustat convention: years ending January-May belong to the prior fyear)",
            "datadate": ("Fiscal year-end date", "YYYY-MM-DD"),
            "fyr": ("Fiscal year-end month", "1-12"),
            "sale": ("Net sales", "USD millions"),
            "at": ("Total assets", "USD millions"),
            "xrd": ("Research and development expense (missing = not reported)", "USD millions"),
            "xad": ("Advertising expense (missing = not reported)", "USD millions"),
            "emp": ("Employees", "thousands"),
            "ni": ("Net income", "USD millions"),
            "oiadp": ("Operating income after depreciation", "USD millions"),
            "prcc_f": ("Share price at fiscal year-end", "USD"),
            "csho": ("Common shares outstanding", "millions"),
            "dltt": ("Long-term debt", "USD millions"),
            "dlc": ("Debt in current liabilities", "USD millions"),
            "act": ("Current assets", "USD millions"),
            "lct": ("Current liabilities", "USD millions"),
            "pstk": ("Preferred stock (carrying value)", "USD millions"),
        },
    },
    "compustat_segments.csv": {
        "description": ("One row per segment, fiscal year and source filing for firms with sales of at least "
                        "$250M in fiscal 2002. Business (BUSSEG) and geographic (GEOSEG) segments are mixed, "
                        "and many years appear twice: as first reported and as restated in the next filing."),
        "mimics": "Compustat Segments (historical segments file)",
        "unit": "firm-fiscal year-source filing-segment",
        "key": ["gvkey", "datadate", "srcdate", "stype", "sid"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "datadate": ("Fiscal year-end the segment data refer to", "YYYY-MM-DD"),
            "srcdate": ("Fiscal year-end of the filing that reported the data (later = restated)", "YYYY-MM-DD"),
            "stype": ("Segment type", "BUSSEG = business segment, GEOSEG = geographic segment"),
            "sid": "Segment identifier within firm",
            "snms": "Segment name (generic synthetic label)",
            "sics1": ("Segment primary four-digit SIC (business segments only)", "SIC code"),
            "sales": ("Segment sales (segments need not add up exactly to total sales)", "USD millions"),
        },
    },
    "tmt_officer_listings.csv": {
        "description": ("One row per executive officer listed in a firm's filing for a fiscal year, 2000-2004, "
                        "for the firms that pass the Compustat screens. Some firm-years are listed in both the "
                        "10-K and the proxy statement."),
        "mimics": "'Executive officers of the registrant' lists in 10-K filings and proxy statements (DEF 14A)",
        "unit": "firm-fiscal year-filing-executive",
        "key": ["gvkey", "fyear", "filing_type", "exec_id"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "fyear": "Fiscal year covered by the filing",
            "filing_type": ("Filing the list comes from", "10-K or DEF 14A"),
            "exec_id": "Synthetic executive identifier (links to executive_career_spells.csv)",
            "listing_order": "Position of the executive in the filing's list",
            "title": "Title exactly as printed in the filing (synthetic)",
        },
    },
    "executive_career_spells.csv": {
        "description": ("One row per career spell of an executive, as coded by research assistants from "
                        "biographies. Executives with no public biography have no rows."),
        "mimics": "Hand-coded biographies (10-K/proxy biographies, Bloomberg, D&B, company websites)",
        "unit": "executive-career spell",
        "key": ["exec_id", "spell_no"],
        "columns": {
            "exec_id": "Synthetic executive identifier",
            "spell_no": "Chronological spell number within executive",
            "employer": ("Where the spell took place", "focal firm = the listing firm; other company"),
            "function_code": ("Coded function of the position",
                              "general_mgmt_top (CEO/president/COO, no functional portfolio), general_mgmt_unit "
                              "(head of division, business unit or region), marketing, sales, brand_management, "
                              "advertising, customer_service, finance, accounting, legal, rnd_engineering, "
                              "operations, human_resources, information_technology, strategy_bd, communications, "
                              "consulting, other"),
            "ceo_position": ("1 if the spell is the chief executive position", "0/1"),
            "start_year": "First year in the position",
            "end_year": ("Last year in the position (missing = still in the position at the last filing)", "year"),
            "bio_source": "Main source of the biography",
        },
    },
    "branding_strategy_codes.csv": {
        "description": ("One row per firm, coding round and coder. Round 1: independent codes; round 2: after "
                        "discussion; round 3: the researcher's code for cases still in disagreement."),
        "mimics": "Two-coder content analysis of branding strategy (media reports, analyst reports, 10-Ks, websites)",
        "unit": "firm-round-coder",
        "key": ["gvkey", "round", "coder"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "round": ("Coding round", "1 = independent, 2 = after discussion, 3 = researcher resolution"),
            "coder": ("Who coded", "RA = graduate research assistant, AUTHOR = coder from the research team, "
                                   "RESEARCHER = tie-break"),
            "brand_code": ("Branding strategy", "corporate, house_of_brands, mixed, insufficient_information"),
        },
    },
    "customer_profile_codes.csv": {
        "description": "One row per firm: customer profile coded from the business description in the 10-K.",
        "mimics": "Hand coding of 10-K business descriptions",
        "unit": "firm",
        "key": ["gvkey"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "tenk_fyear": "Fiscal year of the 10-K that was coded",
            "customer_profile": ("Who the firm sells to", "B2C, B2B, mixed, unclear"),
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    for name, df in build(r).items():
        dec = 4 if name == "compustat_funda_annual.csv" else 3
        ms.save_csv(df, DATA_DIR, name, decimals=dec)
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
