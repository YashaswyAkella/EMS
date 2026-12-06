"""
Synthetic raw data for:
    Joshi, A., & Hanssens, D. M. (2010), "The Direct and Indirect Effects of Advertising Spending on
    Firm Value," Journal of Marketing, 74(1), 20-33.

What the paper describes (paraphrased; printed page and table references):
    - Monthly advertising expenditures per firm, in $ thousands, bought from TNS Media Intelligence
      (Table 1, p. 24; p. 26)                                     -> data/tns_adspend_monthly.csv
    - CRSP monthly returns, firm size and SIC codes for the focal firms and for the pool of
      candidate matching firms behind the matched-firm return (MFR; steps 1-4, p. 23)
                                          -> data/crsp_msf.csv, data/crsp_msenames.csv, data/crsp_msedelist.csv
    - S&P 500 index from CRSP (Table 1)                             -> data/crsp_sp500_monthly.csv
    - Fama-French factors from the Kenneth French Data Library (Table 1) -> data/ff_factors_monthly.csv
    - Compustat sales, pretax profit, R&D and book equity; sales, R&D and profit exist only
      quarterly (Table 1; p. 29)                                  -> data/compustat_fundq.csv
    - CRSP-Compustat identifier link (assumed; the paper does not describe the merge) -> data/ccm_link.csv
    - Monthly Consumer Price Index used to deflate all monetary variables (p. 26; series assumed)
                                                                  -> data/cpi_monthly.csv
    - Innovation announcements found in Factiva and LexisNexis, following Sood and Tellis (2009)
      (Table 1, p. 24; p. 26)                                            -> data/news_announcements.csv
    - Mergers and acquisitions (Table 1; source not named, SDC-style assumed) -> data/sdc_ma_deals.csv

Sample in the paper (p. 25): five PC makers, monthly 1991-2005, and four sporting-goods firms, monthly
1995-2004 (180 and 120 observations, p. 29). The files deliver 1990-2005 for everybody, plus a pool of
candidate matching firms and two smaller advertisers outside the sample, so trimming to the paper's
samples is part of the exercise.

How the data are generated (all assumed, see README section 5): each focal firm has a sales trend
(knots below), an advertising budget that is a share of trend sales plus an evolving deviation that
error-corrects toward rivals, launch-related bursts and flighting. Sales respond to deviations of
advertising from budget (long-run elasticities from Table 3, p. 27). Abnormal returns respond to the
observed change in (deseasonalised) advertising, partly in the same month and mostly one month later,
with some persistence; competitors' advertising lowers the abnormal return of the smaller PC firms
(Table 5 direction, p. 28-29). Market values are bridged through Table 6 values (p. 30); annual measured
ad spend of two PC firms is bridged to Table 7 (p. 31), read in $ thousands (Table 1 units).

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

TITLE = "Joshi & Hanssens (2010), The Direct and Indirect Effects of Advertising Spending on Firm Value"
SEED = 20270502  # any fixed integer; keeps the data identical on every run
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants (paper references; everything else is marked "assumed")
# --------------------------------------------------------------------------- #
MONTHS = ms.month_ends("1988-01-31", "2006-12-31")  # latent simulation window (assumed)
DELIVER = (1990, 2005)        # years delivered in the CRSP, TNS and news extracts (assumed, wider than p. 25)
PC_SAMPLE = (1991, 2005)      # p. 25: 15 years of monthly data for the PC industry (180 obs., p. 29)
SG_SAMPLE = (1995, 2004)      # p. 25: 10 years of monthly data for sporting goods (120 obs., p. 29)

W_LAG = np.array([0.40, 0.60, 0.00])  # assumed: investors price observed ad changes partly in the month, mostly a month later (p. 27)
RHO_AB = 0.35                 # assumed: persistence of the ad-driven part of abnormal returns (gradual build-up, p. 27)
KAPPA_AD = 0.05               # assumed: monthly pull of each firm's ad level toward its rivals' (cointegration, p. 27)
PHI_AD = 0.025                # assumed: weak pull of ad spend back toward its budget (keeps ad/sales bounded)
MOM_AD = 0.30                 # assumed: momentum in monthly budget changes (campaigns ramp up over several months)
SD_FLIGHT = 0.04              # assumed: month-to-month flighting noise in measured ad spend
GAMMA_SALES = 0.5             # assumed: return response to the quarterly sales surprise (indirect route, Figure 1)
THETA_INNOV = 0.004           # assumed: return per innovation announcement (p. 24, Sood and Tellis 2009)
PSI_ACQ = -0.010              # assumed: acquirer return in an announcement month
LAUNCH_AD_BUMP = 0.04         # assumed: extra log ad spend per launch/shipment event (p. 24, Fosfuri and Giarratana)
BOOKED_AD = 0.5               # assumed: the cost a firm books for advertising is half the TNS rate-card estimate

MEDIA = [
    "Network TV", "Cable TV", "Spot TV", "Magazines", "National Newspapers", "Newspapers",
    "Network Radio", "Spot Radio", "Outdoor", "Internet",
]
# assumed media mixes (shares of measured spend); Internet appears only from 1997 onward
MEDIA_MIX = {
    "PC": [0.17, 0.08, 0.06, 0.32, 0.14, 0.12, 0.02, 0.03, 0.03, 0.03],
    "SG": [0.32, 0.19, 0.09, 0.22, 0.03, 0.05, 0.02, 0.03, 0.04, 0.01],
}

# Focal firms. Labels are synthetic. Sizes and elasticities are assumed so that they span the
# patterns the paper reports (Table 3; Figure 2): investor responses that are positive for all
# firms but weak for the largest, most diversified PC firm and for one small sporting-goods firm;
# sales responses near zero for some firms that nevertheless have investor responses.
# Anchors taken from the paper: the four sporting-goods firms sum to about $19 billion of sales
# in 2004 (p. 25) and spend about 2-3% of sales on R&D (p. 26); market values of PC-A and PC-B in 1997-2000 follow Table 6 (p. 30); their
# annual measured ad spend in 1997-2000 follows Table 7 (p. 31), read in $ thousands (Table 1 units).
FOCAL = [
    # code, industry, fiscal-year-end month, SIC,
    # sales: knots [(YYYY-MM, annual nominal sales $M)], interpolated log-linearly (assumed paths),
    # ad_sales: measured (TNS) ad spend / sales, sd of firm-specific ad shocks,
    # long-run ad elasticity of sales, direct investor effect, R&D elasticity of sales, R&D/sales,
    # gross margin, other SG&A/sales, dividend yield, market-to-book at start, idiosyncratic monthly
    # return sd, market-value knots [(YYYY-MM, $M)], first month listed, first year advertised,
    # ad_knots: annual measured ad spend ($ thousands, nominal) the series is bridged to
    dict(code="PC-A", ind="PC", fyr=9, sic=3571,
         sales=[("1988-06", 3500), ("1992-06", 6500), ("1995-06", 9500), ("1998-06", 6500), ("2000-06", 7500),
                ("2002-06", 6000), ("2005-12", 11000)],
         ad_sales=.065, asd=.40, e_ad=.22, B=.26, e_rd=.00, rd=.06, gm=.31, sga=.11, dy=.000, mbr=2.0,
         isd=.080, mv=[("1990-01", 4500), ("1995-12", 4000), ("1997-12", 1500), ("1998-12", 3700),
                       ("1999-12", 12700), ("2000-12", 3700), ("2005-12", 15000)], entry="1985-01", ad_from=1988,
         ad_knots={1997: 406760, 1998: 676570, 1999: 400530, 2000: 1203630}),
    dict(code="PC-B", ind="PC", fyr=12, sic=3571,
         sales=[("1988-06", 2500), ("1992-06", 5000), ("1995-06", 13000), ("1998-06", 28000), ("2000-06", 36000),
                ("2005-12", 38000)],
         ad_sales=.035, asd=.32, e_ad=.11, B=.30, e_rd=.20, rd=.04, gm=.25, sga=.11, dy=.000, mbr=2.5,
         isd=.070, mv=[("1990-01", 4000), ("1994-12", 10000), ("1997-12", 35600), ("1998-12", 57800),
                       ("1999-12", 36600), ("2000-12", 19800), ("2005-12", 22000)], entry="1985-01", ad_from=1988,
         ad_knots={1997: 923330, 1998: 720582, 1999: 1204020, 2000: 1163920}),
    dict(code="PC-C", ind="PC", fyr=1, sic=3571,
         sales=[("1988-06", 200), ("1992-06", 1500), ("1995-06", 4500), ("2000-06", 24000), ("2005-12", 48000)],
         ad_sales=.015, asd=.45, e_ad=.015, B=.34, e_rd=.12, rd=.015, gm=.21, sga=.09, dy=.000, mbr=3.0,
         isd=.085, mv=[("1990-01", 500), ("1995-12", 5000), ("1999-12", 40000), ("2002-12", 30000),
                       ("2005-12", 35000)], entry="1988-06", ad_from=1988),
    dict(code="PC-D", ind="PC", fyr=10, sic=3571,
         sales=[("1988-06", 9000), ("1995-06", 28000), ("2000-06", 45000), ("2002-06", 52000), ("2005-12", 80000)],
         ad_sales=.015, asd=.38, e_ad=.013, B=.29, e_rd=.00, rd=.065, gm=.32, sga=.17, dy=.015, mbr=1.6,
         isd=.060, mv=[("1990-01", 10000), ("1995-12", 40000), ("1999-12", 110000), ("2002-12", 50000),
                       ("2005-12", 75000)], entry="1985-01", ad_from=1988),
    dict(code="PC-E", ind="PC", fyr=12, sic=3571,
         sales=[("1988-06", 55000), ("1993-06", 58000), ("2000-06", 82000), ("2005-12", 88000)],
         ad_sales=.010, asd=.25, e_ad=.15, B=.02, e_rd=.08, rd=.065, gm=.40, sga=.22, dy=.030, mbr=1.8,
         isd=.050, mv=[("1990-01", 60000), ("1993-06", 30000), ("1997-12", 95000), ("1999-12", 180000),
                       ("2002-12", 130000), ("2005-12", 130000)], entry="1985-01", ad_from=1988),
    dict(code="SG-A", ind="SG", fyr=5, sic=3021,
         sales=[("1988-06", 1100), ("1992-06", 3200), ("1997-06", 8500), ("1999-06", 8300), ("2004-12", 12600),
                ("2006-06", 13000)],
         ad_sales=.050, asd=.40, e_ad=.085, B=.25, e_rd=.20, rd=.025, gm=.41, sga=.22, dy=.012, mbr=3.0,
         isd=.060, mv=[("1990-01", 3000), ("1997-01", 18000), ("1999-12", 12000), ("2004-12", 22000),
                       ("2005-12", 21000)], entry="1985-01", ad_from=1988),
    dict(code="SG-B", ind="SG", fyr=12, sic=3021,
         sales=[("1988-06", 1700), ("1992-06", 2900), ("1996-06", 3400), ("1999-06", 2800), ("2004-06", 4600),
                ("2006-06", 4600)],
         ad_sales=.060, asd=.35, e_ad=.11, B=.28, e_rd=.10, rd=.022, gm=.38, sga=.24, dy=.010, mbr=3.0,
         isd=.070, mv=[("1990-01", 1600), ("1995-12", 3000), ("1999-06", 900), ("2004-12", 2600),
                       ("2005-12", 2800)], entry="1985-01", ad_from=1988),
    dict(code="SG-C", ind="SG", fyr=12, sic=3149,
         sales=[("1988-06", 130), ("1995-06", 110), ("2000-06", 280), ("2004-06", 600), ("2006-06", 600)],
         ad_sales=.060, asd=.55, e_ad=.096, B=.02, e_rd=.00, rd=.020, gm=.42, sga=.22, dy=.005, mbr=2.5,
         isd=.090, mv=[("1990-01", 150), ("1995-01", 70), ("1999-12", 350), ("2004-12", 1000),
                       ("2005-12", 900)], entry="1987-03", ad_from=1988),
    dict(code="SG-D", ind="SG", fyr=12, sic=3021,
         sales=[("1992-01", 110), ("1995-06", 130), ("2000-06", 800), ("2004-06", 1200), ("2006-06", 1150)],
         ad_sales=.055, asd=.50, e_ad=.107, B=.36, e_rd=.00, rd=.020, gm=.40, sga=.25, dy=.000, mbr=2.5,
         isd=.085, mv=[("1993-06", 200), ("1995-01", 250), ("1999-12", 700), ("2004-12", 900),
                       ("2005-12", 950)], entry="1993-06", ad_from=1992),
]
# assumed: competitor ad news lowers the abnormal return of the smaller PC firms (direction from
# Table 5 and p. 28-29); key = (affected firm, advertiser)
CROSS = {("PC-A", "PC-B"): -.10, ("PC-A", "PC-C"): -.10, ("PC-A", "PC-D"): -.08,
         ("PC-B", "PC-A"): -.08, ("PC-B", "PC-C"): -.09, ("PC-B", "PC-D"): -.08,
         ("PC-C", "PC-A"): -.08, ("PC-C", "PC-B"): -.08}

# Candidate matching firms (assumed universe): {SIC: (n firms, median MV $M, log-sd)}
CAND_PC = {3571: (10, 400, 1.3), 3572: (5, 600, 1.1), 3575: (2, 200, .8), 3576: (6, 800, 1.3),
           3577: (7, 600, 1.2), 3578: (2, 900, .7), 3579: (3, 700, .9), 3523: (2, 2500, .6),
           3531: (2, 3000, .6), 3533: (3, 1500, .8), 3541: (2, 400, .6), 3555: (1, 300, .5),
           3559: (3, 400, .8), 3561: (3, 1500, 1.0), 3562: (2, 1200, .7), 3585: (3, 2000, .8), 3590: (2, 300, .7)}
CAND_SG = {3021: (6, 300, 1.0), 3143: (5, 400, 1.0), 3144: (4, 250, .8), 3149: (6, 200, .9),
           3111: (2, 200, .6), 3161: (3, 300, .8), 3171: (4, 500, 1.0), 3199: (3, 150, .7),
           3011: (3, 2000, .8), 3052: (3, 800, .8), 3053: (2, 800, .7), 3069: (5, 600, 1.1),
           3081: (3, 1200, 1.0), 3086: (5, 500, 1.0), 3089: (5, 1500, 1.1)}
# assumed: a ladder of large firms so that the largest focal firms can be matched at a coarser SIC level
LARGE = [  # sic, MV knots
    (3511, [("1990-01", 50000), ("1997-12", 110000), ("1999-12", 220000), ("2002-12", 120000), ("2005-12", 150000)]),
    (3576, [("1990-01", 1500), ("1995-12", 30000), ("2000-03", 250000), ("2002-09", 70000), ("2005-12", 110000)]),
    (3577, [("1990-01", 8000), ("1999-12", 60000), ("2002-12", 30000), ("2005-12", 40000)]),
    (3577, [("1990-01", 15000), ("1995-12", 60000), ("1999-12", 160000), ("2002-12", 70000), ("2005-12", 90000)]),
    (3531, [("1990-01", 6000), ("1998-12", 20000), ("2005-12", 30000)]),
    (3523, [("1990-01", 4000), ("2000-12", 12000), ("2005-12", 20000)]),
    (3572, [("1990-01", 3000), ("2000-06", 90000), ("2002-12", 25000), ("2005-12", 30000)]),
    (3089, [("1990-01", 5000), ("1997-12", 14000), ("2005-12", 16000)]),
    (3011, [("1990-01", 4000), ("1997-12", 9000), ("2003-03", 1500), ("2005-12", 3000)]),
    (3143, [("1990-01", 800), ("1998-12", 2500), ("2005-12", 4000)]),
    (3561, [("1990-01", 30000), ("1996-12", 60000), ("2000-06", 120000), ("2005-12", 90000)]),
    (3069, [("1990-01", 2500), ("1997-06", 9000), ("2005-12", 7000)]),
    (3585, [("1990-01", 40000), ("1995-12", 70000), ("1999-12", 150000), ("2002-12", 90000), ("2005-12", 120000)]),
]

AD_SEASON = {  # assumed monthly seasonal deviations of log ad spend (Jan..Dec)
    "PC": np.array([-.30, -.15, .00, -.05, -.10, -.10, -.10, .15, .20, .05, .30, .10]),
    "SG": np.array([-.25, .00, .15, .15, .10, .05, -.10, .10, -.05, -.15, .00, .00]),
}
SALES_SEASON = {  # assumed monthly seasonal deviations of log sales (Jan..Dec)
    "PC": np.array([-.08, -.10, .00, -.05, -.05, .02, -.04, .00, .06, .02, .06, .16]),
    "SG": np.array([-.05, .00, .06, .04, .04, .03, .00, .03, -.02, -.05, -.06, -.02]),
}


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
T = len(MONTHS)
YR = MONTHS.year.values
MO = MONTHS.month.values


def tix(ym: str) -> int:
    """Index of a 'YYYY-MM' month in MONTHS (clipped to the simulation window)."""
    y, m = int(ym[:4]), int(ym[5:7])
    return int(np.clip((y - MONTHS[0].year) * 12 + (m - MONTHS[0].month), 0, T - 1))


def last_trading_day(d: pd.Timestamp) -> pd.Timestamp:
    """Month-end moved back to Friday when it falls on a weekend (holidays ignored)."""
    wd = d.weekday()
    return d - pd.Timedelta(days=max(0, wd - 4))


def iso(d) -> str:
    return pd.Timestamp(d).strftime("%Y-%m-%d")


def knot_path(knots: list[tuple[str, float]]) -> np.ndarray:
    """Log-linear interpolation of a level through (YYYY-MM, value) knots, flat outside the knots."""
    return np.interp(np.arange(T), [tix(k) for k, _ in knots], np.log([v for _, v in knots]))


def bridge(log_mv: np.ndarray, knots: list[tuple[str, float]], start: int) -> np.ndarray:
    """Piecewise-linear log adjustment so that the value path passes through the knots."""
    idx = np.array([max(tix(k), start) for k, _ in knots])
    gaps = np.log([v for _, v in knots]) - log_mv[idx]
    adj = np.interp(np.arange(T), idx, gaps)
    adj[: idx[0]] = gaps[0]
    return adj


# --------------------------------------------------------------------------- #
# 2. Build the raw tables
# --------------------------------------------------------------------------- #
def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    # ---- macro series: CPI, risk-free rate, Fama-French factors, S&P 500 (all synthetic) ----
    cpi_season = np.array([.25, .35, .35, .25, .15, .15, .10, .15, .20, .20, .00, -.10]) / 100
    cpi = 115.0 * np.exp(np.cumsum(0.0005 + cpi_season[MO - 1] + r.normal(0, 0.0012, T)))
    rf_knots = [("1988-01", .60), ("1990-12", .60), ("1992-06", .30), ("1994-01", .25), ("1995-01", .45),
                ("2000-12", .45), ("2001-12", .15), ("2003-12", .08), ("2005-12", .32), ("2006-12", .40)]
    rf = np.interp(np.arange(T), [tix(k) for k, _ in rf_knots], [v for _, v in rf_knots]) + r.normal(0, .015, T)
    rf = np.round(np.clip(rf, 0.01, None), 2)
    mkt_mean = np.full(T, 0.6)
    mkt_mean[(YR >= 1995) & (YR <= 1999)] = 1.4
    mkt_mean[(MONTHS >= "2000-03-01") & (MONTHS <= "2002-09-30")] = -1.3
    mktrf = mkt_mean + r.normal(0, 4.2, T)
    mktrf[tix("1998-08")] -= 14.0
    mktrf[tix("2002-07")] -= 7.0
    smb = 0.15 + r.normal(0, 3.2, T)
    hml_mean = np.full(T, 0.4)
    hml_mean[(MONTHS >= "1998-06-01") & (MONTHS <= "2000-02-29")] = -1.8
    hml_mean[(MONTHS >= "2000-03-01") & (MONTHS <= "2001-12-31")] = 1.8
    hml = hml_mean + r.normal(0, 3.0, T)
    mktrf, smb, hml = np.round(mktrf, 2), np.round(smb, 2), np.round(hml, 2)
    sprtrn = (mktrf + rf) / 100 - 0.0030 + r.normal(0, 0.006, T)  # price-only index return
    spindx = 250.0 * np.cumprod(1 + sprtrn)

    # ---- industry return components (4-, 3- and 2-digit SIC), tech-bubble drift for SIC 357 ----
    all_sics = sorted({f["sic"] for f in FOCAL} | set(CAND_PC) | set(CAND_SG) | {s for s, _ in LARGE} | {3570})
    ind4 = {s: r.normal(0, .020, T) for s in all_sics}
    ind3 = {s: r.normal(0, .015, T) for s in sorted({s // 10 for s in all_sics})}
    ind2 = {s: r.normal(0, .012, T) for s in sorted({s // 100 for s in all_sics})}
    bubble = np.zeros(T)
    bubble[(MONTHS >= "1995-06-01") & (MONTHS <= "2000-02-29")] = .015
    bubble[(MONTHS >= "2000-03-01") & (MONTHS <= "2002-09-30")] = -.025
    ind3[357] = ind3[357] + bubble

    # ---- firm roster: focal firms + candidate matching firms ----
    firms = []
    for f in FOCAL:
        firms.append(dict(code=f["code"], focal=True, ind=f["ind"], sic_hist=[(0, f["sic"])],
                          entry=tix(f["entry"]) if f["entry"] >= "1988-01" else 0, exit=T - 1,
                          exit_kind=None, mv0=f["mv"][0][1], mbr0=f["mbr"], dy=f["dy"], isd=f["isd"],
                          knots=f["mv"]))
    large_sics = [s for s, _ in LARGE]
    for universe in (CAND_PC, CAND_SG):
        for sic, (n, med, lsd) in universe.items():
            n_large = large_sics.count(sic)
            for k in range(n):
                knots = None
                if k < n_large:
                    knots = [kn for s, kn in LARGE if s == sic][k]
                    mv0 = knots[0][1]
                else:
                    mv0 = float(med * np.exp(r.normal(0, lsd)))
                firms.append(dict(code=None, focal=False, ind="PC" if sic // 100 == 35 else "SG",
                                  sic_hist=[(0, sic)], entry=0, exit=T - 1, exit_kind=None, mv0=mv0,
                                  mbr0=float(np.exp(r.normal(np.log(2.2), .45))),
                                  dy=float(r.choice([0, 0, .01, .02, .03])) if mv0 > 500 else 0.0,
                                  isd=float(np.clip(.11 - .014 * (np.log(mv0) - 5), .04, .12)), knots=knots))
            # extra large firms whose SIC is not in the small-firm table
        for sic, kn in LARGE:
            if sic not in universe and ((sic // 100 == 35) == (universe is CAND_PC)):
                firms.append(dict(code=None, focal=False, ind="PC" if sic // 100 == 35 else "SG",
                                  sic_hist=[(0, sic)], entry=0, exit=T - 1, exit_kind=None, mv0=kn[0][1],
                                  mbr0=float(np.exp(r.normal(np.log(2.2), .35))), dy=.02,
                                  isd=float(np.clip(.11 - .014 * (np.log(kn[0][1]) - 5), .04, .12)), knots=kn))
    n_firms = len(firms)
    cand_idx = [i for i, f in enumerate(firms) if not f["focal"]]
    # assumed: listings and delistings among candidates (IPOs after 1990, mergers and failures)
    for i in cand_idx:
        f = firms[i]
        if f["knots"] is None and r.random() < .18:
            f["entry"] = int(r.integers(tix("1991-01"), tix("2001-12")))
        if f["knots"] is None and r.random() < .28:
            f["exit"] = int(r.integers(max(f["entry"] + 24, tix("1993-01")), tix("2005-06")))
            f["exit_kind"] = "merger" if r.random() < .6 else "failure"
        if r.random() < .10:  # assumed: SIC reclassification in CRSP at some point
            new = int(r.choice([s for s in all_sics if s // 100 == f["sic_hist"][0][1] // 100 and s != f["sic_hist"][0][1]]))
            f["sic_hist"].append((int(r.integers(tix("1993-01"), tix("2003-12"))), new))
    # identifiers (synthetic): shuffled so that the focal firms are not the first keys
    permno = ms.permnos(n_firms, rng_=r)
    gvkey = r.permutation(ms.gvkeys(n_firms))
    cand_no = r.permutation(np.arange(1001, 1001 + n_firms))
    for i, f in enumerate(firms):
        f["permno"], f["gvkey"] = int(permno[i]), int(gvkey[i])
        if f["focal"]:
            f["conm"] = f"FIRM {f['code']} INC"
        else:
            f["conm"] = f"FIRM {cand_no[i]} " + str(r.choice(["INC", "CORP", "CO", "HOLDINGS INC", "TECHNOLOGIES INC"]))
        logmv0 = np.log(f["mv0"])
        f["beta"] = float(np.clip(r.normal(1.25 if f["ind"] == "PC" else 1.0, .2), .4, 2.0))
        f["s"] = float(np.clip(1.2 - .25 * (logmv0 - 5), -.4, 1.4))
        f["h"] = float(np.clip(.5 - .5 * (np.log(f["mbr0"]) - .8), -.8, .8))
        # listing date: before the simulation window unless the firm lists later (assumed)
        if f["focal"]:
            spec = next(x for x in FOCAL if x["code"] == f["code"])
            f["listdt"] = f"{spec['entry']}-{int(r.integers(2, 28)):02d}"
        elif f["entry"] == 0:
            f["listdt"] = f"{int(r.integers(1972, 1988))}-{int(r.integers(1, 13)):02d}-{int(r.integers(2, 28)):02d}"
        else:
            f["listdt"] = iso(MONTHS[f["entry"]].replace(day=int(r.integers(1, 28))))

    def sic_at(f, t):
        s = f["sic_hist"][0][1]
        for t0, sc in f["sic_hist"]:
            if t >= t0:
                s = sc
        return s

    # ---- focal firms: latent monthly marketing and accounting processes ----
    focal_idx = [i for i, f in enumerate(firms) if f["focal"]]
    code_to_i = {firms[i]["code"]: i for i in focal_idx}
    nF = len(FOCAL)
    # stochastic part of each firm's log ad spend: random walks that error-correct toward the rivals'
    # average, so every series is evolving but rivals' series are cointegrated (p. 26; p. 27) while
    # their monthly changes are nearly uncorrelated (footnote 9, p. 27)
    x_ad = np.zeros((nF, T))
    for ind in ("PC", "SG"):
        ks = [k for k, f in enumerate(FOCAL) if f["ind"] == ind]
        sd = np.array([max(.06, .25 * FOCAL[k]["asd"]) for k in ks])
        eps = r.normal(0, 1, (len(ks), T)) * sd[:, None]
        u = np.zeros(len(ks))
        for t in range(1, T):
            prev = x_ad[ks, t - 1]
            rivals = (prev.sum() - prev) / (len(ks) - 1)
            u = MOM_AD * u + eps[:, t]
            x_ad[ks, t] = prev + KAPPA_AD * (rivals - prev) - PHI_AD * prev + u
    # innovation events (true counts by stage) and M&A events
    stage_p = np.array([.15, .25, .15, .30, .15])  # grant/contract, patent, preannouncement, launch, shipment
    inn_rate = {"PC-A": 2.0, "PC-B": 2.5, "PC-C": 1.8, "PC-D": 3.0, "PC-E": 4.0,
                "SG-A": 1.5, "SG-B": 1.0, "SG-C": .4, "SG-D": .7}  # assumed monthly rates
    lnA = np.zeros((nF, T)); news = np.zeros((nF, T)); lnS = np.zeros((nF, T)); lnRD = np.zeros((nF, T))
    PI = np.zeros((nF, T)); COGS = np.zeros((nF, T)); SGA = np.zeros((nF, T)); DP = np.zeros((nF, T))
    inn = np.zeros((nF, T, 5), dtype=int); sales_news = np.zeros((nF, T)); acq_ann = np.zeros((nF, T))
    deals = []
    for k, f in enumerate(FOCAL):
        ind = f["ind"]
        # deterministic sales trend: log real monthly sales ($M at start-of-window prices)
        trend = knot_path(f["sales"]) - np.log(12) - np.log(cpi / cpi[0])
        ln_s0 = trend[0]
        g_det = np.r_[0.0, np.diff(trend)]
        lam = inn_rate[f["code"]]
        counts = r.poisson(lam, T)
        for t in range(T):
            if counts[t]:
                inn[k, t] = r.multinomial(counts[t], stage_p)
        launches = inn[k, :, 3] + inn[k, :, 4]
        # M&A: announcements, completion 1-8 months later, some withdrawn (assumed)
        ann = np.where(r.random(T) < .025)[0]
        jump = np.zeros(T)
        for t in ann:
            acq_ann[k, t] = 1
            withdrawn = r.random() < .12
            eff = min(T - 1, t + int(r.integers(1, 9)))
            rel = float(r.uniform(.005, .025))
            if not withdrawn:
                jump[eff:] += np.log1p(rel)
            deals.append(dict(k=k, t_ann=int(t), t_eff=None if withdrawn else int(eff), rel=rel))
        # ad spending (log, real $K): budget (a share of trend sales) + evolving firm deviation + flighting
        planned = np.log(f["ad_sales"] * 1000) + trend  # assumed budgeting rule: a target share of sales
        flight = r.normal(0, SD_FLIGHT, T)
        # sales (log, real $M per month): random walk with drift + ad stock + R&D stock + season
        nu = r.normal(0, .010, T)
        mu = np.cumsum(g_det + nu)
        lnrd = np.log(f["rd"]) + ln_s0 + np.r_[0, mu[:-1]] + np.cumsum(r.normal(0, .01, T)) + r.normal(0, .05, T)
        rd_dev = lnrd - np.log(f["rd"]) - ln_s0 - np.r_[0, mu[:-1]]
        a = np.zeros(T); adstock = np.zeros(T); rdstock = np.zeros(T); s = np.zeros(T)
        for t in range(T):
            fb = 0.0
            if t >= 4:
                fb = .5 * ((s[t - 1] - s[t - 4]) - 3 * g_det[t])  # decision rule: ad follows recent sales growth
            a[t] = (planned[t] + x_ad[k, t] + flight[t]
                    + AD_SEASON[ind][MO[t] - 1] + LAUNCH_AD_BUMP * launches[t] + fb)
            dev = a[t] - planned[t] - AD_SEASON[ind][MO[t] - 1]
            adstock[t] = (.7 * adstock[t - 1] if t else 0) + .3 * dev
            rdstock[t] = (.9 * rdstock[t - 1] if t else 0) + .1 * rd_dev[t]
            s[t] = (ln_s0 + mu[t] + f["e_ad"] * adstock[t] + f["e_rd"] * rdstock[t]
                    + SALES_SEASON[ind][MO[t] - 1] + jump[t])
        s = s + r.normal(0, .025, T)
        # assumed: rescale the firm so that its calendar-2004 sales sit on its knot path (this pins the
        # four sporting-goods firms near the ~$19 billion 2004 total of p. 25); a constant shift in logs
        # leaves every dynamic relation unchanged
        y04 = YR == 2004
        lvl = (np.log((np.exp(knot_path(f["sales"])[y04]) / 12).sum())
               - np.log((np.exp(s[y04]) * cpi[y04] / cpi[0]).sum()))
        s, a, lnrd = s + lvl, a + lvl, lnrd + lvl
        if "ad_knots" in f:
            # bridge the measured series to the annual totals of Table 7 (a smooth budget correction
            # that leaves the sales response, which works through deviations from budget, unchanged)
            yrs = sorted(f["ad_knots"])
            mid = [tix(f"{yrs[0] - 2}-07")] + [tix(f"{y}-07") for y in yrs] + [tix(f"{yrs[-1] + 2}-07")]
            adj = np.zeros(T)
            for _ in range(8):  # fixed-point iterations so that the annual sums hit the targets
                gaps = [0.0]
                for y in yrs:
                    yy = YR == y
                    gaps.append(np.log(f["ad_knots"][y]) - np.log((np.exp(a[yy] + adj[yy]) * cpi[yy] / cpi[0]).sum()))
                adj = adj + np.interp(np.arange(T), mid, gaps + [0.0])
            a = a + adj
        lnA[k], lnS[k], lnRD[k] = a, s, lnrd
        deseason = a - AD_SEASON[ind][MO - 1]
        news[k] = np.r_[0.0, np.diff(deseason)]  # investors react to observed (deseasonalised) changes in spend
        sales_news[k] = nu + f["e_ad"] * np.diff(np.r_[0, adstock]) + f["e_rd"] * np.diff(np.r_[0, rdstock])
        # pretax profit (real $M per month)
        S = np.exp(s)
        gm = np.zeros(T); e = r.normal(0, .008, T)
        for t in range(1, T):
            gm[t] = .85 * gm[t - 1] + e[t]
        gm = f["gm"] + gm
        if f["code"] == "PC-A":  # assumed: a loss-making episode for the struggling PC firm
            gm[(MONTHS >= "1996-01-01") & (MONTHS <= "1997-09-30")] -= .10
        COGS[k] = S * (1 - gm)
        SGA[k] = S * f["sga"] * np.exp(r.normal(0, .03, T)) + BOOKED_AD * np.exp(a) / 1000
        DP[k] = S * .025
        PI[k] = S - COGS[k] - SGA[k] - np.exp(lnrd) - DP[k] + S * r.normal(0, .006, T)

    # ---- fiscal quarters and earnings report dates (needed to time the sales surprise) ----
    def fiscal_quarters(fyr: int, t_from: int, t_to: int):
        out = []
        for t in range(max(t_from, 2), t_to + 1):
            if (MO[t] - fyr) % 3 == 0:
                to_fye = (fyr - MO[t]) % 12
                fye_year = YR[min(T - 1, t + to_fye)] if t + to_fye < T else YR[t] + (1 if MO[t] > fyr else 0)
                fyearq = int(fye_year if fyr >= 6 else fye_year - 1)
                fqtr = int(((MO[t] - fyr - 1) % 12) // 3 + 1)
                out.append((t, fyearq, fqtr))
        return out

    rdq_lag = {}
    rep_month = {k: {} for k in range(nF)}  # report month index -> report date
    surprise_t = np.zeros((nF, T))
    for k, f in enumerate(FOCAL):
        for (t, fy, fq) in fiscal_quarters(f["fyr"], 0, T - 1):
            lag = int(r.integers(18, 41))  # assumed: earnings reported 18-40 days after the quarter ends
            rdq_lag[(k, t)] = lag
            rep = MONTHS[t] + pd.Timedelta(days=lag)
            t_rep = tix(f"{rep.year}-{rep.month:02d}")
            if t_rep < T and (rep.year, rep.month) != (MONTHS[t].year, MONTHS[t].month):
                rep_month[k][t_rep] = rep
                surprise_t[k, t_rep] += sales_news[k, t - 2: t + 1].sum()

    # ---- abnormal returns of focal firms ----
    ab = np.zeros((nF, T))
    pers = np.zeros((nF, T))
    for k, f in enumerate(FOCAL):
        own = np.convolve(news[k], W_LAG)[:T] * f["B"]
        cross = np.zeros(T)
        for (aff, adv), c in CROSS.items():
            if aff == f["code"]:
                cross += c * np.convolve(news[FOCAL.index(next(x for x in FOCAL if x["code"] == adv))], W_LAG)[:T]
        for t in range(T):
            pers[k, t] = (RHO_AB * pers[k, t - 1] if t else 0) + own[t] + cross[t]
        n_inn = inn[k].sum(axis=1)
        ab[k] = (pers[k] + GAMMA_SALES * surprise_t[k] + THETA_INNOV * (n_inn - inn_rate[f["code"]])
                 + PSI_ACQ * acq_ann[k] + r.normal(0, f["isd"], T))

    # ---- returns, prices, market values for every firm ----
    rf_dec, mk, sm, hm = rf / 100, mktrf / 100, smb / 100, hml / 100
    div_month = np.isin(MO, [3, 6, 9, 12])
    RET = np.full((n_firms, T), np.nan); RETX = np.full((n_firms, T), np.nan)
    PRC = np.full((n_firms, T), np.nan); SHR = np.full((n_firms, T), np.nan); MV = np.full((n_firms, T), np.nan)
    for i, f in enumerate(firms):
        sic_t = np.array([sic_at(f, t) for t in range(T)])
        ind_part = np.array([ind4[sic_t[t]][t] + ind3[sic_t[t] // 10][t] + ind2[sic_t[t] // 100][t] for t in range(T)])
        sys_part = rf_dec + f["beta"] * mk + f["s"] * sm + f["h"] * hm + ind_part
        if f["focal"]:
            idio = ab[FOCAL.index(next(x for x in FOCAL if x["code"] == f["code"]))]
        else:
            idio = r.normal(0, f["isd"], T)
        divret = np.where(div_month, f["dy"] / 4, 0.0)
        # first price and drift in shares outstanding (issues net of buybacks; assumed)
        p0 = float(r.uniform(12, 60))
        sh_noise = np.exp(np.cumsum(np.where(div_month, r.normal(0.002, 0.01, T), 0.0)))
        sh_rel = np.log(sh_noise / sh_noise[f["entry"]])
        retx_raw = np.clip(sys_part + idio - divret, -0.85, None)
        lr = np.log1p(retx_raw)
        lr[: f["entry"] + 1] = 0.0
        logmv = np.log(f["mv0"]) + np.cumsum(lr)
        if f["knots"] is not None:
            adj = bridge(logmv + sh_rel, f["knots"], f["entry"])  # market value = price x shares
            lr = lr + np.r_[0, np.diff(adj)]
            lr[: f["entry"] + 1] = 0.0
            logmv = np.log(f["mv0"]) + adj[f["entry"]] + np.cumsum(lr)
        retx = np.expm1(lr)
        ret = retx + divret
        # prices, share counts and 2-for-1 splits when the price passes $120
        price_unsplit = p0 * np.exp(np.cumsum(lr) - lr[f["entry"]])
        mv = np.exp(logmv)
        shr_base = mv[f["entry"]] * 1000 / p0
        factor = np.ones(T)
        cum = 1.0
        for t in range(f["entry"], T):
            if price_unsplit[t] / cum > 120:
                cum *= 2
            factor[t] = cum
        prc = price_unsplit / factor
        shr = shr_base * factor * sh_noise / sh_noise[f["entry"]]
        live = (np.arange(T) >= f["entry"]) & (np.arange(T) <= f["exit"])
        RET[i, live], RETX[i, live] = ret[live], retx[live]
        PRC[i, live], SHR[i, live] = prc[live], shr[live]
        MV[i, live] = (prc * shr / 1000)[live]
        RET[i, f["entry"]] = np.nan  # no return in the first listed month
        RETX[i, f["entry"]] = np.nan
        f["sic_t"] = sic_t

    # ---- book equity (quarterly) for every firm ----
    BE = np.full((n_firms, T), np.nan)
    for i, f in enumerate(firms):
        be = MV[i, f["entry"]] / f["mbr0"] if not np.isnan(MV[i, f["entry"]]) else f["mv0"] / f["mbr0"]
        k = FOCAL.index(next(x for x in FOCAL if x["code"] == f["code"])) if f["focal"] else None
        for t in range(f["entry"], f["exit"] + 1):
            if k is not None:
                cpi_ratio = cpi[t] / cpi[0]
                be = be + .6 * PI[k, t] * cpi_ratio - (f["dy"] / 12) * MV[i, t] + be * r.normal(0, .002)
            elif MO[t] % 3 == 0:
                be = be * np.exp(.012 + r.normal(0, .03))
            BE[i, t] = max(be, 0.05 * MV[i, t])

    # ---------------------------------------------------------------- #
    # Deliverable tables
    # ---------------------------------------------------------------- #
    d0, d1 = tix(f"{DELIVER[0]}-01"), tix(f"{DELIVER[1]}-12")
    trade_dates = [last_trading_day(m) for m in MONTHS]

    # CRSP monthly stock file
    rows = []
    for i, f in enumerate(firms):
        lo, hi = max(f["entry"], d0), min(f["exit"], d1)
        if hi < lo:
            continue
        ts = np.arange(lo, hi + 1)
        prc = PRC[i, ts].copy()
        ret = RET[i, ts].copy()
        if not f["focal"]:
            small = MV[i, ts] < 300
            neg = small & (r.random(len(ts)) < .08)  # bid/ask average reported as a negative price
            prc[neg] = -prc[neg]
            miss = r.random(len(ts)) < .004  # missing return (e.g. trading halt)
            ret[miss] = np.nan
        rows.append(pd.DataFrame({
            "permno": f["permno"], "date": [iso(trade_dates[t]) for t in ts],
            "prc": prc, "ret": ret, "retx": np.where(np.isnan(ret), np.nan, RETX[i, ts]),
            "shrout": np.round(SHR[i, ts]).astype(int), "hsiccd": f["sic_hist"][-1][1]}))
    crsp_msf = pd.concat(rows, ignore_index=True).sort_values(["permno", "date"]).reset_index(drop=True)

    # CRSP names history (historical SIC codes)
    rows = []
    for f in firms:
        lo = max(f["entry"], d0)
        hi = min(f["exit"], d1)
        if hi < lo:
            continue
        cuts = [lo] + [t0 for t0, _ in f["sic_hist"][1:] if lo < t0 <= hi] + [hi + 1]
        exch = 3 if f["mv0"] < 1500 else 1
        for a, b in zip(cuts[:-1], cuts[1:]):
            first = a == cuts[0]
            rows.append(dict(permno=f["permno"], namedt=f["listdt"] if first else iso(MONTHS[a].replace(day=1)),
                             nameendt=iso(trade_dates[b - 1]), comnam=f["conm"], siccd=sic_at(f, a),
                             exchcd=exch, shrcd=11 if f["dy"] > 0 or f["focal"] else int(r.choice([10, 11]))))
    crsp_msenames = pd.DataFrame(rows)

    # CRSP delisting file
    rows = []
    for f in firms:
        if f["entry"] > d1:
            continue
        if f["exit_kind"] is None or f["exit"] >= d1:
            rows.append(dict(permno=f["permno"], dlstdt=iso(trade_dates[d1]), dlstcd=100, dlret=np.nan))
        else:
            nxt = MONTHS[f["exit"] + 1]
            day = int(r.integers(3, 25))
            dt = iso(pd.Timestamp(year=nxt.year, month=nxt.month, day=day))
            if f["exit_kind"] == "merger":
                rows.append(dict(permno=f["permno"], dlstdt=dt, dlstcd=int(r.choice([231, 233, 241])),
                                 dlret=float(r.uniform(.05, .35))))
            else:
                rows.append(dict(permno=f["permno"], dlstdt=dt, dlstcd=int(r.choice([550, 552, 560, 580])),
                                 dlret=float(r.uniform(-.8, -.2)) if r.random() < .6 else np.nan))
    crsp_msedelist = pd.DataFrame(rows)

    # CRSP S&P 500 index file, Fama-French factors, CPI
    span = np.arange(d0, d1 + 1)
    crsp_sp500 = pd.DataFrame({"caldt": [iso(trade_dates[t]) for t in span],
                               "spindx": spindx[span], "sprtrn": sprtrn[span]})
    ff = pd.DataFrame({"yyyymm": YR[span] * 100 + MO[span], "mktrf": mktrf[span], "smb": smb[span],
                       "hml": hml[span], "rf": rf[span]})
    cpi_tab = pd.DataFrame({"year": YR[span], "month": MO[span], "cpi_u": np.round(cpi[span], 1)})

    # Compustat quarterly fundamentals (all firms; fiscal quarters)
    rows = []
    for i, f in enumerate(firms):
        k = FOCAL.index(next(x for x in FOCAL if x["code"] == f["code"])) if f["focal"] else None
        fyr = FOCAL[k]["fyr"] if k is not None else int(r.choice([12, 12, 12, 12, 3, 6, 9, 9, 1, 5]))
        gm_c = float(r.uniform(.25, .45)); sga_c = gm_c - float(r.uniform(.02, .12))
        rd_c = float(r.uniform(.03, .12)) if f["ind"] == "PC" and f["sic_t"][0] // 10 == 357 else 0.0
        turn = float(r.uniform(.25, .45))
        lev = float(r.uniform(1.6, 2.6))  # assumed: total assets / book equity, drifting slowly
        for (t, fy, fq) in fiscal_quarters(fyr, max(f["entry"] + 2, tix("1989-01")), min(f["exit"], tix("2006-03"))):
            q = np.arange(t - 2, t + 1)
            infl = cpi[q] / cpi[0]
            if k is not None:
                sale = float((np.exp(lnS[k, q]) * infl).sum())
                cogs = float((COGS[k, q] * infl).sum()); xsga = float((SGA[k, q] * infl).sum())
                xrd = float((np.exp(lnRD[k, q]) * infl).sum()); dp = float((DP[k, q] * infl).sum())
                pi = float((PI[k, q] * infl).sum())
                if f["ind"] == "SG" and r.random() < .08:
                    xrd_out = np.nan  # assumed: R&D not reported in some quarters
                else:
                    xrd_out = xrd
                lag = rdq_lag[(k, t)]
            else:
                sale = float(BE[i, t] * turn * np.exp(r.normal(0, .08)))
                cogs = sale * (1 - gm_c); xsga = sale * sga_c * np.exp(r.normal(0, .05))
                xrd = sale * rd_c; dp = sale * .03
                pi = sale - cogs - xsga - xrd - dp + sale * r.normal(0, .04)
                xrd_out = xrd if rd_c > 0 and r.random() > .15 else np.nan
                lag = int(r.integers(20, 50))
            ceq = float(BE[i, t]) if not (k is None and r.random() < .02) else np.nan
            lev = float(np.clip(lev * np.exp(r.normal(0, .02)), 1.2, 4.0))
            rows.append(dict(gvkey=f["gvkey"], datadate=iso(MONTHS[t]), fyearq=fy, fqtr=fq, fyr=fyr,
                             conm=f["conm"], sic=f["sic_hist"][-1][1],
                             rdq=iso(MONTHS[t] + pd.Timedelta(days=lag)),
                             saleq=sale, cogsq=cogs, xsgaq=xsga, xrdq=xrd_out, dpq=dp, piq=pi,
                             ceqq=ceq, cshoq=SHR[i, t] / 1000, prccq=PRC[i, t],
                             atq=float(BE[i, t]) * lev))
    fundq = pd.DataFrame(rows).sort_values(["gvkey", "datadate"]).reset_index(drop=True)

    # CRSP-Compustat link table
    rows = []
    for f in firms:
        if f["entry"] > d1:
            continue
        rows.append(dict(gvkey=f["gvkey"], lpermno=f["permno"], linktype="LC" if r.random() < .85 else "LU",
                         linkprim="P", linkdt=f["listdt"],
                         linkenddt=iso(trade_dates[f["exit"]]) if f["exit_kind"] and f["exit"] < d1 else np.nan))
    extra = r.choice(cand_idx, size=4, replace=False)
    for j, i in enumerate(extra):  # assumed: non-researched links that should be dropped
        other = firms[int(r.choice([c for c in cand_idx if c != i]))]
        rows.append(dict(gvkey=firms[i]["gvkey"], lpermno=other["permno"], linktype="NR" if j % 2 else "NU",
                         linkprim="J", linkdt=iso(MONTHS[tix("1994-01")].replace(day=1)),
                         linkenddt=iso(trade_dates[tix("1996-12")])))
    ccm = pd.DataFrame(rows)

    # TNS-style ad spend: advertiser x brand x medium x month, $ thousands, nominal
    rows = []
    for k, f in enumerate(FOCAL):
        parent = f"Firm {f['code']} Inc"
        n_brand = 2
        brands = [f"{f['code']} corporate"] + [f"{f['code']} line {j}" for j in range(1, n_brand)]
        mix = np.array(MEDIA_MIX[f["ind"]])
        for t in range(max(d0, tix(f"{f['ad_from']}-01")), d1 + 1):
            total = float(np.exp(lnA[k, t]) * cpi[t] / cpi[0])
            if f["code"] == "SG-C" and r.random() < .04:
                continue  # assumed: a few months with no measured spend for the smallest advertiser
            m = mix.copy()
            if YR[t] < 1997:
                m[-1] = 0.0  # no tracked Internet spend before 1997 (assumed)
            else:
                m[-1] *= min(3.0, 1 + .4 * (YR[t] - 1997))
            m = r.dirichlet(80 * m / m.sum() + 1e-3)
            if YR[t] < 1997:
                m[-1] = 0.0
                m = m / m.sum()
            b = r.dirichlet(np.r_[6.0, np.full(n_brand - 1, 4.0)])
            cell = total * np.outer(b, m)
            for bi in range(n_brand):
                for mi in range(len(MEDIA)):
                    v = cell[bi, mi]
                    if v >= 1.0:  # spends below $1,000 are not reported
                        rows.append((parent, brands[bi], "Computers" if f["ind"] == "PC" else "Athletic footwear",
                                     MEDIA[mi], int(YR[t]), int(MO[t]), v))
    # assumed: the category report also lists smaller advertisers that are not in the paper's sample of
    # industry leaders (p. 25); they are candidate firms in the focal SIC codes, so they can be linked too
    for sic, cat in ((3571, "Computers"), (3149, "Athletic footwear")):
        pool = [i for i in cand_idx if firms[i]["sic_hist"][0][1] == sic and firms[i]["exit_kind"] is None
                and firms[i]["entry"] <= d0 and firms[i]["knots"] is None]
        i = int(pool[np.argmax([MV[j, d0] for j in pool])])
        parent = firms[i]["conm"].title()  # the tracking service's own spelling
        level = np.log(2.0 * MV[i, d0]) + np.cumsum(r.normal(0, .06, T))  # ~0.2% of market value per month
        ind = "PC" if sic == 3571 else "SG"
        for t in range(d0, d1 + 1):
            total = float(np.exp(level[t] + AD_SEASON[ind][MO[t] - 1] + r.normal(0, .25)) * cpi[t] / cpi[0])
            m = np.array(MEDIA_MIX[ind])
            m[-1] = 0.0 if YR[t] < 1997 else m[-1]
            m = r.dirichlet(40 * m / m.sum() + 1e-3)
            if YR[t] < 1997:
                m[-1] = 0.0
                m = m / m.sum()
            for mi in range(len(MEDIA)):
                v = total * m[mi]
                if v >= 1.0:
                    rows.append((parent, f"{parent} (all brands)", cat, MEDIA[mi], int(YR[t]), int(MO[t]), v))
    tns = pd.DataFrame(rows, columns=["parent_company", "brand", "product_category", "media_type", "year",
                                      "month", "dollars_000"])

    # Factiva / LexisNexis-style announcements
    stage_names = ["Research grant or funded contract", "Patent", "Product preannouncement",
                   "New product launch", "Initial shipment"]
    other_topics = {"Earnings": 0.0, "Management change": .15, "Litigation": .10,
                    "Advertising campaign": .25, "Other corporate news": .35}
    verbs = {"Research grant or funded contract": "receives development contract",
             "Patent": "is granted patent", "Product preannouncement": "previews upcoming product",
             "New product launch": "launches product", "Initial shipment": "begins shipping product",
             "Earnings": "reports quarterly results", "Management change": "names new executive",
             "Litigation": "faces lawsuit", "Advertising campaign": "unveils ad campaign",
             "Other corporate news": "issues corporate statement", "Mergers & acquisitions": "agrees to acquire"}
    rows = []
    ev_id = 0
    for k, f in enumerate(FOCAL):
        names = [f"Firm {f['code']} Inc.", f"Firm {f['code']}", f"FIRM {f['code']} INC"]
        i_firm = code_to_i[f["code"]]
        for t in range(max(d0, firms[i_firm]["entry"]), d1 + 1):
            events = []
            for s_i, nm in enumerate(stage_names):
                events += [nm] * int(inn[k, t, s_i])
            for nm, lam in other_topics.items():
                if lam:
                    events += [nm] * int(r.poisson(lam))
            if t in rep_month[k]:
                events.append("Earnings")
            if acq_ann[k, t]:
                events.append("Mergers & acquisitions")
            for ev in events:
                ev_id += 1
                day = rep_month[k][t].day if ev == "Earnings" else int(r.integers(1, MONTHS[t].day + 1))
                ref = f"{int(r.integers(10000, 99999))}"
                in_f = r.random() < .85
                in_l = (r.random() < .60) or not in_f
                for db, present in (("Factiva", in_f), ("LexisNexis", in_l)):
                    if present:
                        shift = int(r.integers(0, 3)) if db == "LexisNexis" else 0
                        dt = MONTHS[t].replace(day=day) + pd.Timedelta(days=shift)
                        rows.append(dict(source_db=db, pub_date=iso(dt), company=str(r.choice(names)),
                                         subject=ev, headline=f"[synthetic] {names[1]} {verbs[ev]} (ref {ref})"))
    news_tab = pd.DataFrame(rows).sort_values(["pub_date", "company", "source_db"]).reset_index(drop=True)
    news_tab.insert(0, "item_id", [f"N{j:06d}" for j in range(1, len(news_tab) + 1)])

    # SDC-style M&A deals (focal firms as acquirers)
    rows = []
    for j, dl in enumerate(sorted(deals, key=lambda x: (x["t_ann"], x["k"]))):
        f = FOCAL[dl["k"]]
        if not (d0 <= dl["t_ann"] <= d1):
            continue
        ann_day = MONTHS[dl["t_ann"]].replace(day=int(r.integers(1, 28)))
        eff = None if dl["t_eff"] is None else MONTHS[dl["t_eff"]].replace(day=int(r.integers(1, 28)))
        value = float(dl["rel"] * np.exp(lnS[dl["k"], dl["t_ann"]]) * 12 * r.uniform(.8, 2.5))
        rows.append(dict(deal_no=f"D{2000 + j:05d}", date_announced=iso(ann_day),
                         date_effective=iso(eff) if eff is not None else np.nan,
                         acquirer_name=f"Firm {f['code']} Inc", target_name=f"Target Co {int(r.integers(100, 999))}",
                         target_sic=int(f["sic"] if r.random() < .5 else r.choice([3572, 3577, 7372, 3149, 5139, 2329])),
                         deal_value_musd=value if r.random() < .65 else np.nan,
                         pct_acquired=100.0 if r.random() < .85 else float(r.integers(15, 50)),
                         status="Completed" if eff is not None else "Withdrawn"))
    sdc = pd.DataFrame(rows)

    return {
        "tns_adspend_monthly.csv": tns,
        "crsp_msf.csv": crsp_msf,
        "crsp_msenames.csv": crsp_msenames,
        "crsp_msedelist.csv": crsp_msedelist,
        "crsp_sp500_monthly.csv": crsp_sp500,
        "ff_factors_monthly.csv": ff,
        "cpi_monthly.csv": cpi_tab,
        "compustat_fundq.csv": fundq,
        "ccm_link.csv": ccm,
        "news_announcements.csv": news_tab,
        "sdc_ma_deals.csv": sdc,
    }


# --------------------------------------------------------------------------- #
# 3. Codebook (every column of every file)
# --------------------------------------------------------------------------- #
CODEBOOK = {
    "tns_adspend_monthly.csv": {
        "description": "Measured-media advertising spend by advertiser, brand, medium and month for two product "
                       "categories: the nine sample firms plus smaller advertisers (one row per reported cell; "
                       "nominal dollars).",
        "mimics": "TNS Media Intelligence monthly ad-spend extract (Table 1, p. 24; p. 26)",
        "unit": "advertiser-brand-medium-month",
        "key": ["parent_company", "brand", "media_type", "year", "month"],
        "columns": {
            "parent_company": "Advertiser name as spelled by the ad-tracking service (differs from the Compustat and CRSP spelling)",
            "brand": "Brand or product line the spend is attributed to",
            "product_category": "Product category assigned by the tracking service",
            "media_type": "Medium; Internet is tracked only from 1997",
            "year": "Calendar year",
            "month": "Calendar month (1-12)",
            "dollars_000": ("Estimated spend at rate-card prices, nominal; cells below USD 1,000 are not "
                            "reported, so a missing row means zero or unmeasured", "USD thousands"),
        },
    },
    "crsp_msf.csv": {
        "description": "Monthly stock file for the focal firms and for the pool of candidate matching firms "
                       "(1990-2005).",
        "mimics": "CRSP Monthly Stock File (msf)",
        "unit": "security-month",
        "key": ["permno", "date"],
        "columns": {
            "permno": "Synthetic CRSP permanent security number",
            "date": ("Last trading day of the month", "YYYY-MM-DD"),
            "prc": ("Month-end closing price; a negative value is a bid/ask average (no trade), use its absolute "
                    "value", "USD per share"),
            "ret": ("Holding-period return including dividends; missing in the first listed month and in a few "
                    "other months", "decimal (0.01 = 1%)"),
            "retx": ("Holding-period return excluding dividends", "decimal (0.01 = 1%)"),
            "shrout": ("Shares outstanding", "thousands of shares"),
            "hsiccd": ("Header SIC code: the security's LATEST SIC, repeated on every row (use crsp_msenames for "
                       "the SIC valid in a given month)", "SIC code"),
        },
    },
    "crsp_msenames.csv": {
        "description": "Name and classification history: one row per period over which name, SIC code and "
                       "exchange were constant.",
        "mimics": "CRSP stock names file (msenames)",
        "unit": "security-name period",
        "key": ["permno", "namedt"],
        "columns": {
            "permno": "Synthetic CRSP permanent security number",
            "namedt": ("First date the row applies (first row: listing date, may precede the extract)", "YYYY-MM-DD"),
            "nameendt": ("Last date the row applies", "YYYY-MM-DD"),
            "comnam": "Company name (synthetic)",
            "siccd": ("Historical SIC code valid between namedt and nameendt", "SIC code"),
            "exchcd": "Exchange code (1 = NYSE, 3 = Nasdaq)",
            "shrcd": "Share code (10 and 11 = ordinary common shares)",
        },
    },
    "crsp_msedelist.csv": {
        "description": "Delisting information, one row per security; code 100 means still trading at the end of "
                       "the extract.",
        "mimics": "CRSP delisting file (msedelist)",
        "unit": "security",
        "key": ["permno"],
        "columns": {
            "permno": "Synthetic CRSP permanent security number",
            "dlstdt": ("Delisting date (last date of the extract for active securities)", "YYYY-MM-DD"),
            "dlstcd": "Delisting code (100 active; 2xx merger; 5xx dropped by the exchange)",
            "dlret": ("Delisting return; missing when it could not be computed", "decimal (0.01 = 1%)"),
        },
    },
    "crsp_sp500_monthly.csv": {
        "description": "S&P 500 index level and monthly return (synthetic path).",
        "mimics": "CRSP index file, S&P 500 composite (Table 1)",
        "unit": "month",
        "key": ["caldt"],
        "columns": {
            "caldt": ("Last trading day of the month", "YYYY-MM-DD"),
            "spindx": ("Index level", "index points"),
            "sprtrn": ("Monthly index return, price only", "decimal (0.01 = 1%)"),
        },
    },
    "ff_factors_monthly.csv": {
        "description": "Fama-French three factors and the one-month risk-free rate (synthetic values).",
        "mimics": "Kenneth French Data Library, Fama/French 3 Factors, monthly (Table 1)",
        "unit": "month",
        "key": ["yyyymm"],
        "columns": {
            "yyyymm": "Year and month as one integer (e.g. 199701)",
            "mktrf": ("Market return minus the risk-free rate", "percent (1.0 = 1%)"),
            "smb": ("Small-minus-big size factor", "percent (1.0 = 1%)"),
            "hml": ("High-minus-low book-to-market factor", "percent (1.0 = 1%)"),
            "rf": ("One-month Treasury bill rate", "percent (1.0 = 1%)"),
        },
    },
    "cpi_monthly.csv": {
        "description": "Consumer Price Index used to deflate every monetary series (p. 26); synthetic level path.",
        "mimics": "BLS CPI-U, all items, not seasonally adjusted",
        "unit": "month",
        "key": ["year", "month"],
        "columns": {
            "year": "Calendar year",
            "month": "Calendar month (1-12)",
            "cpi_u": ("Index level (synthetic base)", "index"),
        },
    },
    "compustat_fundq.csv": {
        "description": "Quarterly fundamentals of the focal and candidate firms by fiscal quarter "
                       "(fiscal years end in different months).",
        "mimics": "Compustat North America Fundamentals Quarterly (fundq)",
        "unit": "firm-fiscal quarter",
        "key": ["gvkey", "datadate"],
        "columns": {
            "gvkey": "Synthetic Compustat firm key",
            "datadate": ("Fiscal quarter-end date", "YYYY-MM-DD"),
            "fyearq": "Fiscal year (Compustat convention: a fiscal year ending January-May carries the previous "
                      "calendar year)",
            "fqtr": "Fiscal quarter (1-4)",
            "fyr": "Month in which the fiscal year ends",
            "conm": "Company name (synthetic; upper case)",
            "sic": ("SIC code in the current company header", "SIC code"),
            "rdq": ("Date the quarter's results were announced", "YYYY-MM-DD"),
            "saleq": ("Net sales", "USD millions"),
            "cogsq": ("Cost of goods sold", "USD millions"),
            "xsgaq": ("Selling, general and administrative expense (includes the advertising cost the firm books)",
                      "USD millions"),
            "xrdq": ("Research and development expense; missing when not reported", "USD millions"),
            "dpq": ("Depreciation and amortisation", "USD millions"),
            "piq": ("Pretax income (negative = loss)", "USD millions"),
            "ceqq": ("Common (book) equity; occasionally missing", "USD millions"),
            "cshoq": ("Common shares outstanding", "millions of shares"),
            "prccq": ("Share price at the end of the fiscal quarter", "USD per share"),
            "atq": ("Total assets", "USD millions"),
        },
    },
    "ccm_link.csv": {
        "description": "Links Compustat gvkeys to CRSP permnos with validity dates, including link rows that "
                       "must be dropped.",
        "mimics": "CRSP/Compustat Merged link history (assumed; the paper does not describe the merge)",
        "unit": "link record",
        "key": ["gvkey", "lpermno", "linkdt"],
        "columns": {
            "gvkey": "Synthetic Compustat firm key",
            "lpermno": "Linked CRSP permno",
            "linktype": "Link type (LC and LU usable; NR and NU not researched or unusable)",
            "linkprim": "Primary-link marker (P primary; J joiner row, drop)",
            "linkdt": ("First date the link is valid", "YYYY-MM-DD"),
            "linkenddt": ("Last date the link is valid; missing = still valid", "YYYY-MM-DD"),
        },
    },
    "news_announcements.csv": {
        "description": "News items about the focal firms exported from two news databases; one event often "
                       "appears in both, with different dates and company spellings.",
        "mimics": "Factiva and LexisNexis search exports (Table 1; p. 24, after Sood and Tellis 2009)",
        "unit": "news item",
        "key": ["item_id"],
        "columns": {
            "item_id": "Row identifier of the combined export",
            "source_db": "Database the item came from",
            "pub_date": ("Publication date", "YYYY-MM-DD"),
            "company": "Company name as written in the item (several spellings per firm)",
            "subject": "Subject tag assigned by the database",
            "headline": "Synthetic headline; the 'ref' number identifies the same underlying event across databases",
        },
    },
    "sdc_ma_deals.csv": {
        "description": "Mergers and acquisitions announced by the focal firms as acquirers.",
        "mimics": "SDC Platinum M&A extract (the paper names no M&A source; assumed)",
        "unit": "deal",
        "key": ["deal_no"],
        "columns": {
            "deal_no": "Deal identifier",
            "date_announced": ("Announcement date", "YYYY-MM-DD"),
            "date_effective": ("Completion date; missing for withdrawn deals", "YYYY-MM-DD"),
            "acquirer_name": "Acquirer name (spelling as in the deal database)",
            "target_name": "Target name (synthetic)",
            "target_sic": ("Primary SIC code of the target", "SIC code"),
            "deal_value_musd": ("Transaction value; often not disclosed", "USD millions"),
            "pct_acquired": ("Share of the target acquired", "percent"),
            "status": "Deal status (Completed or Withdrawn)",
        },
    },
}

DECIMALS = {
    "tns_adspend_monthly.csv": {"dollars_000": 1},
    "crsp_msf.csv": {"prc": 4, "ret": 6, "retx": 6},
    "crsp_msedelist.csv": {"dlret": 6},
    "crsp_sp500_monthly.csv": {"spindx": 2, "sprtrn": 6},
    "ff_factors_monthly.csv": {"mktrf": 2, "smb": 2, "hml": 2, "rf": 2},
    "cpi_monthly.csv": {"cpi_u": 1},
    "compustat_fundq.csv": {"saleq": 3, "cogsq": 3, "xsgaq": 3, "xrdq": 3, "dpq": 3, "piq": 3, "ceqq": 3,
                            "cshoq": 3, "prccq": 2, "atq": 3},
    "sdc_ma_deals.csv": {"deal_value_musd": 1, "pct_acquired": 1},
}


def main() -> None:
    r = ms.rng(SEED)
    for name, df in build(r).items():
        ms.save_csv(df, DATA_DIR, name, decimals=DECIMALS.get(name, 4))
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
