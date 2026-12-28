"""
Synthetic raw data for:
    Tuli, K. R., & Bharadwaj, S. G. (2009), "Customer Satisfaction and Stock Returns Risk,"
    Journal of Marketing, 73(6), 184-197.

What the methodology section describes (paraphrased; journal page numbers):
    - Firm-level ACSI satisfaction scores (0-100), released once a year but in a different
      quarter for each sector (durables in Q2, retail in Q4), fourth quarter 1994 to fourth
      quarter 2006; only firms listed on NYSE, AMEX or NASDAQ and with at least three years of
      scores (pp. 187-188)              -> data/acsi_scores_wide.csv
                                         -> data/acsi_release_schedule.csv
    - CRSP daily stock returns; Fama-French three-factor regressions estimated on the daily
      data of the four quarters for which satisfaction is measured (Eq. 1-5, p. 187)
                                         -> data/crsp_daily.csv, data/crsp_stocknames.csv
    - Value-weighted market, SMB, HML, risk-free rate and momentum from Kenneth French's
      data library (p. 188)              -> data/ff_factors_daily.csv
    - COMPUSTAT quarterly items for the controls (Appendix, p. 195) aligned to the ACSI year
      (p. 188); the Herfindahl index uses the revenues of all firms in the SIC4 industry
                                         -> data/compustat_quarterly.csv, data/compustat_company.csv
    - Linking COMPUSTAT firms to CRSP securities (not described; needed in practice)
                                         -> data/ccm_link.csv
    - Robustness check with an aggregate-volatility factor (Table 4, p. 192)
                                         -> data/vol_index_daily.csv

Everything else (industry parameters, effect sizes, quirks) is assumed and documented in
README.md, Section 5. Run from anywhere:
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

TITLE = "Tuli & Bharadwaj (2009), Customer Satisfaction and Stock Returns Risk"
SEED = 20270202
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants (paper references; everything marked "assumed" is ours)
# --------------------------------------------------------------------------- #
ACSI_YEARS = list(range(1994, 2007))      # Q4 1994 to Q4 2006 (p. 188)
CAL_START, CAL_END = "1993-01-01", "2007-06-29"

# ACSI-style sectors and the calendar quarter in which their scores are released.
# Durables in Q2 and retail in Q4 are stated on p. 188; the other quarters are assumed.
# The 1994 baseline is released in Q4 1994 for every sector (assumed; the paper's data start
# in Q4 1994).
SECTORS = {
    "NON": ("Manufacturing/Nondurables", 3),
    "DUR": ("Manufacturing/Durables", 2),
    "RET": ("Retail Trade", 4),
    "TCU": ("Transportation, Communications & Utilities", 1),
    "FIN": ("Finance & Insurance", 4),
    "SVC": ("Services", 1),
}

# Two-digit SIC industries with their observation counts from Table 1 (p. 188). The number of
# firms per industry and every parameter after it are assumed:
#   firms, [(sic4, other Compustat firms in that SIC4)], ACSI score level, beta, log-idio shift,
#   long-term debt/assets, R&D/assets (None = never reported), sales/assets, dividend yield,
#   current ratio (None = no classified balance sheet), market equity/assets, OIBDP/assets,
#   log total assets ($M), SMB loading, HML loading
IND = {
    1: ("Agricultural production - crops", "NON", ["Food Processing"], 9, 1, [(100, 3)],
        79, 0.70, 0.10, 0.25, 0.0, 1.0, 0.020, 1.6, 0.6, 0.10, 8.2, 0.2, 0.3),
    20: ("Food and kindred products", "NON", ["Food Processing", "Beverages"], 188, 21,
         [(2011, 20), (2033, 35), (2043, 3), (2052, 10), (2060, 15), (2080, 20), (2086, 12), (2090, 35)],
         81, 0.65, -0.15, 0.25, 0.004, 1.1, 0.030, 1.1, 1.2, 0.17, 9.3, -0.2, 0.3),
    21: ("Tobacco products", "NON", ["Tobacco Products"], 7, 1, [(2111, 2)],
         77, 0.60, 0.00, 0.30, 0.004, 0.7, 0.045, 1.2, 1.5, 0.22, 10.8, -0.2, 0.4),
    22: ("Textile mill products", "NON", ["Apparel"], 6, 1, [(2211, 12)],
         79, 0.90, 0.20, 0.30, 0.0, 1.2, 0.020, 2.2, 0.5, 0.10, 7.6, 0.4, 0.4),
    23: ("Apparel and other finished products", "NON", ["Apparel"], 30, 4,
         [(2300, 6), (2320, 10), (2330, 12)],
         80, 0.95, 0.20, 0.20, 0.0, 1.4, 0.015, 2.5, 0.9, 0.14, 8.0, 0.3, 0.2),
    27: ("Printing, publishing and allied", "NON", ["Newspapers"], 10, 1, [(2711, 18)],
         70, 0.80, -0.10, 0.25, 0.0, 0.8, 0.015, 1.2, 1.2, 0.17, 9.0, 0.0, 0.2),
    28: ("Chemicals and allied products", "NON", ["Personal Care & Cleaning Products"], 43, 5,
         [(2840, 16), (2844, 22)],
         81, 0.80, -0.05, 0.20, 0.03, 0.9, 0.025, 1.3, 2.0, 0.20, 9.6, -0.2, -0.1),
    29: ("Petroleum refining", "NON", ["Gasoline Stations"], 30, 4, [(2911, 22)],
         76, 0.65, -0.10, 0.15, 0.002, 1.2, 0.030, 1.1, 0.9, 0.14, 10.8, -0.2, 0.4),
    30: ("Rubber and miscellaneous plastics", "NON", ["Athletic Shoes"], 23, 3, [(3021, 2), (3011, 5)],
         77, 1.00, 0.20, 0.15, 0.005, 1.3, 0.010, 2.2, 1.0, 0.14, 8.5, 0.2, 0.0),
    35: ("Industrial machinery and computer equipment", "DUR", ["Personal Computers"], 47, 6,
         [(3571, 20), (3577, 25)],
         74, 1.15, 0.35, 0.08, 0.07, 1.1, 0.003, 1.4, 2.2, 0.12, 9.6, 0.1, -0.6),
    36: ("Electrical equipment, excluding computers", "DUR",
         ["Household Appliances", "Consumer Electronics"], 40, 5, [(3630, 3), (3651, 12)],
         81, 1.05, 0.10, 0.15, 0.04, 1.0, 0.015, 1.4, 1.5, 0.13, 9.4, 0.1, -0.2),
    37: ("Transportation equipment", "DUR", ["Automobiles & Light Vehicles"], 72, 9,
         [(3711, 8), (3714, 25)],
         79, 1.05, 0.00, 0.35, 0.03, 0.8, 0.030, 1.1, 0.3, 0.08, 10.9, 0.0, 0.4),
    42: ("Motor freight transportation", "TCU", ["Express Delivery"], 6, 1, [(4210, 3)],
         82, 1.00, 0.00, 0.20, 0.0, 1.4, 0.005, 1.2, 0.9, 0.14, 9.2, 0.1, 0.2),
    45: ("Transportation by air", "TCU", ["Airlines", "Express Delivery"], 75, 9,
         [(4512, 10), (4513, 2)],
         66, 1.15, 0.25, 0.35, 0.0, 0.9, 0.003, 0.8, 0.4, 0.09, 9.3, 0.3, 0.3),
    47: ("Transportation services", "TCU", ["Express Delivery"], 7, 1, [(4731, 15)],
         76, 1.00, 0.20, 0.20, 0.0, 1.5, 0.010, 1.1, 0.8, 0.10, 8.0, 0.3, 0.1),
    48: ("Communications", "TCU",
         ["Fixed-Line Telephone Service", "Cable & Satellite TV", "Wireless Telephone Service"], 57, 7,
         [(4813, 10), (4841, 3), (4812, 6)],
         69, 1.00, 0.05, 0.35, 0.005, 0.45, 0.015, 0.8, 0.9, 0.16, 10.6, -0.1, -0.1),
    49: ("Electric, gas and sanitary services", "TCU", ["Energy Utilities"], 255, 29,
         [(4911, 70), (4931, 30), (4924, 25)],
         76, 0.45, -0.40, 0.30, 0.001, 0.35, 0.045, 0.9, 0.55, 0.10, 9.4, -0.1, 0.5),
    52: ("Building materials and garden retail", "RET", ["Specialty Retail Stores"], 12, 1, [(5211, 3)],
         75, 1.10, 0.00, 0.15, 0.0, 2.0, 0.005, 1.4, 1.8, 0.17, 9.8, 0.0, -0.1),
    53: ("General merchandise stores", "RET", ["Department & Discount Stores"], 98, 12,
         [(5311, 10), (5331, 7), (5399, 6)],
         75, 1.00, 0.00, 0.20, 0.0, 2.0, 0.012, 1.8, 1.0, 0.13, 9.6, 0.0, 0.1),
    54: ("Food stores", "RET", ["Supermarkets"], 66, 8, [(5411, 18)],
         75, 0.70, -0.05, 0.30, 0.0, 3.0, 0.015, 1.0, 0.7, 0.13, 9.2, 0.0, 0.3),
    56: ("Apparel and accessory stores", "RET", ["Specialty Retail Stores"], 8, 1, [(5651, 6), (5621, 12)],
         77, 1.20, 0.25, 0.05, 0.0, 1.8, 0.010, 2.2, 1.5, 0.18, 8.3, 0.3, 0.0),
    57: ("Home furniture and equipment stores", "RET", ["Specialty Retail Stores"], 8, 1, [(5731, 12)],
         73, 1.40, 0.35, 0.05, 0.0, 2.4, 0.003, 1.5, 1.0, 0.12, 8.6, 0.3, -0.2),
    58: ("Eating and drinking places", "SVC", ["Limited-Service Restaurants"], 36, 4, [(5812, 40)],
         71, 0.90, 0.00, 0.30, 0.0, 1.0, 0.006, 0.6, 1.6, 0.17, 9.3, 0.0, 0.1),
    59: ("Miscellaneous retail", "RET", ["Health & Personal Care Stores"], 19, 2, [(5912, 8), (5990, 20)],
         73, 0.95, 0.05, 0.15, 0.0, 2.4, 0.010, 1.6, 1.0, 0.12, 9.2, 0.1, 0.1),
    60: ("Depository institutions", "FIN", ["Banks"], 46, 5, [(6021, 50), (6022, 50)],
         73, 1.00, -0.10, 0.15, None, 0.08, 0.025, None, 0.15, 0.03, 12.0, -0.1, 0.5),
    63: ("Insurance carriers", "FIN", ["Property & Casualty Insurance", "Life Insurance"], 36, 4,
         [(6331, 25), (6311, 15)],
         75, 0.85, -0.10, 0.05, None, 0.30, 0.020, None, 0.30, 0.04, 11.0, -0.1, 0.4),
    70: ("Hotels and other lodging places", "SVC", ["Hotels"], 35, 4, [(7011, 18)],
         73, 1.10, 0.10, 0.40, 0.0, 0.4, 0.005, 0.9, 0.7, 0.10, 9.0, 0.2, 0.2),
    73: ("Business services", "SVC", ["Internet Portals & Software"], 33, 4, [(7370, 25), (7372, 30)],
         75, 1.20, 0.45, 0.03, 0.10, 0.8, 0.001, 1.5, 3.0, 0.12, 9.0, 0.2, -0.7),
    99: ("Conglomerates", "DUR", ["Consumer Electronics"], 16, 2, [(9997, 4)],
         79, 1.00, -0.10, 0.20, 0.02, 0.8, 0.020, 1.3, 1.0, 0.14, 11.0, -0.2, 0.1),
}
SIC2S = list(IND)

# Firm-level correlation of the latent traits (assumed; chosen so that the pooled firm-year
# correlations land near Table 2): satisfaction, beta, idiosyncratic risk, book leverage, R&D,
# profitability, size, dividend yield, current ratio, market equity/assets.
TRAITS = ["cs", "beta", "idio", "blev", "rd", "roa", "ta", "dy", "cr", "m2a"]
R_FIRM = np.array([
    # cs    beta   idio   blev   rd     roa    ta     dy     cr     m2a
    [1.00, -0.10, -0.10, -0.55, 0.35, 0.15, -0.20, 0.70, 0.00, 0.35],
    [-0.10, 1.00, 0.35, 0.15, 0.00, -0.25, 0.05, -0.05, 0.15, 0.05],
    [-0.10, 0.35, 1.00, 0.15, 0.20, -0.35, -0.40, -0.05, 0.20, 0.05],
    [-0.55, 0.15, 0.15, 1.00, -0.25, -0.35, 0.30, -0.20, -0.25, -0.30],
    [0.35, 0.00, 0.20, -0.25, 1.00, -0.25, -0.10, -0.05, 0.10, 0.25],
    [0.15, -0.25, -0.35, -0.35, -0.25, 1.00, -0.20, 0.15, 0.00, 0.35],
    [-0.20, 0.05, -0.40, 0.30, -0.10, -0.20, 1.00, 0.15, -0.35, -0.10],
    [0.70, -0.05, -0.05, -0.20, -0.05, 0.15, 0.15, 1.00, -0.10, -0.20],
    [0.00, 0.15, 0.20, -0.25, 0.10, 0.00, -0.35, -0.10, 1.00, 0.10],
    [0.35, 0.05, 0.05, -0.30, 0.25, 0.35, -0.10, -0.20, 0.10, 1.00],
])

# Within-firm effects of satisfaction (assumed). Only the SIGNS follow H1-H2 and Table 3
# (p. 191); the magnitudes are a fraction K_EFFECT of the paper's GMM coefficients so that the
# raw correlations of the changes stay close to Table 2.
K_EFFECT = 0.75
BETA_SHIFT = 0.10    # moves the average estimated beta to about .91 (Table 2)
LNTA_SHIFT = -0.39   # moves average log total assets to about 9.65 (Table 2)
BLEV_SCALE, M2A_SCALE = 0.95, 1.3  # bring market leverage to about .28 (Table 2)
G_DOWNBETA = -3.76 * K_EFFECT   # effect of log CS on the beta of down-market days
G_UPBETA = -1.50 * K_EFFECT     # (smaller) effect on the beta of up-market days
G_LNIDIO = -3.42 * K_EFFECT / 1.8  # effect of log CS on log idiosyncratic volatility

# Market-wide daily volatility of the market excess return (% per day) and T-bill yield
# (% per year) by calendar year: rough historical orders of magnitude (assumed).
MKT_VOL = {1993: .55, 1994: .65, 1995: .50, 1996: .72, 1997: 1.10, 1998: 1.25, 1999: 1.05,
           2000: 1.40, 2001: 1.35, 2002: 1.60, 2003: 1.05, 2004: .70, 2005: .65, 2006: .63, 2007: .80}
RF_YEAR = {1993: 3.0, 1994: 4.3, 1995: 5.5, 1996: 5.0, 1997: 5.1, 1998: 4.8, 1999: 4.7, 2000: 5.9,
           2001: 3.4, 2002: 1.6, 2003: 1.0, 2004: 1.4, 2005: 3.2, 2006: 4.8, 2007: 4.6}
# Common shift in log idiosyncratic volatility (high around 1998-2002; assumed)
IDIO_YEAR = {1992: -.15, 1993: -.15, 1994: -.10, 1995: -.10, 1996: -.05, 1997: .05, 1998: .15,
             1999: .20, 2000: .35, 2001: .30, 2002: .20, 2003: .00, 2004: -.15, 2005: -.20,
             2006: -.20, 2007: -.10}
# Common drift in log ACSI scores (assumed, mild dip in the late 1990s)
CS_YEAR = {1992: .0, 1993: .0, 1994: .0, 1995: -.005, 1996: -.01, 1997: -.02, 1998: -.02,
           1999: -.015, 2000: -.01, 2001: -.005, 2002: .0, 2003: .005, 2004: .01, 2005: .01,
           2006: .012, 2007: .012}

LEGAL = ["INC", "CORP", "CO", "HOLDINGS INC", "GROUP INC", "& CO INC", "INDUSTRIES INC"]
ACSI_SUFFIX = ["", "", " Inc.", " Corporation", " Company", " Corp."]


# --------------------------------------------------------------------------- #
# 2. Helpers
# --------------------------------------------------------------------------- #
def qend(year: int, q: int) -> pd.Timestamp:
    return pd.Timestamp(year=year, month=3 * q, day=1) + pd.offsets.MonthEnd(0)


def acsi_window(year: int, sector: str) -> tuple[pd.Timestamp, pd.Timestamp]:
    """Four calendar quarters ending with the release quarter (our reading of p. 187)."""
    q = 4 if year == 1994 else SECTORS[sector][1]
    end = qend(year, q)
    start = (end - pd.offsets.QuarterEnd(4)) + pd.Timedelta(days=1)
    return start, end


def allocate(total: int, n: int, lo: int, hi: int, r: np.random.Generator) -> np.ndarray:
    base = np.full(n, total // n)
    base[: total % n] += 1
    for _ in range(40 * n):
        i, j = r.integers(0, n, 2)
        if i != j and base[i] > lo and base[j] < hi:
            base[i] -= 1
            base[j] += 1
    return r.permutation(base)


def ar_path(n: int, phi: float, sd: float, r: np.random.Generator) -> np.ndarray:
    """Stationary AR(1) with unconditional standard deviation ``sd``."""
    x = np.empty(n)
    x[0] = r.normal(0, sd)
    e = r.normal(0, sd * np.sqrt(1 - phi**2), n)
    for t in range(1, n):
        x[t] = phi * x[t - 1] + e[t]
    return x


def fiscal_quarters(fyr: int, first: pd.Timestamp, last: pd.Timestamp) -> pd.DataFrame:
    """Compustat-style fiscal-quarter calendar for a fiscal year ending in month ``fyr``."""
    months = pd.date_range(first, last, freq="MS")
    rows = []
    for m in months:
        if (m.month - fyr) % 3 != 0:
            continue
        k = ((m.month - fyr - 1) % 12) // 3 + 1
        fy_end_year = m.year if (k == 4 or fyr > m.month) else m.year + 1
        fyearq = fy_end_year if fyr >= 6 else fy_end_year - 1
        mm, yy = (12, m.year - 1) if m.month == 1 else (m.month - 1, m.year)
        rows.append({"datadate": m + pd.offsets.MonthEnd(0), "fyearq": fyearq, "fqtr": k,
                     "fyr": fyr, "datacqtr": f"{yy}Q{(mm - 1) // 3 + 1}",
                     "datafqtr": f"{fyearq}Q{k}"})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# 3. Daily factors
# --------------------------------------------------------------------------- #
def make_factors(days: pd.DatetimeIndex, r: np.random.Generator) -> pd.DataFrame:
    n = len(days)
    yr = days.year.values
    month_id = (days.year.values - 1993) * 12 + days.month.values - 1
    m_noise = np.exp(ar_path(month_id.max() + 1, 0.7, 0.20, r))[month_id]
    vol = np.array([MKT_VOL[y] for y in yr]) * m_noise
    bubble = ((yr >= 1999) & (yr <= 2002)).astype(float)
    z = ms.corr_normal(n, [[1, -.15, -.30, -.20], [-.15, 1, -.10, .05], [-.30, -.10, 1, -.15],
                           [-.20, .05, -.15, 1]], r)
    z = z * np.sqrt(4 / r.chisquare(6, size=(n, 1)))  # fat tails, unit variance (multivariate t, 6 df)
    mkt = 0.03 + vol * z[:, 0]
    smb = 0.00 + 0.45 * (1 + 0.6 * bubble) * z[:, 1]
    hml = 0.02 + 0.40 * (1 + 1.0 * bubble) * z[:, 2]
    umd = 0.03 + 0.60 * (1 + 0.8 * bubble) * z[:, 3]
    rf_month = np.array([RF_YEAR[y] for y in yr]) * np.exp(ar_path(month_id.max() + 1, 0.9, 0.05, r))[month_id]
    rf = rf_month / 252
    # implied-volatility style index (annualised %), mean-reverting, jumps when the market falls
    w = np.zeros(n)
    eps = r.normal(0, 0.035, n)
    for t in range(1, n):
        w[t] = 0.96 * w[t - 1] - 0.045 * z[t, 0] + eps[t]
    vix = 1.25 * np.sqrt(252) * vol * np.exp(w)
    return pd.DataFrame({"date": days, "mkt_rf": mkt, "smb": smb, "hml": hml, "rf": rf,
                         "umd": umd, "vol_index": vix})


# --------------------------------------------------------------------------- #
# 4. Build everything
# --------------------------------------------------------------------------- #
def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    days = ms.trading_days(CAL_START, CAL_END)
    fac = make_factors(days, r)
    day_year = days.year.values
    day_q = (days.month.values - 1) // 3 + 1

    # ---------------- firms of the ACSI universe ----------------
    firms = []
    for s2 in SIC2S:
        label, sec, inds, n_obs, n_f, sic4s = IND[s2][:6]
        yrs = allocate(n_obs, n_f, 3, len(ACSI_YEARS), r)
        for L in yrs:
            if L == len(ACSI_YEARS) or r.random() < 0.45:
                start = 1994
            else:
                start = int(r.integers(1995, 2006 - L + 2))
            firms.append({"sic2": s2, "sector": sec, "acsi_industry": str(r.choice(inds)),
                          "sic": int(sic4s[r.integers(0, len(sic4s))][0]),
                          "acsi_years": list(range(start, start + int(L))), "role": "sample"})
    # listed firms with only one or two ACSI years (dropped by the three-year rule, p. 188)
    w = np.array([IND[s][4] for s in SIC2S], float)
    for _ in range(14):
        s2 = SIC2S[r.choice(len(SIC2S), p=w / w.sum())]
        L = int(r.choice([1, 2]))
        start = int(r.choice([1994, 1995, 2005, 2006 - L + 1, int(r.integers(1996, 2005))]))
        start = min(start, 2006 - L + 1)
        firms.append({"sic2": s2, "sector": IND[s2][1], "acsi_industry": str(r.choice(IND[s2][2])),
                      "sic": int(IND[s2][5][0][0]), "acsi_years": list(range(start, start + L)),
                      "role": "short"})
    nf = len(firms)
    order = r.permutation(nf)  # name numbers are not informative about industry
    for k, f in enumerate(firms):
        f["num"] = int(order[k]) + 1
    gv = r.permutation(ms.gvkeys(nf))
    pn = ms.permnos(nf + 10, rng_=r)
    for k, f in enumerate(firms):
        f["gvkey"], f["permno"] = int(gv[k]), int(pn[k])
        f["fyr"] = int(r.choice([1, 1, 1, 12]) if f["sector"] == "RET" else
                       r.choice([12] * 17 + [6, 9, 3]))
    sample_idx = [k for k, f in enumerate(firms) if f["role"] == "sample"]

    # special cases (all assumed, to create realistic matching problems)
    pick = list(r.permutation(sample_idx))
    late = [k for k in pick if firms[k]["acsi_years"][0] >= 1997]
    pre_ipo = late[:4]
    for k in pre_ipo:   # ACSI measured the firm before it went public
        n_pre = int(r.integers(1, 4))
        first = firms[k]["acsi_years"][0]
        firms[k]["pre_years"] = list(range(max(1994, first - n_pre), first))
    autos = [k for k in pick if firms[k]["sic2"] == 37]
    brand_firms = autos[:3]
    adr = autos[3:5]
    rest = [k for k in pick if k not in pre_ipo + brand_firms + adr]
    renamed = rest[:5]
    dual = rest[5:8]
    movers = rest[8:20]
    crsp_sic_diff = rest[20:36]
    for f in firms:
        f.setdefault("pre_years", [])

    # listing spans (CRSP) for the ACSI universe
    for k, f in enumerate(firms):
        all_years = f["pre_years"] + f["acsi_years"]
        w_first = acsi_window(f["acsi_years"][0], f["sector"])[0]
        w_last = acsi_window(all_years[-1], f["sector"])[1]
        if k in pre_ipo:
            ipo = w_first - pd.offsets.BDay(int(r.integers(1, 10)))
        elif f["acsi_years"][0] >= 1998 and r.random() < 0.3:
            ipo = w_first - pd.offsets.BDay(int(r.integers(80, 400)))
        else:
            ipo = pd.Timestamp("1993-01-04")
        if all_years[-1] < 2006 and r.random() < 0.8:
            delist = w_last + pd.offsets.BDay(int(r.integers(20, 160)))
        else:
            delist = pd.Timestamp(CAL_END)
        f["ipo"], f["delist"] = max(ipo, pd.Timestamp("1993-01-04")), min(delist, pd.Timestamp(CAL_END))

    # ---------------- latent firm traits ----------------
    Z = ms.corr_normal(nf, R_FIRM, r)
    zt = {t: Z[:, j] for j, t in enumerate(TRAITS)}
    yrs_all = list(range(1992, 2008))
    ny = len(yrs_all)
    ind_beta_shock = {s: ar_path(ny, 0.3, 0.18, r) for s in SIC2S}
    ind_idio_shock = {s: ar_path(ny, 0.3, 0.12, r) for s in SIC2S}
    for s in SIC2S:  # bubble years: old-economy betas fall, tech betas rise (assumed)
        for j, y in enumerate(yrs_all):
            if y in (1999, 2000):
                if s in (20, 21, 29, 49, 54, 60, 63):
                    ind_beta_shock[s][j] -= 0.15
                if s in (35, 36, 48, 73):
                    ind_beta_shock[s][j] += 0.25

    comp_rows, daily_parts, names_rows, link_rows, company_rows = [], [], [], [], []
    q_first, q_last = pd.Timestamp("1993-01-01"), pd.Timestamp("2006-12-31")

    for k, f in enumerate(firms):
        p = IND[f["sic2"]]
        (cs0, beta0, lnidio0, blev0, rd0, turn0, dy0, cr0, m2a0, roa0, lnta0, smb0, hml0) = p[6:19]
        # satisfaction (log score): firm mean + common drift + persistent AR(1) deviation
        mu_cs = np.log(cs0) + 0.04 * zt["cs"][k]
        x_cs = ar_path(ny, 0.85, 0.064, r)
        f["cs_true"] = {y: mu_cs + CS_YEAR[y] + x_cs[j] for j, y in enumerate(yrs_all)}
        f["cs_dev"] = {y: x_cs[j] for j, y in enumerate(yrs_all)}

        # fundamentals (fiscal quarters)
        fq = fiscal_quarters(f["fyr"], q_first, q_last)
        list_first = f["ipo"] - pd.offsets.QuarterEnd(1)
        fq = fq[(fq.datadate >= list_first) & (fq.datadate <= f["delist"] + pd.offsets.QuarterEnd(1))]
        fq = fq.reset_index(drop=True)
        nq = len(fq)
        t = np.arange(nq) / 4
        g = r.normal(0.06, 0.04)
        lnta = lnta0 + LNTA_SHIFT + 1.15 * zt["ta"][k] + g * t + ar_path(nq, 0.9, 0.04, r)
        at = np.exp(lnta)
        blev_i = float(np.clip(BLEV_SCALE * blev0 * np.exp(0.3 * zt["blev"][k]), 0.0, 0.7))
        bl = np.clip(blev_i + ar_path(nq, 0.9, 0.015, r), 0, 0.85)
        roa_i = roa0 + 0.012 + 0.06 * zt["roa"][k]
        roa = roa_i + ar_path(nq, 0.6, 0.025, r)
        seas = np.ones(nq)
        if f["sector"] == "RET":
            seas = np.where(fq.fqtr.values == 4, 1.3, 0.9)
        sale = (turn0 * np.exp(0.25 * r.normal()) / 4) * at * seas * np.exp(r.normal(0, 0.03, nq))
        oibdp = roa / 4 * at * seas
        if rd0 is None:
            xrd = np.full(nq, np.nan)
        elif rd0 == 0:
            xrd = np.zeros(nq) if r.random() < 0.85 else np.full(nq, np.nan)
        else:
            rd_i = rd0 * np.exp(1.1 * zt["rd"][k] - 0.6)
            xrd = rd_i / 4 * at * np.exp(ar_path(nq, 0.8, 0.10, r)) if r.random() < 0.92 else np.full(nq, np.nan)
        if cr0 is None:
            act = lct = np.full(nq, np.nan)
        else:
            cl = r.uniform(0.12, 0.30)
            lct = cl * at * np.exp(r.normal(0, 0.03, nq))
            act = lct * cr0 * np.exp(0.42 * zt["cr"][k] - 0.07 + ar_path(nq, 0.7, 0.06, r))
        dy_i = 0.0 if (dy0 <= 0.01 and zt["dy"][k] < -0.4) else 1.35 * dy0 * np.exp(0.6 * zt["dy"][k] - 0.18)
        m2a_i = M2A_SCALE * m2a0 * np.exp(0.30 * zt["m2a"][k] - 0.05)

        # parameter year of each trading day: the ACSI-year window that contains it
        qs = SECTORS[f["sector"]][1]
        py = np.where(day_q <= qs, day_year, day_year + 1)
        py = np.clip(py, 1992, 2007)
        # yearly deviations of leverage and profitability (for the within-firm risk effects)
        fq_py = np.where(((fq.datadate.dt.month.values - 1) // 3 + 1) <= qs, fq.datadate.dt.year.values,
                         fq.datadate.dt.year.values + 1)
        bl_dev = {y: float(np.mean(bl[fq_py == y]) - blev_i) if np.any(fq_py == y) else 0.0 for y in yrs_all}
        roa_dev = {y: float(np.mean(roa[fq_py == y]) - roa_i) if np.any(fq_py == y) else 0.0 for y in yrs_all}

        b_i = beta0 + BETA_SHIFT + 0.12 * zt["beta"][k]
        lam_i = np.log(1.8) - 0.17 + lnidio0 + 0.36 * zt["idio"][k]
        tau = r.normal(0, 0.24, ny)
        asym = r.normal(0, 0.20, ny)
        eta = ar_path(ny, 0.2, 0.30, r)
        bplus, bminus, sig = {}, {}, {}
        for j, y in enumerate(yrs_all):
            base = b_i + ind_beta_shock[f["sic2"]][j] + tau[j] + 0.8 * bl_dev[y]
            bplus[y] = base - asym[j] + G_UPBETA * f["cs_dev"][y]
            bminus[y] = base + asym[j] + G_DOWNBETA * f["cs_dev"][y]
            sig[y] = np.exp(lam_i + IDIO_YEAR[y] + ind_idio_shock[f["sic2"]][j] + eta[j]
                            + G_LNIDIO * f["cs_dev"][y] + 2.0 * bl_dev[y] - 1.5 * roa_dev[y])
        s_i, h_i, u_i = smb0 + r.normal(0, 0.25), hml0 + r.normal(0, 0.30), r.normal(0, 0.10)
        alpha = r.normal(0, 0.01)
        live = (days >= f["ipo"]) & (days <= f["delist"])
        idx = np.where(live)[0]
        pyl = py[idx]
        m = fac.mkt_rf.values[idx]
        e = r.standard_t(5, len(idx)) / np.sqrt(5 / 3) * np.array([sig[y] for y in pyl])
        bp = np.array([bplus[y] for y in pyl])
        bm = np.array([bminus[y] for y in pyl])
        ex = (alpha + bp * np.maximum(m, 0) + bm * np.minimum(m, 0) + s_i * fac.smb.values[idx]
              + h_i * fac.hml.values[idx] + u_i * fac.umd.values[idx] + e)
        ret = np.maximum((ex + fac.rf.values[idx]) / 100, -0.9)
        # price path (total return minus dividend yield), shares and market value
        p0 = r.uniform(15, 60)
        price = p0 * np.cumprod(1 + ret - dy_i / 252)
        sh_q = np.exp(np.cumsum(r.normal(0.002, 0.012, nq)))
        # price at each datadate: last trading day on or before it
        pos = np.searchsorted(days[idx].values, fq.datadate.values, side="right") - 1
        prcc = np.where(pos >= 0, price[np.clip(pos, 0, None)], np.nan)
        mve0 = m2a_i * at[0]
        shares0 = mve0 / prcc[0] if np.isfinite(prcc[0]) else mve0 / p0
        csho = shares0 * sh_q
        # dividends: per-share amount fixed at the start of each fiscal year, paid quarterly
        dps = np.zeros(nq)
        for fy in fq.fyearq.unique():
            sel = (fq.fyearq == fy).values
            first = np.where(sel)[0][0]
            dps[sel] = dy_i * prcc[first] / 4 if np.isfinite(prcc[first]) else 0.0
        dv_q = dps * csho
        dvy = pd.Series(dv_q).groupby(fq.fyearq.values).cumsum().values
        comp = fq.assign(gvkey=f["gvkey"], indfmt="INDL", saleq=sale, xrdq=xrd, oibdpq=oibdp, atq=at,
                         actq=act, lctq=lct, dlttq=bl * at, cshoq=csho, prccq=prcc, dvy=dvy)
        comp_rows.append(comp)
        if f["sic2"] in (60, 63):  # financial-services format duplicates (filter on indfmt)
            fs = comp.copy()
            fs["indfmt"] = "FS"
            fs["saleq"] = fs["saleq"] * np.exp(r.normal(0.02, 0.01, len(fs)))
            comp_rows.append(fs)

        # daily output: from one quarter before the first ACSI window to the last window
        all_years = f["pre_years"] + f["acsi_years"]
        out_start = acsi_window(all_years[0], f["sector"])[0] - pd.offsets.QuarterBegin(1, startingMonth=1)
        out_end = acsi_window(all_years[-1], f["sector"])[1]
        keep = (days[idx] >= out_start) & (days[idx] <= out_end)
        d = pd.DataFrame({"permno": f["permno"], "date": days[idx][keep], "ret": ret[keep]})
        daily_parts.append(d)
        if k in dual:  # a second share class that trades alongside (linkprim 'J')
            f["permno2"] = int(pn[nf + dual.index(k)])
            d2 = d.copy()
            d2["permno"] = f["permno2"]
            d2["ret"] = d2["ret"] + r.normal(0, 0.004, len(d2))
            daily_parts.append(d2)

        # identifiers and names
        f["conm"] = f"FIRM {f['num']:04d} {LEGAL[r.integers(0, len(LEGAL))]}"
        fic = "USA"
        if k in adr:
            fic = ["JPN", "DEU"][adr.index(k)]
            f["conm"] = f"FIRM {f['num']:04d} " + ["KK", "AG"][adr.index(k)]
        company_rows.append({"gvkey": f["gvkey"], "conm": f["conm"], "sic": f["sic"], "fic": fic})
        lk = "LC" if r.random() < 0.6 else "LU"
        link_rows.append({"gvkey": f["gvkey"], "lpermno": f["permno"], "linktype": lk, "linkprim": "P",
                          "linkdt": f["ipo"], "linkenddt": f["delist"] if f["delist"] < pd.Timestamp(CAL_END) else pd.NaT})
        if f["ipo"] > pd.Timestamp("1993-06-30"):
            link_rows.append({"gvkey": f["gvkey"], "lpermno": np.nan, "linktype": "NR", "linkprim": "C",
                              "linkdt": pd.Timestamp("1990-01-01"), "linkenddt": f["ipo"] - pd.Timedelta(days=1)})
        if "permno2" in f:
            link_rows.append({"gvkey": f["gvkey"], "lpermno": f["permno2"], "linktype": "LU", "linkprim": "J",
                              "linkdt": f["ipo"], "linkenddt": pd.NaT})
        siccd = f["sic"]
        if k in crsp_sic_diff:
            alt = [c for c, _ in IND[f["sic2"]][5] if c != f["sic"]]
            siccd = int(alt[0]) if alt else int(f["sic2"] * 100 + 99 if f["sic2"] >= 10 else 199)
        exch = int(r.choice([1, 1, 1, 3, 2])) if k not in movers else 3
        shrcd = 31 if k in adr else int(r.choice([11, 11, 11, 10]))
        if k in movers:
            mid = f["ipo"] + (f["delist"] - f["ipo"]) * r.uniform(0.25, 0.75)
            mid = pd.Timestamp(mid.date())
            names_rows.append({"permno": f["permno"], "namedt": f["ipo"], "nameenddt": mid - pd.Timedelta(days=1),
                               "comnam": f["conm"], "shrcls": "", "exchcd": 3, "shrcd": shrcd, "siccd": siccd})
            names_rows.append({"permno": f["permno"], "namedt": mid, "nameenddt": f["delist"],
                               "comnam": f["conm"], "shrcls": "", "exchcd": 1, "shrcd": shrcd, "siccd": siccd})
        else:
            names_rows.append({"permno": f["permno"], "namedt": f["ipo"], "nameenddt": f["delist"],
                               "comnam": f["conm"], "shrcls": "A" if "permno2" in f else "",
                               "exchcd": exch, "shrcd": shrcd, "siccd": siccd})
        if "permno2" in f:
            names_rows.append({"permno": f["permno2"], "namedt": f["ipo"], "nameenddt": f["delist"],
                               "comnam": f["conm"], "shrcls": "B", "exchcd": exch, "shrcd": shrcd,
                               "siccd": siccd})

    # ---------------- other Compustat firms in the same SIC4 industries (for the HHI) ----------------
    sic4_list = []
    for s2 in SIC2S:
        for sic4, n_peer in IND[s2][5]:
            sic4_list.append((s2, sic4, n_peer))
    n_peers = sum(n for _, _, n in sic4_list)
    peer_gv = ms.gvkeys(n_peers, start=900001 + nf + 50)
    pk = 0
    for s2, sic4, n_peer in sic4_list:
        p = IND[s2]
        for _ in range(n_peer):
            gvk = int(peer_gv[pk])
            pk += 1
            fyr = int(r.choice([1, 1, 12]) if p[1] == "RET" else r.choice([12] * 8 + [6, 9, 3]))
            start = pd.Timestamp("1993-01-01") if r.random() < 0.55 else \
                pd.Timestamp("1993-01-01") + pd.Timedelta(days=int(r.integers(0, 4000)))
            end = pd.Timestamp("2006-12-31") if r.random() < 0.6 else \
                start + pd.Timedelta(days=int(r.integers(700, 5000)))
            fq = fiscal_quarters(fyr, start, min(end, pd.Timestamp("2006-12-31")))
            nq = len(fq)
            if nq == 0:
                continue
            at = np.exp(p[16] + LNTA_SHIFT - 1.0 + r.normal(0, 1.3) + 0.05 * np.arange(nq) / 4 + ar_path(nq, 0.9, 0.05, r))
            seas = np.where(fq.fqtr.values == 4, 1.3, 0.9) if p[1] == "RET" else np.ones(nq)
            sale = p[11] * np.exp(0.3 * r.normal()) / 4 * at * seas * np.exp(r.normal(0, 0.04, nq))
            roa = p[15] - 0.03 + r.normal(0, 0.05) + ar_path(nq, 0.6, 0.04, r)
            xrd = (np.full(nq, np.nan) if p[10] is None else
                   (p[10] * np.exp(r.normal(0, 0.8)) / 4 * at if p[10] > 0 else
                    (np.zeros(nq) if r.random() < 0.7 else np.full(nq, np.nan))))
            if p[13] is None:
                act = lct = np.full(nq, np.nan)
            else:
                lct = r.uniform(0.12, 0.35) * at
                act = lct * p[13] * np.exp(r.normal(0, 0.35))
            price = np.exp(np.log(r.uniform(3, 40)) + np.cumsum(r.normal(0.015, 0.16, nq)))
            csho = p[14] * np.exp(r.normal(0, 0.5)) * at[0] / price[0] * np.exp(np.cumsum(r.normal(0.004, 0.02, nq)))
            dvy_q = p[12] * np.exp(r.normal(0, 0.5)) * price * csho / 4 * (r.random() < 0.6)
            dvy = pd.Series(dvy_q).groupby(fq.fyearq.values).cumsum().values
            comp_rows.append(fq.assign(gvkey=gvk, indfmt="INDL", saleq=sale, xrdq=xrd, oibdpq=roa / 4 * at * seas,
                                       atq=at, actq=act, lctq=lct,
                                       dlttq=np.clip(p[9] * np.exp(r.normal(0, 0.5)), 0, 0.8) * at,
                                       cshoq=csho, prccq=price, dvy=dvy))
            company_rows.append({"gvkey": gvk, "conm": f"FIRM {2000 + pk:04d} {LEGAL[r.integers(0, len(LEGAL))]}",
                                 "sic": sic4, "fic": "USA"})

    comp = pd.concat(comp_rows, ignore_index=True)
    # sporadic missing items (rates assumed so that the N's in Table 2 are roughly reproduced)
    for col, rate in [("dlttq", 0.005), ("oibdpq", 0.012), ("atq", 0.006), ("dvy", 0.008),
                      ("actq", 0.012), ("xrdq", 0.005), ("prccq", 0.003)]:
        comp.loc[r.random(len(comp)) < rate, col] = np.nan
    comp["lctq"] = np.where(comp["actq"].isna() & (r.random(len(comp)) < 0.7), np.nan, comp["lctq"])
    comp = comp[["gvkey", "datadate", "fyearq", "fqtr", "fyr", "datacqtr", "datafqtr", "indfmt", "saleq",
                 "xrdq", "oibdpq", "atq", "actq", "lctq", "dlttq", "cshoq", "prccq", "dvy"]]
    comp = comp.sort_values(["gvkey", "datadate", "indfmt"]).reset_index(drop=True)
    comp["datadate"] = comp["datadate"].dt.strftime("%Y-%m-%d")

    # ---------------- ACSI score table (wide, as published) ----------------
    acsi_rows = []

    def score(f_, y, extra=0.0):
        return int(np.clip(np.round(np.exp(f_["cs_true"][y] + extra + r.normal(0, 0.013))), 45, 92))

    for k, f in enumerate(firms):
        ys = f["pre_years"] + f["acsi_years"]
        base = f"Firm {f['num']:04d}"
        sec_name = SECTORS[f["sector"]][0]
        if k in brand_firms:
            nb = int(r.integers(2, 4))
            for b in range(nb):
                dev = r.normal(0, 0.03)
                vals = {y: score(f, y, dev) for y in ys}
                acsi_rows.append({"sector": sec_name, "industry": f["acsi_industry"],
                                  "company": f"Brand {100 + 10 * brand_firms.index(k) + b:03d}",
                                  "parent_company": base, **{f"y{y}": vals[y] for y in ys}})
            continue
        vals = {y: score(f, y) for y in ys}
        if k in renamed and len(ys) >= 4:
            cut = ys[int(r.integers(1, len(ys) - 1))]
            old = {y: v for y, v in vals.items() if y < cut}
            new = {y: v for y, v in vals.items() if y >= cut}
            acsi_rows.append({"sector": sec_name, "industry": f["acsi_industry"], "company": base + " Company",
                              "parent_company": "", **{f"y{y}": v for y, v in old.items()}})
            acsi_rows.append({"sector": sec_name, "industry": f["acsi_industry"], "company": base + " Holdings",
                              "parent_company": "", **{f"y{y}": v for y, v in new.items()}})
            continue
        row = {"sector": sec_name, "industry": f["acsi_industry"],
               "company": ("The " if r.random() < 0.05 else "") + base + str(r.choice(ACSI_SUFFIX)),
               "parent_company": "", **{f"y{y}": v for y, v in vals.items()}}
        if ys[0] > 1994 and r.random() < 0.3:
            row[f"y{ys[0] - 1}"] = "NM"
        if ys[-1] < 2006 and r.random() < 0.3:
            row[f"y{ys[-1] + 1}"] = "NM"
        acsi_rows.append(row)

    # entities without a US listing (private, mutual, cooperative, foreign): no gvkey, no permno
    kinds = [(54, ""), (54, ""), (53, ""), (63, " Mutual"), (63, " Mutual"), (63, " Mutual"),
             (49, " Cooperative"), (49, " Cooperative"), (20, " Cooperative"), (37, " AG"), (37, " SA"),
             (37, " KK"), (45, ""), (48, ""), (58, ""), (70, "")]
    for j, (s2, suf) in enumerate(kinds):
        L = int(r.integers(3, 14))
        start = int(r.integers(1994, 2006 - L + 2))
        mu = np.log(IND[s2][6]) + r.normal(0, 0.04)
        xs = ar_path(L, 0.85, 0.05, r)
        vals = {start + t: int(np.round(np.exp(mu + xs[t] + r.normal(0, 0.013)))) for t in range(L)}
        acsi_rows.append({"sector": SECTORS[IND[s2][1]][0], "industry": IND[s2][2][0],
                          "company": f"Firm {701 + j:04d}{suf}", "parent_company": "",
                          **{f"y{y}": v for y, v in vals.items()}})
    # "All Others" aggregates, one per ACSI industry
    industries = []
    for s2 in SIC2S:
        for ind in IND[s2][2]:
            if (IND[s2][1], ind) not in industries:
                industries.append((IND[s2][1], ind))
    covered = {}
    for row in acsi_rows:  # years in which the industry has at least one published entity
        yy = [int(c[1:]) for c, v in row.items() if c.startswith("y") and v != "NM"]
        covered.setdefault(row["industry"], set()).update(yy)
    for sec, ind in industries:
        s2 = next(s for s in SIC2S if ind in IND[s][2])
        mu = np.log(IND[s2][6]) - 0.02
        xs = ar_path(len(ACSI_YEARS), 0.8, 0.015, r)
        acsi_rows.append({"sector": SECTORS[sec][0], "industry": ind, "company": "All Others",
                          "parent_company": "",
                          **{f"y{y}": int(np.round(np.exp(mu + CS_YEAR[y] + xs[t])))
                             for t, y in enumerate(ACSI_YEARS) if y in covered.get(ind, set())}})
    acsi = pd.DataFrame(acsi_rows)
    ycols = [f"y{y}" for y in ACSI_YEARS]
    for c in ycols:
        if c not in acsi:
            acsi[c] = np.nan
    acsi = acsi[["sector", "industry", "company", "parent_company"] + ycols]
    for c in ycols:
        acsi[c] = acsi[c].map(lambda v: "" if (v is None or (isinstance(v, float) and np.isnan(v))) else str(v))
    v05 = pd.to_numeric(acsi["y2005"], errors="coerce")
    v06 = pd.to_numeric(acsi["y2006"], errors="coerce")
    acsi["prev_year_pct_change"] = (100 * (v06 - v05) / v05).round(1)
    acsi["parent_company"] = acsi["parent_company"].replace("", np.nan)
    acsi["_o"] = (acsi["company"] == "All Others").astype(int)
    acsi = acsi.sort_values(["sector", "industry", "_o", "company"]).drop(columns="_o").reset_index(drop=True)
    for c in ycols:
        acsi[c] = acsi[c].replace("", np.nan)

    # release schedule: 1994 baseline in Q4 for everyone, then the sector's own quarter
    sched = []
    for code, (sec_name, q) in SECTORS.items():
        for y in ACSI_YEARS:
            qq = 4 if y == 1994 else q
            month = 3 * qq - 1
            day = 18 if y == 1994 else int(r.integers(8, 27))
            sched.append({"sector": sec_name, "acsi_year": y,
                          "release_date": pd.Timestamp(year=y, month=month, day=day).strftime("%Y-%m-%d")})
    sched = pd.DataFrame(sched)

    # ---------------- CRSP and links ----------------
    daily = pd.concat(daily_parts, ignore_index=True)
    miss = r.random(len(daily)) < 0.0004
    daily.loc[miss, "ret"] = np.nan
    daily = daily.sort_values(["permno", "date"]).reset_index(drop=True)
    daily["date"] = daily["date"].dt.strftime("%Y-%m-%d")

    names = pd.DataFrame(names_rows)
    names["shrcls"] = names["shrcls"].replace("", np.nan)
    for c in ["namedt", "nameenddt"]:
        names[c] = pd.to_datetime(names[c]).dt.strftime("%Y-%m-%d")
    names = names.sort_values(["permno", "namedt"]).reset_index(drop=True)

    link = pd.DataFrame(link_rows)
    link["lpermno"] = link["lpermno"].astype("Int64")
    for c in ["linkdt", "linkenddt"]:
        link[c] = pd.to_datetime(link[c]).dt.strftime("%Y-%m-%d")
    link = link.sort_values(["gvkey", "linkdt", "linkprim"]).reset_index(drop=True)

    company = pd.DataFrame(company_rows).sort_values("gvkey").reset_index(drop=True)

    ff = fac[["date", "mkt_rf", "smb", "hml", "rf", "umd"]].copy()
    ff["date"] = ff["date"].dt.strftime("%Y-%m-%d")
    vix = fac[["date", "vol_index"]].copy()
    vix["date"] = vix["date"].dt.strftime("%Y-%m-%d")

    return {
        "acsi_scores_wide.csv": acsi,
        "acsi_release_schedule.csv": sched,
        "crsp_daily.csv": daily,
        "crsp_stocknames.csv": names,
        "ccm_link.csv": link,
        "compustat_company.csv": company,
        "compustat_quarterly.csv": comp,
        "ff_factors_daily.csv": ff,
        "vol_index_daily.csv": vix,
    }


# --------------------------------------------------------------------------- #
# 5. Codebook (every column of every file)
# --------------------------------------------------------------------------- #
YEAR_COLS = {f"y{y}": {"desc": f"Published score for {y} ({'baseline, released Q4 1994' if y == 1994 else 'released in the sector quarter, see acsi_release_schedule.csv'}); 'NM' = listed but not measured; blank = not covered",
                       "values": "integer 0-100 stored as text, or NM"} for y in ACSI_YEARS}

CODEBOOK = {
    "acsi_scores_wide.csv": {
        "description": "One row per published entity in an ACSI-style score table (company, brand or 'All Others'), one column per year, as on the index's website.",
        "mimics": "American Customer Satisfaction Index company scores (wide web table)",
        "unit": "published entity",
        "key": ["sector", "industry", "company"],
        "columns": {
            "sector": "ACSI-style economic sector (determines the release quarter)",
            "industry": "ACSI-style industry (not the same as the SIC code)",
            "company": "Name as published; differs from Compustat/CRSP spelling (legal suffixes, 'The', renames)",
            "parent_company": "For brand-level rows only: the parent firm's published name (blank otherwise)",
            **YEAR_COLS,
            "prev_year_pct_change": ("Published % change 2005 to 2006 (derived column on the web table)", "percent"),
        },
    },
    "acsi_release_schedule.csv": {
        "description": "Release date of each sector's scores in each ACSI year.",
        "mimics": "ACSI release calendar (sector-specific release quarters)",
        "unit": "sector-year",
        "key": ["sector", "acsi_year"],
        "columns": {
            "sector": "ACSI-style economic sector",
            "acsi_year": "Year label of the scores (column yYYYY in acsi_scores_wide.csv)",
            "release_date": "Date the sector's scores were published",
        },
    },
    "crsp_daily.csv": {
        "description": "Daily holding-period returns for the securities of ACSI firms, extracted only around the firms' ACSI windows to keep the file small.",
        "mimics": "CRSP daily stock file (dsf), permno/date/ret",
        "unit": "security-trading day",
        "key": ["permno", "date"],
        "columns": {
            "permno": "Synthetic CRSP-style permanent security number",
            "date": "Trading date (weekdays; holidays are not removed)",
            "ret": ("Holding-period return including dividends; missing on a few days", "decimal (0.01 = 1%)"),
        },
    },
    "crsp_stocknames.csv": {
        "description": "Name/exchange history of each security; one row per period with constant attributes.",
        "mimics": "CRSP stocknames / msenames",
        "unit": "security-name period",
        "key": ["permno", "namedt"],
        "columns": {
            "permno": "Synthetic CRSP-style permanent security number",
            "namedt": "First date the row is valid",
            "nameenddt": "Last date the row is valid",
            "comnam": "Company name on CRSP",
            "shrcls": "Share class (A/B) for firms with two listed classes; blank otherwise",
            "exchcd": {"desc": "Exchange code", "values": "1 = NYSE, 2 = AMEX, 3 = NASDAQ"},
            "shrcd": {"desc": "Share code", "values": "10/11 = ordinary common shares, 31 = ADR"},
            "siccd": "SIC code according to CRSP (can differ from Compustat's)",
        },
    },
    "ccm_link.csv": {
        "description": "Links between Compustat gvkeys and CRSP permnos with validity dates.",
        "mimics": "CRSP/Compustat Merged link history (ccmxpf_linktable)",
        "unit": "link period",
        "key": ["gvkey", "linkdt", "linkprim"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "lpermno": "Linked CRSP permno (blank for 'NR' rows)",
            "linktype": {"desc": "Link type", "values": "LC/LU = usable links, NR = no CRSP security in that period"},
            "linkprim": {"desc": "Primary-link flag", "values": "P = primary (identified by Compustat), C = primary (assigned by CRSP), J = joiner or secondary share class"},
            "linkdt": "First date of the link",
            "linkenddt": "Last date of the link (blank = still active at the end of the data)",
        },
    },
    "compustat_company.csv": {
        "description": "Header information for every Compustat firm in the extract (ACSI firms and other firms in the same SIC4 industries).",
        "mimics": "Compustat company file (header SIC)",
        "unit": "firm",
        "key": ["gvkey"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "conm": "Company name (Compustat spelling, upper case)",
            "sic": "Four-digit SIC code stored as a number (leading zeros are lost, e.g. 100 = 0100)",
            "fic": "Country of incorporation (ISO-3)",
        },
    },
    "compustat_quarterly.csv": {
        "description": "Fiscal-quarter accounting items for ACSI firms and all other firms in their SIC4 industries; legacy DATA item numbers used in the paper's Appendix are given in brackets.",
        "mimics": "Compustat Fundamentals Quarterly (fundq)",
        "unit": "firm-fiscal quarter (x format)",
        "key": ["gvkey", "datadate", "indfmt"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "datadate": "Fiscal quarter-end date",
            "fyearq": "Fiscal year (Compustat convention: fiscal years ending Jan-May belong to the previous year)",
            "fqtr": {"desc": "Fiscal quarter", "values": "1-4"},
            "fyr": {"desc": "Fiscal year-end month", "values": "1-12"},
            "datacqtr": "Calendar quarter the fiscal quarter is assigned to (synthetic rule: the quarter holding most of its months)",
            "datafqtr": "Fiscal year and quarter label",
            "indfmt": {"desc": "Industry format of the record", "values": "INDL = industrial, FS = financial services duplicate"},
            "saleq": ("Sales/turnover, quarterly [DATA2]", "USD millions"),
            "xrdq": ("R&D expense, quarterly [DATA4]; missing when not reported", "USD millions"),
            "oibdpq": ("Operating income before depreciation, quarterly [DATA21]", "USD millions"),
            "atq": ("Total assets [DATA44]", "USD millions"),
            "actq": ("Current assets [DATA40]; missing for banks and insurers", "USD millions"),
            "lctq": ("Current liabilities [DATA49]; missing for banks and insurers", "USD millions"),
            "dlttq": ("Long-term debt [DATA51]", "USD millions"),
            "cshoq": ("Common shares outstanding [DATA61]", "millions of shares"),
            "prccq": ("Closing share price at quarter end [DATA14]", "USD"),
            "dvy": ("Cash dividends, YEAR-TO-DATE within the fiscal year [DATA89]", "USD millions"),
        },
    },
    "ff_factors_daily.csv": {
        "description": "Daily factor returns and risk-free rate in the layout of the Fama-French data library.",
        "mimics": "Kenneth French data library: daily 3 factors + momentum",
        "unit": "trading day",
        "key": ["date"],
        "columns": {
            "date": "Trading date",
            "mkt_rf": ("Value-weighted market return minus the risk-free rate", "percent"),
            "smb": ("Small-minus-big size factor", "percent"),
            "hml": ("High-minus-low book-to-market factor", "percent"),
            "rf": ("Daily risk-free rate (one-month T-bill)", "percent"),
            "umd": ("Momentum factor (up minus down)", "percent"),
        },
    },
    "vol_index_daily.csv": {
        "description": "Daily close of an implied-volatility index, for the aggregate-volatility robustness check.",
        "mimics": "Option-implied volatility index on the US market (VIX-style)",
        "unit": "trading day",
        "key": ["date"],
        "columns": {
            "date": "Trading date",
            "vol_index": ("Index level (annualised implied volatility)", "percentage points"),
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    files = build(r)
    decimals = {"crsp_daily.csv": {"ret": 5}, "ff_factors_daily.csv": 4, "vol_index_daily.csv": 2,
                "compustat_quarterly.csv": 3}
    for name, df in files.items():
        ms.save_csv(df, DATA_DIR, name, decimals=decimals.get(name, 3))
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
