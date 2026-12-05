"""
Synthetic raw data for:
    Feng, H., Morgan, N. A., & Rego, L. L. (2015), "Marketing Department Power and Firm Performance."
    Journal of Marketing, 79(5), 1-20.

What the methodology section describes (paraphrased; page references to the paper):
    - A random sample of 1,000 firms drawn from ExecuComp for 1993-2008: the titles and pay of
      every executive in each firm's top management team (pp. 6-7, fn. 3)
                                                   -> data/execucomp_anncomp.csv
    - Compustat accounting data: ROA, firm size and the inputs/outputs of the two capability
      frontiers (pp. 6-8; Appendix E)              -> data/compustat_company.csv,
                                                      data/compustat_funda_annual.csv
    - Industry concentration (HHI) over all firms of an industry (p. 8)
                                                   -> data/compustat_universe_sales.csv
    - Number of business units from the Compustat segment file (p. 9)
                                                   -> data/compustat_segments.csv
    - CRSP returns and the Fama-French-Carhart factors for total shareholder returns (p. 8, fn. 5)
                                                   -> data/crsp_monthly.csv, data/ccm_link.csv,
                                                      data/ff3_factors_monthly.csv,
                                                      data/momentum_factor_monthly.csv
    - USPTO patents and trademarks (p. 6; Appendix E)
                                                   -> data/uspto_assignee_firm_match.csv,
                                                      data/uspto_assignee_year_counts.csv,
                                                      data/uspto_trademarks_in_force_1991.csv
    - Management-quality ratings from a most-admired-companies survey (Appendix E, fn. 8)
                                                   -> data/admired_companies_ratings.csv
    - The follow-up validation survey of top managers (p. 7; Appendix D)
                                                   -> data/validation_survey_contacts.csv,
                                                      data/validation_survey_responses.csv
    - Brand and sales-force rankings used to validate the capability scores (p. 8; Appendix F)
                                                   -> data/external_rankings.csv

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

TITLE = "Feng, Morgan & Rego (2015), Marketing Department Power and Firm Performance"
SEED = 20270353
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants (paper references; everything marked "assumed" is ours)
# --------------------------------------------------------------------------- #
EC_YEARS = list(range(1992, 2009))      # ExecuComp starts in 1992 (p. 6); panel 1993-2008
PANEL = list(range(1993, 2009))
FUNDA_YEARS = list(range(1991, 2012))   # lagged inputs need t-1; ROA(t+1), TSR(t+1~3) need 2009-2011 (p. 6)
N_FRAME = 1000                          # initial random sample (p. 6)
N_SAMPLE = 612                          # final sample (p. 6)
FIRM_YEARS = 7977                       # complete firm-years 1993-2008 (p. 6)
# Sample firms whose run of complete years is short. With one run per firm, first differences
# lose 612 observations (7,977 -> 7,365, p. 6); dropping firms with fewer than four consecutive
# differenced observations then loses 60*3 + 30*2 + 11*1 = 251 (-> 7,114, p. 6 and Table 3). Assumed.
SHORT_RUNS = {4: 60, 3: 30, 2: 11}
# Why the other 388 frame firms drop out (assumed split; the paper only says "missing data", p. 6)
FAIL = {"no_ad": 230, "no_sga": 45, "no_link": 25, "no_tm": 60, "no_years": 28}

# Two-digit SIC industries of Appendix A (p. 15). Columns: weight in the frame, marketing presence
# index, median ad/sales, median SG&A/sales, share reporting R&D, median R&D/sales, asset turnover.
# All values assumed.
IND_TABLE = """
01 0.003 -3.0 0.003 0.10 0.20 0.010 0.80
07 0.002 -1.0 0.005 0.15 0.10 0.010 1.00
10 0.006 -1.5 0.001 0.05 0.20 0.010 0.35
12 0.004 -1.8 0.001 0.05 0.10 0.005 0.50
13 0.030 -1.5 0.001 0.05 0.10 0.005 0.35
14 0.003 -2.0 0.002 0.08 0.10 0.005 0.60
15 0.006 -3.0 0.010 0.10 0.05 0.005 1.10
20 0.035 1.0 0.050 0.25 0.60 0.010 1.20
21 0.004 1.4 0.040 0.25 0.50 0.010 0.80
22 0.005 -0.4 0.010 0.12 0.30 0.010 1.10
23 0.010 0.5 0.030 0.25 0.20 0.005 1.40
24 0.005 -1.0 0.005 0.10 0.20 0.005 1.00
25 0.006 0.3 0.020 0.20 0.40 0.010 1.40
26 0.012 -0.3 0.010 0.12 0.50 0.010 0.80
27 0.020 0.6 0.030 0.30 0.30 0.010 0.80
28 0.070 0.8 0.040 0.30 0.90 0.080 0.70
29 0.010 -1.0 0.002 0.06 0.50 0.005 1.00
30 0.008 -3.0 0.010 0.15 0.50 0.020 1.10
31 0.003 0.0 0.030 0.25 0.20 0.010 1.30
32 0.008 -0.8 0.005 0.15 0.50 0.020 0.90
33 0.015 -1.0 0.002 0.08 0.50 0.010 1.00
34 0.012 -0.5 0.010 0.15 0.50 0.020 1.10
35 0.070 0.4 0.010 0.22 0.90 0.060 1.00
36 0.070 0.4 0.010 0.20 0.90 0.080 0.90
37 0.030 0.0 0.010 0.12 0.80 0.030 1.10
38 0.050 0.2 0.010 0.30 0.90 0.080 0.80
39 0.010 0.5 0.040 0.28 0.50 0.020 1.10
40 0.005 -1.2 0.001 0.05 0.05 0.002 0.40
42 0.006 -1.0 0.005 0.05 0.05 0.002 1.30
44 0.003 -3.0 0.002 0.05 0.05 0.002 0.50
45 0.008 0.2 0.020 0.10 0.05 0.002 0.80
47 0.004 -0.5 0.010 0.15 0.10 0.005 1.50
48 0.030 0.7 0.030 0.25 0.30 0.010 0.50
49 0.060 -1.2 0.002 0.05 0.20 0.003 0.35
50 0.020 -0.3 0.010 0.15 0.30 0.005 2.00
51 0.015 0.0 0.010 0.10 0.30 0.005 2.50
52 0.005 0.5 0.020 0.22 0.05 0.002 2.00
53 0.010 0.9 0.030 0.22 0.05 0.002 2.00
54 0.010 0.9 0.015 0.22 0.05 0.002 3.00
55 0.005 0.0 0.010 0.12 0.05 0.002 2.50
56 0.010 0.9 0.030 0.25 0.05 0.002 1.80
57 0.006 1.4 0.040 0.25 0.10 0.005 1.80
58 0.015 0.8 0.030 0.10 0.05 0.002 1.40
59 0.020 0.8 0.030 0.22 0.10 0.005 2.00
60 0.050 0.2 0.005 0.20 0.05 0.002 0.08
61 0.010 0.3 0.010 0.20 0.05 0.002 0.12
62 0.015 0.2 0.010 0.30 0.05 0.002 0.15
63 0.040 0.3 0.005 0.15 0.05 0.002 0.30
64 0.005 -0.2 0.005 0.20 0.05 0.002 0.60
67 0.020 -0.5 0.005 0.15 0.05 0.002 0.15
70 0.005 0.5 0.030 0.15 0.05 0.002 0.40
72 0.004 0.4 0.030 0.25 0.05 0.002 1.00
73 0.080 0.9 0.020 0.30 0.70 0.100 0.80
75 0.002 0.0 0.020 0.15 0.05 0.002 0.60
78 0.006 2.0 0.060 0.25 0.10 0.010 0.60
79 0.008 0.6 0.040 0.20 0.10 0.005 0.60
80 0.020 -0.2 0.010 0.15 0.10 0.005 1.00
82 0.003 0.3 0.050 0.30 0.10 0.005 1.00
87 0.015 1.2 0.010 0.20 0.40 0.030 1.20
99 0.003 0.0 0.010 0.20 0.20 0.010 0.80
"""
IND = {}
for _line in IND_TABLE.strip().splitlines():
    _c, *_v = _line.split()
    IND[int(_c)] = dict(zip(["w", "mkt", "ad", "sga", "rdp", "rd", "turn"], map(float, _v)))
SIC2 = sorted(IND)
FIN_UTIL = (49, 60, 61, 62, 63, 64, 67)  # Compustat rarely carries SG&A for these (assumed)
TECH = (28, 35, 36, 38, 48, 73)

# Latent marketing presence: P(at least one marketing executive among the listed executives)
# rises over time (Figure 2, p. 12). Calibrated so that about one firm-year in ten lists one,
# consistent with 835 marketing titles among 50,631 (p. 6). Assumed functional form.
MKT = dict(icpt=-2.10, ind=0.85, firm=1.0, trend=0.080, ar_phi=0.80, ar_sd=0.50)
# Capability inefficiencies (larger = worse), lowered by marketing department power (H1a, H1b)
CAP = dict(l0=-1.00, l_firm=0.50, l_ar=0.25, l_pw=0.35, s0=-0.80, s_firm=0.45, s_ar=0.30, s_pw=0.50, s_size=0.25)
# Effects on ROA(t+1) in percentage points per unit of the within-firm deviation (Table 3 signs, M1-M3):
# power raises ROA through the two capabilities and has a small direct cost (M1 vs M3). Assumed magnitudes.
ROA_FX = dict(rho=0.40, pw=-0.25, lr=-10.0, sr=16.0, size=0.40, sbu=-0.25, hhi=2.0, eps=4.0)
# Effects on the yearly four-factor abnormal return (decimal); assumed magnitudes
TSR_FX = dict(rho=0.12, pw=0.14, lr=1.50, sr=-0.08, size=-0.012, sbu=0.006, hhi=-0.08, eps=0.26)
RF_ANNUAL = {1992: 3.4, 1993: 3.0, 1994: 4.3, 1995: 5.5, 1996: 5.0, 1997: 5.1, 1998: 4.8, 1999: 4.7,
             2000: 5.9, 2001: 3.4, 2002: 1.6, 2003: 1.0, 2004: 1.4, 2005: 3.2, 2006: 4.7, 2007: 4.4,
             2008: 1.4, 2009: 0.1, 2010: 0.1, 2011: 0.05, 2012: 0.05}  # percent per year, synthetic
MKT_ANNUAL = {1992: 0.08, 1993: 0.10, 1994: 0.00, 1995: 0.34, 1996: 0.20, 1997: 0.30, 1998: 0.22,
              1999: 0.24, 2000: -0.10, 2001: -0.12, 2002: -0.22, 2003: 0.30, 2004: 0.11, 2005: 0.06,
              2006: 0.15, 2007: 0.05, 2008: -0.37, 2009: 0.28, 2010: 0.17, 2011: 0.01, 2012: 0.16}
LNQ_YEAR = {y: v for y, v in zip(FUNDA_YEARS, [0.00, 0.02, 0.05, 0.03, 0.10, 0.15, 0.22, 0.25, 0.32,
                                                0.20, 0.08, -0.05, 0.05, 0.08, 0.08, 0.10, 0.10,
                                                -0.12, 0.00, 0.03, 0.00])}

# --------------------------------------------------------------------------- #
# 2. Title vocabularies (synthetic; the paper's Appendix B lists the kinds of marketing terms)
# --------------------------------------------------------------------------- #
# (area as printed, set of marketing responsibility terms it contains)
MKT_AREAS = [
    ("Marketing", {"marketing"}), ("Global Marketing", {"marketing"}), ("Corporate Marketing", {"marketing"}),
    ("Product Marketing", {"marketing"}), ("Marketing and Communications", {"marketing", "communications"}),
    ("Marketing and Product Development", {"marketing", "product development"}),
    ("Sales and Marketing", {"marketing"}),
    ("Marketing, Brand Management and Customer Strategy", {"marketing", "brand", "customer"}),
    ("Brand Management", {"brand"}), ("Brand Development", {"brand"}), ("Advertising", {"advertising"}),
    ("Advertising and Corporate Communications", {"advertising", "communications"}),
    ("Corporate Communications", {"communications"}), ("Investor Relations", {"investor relations"}),
    ("Public Affairs", {"public affairs"}), ("Customer Development", {"customer"}),
    ("Customer Relations", {"customer"}), ("Business Development", {"business development"}),
    ("New Business Development", {"business development"}), ("Merchandising", {"merchandising"}),
    ("Dealer Relations", {"dealer relations"}),
    ("Marketing and Business Development", {"marketing", "business development"}),
]
MKT_AREA_P = np.array([10, 4, 3, 3, 5, 3, 5, 2, 4, 2, 3, 2, 4, 3, 2, 3, 2, 4, 2, 2, 1, 3], float)
CHIEF_TITLES = [  # top designation (coded 6 under the paper's scheme)
    ("Chief Marketing Officer", {"marketing"}), ("Chief Brand Officer", {"brand"}),
    ("Chief Customer Officer", {"customer"}), ("Chief Marketing and Strategy Officer", {"marketing"}),
    ("Chief Communications Officer", {"communications"}), ("Chief Merchandising Officer", {"merchandising"}),
    ("Chief Growth Officer", {"growth"}), ("President, Global Marketing", {"marketing"}),
    ("President, Brands and Marketing", {"brand", "marketing"}),
    ("Executive Vice President and Chief Marketing Officer", {"marketing"}),
    ("Senior Vice President and Chief Marketing Officer", {"marketing"}),
]
CEO_TITLES = ["Chairman and Chief Executive Officer", "President and Chief Executive Officer",
              "Chief Executive Officer", "Chairman, President and Chief Executive Officer"]
CFO_TITLES = ["Executive Vice President and Chief Financial Officer",
              "Senior Vice President and Chief Financial Officer",
              "Vice President, Finance and Chief Financial Officer", "Chief Financial Officer and Treasurer"]
OTHER_TITLES = [
    "Executive Vice President and Chief Operating Officer", "President and Chief Operating Officer",
    "Senior Vice President, General Counsel and Secretary", "Executive Vice President, Operations",
    "Senior Vice President, Human Resources", "Chief Technology Officer", "Chief Information Officer",
    "Vice Chairman", "Group President, Industrial Products", "President, North American Operations",
    "Senior Vice President, Manufacturing", "Vice President, Research and Development",
    "Senior Vice President, Sales", "Executive Vice President, Worldwide Sales", "Vice President and Controller",
    "Treasurer", "Senior Vice President, Strategy and Corporate Planning",
    "Executive Vice President, Supply Chain", "President, International Division",
    "Senior Vice President, Engineering", "Group President, Consumer Products", "Vice President, Sales",
]
ABBREV = [("Executive Vice President", ["EVP", "Exec. VP", "Exec Vice Pres"]),
          ("Senior Vice President", ["SVP", "Sr. VP", "Sr Vice Pres"]),
          ("Vice President", ["VP", "Vice Pres"]), ("Chief Executive Officer", ["CEO"]),
          ("Chief Financial Officer", ["CFO"]), ("Chief Operating Officer", ["COO"]),
          ("Chief Marketing Officer", ["CMO", "Chief Mktg Officer"]), ("Marketing", ["Mktg", "Mktg."]),
          ("Communications", ["Comm.", "Comms"]), ("Development", ["Dev.", "Devel."]),
          ("Management", ["Mgmt", "Mgt."]), (" and ", [" & "]), ("Corporate", ["Corp."])]


def render(title: str, style: int, r: np.random.Generator) -> str:
    """ExecuComp prints titles as the proxy statement does: often abbreviated, sometimes upper case."""
    if style == 0:
        return title
    out = title
    for full, shorts in ABBREV:
        if full in out and r.random() < 0.75:
            out = out.replace(full, shorts[int(r.integers(len(shorts)))])
    if style == 2:
        out = out.upper()
    if r.random() < 0.2:
        out = out.replace(", ", " - ", 1)
    return out


# --------------------------------------------------------------------------- #
# 3. The frame: 1,000 ExecuComp firms and the reason each one does or does not make the sample
# --------------------------------------------------------------------------- #
def build_frame(r: np.random.Generator) -> pd.DataFrame:
    roles = ["sample"] * N_SAMPLE + [k for k, n in FAIL.items() for _ in range(n)]
    f = pd.DataFrame({"role": roles})
    w = np.array([IND[s]["w"] for s in SIC2])
    w = w / w.sum()
    sic2 = r.choice(SIC2, size=len(f), p=w)
    sic2[:len(SIC2)] = SIC2  # every Appendix A industry appears in the sample
    fin = np.array([s for s in SIC2 if s in FIN_UTIL])
    m = (f.role == "no_sga").to_numpy()
    sic2[m] = np.where(r.random(m.sum()) < 0.8, r.choice(fin, m.sum()), sic2[m])
    f["sic2"] = sic2
    # three-digit industries: two to four per two-digit code; four-digit codes inside them
    sub = {s: sorted(r.choice(np.arange(1, 10), size=int(r.integers(2, 5)), replace=False)) for s in SIC2}
    f["sic3"] = [s * 10 + int(r.choice(sub[s], p=np.linspace(2, 1, len(sub[s])) / np.linspace(2, 1, len(sub[s])).sum()))
                 for s in f.sic2]
    f["sic"] = f.sic3 * 10 + r.choice([0, 0, 0, 1, 2, 3, 4, 5, 9], size=len(f))
    f["fyr"] = r.choice([12] * 15 + [3, 6, 9, 1, 5], size=len(f))
    # latent traits
    for k in ["mkt", "capl", "caps", "mq", "ad", "sga", "rd", "tm", "seg", "turn", "tmt"]:
        f["z_" + k] = r.normal(size=len(f))
    f["z_caps"] = 0.45 * f.z_capl + np.sqrt(1 - 0.45 ** 2) * f.z_caps  # the two capabilities go together
    f["size0"] = 7.2 + 1.5 * r.normal(size=len(f))          # ln total assets ($M) in 1993
    f["rd_rep"] = r.random(len(f)) < f.sic2.map(lambda s: IND[s]["rdp"]).to_numpy()
    # firm mean ROA (percent); between firms, LR goes with higher and SR with lower ROA (Table 1)
    f["roa_mu"] = 4.5 + 3.0 * r.normal(size=len(f)) - 2.5 * f.z_capl + 2.5 * f.z_caps
    f["theta"] = -0.150 + 0.04 * r.normal(size=len(f))       # firm mean abnormal return per year
    # runs of complete years (sample) and ExecuComp spans (everyone)
    n_long = N_SAMPLE - sum(SHORT_RUNS.values())
    L = []
    for length, n in SHORT_RUNS.items():
        L += [length] * n
    long_total = FIRM_YEARS - sum(k * n for k, n in SHORT_RUNS.items())
    n_full = 380
    rest = r.integers(5, 16, size=n_long - n_full)
    while rest.sum() != long_total - 16 * n_full:  # hit the 7,977 firm-years exactly
        j = int(r.integers(len(rest)))
        step = 1 if rest.sum() < long_total - 16 * n_full else -1
        if 5 <= rest[j] + step <= 15:
            rest[j] += step
    L = np.array(L + [16] * n_full + list(rest))
    L = L[r.permutation(len(L))]
    s0 = np.array([1993 if l == 16 else int(r.integers(1993, 2009 - l + 1)) for l in L])
    f["run_s"], f["run_e"] = np.nan, np.nan
    smask = (f.role == "sample").to_numpy()
    f.loc[smask, "run_s"] = s0
    f.loc[smask, "run_e"] = s0 + L - 1
    ec0, ec1, c0, c1 = [], [], [], []
    for _, x in f.iterrows():
        if x.role == "sample":
            a = int(x.run_s) - (1 if x.run_s == 1993 and r.random() < 0.85 else 0)
            b = int(x.run_e)
            fc0 = max(1991, a - int(r.integers(1, 7)))
            fc1 = 2011 if b + 3 >= 2011 else min(2011, b + 3 + int(r.integers(0, 5)))
        elif x.role == "no_years":
            a, b = 1992, 1992
            fc0, fc1 = max(1991, 1992 - int(r.integers(0, 4))), 1992 + int(r.integers(1, 6))
        else:
            a = int(r.choice(np.arange(1992, 2007)))
            b = min(2008, a + int(r.integers(1, 17)))
            fc0 = max(1991, a - int(r.integers(1, 6)))
            fc1 = min(2011, b + int(r.integers(0, 6)))
        ec0.append(a), ec1.append(b), c0.append(fc0), c1.append(fc1)
    f["ec0"], f["ec1"], f["c0"], f["c1"] = ec0, ec1, c0, c1
    return f


# --------------------------------------------------------------------------- #
# 4. Executive rosters (ExecuComp): titles, pay and the true marketing-power index
# --------------------------------------------------------------------------- #
def marketing_latent(r, f):
    """Latent marketing presence m[i, year] for 1991-2011 (AR(1) around a firm level)."""
    T = len(FUNDA_YEARS)
    ar = ms.ar1(len(f), T, MKT["ar_phi"], MKT["ar_sd"], r)
    base = (MKT["icpt"] + MKT["ind"] * f.sic2.map(lambda s: IND[s]["mkt"]).to_numpy()
            + MKT["firm"] * f.z_mkt.to_numpy())
    trend = MKT["trend"] * (np.array(FUNDA_YEARS) - 2000)
    return base[:, None] + trend[None, :] + ar


def build_rosters(r, f, m):
    """Persistent executive slots; returns ExecuComp rows and per firm-year power components."""
    rt = ms.rng(SEED + 5)  # separate stream for title wording
    rows, comp = [], []
    next_id = [10001]

    def new_id():
        next_id[0] += 1
        return next_id[0] - 1

    def mkt_exec(mm):
        """A new marketing executive: designation level and title from the latent presence."""
        lev = mm + 0.6 * r.normal()
        rank = 3 + (lev > 0.5) + (lev > 1.1) + (lev > 1.8)
        if r.random() < 0.04:
            rank = 2
        if rank == 6:
            t, terms = CHIEF_TITLES[int(r.integers(len(CHIEF_TITLES)))]
        else:
            a = int(r.choice(len(MKT_AREAS), p=MKT_AREA_P / MKT_AREA_P.sum()))
            area, terms = MKT_AREAS[a]
            t = {5: f"Executive Vice President, {area}", 4: f"Senior Vice President, {area}",
                 3: f"Vice President, {area}"}.get(rank, r.choice([f"Director of {area}", f"General Manager, {area}"]))
        return {"id": new_id(), "kind": "mkt", "title": t, "rank": rank, "nresp": len(terms),
                "style": int(rt.choice([0, 1, 2], p=[0.55, 0.35, 0.10]))}

    for i, x in f.iterrows():
        n_base = 6.06 + 1.15 * x.z_tmt
        ceo = {"id": new_id(), "kind": "ceo", "title": CEO_TITLES[int(r.integers(4))], "rank": 7, "nresp": 0,
               "style": int(rt.choice([0, 1, 2], p=[0.55, 0.35, 0.10]))}
        cfo = {"id": new_id(), "kind": "cfo", "title": CFO_TITLES[int(r.integers(4))], "rank": 5, "nresp": 0,
               "style": int(rt.choice([0, 1, 2], p=[0.55, 0.35, 0.10]))}
        others = []
        for y in range(int(x.ec0), int(x.ec1) + 1):
            t_i = FUNDA_YEARS.index(y)
            mm = m[i, t_i]
            k = 0 if mm <= 0 else 1 + int(mm > 1.3) + int(mm > 2.3)
            n = int(np.clip(round(n_base + 0.5 * r.normal()), 4, 11))
            if r.random() < 0.09:
                ceo = dict(ceo, id=new_id(), title=CEO_TITLES[int(r.integers(4))])
            if r.random() < 0.10:
                cfo = dict(cfo, id=new_id(), title=CFO_TITLES[int(r.integers(4))])
            others = [o for o in others if r.random() < 0.86]
            mk = [o for o in others if o["kind"] == "mkt"]
            nm = [o for o in others if o["kind"] == "non"]
            while len(mk) > k:
                mk.pop(int(r.integers(len(mk))))
            while len(mk) < k:
                sales = [o for o in nm if "Sales" in o["title"] and "Marketing" not in o["title"]]
                if sales and r.random() < 0.25:  # a sales head is retitled to cover marketing too
                    o = sales[0]
                    nm.remove(o)
                    o = dict(o, kind="mkt", title=o["title"].replace("Sales", "Sales and Marketing", 1),
                             rank=max(o["rank"], 3), nresp=1)
                    mk.append(o)
                else:
                    mk.append(mkt_exec(mm))
            for o in mk:
                if o["rank"] < 5 and r.random() < 0.06:  # promotion
                    o["rank"] += 1
                    o["title"] = (o["title"].replace("Senior Vice President", "Executive Vice President")
                                  if o["rank"] == 5 else o["title"].replace("Vice President", "Senior Vice President", 1))
            n_non = max(n - 2 - len(mk), 0)
            while len(nm) > n_non:
                nm.pop(int(r.integers(len(nm))))
            while len(nm) < n_non:
                t = OTHER_TITLES[int(r.integers(len(OTHER_TITLES)))]
                rank = 5 if "Executive" in t or "President" in t else (4 if "Senior" in t else 3)
                nm.append({"id": new_id(), "kind": "non", "title": t, "rank": rank, "nresp": 0,
                           "style": int(rt.choice([0, 1, 2], p=[0.55, 0.35, 0.10]))})
            others = mk + nm
            lsize = x.size0 + 0.05 * (y - 1993)
            team = [ceo, cfo] + others
            pay = []
            for o in team:
                if o["kind"] == "ceo":
                    mu = 7.9 + 0.38 * (lsize - 7.2)
                else:
                    mu = 6.85 + 0.30 * (lsize - 7.2) + 0.15 * (min(o["rank"], 6) - 4)
                pay.append(float(np.exp(mu + 0.045 * (y - 1992) + 0.10 * x.z_mq + 0.45 * r.normal())))
            for o, p in zip(team, pay):
                rows.append({"gvkey_i": i, "year": y, "execid": o["id"],
                             "titleann": render(o["title"], o["style"], rt) if rt.random() > 0.03 else render(o["title"], 1, rt),
                             "tdc1": p if r.random() > 0.015 else np.nan,
                             "ceoann": "CEO" if o["kind"] == "ceo" and not (y <= 1993 and r.random() < 0.25) else ""})
            mk_pay = sum(p for o, p in zip(team, pay) if o["kind"] == "mkt")
            if mk:
                pw = (0.8 + 0.25 * (max(o["rank"] for o in mk) - 4) + 0.4 * (len(mk) - 1)
                      + 0.1 * (sum(o["nresp"] for o in mk) - len(mk)))
            else:
                pw = 0.0
            comp.append({"i": i, "year": y, "n": len(team), "k": len(mk), "pw": max(pw, 0.0),
                         "tmt_pay": sum(pay), "mk_pay_share": mk_pay / sum(pay)})
    return pd.DataFrame(rows), pd.DataFrame(comp)


# --------------------------------------------------------------------------- #
# 5. Firm-year economics: size, inputs, trademarks, patents, capabilities, q, cash flow, ROA
# --------------------------------------------------------------------------- #
def build_economics(r, f, comp):
    T = len(FUNDA_YEARS)
    n = len(f)
    yrs = np.array(FUNDA_YEARS)
    pw = np.zeros((n, T))
    pwc = comp.pivot(index="i", columns="year", values="pw")
    for i in range(n):
        last = 0.0
        for t, y in enumerate(FUNDA_YEARS):
            if i in pwc.index and y in pwc.columns and not np.isnan(pwc.loc[i, y]):
                last = pwc.loc[i, y]
            pw[i, t] = last if y >= f.ec0[i] else 0.0
    g = 0.05 + 0.10 * r.normal(size=(n, T))
    g[:, 0] = 0.0
    lnat = f.size0.to_numpy()[:, None] + np.cumsum(g, axis=1) - np.cumsum(g, axis=1)[:, [2]]  # anchored at 1993
    ar_ad, ar_sga, ar_rd = (ms.ar1(n, T, 0.6, 0.12, r), ms.ar1(n, T, 0.6, 0.08, r), ms.ar1(n, T, 0.6, 0.10, r))
    ind = f.sic2.to_numpy()
    ad_med = np.array([IND[s]["ad"] for s in ind])
    sga_med = np.array([IND[s]["sga"] for s in ind])
    ads = ad_med[:, None] * np.exp(0.8 * f.z_ad.to_numpy()[:, None] + ar_ad)
    sgas = sga_med[:, None] * np.exp(0.35 * f.z_sga.to_numpy()[:, None] + ar_sga)
    rds = np.array([IND[s]["rd"] for s in ind])[:, None] * np.exp(0.7 * f.z_rd.to_numpy()[:, None] + ar_rd)
    turn = np.array([IND[s]["turn"] for s in ind]) * np.exp(0.25 * f.z_turn.to_numpy())
    sale = np.exp(lnat) * turn[:, None] * np.exp(0.05 * r.normal(size=(n, T)))
    # trademarks in force: opening stock at the end of 1991, then registrations and cancellations
    s_open = np.round(np.exp(2.7 + 0.45 * (f.size0.to_numpy() - 7.2) + 0.25 * np.array([IND[s]["mkt"] for s in ind])
                             + 0.7 * f.z_tm.to_numpy())).astype(int) + 1
    reg = np.zeros((n, T), int)
    canc = np.zeros((n, T), int)
    stock = np.zeros((n, T), int)
    stock[:, 0] = s_open
    for t in range(1, T):
        lam = 0.085 * stock[:, t - 1] * np.exp(0.15 * r.normal(size=n)) + 0.3
        reg[:, t] = r.poisson(lam)
        canc[:, t] = r.binomial(stock[:, t - 1], 0.045)
        stock[:, t] = stock[:, t - 1] + reg[:, t] - canc[:, t]
    stock = np.maximum(stock, 1)
    xrd = np.where(f.rd_rep.to_numpy()[:, None], rds * sale, np.nan)
    pat = np.where(f.rd_rep.to_numpy()[:, None],
                   r.poisson(np.exp(-2.6 + 0.85 * np.log1p(np.nan_to_num(xrd)))),
                   r.poisson(0.08, size=(n, T)))
    # capability inefficiencies (true), lowered by marketing department power
    arl, ars = ms.ar1(n, T, 0.6, 0.8, r), ms.ar1(n, T, 0.6, 0.8, r)
    u_l = np.exp(CAP["l0"] + CAP["l_firm"] * f.z_capl.to_numpy()[:, None] + CAP["l_ar"] * arl - CAP["l_pw"] * pw)
    u_s = np.exp(CAP["s0"] + CAP["s_firm"] * f.z_caps.to_numpy()[:, None] + CAP["s_ar"] * ars - CAP["s_pw"] * pw
                 + CAP["s_size"] * (lnat - 7.2))
    lads, lsgas = np.log(ads / ad_med[:, None]), np.log(sgas / sga_med[:, None])
    lag = lambda a: np.concatenate([a[:, :1], a[:, :-1]], axis=1)  # noqa: E731
    # market-based asset (log): marketing frontier plus noise minus inefficiency (Appendix E)
    mba = (0.30 + 0.18 * lads + 0.07 * lag(lads) + 0.10 * lsgas + 0.04 * lag(lsgas)
           + 0.08 * (np.log(stock) - 3.0) + 0.10 * r.normal(size=(n, T)) - u_l)
    ind_q = np.array([0.35 if s in TECH else (0.05 if s in FIN_UTIL else 0.15) for s in ind])
    lnq = (ind_q[:, None] + np.array([LNQ_YEAR[y] for y in yrs])[None, :]
           + 0.05 * np.log1p(100 * np.nan_to_num(np.where(f.rd_rep.to_numpy()[:, None], rds, 0.0)))
           + 0.04 * np.log1p(pat) + 0.10 * f.z_mq.to_numpy()[:, None] + mba)
    if_fin = np.isin(ind, FIN_UTIL)
    lev = np.clip(0.25 + 0.10 * r.normal(size=n) + 0.35 * if_fin, 0.02, 0.85)
    q = np.maximum(np.exp(lnq), lev[:, None] + 0.10)
    # cash flow frontier (short-run leveraging capability)
    lcf = (np.log(sale) - 2.05 + 0.15 * lads + 0.05 * lag(lads) + 0.25 * lsgas + 0.05 * lag(lsgas)
           + 0.05 * (np.log(stock) - 3.0) + 0.03 * mba * (lnat - 7.2) + 0.12 * r.normal(size=(n, T)) - u_s)
    cf = np.exp(lcf)
    # segments (number of business units) and the true firm-year count
    nseg_base = 1 + np.minimum(22, r.poisson(np.exp(0.42 + 0.22 * (f.size0.to_numpy() - 7.2)
                                                    + 0.45 * f.z_seg.to_numpy())))
    nseg = np.zeros((n, T), int)
    for i in range(n):
        cur = nseg_base[i]
        for t in range(T):
            if r.random() < 0.08:
                cur = int(np.clip(cur + r.choice([-1, 1]), 1, 23))
            nseg[i, t] = cur
    return dict(pw=pw, lnat=lnat, sale=sale, ads=ads, sgas=sgas, xrd=xrd, stock=stock, reg=reg, canc=canc,
                pat=pat, u_l=u_l, u_s=u_s, mba=mba, q=q, lev=lev, cf=cf, nseg=nseg)


def roa_and_returns(r, f, e, hhi_ft):
    """ROA (percent) and yearly abnormal returns (decimal) with lagged effects (Table 3 signs)."""
    n, T = e["pw"].shape
    cl = lambda a: a - a.mean(axis=1, keepdims=True)  # within-firm deviation  # noqa: E731
    X = dict(pw=cl(e["pw"]), lr=cl(-e["u_l"]), sr=cl(-e["u_s"]), size=e["lnat"] - 7.2, sbu=e["nseg"] - 2.8,
             hhi=hhi_ft - 0.18)
    yr = {y: v for y, v in zip(FUNDA_YEARS, 1.2 * r.normal(size=T))}
    roa = np.zeros((n, T))
    mu = f.roa_mu.to_numpy()
    roa[:, 0] = mu + ROA_FX["eps"] * r.normal(size=n)
    for t in range(1, T):
        fx = sum(ROA_FX[k] * X[k][:, t - 1] for k in X)
        eps = ROA_FX["eps"] * r.standard_t(4, size=n) / np.sqrt(2)
        roa[:, t] = mu + yr[FUNDA_YEARS[t]] + ROA_FX["rho"] * (roa[:, t - 1] - mu) + fx + eps
    big = r.random((n, T)) < 0.004  # rare large write-offs (Table 2 minimum is far below -100%)
    roa[big] -= r.uniform(60, 500, big.sum())
    ab = np.zeros((n, T))
    th = f.theta.to_numpy()
    ab[:, 0] = th + TSR_FX["eps"] * r.normal(size=n)
    for t in range(1, T):
        fx = sum(TSR_FX[k] * X[k][:, t - 1] for k in X)
        ab[:, t] = th + TSR_FX["rho"] * (ab[:, t - 1] - th) + fx + TSR_FX["eps"] * r.standard_t(4, size=n) / np.sqrt(2)
    return roa, ab


# --------------------------------------------------------------------------- #
# 6. Industry universe for the HHI (all Compustat firms in the frame's three-digit industries)
# --------------------------------------------------------------------------- #
def build_universe(r, f, e):
    rows = []
    T = len(FUNDA_YEARS)
    k = 0
    for s3 in sorted(f.sic3.unique()):
        n_other = int(np.exp(3.5 + 0.5 * r.normal()))
        conc = r.uniform(1.0, 1.5)  # dispersion of firm sizes in the industry
        for _ in range(n_other):
            a = int(r.integers(1991, 2009))
            b = int(min(2011, a + r.integers(2, 21)))
            lvl = 5.8 + conc * r.normal()
            gr = np.cumsum(0.05 + 0.12 * r.normal(size=T))
            for t, y in enumerate(FUNDA_YEARS):
                if a <= y <= b:
                    rows.append({"tmp": k, "sic": s3 * 10 + int(r.choice([0, 0, 1, 2, 5, 9])), "fyear": y,
                                 "sale": float(np.exp(lvl + gr[t] - gr[2]))})
            k += 1
    other = pd.DataFrame(rows)
    # HHI by three-digit SIC and year over the frame firms (in Compustat) and the other firms
    fr = []
    for i, x in f.iterrows():
        for t, y in enumerate(FUNDA_YEARS):
            if x.c0 <= y <= x.c1:
                fr.append({"i": i, "sic3": x.sic3, "fyear": y, "sale": e["sale"][i, t]})
    fr = pd.DataFrame(fr)
    allf = pd.concat([fr[["sic3", "fyear", "sale"]], other.assign(sic3=other.sic // 10)[["sic3", "fyear", "sale"]]])
    tot = allf.groupby(["sic3", "fyear"]).sale.transform("sum")
    allf = allf.assign(sh2=(allf.sale / tot) ** 2)
    hhi = allf.groupby(["sic3", "fyear"]).sh2.sum()
    hhi_ft = np.full((len(f), T), 0.18)
    for i, x in f.iterrows():
        for t, y in enumerate(FUNDA_YEARS):
            if (x.sic3, y) in hhi.index:
                hhi_ft[i, t] = hhi.loc[(x.sic3, y)]
    return other, hhi_ft


# --------------------------------------------------------------------------- #
# 7. Assemble every file
# --------------------------------------------------------------------------- #
def month_fyear(y: int, mo: int, fyr: int) -> int:
    """Compustat fiscal year a calendar month belongs to (fyear convention: FYE Jan-May -> year - 1)."""
    if fyr >= 6:
        return y if mo <= fyr else y + 1
    return y - 1 if mo <= fyr else y


def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    f = build_frame(r)
    m = marketing_latent(r, f)
    ec, comp = build_rosters(r, f, m)
    e = build_economics(r, f, comp)
    other, hhi_ft = build_universe(r, f, e)
    roa, ab = roa_and_returns(r, f, e, hhi_ft)
    T = len(FUNDA_YEARS)

    # ---- identifiers -------------------------------------------------------------------------
    n_other = other.tmp.nunique()
    keys = ms.gvkeys(len(f) + n_other, start=940001)
    perm = r.permutation(len(keys))
    f["gvkey"] = keys[perm[:len(f)]]
    omap = dict(zip(sorted(other.tmp.unique()), keys[perm[len(f):]]))
    other["gvkey"] = other.tmp.map(omap)
    sfx = ["INC", "CORP", "CO", "INC", "HOLDINGS INC", "GROUP INC"]
    f["conm"] = [f"FIRM {g} {sfx[g % 6]}" for g in f.gvkey]

    # ---- ExecuComp ----------------------------------------------------------------------------
    ec["gvkey"] = f.gvkey.to_numpy()[ec.gvkey_i.to_numpy()]
    execucomp = ec[["gvkey", "year", "execid", "titleann", "tdc1", "ceoann"]].sort_values(
        ["gvkey", "year", "execid"]).reset_index(drop=True)

    # ---- Compustat fundamentals ----------------------------------------------------------------
    rows = []
    for i, x in f.iterrows():
        for t, y in enumerate(FUNDA_YEARS):
            if not (x.c0 <= y <= x.c1):
                continue
            at = float(np.exp(e["lnat"][i, t]))
            sale = float(e["sale"][i, t])
            debt = e["lev"][i] * at
            mve = max(e["q"][i, t] * at - debt, 0.02 * at)
            price = float(np.exp(np.log(28) + 0.04 * (y - 1993) + 0.5 * np.sin(i + t)))
            xad = e["ads"][i, t] * sale
            xsga = e["sgas"][i, t] * sale
            if x.role == "no_ad" or (r.random() < 0.02 and not (x.role == "sample" and x.run_s - 1 <= y <= x.run_e)):
                xad = np.nan
            if x.role == "no_sga":
                xsga = np.nan
            cf = float(e["cf"][i, t])
            if x.role != "sample" and r.random() < 0.04:
                cf = -0.3 * cf
            rows.append({"gvkey": x.gvkey, "fyear": y, "fyr": int(x.fyr), "sale": sale, "at": at,
                         "ib": roa[i, t] / 100 * at, "oancf": cf, "xsga": xsga, "xad": xad,
                         "xrd": e["xrd"][i, t], "prcc_f": price, "csho": mve / price,
                         "dltt": debt * 0.8, "dlc": debt * 0.2, "pstk": 0.0 if (i % 9) else 0.01 * at})
    funda = pd.DataFrame(rows)
    funda.insert(2, "datadate", [f"{y + (1 if m_ <= 5 else 0)}-{m_:02d}-{[31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m_ - 1]}"
                                 for y, m_ in zip(funda.fyear, funda.fyr)])
    company = f[["gvkey", "conm", "sic"]].copy()
    universe = pd.concat([
        funda[["gvkey", "fyear", "sale"]].merge(company[["gvkey", "sic"]], on="gvkey"),
        other[["gvkey", "fyear", "sic", "sale"]]], ignore_index=True)
    universe = universe[universe.fyear.between(1992, 2008)][["gvkey", "fyear", "sic", "sale"]]
    universe = universe.sort_values(["gvkey", "fyear"]).reset_index(drop=True)

    # ---- segments (business units) ----------------------------------------------------------------
    seg_rows = []
    dd_map = dict(zip(zip(funda.gvkey, funda.fyear), funda.datadate))
    for i, x in f.iterrows():
        for t, y in enumerate(FUNDA_YEARS):
            if not (x.c0 <= y <= x.c1) or y < 1992 or y > 2008:
                continue
            k = int(e["nseg"][i, t])
            sh = r.dirichlet(np.ones(k) * 1.5) if k > 1 else np.ones(1)
            sh = np.sort(sh)[::-1]
            dd = dd_map[(x.gvkey, y)]
            codes = [int(x.sic)] + [int(x.sic2 * 100 + r.integers(0, 99)) if r.random() < 0.6
                                    else int(r.choice(SIC2) * 100 + r.integers(0, 99)) for _ in range(k - 1)]
            for j in range(k):
                seg_rows.append({"gvkey": x.gvkey, "datadate": dd, "srcdate": dd, "stype": "BUSSEG", "sid": j + 1,
                                 "sics1": codes[j], "sales": float(e["sale"][i, t] * sh[j])})
            if r.random() < 0.12 and y < 2008:  # restated in next year's filing
                nxt = f"{int(dd[:4]) + 1}{dd[4:]}"
                for j in range(k):
                    seg_rows.append({"gvkey": x.gvkey, "datadate": dd, "srcdate": nxt, "stype": "BUSSEG",
                                     "sid": j + 1, "sics1": codes[j],
                                     "sales": float(e["sale"][i, t] * sh[j] * np.exp(0.02 * r.normal()))})
    segments = pd.DataFrame(seg_rows)

    # ---- factors and CRSP ---------------------------------------------------------------------------
    rf_ = ms.rng(SEED + 11)
    fac = []
    for y in range(1992, 2013):
        mk = rf_.normal(0, 4.3, 12)
        mk = mk - mk.mean() + (100 * np.log(1 + MKT_ANNUAL[y]) - RF_ANNUAL[y]) / 12
        for mo in range(12):
            fac.append({"yyyymm": y * 100 + mo + 1, "mkt_rf": mk[mo], "smb": rf_.normal(0.2, 3.0),
                        "hml": rf_.normal(0.3, 3.0), "rf": max(RF_ANNUAL[y] / 12 + 0.02 * rf_.normal(), 0.0),
                        "mom": rf_.normal(0.7, 4.5)})
    fac = pd.DataFrame(fac)
    ff3 = fac[["yyyymm", "mkt_rf", "smb", "hml", "rf"]]
    mom = fac[["yyyymm", "mom"]]
    facm = fac.set_index("yyyymm")
    rc = ms.rng(SEED + 13)
    linked = f[f.role != "no_link"].index.to_numpy()
    permno = ms.permnos(len(linked), start=81001, rng_=rc)
    crsp_rows, links = [], []
    ym_all = [(y, mo) for y in range(1992, 2013) for mo in range(1, 13)]
    month_end = {(y, mo): (pd.Timestamp(y, mo, 1) + pd.offsets.BMonthEnd(0)).strftime("%Y-%m-%d") for y, mo in ym_all}
    F = facm.loc[[y * 100 + mo for y, mo in ym_all], ["mkt_rf", "smb", "hml", "mom", "rf"]].to_numpy()
    for p, i in zip(permno, linked):
        x = f.loc[i]
        b = np.array([1.0 + 0.3 * rc.normal(), 0.3 + 0.5 * rc.normal(), 0.1 + 0.5 * rc.normal(), -0.05 + 0.2 * rc.normal()])
        sd = 0.09 + 0.05 * rc.random() + (0.03 if x.sic2 in TECH else 0.0)
        # fiscal years ending in January-May close in the next calendar year (CRSP runs into 2012)
        y0, y1 = max(1992, int(x.c0)), min(2012, int(x.c1) + (1 if x.fyr <= 5 else 0))
        k0, k1 = (y0 - 1992) * 12, (y1 - 1992) * 12 + 12
        fy = np.array([month_fyear(y, mo, int(x.fyr)) for y, mo in ym_all[k0:k1]])
        tix = np.clip(fy, 1991, 2011) - 1991
        ret = (F[k0:k1, 4] + F[k0:k1, :4] @ b) / 100 + ab[i, tix] / 12 + sd * rc.standard_t(5, size=k1 - k0) / np.sqrt(5 / 3)
        jump = rc.random(k1 - k0) < 0.002  # rare extreme months (Table 2's TSR maximum is above 1,500%)
        ret[jump] += rc.uniform(0.5, 3.0, jump.sum())
        ret = np.maximum(ret, -0.95)
        if x.c0 > 1992:
            ret[0] = np.nan  # new listing: no return in the first month
        for k in range(k1 - k0):
            crsp_rows.append((int(p), month_end[ym_all[k0 + k]], ret[k]))
        links.append({"gvkey": x.gvkey, "lpermno": int(p), "linktype": "LC" if rc.random() < 0.92 else "LU",
                      "linkprim": "P", "linkdt": f"{y0}-01-01",
                      "linkenddt": "E" if x.c1 == 2011 else f"{y1}-12-31"})
    crsp = pd.DataFrame(crsp_rows, columns=["permno", "date", "ret"])
    link = pd.DataFrame(links)

    # ---- USPTO ---------------------------------------------------------------------------------------
    ru = ms.rng(SEED + 17)
    match, counts, open_stock = [], [], []
    aid = 300001
    for i, x in f.iterrows():
        if x.role == "no_tm":
            continue
        na = int(ru.choice([1, 1, 1, 2, 2, 3]))
        w = ru.dirichlet(np.ones(na) * 2.0) if na > 1 else np.ones(1)
        names = [f"FIRM {x.gvkey}", f"FIRM {x.gvkey} BRANDS LLC", f"FIRM {x.gvkey} TECHNOLOGIES"]
        ids_ = []
        for j in range(na):
            match.append({"assignee_id": f"A{aid}", "assignee_name": names[j], "gvkey": x.gvkey})
            ids_.append(f"A{aid}")
            aid += 1
        # split the firm's flows across its assignees
        s_split = ru.multinomial(int(e["stock"][i, 0]), w)
        for j, a in enumerate(ids_):
            open_stock.append({"assignee_id": a, "tm_in_force_1991": int(s_split[j])})
        for t, y in enumerate(FUNDA_YEARS):
            if y < 1992 or y > 2008:
                continue
            rr = ru.multinomial(int(e["reg"][i, t]), w)
            cc = ru.multinomial(int(e["canc"][i, t]), w)
            pp = ru.multinomial(int(e["pat"][i, t]), w)
            for j, a in enumerate(ids_):
                if rr[j] + cc[j] + pp[j] > 0:
                    counts.append({"assignee_id": a, "year": y, "patents_granted": int(pp[j]),
                                   "tm_registered": int(rr[j]), "tm_cancelled_or_expired": int(cc[j])})
    uspto_match = pd.DataFrame(match)
    uspto_counts = pd.DataFrame(counts)
    uspto_open = pd.DataFrame(open_stock)

    # ---- most-admired-companies ratings (management quality) -----------------------------------------
    ra = ms.rng(SEED + 19)
    big = f.size0 > np.quantile(f.size0, 0.55)
    amac = []
    for i, x in f[big].iterrows():
        for y in range(max(1993, int(x.c0)), min(2008, int(x.c1)) + 1):
            if ra.random() < 0.85:
                nm = f"Firm {x.gvkey}" + ("" if ra.random() < 0.8 else ra.choice([" Group", " Holdings", " Cos."]))
                amac.append({"company": nm, "year": y,
                             "mgmt_quality": float(np.clip(6.4 + 0.8 * x.z_mq + 0.35 * ra.normal(), 1.0, 10.0))})
    amac = pd.DataFrame(amac)

    # ---- validation survey (final year; Appendix D) ---------------------------------------------------
    rs = ms.rng(SEED + 23)
    t08 = FUNDA_YEARS.index(2008)
    elig = f[(f.role == "sample") & (f.run_e == 2008)].index.to_numpy()
    hi = [i for i in elig if e["pw"][i, t08] > 0]
    lo = [i for i in elig if e["pw"][i, t08] == 0]
    hi_s = list(rs.choice(hi, size=min(12, len(hi)), replace=False))
    lo_s = list(rs.choice(lo, size=80 - len(hi_s), replace=False))
    firms_s = hi_s + lo_s
    resp_hi = set(rs.choice(hi_s, size=min(9, len(hi_s)), replace=False))
    resp_lo = set(rs.choice(lo_s, size=34, replace=False))
    multi = set(rs.choice(sorted(resp_hi | resp_lo), size=15, replace=False))
    roles = ["Chief Executive Officer", "Chief Financial Officer", "Chief Operating Officer",
             "Senior Marketing Executive", "Senior Sales Executive", "Head of Strategy", "Head of Human Resources"]
    contacts, responses = [], []
    cid = 1
    multi_l = sorted(multi)
    n_contacts = {i: (3 if i in multi else 2) for i in firms_s}           # 80 x 2 + 15 = 175 contacts
    n_resp = {i: (1 if (i in resp_hi or i in resp_lo) else 0) for i in firms_s}
    for k, i in enumerate(multi_l):                                        # 28 + 14 x 3 + 2 = 72 respondents
        n_resp[i] = 2 if k == 0 else 3
    for i in firms_s:
        n_r = n_resp[i]
        for j in range(n_contacts[i]):
            contacts.append({"contact_id": f"S{cid:03d}", "gvkey": f.gvkey[i], "role": roles[(cid + j) % len(roles)],
                             "responded": int(j < n_r)})
            if j < n_r:
                lat = 0.9 * (e["pw"][i, t08] > 0) + 0.7 * rs.normal()
                responses.append({"contact_id": f"S{cid:03d}", "gvkey": f.gvkey[i],
                                  "response_date": f"2009-{int(rs.integers(3, 7)):02d}-{int(rs.integers(1, 29)):02d}",
                                  "lat": lat})
            cid += 1
    contacts = pd.DataFrame(contacts)
    resp = pd.DataFrame(responses)
    lat = resp.pop("lat").to_numpy()
    rank = np.clip(np.round(3.6 - 1.0 * lat + 0.8 * rs.normal(size=len(lat))), 1, 8).astype(int)
    resp["mkt_function_rank"] = rank
    for name, n_it, shift, load in [("exec_power", 3, 0.75, 0.75), ("dept_influence", 4, 0.20, 0.75),
                                    ("dept_respect", 3, 0.55, 0.65), ("tmt_influence", 3, 1.05, 0.40)]:
        items = ms.likert(lat + 0.3 * rs.normal(size=len(lat)), n_it, rs, loading=load, shift=shift)
        for j in range(n_it):
            resp[f"{name}_{j + 1}"] = items[:, j]
    # a few unanswered items
    for c in ["dept_influence_3", "dept_respect_2", "tmt_influence_1"]:
        resp.loc[rs.random(len(resp)) < 0.04, c] = np.nan

    # ---- external rankings (Appendix F) ---------------------------------------------------------------
    rk = ms.rng(SEED + 29)
    cons = np.isin(f.sic2, [20, 21, 23, 27, 28, 36, 39, 48, 53, 54, 56, 57, 58, 59, 70, 73, 78, 79])
    ranks = []
    for y in range(2001, 2009):
        t = FUNDA_YEARS.index(y)
        score = -e["u_l"][:, t] + 0.6 * (e["lnat"][:, t] - 7.2) + 0.3 * rk.normal(size=len(f)) + 1.0 * cons
        top = np.argsort(-score)[:30]
        for k, i in enumerate(top):
            ranks.append({"ranking": "most_valuable_brands", "year": y, "rank": k + 1, "company": f"Firm {f.gvkey[i]}"})
    for y in range(1999, 2009):
        t = FUNDA_YEARS.index(y)
        score = -e["u_s"][:, t] + 0.4 * (e["lnat"][:, t] - 7.2) + 0.3 * rk.normal(size=len(f))
        top = np.argsort(-score)[:20]
        for k, i in enumerate(top):
            ranks.append({"ranking": "best_sales_force", "year": y, "rank": k + 1, "company": f"Firm {f.gvkey[i]}"})
    rankings = pd.DataFrame(ranks)

    return {
        "execucomp_anncomp.csv": execucomp,
        "compustat_company.csv": company.sort_values("gvkey").reset_index(drop=True),
        "compustat_funda_annual.csv": funda.sort_values(["gvkey", "fyear"]).reset_index(drop=True),
        "compustat_universe_sales.csv": universe,
        "compustat_segments.csv": segments.sort_values(["gvkey", "datadate", "srcdate", "sid"]).reset_index(drop=True),
        "crsp_monthly.csv": crsp,
        "ccm_link.csv": link.sort_values("gvkey").reset_index(drop=True),
        "ff3_factors_monthly.csv": ff3,
        "momentum_factor_monthly.csv": mom,
        "uspto_assignee_firm_match.csv": uspto_match,
        "uspto_assignee_year_counts.csv": uspto_counts,
        "uspto_trademarks_in_force_1991.csv": uspto_open,
        "admired_companies_ratings.csv": amac,
        "validation_survey_contacts.csv": contacts,
        "validation_survey_responses.csv": resp,
        "external_rankings.csv": rankings,
    }


# --------------------------------------------------------------------------- #
# 8. Codebook
# --------------------------------------------------------------------------- #
CODEBOOK = {
    "execucomp_anncomp.csv": {
        "description": "One row per executive listed for a frame firm and fiscal year, 1992-2008: all 1,000 randomly "
                       "drawn ExecuComp firms, including the 388 that later drop out for missing data.",
        "mimics": "ExecuComp annual compensation file (titles and identifiers synthetic; names omitted)",
        "unit": "executive-firm-year",
        "key": ["gvkey", "year", "execid"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key (links every file)",
            "year": "Fiscal year of the proxy data",
            "execid": "Synthetic executive identifier; stays the same while the person keeps the same seat",
            "titleann": "Title as printed in the proxy statement: abbreviations, upper case and punctuation vary",
            "tdc1": ("Total compensation (salary, bonus, stock and option awards, other pay); missing for a few "
                     "executives", "USD thousands"),
            "ceoann": "'CEO' for the executive who was CEO during the year, blank otherwise (left blank for some "
                      "CEOs in 1992-1993)",
        },
    },
    "compustat_company.csv": {
        "description": "One row per frame firm (the 1,000 ExecuComp firms).",
        "mimics": "Compustat company header (names synthetic)",
        "unit": "firm",
        "key": ["gvkey"],
        "columns": {
            "gvkey": "Firm key",
            "conm": "Synthetic company name",
            "sic": ("Primary four-digit SIC code; the first two digits give the industry of Appendix A and the "
                    "first three the three-digit industry", "SIC code"),
        },
    },
    "compustat_funda_annual.csv": {
        "description": "One row per frame firm and fiscal year while the firm is in Compustat, 1991-2011 (the "
                       "1991 year feeds the lagged inputs; 2009-2011 feed the forward performance measures).",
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
            "ib": ("Income before extraordinary items", "USD millions"),
            "oancf": ("Net cash flow from operating activities (can be negative)", "USD millions"),
            "xsga": ("Selling, general and administrative expense; missing when not reported", "USD millions"),
            "xad": ("Advertising expense; missing when not reported", "USD millions"),
            "xrd": ("Research and development expense; missing when not reported", "USD millions"),
            "prcc_f": ("Share price at fiscal year-end", "USD"),
            "csho": ("Common shares outstanding", "millions"),
            "dltt": ("Long-term debt", "USD millions"),
            "dlc": ("Debt in current liabilities", "USD millions"),
            "pstk": ("Preferred stock (carrying value)", "USD millions"),
        },
    },
    "compustat_universe_sales.csv": {
        "description": "Net sales of every Compustat firm in the three-digit SIC industries where frame firms "
                       "operate, 1992-2008: the frame firms plus all other listed firms of those industries.",
        "mimics": "Compustat Fundamentals Annual, industry-wide extract",
        "unit": "firm-fiscal year",
        "key": ["gvkey", "fyear"],
        "columns": {
            "gvkey": "Firm key (frame firms and other Compustat firms)",
            "fyear": "Fiscal year",
            "sic": ("Primary four-digit SIC code", "SIC code"),
            "sale": ("Net sales", "USD millions"),
        },
    },
    "compustat_segments.csv": {
        "description": "One row per business segment record of the frame firms, fiscal years 1992-2008, as first "
                       "reported and, for some years, as restated in the following year's filing.",
        "mimics": "Compustat Segments (business segments)",
        "unit": "segment record",
        "key": ["gvkey", "datadate", "srcdate", "sid"],
        "columns": {
            "gvkey": "Firm key",
            "datadate": ("Fiscal year-end the segment data describe", "YYYY-MM-DD"),
            "srcdate": ("Date of the filing the record comes from; later than datadate for restated data",
                        "YYYY-MM-DD"),
            "stype": "Segment type (BUSSEG = business segment)",
            "sid": "Segment identifier within the firm",
            "sics1": ("Primary SIC code of the segment", "SIC code"),
            "sales": ("Segment sales", "USD millions"),
        },
    },
    "crsp_monthly.csv": {
        "description": "Monthly holding-period returns of the frame firms' common stock while listed, 1992-2012.",
        "mimics": "CRSP monthly stock file (msf)",
        "unit": "security-month",
        "key": ["permno", "date"],
        "columns": {
            "permno": "Synthetic CRSP permanent security identifier",
            "date": ("Last trading day of the month", "YYYY-MM-DD"),
            "ret": ("Holding-period return including dividends; missing in a new listing's first month",
                    "decimal"),
        },
    },
    "ccm_link.csv": {
        "description": "Links between Compustat firm keys and CRSP securities (25 frame firms have no link).",
        "mimics": "CRSP/Compustat Merged link table",
        "unit": "link record",
        "key": ["gvkey", "lpermno"],
        "columns": {
            "gvkey": "Firm key",
            "lpermno": "Linked CRSP permno",
            "linktype": "Link type (LC = researched and confirmed, LU = unresearched)",
            "linkprim": "Primary link flag (P = primary)",
            "linkdt": ("First date the link is valid", "YYYY-MM-DD"),
            "linkenddt": ("Last date the link is valid; 'E' = still active", "YYYY-MM-DD or E"),
        },
    },
    "ff3_factors_monthly.csv": {
        "description": "Monthly Fama-French three factors and the risk-free rate, 1992-2012 (synthetic values).",
        "mimics": "Fama-French research factors (monthly)",
        "unit": "month",
        "key": ["yyyymm"],
        "columns": {
            "yyyymm": ("Month", "YYYYMM"),
            "mkt_rf": ("Market return minus the risk-free rate", "percent"),
            "smb": ("Small-minus-big size factor", "percent"),
            "hml": ("High-minus-low value factor", "percent"),
            "rf": ("One-month risk-free rate", "percent"),
        },
    },
    "momentum_factor_monthly.csv": {
        "description": "Monthly momentum factor, 1992-2012 (synthetic values).",
        "mimics": "Carhart / Fama-French momentum factor (monthly)",
        "unit": "month",
        "key": ["yyyymm"],
        "columns": {
            "yyyymm": ("Month", "YYYYMM"),
            "mom": ("Winners-minus-losers momentum factor", "percent"),
        },
    },
    "uspto_assignee_firm_match.csv": {
        "description": "Patent and trademark owners (assignees) matched to frame firms; a firm can own through "
                       "several assignees, and 60 frame firms have no match.",
        "mimics": "Assignee-to-firm name match built from USPTO records",
        "unit": "assignee",
        "key": ["assignee_id"],
        "columns": {
            "assignee_id": "Synthetic assignee identifier",
            "assignee_name": "Assignee name as registered (synthetic)",
            "gvkey": "Matched firm key",
        },
    },
    "uspto_assignee_year_counts.csv": {
        "description": "Yearly patent grants, trademark registrations and trademark cancellations or expirations "
                       "per assignee, 1992-2008; assignee-years with no activity are not listed.",
        "mimics": "USPTO patent grant and trademark case files, counted by assignee and year",
        "unit": "assignee-year",
        "key": ["assignee_id", "year"],
        "columns": {
            "assignee_id": "Assignee identifier",
            "year": "Calendar year of the grant, registration or cancellation",
            "patents_granted": ("Utility patents granted", "count"),
            "tm_registered": ("Trademarks registered", "count"),
            "tm_cancelled_or_expired": ("Registered trademarks cancelled or expired", "count"),
        },
    },
    "uspto_trademarks_in_force_1991.csv": {
        "description": "Registered trademarks each assignee held at the end of 1991 (the opening stock).",
        "mimics": "USPTO trademark case files, stock of live registrations",
        "unit": "assignee",
        "key": ["assignee_id"],
        "columns": {
            "assignee_id": "Assignee identifier",
            "tm_in_force_1991": ("Live registered trademarks at the end of 1991", "count"),
        },
    },
    "admired_companies_ratings.csv": {
        "description": "Peer ratings of the quality of management for the larger frame firms that the survey "
                       "covers, 1993-2008 (not every firm, not every year).",
        "mimics": "Most-admired-companies survey, quality-of-management attribute",
        "unit": "company-year",
        "key": ["company", "year"],
        "columns": {
            "company": "Company name as printed by the survey (not a firm key; suffixes vary)",
            "year": "Survey year",
            "mgmt_quality": ("Average peer rating of the quality of management", "0-10 scale"),
        },
    },
    "validation_survey_contacts.csv": {
        "description": "The 175 senior managers in 80 sample firms who were asked to take the validation survey, "
                       "with a flag for those who answered.",
        "mimics": "Survey mailing list (synthetic)",
        "unit": "contact",
        "key": ["contact_id"],
        "columns": {
            "contact_id": "Synthetic contact identifier",
            "gvkey": "Firm key",
            "role": "Position of the contact",
            "responded": ("1 if the contact returned the questionnaire", "0/1"),
        },
    },
    "validation_survey_responses.csv": {
        "description": "Answers of the 72 respondents (43 firms) to the validation survey; multi-item scales on "
                       "7-point agreement scales, a few items unanswered.",
        "mimics": "Validation survey responses (items synthetic; see the paper's Appendix D for the scales)",
        "unit": "respondent",
        "key": ["contact_id"],
        "columns": {
            "contact_id": "Contact identifier",
            "gvkey": "Firm key",
            "response_date": ("Date the questionnaire came back", "YYYY-MM-DD"),
            "mkt_function_rank": ("Rank of the marketing function among the firm's functions by influence "
                                  "(1 = most influential)", "1-8"),
            "exec_power_1": ("Power of the top marketing executive, item 1", "1-7"),
            "exec_power_2": ("Power of the top marketing executive, item 2", "1-7"),
            "exec_power_3": ("Power of the top marketing executive, item 3", "1-7"),
            "dept_influence_1": ("Marketing department influence on strategic decisions, item 1", "1-7"),
            "dept_influence_2": ("Marketing department influence on strategic decisions, item 2", "1-7"),
            "dept_influence_3": ("Marketing department influence on strategic decisions, item 3", "1-7"),
            "dept_influence_4": ("Marketing department influence on strategic decisions, item 4", "1-7"),
            "dept_respect_1": ("Respect for the marketing department, item 1", "1-7"),
            "dept_respect_2": ("Respect for the marketing department, item 2", "1-7"),
            "dept_respect_3": ("Respect for the marketing department, item 3", "1-7"),
            "tmt_influence_1": ("Marketing's influence within the top management team, item 1", "1-7"),
            "tmt_influence_2": ("Marketing's influence within the top management team, item 2", "1-7"),
            "tmt_influence_3": ("Marketing's influence within the top management team, item 3", "1-7"),
        },
    },
    "external_rankings.csv": {
        "description": "Two published rankings used to check the capability scores: a top-30 list of the most "
                       "valuable brands (2001-2008) and a top-20 list of the best sales forces (1999-2008). "
                       "Only frame firms that appear on a list are included.",
        "mimics": "Annual brand-value and sales-force rankings (synthetic)",
        "unit": "list entry",
        "key": ["ranking", "year", "rank"],
        "columns": {
            "ranking": "Which list (most_valuable_brands or best_sales_force)",
            "year": "Year of the list",
            "rank": ("Position on the list among frame firms", "rank"),
            "company": "Company name as printed on the list (not a firm key)",
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    for name, df in build(r).items():
        dec = {"ret": 4} if name == "crsp_monthly.csv" else (2 if "factor" in name else 3)
        ms.save_csv(df, DATA_DIR, name, decimals=dec)
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
