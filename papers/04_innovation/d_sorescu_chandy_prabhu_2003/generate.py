"""
Synthetic raw data for:
    Sorescu, A. B., Chandy, R. K., & Prabhu, J. C. (2003), "Sources and Financial Consequences of
    Radical Innovation: Insights from Pharmaceuticals," Journal of Marketing, 67(4), 82-102.

What the methodology section describes (paraphrased; printed page numbers of the article). The
authors pooled 14 databases (p. 89, Table 4); each raw source becomes one CSV here:
    - census of FDA new-drug approvals 1991-2000 with the two FDA codes that classify
      innovations (review priority, chemical type) (NDA Pipeline; pp. 87-88, Table 2)
                                                        -> data/nda_pipeline_approvals.csv
    - who owns each FDA sponsor (public firm, division, private firm, joint venture, firm
      acquired before 2000) (p. 89, Table 3)            -> data/fda_sponsor_link.csv
    - original inventor of each drug (Pharmaprojects, "The Pink Sheet", trade press; p. 92)
                                                        -> data/originator_records.csv
    - firm identifiers, headquarters country, listing (p. 89)
                                                        -> data/firm_header.csv
    - sales, assets, return on assets, employees, R&D, debt, shares, price, rating, beta
      (Compustat, Datastream, Standard & Poor's; p. 90, Table 4, Appendix B)
                                                        -> data/firm_financials_annual.csv
    - sales-force size, sales calls, detailing dollars (Verispan / Scott-Levin; p. 91)
                                                        -> data/salesforce_annual.csv
    - direct-to-consumer advertising, 16 firms (Schonfeld & Associates; p. 97)
                                                        -> data/dtc_advertising_annual.csv
    - patents with forward citations (U.S. Patent and Trademark Office; p. 91)
                                                        -> data/uspto_patents.csv
    - every marketed product by therapeutic category since 1970 (NDC directory; p. 92)
                                                        -> data/ndc_products.csv
    - daily prices, dividends and shares outstanding (CRSP for U.S. firms, Datastream for the
      others; Appendix A, p. 99)                        -> data/daily_stock_prices.csv
    - equally weighted market and pharmaceutical index returns (Appendix A, p. 99)
                                                        -> data/market_index_daily.csv
    - daily exchange rates (Datastream; p. 99)          -> data/fx_daily.csv
    - firm announcements used to screen out confounded events (pp. 88-89)
                                                        -> data/corporate_events.csv
    - risk-free rates, tax rates and equity risk premium for the cost of capital (Appendix B,
      p. 100)                                           -> data/rates_annual.csv
    - credit spreads by rating class (Lehman Brothers-style fixed-income data; Appendix B)
                                                        -> data/credit_spreads_annual.csv

Daily stock data are delivered only for trading days -250 to +10 around each breakthrough
approval of a sample firm (the NPV needs days -1 to +2; the rest allows a market-model
robustness check and a leakage check). Everything else is delivered in full.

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

TITLE = "Sorescu, Chandy & Prabhu (2003), Sources and Financial Consequences of Radical Innovation"
SEED = 20270404  # any fixed integer; keeps the data identical on every run
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants taken from the paper (printed page numbers)
# --------------------------------------------------------------------------- #
CENSUS_START, CENSUS_END = 1991, 2000      # p. 83 and p. 88: census of innovations 1991-2000
N_FIRMS = 66                               # p. 89: 66 publicly traded firms
N_BT_SAMPLE = 255                          # p. 88: breakthroughs with accounting data
N_NEW_PRODUCTS = 3891                      # p. 89: all new products of the 66 firms, 1991-2000
N_DOM_MISSING = 29                         # p. 88, Table 3: 255 -> 226 complete on dominance
N_STOCK_MISSING = 14                       # p. 88: 226 -> 212 complete on stock-market data
N_CONFOUNDED = 17                          # pp. 88-89: 212 -> 195 (Table 8, Model 1)
N_SUPPORT = 117                            # Table 8, Models 2-3
N_ADV_EVENTS, N_ADV_FIRMS = 85, 16         # p. 97 and Table 9
N_LICENSED, N_UNIVERSITY = 62, 4           # p. 92: 193 invented in-house, 62 licensed/bought
DIVISION_BT = [1, 3, 3, 3, 1, 1, 7, 1, 1, 1]                      # Table 3 (10 divisions, 22)
ACQUIRED_NODATA_BT = [(1995, 18), (1994, 1), (1996, 3), (1994, 1), (1995, 8)]  # Table 3 (31)
N_PRIVATE_BT, N_PUBLIC_NODATA_BT, N_JV = 32, 37, 3                # Table 3
TYPE_PROBS = {  # Figure 2 (p. 93): shares of MB, TB, RI by dominance group
    "dominant": (19 / 142, 73 / 142, 50 / 142),
    "nondominant": (13 / 68, 30 / 68, 25 / 68),
}
PAPER_IRR = {"dominance": 1.58, "n_incremental": 1.02, "patents": 1.00, "us": 0.95}  # Table 5 (estimates)
# Count DGP (assumed). The dominance effect (exp(0.55) = 1.73 per unit) is a little above the
# paper's 1.58 because the sample is selected on the outcome (every firm has >= 1 breakthrough,
# p. 89) and dominance is capped, both of which pull the estimated incidence-rate ratio towards 1.
DGP_LOG_IRR = {"dominance": 0.55, "n_incremental": np.log(1.02), "us": -0.35}
COUNT_FIRM_SD = 0.25  # assumed sd of the firm random effect in the count DGP
COUNT_DOM_CAP = 2.5   # assumed: dominance enters the breakthrough rate capped at +2.5 SD
NP_SALES_ELAST, NP_FIRM_SD = 0.85, 0.20  # assumed: launches of incremental products vs sales
HIST_PRODUCTS_SD = 0.50  # assumed firm-level dispersion of pre-1991 NDC listings within a tier
REPS_PER_LAUNCH = 120.0  # assumed: in launch years even small firms field ~120 reps per new product
DOLLARS_PER_REP = {"dominant": 116_000, "nondominant": 79_000}  # p. 97
DOLLARS_PER_CALL = {"dominant": 132, "nondominant": 129}        # p. 97
NPV_MEAN = {"dominant": 456.0, "nondominant": 37.3}             # Figure 3 (p. 94), $ millions
EVENT_WINDOW = (-250, 10)       # assumed: trading days delivered around each approval
SPLIT_AR = (0.60, 0.25, 0.15)   # assumed: how the value reaction spreads over days 0, +1, +2
PATENT_FIRST_YEAR = 1986        # assumed: patents from 1986 so a stock can be built for 1991
DATA_CUTOFF = pd.Timestamp("2002-12-31")  # assumed: patents granted / citations counted by then

# NPV data-generating process (assumed; tuned so the paper's signs appear, see README s. 5).
# value = w * (A + A_nd * nondominant + B * dominance + sum of effects + firm effect + noise), in $M,
# with w = min(1, MV / NPV_REF_MV): linear in dollars (the form of Eq. 7) for firms worth at least
# NPV_REF_MV, and a percentage reaction for smaller firms. A and A_nd are solved to hit Figure 3.
NPV_REF_MV = 6000.0
NPV_DOM_EFFECT = 180.0  # B: $M per unit of the dominance score
NPV_EFFECTS = {  # $ millions per unit (dummies and counts) or per standard deviation (the rest)
    "radical": 450.0, "market_bt": 40.0, "mkt_support": 330.0, "tech_support": 280.0, "scope": 350.0,
    "wacc": 300.0, "diuretics": 600.0, "licensed": -250.0, "us": -60.0, "n_bt": 100.0,
}
NPV_FIRM_SD, NPV_EVENT_SD = 150.0, 250.0  # $ millions

TIER_COUNTRIES = {  # assumed split of the seven headquarters countries (p. 89) by firm size tier
    "L": {"US": 7, "UK": 2, "CH": 2, "DE": 1, "FR": 1, "JP": 1},
    "M": {"US": 6, "UK": 2, "JP": 3, "CH": 1, "DE": 1, "FR": 1},
    "S": {"US": 27, "UK": 3, "JP": 3, "CH": 1, "DE": 1, "FR": 1, "BE": 2},
}
COUNTRY_NAME = {"US": "United States", "UK": "United Kingdom", "JP": "Japan", "CH": "Switzerland",
                "DE": "Germany", "FR": "France", "BE": "Belgium"}
CURRENCY = {"US": "USD", "UK": "GBP", "JP": "JPY", "CH": "CHF", "DE": "EUR", "FR": "EUR", "BE": "EUR"}
MARKETS = ["US", "UK", "JP", "CH", "DE", "FR", "BE"]

TIER = {  # assumed size-tier parameters (USD millions unless noted)
    "L": dict(sales95=(np.log(8000), 0.30), g=(0.06, 0.015), dev_sd=0.04, at_ratio=(1.25, 0.12),
              roa=(0.13, 0.03), roa_sd=0.02, spe=0.24, rd=(0.14, 0.035), dlev=(0.14, 0.06),
              ps=(2.2, 3.8), beta=(0.95, 0.17), dy=0.022, idvol=0.0070, np_rate=19.0,
              pat=(np.log(105), 0.45), hist_products=18.0, cat_conc=40.0, csh_g=0.004),
    "M": dict(sales95=(np.log(1500), 0.50), g=(0.09, 0.03), dev_sd=0.06, at_ratio=(1.40, 0.15),
              roa=(0.08, 0.04), roa_sd=0.03, spe=0.22, rd=(0.12, 0.04), dlev=(0.20, 0.08),
              ps=(2.0, 3.2), beta=(1.05, 0.20), dy=0.015, idvol=0.015, np_rate=4.6,
              pat=(np.log(24), 0.45), hist_products=5.0, cat_conc=25.0, csh_g=0.010),
    "S": dict(sales95=None, g=(0.18, 0.08), dev_sd=0.12, at_ratio=(2.2, 0.5),
              roa=(-0.06, 0.13), roa_sd=0.07, spe=0.15, rd=None, dlev=(0.08, 0.05),
              ps=None, beta=(1.40, 0.30), dy=0.0, idvol=0.032, np_rate=0.45,
              pat=(np.log(5.5), 0.60), hist_products=0.35, cat_conc=3.0, csh_g=0.060),
}

CATEGORIES = {  # 21 major therapeutic categories (p. 92 says the NDC uses 21; labels assumed)
    "Analgesia & inflammation": (0.07, ["pain", "arthritis", "migraine"]),
    "Anesthesia": (0.02, ["general anesthesia", "local anesthesia"]),
    "Anti-infectives": (0.09, ["bacterial infection", "fungal infection", "parasitic infection"]),
    "Antivirals": (0.05, ["HIV infection", "hepatitis", "herpes", "influenza"]),
    "Oncology": (0.08, ["breast cancer", "leukemia", "lung cancer", "prostate cancer", "supportive care"]),
    "Cardiovascular": (0.12, ["hypertension", "arrhythmia", "heart failure", "lipid disorders", "thrombosis"]),
    "Diuretics": (0.015, ["edema", "renal disease"]),
    "Psychiatry": (0.07, ["depression", "schizophrenia", "anxiety"]),
    "Neurology": (0.05, ["epilepsy", "Parkinson's disease", "multiple sclerosis", "dementia"]),
    "Respiratory & allergy": (0.07, ["asthma", "allergic rhinitis", "COPD"]),
    "Gastrointestinal": (0.06, ["ulcer", "reflux", "inflammatory bowel disease"]),
    "Metabolic & endocrine": (0.07, ["diabetes", "osteoporosis", "thyroid disorders", "growth disorders"]),
    "Hematology": (0.03, ["anemia", "hemophilia", "neutropenia"]),
    "Immunology & transplantation": (0.03, ["transplant rejection", "autoimmune disease"]),
    "Dermatology": (0.05, ["acne", "psoriasis", "skin infection"]),
    "Ophthalmology": (0.03, ["glaucoma", "eye infection"]),
    "Genitourinary & reproductive": (0.04, ["contraception", "sexual dysfunction", "incontinence", "infertility"]),
    "Musculoskeletal": (0.02, ["muscle spasm", "gout"]),
    "Diagnostics & imaging": (0.02, ["contrast agent", "diagnostic agent"]),
    "Nutrition": (0.01, ["vitamins", "parenteral nutrition"]),
    "Vaccines & immune globulins": (0.02, ["vaccine", "immune globulin"]),
}
CAT_NAMES = list(CATEGORIES)
CAT_BASE = np.array([CATEGORIES[c][0] for c in CAT_NAMES])
CAT_BASE = CAT_BASE / CAT_BASE.sum()
BT_TILT = {"Oncology": 1.6, "Antivirals": 1.8, "Neurology": 1.3, "Psychiatry": 1.2,
           "Immunology & transplantation": 1.4, "Diagnostics & imaging": 0.4, "Nutrition": 0.3,
           "Dermatology": 0.7, "Anesthesia": 0.6}
DIURETIC = CAT_NAMES.index("Diuretics")
N_DIURETIC_BT = 9  # assumed: enough diuretic breakthroughs for the Table 8 dummy to be estimable

CAL = ms.trading_days("1990-01-01", "2001-03-30")  # weekday calendar shared by all markets
NCAL = len(CAL)
CAL_YEAR = CAL.year.values


def _iso(d) -> str:
    return pd.Timestamp(d).strftime("%Y-%m-%d")


def _cal_idx(ts) -> int:
    """Index of the first calendar weekday on or after ts."""
    return int(np.searchsorted(CAL.values, np.datetime64(pd.Timestamp(ts)), side="left"))


def _z(x):
    x = np.asarray(x, float)
    return (x - np.nanmean(x)) / np.nanstd(x, ddof=1)


# --------------------------------------------------------------------------- #
# 2. Helpers that mirror the paper's constructions (used inside the DGP)
# --------------------------------------------------------------------------- #


def principal_factor_scores(X: np.ndarray) -> np.ndarray:
    """One-factor principal-axis factoring with regression scores, rescaled to mean 0 / sd 1."""
    Z = (X - X.mean(0)) / X.std(0, ddof=1)
    R = np.corrcoef(Z, rowvar=False)
    h2 = 1 - 1 / np.diag(np.linalg.inv(R))
    lam = None
    for _ in range(500):
        Rr = R.copy()
        np.fill_diagonal(Rr, h2)
        vals, vecs = np.linalg.eigh(Rr)
        lam = vecs[:, -1] * np.sqrt(max(vals[-1], 1e-12))
        new = np.clip(lam**2, 0.005, 0.995)
        if np.max(np.abs(new - h2)) < 1e-10:
            break
        h2 = new
    lam = lam if lam.sum() > 0 else -lam
    F = Z @ np.linalg.solve(R, lam)
    return (F - F.mean()) / F.std(ddof=1)


def pc1_scores(X: np.ndarray) -> np.ndarray:
    Z = (X - X.mean(0)) / X.std(0, ddof=1)
    vals, vecs = np.linalg.eigh(np.corrcoef(Z, rowvar=False))
    v = vecs[:, -1]
    v = v if v.sum() > 0 else -v
    s = Z @ v
    return (s - s.mean()) / s.std(ddof=1)


def product_scope(counts: np.ndarray) -> float:
    """Equation 6 (p. 92): entropy times number of products = sum_j P_j ln(P / P_j)."""
    c = np.asarray(counts, float)
    c = c[c > 0]
    if c.size == 0:
        return 0.0
    return float(np.sum(c * np.log(c.sum() / c)))


def rating_bucket(s) -> str:
    if not isinstance(s, str) or not s:
        return "B"  # assumed treatment of unrated firms (the paper is silent)
    return s.rstrip("+-")


# --------------------------------------------------------------------------- #
# 3. Building blocks
# --------------------------------------------------------------------------- #


def make_fx(r):
    """Daily local-currency units per USD (bridged random walks between plausible levels)."""
    spec = {"GBP": (0.62, 0.66, 0.0050), "JPY": (145.0, 112.0, 0.0065),
            "CHF": (1.50, 1.70, 0.0060), "EUR": (0.86, 1.10, 0.0055)}
    t = np.arange(NCAL) / (NCAL - 1)
    out = {"USD": np.ones(NCAL)}
    for cur, (a, b, sd) in spec.items():
        walk = np.cumsum(r.normal(0, sd, NCAL))
        bridge = walk - t * walk[-1]
        out[cur] = np.exp(np.log(a) + t * (np.log(b) - np.log(a)) + bridge)
    return out


def make_markets(r):
    drift = {"US": 0.00065, "UK": 0.00040, "JP": -0.00010, "CH": 0.00050, "DE": 0.00045,
             "FR": 0.00045, "BE": 0.00040}
    world = r.normal(0, 0.0055, NCAL)
    mkt, pharma_factor, pharma_idx = {}, {}, {}
    for m in MARKETS:
        mkt[m] = drift[m] + 0.75 * world + r.normal(0, 0.0045, NCAL)
        pharma_factor[m] = r.normal(0.0001, 0.0050, NCAL)
        pharma_idx[m] = 0.85 * mkt[m] + pharma_factor[m] + r.normal(0, 0.0015, NCAL)
    return mkt, pharma_factor, pharma_idx


def make_firms(r):
    rows = []
    for tier, cmap in TIER_COUNTRIES.items():
        for c, n in cmap.items():
            rows += [{"tier": tier, "country": c} for _ in range(n)]
    f = pd.DataFrame(rows).iloc[r.permutation(N_FIRMS)].reset_index(drop=True)
    f["firm_id"] = ms.gvkeys(N_FIRMS)
    f["conm"] = [f"Company {k:03d}" for k in r.permutation(np.arange(1, N_FIRMS + 1))]
    f["curcd"] = f["country"].map(CURRENCY)
    f["first_fy"], f["exit_year"], f["acq_year"] = 1990, 2000, 0
    f["status"], f["note"] = "active through 2000", ""

    used: list[int] = []

    def pick(tier, country, k=1):
        idx = f.index[(f.tier == tier) & (f.country == country) & ~f.index.isin(used)]
        ch = list(r.choice(idx, size=k, replace=False))
        used.extend(ch)
        return ch

    # p. 89: four sample firms were acquired before 2000 (data kept until then)
    for (tier, c), y in zip([("L", "UK"), ("L", "US"), ("M", "CH"), ("S", "US")], [1995, 1999, 1996, 1994]):
        i = pick(tier, c)[0]
        f.loc[i, ["acq_year", "exit_year"]] = y
        f.loc[i, "status"] = f"acquired {y}"
    i = pick("L", "CH")[0]  # assumed: one firm formed by a merger in 1996
    f.loc[i, "first_fy"] = 1996
    f.loc[i, "note"] = "formed by merger in 1996"
    for i, y in zip(pick("S", "US", 6), [1991, 1991, 1992, 1993, 1994, 1996]):  # assumed IPOs
        f.loc[i, "first_fy"] = y
        f.loc[i, "note"] = f"initial public offering in {y}"

    f["fyr"] = 12
    f.loc[f.country == "JP", "fyr"] = 3
    uk = f.index[(f.country == "UK") & (f.acq_year == 0)]
    f.loc[r.choice(uk, 2, replace=False), "fyr"] = 3
    us = f.index[(f.country == "US") & (f.tier != "S")]
    f.loc[r.choice(us, 3, replace=False), "fyr"] = r.choice([6, 9], 3)

    # listing period on the stock market (calendar indices)
    starts, ends = [], []
    for _, row in f.iterrows():
        if row.note.startswith("initial"):
            d0 = _cal_idx(f"{row.first_fy}-02-01") + int(r.integers(0, 90))
        elif row.note.startswith("formed"):
            d0 = _cal_idx("1996-03-01")
        else:
            d0 = 0
        d1 = (_cal_idx(f"{row.acq_year}-04-01") + int(r.integers(0, 90))) if row.acq_year else NCAL - 1
        starts.append(d0)
        ends.append(d1)
    f["list_start"], f["list_end"] = starts, ends
    # dividend policy (assumed): large and mid-size firms pay; some small non-U.S. firms pay too
    f["dy"] = [TIER[t]["dy"] if t != "S" else (0.01 if (c != "US" and r.random() < 0.3) else 0.0)
               for t, c in zip(f.tier, f.country)]
    f["beta_i"] = [float(np.clip(r.normal(*TIER[t]["beta"]), 0.3, 2.6)) for t in f.tier]
    f["firm_type"] = "pharmaceutical"
    s_idx = f.index[f.tier == "S"]
    f.loc[r.choice(s_idx, int(round(0.65 * len(s_idx))), replace=False), "firm_type"] = "biotechnology"
    us_n = int((f.country == "US").sum())
    permno = iter(ms.permnos(us_n, rng_=r))
    f["sec_id"] = [str(next(permno)) if c == "US" else f"DS{int(r.integers(100000, 999999))}"
                   for c in f.country]
    f["sec_source"] = np.where(f.country == "US", "CRSP", "Datastream")
    return f


def fiscal_dates(fy: int, fyr: int) -> tuple[pd.Timestamp, pd.Timestamp]:
    """(start, end) of a Compustat-style fiscal year: fyear t ends in calendar t if fyr >= 6, else t+1."""
    end_year = fy if fyr >= 6 else fy + 1
    end = pd.Timestamp(year=end_year, month=fyr, day=1) + pd.offsets.MonthEnd(0)
    start = end - pd.DateOffset(years=1) + pd.Timedelta(days=1)
    return start, end


def make_fundamentals(r, f, fx):
    """True (USD) firm-year fundamentals for every year a firm exists, 1990-2000."""
    recs = []
    for _, row in f.iterrows():
        P = TIER[row.tier]
        years = np.arange(max(1990, row.first_fy), row.exit_year + 1)
        n = len(years)
        if row.tier == "S":
            emp95 = np.exp(r.normal(np.log(620), 1.0))
            s95 = emp95 * 0.15 / 1.0 * np.exp(r.normal(0, 0.3))  # ~$150k sales per employee
        else:
            lo_hi = {"L": (4500, 16000), "M": (700, 3500)}[row.tier]
            s95 = float(np.clip(np.exp(r.normal(*P["sales95"])), *lo_hi))
            emp95 = None
        g = r.normal(*P["g"])
        log_s = np.log(s95) + g * (years - 1995) + ms.ar1(1, n, 0.6, P["dev_sd"], r)[0]
        sale = np.exp(log_s)
        at = sale * max(0.6, r.normal(*P["at_ratio"])) * np.exp(r.normal(0, 0.06, n))
        roa = np.clip(np.clip(r.normal(*P["roa"]), -0.5, 0.25) + r.normal(0, P["roa_sd"], n), -0.8, 0.35)
        if row.tier == "S":
            emp = emp95 / 1000 * (sale / s95) ** 0.7 * np.exp(r.normal(0, 0.05, n))
            rd_floor = np.exp(r.normal(np.log(28), 0.6))
            xrd = np.maximum(0.3 * sale, rd_floor * np.exp(0.10 * (years - 1995))) * np.exp(r.normal(0, 0.1, n))
            mv = (3 * sale + 8 * xrd) * np.exp(r.normal(0, 0.35)) * np.exp(ms.ar1(1, n, 0.5, 0.25, r)[0])
        else:
            spe = P["spe"] * np.exp(r.normal(0, 0.10))
            emp = sale / spe / 1000 * np.exp(r.normal(0, 0.04, n))
            xrd = sale * max(0.04, r.normal(*P["rd"])) * np.exp(r.normal(0, 0.06, n))
            ps = (P["ps"][0] + (P["ps"][1] - P["ps"][0]) * (years - 1991) / 9) * np.exp(r.normal(0, 0.25))
            mv = sale * ps * np.exp(ms.ar1(1, n, 0.5, 0.12, r)[0])
        dlev = np.clip(r.normal(*P["dlev"]), 0.005, 0.6)
        debt = at * dlev * np.exp(r.normal(0, 0.15, n))
        st_share = np.clip(r.normal(0.3, 0.1), 0.05, 0.8)
        beta = np.clip(row.beta_i + r.normal(0, 0.07, n), 0.3, 2.6)  # vendor beta = true beta + error
        price0 = {"L": r.uniform(35, 70), "M": r.uniform(20, 45), "S": r.uniform(8, 25)}[row.tier]
        csho = mv[0] / price0 * np.exp(np.cumsum(r.normal(P["csh_g"], 0.02, n)) - P["csh_g"])
        # rating score (assumed): bigger, less levered firms get better ratings
        rated = row.tier != "S" or r.random() < 0.25
        rscore = np.log(at) - 6 * dlev + r.normal(0, 0.3) + r.normal(0, 0.12, n)
        for k, fy in enumerate(years):
            fs, fe = fiscal_dates(int(fy), int(row.fyr))
            i0, i1 = _cal_idx(fs), min(_cal_idx(fe + pd.Timedelta(days=1)), NCAL) - 1
            cur = row.curcd
            fx_avg = float(np.mean(fx[cur][i0:i1 + 1]))
            fx_end = float(fx[cur][i1])
            recs.append(dict(
                firm_id=row.firm_id, fyear=int(fy), datadate=fe, fs=fs, idx_end=i1,
                sale_usd=sale[k], at_usd=at[k], roa=roa[k], emp=emp[k], xrd_usd=xrd[k],
                debt_usd=debt[k], st_share=st_share, mv_usd=mv[k], csho=csho[k], beta=beta[k],
                rated=rated, rscore=rscore[k], fx_avg=fx_avg, fx_end=fx_end,
            ))
    return pd.DataFrame(recs)


def letter_rating(score: float, r) -> str:
    cuts = [(9.0, "AAA"), (8.3, "AA"), (7.3, "A"), (6.3, "BBB"), (5.3, "BB"), (-99, "B")]
    base = next(lbl for c, lbl in cuts if score >= c)
    if base == "AAA":
        return base
    return base + r.choice(["+", "", "-"], p=[0.3, 0.4, 0.3])


# --------------------------------------------------------------------------- #
# 4. The full build
# --------------------------------------------------------------------------- #


def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    fx = make_fx(r)
    mkt, pharma_factor, pharma_idx = make_markets(r)
    firms = make_firms(r)
    fin = make_fundamentals(r, firms, fx)
    F = firms.set_index("firm_id")

    # ---- firm-year frame for the census years (true values, before any missingness) ----
    fy = fin[(fin.fyear >= CENSUS_START) & (fin.fyear <= CENSUS_END)].copy()
    fy["profit_usd"] = fy.at_usd * fy.roa
    fy["dom"] = principal_factor_scores(fy[["sale_usd", "at_usd", "profit_usd"]].to_numpy())  # paper's measure
    firm_dom = fy.groupby("firm_id")["dom"].mean()  # median split as on p. 93
    dom_group = (firm_dom > firm_dom.median()).map({True: "dominant", False: "nondominant"})
    firms["dom_group"] = firms.firm_id.map(dom_group)
    F = firms.set_index("firm_id")

    # share of each calendar year during which the firm is listed (for entry / exit years)
    def listed_frac(fid, year):
        a, b = F.loc[fid, "list_start"], F.loc[fid, "list_end"]
        yr = np.flatnonzero(CAL_YEAR == year)
        return float(np.mean((yr >= a) & (yr <= b - 5)))

    fy["frac"] = [listed_frac(a, b) for a, b in zip(fy.firm_id, fy.fyear)]
    fy = fy[fy.frac > 0].reset_index(drop=True)
    fy["us"] = fy.firm_id.map(F.country.eq("US")).astype(int)
    fy["tier"] = fy.firm_id.map(F.tier)

    # ---- incremental approvals per firm-year (exact total from p. 89) ----
    # launch rates scale with sales (elasticity NP_SALES_ELAST within each tier, assumed), so that the
    # per-product support ratios of p. 91 are not mechanically tied to firm size
    med95 = fy[fy.fyear == 1995].groupby("tier").sale_usd.median()
    u_np = {fid: r.normal(0, NP_FIRM_SD) for fid in F.index}
    w = np.array([TIER[t]["np_rate"] * np.exp(u_np[a]) for a, t in zip(fy.firm_id, fy.tier)]) \
        * (fy.sale_usd / fy.tier.map(med95)) ** NP_SALES_ELAST * np.exp(r.normal(0, 0.25, len(fy))) * fy.frac
    w = np.asarray(w, float)
    fy["n_incr"] = r.multinomial(N_NEW_PRODUCTS - N_BT_SAMPLE, w / w.sum())

    # ---- breakthrough counts: Poisson structure of Table 5, conditional on the total ----
    mu = {fid: r.normal(0, COUNT_FIRM_SD) for fid in F.index}
    year_eff = {y: 0.04 * (y - 1995) + r.normal(0, 0.08) for y in range(CENSUS_START, CENSUS_END + 1)}
    lam = np.exp(DGP_LOG_IRR["dominance"] * fy.dom.clip(upper=COUNT_DOM_CAP) + DGP_LOG_IRR["n_incremental"] * fy.n_incr
                 + DGP_LOG_IRR["us"] * fy.us + fy.fyear.map(year_eff) + fy.firm_id.map(mu)) * fy.frac
    lam = lam.to_numpy()
    n_bt = r.multinomial(N_BT_SAMPLE - N_FIRMS, lam / lam.sum())
    for fid, idx in fy.groupby("firm_id").groups.items():  # every sample firm is a radical innovator
        idx = np.asarray(idx)
        n_bt[r.choice(idx, p=lam[idx] / lam[idx].sum())] += 1
    fy["n_bt"] = n_bt

    # ---- category profile of each firm ----
    cat_w = {}
    for fid in F.index:
        conc = TIER[F.loc[fid, "tier"]]["cat_conc"] * np.exp(r.normal(0, 0.8))
        cat_w[fid] = 0.92 * r.dirichlet(conc * CAT_BASE + 0.02) + 0.08 * CAT_BASE
    tilt = np.array([BT_TILT.get(c, 1.0) for c in CAT_NAMES])

    # ---- approval records of sample firms ----
    appr = []
    bt_dates: dict[int, list[int]] = {}
    for _, row in fy.iterrows():
        fid, year = row.firm_id, int(row.fyear)
        a, b = F.loc[fid, "list_start"], F.loc[fid, "list_end"]
        days = np.flatnonzero((CAL_YEAR == year) & (np.arange(NCAL) >= a + 5) & (np.arange(NCAL) <= b - 5))
        taken = bt_dates.setdefault(fid, [])
        grp = F.loc[fid, "dom_group"]
        for _ in range(int(row.n_bt)):
            for _try in range(200):
                d = int(r.choice(days))
                if all(abs(d - t) >= 5 for t in taken):
                    break
            taken.append(d)
            typ = r.choice(["MB", "TB", "RI"], p=TYPE_PROBS[grp])
            pw = cat_w[fid] * tilt
            appr.append(dict(firm_id=fid, d=d, kind=typ, cat=int(r.choice(21, p=pw / pw.sum()))))
        for _ in range(int(row.n_incr)):
            appr.append(dict(firm_id=fid, d=int(r.choice(days)), kind="INC",
                             cat=int(r.choice(21, p=cat_w[fid]))))
    appr = pd.DataFrame(appr)
    appr["year"] = CAL_YEAR[appr.d.values]
    bt = appr.index[appr.kind != "INC"]
    # force a handful of diuretic breakthroughs (assumed; see N_DIURETIC_BT)
    need = N_DIURETIC_BT - int((appr.loc[bt, "cat"] == DIURETIC).sum())
    if need > 0:
        cand = [i for i in bt if appr.loc[i, "cat"] != DIURETIC]
        appr.loc[r.choice(cand, need, replace=False), "cat"] = DIURETIC
    # licensing (p. 92): 62 of 255 breakthroughs were licensed or bought; 4 came from universities
    appr["licensed"] = 0
    lic = r.choice(bt, N_LICENSED, replace=False)
    appr.loc[lic, "licensed"] = 1
    appr["university"] = 0
    appr.loc[r.choice(lic, N_UNIVERSITY, replace=False), "university"] = 1
    inc = appr.index[appr.kind == "INC"]
    appr.loc[inc, "licensed"] = (r.random(len(inc)) < 0.15).astype(int)

    # ---- patents (USPTO) ----
    pat_rows = []
    pat_q = {fid: np.exp(r.normal(0, 0.3)) for fid in F.index}
    for fid in F.index:
        tier = F.loc[fid, "tier"]
        base = np.exp(r.normal(*TIER[tier]["pat"]))
        f_fin = fin[fin.firm_id == fid].set_index("fyear")
        last = int(F.loc[fid, "exit_year"])
        first = PATENT_FIRST_YEAR if F.loc[fid, "first_fy"] <= 1990 or tier != "S" \
            else max(PATENT_FIRST_YEAR, int(F.loc[fid, "first_fy"]) - 6)
        for year in range(first, last + 1):
            ref = f_fin.xrd_usd.get(min(max(year, f_fin.index.min()), f_fin.index.max()))
            scale = (ref / f_fin.xrd_usd.iloc[0]) ** 0.8 if year >= f_fin.index.min() else \
                np.exp(-0.06 * (f_fin.index.min() - year))
            n = r.poisson(base * scale)
            if n == 0:
                continue
            app = pd.Timestamp(f"{year}-01-01") + pd.to_timedelta(r.integers(0, 365, n), unit="D")
            lag_days = (365 * (1.2 + r.gamma(4.0, 0.42, n))).astype(int)
            grant = app + pd.to_timedelta(lag_days, unit="D")
            keep = grant <= DATA_CUTOFF
            if not keep.any():
                continue
            app, grant = app[keep], grant[keep]
            expo = (DATA_CUTOFF - grant).days.values / 365.25
            mean_c = pat_q[fid] * np.exp(r.normal(0, 0.6, len(app))) * 6.0 * (1 - np.exp(-expo / 4.0))
            cites = r.negative_binomial(1.2, 1.2 / (1.2 + mean_c))
            pat_rows.append(pd.DataFrame({"firm_id": fid, "app_date": app, "grant_date": grant, "cites": cites}))
    pats = pd.concat(pat_rows, ignore_index=True)

    # ---- NDC directory: historic products (1970 to Sept 1990) plus every approval since ----
    ndc_rows = []
    for fid in F.index:
        tier = F.loc[fid, "tier"]
        rate = TIER[tier]["hist_products"] * np.exp(r.normal(0, HIST_PRODUCTS_SD))
        found = 1970 if tier != "S" else int(r.integers(1972, 1991))
        for year in range(found, 1991):
            n = r.poisson(rate * (0.7 if year < 1980 else 1.0) * (0.75 if year == 1990 else 1.0))
            if n == 0:
                continue
            days = pd.Timestamp(f"{year}-01-01") + pd.to_timedelta(r.integers(0, 365 if year < 1990 else 272, n), unit="D")
            ndc_rows.append(pd.DataFrame({"firm_id": fid, "mkt_date": days,
                                          "cat": r.choice(21, size=n, p=cat_w[fid]), "appl_no": ""}))

    # ---- latent Verispan sales-force data for every sample firm-year ----
    nprod = appr.groupby(["firm_id", "year"]).size()
    fy["n_new"] = [int(nprod.get((a, b), 0)) for a, b in zip(fy.firm_id, fy.fyear)]
    mi = {fid: r.normal(0, 0.40) for fid in F.index}
    rpp = {fid: np.exp(r.normal(np.log(REPS_PER_LAUNCH), 0.40)) for fid in F.index}
    cpr = {fid: r.normal(DOLLARS_PER_REP[F.loc[fid, "dom_group"]] / DOLLARS_PER_CALL[F.loc[fid, "dom_group"]], 60)
           for fid in F.index}
    dpc = {fid: r.normal(DOLLARS_PER_CALL[F.loc[fid, "dom_group"]], 7) for fid in F.index}
    fy["reps"] = np.round(np.maximum(np.exp(0.85 * np.log(fy.sale_usd) + 0.55 + fy.firm_id.map(mi)
                                            + r.normal(0, 0.08, len(fy))),
                                     fy.n_new * fy.firm_id.map(rpp))).clip(lower=3)
    fy["calls"] = fy.reps * (fy.firm_id.map(cpr) * np.exp(r.normal(0, 0.05, len(fy))))
    fy["det_usd"] = fy.calls * (fy.firm_id.map(dpc) * np.exp(r.normal(0, 0.03, len(fy)))) / 1e6

    # ---- constructs used by the DGP (the same recipes students are pointed to) ----
    pats["app_year"] = pats.app_date.dt.year
    cw = (pats.assign(w=1 + pats.cites).groupby(["firm_id", "app_year"]).w.sum())
    stock = {}
    for fid in F.index:
        s = 0.0
        for year in range(PATENT_FIRST_YEAR, CENSUS_END + 1):
            s = 0.85 * s + float(cw.get((fid, year), 0.0))
            stock[(fid, year)] = s
    fy["cw_stock"] = [stock[(a, b)] for a, b in zip(fy.firm_id, fy.fyear)]
    ok = fy.n_new > 0
    m_x = np.log(fy.loc[ok, ["reps", "calls", "det_usd"]].to_numpy() / fy.loc[ok, ["n_new"]].to_numpy())
    t_x = np.log(np.column_stack([fy.loc[ok, "xrd_usd"], fy.loc[ok, "cw_stock"] + 1]) / fy.loc[ok, ["n_new"]].to_numpy())
    fy["mkt_support"], fy["tech_support"] = np.nan, np.nan
    fy.loc[ok, "mkt_support"] = pc1_scores(m_x)
    fy.loc[ok, "tech_support"] = pc1_scores(t_x)
    fy["prod_support"] = _z(fy.mkt_support) + _z(fy.tech_support)

    # product scope from the NDC portfolio, 17-year rolling window (p. 92)
    hist = pd.concat(ndc_rows, ignore_index=True)
    appr_ndc = appr[["firm_id", "d", "cat"]].copy()
    appr_ndc["mkt_date"] = CAL[appr_ndc.d.values] + pd.to_timedelta(r.integers(0, 120, len(appr_ndc)), unit="D")
    port = pd.concat([hist[["firm_id", "mkt_date", "cat"]], appr_ndc[["firm_id", "mkt_date", "cat"]]])
    port = port[port.mkt_date <= pd.Timestamp("2000-12-31")]
    port["y"] = port.mkt_date.dt.year
    pc = port.groupby(["firm_id", "y", "cat"]).size().unstack(fill_value=0)
    scope = []
    for fid, year in zip(fy.firm_id, fy.fyear):
        if fid in pc.index.get_level_values(0):
            sub = pc.loc[fid]
            sub = sub[(sub.index >= year - 16) & (sub.index <= year)]
            scope.append(product_scope(sub.sum(axis=0).to_numpy()))
        else:
            scope.append(0.0)
    fy["scope"] = scope

    # cost of capital inputs and WACC (Appendix B)
    rates = make_rates(r)
    spreads = make_spreads(r)
    fy["rating"] = [letter_rating(s, r) if rt else "" for s, rt in zip(fy.rscore, fy.rated)]
    sp = spreads.set_index(["year", "rating_class"]).spread_bp
    rt = rates.set_index(["country", "year"])
    kd, ke, tax = [], [], []
    for _, row in fy.iterrows():
        c = F.loc[row.firm_id, "country"]
        rr = rt.loc[(c, int(row.fyear))]
        kd.append(rr.rf_pct + sp.loc[(int(row.fyear), rating_bucket(row.rating))] / 100)
        ke.append(rr.rf_pct + row.beta * rr.mrp_pct)
        tax.append(rr.tax_rate_pct / 100)
    D, E = fy.debt_usd.to_numpy(), fy.mv_usd.to_numpy()
    fy["wacc"] = np.array(kd) * (1 - np.array(tax)) * D / (D + E) + np.array(ke) * E / (D + E)

    # ---- breakthrough event table (sample firms) ----
    ev = appr.loc[appr.kind != "INC"].copy().reset_index().rename(columns={"index": "appr_row"})
    key = fy.set_index(["firm_id", "fyear"])
    for c in ["mkt_support", "tech_support", "prod_support", "scope", "wacc", "n_bt", "tier", "us", "frac", "mv_usd"]:
        ev[c] = [key.loc[(a, b), c] for a, b in zip(ev.firm_id, ev.year)]
    ev["dom_group"] = ev.firm_id.map(F.dom_group)

    # ---- sample attrition exactly as in the paper (pp. 88-89, Tables 3 and 8) ----
    ev["no_dom"] = 0
    # firm-years with no accounting record (acquisition year) lose dominance automatically
    has_fin = set(zip(fin.firm_id, fin.fyear))
    acq_fy = [(fid, int(F.loc[fid, "acq_year"])) for fid in F.index if F.loc[fid, "acq_year"]]
    for fid, y in acq_fy:
        has_fin.discard((fid, y))
    ev.loc[[(a, b) not in has_fin for a, b in zip(ev.firm_id, ev.year)], "no_dom"] = 1
    auto = int(ev.no_dom.sum())
    fy_ev = ev[ev.no_dom == 0].groupby(["firm_id", "year"]).size()
    wts = np.array([{"S": 3.0, "M": 1.5, "L": 0.25}[F.loc[a, "tier"]] * (2.0 if F.loc[a, "country"] != "US" else 1.0)
                    for a, _ in fy_ev.index])
    order = r.choice(len(fy_ev), len(fy_ev), replace=False, p=wts / wts.sum())
    drop_fy, tot = [], auto
    for k in order:
        n = int(fy_ev.iloc[k])
        if tot + n <= N_DOM_MISSING:
            drop_fy.append(fy_ev.index[k])
            tot += n
        if tot == N_DOM_MISSING:
            break
    assert tot == N_DOM_MISSING, tot
    for a, b in drop_fy:
        ev.loc[(ev.firm_id == a) & (ev.year == b), "no_dom"] = 1
    # stock data missing for 14 events (assumed: gaps in the price files of smaller firms)
    ev["no_stock"] = 0
    cand = ev.index[(ev.no_dom == 0) & (ev.tier != "L")]
    ev.loc[r.choice(cand, N_STOCK_MISSING, replace=False), "no_stock"] = 1
    # 17 events with a confounding firm announcement inside the NPV window
    ev["confounded"] = 0
    cand = ev.index[(ev.no_dom == 0) & (ev.no_stock == 0)]
    ev.loc[r.choice(cand, N_CONFOUNDED, replace=False), "confounded"] = 1
    ev["model1"] = ((ev.no_dom == 0) & (ev.no_stock == 0) & (ev.confounded == 0)).astype(int)
    assert ev.model1.sum() == N_BT_SAMPLE - N_DOM_MISSING - N_STOCK_MISSING - N_CONFOUNDED

    # Verispan coverage: contiguous years per firm, tuned to leave exactly 117 Model-2 events
    m1 = ev[ev.model1 == 1].groupby(["firm_id", "year"]).size()
    p_cov = {"L": 0.95, "M": 0.55, "S": 0.12}
    cov_start = {fid: (int(r.choice([1991, 1991, 1991, 1992, 1993, 1994])) if r.random() < p_cov[F.loc[fid, "tier"]]
                       else 2001) for fid in F.index}
    elig = [fid for fid in F.index if F.loc[fid, "tier"] in ("L", "M") or cov_start[fid] < 2001]

    def n_cov(start):
        return int(sum(n for (a, y), n in m1.items() if y >= start[a]))

    for _ in range(20000):
        cur = n_cov(cov_start)
        if cur == N_SUPPORT:
            break
        fid = elig[int(r.integers(len(elig)))]
        if cur > N_SUPPORT and cov_start[fid] <= 2000:
            cov_start[fid] += 1
        elif cur < N_SUPPORT and cov_start[fid] > 1991:
            cov_start[fid] = min(cov_start[fid], 2001) - 1
    assert n_cov(cov_start) == N_SUPPORT
    ev["verispan"] = [int(y >= cov_start[a]) for a, y in zip(ev.firm_id, ev.year)]
    ev["model2"] = ev.model1 * ev.verispan

    # DTC advertising for 16 firms, tuned to 85 events inside the Model-2 sample
    m2 = ev[ev.model2 == 1].groupby(["firm_id", "year"]).size()
    covered = [fid for fid in F.index if cov_start[fid] <= 2000]
    m2_by_firm = m2.groupby(level=0).sum()
    big = sorted([a for a in covered if m2_by_firm.get(a, 0) > 0],
                 key=lambda a: -(m2_by_firm.get(a, 0) + fy.loc[fy.firm_id == a, "det_usd"].mean() / 1e3))
    adv_firms = big[:10] + list(r.choice(big[10:22], N_ADV_FIRMS - 10, replace=False))
    last_m2 = {a: max(y for (b, y) in m2.index if b == a) for a in adv_firms}
    adv_start = {fid: min(last_m2[fid], max(cov_start[fid], int(r.choice([1991, 1992, 1993, 1994, 1995]))))
                 for fid in adv_firms}

    def n_adv(start):
        return int(sum(n for (a, y), n in m2.items() if a in start and y >= start[a]))

    for _ in range(20000):
        cur = n_adv(adv_start)
        if cur == N_ADV_EVENTS:
            break
        fid = adv_firms[int(r.integers(len(adv_firms)))]
        if cur > N_ADV_EVENTS and adv_start[fid] < last_m2[fid]:
            adv_start[fid] += 1
        elif cur < N_ADV_EVENTS and adv_start[fid] > max(1991, cov_start[fid]):
            adv_start[fid] -= 1
    assert n_adv(adv_start) == N_ADV_EVENTS
    ad_ratio = {fid: np.exp(r.normal(np.log(0.45), 0.30)) for fid in adv_firms}  # assumed

    # ---- the value of each breakthrough (NPV DGP; effects assumed, signs from Table 8) ----
    # Effects act on the same constructs students build (standardized over the 255 events), in
    # dollars, mirroring the linear form of Eq. 7 (p. 92); see NPV_EFFECTS for the sizes.
    ev["dom"] = [key.loc[(a, b), "dom"] for a, b in zip(ev.firm_id, ev.year)]
    ev["diuretic"] = (ev.cat == DIURETIC).astype(int)
    zeta = {fid: r.normal(0, NPV_FIRM_SD) for fid in F.index}
    E_ = NPV_EFFECTS
    ev["v_rest"] = (E_["radical"] * (ev.kind == "RI") + E_["market_bt"] * (ev.kind == "MB")
                    + E_["mkt_support"] * _z(ev.mkt_support) + E_["tech_support"] * _z(ev.tech_support)
                    + E_["scope"] * _z(ev.scope)
                    + E_["wacc"] * _z(ev.wacc) + E_["diuretics"] * ev.diuretic
                    + E_["licensed"] * ev.licensed + E_["us"] * ev.us + E_["n_bt"] * (ev.n_bt - 1)
                    + ev.firm_id.map(zeta) + r.normal(0, NPV_EVENT_SD, len(ev)))

    # ---- corporate announcements calendar ----
    events = make_corporate_calendar(r, firms, fin)

    # confounders: exactly the 17 flagged events have an announcement on day 0, +1 or +2
    ev["d0"] = ev.d
    clean = ev[(ev.no_dom == 0) & (ev.no_stock == 0)]
    for fid, grp in events.groupby("firm_id"):
        windows = [(d, d + 2) for d in clean.loc[(clean.firm_id == fid) & (clean.confounded == 0), "d0"]]
        conf_w = [(d, d + 2) for d in clean.loc[(clean.firm_id == fid) & (clean.confounded == 1), "d0"]]
        for j in grp.index:
            d = events.loc[j, "d"]
            for _ in range(50):
                if any(a <= d <= b for a, b in windows):
                    d += 3
                else:
                    break
            events.loc[j, "d"] = d
        for a, _b in conf_w:
            if not ((events.firm_id == fid) & events.d.between(a, a + 2)).any():
                typ = r.choice(["earnings", "dividend", "equity offering", "merger or acquisition"],
                               p=[0.5, 0.15, 0.15, 0.2])
                events.loc[len(events)] = dict(firm_id=fid, d=a + int(r.integers(0, 3)), event_type=typ)
    events = events[events.d < NCAL].drop_duplicates(["firm_id", "d", "event_type"]).reset_index(drop=True)

    # ---- daily prices: simulate, anchor to fiscal-year-end prices, inject event reactions ----
    daily, ev_mv, fin_price = simulate_prices(r, firms, fin, fx, mkt, pharma_factor, ev, events)

    # A and A_nd are solved so that average dollar values match Figure 3 (p. 94); the value is
    # floored at -0.5 * NPV_REF_MV so that no reaction wipes out more than half of a small firm
    ev["mv_usd_m1"] = ev.index.map(ev_mv)
    wt = np.minimum(1.0, ev.mv_usd_m1.to_numpy() / NPV_REF_MV)
    core = NPV_DOM_EFFECT * ev.dom.to_numpy() + ev.v_rest.to_numpy()
    grp = (ev.dom_group == "dominant").to_numpy()
    A = (NPV_MEAN["dominant"] - (wt * core)[grp].mean()) / wt[grp].mean()
    A_nd = (NPV_MEAN["nondominant"] - (wt * (A + core))[~grp].mean()) / wt[~grp].mean()
    v = wt * np.maximum(A + A_nd * ~grp + core, -0.5 * NPV_REF_MV)
    ev["value_usd"] = v
    daily, ev_mv, fin_price = simulate_prices(r, firms, fin, fx, mkt, pharma_factor, ev, events, inject=True)

    return assemble(r, firms, fin, fy, fx, mkt, pharma_idx, appr, ev, pats, hist, appr_ndc, rates, spreads,
                    events, daily, fin_price, cov_start, adv_firms, adv_start, ad_ratio, drop_fy)


def make_rates(r):
    """Country-year risk-free rate, statutory tax rate and equity risk premium (approximate, assumed)."""
    base_rf = {"US": [8.6, 7.9, 7.0, 5.9, 7.1, 6.6, 6.4, 6.4, 5.3, 5.6, 6.0],
               "UK": [11.1, 9.9, 9.1, 7.5, 8.2, 8.3, 7.8, 7.0, 5.5, 5.1, 5.3],
               "JP": [7.0, 6.3, 5.3, 4.3, 4.4, 3.4, 3.1, 2.4, 1.5, 1.8, 1.8],
               "CH": [6.4, 6.2, 6.4, 4.6, 5.0, 4.0, 4.0, 3.4, 2.8, 3.0, 3.9],
               "DE": [8.7, 8.5, 7.9, 6.5, 6.9, 6.9, 6.2, 5.7, 4.6, 4.5, 5.3],
               "FR": [9.9, 9.0, 8.6, 6.8, 7.2, 7.5, 6.3, 5.6, 4.6, 4.6, 5.4],
               "BE": [10.1, 9.3, 8.7, 7.2, 7.8, 7.5, 6.5, 5.8, 4.8, 4.8, 5.6]}
    tax = {"US": 35.0, "UK": 33.0, "JP": 48.0, "CH": 25.0, "DE": 45.0, "FR": 34.0, "BE": 40.0}
    mrp = {"US": 6.0, "UK": 5.5, "JP": 5.0, "CH": 5.5, "DE": 5.5, "FR": 5.5, "BE": 5.5}
    rows = []
    for c in MARKETS:
        for k, y in enumerate(range(1990, 2001)):
            t = tax[c] - (2.0 if (c in ("UK", "JP", "DE") and y >= 1997) else 0.0)
            rows.append(dict(country=c, year=y, rf_pct=round(base_rf[c][k] + r.normal(0, 0.1), 2),
                             tax_rate_pct=t, mrp_pct=mrp[c]))
    return pd.DataFrame(rows)


def make_spreads(r):
    base = {"AAA": 45, "AA": 60, "A": 85, "BBB": 125, "BB": 270, "B": 430, "CCC": 850}
    stress = {1990: 1.35, 1991: 1.30, 1992: 1.05, 1993: 0.95, 1994: 0.95, 1995: 0.95, 1996: 0.90,
              1997: 0.92, 1998: 1.20, 1999: 1.10, 2000: 1.30}
    rows = []
    for y in range(1990, 2001):
        for k, v in base.items():
            rows.append(dict(year=y, rating_class=k, spread_bp=int(round(v * stress[y] * np.exp(r.normal(0, 0.04))))))
    return pd.DataFrame(rows)


def make_corporate_calendar(r, firms, fin):
    rows = []
    for _, row in firms.iterrows():
        a, b = row.list_start, row.list_end
        payer = row.dy > 0
        quarterly = row.country == "US"
        for year in range(1990, 2001):
            # earnings: about a month after each U.S. quarter-end, two months after non-U.S. half-years
            if quarterly:
                anchors = [f"{year}-01-25", f"{year}-04-24", f"{year}-07-24", f"{year}-10-23"]
            else:
                anchors = [f"{year}-03-05", f"{year}-09-03"]
            for s in anchors:
                d = _cal_idx(s) + int(r.integers(-6, 7))
                if a <= d <= b:
                    rows.append(dict(firm_id=row.firm_id, d=d, event_type="earnings"))
                    if payer and not quarterly:
                        rows.append(dict(firm_id=row.firm_id, d=d, event_type="dividend"))
            if payer and quarterly:
                for s in [f"{year}-02-15", f"{year}-05-15", f"{year}-08-15", f"{year}-11-14"]:
                    d = _cal_idx(s) + int(r.integers(-4, 5))
                    if a <= d <= b:
                        rows.append(dict(firm_id=row.firm_id, d=d, event_type="dividend"))
            for typ, rate in [("equity offering", {"L": 0.02, "M": 0.06, "S": 0.25}[row.tier]),
                              ("merger or acquisition", {"L": 0.30, "M": 0.15, "S": 0.05}[row.tier])]:
                for _ in range(r.poisson(rate)):
                    d = _cal_idx(f"{year}-01-01") + int(r.integers(0, 260))
                    if a <= d <= b:
                        rows.append(dict(firm_id=row.firm_id, d=d, event_type=typ))
        if row.acq_year:
            d = int(b - r.integers(60, 130))
            rows.append(dict(firm_id=row.firm_id, d=d, event_type="merger or acquisition"))
    return pd.DataFrame(rows)


def simulate_prices(r, firms, fin, fx, mkt, pharma_factor, ev, events, inject=False):
    """Daily local-currency prices. Returns (daily frame, {event row: MV_usd day -1}, fiscal-year-end prices).

    The same seed stream is used in both passes, so the second pass differs from the first only by the
    injected event reactions (keeps MV at day -1 essentially unchanged)."""
    rs = np.random.default_rng(SEED + 17)  # dedicated stream: identical noise in both passes
    out, ev_mv, fin_price = [], {}, {}
    for _, row in firms.iterrows():
        fid = row.firm_id
        P = TIER[row.tier]
        a, b = int(row.list_start), int(row.list_end)
        n = b - a + 1
        beta = float(row.beta_i)
        lam_ph = rs.normal(0.5, 0.15)
        sig = P["idvol"] * np.exp(rs.normal(0, 0.15))
        z = rs.normal(0, 1, n)
        e = beta * mkt[row.country][a:b + 1] + lam_ph * pharma_factor[row.country][a:b + 1] + sig * z
        # announcement shocks (earnings surprises etc.)
        fe = events[events.firm_id == fid]
        shock_sd = {"earnings": 1.5 * sig, "dividend": 0.3 * sig, "equity offering": 1.0 * sig,
                    "merger or acquisition": 2.0 * sig}
        shock_mu = {"earnings": 0.0, "dividend": 0.001, "equity offering": -0.02, "merger or acquisition": -0.005}
        for d, typ in zip(fe.d, fe.event_type):
            if a <= d <= b:
                e[d - a] += rs.normal(shock_mu[typ], shock_sd[typ])
        my_ev = ev[ev.firm_id == fid]
        if inject:
            for k, rowk in my_ev.iterrows():
                car = rowk.value_usd / rowk.mv_usd_m1
                for j, s in enumerate(SPLIT_AR):
                    if rowk.d0 + j <= b:
                        e[rowk.d0 + j - a] += s * car
        # dividends: quarterly (US), semiannual (UK, JP) or annual (continental Europe)
        dy = float(row.dy)
        ex_mask = np.zeros(n, bool)
        months = {"US": [2, 5, 8, 11], "UK": [5, 10], "JP": [3, 9]}.get(row.country, [5])
        if dy > 0:
            for year in range(1990, 2002):
                for m in months:
                    d = _cal_idx(f"{year}-{m:02d}-10") + int(rs.integers(0, 8))
                    if a < d <= b:
                        ex_mask[d - a] = True
        dq = np.where(ex_mask, dy / len(months), 0.0)  # each payment is a fixed share of the price
        # anchors: fiscal-year-end prices implied by market value targets
        ff = fin[fin.firm_id == fid].sort_values("fyear")
        unit = 100.0 if row.country == "UK" else 1.0  # U.K. prices are quoted in pence
        anchors = []
        for _, fr in ff.iterrows():
            i1 = int(fr.idx_end)
            if a < i1 <= b:
                anchors.append((i1 - a, np.log(fr.mv_usd * fr.fx_end / fr.csho * unit)))
        if not anchors:
            anchors = [(n - 1, np.log(ff.mv_usd.iloc[-1] * ff.fx_end.iloc[-1] / ff.csho.iloc[-1] * unit))]
        first_pos, first_lp = anchors[0]
        lp0 = first_lp + rs.normal(-0.03, 0.10)  # start near the first fiscal-year-end anchor
        logp = np.empty(n)
        logp[0] = lp0
        prev_pos, prev_lp = 0, lp0
        segs = anchors + ([(n - 1, None)] if anchors[-1][0] < n - 1 else [])
        drift = np.zeros(n)
        for pos, target in segs:
            if pos <= prev_pos:
                continue
            seg = slice(prev_pos + 1, pos + 1)
            base = np.log1p(e[seg] - dq[seg])
            c = 0.0 if target is None else (target - prev_lp - base.sum()) / (pos - prev_pos)
            drift[seg] = c
            logp[seg] = prev_lp + np.cumsum(base + c)
            prev_pos, prev_lp = pos, logp[pos]
        price = np.exp(logp)
        ret = e + drift  # total return of each day (before dividends are deducted from the price)
        div = np.where(ex_mask, dq * np.r_[price[0], price[:-1]], np.nan)
        # shares outstanding (thousands): fiscal-year value in force on each day
        sh = np.full(n, np.nan)
        for _, fr in ff.iterrows():
            s0 = max(int(fr.idx_end) - 260, 0) - a
            sh[max(s0, 0):max(int(fr.idx_end) - a + 1, 0)] = fr.csho * 1000
        sh = pd.Series(sh).bfill().ffill().to_numpy()
        for _, fr in ff.iterrows():
            i1 = int(fr.idx_end)
            if a <= i1 <= b:
                fin_price[(fid, int(fr.fyear))] = price[i1 - a]
        cur = row.curcd
        for k, rowk in my_ev.iterrows():
            p = rowk.d0 - 1 - a
            ev_mv[k] = price[p] * sh[p] / 1000 / unit / fx[cur][rowk.d0 - 1]
        out.append(pd.DataFrame({"firm_id": fid, "pos": np.arange(a, b + 1), "prc": price,
                                 "divamt": div, "shrout": sh, "ret_true": ret}))
    return pd.concat(out, ignore_index=True), ev_mv, fin_price


# --------------------------------------------------------------------------- #
# 5. Assemble the delivered files (quirks are added here)
# --------------------------------------------------------------------------- #


def assemble(r, firms, fin, fy, fx, mkt, pharma_idx, appr, ev, pats, hist, appr_ndc, rates, spreads,
             events, daily, fin_price, cov_start, adv_firms, adv_start, ad_ratio, drop_fy):
    F = firms.set_index("firm_id")

    # ---- sponsor names and the ownership link table ----
    link = []
    sponsors_of: dict[int, list[str]] = {}
    sub_no = iter(range(1, 400))
    for fid in F.index:
        name = F.loc[fid, "conm"]
        names = [name]
        if F.loc[fid, "tier"] in ("L", "M") and r.random() < 0.6:
            names.append(f"{name} Pharmaceuticals Inc")
        if F.loc[fid, "tier"] == "L" and r.random() < 0.6:
            names.append(f"Subsidiary {next(sub_no):03d}")
        sponsors_of[fid] = names
        status = F.loc[fid, "status"]
        for s in names:
            link.append(dict(sponsor_name=s, parent_name=name, firm_id=fid,
                             ownership_type="independent public company", parent_status=status,
                             notes=F.loc[fid, "note"]))
    # non-sample sponsors (Table 3)
    other = []  # (sponsor_name, n_bt, n_incr_rate, last_year, ownership, status, notes, firm_id)
    pid = iter(range(101, 400))
    for k in DIVISION_BT:
        p = next(pid)
        other.append((f"Company {p:03d} Pharma Division", k, 2.0, 2000, "division of diversified company",
                      "active through 2000", f"pharmaceutical division of Company {p:03d}", f"Company {p:03d}"))
    for y, k in ACQUIRED_NODATA_BT:
        p = next(pid)
        other.append((f"Company {p:03d}", k, 9.0, y, "independent public company", f"acquired {y}",
                      "", f"Company {p:03d}"))
    for k in r.multinomial(N_PRIVATE_BT - 22, np.ones(22) / 22) + 1:
        p = next(pid)
        other.append((f"Company {p:03d}", int(k), 0.8, 2000, "private company", "active through 2000", "",
                      f"Company {p:03d}"))
    for k in r.multinomial(N_PUBLIC_NODATA_BT - 26, np.ones(26) / 26) + 1:
        p = next(pid)
        other.append((f"Company {p:03d}", int(k), 1.0, 2000, "independent public company",
                      "active through 2000", "", f"Company {p:03d}"))
    sample_names = list(F.conm)
    for j in range(N_JV):
        p = next(pid)
        partner = sample_names[int(r.integers(len(sample_names)))]
        other.append((f"Joint Venture {j + 1:02d}", 1, 0.2, 2000, "joint venture", "active through 2000",
                      f"owned by {partner} and Company {p:03d}", f"Joint Venture {j + 1:02d}"))
    for _ in range(30):
        p = next(pid)
        own = r.choice(["private company", "independent public company"])
        other.append((f"Company {p:03d}", 0, 3.0, 2000, own, "active through 2000", "", f"Company {p:03d}"))
    for s, _k, _rate, last, own, status, notes, parent in other:
        link.append(dict(sponsor_name=s, parent_name=parent, firm_id=np.nan, ownership_type=own,
                         parent_status=status, notes=notes))
    link = pd.DataFrame(link)
    link["firm_id"] = link.firm_id.astype("Int64")  # empty (not 0) for owners without data

    # ---- approvals census (sample firms + everybody else, plus out-of-window rows) ----
    def chem_for(kind, n):
        if kind in ("RI", "TB"):
            return np.ones(n, int)
        if kind == "MB":
            return r.choice([2, 3, 4, 5, 6], size=n, p=[0.10, 0.30, 0.20, 0.15, 0.25])
        return r.choice([2, 3, 4, 5, 6, 7], size=n, p=[0.04, 0.30, 0.10, 0.40, 0.12, 0.04])

    rec = appr.copy()
    rec["sponsor_name"] = [sponsors_of[a][int(r.integers(len(sponsors_of[a])))] for a in rec.firm_id]
    rec["sample"] = 1
    extra = []
    allw = CAT_BASE * np.array([BT_TILT.get(c, 1.0) for c in CAT_NAMES])
    allw = allw / allw.sum()
    for s, k, rate, last, own, status, notes, parent in other:
        yrs = np.arange(CENSUS_START, min(last, CENSUS_END) + 1)
        for y in r.choice(yrs, size=k):
            days = np.flatnonzero(CAL_YEAR == y)
            if last == y:
                days = days[: len(days) // 3]
            typ = r.choice(["MB", "TB", "RI"], p=[0.16, 0.48, 0.36])
            extra.append(dict(sponsor_name=s, d=int(r.choice(days)), kind=typ, cat=int(r.choice(21, p=allw))))
        for y in yrs:
            for _ in range(r.poisson(rate * (0.4 if last == y else 1.0))):
                days = np.flatnonzero(CAL_YEAR == y)
                extra.append(dict(sponsor_name=s, d=int(r.choice(days)), kind="INC", cat=int(r.choice(21, p=CAT_BASE))))
    # out-of-window records the census filter must remove (Oct-Dec 1990 and Jan-Mar 2001)
    oow = []
    lo_days = np.flatnonzero((CAL >= pd.Timestamp("1990-10-01")) & (CAL <= pd.Timestamp("1990-12-31")))
    hi_days = np.flatnonzero(CAL >= pd.Timestamp("2001-01-01"))
    for fid in F.index:
        rate = rec[(rec.firm_id == fid)].shape[0] / 10 / 4
        for days in (lo_days, hi_days):
            if (days[0] < F.loc[fid, "list_start"]) or (days[-1] > F.loc[fid, "list_end"]):
                continue
            for _ in range(r.poisson(rate)):
                kind = "INC" if r.random() > 0.07 else r.choice(["TB", "RI", "MB"])
                oow.append(dict(firm_id=fid, sponsor_name=sponsors_of[fid][0], d=int(r.choice(days)), kind=kind,
                                cat=int(r.choice(21, p=CAT_BASE))))
    extra = pd.DataFrame(extra)
    extra["firm_id"], extra["sample"] = np.nan, 0
    oow = pd.DataFrame(oow)
    oow["sample"] = 0
    allr = pd.concat([rec[["firm_id", "sponsor_name", "d", "kind", "cat", "sample", "licensed", "university"]],
                      extra, oow], ignore_index=True)
    allr["chem_type_code"] = 0
    for kind in ["RI", "TB", "MB", "INC"]:
        m = allr.kind == kind
        allr.loc[m, "chem_type_code"] = chem_for(kind, int(m.sum()))
    allr["review_class"] = np.where(allr.kind.isin(["RI", "MB"]), "P", "S")
    subs = [CATEGORIES[CAT_NAMES[c]][1] for c in allr.cat]
    allr["drug_class"] = [f"{CAT_NAMES[c]}; {s[int(r.integers(len(s)))]}" for c, s in zip(allr.cat, subs)]
    allr["approval_date"] = [_iso(CAL[d]) for d in allr.d]
    perm = r.permutation(len(allr))
    allr["appl_no"] = [f"NDA-9{k:05d}" for k in r.choice(np.arange(10000, 99999), len(allr), replace=False)]
    allr["drug_label"] = [f"DRG-{k:05d}" for k in perm + 1]
    allr = allr.sort_values(["approval_date", "appl_no"]).reset_index(drop=True)
    allr["approval_id"] = [f"AP{k:05d}" for k in range(1, len(allr) + 1)]
    approvals = allr[["approval_id", "appl_no", "approval_date", "sponsor_name", "drug_label",
                      "chem_type_code", "review_class", "drug_class"]]

    # map the event table to appl_no (sample breakthroughs)
    s_rows = allr[(allr["sample"] == 1)]
    ev_key = s_rows[s_rows.kind != "INC"].set_index(["firm_id", "d"])
    ev["appl_no"] = [ev_key.loc[(a, d), "appl_no"] for a, d in zip(ev.firm_id, ev.d)]

    # ---- originator records (Pharmaprojects / Pink Sheet / trade press) ----
    univ = [f"University {k:02d}" for k in range(1, 13)]
    outside = [f"Company {k:03d}" for k in range(400, 470)]
    nonsample_parents = [o[7] for o in other if o[4] != "joint venture"]
    orig = []
    pool = s_rows[(s_rows.kind != "INC") | (r.random(len(s_rows)) < 0.35)]
    for _, row in pool.iterrows():
        fid = int(row.firm_id)
        parent = F.loc[fid, "conm"]
        if row.licensed == 1:
            if row.university == 1:
                name, typ = univ[int(r.integers(len(univ)))], "university"
            else:
                u = r.random()
                if u < 0.3:
                    name = r.choice([n for n in sample_names if n != parent])
                elif u < 0.6:
                    name = r.choice(nonsample_parents)
                else:
                    name = r.choice(outside)
                typ = "company"
        else:
            subs_ = [s for s in sponsors_of[fid] if s.startswith("Subsidiary")]
            name = subs_[0] if subs_ and r.random() < 0.25 else parent
            typ = "company"
        orig.append(dict(appl_no=row.appl_no, drug_label=row.drug_label, originator_name=name,
                         originator_type=typ, info_source=r.choice(["Pharmaprojects", "Pink Sheet", "trade press"],
                                                                   p=[0.6, 0.25, 0.15])))
    originators = pd.DataFrame(orig).sort_values("appl_no").reset_index(drop=True)

    # ---- firm header ----
    header = pd.DataFrame({
        "firm_id": firms.firm_id, "conm": firms.conm, "hq_country": firms.country.map(COUNTRY_NAME),
        "stock_market": firms.country, "firm_type": firms.firm_type,
        "sec_source": firms.sec_source, "sec_id": firms.sec_id,
        "listing_start": [_iso(CAL[a]) for a in firms.list_start],
        "delisting_date": [_iso(CAL[b]) if acq else "" for b, acq in zip(firms.list_end, firms.acq_year)],
        "status_2000": firms.status, "notes": firms.note,
    }).sort_values("firm_id").reset_index(drop=True)

    # ---- financials (local currency, fiscal years; with the paper's missing data) ----
    fn = fin.copy()
    acq = {fid: int(F.loc[fid, "acq_year"]) for fid in F.index if F.loc[fid, "acq_year"]}
    fn = fn[[not (a in acq and y >= acq[a]) for a, y in zip(fn.firm_id, fn.fyear)]].copy()
    fn["curcd"] = fn.firm_id.map(F.curcd)
    fx_av, fx_end = fn.fx_avg, fn.fx_end
    fn["sale"] = fn.sale_usd * fx_av
    fn["at"] = fn.at_usd * fx_end
    fn["roa_pct"] = 100 * fn.roa
    fn["xrd"] = fn.xrd_usd * fx_av
    fn["dltt"] = fn.debt_usd * fx_end * (1 - fn.st_share)
    fn["dlc"] = fn.debt_usd * fx_end * fn.st_share
    fn["prcc_f"] = [fin_price.get((a, y), np.nan) for a, y in zip(fn.firm_id, fn.fyear)]
    fn["prc_unit"] = np.where(fn.curcd == "GBP", "GBp (pence)", fn.curcd)
    rating = {(a, y): rt for a, y, rt in zip(fy.firm_id, fy.fyear, fy.rating)}
    fn["sp_rating"] = [rating.get((a, y), letter_rating(s, r) if rt else "")
                       for a, y, s, rt in zip(fn.firm_id, fn.fyear, fn.rscore, fn.rated)]
    fn["beta_vendor"] = fn.beta
    fn["data_source"] = np.where(fn.curcd == "USD", "Compustat", "Datastream / S&P")
    fn["datadate"] = [_iso(d) for d in fn.datadate]
    # the paper's 29 events without a complete dominance measure (Table 3)
    for a, y in drop_fy:
        col = r.choice(["roa_pct", "sale", "at"], p=[0.6, 0.2, 0.2])
        fn.loc[(fn.firm_id == a) & (fn.fyear == y), col] = np.nan
    # assumed: a few further gaps in firm-years without breakthroughs
    no_bt = fn.index[[(a, y) not in set(zip(ev.firm_id, ev.year)) and y >= 1991 for a, y in zip(fn.firm_id, fn.fyear)]]
    for i in r.choice(no_bt, 8, replace=False):
        fn.loc[i, r.choice(["roa_pct", "sale", "at", "emp"])] = np.nan
    # R&D missing for a few small firm-years outside the support sample (Compustat XRD gaps)
    sm = fn.index[fn.firm_id.map(F.tier).eq("S").to_numpy()
                  & ~np.array([(a, y) in set(zip(ev.firm_id[ev.model2 == 1], ev.year[ev.model2 == 1]))
                               for a, y in zip(fn.firm_id, fn.fyear)])]
    fn.loc[r.choice(sm, 10, replace=False), "xrd"] = np.nan
    financials = fn[["firm_id", "fyear", "datadate", "curcd", "sale", "at", "roa_pct", "emp", "xrd", "dltt", "dlc",
                     "csho", "prcc_f", "prc_unit", "sp_rating", "beta_vendor", "data_source"]]
    financials = financials.sort_values(["firm_id", "fyear"]).reset_index(drop=True)

    # ---- Verispan and DTC advertising ----
    sf = fy[[cov_start[a] <= y for a, y in zip(fy.firm_id, fy.fyear)]].copy()
    salesforce = pd.DataFrame({"firm_id": sf.firm_id, "year": sf.fyear, "sales_reps": sf.reps.astype(int),
                               "calls_000": sf.calls / 1000, "detailing_usd_m": sf.det_usd})
    salesforce = salesforce.sort_values(["firm_id", "year"]).reset_index(drop=True)
    ad = fy[[a in adv_start and adv_start[a] <= y for a, y in zip(fy.firm_id, fy.fyear)]].copy()
    adv = pd.DataFrame({"firm_id": ad.firm_id, "year": ad.fyear,
                        "dtc_adv_usd_m": ad.det_usd * ad.firm_id.map(ad_ratio) * np.exp(r.normal(0, 0.15, len(ad)))})
    adv = adv.sort_values(["firm_id", "year"]).reset_index(drop=True)

    # ---- patents ----
    pats = pats.sort_values(["firm_id", "app_date"]).reset_index(drop=True)
    patents = pd.DataFrame({
        "patent_no": [f"SP{k:07d}" for k in r.choice(np.arange(1_000_000, 9_999_999), len(pats), replace=False)],
        "firm_id": pats.firm_id, "app_date": pats.app_date.dt.strftime("%Y-%m-%d"),
        "grant_date": pats.grant_date.dt.strftime("%Y-%m-%d"), "cites_received": pats.cites,
    })

    # ---- NDC products ----
    s_map = s_rows.set_index(["firm_id", "d"])
    nd = appr_ndc.merge(s_rows[["firm_id", "d", "appl_no"]], on=["firm_id", "d"], how="left")
    o_rows = allr[allr.firm_id.notna() & (allr["sample"] == 0)]
    o_ndc = o_rows[o_rows.approval_date < "1991-01-01"][["firm_id", "d", "cat", "appl_no"]].copy()
    o_ndc["mkt_date"] = CAL[o_ndc.d.values] + pd.to_timedelta(r.integers(0, 120, len(o_ndc)), unit="D")
    ndc = pd.concat([hist[["firm_id", "mkt_date", "cat", "appl_no"]], nd[["firm_id", "mkt_date", "cat", "appl_no"]],
                     o_ndc[["firm_id", "mkt_date", "cat", "appl_no"]]], ignore_index=True)
    ndc = ndc[ndc.mkt_date <= pd.Timestamp("2000-12-31")].copy()
    ndc["firm_id"] = ndc.firm_id.astype(int)
    ndc = ndc.sort_values(["firm_id", "mkt_date"]).reset_index(drop=True)
    ndc["ndc_product_id"] = [f"{50000 + int(a) % 1000 * 7:05d}-{k:04d}" for a, k in
                             zip(ndc.firm_id, ndc.groupby("firm_id").cumcount() + 1)]
    ndc_out = pd.DataFrame({"ndc_product_id": ndc.ndc_product_id, "firm_id": ndc.firm_id,
                            "marketing_start_date": ndc.mkt_date.dt.strftime("%Y-%m-%d"),
                            "ther_category": [CAT_NAMES[c] for c in ndc.cat],
                            "appl_no": ndc.appl_no.fillna("")})

    # ---- daily stock prices: event windows only ----
    keep = np.zeros(NCAL, bool)
    win = []
    for fid, grp in ev.groupby("firm_id"):
        m = np.zeros(NCAL, bool)
        for d in grp.d0:
            m[max(0, d + EVENT_WINDOW[0]):min(NCAL, d + EVENT_WINDOW[1] + 1)] = True
        win.append(pd.DataFrame({"firm_id": fid, "pos": np.flatnonzero(m)}))
    win = pd.concat(win, ignore_index=True)
    dly = daily.merge(win, on=["firm_id", "pos"], how="inner")
    # 14 events without usable price data (gaps around the event)
    for _, e in ev[ev.no_stock == 1].iterrows():
        lo, hi = e.d0 - int(r.integers(1, 4)), e.d0 + int(r.integers(2, 5))
        dly.loc[(dly.firm_id == e.firm_id) & dly.pos.between(lo, hi), "prc"] = np.nan
    dly["sec_id"] = dly.firm_id.map(F.sec_id)
    dly["curcd"] = dly.firm_id.map(F.curcd).replace({"GBP": "GBp"})
    # CRSP marks days without a closing trade by a negative bid/ask midpoint (small U.S. firms)
    small_us = dly.firm_id.map((F.tier == "S") & (F.country == "US")).to_numpy()
    neg = small_us & (r.random(len(dly)) < 0.01) & dly.prc.notna().to_numpy()
    dly.loc[neg, "prc"] = -dly.loc[neg, "prc"]
    dly["date"] = [_iso(CAL[p]) for p in dly.pos]
    daily_out = dly[["sec_id", "date", "prc", "divamt", "shrout", "curcd"]].copy()
    daily_out["shrout"] = daily_out.shrout.round(0)
    daily_out = daily_out.sort_values(["sec_id", "date"]).reset_index(drop=True)

    # ---- market indices and FX ----
    mrows = []
    for m in MARKETS:
        mrows.append(pd.DataFrame({"market": m, "date": CAL.strftime("%Y-%m-%d"), "ew_ret": mkt[m],
                                   "pharma_ret": pharma_idx[m]}))
    market = pd.concat(mrows, ignore_index=True)
    fxrows = []
    for cur in ["GBP", "JPY", "CHF", "EUR"]:
        fxrows.append(pd.DataFrame({"curcd": cur, "date": CAL.strftime("%Y-%m-%d"), "lcu_per_usd": fx[cur]}))
    fx_out = pd.concat(fxrows, ignore_index=True)

    # ---- corporate events ----
    ce = events.copy()
    ce["ann_date"] = [_iso(CAL[d]) for d in ce.d]
    corp = ce[["firm_id", "ann_date", "event_type"]].sort_values(["firm_id", "ann_date", "event_type"])
    corp = corp.drop_duplicates().reset_index(drop=True)

    return {
        "nda_pipeline_approvals.csv": approvals,
        "fda_sponsor_link.csv": link,
        "originator_records.csv": originators,
        "firm_header.csv": header,
        "firm_financials_annual.csv": financials,
        "salesforce_annual.csv": salesforce,
        "dtc_advertising_annual.csv": adv,
        "uspto_patents.csv": patents,
        "ndc_products.csv": ndc_out,
        "daily_stock_prices.csv": daily_out,
        "market_index_daily.csv": market,
        "fx_daily.csv": fx_out,
        "corporate_events.csv": corp,
        "rates_annual.csv": rates,
        "credit_spreads_annual.csv": spreads,
    }


# --------------------------------------------------------------------------- #
# 6. Codebook
# --------------------------------------------------------------------------- #

CODEBOOK = {
    "nda_pipeline_approvals.csv": {
        "description": ("One row per FDA approval of a new drug product, all sponsors, as listed in an "
                        "NDA-Pipeline-style census. Includes a few records dated just outside 1991-2000."),
        "mimics": "NDA Pipeline (F-D-C Reports) approval records, cross-checked with The Pink Sheet",
        "unit": "drug approval",
        "key": ["approval_id"],
        "columns": {
            "approval_id": "Synthetic record identifier",
            "appl_no": "Synthetic new-drug-application number (links to originator_records and ndc_products)",
            "approval_date": ("Date of final FDA approval (event day 0 of the NPV measure)", "YYYY-MM-DD"),
            "sponsor_name": "Applicant as printed in the FDA record; map to owners with fda_sponsor_link",
            "drug_label": "Synthetic product label",
            "chem_type_code": ("FDA chemical type: 1 = new molecular entity (NME); 2 = new active "
                               "ingredient; 3 = new dosage form; 4 = new combination; 5 = new formulation "
                               "or new manufacturer; 6 = new indication; 7 = drug already marketed "
                               "without an approved application", "1-7"),
            "review_class": ("FDA review priority: P = priority review (therapeutic advance), "
                             "S = standard review", "P / S"),
            "drug_class": "Therapeutic class as 'major category; indication' (21 major categories)",
        },
    },
    "fda_sponsor_link.csv": {
        "description": ("One row per sponsor name appearing in the approvals file: who owns it and "
                        "whether the owner has accounting data (firm_id)."),
        "mimics": "Ownership research on FDA sponsors (company histories, LexisNexis); Table 3 of the paper",
        "unit": "FDA sponsor name",
        "key": ["sponsor_name"],
        "columns": {
            "sponsor_name": "Applicant name exactly as in nda_pipeline_approvals",
            "parent_name": "Ultimate owner (synthetic label)",
            "firm_id": "Synthetic firm key of the owner if it has accounting data; empty otherwise",
            "ownership_type": ("Owner type", "independent public company / division of diversified "
                                             "company / private company / joint venture"),
            "parent_status": "Whether the owner was still independent in 2000 ('acquired YYYY' otherwise)",
            "notes": "Free-text notes (division owner, joint-venture partners, merger or IPO)",
        },
    },
    "originator_records.csv": {
        "description": ("One row per researched drug of a sample firm: who originally invented it. "
                        "Covers every breakthrough and about a third of the other approvals."),
        "mimics": "Pharmaprojects database, The Pink Sheet and trade-press searches",
        "unit": "drug (application)",
        "key": ["appl_no"],
        "columns": {
            "appl_no": "Synthetic application number (links to nda_pipeline_approvals)",
            "drug_label": "Synthetic product label",
            "originator_name": ("Organisation that invented the compound; may be a parent, a subsidiary "
                                "sponsor name, another company or a university"),
            "originator_type": ("Kind of originator", "company / university"),
            "info_source": ("Where the originator was found", "Pharmaprojects / Pink Sheet / trade press"),
        },
    },
    "firm_header.csv": {
        "description": "One row per sample firm (publicly traded owners of FDA sponsors with accounting data).",
        "mimics": "Compustat / Datastream company header plus CRSP and Datastream security identifiers",
        "unit": "firm",
        "key": ["firm_id"],
        "columns": {
            "firm_id": "Synthetic Compustat-style firm key (links financials, Verispan, patents, NDC, events)",
            "conm": "Synthetic company label",
            "hq_country": "Country of headquarters",
            "stock_market": ("Home stock market; use it to pick the market index",
                             "US / UK / JP / CH / DE / FR / BE"),
            "firm_type": ("Industry segment", "pharmaceutical / biotechnology"),
            "sec_source": ("Price database for the firm", "CRSP / Datastream"),
            "sec_id": "Security identifier in daily_stock_prices (CRSP PERMNO-style number or Datastream-style code)",
            "listing_start": ("First trading day in the price database", "YYYY-MM-DD"),
            "delisting_date": ("Last trading day for firms acquired before 2000 (empty otherwise)", "YYYY-MM-DD"),
            "status_2000": "Independent through 2000 or 'acquired YYYY'",
            "notes": "Initial public offering or merger that created the firm, if any",
        },
    },
    "firm_financials_annual.csv": {
        "description": ("One row per firm and fiscal year with the accounting items behind dominance, "
                        "technology support and the cost of capital. Values are in the reporting currency."),
        "mimics": "Compustat Fundamentals Annual (U.S. firms) / Datastream and Standard & Poor's (others)",
        "unit": "firm-fiscal year",
        "key": ["firm_id", "fyear"],
        "columns": {
            "firm_id": "Synthetic firm key",
            "fyear": "Fiscal year (Compustat convention: years ending January-May belong to the previous year)",
            "datadate": ("Fiscal year-end date", "YYYY-MM-DD"),
            "curcd": ("Reporting currency of the money items", "USD / GBP / JPY / CHF / EUR"),
            "sale": ("Net sales (proxy for market share, p. 90)", "millions, reporting currency"),
            "at": ("Total assets", "millions, reporting currency"),
            "roa_pct": ("Return on assets as supplied by the vendor", "percent"),
            "emp": ("Employees (robustness measure of size, p. 90)", "thousands"),
            "xrd": ("Research and development expense (missing when not reported)", "millions, reporting currency"),
            "dltt": ("Long-term debt", "millions, reporting currency"),
            "dlc": ("Debt in current liabilities", "millions, reporting currency"),
            "csho": ("Common shares outstanding", "millions"),
            "prcc_f": ("Share price at fiscal year-end (in prc_unit)", "per share"),
            "prc_unit": "Currency unit of prcc_f; U.K. prices are in pence ('GBp')",
            "sp_rating": ("Standard & Poor's long-term issuer rating (empty = not rated)", "AAA ... B-"),
            "beta_vendor": "Equity beta published by the data vendor",
            "data_source": "Vendor of the record",
        },
    },
    "salesforce_annual.csv": {
        "description": ("One row per firm and calendar year covered by the sales-force audit "
                        "(coverage is partial: not all firms and not all years)."),
        "mimics": "Verispan (Scott-Levin) pharmaceutical sales-force and detailing audit, U.S. market",
        "unit": "firm-year",
        "key": ["firm_id", "year"],
        "columns": {
            "firm_id": "Synthetic firm key",
            "year": "Calendar year",
            "sales_reps": ("Size of the sales force", "representatives"),
            "calls_000": ("Sales calls (details) made to physicians", "thousands"),
            "detailing_usd_m": ("Dollars spent on the sales force (detailing)", "USD millions"),
        },
    },
    "dtc_advertising_annual.csv": {
        "description": "One row per firm and year with direct-to-consumer advertising (16 firms only).",
        "mimics": "Schonfeld & Associates advertising data",
        "unit": "firm-year",
        "key": ["firm_id", "year"],
        "columns": {
            "firm_id": "Synthetic firm key",
            "year": "Calendar year",
            "dtc_adv_usd_m": ("Direct-to-consumer advertising expenditure", "USD millions"),
        },
    },
    "uspto_patents.csv": {
        "description": ("One row per U.S. patent granted (by end-2002) to a sample firm, dated by "
                        "application, with forward citations received by end-2002."),
        "mimics": "U.S. Patent and Trademark Office grants with citation counts (NBER-style extract)",
        "unit": "patent",
        "key": ["patent_no"],
        "columns": {
            "patent_no": "Synthetic patent number",
            "firm_id": "Synthetic firm key of the assignee (already matched)",
            "app_date": ("Application date", "YYYY-MM-DD"),
            "grant_date": ("Grant date", "YYYY-MM-DD"),
            "cites_received": ("Citations received from later patents up to 2002-12-31", "count"),
        },
    },
    "ndc_products.csv": {
        "description": ("One row per product a sample firm has listed in the National Drug Code "
                        "directory, 1970-2000, with its major therapeutic category."),
        "mimics": "FDA National Drug Code (NDC) directory, with the FOI drug database",
        "unit": "product listing",
        "key": ["ndc_product_id"],
        "columns": {
            "ndc_product_id": "Synthetic labeler-product code",
            "firm_id": "Synthetic firm key of the labeler (already matched)",
            "marketing_start_date": ("Date the product was first marketed", "YYYY-MM-DD"),
            "ther_category": "Major therapeutic category (21 categories)",
            "appl_no": "Application number for products approved since October 1990 (empty for older products)",
        },
    },
    "daily_stock_prices.csv": {
        "description": ("One row per security and trading day, only for trading days -250 to +10 around "
                        "each breakthrough approval of a sample firm. Weekdays only (no holiday calendar)."),
        "mimics": "CRSP daily stock file (U.S. firms) and Datastream daily prices (other firms)",
        "unit": "security-trading day",
        "key": ["sec_id", "date"],
        "columns": {
            "sec_id": "Security identifier (links to firm_header.sec_id)",
            "date": ("Trading day", "YYYY-MM-DD"),
            "prc": ("Closing price in curcd units; negative = bid/ask midpoint (CRSP convention); "
                    "empty = not available", "per share"),
            "divamt": ("Cash dividend per share with ex-date on this day (empty if none)", "per share"),
            "shrout": ("Shares outstanding", "thousands"),
            "curcd": ("Price currency", "USD / GBp (pence) / JPY / CHF / EUR"),
        },
    },
    "market_index_daily.csv": {
        "description": "One row per stock market and trading day with benchmark index returns.",
        "mimics": "CRSP equally weighted index (U.S.) and Datastream market and sector indices",
        "unit": "market-trading day",
        "key": ["market", "date"],
        "columns": {
            "market": ("Stock market", "US / UK / JP / CH / DE / FR / BE"),
            "date": ("Trading day", "YYYY-MM-DD"),
            "ew_ret": ("Equally weighted return of all listed stocks (dividends included)", "decimal"),
            "pharma_ret": ("Pharmaceutical sector index return (for robustness checks)", "decimal"),
        },
    },
    "fx_daily.csv": {
        "description": "One row per currency and trading day.",
        "mimics": "Datastream daily exchange rates",
        "unit": "currency-trading day",
        "key": ["curcd", "date"],
        "columns": {
            "curcd": ("Currency", "GBP / JPY / CHF / EUR"),
            "date": ("Trading day", "YYYY-MM-DD"),
            "lcu_per_usd": ("Units of the currency per 1 U.S. dollar (EUR before 1999: vendor's synthetic "
                            "euro rate)", "local currency per USD"),
        },
    },
    "corporate_events.csv": {
        "description": "One row per firm announcement of the kinds the paper screens for.",
        "mimics": "News-wire and LexisNexis search for earnings, dividend, equity-offering and M&A announcements",
        "unit": "firm announcement",
        "key": ["firm_id", "ann_date", "event_type"],
        "columns": {
            "firm_id": "Synthetic firm key",
            "ann_date": ("Announcement date (trading day)", "YYYY-MM-DD"),
            "event_type": ("Kind of announcement", "earnings / dividend / equity offering / merger or acquisition"),
        },
    },
    "rates_annual.csv": {
        "description": "One row per country and year with cost-of-capital inputs (approximate levels).",
        "mimics": "Datastream government bond yields; statutory tax tables; equity risk premium assumption",
        "unit": "country-year",
        "key": ["country", "year"],
        "columns": {
            "country": ("Country code (matches firm_header.stock_market)", "US / UK / JP / CH / DE / FR / BE"),
            "year": "Calendar year",
            "rf_pct": ("Risk-free rate: 10-year government bond yield, annual average", "percent"),
            "tax_rate_pct": ("Statutory corporate income tax rate", "percent"),
            "mrp_pct": ("Equity market risk premium used for the cost of equity (Rm - Rf)", "percent"),
        },
    },
    "credit_spreads_annual.csv": {
        "description": "One row per year and rating class: average corporate bond spread over government bonds.",
        "mimics": "Lehman Brothers Fixed Income Research corporate index spreads",
        "unit": "year-rating class",
        "key": ["year", "rating_class"],
        "columns": {
            "year": "Calendar year",
            "rating_class": ("Broad rating class (no +/- modifiers)", "AAA / AA / A / BBB / BB / B / CCC"),
            "spread_bp": ("Credit risk premium over the risk-free rate", "basis points"),
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    files = build(r)
    decimals = {
        "firm_financials_annual.csv": 3, "salesforce_annual.csv": 3, "dtc_advertising_annual.csv": 2,
        "daily_stock_prices.csv": {"prc": 4, "divamt": 4}, "market_index_daily.csv": 6, "fx_daily.csv": 5,
    }
    for name, df in files.items():
        ms.save_csv(df, DATA_DIR, name, decimals=decimals.get(name, 4))
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
