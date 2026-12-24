"""
Synthetic raw data for

    Katsikeas, C. S., Morgan, N. A., Leonidou, L. C., & Hult, G. T. M. (2016).
    Assessing performance outcomes in marketing. Journal of Marketing, 80(2), 1-20.

The paper is a systematic content analysis: an issue-by-issue search of 15
marketing journals (1981-2014) yields 998 eligible empirical articles, two
coders code every article on a protocol (59 performance indicators in 14
groups plus evaluative criteria and research-scope classifiers), disagreements
are resolved with the lead investigator, and the lead investigator re-codes 30
articles. The "raw data" of such a study are the screening log, the coders'
protocol forms, the resolution log and the correlations transcribed from the
articles (Appendix D). This script builds those files.

What is calibrated (see README): journal x period counts (Appendix A), every
percentage in Tables 2-3 and Appendix B (per period, and for the top-3
journals), the intercoder agreement range, and the Appendix D correlation
summaries. Identities are synthetic: no article, author or title is real;
journal names are real categories.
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

TITLE = "Katsikeas, Morgan, Leonidou & Hult (2016), Assessing Performance Outcomes in Marketing"
SEED = 20270114
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Facts stated in the paper
# --------------------------------------------------------------------------- #
PERIOD_YEARS = {1: (1981, 1994), 2: (1995, 2004), 3: (2005, 2014)}
N_TOT = {1: 99, 2: 234, 3: 665}   # Tables 2-3 column headers
N_TOP = {1: 43, 2: 83, 3: 189}    # ... of which in JM, JMR, Marketing Science
CELLS = [(p, t) for p in (1, 2, 3) for t in (1, 0)]  # (period, top-3 journal?)

# Appendix A (counts implied by the percentages and column n's) plus ASSUMED
# traits used only to give journals a plausible flavour:
#   s = secondary/finance orientation, c = customer focus, n = new-product
#   focus, b2c = consumer-market tilt.  first_year/issues are approximate.
JOURNALS = [
    # name, abbrev, top3, (P1, P2, P3), first_year, issues, (s, c, n, b2c)
    ("Journal of Marketing", "JM", 1, (22, 52, 109), 1936, 4, (0.3, 0.3, 0.1, 0.3)),
    ("Journal of Business Research", "JBR", 0, (13, 37, 107), 1973, 12, (-0.3, 0.1, 0.0, -0.1)),
    ("Industrial Marketing Management", "IMM", 0, (5, 25, 101), 1971, 8, (-0.6, 0.2, 0.1, -1.2)),
    ("Journal of Product Innovation Management", "JPIM", 0, (7, 22, 96), 1984, 6, (-0.3, -0.3, 1.5, -0.3)),
    ("Journal of the Academy of Marketing Science", "JAMS", 0, (6, 15, 75), 1973, 4, (0.0, 0.4, 0.0, 0.1)),
    ("Journal of Marketing Research", "JMR", 1, (12, 22, 40), 1964, 4, (0.6, 0.3, 0.0, 0.5)),
    ("Marketing Science", "MKSC", 1, (9, 9, 40), 1982, 4, (1.0, 0.3, 0.0, 0.6)),
    ("International Journal of Research in Marketing", "IJRM", 0, (5, 13, 40), 1984, 4, (0.2, 0.3, 0.0, 0.3)),
    ("Journal of Retailing", "JR", 0, (10, 11, 12), 1925, 4, (0.2, 0.6, -0.3, 1.0)),
    ("Management Science", "MS", 0, (5, 12, 12), 1954, 12, (0.8, 0.0, 0.2, 0.2)),
    ("Journal of Advertising Research", "JAR", 0, (1, 7, 13), 1960, 4, (0.3, 0.5, -0.3, 0.9)),
    ("Journal of International Business Studies", "JIBS", 0, (3, 6, 8), 1970, 6, (-0.4, -0.3, 0.0, -0.6)),
    ("Journal of Advertising", "JA", 0, (1, 2, 7), 1972, 4, (0.2, 0.5, -0.3, 0.9)),
    ("Journal of Personal Selling & Sales Management", "JPSSM", 0, (0, 1, 5), 1980, 4, (-0.6, 0.2, -0.3, -0.9)),
    ("Journal of Consumer Research", "JCR", 1, (0, 0, 0), 1974, 4, (0.0, 0.0, 0.0, 0.0)),
]
JNAME = {j[1]: j[0] for j in JOURNALS}

# Table 3 (and the aspect rows of Table 2): % of articles using the measure,
# per period as (all journals, top-3 journals). '—' = 0.
# node, parent, P1, P2, P3
T3 = [
    ("CUST", None, (10.1, 9.3), (26.9, 22.9), (24.4, 24.9)),
    ("CM", "CUST", (4.0, 4.7), (17.1, 13.3), (15.3, 15.3)),
    ("CM_SAT", "CM", (2.0, 2.3), (13.2, 8.4), (10.8, 9.0)),
    ("CM_PQ", "CM", (0, 0), (2.6, 3.6), (0.9, 0.5)),
    ("CM_PV", "CM", (0, 0), (1.7, 2.4), (2.6, 3.2)),
    ("CM_AL", "CM", (0, 0), (2.1, 2.4), (2.1, 3.7)),
    ("CM_BE", "CM", (1.0, 2.3), (0.4, 0), (1.2, 0.5)),
    ("CM_OTH", "CM", (1.0, 0), (0, 0), (0.5, 0)),
    ("CB", "CUST", (5.1, 4.7), (16.7, 14.5), (11.7, 12.2)),
    ("CB_ACQ", "CB", (0, 0), (2.1, 2.4), (3.8, 2.1)),
    ("CB_RET", "CB", (3.0, 0), (12.8, 13.3), (6.6, 6.3)),
    ("CB_WOM", "CB", (2.0, 4.7), (1.7, 1.2), (1.8, 3.2)),
    ("CB_OTH", "CB", (0, 0), (1.7, 2.4), (2.9, 3.7)),
    ("CL", "CUST", (1.0, 0), (2.6, 6.0), (6.3, 6.9)),
    ("CL_SOW", "CL", (1.0, 0), (0.9, 2.4), (1.8, 1.6)),
    ("CL_PRF", "CL", (0, 0), (0.4, 1.2), (1.2, 2.1)),
    ("CL_CLV", "CL", (0, 0), (0.4, 1.2), (0.6, 1.1)),
    ("CL_OTH", "CL", (0, 0), (0.9, 1.2), (2.7, 2.1)),
    ("PM", None, (35.4, 32.6), (41.5, 36.1), (34.4, 21.2)),
    ("SAL", "PM", (9.1, 7.0), (9.4, 7.2), (7.4, 9.5)),
    ("SAL_US", "SAL", (9.1, 7.0), (6.8, 6.0), (5.4, 8.4)),
    ("SAL_USG", "SAL", (0, 0), (3.0, 1.2), (1.5, 1.1)),
    ("SAL_OTH", "SAL", (0, 0), (1.3, 0), (0.8, 0)),
    ("SHR", "PM", (25.3, 16.3), (33.3, 27.7), (28.0, 11.6)),
    ("SHR_MS", "SHR", (24.2, 16.3), (29.9, 25.3), (23.6, 10.6)),
    ("SHR_MSG", "SHR", (3.0, 2.3), (3.4, 2.4), (4.7, 1.1)),
    ("SHR_OTH", "SHR", (1.0, 0), (3.8, 3.6), (0.6, 0)),
    ("PRD", "PM", (7.1, 9.3), (12.9, 3.6), (8.3, 2.6)),
    ("PRD_PP", "PRD", (0, 0), (0.4, 1.2), (0.8, 0)),
    ("PRD_NPS", "PRD", (2.0, 2.3), (7.7, 3.6), (2.8, 1.6)),
    ("PRD_NPI", "PRD", (1.0, 0), (1.7, 0), (2.6, 1.1)),
    ("PRD_TTM", "PRD", (1.0, 2.3), (1.7, 1.2), (1.2, 0)),
    ("PRD_OTH", "PRD", (3.0, 4.7), (5.1, 1.2), (4.1, 0)),
    ("BRD", "PM", (0, 0), (0, 0), (0.3, 0)),
    ("BRD_RP", "BRD", (0, 0), (0, 0), (0.5, 0)),
    ("BRD_OTH", "BRD", (0, 0), (0, 0), (0, 0)),
    ("ACC", None, (63.6, 58.1), (68.8, 57.8), (62.0, 47.6)),
    ("REV", "ACC", (33.3, 32.6), (43.6, 32.5), (41.7, 30.7)),
    ("REV_SR", "REV", (19.2, 20.9), (24.4, 24.1), (24.8, 18.5)),
    ("REV_SRG", "REV", (11.1, 9.3), (17.5, 4.8), (17.4, 9.5)),
    ("REV_OTH", "REV", (9.1, 4.7), (8.5, 6.0), (2.7, 3.2)),
    ("PRF", "ACC", (62.6, 55.8), (57.3, 47.0), (50.5, 30.7)),
    ("PRF_PROF", "PRF", (30.3, 27.9), (36.4, 33.7), (31.7, 18.5)),
    ("PRF_PG", "PRF", (1.0, 0), (2.6, 2.4), (6.2, 2.1)),
    ("PRF_PM", "PRF", (3.0, 0), (7.7, 8.4), (6.5, 2.1)),
    ("PRF_ROI", "PRF", (22.2, 18.6), (24.8, 16.9), (15.9, 7.4)),
    ("PRF_ROA", "PRF", (16.2, 11.6), (9.0, 10.8), (11.0, 6.3)),
    ("PRF_ROE", "PRF", (4.0, 4.7), (0.9, 0), (0.9, 1.6)),
    ("PRF_ROS", "PRF", (4.0, 2.3), (7.7, 6.0), (6.3, 2.1)),
    ("PRF_ROC", "PRF", (1.0, 2.3), (0.4, 0), (0.6, 0)),
    ("PRF_OTH", "PRF", (4.0, 2.3), (3.4, 2.4), (2.4, 2.1)),
    ("CST", "ACC", (1.0, 2.3), (1.3, 0), (3.8, 3.7)),
    ("CST_CC", "CST", (0, 0), (0.9, 0), (0.9, 0.5)),
    ("CST_CR", "CST", (0, 0), (0, 0), (1.5, 0.5)),
    ("CST_OTH", "CST", (1.0, 2.3), (0.4, 0), (1.7, 2.7)),
    ("CFL", "ACC", (3.0, 0), (2.6, 1.2), (4.2, 4.8)),
    ("CFL_CF", "CFL", (3.0, 0), (2.6, 1.2), (3.5, 2.6)),
    ("CFL_CFG", "CFL", (0, 0), (0, 0), (0.2, 0.5)),
    ("CFL_CFV", "CFL", (0, 0), (0, 0), (0.8, 2.1)),
    ("CFL_OTH", "CFL", (0, 0), (0, 0), (0.7, 1.1)),
    ("FM", None, (5.1, 4.7), (9.8, 15.7), (18.3, 32.3)),
    ("RET", "FM", (5.1, 4.7), (9.8, 15.7), (17.1, 29.6)),
    ("RET_TQ", "RET", (0, 0), (2.1, 4.8), (5.1, 5.8)),
    ("RET_STAR", "RET", (1.0, 0), (3.4, 6.0), (4.5, 10.1)),
    ("RET_LTAR", "RET", (0, 0), (1.7, 1.2), (3.6, 8.5)),
    ("RET_TSR", "RET", (3.0, 2.3), (1.7, 2.4), (2.4, 5.8)),
    ("RET_MTB", "RET", (0, 0), (0.4, 1.2), (1.8, 2.1)),
    ("RET_OTH", "RET", (1.0, 2.3), (0.9, 0), (2.9, 3.7)),
    ("RSK", "FM", (0, 0), (0, 0), (2.3, 5.3)),
    ("RSK_SYS", "RSK", (0, 0), (0, 0), (1.7, 4.2)),
    ("RSK_UNS", "RSK", (0, 0), (0, 0), (0.5, 1.6)),
    ("RSK_OTH", "RSK", (0, 0), (0, 0), (1.2, 2.6)),
    ("CO", None, (9.1, 14.0), (13.7, 8.4), (13.1, 4.2)),
    ("CO_GRO", "CO", (3.0, 7.0), (5.1, 3.6), (3.6, 2.6)),
    ("CO_IMG", "CO", (2.0, 0), (2.2, 1.2), (2.0, 0)),
    ("CO_OVR", "CO", (3.0, 4.7), (6.8, 6.0), (6.0, 2.1)),
    ("CO_OTH", "CO", (2.0, 4.7), (3.8, 1.2), (3.3, 0.5)),
    ("MISC", None, (14.1, 9.3), (13.2, 9.6), (10.2, 6.9)),
]
NODES = [t[0] for t in T3]
NODE_IX = {n: i for i, n in enumerate(NODES)}
PARENT = {t[0]: t[1] for t in T3}
CHILDREN = {n: [m for m in NODES if PARENT[m] == n] for n in NODES}
LEAVES = [n for n in NODES if not CHILDREN[n]]
TOP_NODES = [n for n in NODES if PARENT[n] is None]

# Table 2 binary classifiers: P1, P2, P3 as (all, top-3) %
T2_BIN = {
    "rationale": [(12.1, 11.6), (12.4, 6.0), (8.4, 12.7)],
    "agreement": [(70.7, 79.1), (76.9, 80.7), (87.2, 90.5)],
    "ref_absolute": [(57.6, 67.4), (49.1, 49.4), (51.1, 55.6)],
    "ref_inputs": [(64.6, 55.8), (64.1, 56.6), (61.4, 52.9)],
    "ref_temporal": [(24.2, 18.6), (27.4, 15.7), (26.5, 20.1)],
    "ref_competition": [(32.3, 23.3), (41.0, 31.3), (34.6, 17.5)],
    "ref_goals": [(2.0, 4.7), (14.1, 12.0), (9.6, 4.8)],
    "ref_stockmarket": [(4.0, 0), (10.7, 18.1), (17.7, 29.6)],
    "hor_historical": [(22.2, 16.3), (22.2, 18.1), (18.6, 19.6)],
    "hor_current": [(75.8, 88.4), (84.2, 84.3), (86.6, 87.8)],
    "hor_future": [(7.1, 2.3), (13.7, 22.9), (11.4, 21.2)],
}
# Exclusive classifiers. Percentages per period (all, top-3). The published
# percentages imply smaller denominators for some cells (articles the coders
# could not classify); the bases below are the integer n's that reproduce
# every printed percentage (derived by us, see README).
T2_CONCEPT = {"cats": ["LAT", "SEP", "AGG"],
              "pct": [((36.4, 63.6, 0), (25.6, 74.4, 0)), ((59.8, 40.2, 0), (53.0, 47.0, 0)),
                      ((56.6, 43.2, 0.2), (27.0, 73.0, 0))],
              "base": [(99, 43), (234, 83), (664, 189)]}
APPB = {
    "market_context": {"cats": ["B2C", "B2B", "BOTH"],
                       "pct": [((32.1, 19.1, 48.8), (33.3, 12.1, 54.6)), ((30.7, 20.5, 48.8), (36.5, 18.9, 44.6)),
                               ((25.6, 21.7, 52.7), (40.1, 15.4, 44.5))],
                       "base": [(84, 33), (205, 74), (655, 182)]},
    "time_frame": {"cats": ["ONE-OFF", "SHORT", "LONG"],
                   "pct": [((54.7, 14.3, 31.0), (51.5, 18.2, 30.3)), ((50.9, 18.5, 30.6), (46.7, 20.0, 33.3)),
                           ((56.0, 20.2, 23.8), (30.8, 31.8, 37.4))],
                   "base": [(84, 33), (222, 75), (655, 182)]},
    "data_source": {"cats": ["PRIMARY", "SECONDARY", "BOTH"],
                    "pct": [((58.6, 40.4, 1.0), (53.5, 46.5, 0)), ((67.5, 29.5, 3.0), (62.7, 33.7, 3.6)),
                            ((61.3, 36.4, 2.3), (41.8, 57.1, 1.1))],
                    "base": [(99, 43), (234, 83), (664, 189)]},
    "assess_mode": {"cats": ["OBJECTIVE", "SUBJECTIVE", "BOTH"],
                    "pct": [((59.6, 38.4, 2.0), (67.4, 32.6, 0)), ((38.0, 57.3, 4.7), (50.6, 44.6, 4.8)),
                            ((44.2, 52.9, 2.9), (71.4, 27.5, 1.1))],
                    "base": [(99, 43), (234, 83), (665, 189)]},
}

# Indicator protocol (part 1 of the coding form): 59 indicators in 14 groups
# plus a miscellaneous code. Group sizes follow p. 7; labels follow Table 3.
GROUPS = [  # group code, protocol group label, Table 2/3 aspect, Table 3 sub-heading
    ("CM", "customer mindset", "Customer mindset", "Customer mindset"),
    ("CB", "customer behavior", "Customer behavior", "Customer behavior"),
    ("CL", "customer-level outcomes", "Customer-level performance", "Customer-level performance"),
    ("SAL", "sales", "Product-market performance", "Sales related"),
    ("SHR", "share", "Product-market performance", "Share related"),
    ("PRD", "product", "Product-market performance", "Product related"),
    ("BRD", "brand", "Product-market performance", "Brand related"),
    ("REV", "revenue", "Accounting performance", "Revenue related"),
    ("PRF", "profit", "Accounting performance", "Profit related"),
    ("CST", "cost", "Accounting performance", "Cost related"),
    ("CFL", "cash flow", "Accounting performance", "Cash flow related"),
    ("RET", "return", "Financial-market performance", "Returns based"),
    ("RSK", "risk", "Financial-market performance", "Risk based"),
    ("CO", "company", "Company (not one of the six aspects)", "Company"),
    ("MISC", "miscellaneous", "Miscellaneous (not one of the six aspects)", "Miscellaneous"),
]
INDICATOR_LABEL = {
    "CM_SAT": "Satisfaction", "CM_PQ": "Perceived quality", "CM_PV": "Perceived value",
    "CM_AL": "Attitudinal loyalty", "CM_BE": "Brand equity", "CM_OTH": "Other customer mindset",
    "CB_ACQ": "Acquisition", "CB_RET": "Retention", "CB_WOM": "Word of mouth", "CB_OTH": "Other customer behavior",
    "CL_SOW": "Share of wallet", "CL_PRF": "Customer profitability", "CL_CLV": "Customer lifetime value",
    "CL_OTH": "Other customer-level",
    "SAL_US": "Unit sales", "SAL_USG": "Unit sales growth", "SAL_OTH": "Other sales related",
    "SHR_MS": "Market share", "SHR_MSG": "Market share growth", "SHR_OTH": "Other share related",
    "PRD_PP": "Product performance", "PRD_NPS": "New product success", "PRD_NPI": "New product introduction/development",
    "PRD_TTM": "New product time to market", "PRD_OTH": "Other product related",
    "BRD_RP": "Revenue premium", "BRD_OTH": "Other brand related",
    "REV_SR": "Sales revenue", "REV_SRG": "Sales revenue growth", "REV_OTH": "Other revenue related",
    "PRF_PROF": "Profit/profitability", "PRF_PG": "Profit/profitability growth", "PRF_PM": "Profit margin",
    "PRF_ROI": "Return on investment", "PRF_ROA": "Return on assets", "PRF_ROE": "Return on equity",
    "PRF_ROS": "Return on sales", "PRF_ROC": "Return on capital", "PRF_OTH": "Other profit related",
    "CST_CC": "Cost control", "CST_CR": "Cost reduction", "CST_OTH": "Other cost related",
    "CFL_CF": "Cash flow", "CFL_CFG": "Cash flow growth", "CFL_CFV": "Cash flow volatility", "CFL_OTH": "Other cash flow",
    "RET_TQ": "Tobin's q", "RET_STAR": "Short-term abnormal stock returns", "RET_LTAR": "Long-term abnormal stock returns",
    "RET_TSR": "Total shareholder returns", "RET_MTB": "Market-to-book ratio", "RET_OTH": "Other returns based",
    "RSK_SYS": "Systematic equity risk", "RSK_UNS": "Unsystematic equity risk", "RSK_OTH": "Other risk based",
    "CO_GRO": "Company growth", "CO_IMG": "Company image/reputation", "CO_OVR": "Overall performance",
    "CO_OTH": "Other company", "MISC": "Miscellaneous (outside the 14 groups)",
}
# How measures are labelled inside articles (ASSUMED wording; objective, subjective variants)
LABELS = {
    "CM_SAT": (["customer satisfaction index (third-party survey)"],
               ["customer satisfaction (multi-item scale)", "satisfaction relative to competitors", "overall satisfaction rating"]),
    "CM_PQ": (["product quality rating (independent tests)"], ["perceived product quality", "perceived service quality"]),
    "CM_PV": ([], ["perceived value", "value for money (customer rating)"]),
    "CM_AL": ([], ["attitudinal loyalty", "repurchase intention", "commitment to the brand"]),
    "CM_BE": (["brand value estimate (third-party valuation)"], ["customer-based brand equity scale"]),
    "CM_OTH": ([], ["brand awareness", "brand attitude", "customer trust"]),
    "CB_ACQ": (["new customers acquired (company records)"], ["success in acquiring new customers"]),
    "CB_RET": (["customer retention rate (company records)", "churn rate (reversed)"],
               ["customer retention relative to competitors", "customer loyalty (self-reported behaviour)"]),
    "CB_WOM": (["referrals recorded", "online review volume"], ["word of mouth (customer survey)", "recommendation behaviour"]),
    "CB_OTH": (["purchase frequency (panel data)", "cross-buying"], ["customer complaints (manager rating)"]),
    "CL_SOW": (["share of wallet (transaction data)"], ["share of customer category spending (self-reported)"]),
    "CL_PRF": (["customer profitability (CRM data)"], ["profitability of key customers (manager rating)"]),
    "CL_CLV": (["customer lifetime value (model-based)"], []),
    "CL_OTH": (["customer equity", "revenue per customer"], ["value of customer base (manager rating)"]),
    "SAL_US": (["unit sales", "sales volume (units)"], ["sales volume relative to competitors"]),
    "SAL_USG": (["unit sales growth"], ["growth in sales volume (rating)"]),
    "SAL_OTH": (["sales penetration"], ["sales effectiveness"]),
    "SHR_MS": (["market share (value)", "market share (volume)"],
               ["market share relative to largest competitor (rating)", "market share achievement"]),
    "SHR_MSG": (["change in market share"], ["market share growth (rating)"]),
    "SHR_OTH": (["relative market share"], ["share of distribution (rating)"]),
    "PRD_PP": (["product performance index"], ["product performance (manager rating)"]),
    "PRD_NPS": (["new product sales share"], ["new product success (multi-item)", "new product performance"]),
    "PRD_NPI": (["number of new product introductions"], ["new product development output"]),
    "PRD_TTM": (["months from concept to launch"], ["speed to market (rating)"]),
    "PRD_OTH": (["patents granted"], ["product advantage", "innovation performance"]),
    "BRD_RP": (["revenue premium versus private label"], []),
    "BRD_OTH": (["price premium"], ["brand performance"]),
    "REV_SR": (["sales revenue (annual report)", "net sales"], ["sales revenue (self-reported)"]),
    "REV_SRG": (["sales growth (annual % change)"], ["sales growth relative to competitors"]),
    "REV_OTH": (["revenue per employee"], ["export sales intensity", "revenue achievement"]),
    "PRF_PROF": (["net income", "operating profit"], ["profitability (rating)", "overall profitability relative to competitors"]),
    "PRF_PG": (["profit growth"], ["profit growth (rating)"]),
    "PRF_PM": (["gross margin", "operating margin"], ["profit margin relative to competitors"]),
    "PRF_ROI": (["return on investment (accounting)"], ["ROI relative to competitors", "return on investment (rating)"]),
    "PRF_ROA": (["return on assets"], ["ROA (self-reported)"]),
    "PRF_ROE": (["return on equity"], ["ROE (self-reported)"]),
    "PRF_ROS": (["return on sales"], ["return on sales (rating)"]),
    "PRF_ROC": (["return on capital employed"], ["return on capital (rating)"]),
    "PRF_OTH": (["economic value added", "residual income"], ["financial performance (rating)"]),
    "CST_CC": (["SG&A to sales"], ["cost control effectiveness"]),
    "CST_CR": (["unit cost reduction"], ["cost reduction achieved"]),
    "CST_OTH": (["cost of goods sold ratio"], ["cost efficiency"]),
    "CFL_CF": (["operating cash flow"], ["cash flow (rating)"]),
    "CFL_CFG": (["cash flow growth"], []),
    "CFL_CFV": (["cash flow volatility"], []),
    "CFL_OTH": (["free cash flow yield"], []),
    "RET_TQ": (["Tobin's q"], []),
    "RET_STAR": (["cumulative abnormal return (event window)"], []),
    "RET_LTAR": (["long-run abnormal stock return"], []),
    "RET_TSR": (["total shareholder return"], []),
    "RET_MTB": (["market-to-book ratio"], []),
    "RET_OTH": (["market value of equity", "stock return"], []),
    "RSK_SYS": (["systematic risk (beta)"], []),
    "RSK_UNS": (["idiosyncratic risk"], []),
    "RSK_OTH": (["credit rating", "downside risk"], []),
    "CO_GRO": (["firm growth (employees)"], ["business growth (rating)"]),
    "CO_IMG": (["reputation ranking score"], ["corporate image (rating)"]),
    "CO_OVR": ([], ["overall performance (rating)", "overall performance relative to objectives"]),
    "CO_OTH": (["firm survival"], ["business unit effectiveness", "strategic performance (rating)"]),
    "MISC": (["export intensity", "alliance termination (reversed)"],
             ["export performance satisfaction", "channel performance", "relationship performance"]),
}
GROWTH = {"SAL_USG", "SHR_MSG", "REV_SRG", "PRF_PG", "CFL_CFG", "CO_GRO"}
OBJ_ONLY = {"PRF_ROA", "PRF_ROS", "PRF_ROE", "PRF_ROC", "CFL_CF", "CFL_CFG", "CFL_CFV", "CFL_OTH",
            "RET_TQ", "RET_STAR", "RET_LTAR", "RET_TSR", "RET_MTB", "RET_OTH", "RSK_SYS", "RSK_UNS",
            "RSK_OTH", "CL_PRF", "CL_CLV", "BRD_RP"}
INPUT_REF = {"PRF_ROI", "PRF_ROA", "PRF_ROE", "PRF_ROS", "PRF_ROC", "PRF_PM", "CL_PRF", "CST_CC"}
STOCK_REF = {"RET_STAR", "RET_LTAR", "RET_TSR"}
FUTURE = {"RET_TQ", "RET_MTB", "RET_LTAR", "CL_CLV"}

# Appendix D, built as article "designs" (ASSUMED): each design lists the
# measures whose correlations an article reports (full matrix). Slot = (codes
# to choose from, mode[, fixed wording]). Counts per design reproduce Panel A (35/62/8 articles,
# 93/131/12 correlations) and the 8 Panel B cells with >= 5 correlations.
ACC_O = ["PRF_ROA", "PRF_ROS", "PRF_ROE", "REV_SRG", "PRF_PM", "REV_SR", "PRF_PROF", "CFL_CF", "PRF_ROI"]
CORR_DESIGNS = [
    # name, kind, n_articles, slots
    ("O1", "OO", 4, [(ACC_O, "O")] * 4),
    ("O2", "OO", 7, [(ACC_O, "O")] * 3),
    ("O3", "OO", 2, [(ACC_O, "O")] * 2),
    ("O5", "OO", 3, [(["SHR_MS"], "O"), (["PRF_ROA", "PRF_ROS"], "O"), (["REV_SR", "REV_SRG"], "O")]),
    ("O3fm", "OO", 6, [(["PRF_ROA", "PRF_ROS", "PRF_ROE", "CFL_CF"], "O"), (["RET_TQ", "RET_MTB"], "O"),
                       (["RET_STAR", "RET_TSR", "RET_LTAR", "RET_OTH"], "O")]),
    ("O4", "OO", 2, [(["RET_TQ", "RET_TSR"], "O"), (["RSK_SYS"], "O"), (["RSK_UNS", "RSK_OTH"], "O")]),
    ("O4b", "OO", 4, [(["RET_STAR", "RET_TQ", "RSK_SYS"], "O"), (["RET_LTAR", "RET_MTB", "RET_TSR", "RET_OTH"], "O")]),
    # Table 3 implies no article used two *different* customer-level indicators, so the
    # customer-level pairs below are two measures coded to the same indicator.
    ("O6", "OO", 1, [(["CL_OTH"], "O", "customer equity"), (["CL_OTH"], "O", "revenue per customer"),
                     (["CL_OTH"], "O", "customer lifetime revenue")]),
    ("O6b", "OO", 1, [(["CL_PRF"], "O", "customer profitability (gross margin basis)"),
                      (["CL_PRF"], "O", "customer profitability (net of service costs)")]),
    ("O6c", "OO", 1, [(["CL_SOW"], "O", "share of wallet (focal category)"),
                      (["CL_SOW"], "O", "share of wallet (all purchases)")]),
    ("O7", "OO", 2, [(["CL_PRF", "CL_OTH"], "O"), (["PRF_ROA", "PRF_ROS", "REV_SR"], "O")]),
    ("O8", "OO", 2, [(["SAL_US"], "O"), (["SHR_MS"], "O")]),
    ("K4a", "SS", 4, [(["PRF_PROF"], "S"), (["PRF_ROI"], "S"), (["REV_SRG"], "S"), (["SHR_MS"], "S")]),
    ("K4b", "SS", 2, [(["CO_OVR"], "S"), (["CO_GRO"], "S"), (["PRF_PROF"], "S"), (["SHR_MS"], "S")]),
    ("K4c", "SS", 1, [(["CM_SAT"], "S"), (["CB_RET"], "S"), (["CB_WOM"], "S"), (["PRF_PROF"], "S")]),
    ("K3a", "SS", 5, [(["PRF_PROF"], "S"), (["PRF_ROI", "PRF_PM"], "S"), (["SHR_MS"], "S")]),
    ("K3b", "SS", 3, [(["CM_SAT"], "S"), (["PRF_PROF"], "S"), (["REV_SRG", "REV_SR"], "S")]),
    ("K3c", "SS", 2, [(["CL_SOW"], "S"), (["CM_SAT"], "S"), (["CM_PV", "CM_AL"], "S")]),
    ("K3d", "SS", 4, [(["CO_OVR"], "S"), (["CO_GRO"], "S"), (["CO_IMG", "CO_OTH"], "S")]),
    ("K3e", "SS", 2, [(["CO_OVR"], "S"), (["PRD_NPS", "PRD_OTH"], "S"), (["MISC"], "S")]),
    ("K3f", "SS", 1, [(["CM_SAT"], "S"), (["CM_AL", "CM_PV"], "S"), (["CB_WOM"], "S")]),
    ("K2a", "SS", 6, [(["PRF_PROF"], "S"), (["PRF_ROI", "PRF_PM", "PRF_ROS"], "S")]),
    ("K2b", "SS", 2, [(["CM_SAT"], "S"), (["PRF_PROF"], "S")]),
    ("K2c", "SS", 2, [(["CL_SOW", "CL_OTH"], "S"), (["CM_SAT"], "S")]),
    ("K2d", "SS", 4, [(["CL_SOW", "CL_OTH", "CL_PRF"], "S"), (["PRF_PROF", "PRF_ROI"], "S")]),
    ("K2e", "SS", 2, [(["SAL_US"], "S"), (["SHR_MS"], "S")]),
    ("K2f", "SS", 3, [(["CB_RET"], "S"), (["CB_WOM", "CB_OTH"], "S")]),
    ("K2g", "SS", 3, [(["CB_WOM", "CB_RET"], "S"), (["SHR_MS"], "S")]),
    ("K2h", "SS", 4, [(["CM_PQ", "CM_SAT"], "S"), (["SHR_MS"], "S")]),
    ("K2i", "SS", 2, [(["CL_SOW", "CL_OTH"], "S"), (["CB_WOM", "CB_RET"], "S")]),
    ("K2j", "SS", 2, [(["CL_SOW", "CL_OTH"], "S"), (["SAL_US", "SHR_MS"], "S")]),
    ("K2k", "SS", 2, [(["CO_OVR"], "S"), (["CO_GRO"], "S")]),
    ("K2l", "SS", 2, [(["MISC"], "S"), (["CO_OVR"], "S")]),
    ("M1", "OS", 4, [(["CM_SAT", "CM_PQ"], "S"), (["PRF_ROA", "PRF_ROS"], "O")]),
    ("M2", "OS", 4, [(["REV_SR"], "O"), (["CM_SAT"], "S"), (["CO_OVR"], "S")]),
]
ASPECT_OF = {}  # leaf code -> aspect used in Appendix D panel B (CM CB CL PM ACC FM; CO/MISC outside)
for _leaf in LEAVES:
    _top = _leaf
    while PARENT[_top] is not None and PARENT[_top] not in ("CUST",):
        _top = PARENT[_top]
    ASPECT_OF[_leaf] = _top if PARENT[_top] is None else _top
# Appendix D targets: (pair of aspects, kind) -> mean r; kinds OO, SS, OS.
PAIR_MEAN = {
    (("ACC", "ACC"), "OO"): 0.356, (("ACC", "PM"), "OO"): 0.30, (("ACC", "CL"), "OO"): -0.25,
    (("CL", "CL"), "OO"): 0.13, (("ACC", "FM"), "OO"): 0.07, (("FM", "FM"), "OO"): 0.11, (("PM", "PM"), "OO"): 0.45,
    (("ACC", "ACC"), "SS"): 0.3092, (("ACC", "PM"), "SS"): 0.3375, (("ACC", "CM"), "SS"): 0.3011,
    (("CL", "CM"), "SS"): 0.11, (("ACC", "CL"), "SS"): 0.065,
    (("ACC", "CM"), "OS"): 0.235, (("ACC", "CO"), "OS"): 0.40,
}
OTHER_SS_MEAN = {"aspect": 0.55, "company": 0.7275}  # N.A. cells of panel B / pairs with CO or MISC

# Screening: ineligible candidate articles (counts ASSUMED; reasons from pp. 6-7)
INELIGIBLE = {"review": 22, "meta": 14, "conceptual": 18, "iv_only": 41, "salesperson": 48,
              "idiosyncratic": 27, "simulated": 9, "industry": 13, "choice": 38, "no_mkt_iv": 17,
              "window": 19}
N_DUPLICATES = 6


# --------------------------------------------------------------------------- #
# 2. Small helpers
# --------------------------------------------------------------------------- #
def rnd(x: float) -> int:
    return int(np.floor(x + 0.5))


def lr_counts(pcts, n: int) -> np.ndarray:
    """Largest-remainder integer counts that sum to n."""
    raw = np.asarray(pcts, float) / 100 * n
    fl = np.floor(raw).astype(int)
    order = np.argsort(-(raw - fl), kind="stable")
    fl[order[: n - fl.sum()]] += 1
    return fl


def bin_quota(pct_pair, per: int, base=None) -> dict:
    nt, np_ = base if base else (N_TOT[per], N_TOP[per])
    k_tot, k_top = rnd(pct_pair[0] / 100 * nt), rnd(pct_pair[1] / 100 * np_)
    k_top = min(k_top, k_tot)
    return {(per, 1): k_top, (per, 0): k_tot - k_top}


def excl_quota(spec: dict, per: int) -> dict:
    """{cell: {cat: k, 'ND': missing}} for an exclusive classifier."""
    (p_tot, p_top), (b_tot, b_top) = spec["pct"][per - 1], spec["base"][per - 1]
    k_tot, k_top = lr_counts(p_tot, b_tot), lr_counts(p_top, b_top)
    k_rest = k_tot - k_top
    out = {}
    for t, ks, n_cell in [(1, k_top, N_TOP[per]), (0, k_rest, N_TOT[per] - N_TOP[per])]:
        d = dict(zip(spec["cats"], [int(v) for v in ks]))
        d["ND"] = n_cell - sum(d.values())
        out[(per, t)] = d
    return out


def choose_top(cands: np.ndarray, k: int, score: np.ndarray, r: np.random.Generator) -> np.ndarray:
    """k members of cands with the largest score + Gumbel noise (exact count)."""
    cands = np.asarray(cands, int)
    if k <= 0 or len(cands) == 0:
        return np.array([], int)
    z = score[cands] + r.gumbel(size=len(cands))
    return cands[np.argsort(-z, kind="stable")[: min(k, len(cands))]]


def ancestors(code: str) -> list[str]:
    out, p = [], PARENT[code]
    while p is not None:
        out.append(p)
        p = PARENT[p]
    return out


# --------------------------------------------------------------------------- #
# 3. Build the "true" (consensus) coding of the 998 eligible articles
# --------------------------------------------------------------------------- #
def article_frame(r: np.random.Generator) -> pd.DataFrame:
    rows = []
    for name, ab, top3, counts, first, issues, tr in JOURNALS:
        for per, k in zip((1, 2, 3), counts):
            if k == 0:
                continue
            lo, hi = PERIOD_YEARS[per]
            years = np.arange(max(lo, first), hi + 1)
            w = np.exp(0.06 * (years - 1981))
            yrs = r.choice(years, size=k, p=w / w.sum())
            for y in yrs:
                rows.append({"journal": name, "abbr": ab, "top3": top3, "period": per, "pub_year": int(y),
                             "issue": int(r.integers(1, issues + 1))})
    df = pd.DataFrame(rows)
    df["first_page"] = (df["issue"] - 1) * 140 + r.integers(1, 135, len(df))
    # assumed latent article traits (journal flavour + noise)
    tr = {j[1]: j[6] for j in JOURNALS}
    s0 = df["abbr"].map(lambda a: tr[a][0]).to_numpy()
    c0 = df["abbr"].map(lambda a: tr[a][1]).to_numpy()
    n0 = df["abbr"].map(lambda a: tr[a][2]).to_numpy()
    df["s"] = s0 + 0.25 * (df["period"] - 2) + r.normal(0, 1, len(df))
    df["c"] = c0 + r.normal(0, 1, len(df))
    df["n"] = n0 + r.normal(0, 1, len(df))
    df["g"] = r.normal(0, 1, len(df))
    df["b"] = r.normal(0, 1, len(df))
    df["b2c"] = df["abbr"].map(lambda a: tr[a][3]).to_numpy()
    return df.reset_index(drop=True)


def node_quotas() -> dict:
    q = {}
    for node, _, *pers in T3:
        q[node] = {}
        for per, pair in zip((1, 2, 3), pers):
            q[node].update(bin_quota(pair, per))
    return q


def place_correlation_articles(df, quota, mode_q, r):
    """Choose the articles whose reported correlations make up Appendix D and fix their measures."""
    used = {node: {c: 0 for c in CELLS} for node in NODES}
    mode_used = {c: {"OBJECTIVE": 0, "SUBJECTIVE": 0, "BOTH": 0} for c in CELLS}
    locked: dict[int, dict] = {}
    pref = {"OO": [((3, 1), 3), ((3, 0), 3), ((2, 1), 1), ((2, 0), 1)],
            "SS": [((3, 0), 5), ((2, 0), 2), ((3, 1), 1), ((2, 1), 0.5), ((1, 0), 0.4)],
            "OS": [((3, 0), 3), ((2, 0), 1)]}
    mode_of = {"OO": "OBJECTIVE", "SS": "SUBJECTIVE", "OS": "BOTH"}
    inst = [(name, kind, slots) for name, kind, k, slots in CORR_DESIGNS for _ in range(k)]
    # rare-code designs first so they find room
    order = sorted(range(len(inst)), key=lambda i: (min(len(s[0]) for s in inst[i][2]), r.random()))
    for i in order:
        name, kind, slots = inst[i]
        cells, w = zip(*pref[kind])
        w = np.asarray(w, float)
        tried = list(r.choice(len(cells), size=len(cells), replace=False, p=w / w.sum()))
        ok = False
        for ci in tried:
            cell = cells[ci]
            if mode_used[cell][mode_of[kind]] + 1 > mode_q[cell][mode_of[kind]]:
                continue
            codes: list[str] = []
            nodes: set[str] = set()
            for slot in slots:
                alts = list(slot[0]) if len(slot) == 3 else [a for a in r.permutation(slot[0]) if a not in codes]
                pick = None
                for a in alts:
                    new_nodes = ({a, *ancestors(a)}) - nodes
                    if all(used[nd][cell] + 1 <= quota[nd][cell] for nd in new_nodes):
                        pick = a
                        break
                if pick is None:
                    break
                codes.append(pick)
                nodes |= {pick, *ancestors(pick)}
            if len(codes) < len(slots):
                continue
            # keep enough child quota for the free members of every parent (cover step)
            tight = False
            for par in {PARENT[nd] for nd in nodes if PARENT[nd] is not None}:
                kids = CHILDREN[par]
                n_new = sum(1 for k in kids if k in nodes)
                if n_new <= 1:
                    continue
                slack = sum(quota[k][cell] - used[k][cell] for k in kids) - (quota[par][cell] - used[par][cell])
                if slack - n_new + 1 < 0:
                    tight = True
            if tight:
                continue
            free = df.index[(df["period"] == cell[0]) & (df["top3"] == cell[1]) & ~df.index.isin(list(locked))]
            if len(free) == 0:
                continue
            tilt = df.loc[free, "s"].to_numpy() * (1.0 if kind == "OO" else -1.0)
            p = np.exp(tilt - tilt.max())
            a_ix = int(r.choice(free, p=p / p.sum()))
            for nd in nodes:
                used[nd][cell] += 1
            mode_used[cell][mode_of[kind]] += 1
            locked[a_ix] = {"design": name, "kind": kind, "codes": codes,
                            "modes": [sl[1] for sl in slots], "mode": mode_of[kind],
                            "fixed_labels": [sl[2] if len(sl) == 3 else None for sl in slots]}
            ok = True
            break
        if not ok:
            raise RuntimeError(f"could not place correlation design {name}")
    return locked


def allocate_exclusive(df, col, quotas_by_cell, order, scores, r, forced=None, fill="ND"):
    """Exact allocation of an exclusive classifier within each cell.

    order: categories assigned by ranking (scores[cat]); the last remaining
    category (fill) takes the rest."""
    out = pd.Series(index=df.index, dtype=object)
    forced = forced or {}
    for cell in CELLS:
        idx = df.index[(df["period"] == cell[0]) & (df["top3"] == cell[1])].to_numpy()
        q = dict(quotas_by_cell[cell])
        for a in idx:
            if a in forced:
                out[a] = forced[a]
                q[forced[a]] -= 1
        free = np.array([a for a in idx if a not in forced], int)
        for cat in order:
            chosen = choose_top(free, q.get(cat, 0), scores[cat], r)
            out[chosen] = cat
            free = np.setdiff1d(free, chosen)
        rest_cats = [c for c, k in quotas_by_cell[cell].items() if c not in order and k > 0]
        rest_cats = rest_cats or [c for c in quotas_by_cell[cell] if c not in order and c != "ND"]
        assert len(rest_cats) == 1, rest_cats
        out[free] = rest_cats[0]
    df[col] = out
    return df


def allocate_measures(df, quota, locked, r, beta_b=1.6, beta_c=1.0, pen=0.45):
    N = len(df)
    M = np.zeros((N, len(NODES)), bool)
    lk = np.zeros(N, bool)
    for a, info in locked.items():
        lk[a] = True
        for code in info["codes"]:
            for nd in [code, *ancestors(code)]:
                M[a, NODE_IX[nd]] = True
    s, c, n, g, b = (df[k].to_numpy() for k in ("s", "c", "n", "g", "b"))
    mode = df["assess_mode"].to_numpy()
    obj = (mode == "OBJECTIVE").astype(float)
    subj = (mode == "SUBJECTIVE").astype(float)
    both = (mode == "BOTH").astype(float)
    objb = obj + both
    prop = {nd: np.zeros(N) for nd in NODES}
    prop.update({
        "FM": 3 * objb - 6 * subj + 1.0 * s, "CUST": 1.0 * c + 0.3 * (subj + both), "PM": 0.6 * n + 0.3 * c,
        "CO": 1.2 * subj - 0.5 * s, "MISC": 0.3 * subj, "ACC": 0.2 * s,
        "CM": 0.6 * (subj + both), "CB": 0.2 * c, "CL": 0.8 * s, "SAL": 0.3 * s, "SHR": 0.3 * c,
        "PRD": 1.5 * n, "BRD": 0.5 * s, "REV": 0.4 * g, "CFL": 0.8 * s + objb - subj, "RSK": 0.3 * s,
        "PRF_ROI": 0.6 * subj, "PRF_PROF": 0.4 * subj, "CO_OVR": 1.0 * subj, "CM_SAT": 0.3 * c,
    })
    for code in GROWTH:
        prop[code] = prop[code] + 0.8 * g
    for code in OBJ_ONLY:
        prop[code] = prop[code] + 1.2 * objb - 1.5 * subj
    for code in ("PRD_NPS", "PRD_NPI", "PRD_TTM"):
        prop[code] = prop[code] + 0.8 * n
    top_ix = [NODE_IX[t] for t in TOP_NODES]
    leaf_ix = [NODE_IX[x] for x in LEAVES]
    order_top = ["FM", "CUST", "PM", "CO", "MISC", "ACC"]
    for cell in CELLS:
        idx = df.index[(df["period"] == cell[0]) & (df["top3"] == cell[1])].to_numpy()
        free = idx[~lk[idx]]
        for X in order_top:
            j = NODE_IX[X]
            need = quota[X][cell] - int(M[idx[lk[idx]], j].sum())
            unc = ~M[:, top_ix].any(1)
            bonus = (10.0 if X == "ACC" else (beta_c if X != order_top[0] else 0.0)) * unc
            ntop = M[:, top_ix].sum(1)
            M[choose_top(free, need, prop[X] + beta_b * b + bonus - pen * ntop, r), j] = True
        # descend the tree
        queue = [t for t in order_top if CHILDREN[t]]
        while queue:
            parent = queue.pop(0)
            kids = CHILDREN[parent]
            members = idx[M[idx, NODE_IX[parent]]]
            fm = members[~lk[members]]
            rem = {k: quota[k][cell] - int(M[members[lk[members]], NODE_IX[k]].sum()) for k in kids}
            for a in r.permutation(fm):  # cover: every member gets >= 1 child
                if M[a, [NODE_IX[k] for k in kids]].any():
                    continue
                w = np.array([max(rem[k], 0) for k in kids], float)
                if w.sum() <= 0:
                    w = np.array([quota[k][cell] + 0.01 for k in kids], float)
                w = w * np.exp(np.array([prop[k][a] for k in kids]))
                k = kids[int(r.choice(len(kids), p=w / w.sum()))]
                M[a, NODE_IX[k]] = True
                rem[k] -= 1
            for k in r.permutation(kids):  # fill the remaining quota
                if rem[k] <= 0:
                    continue
                cands = fm[~M[fm, NODE_IX[k]]]
                nleaf = M[:, leaf_ix].sum(1)
                M[choose_top(cands, rem[k], prop[k] + beta_b * b - pen * nleaf, r), NODE_IX[k]] = True
            queue += [k for k in kids if CHILDREN[k]]
    return M


def build_truth(r: np.random.Generator):
    df = article_frame(r)
    quota = node_quotas()
    mode_q = {}
    for per in (1, 2, 3):
        mode_q.update(excl_quota(APPB["assess_mode"], per))
    locked = place_correlation_articles(df, quota, mode_q, r)

    # assessment mode (exact per cell; Appendix D articles forced)
    sc = {"OBJECTIVE": 1.5 * df["s"].to_numpy(), "BOTH": 0.5 * df["s"].to_numpy()}
    df = allocate_exclusive(df, "assess_mode", mode_q, ["OBJECTIVE", "BOTH"], sc, r,
                            forced={a: v["mode"] for a, v in locked.items()})
    df["assess_mode"] = df["assess_mode"].where(df["assess_mode"] != "ND", "SUBJECTIVE")

    # one P3 non-top-3 article the coders could not classify on approach/data source
    cand = df.index[(df["period"] == 3) & (df["top3"] == 0) & ~df.index.isin(list(locked))]
    special = int(r.choice(cand))

    mode = df["assess_mode"].to_numpy()
    s = df["s"].to_numpy()
    sec_score = 2.0 * (mode == "OBJECTIVE") + 0.8 * (mode == "BOTH") - 1.0 * (mode == "SUBJECTIVE") + 0.7 * s
    ds_q = {}
    for per in (1, 2, 3):
        ds_q.update(excl_quota(APPB["data_source"], per))
    df = allocate_exclusive(df, "data_source", ds_q, ["ND", "SECONDARY", "BOTH"],
                            {"ND": np.zeros(len(df)), "SECONDARY": sec_score, "BOTH": 0.5 * s}, r,
                            forced={special: "ND"})
    # Note: 'ND' quota is 0 except the cell of the special article (forced).

    M = allocate_measures(df, quota, locked, r)
    leaf_ix = [NODE_IX[x] for x in LEAVES]
    codes = [list(locked[a]["codes"]) if a in locked else [LEAVES[k] for k in np.flatnonzero(M[a, leaf_ix])]
             for a in range(len(df))]
    df["codes"] = codes
    df["n_meas"] = [len(x) for x in codes]
    if (df["n_meas"] == 0).any():
        raise RuntimeError("an eligible article ended up without a performance measure")

    def has(cs):
        cs = set(cs)
        return np.array([len(cs.intersection(x)) > 0 for x in codes], float)

    multi = (df["n_meas"].to_numpy() >= 2).astype(float)
    subj = (mode == "SUBJECTIVE").astype(float)
    objb = 1 - subj
    b = df["b"].to_numpy()

    # conceptual approach (Table 2; P3 base 664 -> the special article is ND)
    cq = {}
    for per in (1, 2, 3):
        cq.update(excl_quota(T2_CONCEPT, per))
    lat = 2.4 * multi + 0.8 * subj + 0.6 * has({"CO_OVR", "CO_GRO", "CO_OTH"}) + 0.3 * b - 0.8 * objb * (1 - multi)
    agg = 3.0 * (df["n_meas"].to_numpy() >= 3) * objb
    df = allocate_exclusive(df, "concept", cq, ["ND", "AGG", "LAT"],
                            {"ND": np.zeros(len(df)), "AGG": agg, "LAT": lat}, r, forced={special: "ND"})

    # theoretical rationale
    df["rationale"] = 0
    for per in (1, 2, 3):
        for cell, k in bin_quota(T2_BIN["rationale"][per - 1], per).items():
            idx = df.index[(df["period"] == cell[0]) & (df["top3"] == cell[1])].to_numpy()
            df.loc[choose_top(idx, k, 0.3 * b, r), "rationale"] = 1

    # agreement between conceptual approach and operationalisation (P3 base 664)
    df["agree"] = 1
    dis_score = (1.5 * ((df["concept"] == "LAT") & (df["n_meas"] == 1)) +
                 1.0 * ((df["concept"] == "SEP") & (df["n_meas"] >= 3) & (mode == "SUBJECTIVE"))).to_numpy(float)
    for per in (1, 2, 3):
        base = (N_TOT[per] - (1 if per == 3 else 0), N_TOP[per])
        for cell, k_agree in bin_quota(T2_BIN["agreement"][per - 1], per, base).items():
            idx = df.index[(df["period"] == cell[0]) & (df["top3"] == cell[1]) & (df["concept"] != "ND")].to_numpy()
            n_dis = len(idx) - k_agree
            prov = idx[df.loc[idx, "rationale"].to_numpy() == 1]
            k_prov = min(rnd(0.2 * len(prov)), n_dis)
            d1 = choose_top(prov, k_prov, dis_score, r)
            d2 = choose_top(np.setdiff1d(idx, prov), n_dis - len(d1), dis_score, r)
            df.loc[np.concatenate([d1, d2]), "agree"] = 0
    df.loc[special, "agree"] = np.nan
    meth = df["concept"].copy()
    for a in df.index[df["agree"] == 0]:
        cpt = df.at[a, "concept"]
        if cpt == "LAT":
            meth[a] = "AGG" if (df.at[a, "n_meas"] >= 3 and mode[a] != "SUBJECTIVE" and r.random() < 0.3) else "SEP"
        elif cpt == "SEP":
            meth[a] = "LAT"
        else:
            meth[a] = "SEP"
    df["method"] = meth

    # referents and time horizon (exact per cell; propensities from the measures)
    g = df["g"].to_numpy()
    fm_any = has({c for c in LEAVES if c.startswith(("RET_", "RSK_"))})
    ref_scores = {
        "ref_stockmarket": 7 * has(STOCK_REF) + 6 * has({"RSK_SYS", "RSK_UNS", "RSK_OTH"}) + 5 * fm_any + 0.3 * s,
        "ref_inputs": 5 * has(INPUT_REF) + 2 * has({"PRF_PROF", "PRF_OTH"}) + 1 * has({"RET_TQ", "RET_MTB"}),
        "ref_temporal": 5 * has(GROWTH) + 0.5 * g,
        "ref_competition": 5 * has({"SHR_MS", "SHR_MSG", "SHR_OTH"}) + 1.5 * subj,
        "ref_goals": 2.5 * subj + 1.5 * has({"PRD_NPS", "CO_OVR", "MISC", "REV_OTH"}),
        "ref_absolute": 3 * has({"REV_SR", "SAL_US", "PRF_PROF", "CFL_CF", "CO_IMG", "CM_SAT", "CB_RET", "PRD_NPI"}),
    }
    hor_scores = {
        "hor_future": 5 * has(FUTURE) + 1.5 * has({"PRD_NPS"}) + 0.3 * s,
        "hor_historical": 0.8 * s + 2.0 * (df["data_source"] == "SECONDARY").to_numpy(float),
        "hor_current": np.zeros(len(df)),
    }
    for block in (ref_scores, hor_scores):
        names = list(block)
        for nm in names:
            df[nm] = 0
        for per in (1, 2, 3):
            for cell in [(per, 1), (per, 0)]:
                idx = df.index[(df["period"] == cell[0]) & (df["top3"] == cell[1])].to_numpy()
                for nm in names:
                    k = bin_quota(T2_BIN[nm][per - 1], per)[cell]
                    score = block[nm].copy()
                    if nm == names[-1]:  # last one covers articles with nothing yet
                        none_yet = (df.loc[:, names[:-1]].sum(axis=1) == 0).to_numpy()
                        score = score + 8.0 * none_yet
                    df.loc[choose_top(idx, k, score, r), nm] = 1

    # market context and time frame (Appendix B; some articles not determinable)
    mc_q, tf_q = {}, {}
    for per in (1, 2, 3):
        mc_q.update(excl_quota(APPB["market_context"], per))
        tf_q.update(excl_quota(APPB["time_frame"], per))
    nd_mc = 1.5 * df["abbr"].isin(["MS", "MKSC", "JMR"]).to_numpy() + 1.0 * (df["data_source"] == "SECONDARY").to_numpy()
    b2c = df["b2c"].to_numpy() + 0.5 * df["c"].to_numpy() + 0.6 * has({"CM_SAT", "CM_AL", "CB_RET", "CB_WOM", "BRD_RP"})
    df = allocate_exclusive(df, "market_context", mc_q, ["ND", "B2C", "B2B"],
                            {"ND": nd_mc, "B2C": b2c, "B2B": -b2c}, r)
    nd_tf = 3.0 * (df["market_context"] == "ND").to_numpy()
    sec = (df["data_source"] == "SECONDARY").to_numpy(float)
    long_s = 1.5 * sec + 0.8 * has({"RET_TQ", "RET_LTAR", "RSK_SYS", "RSK_UNS", "CFL_CFV"}) - 1.5 * has({"RET_STAR"}) + 0.5 * s
    short_s = 2.5 * has({"RET_STAR"}) + 0.5 * sec
    df = allocate_exclusive(df, "time_frame", tf_q, ["ND", "LONG", "SHORT"],
                            {"ND": nd_tf, "LONG": long_s, "SHORT": short_s}, r)

    # correlation matrix reported (guideline 7: fewer than 36% do)
    df["corr_matrix"] = 0
    lockix = np.array(sorted(locked), int)
    df.loc[lockix, "corr_matrix"] = 1
    rep = (1.0 * (df["concept"] == "SEP").to_numpy() + 0.4 * multi + 0.6 * (1 - objb + (mode == "BOTH"))
           + 0.4 * (df["period"] == 3).to_numpy() - 1.6 * ((df["concept"] == "LAT").to_numpy() * multi))
    others = np.setdiff1d(df.index.to_numpy(), lockix)
    df.loc[choose_top(others, 353 - len(lockix), rep, r), "corr_matrix"] = 1
    return df, locked, special


# --------------------------------------------------------------------------- #
# 4. Open-ended drivers (part 4 of the protocol; not precoded)
# --------------------------------------------------------------------------- #
DRIVERS = {
    "adv": ["advertising spending", "advertising intensity", "advertising creativity", "media mix", "advertising-to-sales ratio"],
    "price": ["price promotions", "pricing strategy", "price premium strategy", "trade promotions"],
    "npd": ["new product development speed", "product innovativeness", "R&D intensity",
            "cross-functional NPD integration", "customer involvement in NPD", "new product announcements"],
    "cap": ["market orientation", "marketing capabilities", "customer orientation", "entrepreneurial orientation",
            "marketing-sales integration", "CMO presence in the top management team", "marketing department influence"],
    "b2b": ["relationship marketing investments", "channel relationship quality", "trust in the supplier",
            "key account management", "sales force size", "sales force control system"],
    "cust": ["customer satisfaction", "service quality", "loyalty program", "CRM implementation", "complaint management"],
    "brand": ["brand equity", "brand extensions", "brand portfolio breadth", "corporate reputation"],
    "intl": ["export marketing strategy adaptation", "foreign market entry mode", "export market orientation",
             "marketing program standardization"],
    "digital": ["online channel adoption", "e-commerce investment", "social media activity", "online word of mouth"],
    "mfi": ["marketing alliances", "CSR activities", "sponsorship announcements", "customer concentration",
            "marketing spending cuts"],
}
ABBR = {"market orientation": "MO", "R&D intensity": "R&D int.", "advertising spending": "adv. spend",
        "CRM implementation": "CRM", "new product development speed": "NPD speed",
        "entrepreneurial orientation": "EO", "CSR activities": "CSR", "marketing capabilities": "mktg capabilities",
        "sales force size": "SF size", "customer satisfaction": "cust. sat.", "export market orientation": "EMO",
        "price promotions": "promos", "advertising-to-sales ratio": "A/S ratio",
        "CMO presence in the top management team": "CMO in TMT"}
STREAM_W = {
    "JM": dict(cap=2, cust=2, mfi=2, brand=1.5, adv=1, npd=1, b2b=1, digital=1, price=1, intl=0.5),
    "JMR": dict(adv=2, price=2, cust=1.5, mfi=1.5, brand=1, npd=1, digital=1, cap=0.5),
    "MKSC": dict(adv=3, price=3, cust=1, mfi=1, digital=1.5, brand=1, npd=0.5),
    "MS": dict(adv=2, price=2, npd=2, mfi=1, cust=1, digital=1),
    "JAMS": dict(cap=2, cust=2, b2b=1.5, brand=1, mfi=1, intl=1),
    "JBR": dict(cap=2, b2b=1.5, cust=1.5, intl=1.5, npd=1, brand=1, digital=1),
    "IMM": dict(b2b=4, cap=2, npd=1, intl=1, cust=1),
    "JPIM": dict(npd=6, cap=1, b2b=0.5),
    "IJRM": dict(cap=1.5, cust=1.5, adv=1, price=1, brand=1, npd=1, intl=1),
    "JR": dict(cust=3, price=2, brand=1, digital=1),
    "JAR": dict(adv=5, brand=1, digital=1),
    "JA": dict(adv=5, brand=1),
    "JIBS": dict(intl=6, cap=1),
    "JPSSM": dict(b2b=4, cap=1),
}


def driver_lists(df, r):
    out = []
    for _, row in df.iterrows():
        w = dict(STREAM_W[row["abbr"]])
        if row["period"] == 1:
            w["digital"] = 0.0
        elif row["period"] == 3:
            w["digital"] = w.get("digital", 0.3) * 2
            w["mfi"] = w.get("mfi", 0.3) * 2
        keys = list(w)
        p = np.array([w[k] for k in keys], float)
        k_n = int(r.choice([1, 2, 3, 4], p=[0.35, 0.35, 0.2, 0.1]))
        picks: list[str] = []
        for _ in range(k_n):
            st = keys[int(r.choice(len(keys), p=p / p.sum()))]
            d = str(r.choice(DRIVERS[st]))
            if d not in picks:
                picks.append(d)
        out.append(picks)
    return out


def fmt_drivers(picks, coder, r):
    if coder == "C1":
        return "; ".join(p[0].upper() + p[1:] for p in picks)
    if coder == "C2":
        items = [ABBR.get(p, p).lower() for p in picks]
        u = r.random()
        if u < 0.10:
            items.append("firm size (control)")
        elif u < 0.18 and len(items) > 1:
            items = items[:-1]
        return ", ".join(items)
    return "; ".join(picks)


# --------------------------------------------------------------------------- #
# 5. Coders' forms, resolution log, lead investigator check
# --------------------------------------------------------------------------- #
FIELDS_P = {  # share of articles on which the two coders disagree (ASSUMED; 89-100% agreement)
    "theo_rationale": 0.03, "concept_approach": 0.105, "method_approach": 0.08,
    "ref_absolute": 0.05, "ref_temporal": 0.04, "ref_inputs": 0.05, "ref_competition": 0.06,
    "ref_goals": 0.03, "ref_stockmarket": 0.015, "hor_historical": 0.05, "hor_current": 0.03,
    "hor_future": 0.03, "market_context": 0.07, "time_frame": 0.09, "data_source": 0.01,
    "assess_mode": 0.025, "reports_corr_matrix": 0.02,
}
FLAG_FIELDS = ["ref_absolute", "ref_temporal", "ref_inputs", "ref_competition", "ref_goals", "ref_stockmarket",
               "hor_historical", "hor_current", "hor_future"]
CAT_ALT = {
    "concept_approach": {"LAT": ["SEP"], "SEP": ["LAT"], "AGG": ["LAT", "SEP"], "ND": ["LAT", "SEP"]},
    "method_approach": {"LAT": ["SEP"], "SEP": ["LAT", "AGG"], "AGG": ["SEP"], "ND": ["SEP"]},
    "market_context": {"B2C": ["BOTH"], "B2B": ["BOTH"], "BOTH": ["B2C", "B2B"], "ND": ["BOTH"]},
    "time_frame": {"ONE-OFF": ["SHORT"], "SHORT": ["ONE-OFF", "LONG"], "LONG": ["SHORT"], "ND": ["ONE-OFF"]},
    "data_source": {"PRIMARY": ["BOTH"], "SECONDARY": ["BOTH"], "BOTH": ["PRIMARY", "SECONDARY"], "ND": ["PRIMARY"]},
    "assess_mode": {"OBJECTIVE": ["BOTH"], "SUBJECTIVE": ["BOTH"], "BOTH": ["OBJECTIVE", "SUBJECTIVE"]},
    "theo_rationale": {"Y": ["N"], "N": ["Y"]},
}
NEIGHBOUR = {"PRF_PROF": "PRF_PM", "PRF_PM": "PRF_PROF", "REV_SR": "REV_SRG", "REV_SRG": "REV_SR",
             "SHR_MS": "SHR_MSG", "SHR_MSG": "SHR_MS", "PRF_ROI": "PRF_ROA", "PRF_ROA": "PRF_ROI",
             "CM_SAT": "CM_AL", "CM_AL": "CM_SAT", "CB_RET": "CB_OTH", "CO_OVR": "CO_OTH", "CO_OTH": "CO_OVR",
             "RET_TQ": "RET_MTB", "RET_MTB": "RET_TQ", "RET_STAR": "RET_LTAR", "RET_LTAR": "RET_STAR",
             "SAL_US": "REV_SR", "PRD_NPS": "PRD_PP", "CO_GRO": "REV_SRG"}


def consensus_record(row) -> dict:
    return {
        "theo_rationale": "Y" if row["rationale"] == 1 else "N",
        "concept_approach": row["concept"], "method_approach": row["method"],
        **{f: int(row[f]) for f in FLAG_FIELDS},
        "market_context": row["market_context"], "time_frame": row["time_frame"],
        "data_source": row["data_source"], "assess_mode": row["assess_mode"],
        "reports_corr_matrix": int(row["corr_matrix"]),
    }


def label_for(code, mode, r):
    obj, subj = LABELS[code]
    if mode == "OBJECTIVE":
        pool = obj or subj
    elif mode == "SUBJECTIVE":
        pool = subj or obj
    else:
        pool = obj + subj
    return str(r.choice(pool))


def assign_labels(df, locked, r):
    """Each article's measures as (indicator code, wording in the article)."""
    out = []
    for a in df.index:
        if a in locked:
            info = locked[a]
            labs = [fx if fx else label_for(code, "OBJECTIVE" if m == "O" else "SUBJECTIVE", r)
                    for code, m, fx in zip(info["codes"], info["modes"], info["fixed_labels"])]
            info["labels"] = labs
            out.append(list(zip(info["codes"], labs)))
        else:
            out.append([(code, label_for(code, df.at[a, "assess_mode"], r)) for code in df.at[a, "codes"]])
    df["measures"] = out
    return df


def coder_files(df, special, r):
    n = len(df)
    # which article disagrees on which field (exact counts), and which coder deviates
    dev = {f: {} for f in FIELDS_P}
    for f, p in FIELDS_P.items():
        pool = df.index.to_numpy()
        if f in ("concept_approach", "method_approach", "data_source"):
            pool = pool[pool != special]
        for a in r.choice(pool, size=rnd(p * n), replace=False):
            dev[f][int(a)] = str(r.choice(["C1", "C2"]))
    meas_dev = {}
    for a in r.choice(df.index.to_numpy(), size=rnd(0.07 * n), replace=False):
        a = int(a)
        kind = str(r.choice(["omit", "swap", "extra"], p=[0.5, 0.35, 0.15]))
        if kind == "omit" and df.at[a, "n_meas"] < 2:
            kind = "swap"
        meas_dev[a] = (kind, str(r.choice(["C1", "C2"])))
    drivers = driver_lists(df, r)
    lead_set = set(int(a) for a in r.choice(df.index.to_numpy(), size=30, replace=False))
    notes_pool = ["composite of several accounting ratios", "performance measured at business-unit level",
                  "two studies; performance appears in study 2", "objective data matched to survey responses",
                  "DV reported in appendix table", "event-study design", "panel of firms over several years"]

    art_rows, meas_rows, res_rows = [], [], []
    for a in df.index:
        aid = df.at[a, "article_id"]
        truth = consensus_record(df.loc[a])
        mlist = df.at[a, "measures"]
        seq = [mlist[i] for i in r.permutation(len(mlist))]
        coder_codes = {"C1": list(seq), "C2": list(seq), "LEAD": list(seq)}
        if a in meas_dev:
            kind, who = meas_dev[a]
            lst = coder_codes[who]
            if kind == "omit":
                lst.pop(int(r.integers(len(lst))))
            elif kind == "swap":
                have = {c for c, _ in lst}
                cand = [i for i, (c, _) in enumerate(lst) if c in NEIGHBOUR and NEIGHBOUR[c] not in have]
                if cand:
                    i = int(r.choice(cand))
                    lst[i] = (NEIGHBOUR[lst[i][0]], lst[i][1])
                else:
                    kind = "extra"
            if kind == "extra":
                have = {c for c, _ in lst}
                lst.append(("MISC", "firm size (control variable)") if "MISC" not in have
                           else ("CO_OTH", "general performance remark"))
            res_rows.append({"article_id": aid, "field": "indicator_codes",
                             "value_c1": ";".join(sorted(c for c, _ in coder_codes["C1"])),
                             "value_c2": ";".join(sorted(c for c, _ in coder_codes["C2"])),
                             "resolved_value": ";".join(sorted(c for c, _ in seq))})
        recs = {}
        coders = ["C1", "C2"] + (["LEAD"] if a in lead_set else [])
        for cd in coders:
            rec = dict(truth)
            for f in FIELDS_P:
                if dev[f].get(a) == cd:
                    cur = rec[f]
                    if f in FLAG_FIELDS or f == "reports_corr_matrix":
                        rec[f] = 1 - cur
                    else:
                        rec[f] = str(r.choice(CAT_ALT[f][cur]))
            recs[cd] = rec
            note = ""
            if a == special:
                note = "multi-method article; approach and data source unclear"
            elif cd != "LEAD" and r.random() < 0.04:
                note = str(r.choice(notes_pool))
            row = {"article_id": aid, "coder": cd, **rec, "drivers_text": fmt_drivers(drivers[a], cd, r),
                   "coder_note": note}
            if cd == "C2":  # C2 left unticked boxes empty instead of writing 0
                for f in FLAG_FIELDS:
                    row[f] = 1 if row[f] == 1 else None
            art_rows.append(row)
            for i, (code, lab) in enumerate(coder_codes[cd], start=1):
                meas_rows.append({"article_id": aid, "coder": cd, "measure_seq": i, "indicator_code": code,
                                  "label_in_article": lab})
        for f in FIELDS_P:
            if a in dev[f]:
                res_rows.append({"article_id": aid, "field": f, "value_c1": str(recs["C1"][f]),
                                 "value_c2": str(recs["C2"][f]), "resolved_value": str(truth[f])})
    arts = pd.DataFrame(art_rows)
    for f in FLAG_FIELDS + ["reports_corr_matrix"]:
        arts[f] = arts[f].astype("Int64")
    arts = arts.sort_values(["article_id", "coder"]).reset_index(drop=True)
    meas = pd.DataFrame(meas_rows).sort_values(["article_id", "coder", "measure_seq"]).reset_index(drop=True)
    res = pd.DataFrame(res_rows).sort_values(["article_id", "field"]).reset_index(drop=True)
    return arts, meas, res


# --------------------------------------------------------------------------- #
# 6. Screening log (issue-by-issue search) and Appendix D correlations
# --------------------------------------------------------------------------- #
VARIANTS = {"Journal of Marketing": ["J. of Marketing", "Journal Of Marketing"],
            "Journal of Business Research": ["Jnl of Business Research", "J. Business Research"],
            "Industrial Marketing Management": ["Industrial Mktg Management"],
            "Journal of Product Innovation Management": ["J. Product Innovation Mgmt"],
            "Journal of the Academy of Marketing Science": ["Journal of the Academy of Marketing Science "],
            "Journal of Marketing Research": ["J. of Marketing Research", "JOURNAL OF MARKETING RESEARCH"],
            "Marketing Science": ["MARKETING SCIENCE", "Marketing Science "],
            "International Journal of Research in Marketing": ["Int. J. of Research in Marketing"],
            "Journal of Retailing": ["Journal Of Retailing"], "Management Science": ["Mgmt Science"],
            "Journal of Advertising Research": ["J. Advertising Research"],
            "Journal of International Business Studies": ["J. of International Business Studies"],
            "Journal of Advertising": ["J. of Advertising"],
            "Journal of Personal Selling & Sales Management": ["J. Personal Selling and Sales Mgmt"],
            "Journal of Consumer Research": ["J. of Consumer Research"]}
IDIO = [("trade show", "trade show performance"), ("store", "store layout performance"),
        ("museum", "museum attendance"), ("physician", "physician prescribing volume"),
        ("nonprofit", "charitable donations received")]


def perf_unit_for(row) -> str:
    codes = set(row["codes"])
    if codes and codes <= {"CM_SAT", "CM_PQ", "CM_PV", "CM_AL", "CM_OTH", "CB_RET", "CB_WOM", "CB_ACQ", "CB_OTH",
                           "CL_SOW", "CL_PRF", "CL_CLV", "CL_OTH"}:
        return "customer"
    if row["abbr"] == "JIBS" or "MISC" in codes and row["abbr"] in ("JBR", "IMM"):
        return "export venture"
    if codes & {"PRD_NPS", "PRD_PP", "PRD_TTM", "BRD_RP", "SAL_US"}:
        return "product/brand"
    if row["abbr"] in ("IMM", "JPSSM") and row["b"] > 0.8:
        return "relationship/alliance"
    if row["s"] < -0.5:
        return "business unit"
    return "firm"


def screening_log(df, r):
    rows = []
    for a, row in df.iterrows():
        ds = {"PRIMARY": "primary", "SECONDARY": "secondary", "BOTH": "primary and secondary",
              "ND": "unclear (empirical)"}[row["data_source"]]
        labs = [lab for _, lab in row["measures"]]
        rows.append({"journal": row["journal"], "pub_year": row["pub_year"], "issue": row["issue"],
                     "first_page": row["first_page"],
                     "doc_type": "research note" if r.random() < 0.07 else "article", "data_type": ds,
                     "perf_role": "dependent variable", "perf_unit": perf_unit_for(row), "marketing_iv": 1,
                     "choice_model": 0, "outcome_note": "; ".join(labs[:2]), "_eligible_ix": a})
    # ineligible candidates
    jw = np.array([sum(j[3]) + 25 for j in JOURNALS], float)
    for reason, k in INELIGIBLE.items():
        for _ in range(k):
            ji = int(r.choice(len(JOURNALS), p=jw / jw.sum()))
            if reason == "choice" and r.random() < 0.35:
                ji = [j[1] for j in JOURNALS].index("JCR")
            if reason == "salesperson" and r.random() < 0.4:
                ji = [j[1] for j in JOURNALS].index("JPSSM")
            name, ab, _, _, first, issues, _ = JOURNALS[ji]
            year = int(r.integers(max(1981, first), 2015))
            d = {"journal": name, "pub_year": year, "issue": int(r.integers(1, issues + 1)),
                 "first_page": int(r.integers(1, 560)), "doc_type": "article", "data_type": "primary",
                 "perf_role": "dependent variable", "perf_unit": "firm", "marketing_iv": 1, "choice_model": 0,
                 "outcome_note": str(r.choice(["market share", "profitability (rating)", "sales growth", "ROA"])),
                 "_eligible_ix": -1}
            if reason == "review":
                d.update(doc_type="review", data_type="none", outcome_note="review of performance studies")
            elif reason == "meta":
                d.update(doc_type="meta-analysis", data_type="secondary", outcome_note="meta-analytic effect sizes")
            elif reason == "conceptual":
                d.update(data_type="none", outcome_note="conceptual framework; no data")
            elif reason == "iv_only":
                d.update(perf_role="independent variable only")
            elif reason == "salesperson":
                d.update(perf_unit="salesperson", outcome_note="salesperson performance")
            elif reason == "idiosyncratic":
                unit, note = IDIO[int(r.integers(len(IDIO)))]
                d.update(perf_unit="other", outcome_note=note)
            elif reason == "simulated":
                d.update(data_type="simulated", outcome_note="simulated profits")
            elif reason == "industry":
                d.update(perf_unit="industry", data_type="secondary", outcome_note="industry-level sales")
            elif reason == "choice":
                d.update(choice_model=1, perf_unit="consumer", data_type="secondary",
                         outcome_note="brand choice probabilities")
            elif reason == "no_mkt_iv":
                d.update(marketing_iv=0, data_type="secondary", outcome_note="ROA (drivers: ownership, leverage)")
            elif reason == "window":
                d.update(pub_year=int(r.choice([1979, 1980, 2015])))
            if ab == "JCR" and reason not in ("choice", "review", "conceptual"):
                d.update(choice_model=1, perf_unit="consumer", outcome_note="consumer choice")
            rows.append(d)
    log = pd.DataFrame(rows)
    # continuous pagination within a journal volume: distinct first pages per issue
    log["first_page"] = 0
    for (_, _, iss), grp in log.groupby(["journal", "pub_year", "issue"]):
        order = r.permutation(grp.index.to_numpy())
        lengths = r.integers(9, 24, size=len(order))
        log.loc[order, "first_page"] = (iss - 1) * 160 + 1 + np.concatenate([[0], np.cumsum(lengths)[:-1]])
    # no record is older than its journal: such an out-of-window record becomes a 2015 record of the journal
    # that precedes it in the sorted log, which leaves the order and every identifier as they are
    first_year = {j[0]: j[4] for j in JOURNALS}
    names = sorted(first_year)
    old = log["pub_year"] < log["journal"].map(first_year)
    log.loc[old, "journal"] = log.loc[old, "journal"].map(lambda j: names[names.index(j) - 1])
    log.loc[old, "pub_year"] = 2015
    # duplicate records of eligible articles (same bibliographic data, journal typed differently)
    dups = []
    for a in r.choice(df.index.to_numpy(), size=N_DUPLICATES, replace=False):
        d = log[log["_eligible_ix"] == int(a)].iloc[0].to_dict()
        d["journal"] = str(r.choice(VARIANTS[d["journal"]]))
        d["_eligible_ix"] = -1
        dups.append(d)
    key = ["journal", "pub_year", "issue", "first_page"]
    log = log.sort_values(key).reset_index(drop=True)
    # the duplicates come from a second pass through the tables of contents, logged at the end
    log = pd.concat([log, pd.DataFrame(dups).sort_values(key)], ignore_index=True)
    log.insert(0, "record_id", ms.ids("S", len(log), width=5))
    log.insert(1, "article_id", ms.ids("K", len(log), width=4))
    return log


def fit_group(vals, target_mean, lo, hi, planted, r):
    """Shift free values so the group mean hits target (2-decimal values, bounded)."""
    v = np.asarray(vals, float)
    k = len(planted)
    v[:k] = planted
    free = np.arange(k, len(v))
    tgt = target_mean * len(v)
    for _ in range(60):
        v[free] = np.clip(v[free] + (tgt - v.sum()) / max(len(free), 1), lo, hi)
    v[free] = np.round(v[free], 2)
    v[free] = np.where(v[free] == 0, 0.02, v[free])
    for _ in range(2000):
        diff = tgt - v.sum()
        if abs(diff) <= 0.004 * len(v):
            break
        i = int(r.choice(free))
        step = 0.01 if diff > 0 else -0.01
        if lo <= v[i] + step <= hi and round(v[i] + step, 2) != 0:
            v[i] = round(v[i] + step, 2)
    return v


def correlations(df, locked, r):
    recs = []
    for a, info in locked.items():
        codes, modes, labs = info["codes"], info["modes"], info["labels"]
        k = 0
        for i in range(len(codes)):
            for j in range(i + 1, len(codes)):
                k += 1
                ga, gb = sorted([ASPECT_OF[codes[i]], ASPECT_OF[codes[j]]])
                kind = "".join(sorted(modes[i] + modes[j]))  # OO, SS, OS
                kind = {"OO": "OO", "SS": "SS", "OS": "OS"}[kind]
                recs.append({"a": a, "seq": k, "ca": codes[i], "cb": codes[j], "ma": modes[i], "mb": modes[j],
                             "pair": (ga, gb), "kind": kind, "la": labs[i], "lb": labs[j]})
    cr = pd.DataFrame(recs)
    six = {"CM", "CB", "CL", "PM", "ACC", "FM"}

    def group_key(row):
        key = (row["pair"], row["kind"])
        if key in PAIR_MEAN:
            return key
        if set(row["pair"]) <= six:
            return ("aspect", row["kind"])
        return ("company", row["kind"])

    cr["gkey"] = cr.apply(group_key, axis=1)
    # planted extremes (Appendix D panel A): (group, value)
    plants = {
        ((("ACC", "ACC"), "OO")): [0.98, -0.50], ((("ACC", "FM"), "OO")): [0.01], ((("FM", "FM"), "OO")): [-0.01],
        (("company", "SS")): [0.99], ((("ACC", "PM"), "SS")): [-0.51], ((("ACC", "CL"), "SS")): [0.01],
        ((("CL", "CM"), "SS")): [-0.01], ((("ACC", "CO"), "OS")): [0.88], ((("ACC", "CM"), "OS")): [0.05],
    }
    bounds = {"OO": (-0.49, 0.97), "SS": (-0.50, 0.98), "OS": (0.06, 0.87)}
    sds = {"OO": 0.22, "SS": 0.2, "OS": 0.15}
    cr["r"] = np.nan
    for key, grp in cr.groupby("gkey", sort=True):
        kind = key[1]
        if key[0] in ("aspect", "company"):
            mean = OTHER_SS_MEAN[key[0]] if kind == "SS" else 0.3
        else:
            mean = PAIR_MEAN[key]
        sd = sds[kind] * (0.6 if key[0] == "company" else 1.0)
        lo, hi = bounds[kind]
        base = mean + sd * r.standard_normal(len(grp))
        cr.loc[grp.index, "r"] = fit_group(base, mean, lo, hi, plants.get(key, []), r)
    cr["r"] = cr["r"].round(2)
    tables = ["Table 1", "Table 2", "Table 3", "Appendix"]
    out = pd.DataFrame({
        "article_id": df.loc[cr["a"], "article_id"].to_numpy(),
        "corr_seq": cr["seq"].to_numpy(),
        "table_ref": [str(r.choice(tables, p=[0.25, 0.45, 0.2, 0.1])) for _ in range(len(cr))],
        "measure_a_code": cr["ca"], "measure_a_label": cr["la"],
        "measure_a_mode": cr["ma"].map({"O": "objective", "S": "subjective"}),
        "measure_b_code": cr["cb"], "measure_b_label": cr["lb"],
        "measure_b_mode": cr["mb"].map({"O": "objective", "S": "subjective"}),
        "r": cr["r"].to_numpy(),
    })
    # one table per article: same table_ref within an article
    first_tab = out.groupby("article_id")["table_ref"].transform("first")
    out["table_ref"] = first_tab
    return out.sort_values(["article_id", "corr_seq"]).reset_index(drop=True)


def protocol_table() -> pd.DataFrame:
    gmeta = {g[0]: g for g in GROUPS}
    rows = []
    for code in LEAVES:
        grp = code.split("_")[0] if code != "MISC" else "MISC"
        g = gmeta[grp]
        obj, subj = LABELS[code]
        rows.append({"indicator_code": code, "indicator_label": INDICATOR_LABEL[code], "protocol_group": grp,
                     "protocol_group_label": g[1], "aspect": g[2], "table3_subheading": g[3],
                     "is_other_slot": int(code.endswith("_OTH")),
                     "example_wording": (obj + subj)[0]})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# 7. Assemble
# --------------------------------------------------------------------------- #
def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    df, locked, special = build_truth(r)
    df = assign_labels(df, locked, r)
    log = screening_log(df, r)
    elig = log[log["_eligible_ix"] >= 0]
    df["article_id"] = df.index.map(dict(zip(elig["_eligible_ix"].astype(int), elig["article_id"])))
    log = log.drop(columns="_eligible_ix")
    arts, meas, res = coder_files(df, special, r)
    corr = correlations(df, locked, r)
    return {
        "screening_log.csv": log,
        "indicator_protocol.csv": protocol_table(),
        "coder_article_codes.csv": arts,
        "coder_measure_codes.csv": meas,
        "resolution_log.csv": res,
        "reported_correlations.csv": corr,
    }


_YN = {"desc": "", "values": ""}
CODEBOOK = {
    "screening_log.csv": {
        "description": "One row per candidate record found in the issue-by-issue search of the 15 journals, "
                       "with the screener's notes on the eligibility criteria. Eligible articles are coded in the "
                       "coder files; everything else was screened out. A few articles were logged twice.",
        "mimics": "Systematic-review screening log (search of journal tables of contents, 1981-2014 window)",
        "unit": "candidate record",
        "key": ["record_id"],
        "columns": {
            "record_id": "Screening record identifier (sorted by journal, year, issue, page)",
            "article_id": "Synthetic article identifier; eligible articles use the same id in the coder files. "
                          "A duplicate record carries its own id",
            "journal": {"desc": "Journal as typed by the screener (mostly the full title; five abbreviations "
                                "and one name in capitals)", "values": "15 journals"},
            "pub_year": ("Publication year", "year"),
            "issue": "Issue number within the volume year",
            "first_page": ("First page of the article (synthetic)", "page"),
            "doc_type": {"desc": "Document type", "values": "article / research note / review / meta-analysis"},
            "data_type": {"desc": "Kind of data used",
                          "values": "primary / secondary / primary and secondary / unclear (empirical) / none / simulated"},
            "perf_role": {"desc": "Role of performance in the analysis",
                          "values": "dependent variable / independent variable only"},
            "perf_unit": {"desc": "Whose performance is measured",
                          "values": "firm / business unit / product/brand / export venture / relationship/alliance / "
                                    "customer / consumer / salesperson / industry / other"},
            "marketing_iv": {"desc": "At least one marketing-related independent variable", "values": "1 = yes, 0 = no"},
            "choice_model": {"desc": "Consumer choice-model study (consumer decision perspective)",
                             "values": "1 = yes, 0 = no"},
            "outcome_note": "Screener's short note on the performance outcome(s) studied (free text)",
        },
    },
    "indicator_protocol.csv": {
        "description": "Part 1 of the coding protocol: the 59 performance indicators in 14 groups (each group "
                       "has an 'other' slot) plus the miscellaneous code, with the aspect each belongs to.",
        "mimics": "Coding protocol / codebook of a content analysis",
        "unit": "performance indicator",
        "key": ["indicator_code"],
        "columns": {
            "indicator_code": "Indicator code used by the coders (group prefix + item)",
            "indicator_label": "Indicator name (Table 3 row label)",
            "protocol_group": "Protocol group code (14 groups + MISC)",
            "protocol_group_label": "Protocol group name (p. 7)",
            "aspect": "Aspect of performance in Tables 2-3 (company and miscellaneous items sit outside the six aspects)",
            "table3_subheading": "Sub-heading under which the indicator is reported in Table 3",
            "is_other_slot": {"desc": "Indicator is the group's 'other' slot", "values": "1 = yes, 0 = no"},
            "example_wording": "Example of how the measure is worded in articles (synthetic)",
        },
    },
    "coder_article_codes.csv": {
        "description": "Article-level coding forms (parts 2-4 of the protocol): one row per eligible article "
                       "and coder (C1, C2), plus the lead investigator's re-coding (LEAD) of 30 random articles.",
        "mimics": "Content-analysis coding sheets, two independent coders + check coder",
        "unit": "article x coder",
        "key": ["article_id", "coder"],
        "columns": {
            "article_id": "Synthetic article identifier (links to screening_log)",
            "coder": {"desc": "Who coded the row", "values": "C1, C2 = the two coders; LEAD = lead investigator"},
            "theo_rationale": {"desc": "Performance formally defined and rationale given in the conceptual part",
                               "values": "Y / N"},
            "concept_approach": {"desc": "Conceptual approach to performance (from the theory section)",
                                 "values": "LAT = latent construct, SEP = separate constructs, AGG = aggregate "
                                           "construct, ND = not determinable"},
            "method_approach": {"desc": "Approach implied by the operationalisation (methods/results sections)",
                                "values": "LAT / SEP / AGG / ND"},
            "ref_absolute": {"desc": "Referent: absolute (no referent)", "values": "1 = ticked; C2 leaves unticked boxes blank"},
            "ref_temporal": {"desc": "Referent: temporal (vs. another period)", "values": "1 = ticked; C2 blank = not ticked"},
            "ref_inputs": {"desc": "Referent: relative to inputs (efficiency)", "values": "1 = ticked; C2 blank = not ticked"},
            "ref_competition": {"desc": "Referent: competition/industry", "values": "1 = ticked; C2 blank = not ticked"},
            "ref_goals": {"desc": "Referent: firm's goals", "values": "1 = ticked; C2 blank = not ticked"},
            "ref_stockmarket": {"desc": "Referent: stock market", "values": "1 = ticked; C2 blank = not ticked"},
            "hor_historical": {"desc": "Time horizon: historical", "values": "1 = ticked; C2 blank = not ticked"},
            "hor_current": {"desc": "Time horizon: current", "values": "1 = ticked; C2 blank = not ticked"},
            "hor_future": {"desc": "Time horizon: future", "values": "1 = ticked; C2 blank = not ticked"},
            "market_context": {"desc": "Market context of the study", "values": "B2C / B2B / BOTH / ND = not determinable"},
            "time_frame": {"desc": "Time frame of the performance assessment",
                           "values": "ONE-OFF / SHORT (< 12 months) / LONG / ND"},
            "data_source": {"desc": "Source of the performance data", "values": "PRIMARY / SECONDARY / BOTH / ND"},
            "assess_mode": {"desc": "Mode of performance assessment", "values": "OBJECTIVE / SUBJECTIVE / BOTH"},
            "reports_corr_matrix": {"desc": "Article reports a correlation matrix that includes its performance measure(s)",
                                    "values": "1 = yes, 0 = no"},
            "drivers_text": "Marketing drivers of performance examined (open-ended, not precoded; coders' own wording)",
            "coder_note": "Coder's remark (free text; usually empty)",
        },
    },
    "coder_measure_codes.csv": {
        "description": "Part 1 of the coding form: the performance measures each coder recorded for each article, "
                       "coded against the indicator protocol, with the wording used in the article.",
        "mimics": "Content-analysis coding sheets (multi-response item, long format)",
        "unit": "article x coder x measure",
        "key": ["article_id", "coder", "measure_seq"],
        "columns": {
            "article_id": "Synthetic article identifier",
            "coder": {"desc": "Who coded the row", "values": "C1 / C2 / LEAD"},
            "measure_seq": "Order in which the coder listed the measure",
            "indicator_code": "Protocol indicator code (see indicator_protocol.csv)",
            "label_in_article": "How the measure is named in the article (synthetic wording)",
        },
    },
    "resolution_log.csv": {
        "description": "Every field on which coders C1 and C2 disagreed, with the value agreed after discussion "
                       "with the lead investigator. Fields not listed here were coded identically by both coders.",
        "mimics": "Consensus/reconciliation log of a double-coded content analysis",
        "unit": "article x disagreeing field",
        "key": ["article_id", "field"],
        "columns": {
            "article_id": "Synthetic article identifier",
            "field": "Name of the disagreeing field in coder_article_codes, or 'indicator_codes' for the measure list",
            "value_c1": "Coder C1's value (measure lists: sorted codes joined by ';')",
            "value_c2": "Coder C2's value (blank boxes shown as 0)",
            "resolved_value": "Consensus value used in the final data set",
        },
    },
    "reported_correlations.csv": {
        "description": "Correlations between performance measures transcribed from the articles that report them "
                       "(one row per pair of measures within an article).",
        "mimics": "Extraction sheet for Appendix D (correlations reported in the primary studies)",
        "unit": "article x pair of performance measures",
        "key": ["article_id", "corr_seq"],
        "columns": {
            "article_id": "Synthetic article identifier",
            "corr_seq": "Pair number within the article",
            "table_ref": "Where in the article the correlation appears",
            "measure_a_code": "Indicator code of the first measure",
            "measure_a_label": "Wording of the first measure in the article",
            "measure_a_mode": {"desc": "Mode of the first measure", "values": "objective / subjective"},
            "measure_b_code": "Indicator code of the second measure",
            "measure_b_label": "Wording of the second measure in the article",
            "measure_b_mode": {"desc": "Mode of the second measure", "values": "objective / subjective"},
            "r": ("Reported correlation coefficient (two decimals)", "-1 to 1"),
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    for name, d in build(r).items():
        ms.save_csv(d, DATA_DIR, name, decimals=3)
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
