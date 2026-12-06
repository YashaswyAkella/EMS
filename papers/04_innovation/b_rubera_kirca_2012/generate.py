"""
Synthetic raw data for:
    Rubera, G., & Kirca, A. H. (2012), "Firm Innovativeness and Its Performance Outcomes:
    A Meta-Analytic Review and Theoretical Integration," Journal of Marketing, 76(3), 130-147.

What the methodology section describes (paraphrased; printed page numbers of the article):
    - Literature retrieval and screening: electronic search of 15 marketing and management
      journals, an issue-by-issue search, listserv calls for unpublished work and the
      reference lists of earlier reviews; three inclusion rules (p. 136)
                                                          -> data/studies.csv
    - Coding form, context of every independent sample (country, industry, firm size,
      advertising intensity), coded with the criteria of Table 1 (p. 137)
                                                          -> data/samples.csv
    - Coding form, every bivariate statistic between two constructs of the model: a
      correlation, or a t, F or chi-square that can be converted to one, with its sample
      size and the reliabilities of both measures (pp. 136-137; Tables 2, 3 and 7)
                                                          -> data/effect_sizes.csv
    - Intercoder reliability: a second coder independently coded 35 randomly selected
      studies (p. 136)                                    -> data/double_coding.csv

The data are synthetic. Study labels, journals and datasets are fictitious; only the
design (counts, sample sizes, measure types, mean correlations, moderator directions)
follows the paper. See README.md, section 5, for what was matched and what was assumed.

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

TITLE = "Rubera & Kirca (2012), Firm Innovativeness and Its Performance Outcomes"
SEED = 20270402  # any fixed integer; keeps the data identical on every run
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants taken from the paper (printed page numbers)
# --------------------------------------------------------------------------- #
OUTCOMES = ["MP", "FP", "FV"]  # market position, financial position, firm value (Table 1, p. 137)
N_STUDIES = 153  # p. 131 and p. 136: 159 independent samples reported in 153 studies
N_SAMPLES = 159
K_TARGET = {"MP": 159, "FP": 140, "FV": 77}  # effects per relationship: Table 2 (p. 139), Table 6 (p. 142)
N_TARGET = {"MP": 36814, "FP": 33544, "FV": 35368}  # total sample size: Table 2
STUDIES_TARGET = {"MP": 86, "FP": 77, "FV": 36}  # number of studies: Table 6
# Corrected (reliability-adjusted, N-weighted) mean correlations, Table 2. For firm value the
# paper prints .162, but its sub-measures average about .18 and its CI is centred on .177;
# we use .170 (see README section 5).
RHO_TARGET = {"MP": 0.176, "FP": 0.146, "FV": 0.170}
# Table 2 rows by performance measure: (number of effects, total N, corrected mean r).
# "other" = remaining effects of the relationship (measures with < 10 effects; Table 2 note a).
SUBMEASURES = {
    "MP": {"sales": (101, 25684, 0.169), "market_share": (31, 4972, 0.128),
           "sales_growth": (23, 5562, 0.166), "other": (4, 596, None)},
    "FP": {"overall_profitability": (37, 8037, 0.076), "roa": (47, 10738, 0.159),
           "roi": (13, 3006, 0.180), "roe": (15, 5614, 0.197), "ros": (12, 2571, 0.152),
           "other": (16, 3578, None)},
    "FV": {"tobins_q": (29, 10103, 0.188), "market_cap": (20, 7211, 0.234),
           "stock_returns": (14, 5470, 0.127), "mtb": (11, 11790, 0.162), "other": (3, 794, None)},
}
# Table 3 (p. 140): meta-analytic correlation matrix, (k effects, total N, N-weighted mean r)
VARS = ["INN", "MP", "FP", "FV", "ADV", "PD", "AGE", "INT", "CI", "CUST", "COMP", "IFC", "LO", "EU"]
TABLE3 = {
    ("FV", "MP"): (25, 6855, 0.120), ("FV", "FP"): (33, 15968, 0.309), ("FV", "INN"): (77, 35368, 0.164),
    ("FV", "ADV"): (12, 4473, 0.089), ("FV", "PD"): (10, 6121, -0.048), ("FV", "AGE"): (10, 6075, -0.010),
    ("FV", "INT"): (15, 7061, 0.104), ("FV", "CI"): (8, 2150, -0.013),
    ("MP", "FP"): (41, 10711, 0.174), ("MP", "INN"): (159, 36814, 0.140), ("MP", "ADV"): (18, 4196, 0.071),
    ("MP", "PD"): (43, 15958, 0.112), ("MP", "AGE"): (34, 11137, 0.140), ("MP", "INT"): (16, 5545, 0.123),
    ("MP", "CI"): (27, 8434, 0.052),
    ("FP", "INN"): (140, 33544, 0.136), ("FP", "ADV"): (22, 7527, 0.071), ("FP", "PD"): (44, 14781, -0.010),
    ("FP", "AGE"): (20, 10409, -0.010), ("FP", "INT"): (23, 6771, 0.121), ("FP", "CI"): (19, 5414, -0.044),
    ("INN", "ADV"): (35, 9339, 0.089), ("INN", "PD"): (87, 32729, 0.008), ("INN", "AGE"): (81, 24430, 0.060),
    ("INN", "INT"): (86, 20714, 0.112), ("INN", "CI"): (67, 22421, 0.008),
    ("ADV", "PD"): (21, 7416, -0.048), ("ADV", "AGE"): (6, 1933, 0.023), ("ADV", "INT"): (10, 7549, 0.106),
    ("ADV", "CI"): (8, 1126, 0.034), ("PD", "AGE"): (14, 6097, 0.211), ("PD", "INT"): (6, 3363, 0.092),
    ("PD", "CI"): (16, 8886, 0.055), ("AGE", "INT"): (9, 4916, -0.001), ("AGE", "CI"): (21, 7937, 0.061),
    ("INT", "CI"): (5, 998, -0.004),
}
# Table 7 (p. 143): correlations of the omitted variables (customer orientation, competitor
# orientation, interfunctional coordination, learning orientation, environmental
# uncertainty). The paper gives no k for these cells: the k values are ASSUMED, except the
# three "N.A." cells, which the paper says come from a single study (k = 1).
TABLE7 = {
    ("CUST", "COMP"): (18, 0.46), ("CUST", "IFC"): (14, 0.54), ("COMP", "IFC"): (14, 0.53),
    ("CUST", "LO"): (6, 0.51), ("COMP", "LO"): (6, 0.45), ("IFC", "LO"): (6, 0.52),
    ("CUST", "EU"): (8, 0.21), ("COMP", "EU"): (8, 0.21), ("IFC", "EU"): (6, 0.32), ("LO", "EU"): (3, 0.10),
    ("CI", "CUST"): (8, 0.28), ("CI", "COMP"): (8, 0.32), ("CI", "IFC"): (6, 0.18), ("CI", "LO"): (3, -0.03),
    ("CI", "EU"): (7, 0.23),
    ("INN", "CUST"): (30, 0.38), ("INN", "COMP"): (28, 0.35), ("INN", "IFC"): (22, 0.21),
    ("INN", "LO"): (14, 0.01), ("INN", "EU"): (20, 0.15),
    ("MP", "CUST"): (16, 0.08), ("MP", "COMP"): (15, 0.09), ("MP", "IFC"): (12, 0.15),
    ("MP", "LO"): (8, 0.08), ("MP", "EU"): (10, 0.04),
    ("FP", "CUST"): (14, 0.11), ("FP", "COMP"): (13, 0.04), ("FP", "IFC"): (10, 0.16),
    ("FP", "LO"): (7, 0.17), ("FP", "EU"): (1, None),
    ("FV", "CUST"): (3, 0.02), ("FV", "COMP"): (3, 0.16), ("FV", "IFC"): (1, None),
    ("FV", "LO"): (1, None), ("FV", "EU"): (2, 0.03),
}
UNTABLED_R = 0.03  # ASSUMED correlation for pairs that appear in neither table (e.g. learning orientation-firm age)

# Table 6 (p. 142): HLM moderator estimates by outcome. They are used as the direction and
# rough size of the built-in moderator effects (on Fisher z of corrected correlations).
# Successive-difference coding of the innovativeness conceptualisation: inputs = (0, 0),
# outputs = (1, 0), culture = (1, 1), so out_vs_in = outputs - inputs, cult_vs_out = culture - outputs.
TABLE6 = {
    "MP": dict(large=0.13, adv_high=0.27, hightech=0.19, western=0.25, out_vs_in=0.14, cult_vs_out=0.14,
               radical=0.24, obj_innov=-0.02, obj_perf=-0.03, manufacturing=-0.17, mkt_vs_mgmt=-0.10,
               mkt_vs_ib=-0.04, year=-0.01),
    "FP": dict(large=0.09, adv_high=0.04, hightech=0.16, western=0.07, out_vs_in=0.22, cult_vs_out=0.16,
               radical=0.14, obj_innov=-0.11, obj_perf=0.10, manufacturing=0.08, mkt_vs_mgmt=0.04,
               mkt_vs_ib=0.02, year=0.02),
    "FV": dict(large=-0.21, adv_high=0.36, hightech=-0.33, western=0.0, out_vs_in=-0.13, cult_vs_out=0.12,
               radical=0.22, obj_innov=-0.08, obj_perf=0.0, manufacturing=-0.08, mkt_vs_mgmt=-0.15,
               mkt_vs_ib=-0.05, year=0.03),
}
N_DOUBLE_CODED = 35  # p. 136: second author coded 35 randomly selected studies; ~90% agreement

# Built-in moderator effects = Table 6, except where a paper estimate is too small to survive
# sampling noise in 140 effects (ASSUMED larger, same sign).
DGP_COEF = {o: dict(c) for o, c in TABLE6.items()}
DGP_COEF["FP"]["adv_high"] = 0.10  # paper .04 (.02)

# ASSUMED design choices (the paper is silent on these; see README section 5)
OUTCOME_SETS = {  # how the 153 studies split over the outcomes they report (gives 86 / 77 / 36 studies)
    ("MP",): 58, ("FP",): 49, ("FV",): 15, ("MP", "FP"): 10, ("MP", "FV"): 3, ("FP", "FV"): 3,
    ("MP", "FP", "FV"): 15,
}
N_TWO_SAMPLE_STUDIES = N_SAMPLES - N_STUDIES  # 6 studies report two independent samples
SIGMA_STUDY = {"MP": 0.17, "FP": 0.07, "FV": 0.04}  # study-level random effect (Fisher z)
SIGMA_EFFECT = {"MP": 0.25, "FP": 0.07, "FV": 0.03}  # effect-level residual (Fisher z)
# Effects measured with performance BEFORE innovativeness are stronger for MP and FV
# (reverse causality, p. 139; Table 5, p. 142). Shift in Fisher z (assumed size).
REVERSE_TIMING_SHIFT = {"MP": 0.30, "FP": 0.0, "FV": 0.15}
ADV_CUTOFF = 2.0  # advertising/sales (%) above which a sample counts as "high advertising" (assumed)
SIZE_CUTOFF = 500  # employees; Table 1 (p. 137): small < 500, large > 500

# --------------------------------------------------------------------------- #
# 2. Coding vocabulary: how primary studies label their measures (synthetic wording)
# --------------------------------------------------------------------------- #
# (conceptualisation, novelty, source) -> measure labels
INNOV_LABELS = {
    ("input", "", "archival"): ["R&D intensity (R&D expenditure / sales)", "R&D expenditure (log)",
                                "patent count", "patent applications"],
    ("input", "", "survey item"): ["R&D spending relative to competitors"],
    ("output", "", "archival"): ["new product introductions (count)", "new product announcements (count)",
                                 "new services launched (count)"],
    ("output", "", "survey item"): ["number of new products launched in past three years"],
    ("culture", "", "survey scale"): ["innovativeness as openness to new ideas", "propensity to innovate",
                                      "innovation orientation", "innovation focus"],
    ("output", "radical", "archival"): ["radical new products launched (count)",
                                        "pioneering products launched (count)",
                                        "breakthrough innovations (count)"],
    ("output", "incremental", "archival"): ["incremental new products launched (count)",
                                            "product improvements launched (count)"],
    ("output", "radical", "survey scale"): ["exploratory innovation", "radical product innovation"],
    ("output", "incremental", "survey scale"): ["exploitative innovation", "incremental product innovation"],
}
# (outcome, sub-measure) -> {source: labels}
PERF_LABELS = {
    ("MP", "sales"): {"archival": ["sales revenue (log)", "sales revenue"],
                      "survey scale": ["sales performance relative to competitors"]},
    ("MP", "market_share"): {"archival": ["market share"], "survey scale": ["relative market share"]},
    ("MP", "sales_growth"): {"archival": ["sales growth (annual %)"],
                             "survey scale": ["sales growth relative to competitors"]},
    ("MP", "other"): {"archival": ["revenue per employee"], "survey scale": ["export sales performance"]},
    ("FP", "overall_profitability"): {"archival": ["net income"], "survey scale": ["overall profitability"]},
    ("FP", "roa"): {"archival": ["return on assets (ROA)"], "survey item": ["ROA relative to competitors"]},
    ("FP", "roi"): {"archival": ["return on investment (ROI)"], "survey item": ["ROI relative to competitors"]},
    ("FP", "roe"): {"archival": ["return on equity (ROE)"], "survey item": ["ROE relative to competitors"]},
    ("FP", "ros"): {"archival": ["return on sales (ROS)"], "survey item": ["ROS relative to competitors"]},
    ("FP", "other"): {"archival": ["earnings per share", "operating cash flow / total assets"],
                      "survey scale": ["cost efficiency"]},
    ("FV", "tobins_q"): {"archival": ["Tobin's q"]},
    ("FV", "market_cap"): {"archival": ["market capitalization (log)", "market value of equity"]},
    ("FV", "stock_returns"): {"archival": ["annual stock return", "cumulative abnormal stock return"]},
    ("FV", "mtb"): {"archival": ["market-to-book ratio"]},
    ("FV", "other"): {"archival": ["price-earnings ratio", "enterprise value (log)"]},
}
CONTROL_LABELS = {  # construct -> {data type of the sample: (label, source)}
    "ADV": {"archival": ("advertising intensity (advertising expenditure / sales)", "archival"),
            "survey": ("advertising spending relative to competitors", "survey item")},
    "PD": {"archival": ("product diversification (entropy index)", "archival"),
           "archival2": ("number of business segments", "archival"),
           "survey": ("breadth of product lines", "survey item")},
    "AGE": {"archival": ("firm age (years since founding)", "archival"),
            "archival2": ("firm age (log of years)", "archival"),
            "survey": ("firm age (years since founding)", "survey item")},
    "INT": {"archival": ("intangible assets / total assets", "archival"),
            "survey": ("intangible resources", "survey scale")},
    "CI": {"archival": ("industry concentration (four-firm ratio)", "archival"),
           "survey": ("competitive intensity", "survey scale")},
    "CUST": {"survey": ("customer orientation", "survey scale")},
    "COMP": {"survey": ("competitor orientation", "survey scale")},
    "IFC": {"survey": ("interfunctional coordination", "survey scale")},
    "LO": {"survey": ("learning orientation", "survey scale")},
    "EU": {"survey": ("environmental uncertainty", "survey scale"),
           "survey2": ("market turbulence", "survey scale")},
}
REVERSE_KEYED = {"industry concentration (four-firm ratio)"}  # high concentration = LOW competitive intensity

WESTERN = ["USA"] * 8 + ["UK", "UK", "Germany", "Germany", "Netherlands", "France", "Italy", "Spain",
                         "Canada", "Australia", "Sweden", "Finland", "Norway", "Denmark", "Belgium",
                         "Switzerland", "Austria", "New Zealand", "Ireland"]
NON_WESTERN = ["China", "China", "China", "Taiwan", "South Korea", "Japan", "Turkey", "India",
               "Malaysia", "Singapore", "Thailand", "Brazil"]
INDUSTRIES = {  # group -> (description as recorded from the study, sector as reported)
    "high": [("aircraft and aerospace manufacturers", "manufacturing"), ("biotechnology firms", "manufacturing"),
             ("telecommunications equipment makers", "manufacturing"),
             ("computer and office equipment manufacturers", "manufacturing"),
             ("pharmaceutical companies", "manufacturing"), ("semiconductor producers", "manufacturing")],
    "low": [("household appliance manufacturers", "manufacturing"), ("commercial banks", "services"),
            ("construction contractors", "services"), ("film, music and entertainment companies", "services"),
            ("food processors", "manufacturing")],
    "unlisted": [("automotive suppliers", "manufacturing"), ("chemical producers", "manufacturing"),
                 ("industrial machinery makers", "manufacturing"), ("retail chains", "services"),
                 ("hotels", "services"), ("logistics service providers", "services")],
    "cross": [("manufacturers from several industries", "manufacturing"),
              ("manufacturing and service firms from several industries", "manufacturing and services"),
              ("service firms from several industries", "services"),
              ("listed firms from many two-digit SIC industries", "manufacturing and services")],
}
SEARCHED_JOURNALS = {f"Journal_{i:02d}": f for i, f in
                     enumerate(["marketing"] * 8 + ["management"] * 6 + ["international business"], 1)}
OTHER_JOURNALS = {"Journal_16": "marketing", "Journal_17": "marketing", "Journal_18": "marketing",
                  "Journal_19": "management", "Journal_20": "management", "Journal_21": "management",
                  "Journal_22": "international business", "Journal_23": "international business",
                  "Journal_24": "international business", "Journal_25": "international business"}


# --------------------------------------------------------------------------- #
# 3. Helpers
# --------------------------------------------------------------------------- #
def pick(r: np.random.Generator, seq):
    return seq[int(r.integers(len(seq)))]


def sampling_sd(rho: np.ndarray, n: np.ndarray) -> np.ndarray:
    """Large-sample standard deviation of a sample correlation."""
    return (1 - rho**2) / np.sqrt(np.maximum(n - 1, 2))


def stack(frames: list[pd.DataFrame]) -> pd.DataFrame:
    """Row-bind tables; all-missing columns are cast to float first (pandas 1.5 and 2.x agree)."""
    out = []
    for f in frames:
        f = f.copy()
        for c in f.columns:
            if f[c].isna().all():
                f[c] = f[c].astype(float)
        out.append(f)
    return pd.concat(out, ignore_index=True)


def citation(r: np.random.Generator, year: int) -> str:
    a, b = r.integers(1, 400, size=2)
    style = r.random()
    if style < 0.35:
        return f"Author_{a:03d} ({year})"
    if style < 0.70:
        return f"Author_{a:03d} & Author_{b:03d} ({year})"
    return f"Author_{a:03d} et al. ({year})"


# --------------------------------------------------------------------------- #
# 4. Studies and samples (included in the meta-analysis)
# --------------------------------------------------------------------------- #
def draw_studies(r: np.random.Generator) -> pd.DataFrame:
    sets = [s for s, n in OUTCOME_SETS.items() for _ in range(n)]
    sets = [sets[i] for i in r.permutation(len(sets))]
    rows = []
    for oset in sets:
        if "FV" in oset:
            dtype = "survey+archival" if r.random() < 0.20 else "archival"
        else:
            dtype = str(r.choice(["survey", "archival", "survey+archival", "archival+survey"],
                                 p=[0.52, 0.24, 0.14, 0.10]))
        u = r.random()
        pub_type = ("journal article" if u < 0.93 else "working paper" if u < 0.96
                    else "doctoral dissertation" if u < 0.98 else "conference paper")
        field = str(r.choice(["marketing", "management", "international business"], p=[0.45, 0.38, 0.17]))
        if pub_type == "journal article":
            year = int(2009 - min(23, int(r.exponential(6.5))))
            searched = r.random() < (0.45 if field == "international business" else 0.80)
            pool = SEARCHED_JOURNALS if searched else OTHER_JOURNALS
            outlet = pick(r, [j for j, f in pool.items() if f == field])
            route = (("electronic database search" if r.random() < 0.8 else "issue-by-issue search")
                     if searched else "reference lists of earlier reviews")
        else:
            year = int(r.integers(2006, 2011))
            prefix = {"working paper": "WorkingPaper", "doctoral dissertation": "Dissertation",
                      "conference paper": "Proceedings"}[pub_type]
            outlet = f"{prefix}_{int(r.integers(1, 6)):02d}"
            route = "listserv request"
        level = "business unit" if (dtype == "survey" and r.random() < 0.3) else "firm"
        rows.append({"_outcomes": oset, "_dtype": dtype, "pub_type": pub_type, "pub_year": year,
                     "outlet_label": outlet, "outlet_field": field, "search_route": route,
                     "analysis_level": level})
    st = pd.DataFrame(rows)
    st["n_samples_reported"] = 1
    cand = st.index[(st["_dtype"] == "survey") & st["_outcomes"].map(lambda s: "FV" not in s)]
    st.loc[r.choice(cand, size=N_TWO_SAMPLE_STUDIES, replace=False), "n_samples_reported"] = 2
    return st


def draw_samples(r: np.random.Generator, st: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for i, s in st.iterrows():
        fv = "FV" in s["_outcomes"]
        dtype = s["_dtype"]
        for j in range(int(s["n_samples_reported"])):
            # country (two-sample studies are cross-national: one Western, one non-Western sample)
            if s["n_samples_reported"] == 2:
                country = pick(r, WESTERN) if j == 0 else pick(r, NON_WESTERN)
            elif fv:
                country = "USA" if r.random() < 0.85 else pick(r, WESTERN)
            else:
                u = r.random()
                country = pick(r, WESTERN) if u < 0.72 else (pick(r, NON_WESTERN) if u < 0.95 else
                                                              "multiple countries")
            # sample size and its unit
            if dtype == "survey":
                n0 = ms.lognormal_mean_sd(190, 110, 1, r)[0]
                unit = "business units" if s["analysis_level"] == "business unit" else "firms"
            elif dtype in ("survey+archival", "archival+survey"):
                n0 = ms.lognormal_mean_sd(175, 90, 1, r)[0]
                unit = "firms"
            else:
                n0 = ms.lognormal_mean_sd(600 if fv else 330, 650 if fv else 380, 1, r)[0]
                unit = "firm-years" if r.random() < (0.35 if fv else 0.20) else "firms"
            # industry: large archival panels usually span many industries
            if dtype == "archival" and n0 > 400:
                p_grp = [0.28, 0.10, 0.07, 0.55]
            elif fv:
                p_grp = [0.45, 0.20, 0.10, 0.25]
            else:
                p_grp = [0.33, 0.26, 0.14, 0.27]
            grp = str(r.choice(["high", "low", "unlisted", "cross"], p=p_grp))
            industry, sector = pick(r, INDUSTRIES[grp])
            # firm size: latent mean number of employees; the coder sees it only if reported
            large = (dtype == "archival" and n0 > 400) or r.random() < (0.70 if fv else 0.62)  # big panels: listed firms
            emp = (float(np.clip(np.exp(r.normal(np.log(2500), 0.9)), 520, 90000)) if large
                   else float(np.clip(np.exp(r.normal(np.log(140), 0.6)), 8, 480)))
            u = r.random()
            if u < 0.55:
                emp_rep, size_note = round(emp), ""
            elif u < 0.80:
                emp_rep = None
                size_note = (pick(r, ["large corporations (top 1,000 by sales)",
                                      "listed manufacturers with more than 1,000 employees"]) if large
                             else pick(r, ["small and medium-sized enterprises", "new technology ventures"]))
            else:
                emp_rep, size_note = None, ""
            # advertising intensity (advertising / sales, %): latent; reported mostly by archival
            # studies. Cross-industry samples sit near the overall average.
            med = 1.0 if fv else ADV_CUTOFF  # firm-value samples lean towards R&D-heavy, low-advertising firms
            adv = float(np.clip(np.exp(r.normal(np.log(med), 0.3 if grp == "cross" else 0.8)), 0.05, 25))
            p_rep = {"archival": 0.65, "survey+archival": 0.45, "archival+survey": 0.40, "survey": 0.30}[dtype]
            adv_rep = round(adv, 2) if r.random() < p_rep else None
            last = int(s["pub_year"]) - int(r.integers(1, 4))
            period = (f"{last - int(r.integers(2, 9))}-{last}" if dtype != "survey"
                      else f"survey fielded {last}")
            rows.append({"_study_idx": i, "_large": int(large), "_adv_pct": adv, "_grp": grp,
                         "_n0": max(40.0, n0), "country": country, "industry_description": industry,
                         "sector_reported": sector, "employees_mean": emp_rep, "size_note": size_note,
                         "adv_sales_pct": adv_rep, "n_unit": unit, "data_period": period})
    return pd.DataFrame(rows)


def draw_innov_measures(r: np.random.Generator, sm: pd.DataFrame, st: pd.DataFrame) -> list[list[dict]]:
    """Innovativeness measures used in each sample (labels as the study reports them)."""
    out = []
    for _, s in sm.iterrows():
        dtype = st.loc[s["_study_idx"], "_dtype"]
        fv = "FV" in st.loc[s["_study_idx"], "_outcomes"]
        k = int(r.choice([1, 2, 3], p=[0.55, 0.33, 0.12]))
        if dtype in ("archival", "archival+survey"):
            types = [("input", "", "archival"), ("output", "", "archival"),
                     ("output", "radical", "archival"), ("output", "incremental", "archival")]
            p = [0.70, 0.16, 0.08, 0.06] if fv else [0.50, 0.34, 0.09, 0.07]
        else:
            types = [("culture", "", "survey scale"), ("output", "radical", "survey scale"),
                     ("output", "incremental", "survey scale"), ("input", "", "survey item"),
                     ("output", "", "survey item")]
            p = [0.50, 0.09, 0.07, 0.14, 0.20] if dtype == "survey" else [0.55, 0.08, 0.07, 0.10, 0.20]
        chosen: list[dict] = []
        while len(chosen) < k:
            t = types[int(r.choice(len(types), p=p))]
            free = [lab for lab in INNOV_LABELS[t] if lab not in [c["label"] for c in chosen]]
            if not free:
                continue
            lab = pick(r, free)
            alpha = float(r.uniform(0.68, 0.93)) if t[2] == "survey scale" else None
            chosen.append({"label": lab, "concept": t[0], "novelty": t[1], "source": t[2],
                           "alpha": alpha, "alpha_rep": (round(alpha, 2) if alpha and r.random() < 0.85
                                                         else None)})
        out.append(chosen)
    return out


# --------------------------------------------------------------------------- #
# 5. Structure of the innovativeness-performance effects (exact k, N, sub-measures)
# --------------------------------------------------------------------------- #
def allocate_perf_slots(r: np.random.Generator, sm, st, innov) -> np.ndarray:
    """Number of performance measures per sample and outcome so that k matches Table 2 exactly."""
    n_innov = np.array([len(m) for m in innov])
    n_perf = np.zeros((len(sm), 3), dtype=int)
    for o_i, o in enumerate(OUTCOMES):
        has = sm["_study_idx"].map(lambda i: o in st.loc[i, "_outcomes"]).to_numpy()
        n_perf[has, o_i] = 1
        deficit = K_TARGET[o] - int((n_innov * n_perf[:, o_i]).sum())
        n_out = sm["_study_idx"].map(lambda i: len(st.loc[i, "_outcomes"])).to_numpy()
        while deficit > 0:
            cand = np.flatnonzero(has & (n_perf[:, o_i] < 3) & (n_innov <= deficit))
            w = n_out[cand].astype(float) ** 2
            s = int(r.choice(cand, p=w / w.sum()))
            n_perf[s, o_i] += 1
            deficit -= n_innov[s]
    return n_perf


def calibrate_sizes(r, sm, eff: pd.DataFrame) -> pd.DataFrame:
    """Scale sample sizes so the total N of each relationship equals Table 2 (exactly)."""
    n = sm["_n0"].to_numpy().copy()
    for _ in range(200):
        for o in OUTCOMES:
            e = eff[eff["outcome"] == o]
            tot = float((n[e["_s"]] * e["_frac"]).sum())
            idx = np.unique(e["_s"])
            n[idx] *= (N_TARGET[o] / tot) ** 0.7
    sm["_n"] = np.maximum(30, np.round(n)).astype(int)
    eff["n"] = np.maximum(25, np.round(sm["_n"].to_numpy()[eff["_s"]] * eff["_frac"])).astype(int)
    # absorb the rounding residual in a sample that has exactly one effect in total
    per_sample = eff.groupby("_s").size()
    for o in OUTCOMES:
        resid = N_TARGET[o] - int(eff.loc[eff["outcome"] == o, "n"].sum())
        single = [s for s in per_sample.index[per_sample == 1]
                  if (eff.loc[eff["_s"] == s, "outcome"] == o).all() and sm.loc[s, "_n"] + resid > 60]
        if single:
            s = int(single[0])
            sm.loc[s, "_n"] += resid
            eff.loc[eff["_s"] == s, "n"] += resid
        else:  # fall back: absorb it in the largest effect of the relationship
            e_big = eff.loc[eff["outcome"] == o, "n"].idxmax()
            eff.loc[e_big, "n"] += resid
            s = int(eff.loc[e_big, "_s"])
            sm.loc[s, "_n"] = max(int(sm.loc[s, "_n"]), int(eff.loc[e_big, "n"]))
    return eff


def assign_submeasures(r: np.random.Generator, eff: pd.DataFrame) -> pd.DataFrame:
    """Give each performance slot a sub-measure (sales, ROA, Tobin's q, ...) so that the
    number of effects and total N per sub-measure come close to Table 2."""
    eff["submeasure"] = ""
    for o in OUTCOMES:
        e = eff[eff["outcome"] == o]
        slots = e.groupby(["_s", "_slot"]).agg(k=("n", "size"), N=("n", "sum")).reset_index()
        cats = list(SUBMEASURES[o])
        tk = np.array([SUBMEASURES[o][c][0] for c in cats], float)
        tn = np.array([SUBMEASURES[o][c][1] for c in cats], float)
        sk, sn = np.full(len(tk), 0.4), 0.06 * tn
        wk, wn = slots["k"].to_numpy(float), slots["N"].to_numpy(float)
        grp = slots["_s"].to_numpy()
        a = r.choice(len(cats), size=len(slots), p=tk / tk.sum())
        for s in np.unique(grp):  # make categories distinct within a sample
            idx = np.flatnonzero(grp == s)
            a[idx] = r.permutation(len(cats))[: len(idx)]

        def loss(a_):
            kk = np.bincount(a_, weights=wk, minlength=len(cats))
            nn = np.bincount(a_, weights=wn, minlength=len(cats))
            return float((((kk - tk) / sk) ** 2).sum() + (((nn - tn) / sn) ** 2).sum())

        cur = loss(a)
        for _ in range(25000):
            i, j = r.integers(len(slots), size=2)
            b = a.copy()
            if r.random() < 0.5:
                b[i], b[j] = a[j], a[i]
            else:
                b[i] = r.integers(len(cats))
            ok = all(len(set(b[grp == g])) == (grp == g).sum() for g in {grp[i], grp[j]})
            if ok:
                new = loss(b)
                if new <= cur:
                    a, cur = b, new
        slots["submeasure"] = [cats[x] for x in a]
        m = e.merge(slots[["_s", "_slot", "submeasure"]], on=["_s", "_slot"], how="left",
                    suffixes=("_old", ""))
        eff.loc[e.index, "submeasure"] = m["submeasure"].to_numpy()
    return eff


# --------------------------------------------------------------------------- #
# 6. Which samples report a full correlation matrix (Tables 3 and 7)
# --------------------------------------------------------------------------- #
def choose_matrix_content(r, sm, st, n_innov, n_perf):
    """Decide, per sample, whether the study reports correlations beyond innovativeness-
    performance, and which control and omitted variables it measured, so that the
    number of correlations per cell is close to Table 3 (and to the assumed k for Table 7)."""
    S, V = len(sm), len(VARS)
    vi = {v: i for i, v in enumerate(VARS)}
    n = sm["_n"].to_numpy(float)
    survey_like = sm["_study_idx"].map(lambda i: st.loc[i, "_dtype"] != "archival").to_numpy()
    tk = np.full((V, V), np.nan)
    sk = np.full((V, V), np.nan)
    tn = np.full((V, V), np.nan)
    for (a, b), (k, N, _) in TABLE3.items():
        i, j = sorted((vi[a], vi[b]))
        if {a, b} & {"INN"} and {a, b} & set(OUTCOMES):
            continue  # fixed by the effect structure
        tk[i, j], sk[i, j], tn[i, j] = k, max(1.5, 0.06 * k), N
    for (a, b), (k, _) in TABLE7.items():
        i, j = sorted((vi[a], vi[b]))
        tk[i, j], sk[i, j] = k, (0.3 if k == 1 else max(1.5, 0.15 * k))
    for a in ["CUST", "COMP", "IFC", "LO", "EU"]:
        for b in ["ADV", "PD", "AGE", "INT"]:
            i, j = sorted((vi[a], vi[b]))
            tk[i, j], sk[i, j] = 0, 4.0
    full = (r.random(S) < 0.6).astype(int)
    ctrl = (r.random((S, 5)) < 0.3).astype(int)
    omit = ((r.random((S, 5)) < 0.15) & survey_like[:, None]).astype(int)

    def row(s):
        v = np.zeros(V)
        v[0] = n_innov[s]
        v[1:4] = n_perf[s] * full[s]
        v[4:9] = ctrl[s] * full[s]
        v[9:14] = omit[s] * full[s]
        return v

    M = np.array([row(s) for s in range(S)])
    C = M.T @ M
    CN = M.T @ (M * n[:, None])
    iu = np.triu_indices(V, 1)
    mask_k = ~np.isnan(tk[iu])
    mask_n = ~np.isnan(tn[iu])

    def loss(C_, CN_):
        a = ((C_[iu][mask_k] - tk[iu][mask_k]) / sk[iu][mask_k]) ** 2
        b = ((CN_[iu][mask_n] - tn[iu][mask_n]) / (0.10 * tn[iu][mask_n])) ** 2
        return float(a.sum() + 0.5 * b.sum())

    cur = loss(C, CN)
    n_iter = 60000
    for it in range(n_iter):
        temp = 2.0 * (1 - it / n_iter) + 0.01
        s = int(r.integers(S))
        bit = int(r.integers(11))
        if bit >= 6 and not survey_like[s]:
            continue
        old = M[s].copy()
        if bit == 0:
            full[s] ^= 1
        elif bit <= 5:
            ctrl[s, bit - 1] ^= 1
        else:
            omit[s, bit - 6] ^= 1
        new_row = row(s)
        C2 = C + np.outer(new_row, new_row) - np.outer(old, old)
        CN2 = CN + n[s] * (np.outer(new_row, new_row) - np.outer(old, old))
        new = loss(C2, CN2)
        if new <= cur or r.random() < np.exp(-(new - cur) / temp):
            M[s], C, CN, cur = new_row, C2, CN2, new
        else:  # undo
            if bit == 0:
                full[s] ^= 1
            elif bit <= 5:
                ctrl[s, bit - 1] ^= 1
            else:
                omit[s, bit - 6] ^= 1
    return full, ctrl * full[:, None], omit * full[:, None]


# --------------------------------------------------------------------------- #
# 7. Effect sizes: innovativeness-performance (moderated DGP) and other cells
# --------------------------------------------------------------------------- #
def innov_perf_r(r, eff: pd.DataFrame, sm, st) -> pd.DataFrame:
    """Observed correlations for the innovativeness-performance effects.

    Fisher z of the reliability-corrected correlation = outcome intercept + Table 6
    moderator effects + sub-measure shift + reverse-timing shift + study effect + noise.
    The observed r is the corrected correlation attenuated by the reliabilities of the two
    measures plus sampling error."""
    s_idx = eff["_s"].to_numpy()
    study = sm["_study_idx"].to_numpy()[s_idx]
    grp = sm["_grp"].to_numpy()[s_idx]
    ctry = sm["country"].to_numpy()[s_idx]
    sector = sm["sector_reported"].to_numpy()[s_idx]
    X = pd.DataFrame(index=eff.index)
    X["large"] = sm["_large"].to_numpy()[s_idx]
    # cross-industry samples average over industries: no sample-specific advertising effect
    X["adv_high"] = np.where(grp == "cross", np.nan, (sm["_adv_pct"].to_numpy()[s_idx] > ADV_CUTOFF).astype(float))
    X["hightech"] = np.where(grp == "high", 1.0, np.where(grp == "low", 0.0, np.nan))
    X["western"] = np.where(np.isin(ctry, WESTERN), 1.0, np.where(np.isin(ctry, NON_WESTERN), 0.0, np.nan))
    X["out_vs_in"] = (eff["i_concept"] != "input").astype(float).to_numpy()
    X["cult_vs_out"] = (eff["i_concept"] == "culture").astype(float).to_numpy()
    X["radical"] = np.where(eff["i_novelty"] == "radical", 1.0, np.where(eff["i_novelty"] == "incremental", 0.0,
                                                                          np.nan))
    X["obj_innov"] = (eff["i_source"] == "archival").astype(float).to_numpy()
    X["obj_perf"] = (eff["p_source"] == "archival").astype(float).to_numpy()
    X["manufacturing"] = np.where(sector == "manufacturing", 1.0, np.where(sector == "services", 0.0, np.nan))
    field = st["outlet_field"].to_numpy()[study]
    year = (st["pub_year"].to_numpy()[study] - 2000) / 10.0
    eta = r.normal(size=len(st))  # study-level random effect (shared across outcomes)
    eps = r.normal(size=len(eff))
    zsamp = r.normal(size=len(eff))
    r_obs = np.zeros(len(eff))
    for o in OUTCOMES:
        m = (eff["outcome"] == o).to_numpy()
        b = DGP_COEF[o]
        lin = np.zeros(m.sum())
        for col in ["large", "adv_high", "hightech", "western", "out_vs_in", "cult_vs_out", "radical",
                    "obj_innov", "obj_perf", "manufacturing"]:
            x = X.loc[m, col].to_numpy()
            x = np.where(np.isnan(x), np.nanmean(x) if np.isfinite(x).any() else 0.0, x)  # series mean
            lin += b[col] * x
        lin += np.where(field[m] == "management", -b["mkt_vs_mgmt"],
                        np.where(field[m] == "international business", -b["mkt_vs_ib"], 0.0))
        lin += b["year"] * year[m]
        lin += REVERSE_TIMING_SHIFT[o] * (eff.loc[m, "measurement_order"] == "var2 measured first").to_numpy()
        lin += SIGMA_STUDY[o] * eta[study[m]] + SIGMA_EFFECT[o] * eps[m]
        # intercept per performance measure: N-weighted mean of corrected z hits Table 2. The sub-measure
        # rows of Table 2 do not average to the relationship totals; we keep their differences and
        # shift them so that the relationship total equals RHO_TARGET.
        sub = SUBMEASURES[o]
        named = [c for c in sub if sub[c][2] is not None]
        gap = np.arctanh(RHO_TARGET[o]) - np.average([np.arctanh(sub[c][2]) for c in named],
                                                     weights=[sub[c][1] for c in named])
        w = eff.loc[m, "n"].to_numpy() - 3.0
        subm = eff.loc[m, "submeasure"].to_numpy()
        att = np.sqrt(eff.loc[m, "i_alpha"].fillna(1.0).to_numpy() * eff.loc[m, "p_alpha"].fillna(1.0).to_numpy())
        n_ = eff.loc[m, "n"].to_numpy(float)
        for c in sub:
            mm = subm == c
            if not mm.any():
                continue
            tz = np.arctanh(sub[c][2]) + gap if sub[c][2] is not None else np.arctanh(RHO_TARGET[o])
            for _ in range(6):  # shift until the realised corrected mean (after sampling error) hits tz
                rho = np.tanh(lin[mm]) * att[mm]
                robs = np.clip(rho + sampling_sd(rho, n_[mm]) * zsamp[m][mm], -0.95, 0.95)
                est = np.average(np.arctanh(np.clip(robs / att[mm], -0.97, 0.97)), weights=w[mm])
                lin[mm] += tz - est
        rho = np.tanh(lin) * att
        r_obs[m] = np.clip(rho + sampling_sd(rho, n_) * zsamp[m], -0.95, 0.95)
    eff["_r"] = r_obs
    return eff


def target_r(a: str, b: str):
    for key, val in TABLE3.items():
        if {a, b} == set(key):
            return val[2]
    for key, val in TABLE7.items():
        if {a, b} == set(key):
            return val[1]
    return UNTABLED_R


def other_cells(r, sm, st, innov, perf_meas, full, ctrl, omit) -> pd.DataFrame:
    """Correlations among all other pairs of constructs, for samples whose study reports a
    full correlation matrix (innovativeness-performance pairs are generated separately)."""
    rows = []
    ctrl_names, omit_names = ["ADV", "PD", "AGE", "INT", "CI"], ["CUST", "COMP", "IFC", "LO", "EU"]
    for s in range(len(sm)):
        if not full[s]:
            continue
        dtype = st.loc[sm.loc[s, "_study_idx"], "_dtype"]
        meas: list[tuple[str, dict]] = [("INN", m) for m in innov[s]]
        for o in OUTCOMES:
            meas += [(o, m) for m in perf_meas.get((s, o), [])]
        names = ([c for c, flag in zip(ctrl_names, ctrl[s]) if flag]
                 + [c for c, flag in zip(omit_names, omit[s]) if flag])
        for c in names:
            opts = CONTROL_LABELS[c]
            if dtype == "archival" and "archival" in opts:
                key = "archival2" if ("archival2" in opts and r.random() < 0.4) else "archival"
            elif dtype in ("survey+archival", "archival+survey") and c in ["ADV", "PD", "AGE"]:
                key = "archival"
            else:
                key = "survey2" if ("survey2" in opts and r.random() < 0.4) else "survey"
            lab, src = opts[key]
            alpha = float(r.uniform(0.70, 0.92)) if src == "survey scale" else None
            meas.append((c, {"label": lab, "source": src, "alpha": alpha,
                             "alpha_rep": round(alpha, 2) if alpha and r.random() < 0.85 else None}))
        for i in range(len(meas)):
            for j in range(i + 1, len(meas)):
                ci, cj = meas[i][0], meas[j][0]
                if ci == cj or (ci == "INN" and cj in OUTCOMES) or (cj == "INN" and ci in OUTCOMES):
                    continue
                rows.append({"_s": s, "c1": ci, "c2": cj, "m1": meas[i][1], "m2": meas[j][1]})
    oc = pd.DataFrame(rows)
    oc["n"] = sm["_n"].to_numpy()[oc["_s"]]
    oc["_cell"] = ["|".join(sorted((a, b))) for a, b in zip(oc["c1"], oc["c2"])]
    xi = r.normal(size=len(oc))
    zs = r.normal(size=len(oc))
    oc["_r"] = 0.0
    for cell, g in oc.groupby("_cell"):
        tgt = target_r(*cell.split("|"))
        if tgt is None:
            tgt = 0.10  # the single study behind an "N.A." cell of Table 7 (assumed value)
        shift = 0.0
        for _ in range(4):  # calibrate: N-weighted mean of the rounded r = target
            rho = np.tanh(np.arctanh(tgt) + shift + 0.09 * xi[g.index])
            rr = np.round(np.clip(rho + sampling_sd(rho, g["n"].to_numpy(float)) * zs[g.index], -0.95, 0.95), 2)
            cur = np.average(rr, weights=g["n"])
            shift += np.arctanh(tgt) - np.arctanh(np.clip(cur, -0.9, 0.9))
        oc.loc[g.index, "_r"] = rr
    return oc


# --------------------------------------------------------------------------- #
# 8. Reported statistics (as printed in the primary study)
# --------------------------------------------------------------------------- #
def report_stat(r, rr: np.ndarray, n: np.ndarray, p_types, archival: np.ndarray) -> pd.DataFrame:
    types = r.choice(["r", "t", "F", "chi-square"], size=len(rr), p=p_types)
    out = pd.DataFrame({"stat_type": types})
    dec3 = archival & (r.random(len(rr)) < 0.3)
    val = np.where(dec3, np.round(rr, 3), np.round(rr, 2))
    t = rr * np.sqrt((n - 2) / (1 - rr**2))
    val = np.where(types == "t", np.round(t, 2), val)
    val = np.where(types == "F", np.round(t**2, 2), val)
    val = np.where(types == "chi-square", np.round(n * rr**2, 2), val)
    out["stat_value"] = val
    out["stat_df1"] = np.where(np.isin(types, ["F", "chi-square"]), 1.0, np.nan)
    out["stat_df2"] = np.where(np.isin(types, ["t", "F"]), n - 2, np.nan)
    out["direction"] = np.where(np.isin(types, ["F", "chi-square"]), np.where(rr >= 0, "positive", "negative"), "")
    loc = np.where(types == "r", r.choice(["Table 2", "Table 3", "Table 4", "text"], size=len(rr),
                                          p=[0.35, 0.35, 0.2, 0.1]),
                   r.choice(["text", "Table 5"], size=len(rr)))
    out["source_location"] = loc
    return out


# --------------------------------------------------------------------------- #
# 9. Assemble
# --------------------------------------------------------------------------- #
def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    st = draw_studies(r)
    sm = draw_samples(r, st)
    innov = draw_innov_measures(r, sm, st)
    n_innov = np.array([len(m) for m in innov])
    n_perf = allocate_perf_slots(r, sm, st, innov)

    # one row per innovativeness-performance effect (sample x innovativeness measure x perf. measure)
    rows = []
    for s in range(len(sm)):
        dtype = st.loc[sm.loc[s, "_study_idx"], "_dtype"]
        for o_i, o in enumerate(OUTCOMES):
            for slot in range(n_perf[s, o_i]):
                for im in innov[s]:
                    if dtype == "survey":
                        order = "same period"
                    else:
                        order = str(r.choice(["same period", "var1 measured first", "var2 measured first"],
                                             p=[0.45, 0.33, 0.22]))
                    rows.append({"_s": s, "outcome": o, "_slot": slot, "_dtype": dtype,
                                 "_frac": 1.0 if r.random() < 0.85 else float(r.uniform(0.85, 0.98)),
                                 "i_label": im["label"], "i_concept": im["concept"], "i_novelty": im["novelty"],
                                 "i_source": im["source"], "i_alpha": im["alpha"], "i_alpha_rep": im["alpha_rep"],
                                 "measurement_order": order})
    eff = pd.DataFrame(rows)
    eff = calibrate_sizes(r, sm, eff)
    eff = assign_submeasures(r, eff)

    # performance measure labels, sources and reliabilities (one per sample x outcome x slot)
    perf_meas: dict[tuple[int, str], list[dict]] = {}
    lab_cols = {"p_label": [], "p_source": [], "p_alpha": [], "p_alpha_rep": []}
    cache: dict[tuple[int, str, int], dict] = {}
    for _, e in eff.iterrows():
        key = (int(e["_s"]), e["outcome"], int(e["_slot"]))
        if key not in cache:
            opts = PERF_LABELS[(e["outcome"], e["submeasure"])]
            if e["_dtype"] in ("survey", "archival+survey"):
                src = "survey scale" if "survey scale" in opts else "survey item"
            else:
                src = "archival"
            lo, hi = (0.55, 0.86) if e["outcome"] == "MP" else (0.72, 0.93)
            alpha = float(r.uniform(lo, hi)) if src == "survey scale" else None
            cache[key] = {"label": pick(r, opts[src]), "source": src, "alpha": alpha,
                          "alpha_rep": round(alpha, 2) if alpha and r.random() < 0.85 else None}
            perf_meas.setdefault((key[0], key[1]), []).append(cache[key])
        for c, f in zip(lab_cols, ["label", "source", "alpha", "alpha_rep"]):
            lab_cols[c].append(cache[key][f])
    for c, v in lab_cols.items():
        eff[c] = v
    eff = innov_perf_r(r, eff, sm, st)

    full, ctrl, omit = choose_matrix_content(r, sm, st, n_innov, n_perf)
    oc = other_cells(r, sm, st, innov, perf_meas, full, ctrl, omit)

    # ---- assemble the included effect-size records --------------------------------------
    inc = pd.DataFrame({
        "_s": eff["_s"], "var1_label": eff["i_label"], "var1_source": eff["i_source"],
        "var1_alpha": eff["i_alpha_rep"], "var2_label": eff["p_label"], "var2_source": eff["p_source"],
        "var2_alpha": eff["p_alpha_rep"], "measurement_order": eff["measurement_order"], "n": eff["n"],
        "_r": eff["_r"], "_ip": True})
    stats = report_stat(r, eff["_r"].to_numpy(), eff["n"].to_numpy(float), [0.82, 0.07, 0.06, 0.05],
                        (eff["i_source"] == "archival").to_numpy())
    inc = pd.concat([inc.reset_index(drop=True), stats], axis=1)
    sign = np.where([m1["label"] in REVERSE_KEYED or m2["label"] in REVERSE_KEYED
                     for m1, m2 in zip(oc["m1"], oc["m2"])], -1.0, 1.0)
    oc_r = oc["_r"].to_numpy() * sign  # reverse-keyed measures: the study reports the opposite sign
    other = pd.DataFrame({
        "_s": oc["_s"], "var1_label": [m["label"] for m in oc["m1"]],
        "var1_source": [m["source"] for m in oc["m1"]], "var1_alpha": [m["alpha_rep"] for m in oc["m1"]],
        "var2_label": [m["label"] for m in oc["m2"]], "var2_source": [m["source"] for m in oc["m2"]],
        "var2_alpha": [m["alpha_rep"] for m in oc["m2"]],
        "measurement_order": np.where(r.random(len(oc)) < 0.9, "same period", "var1 measured first"),
        "n": oc["n"], "_r": oc_r, "_ip": False})
    stats = report_stat(r, oc_r, oc["n"].to_numpy(float), [0.97, 0.03, 0.0, 0.0],
                        np.array([m["source"] == "archival" for m in oc["m1"]]))
    other = pd.concat([other.reset_index(drop=True), stats], axis=1)

    # multivariate-only statistics inside included studies (unusable: inclusion rule 2)
    beta_rows = []
    for s in r.choice(len(sm), size=9, replace=False):
        im = pick(r, innov[s])
        o = pick(r, [o for o in OUTCOMES if o not in [k[1] for k in perf_meas if k[0] == s]] or ["FP"])
        sub = pick(r, [c for c in SUBMEASURES[o] if c != "other"])
        opts = PERF_LABELS[(o, sub)]
        lab = pick(r, opts.get("archival", next(iter(opts.values()))))
        beta_rows.append({"_s": int(s), "var1_label": im["label"], "var1_source": im["source"],
                          "var1_alpha": im["alpha_rep"], "var2_label": lab, "var2_source": "archival",
                          "var2_alpha": None, "measurement_order": "var1 measured first",
                          "n": int(sm.loc[s, "_n"]), "_r": np.nan, "_ip": False,
                          "stat_type": "standardized regression coefficient",
                          "stat_value": round(float(r.normal(0.08, 0.10)), 2), "stat_df1": np.nan,
                          "stat_df2": np.nan, "direction": "", "source_location": pick(r, ["Table 4", "Table 5"])})
    inc_rows = stack([inc, other, pd.DataFrame(beta_rows)])

    # ---- excluded candidate studies -------------------------------------------------------
    ex_st, ex_sm, ex_rows = excluded_studies(r, st, sm, inc)
    st_all = stack([st, ex_st])
    sm_all = stack([sm, ex_sm])
    ex_rows["_s"] = ex_rows["_s"] + len(sm)
    rows_all = stack([inc_rows, ex_rows])

    # ---- identifiers -------------------------------------------------------------------
    perm = r.permutation(len(st_all))
    st_all["study_id"] = [f"S{p + 1:03d}" for p in perm]
    st_all["citation_label"] = [citation(r, int(y)) for y in st_all["pub_year"]]
    used = set()
    ds = []
    for i in range(len(st_all)):
        if pd.notna(st_all.loc[i, "_dup_of"]) and st_all.loc[i, "_dup_of"] >= 0:
            ds.append(None)
            continue
        while True:
            d = f"DS_{int(r.integers(100, 999))}"
            if d not in used:
                used.add(d)
                ds.append(d)
                break
    st_all["dataset_label"] = ds
    for i in range(len(st_all)):
        if st_all.loc[i, "dataset_label"] is None:
            st_all.loc[i, "dataset_label"] = st_all.loc[int(st_all.loc[i, "_dup_of"]), "dataset_label"]
    sm_all["study_id"] = st_all["study_id"].to_numpy()[sm_all["_study_idx"]]
    sm_all["sample_id"] = sm_all["study_id"] + "-" + (sm_all.groupby("_study_idx").cumcount() + 1).astype(str)
    rows_all["study_id"] = sm_all["study_id"].to_numpy()[rows_all["_s"]]
    rows_all["sample_id"] = sm_all["sample_id"].to_numpy()[rows_all["_s"]]
    rows_all["_rk"] = r.random(len(rows_all))  # coders enter a study's statistics in no fixed order
    rows_all = rows_all.sort_values(["study_id", "sample_id", "_rk"]).reset_index(drop=True)
    rows_all["es_id"] = [f"E{i + 1:04d}" for i in range(len(rows_all))]

    studies = st_all.sort_values("study_id")[[
        "study_id", "citation_label", "pub_year", "pub_type", "outlet_label", "outlet_field", "search_route",
        "analysis_level", "dataset_label", "n_samples_reported"]].reset_index(drop=True)
    sm_all["n_reported"] = sm_all["_n"].astype(int)
    sm_all["employees_mean"] = sm_all["employees_mean"].astype(float).round().astype("Int64")
    samples = sm_all.sort_values("sample_id")[[
        "sample_id", "study_id", "n_reported", "n_unit", "country", "industry_description", "sector_reported",
        "employees_mean", "size_note", "adv_sales_pct", "data_period"]].reset_index(drop=True)
    effects = rows_all[[
        "es_id", "study_id", "sample_id", "var1_label", "var1_source", "var1_alpha", "var2_label",
        "var2_source", "var2_alpha", "measurement_order", "stat_type", "stat_value", "stat_df1",
        "stat_df2", "direction", "n", "source_location"]].copy()
    for c in ["var1_alpha", "var2_alpha", "stat_value"]:
        effects[c] = effects[c].astype(float)
    effects["stat_value"] = effects["stat_value"] + 0.0  # turn rounded negative zeros (-0.0) into 0.0
    for c in ["stat_df1", "stat_df2", "n"]:
        effects[c] = effects[c].astype(float).round().astype("Int64")

    dc = double_coding(r, st_all, sm_all, rows_all, eff, sm)
    return {"studies.csv": studies, "samples.csv": samples, "effect_sizes.csv": effects,
            "double_coding.csv": dc}


def excluded_studies(r, st, sm, inc):
    """Candidate studies that the three inclusion rules (p. 136) remove."""
    ex_st, ex_sm, rows = [], [], []

    def new_study(reason, level="firm", dup_of=-1, year=None, field=None):
        y = year if year is not None else int(2009 - min(23, int(r.exponential(6.5))))
        f = field or str(r.choice(["marketing", "management", "international business"], p=[0.5, 0.35, 0.15]))
        searched = r.random() < 0.7
        pool = SEARCHED_JOURNALS if searched else OTHER_JOURNALS
        cand = [j for j, ff in pool.items() if ff == f]
        ex_st.append({"_outcomes": (), "_dtype": "survey", "pub_type": "journal article", "pub_year": y,
                      "outlet_label": pick(r, cand), "outlet_field": f,
                      "search_route": "electronic database search" if searched else "reference lists of earlier reviews",
                      "analysis_level": level, "n_samples_reported": 1, "_reason": reason, "_dup_of": dup_of})
        return len(st) + len(ex_st) - 1

    def new_sample(si, dtype="survey"):
        g = str(r.choice(["high", "low", "unlisted", "cross"]))
        ind, sec = pick(r, INDUSTRIES[g])
        n_ = int(ms.lognormal_mean_sd(180, 90, 1, r)[0]) + 30
        ex_sm.append({"_study_idx": si, "_large": 1, "_adv_pct": 2.0, "_grp": g, "_n0": n_, "_n": n_,
                      "country": pick(r, WESTERN + NON_WESTERN), "industry_description": ind,
                      "sector_reported": sec, "employees_mean": None, "size_note": "", "adv_sales_pct": None,
                      "n_unit": "firms", "data_period": f"survey fielded {ex_st[-1]['pub_year'] - 1}"})
        return len(ex_sm) - 1, n_

    def rec(s, l1, s1, a1, l2, s2, a2, n_, val, stype="r", order="same period"):
        rows.append({"_s": s, "var1_label": l1, "var1_source": s1, "var1_alpha": a1, "var2_label": l2,
                     "var2_source": s2, "var2_alpha": a2, "measurement_order": order, "n": n_, "_r": np.nan,
                     "_ip": False, "stat_type": stype, "stat_value": val, "stat_df1": np.nan, "stat_df2": np.nan,
                     "direction": "", "source_location": pick(r, ["Table 2", "Table 3", "Table 4"])})

    # (1) product- or project-level studies (rule 1: constructs not measured at the organisational level)
    for _ in range(10):
        si = new_study("product level", level=str(r.choice(["product", "project"])))
        s, n_ = new_sample(si)
        for lab in r.choice(["new product sales", "new product market share", "new product profitability"],
                            size=int(r.integers(1, 3)), replace=False):
            rec(s, pick(r, ["product newness", "project innovativeness"]), "survey scale",
                round(float(r.uniform(0.72, 0.92)), 2), str(lab), "survey scale", round(float(r.uniform(0.75, 0.93)), 2),
                n_, round(float(np.clip(r.normal(0.24, 0.12), -0.3, 0.7)), 2))
    # (2) studies of customer outcomes of new products (excluded, p. 136)
    for _ in range(6):
        si = new_study("customer outcomes")
        s, n_ = new_sample(si)
        im = pick(r, [("innovation orientation", "survey scale"), ("new product introductions (count)", "archival")])
        for lab in r.choice(["customer satisfaction", "customer loyalty", "customer retention rate"],
                            size=int(r.integers(1, 3)), replace=False):
            rec(s, im[0], im[1], round(float(r.uniform(0.75, 0.92)), 2) if im[1] == "survey scale" else None,
                str(lab), "survey scale", round(float(r.uniform(0.78, 0.94)), 2), n_,
                round(float(np.clip(r.normal(0.20, 0.10), -0.3, 0.7)), 2))
    # (3) multivariate results only (rule 2: no r or convertible statistic)
    for _ in range(6):
        si = new_study("multivariate only")
        s, n_ = new_sample(si)
        for _k in range(int(r.integers(1, 3))):
            o = pick(r, OUTCOMES)
            sub = pick(r, [c for c in SUBMEASURES[o] if c != "other"])
            rec(s, pick(r, INNOV_LABELS[("input", "", "archival")]), "archival", None,
                pick(r, PERF_LABELS[(o, sub)]["archival"]), "archival", None, n_,
                round(float(r.normal(0.10, 0.12)), 2), stype="standardized regression coefficient")
    # (4) later publications that reuse the data of an included study (rule 3: independence)
    arch = [i for i in range(len(st)) if st.loc[i, "_dtype"] == "archival"]
    for orig in r.choice(arch, size=5, replace=False):
        orig = int(orig)
        si = new_study("same data as included study", dup_of=orig,
                       year=min(2009, int(st.loc[orig, "pub_year"]) + int(r.integers(1, 4))),
                       field=st.loc[orig, "outlet_field"])
        ex_st[-1]["_dtype"] = "archival"
        for s_orig in sm.index[sm["_study_idx"] == orig]:
            o_row = sm.loc[s_orig].to_dict()
            ex_sm.append({**o_row, "_study_idx": si, "_n": int(o_row["_n"] * r.uniform(0.9, 1.15)),
                          "data_period": o_row["data_period"]})
            s_new = len(ex_sm) - 1
            src = inc[(inc["_s"] == s_orig) & inc["_ip"]]
            for _, e in src.iterrows():
                rr = float(np.clip(e["_r"] + r.normal(0, 0.03), -0.95, 0.95))
                rec(s_new, e["var1_label"], e["var1_source"], e["var1_alpha"], e["var2_label"], e["var2_source"],
                    e["var2_alpha"], ex_sm[-1]["_n"], round(rr, 2), order=e["measurement_order"])
    ex_st = pd.DataFrame(ex_st)
    ex_sm = pd.DataFrame(ex_sm)
    ex_sm["_study_idx"] = ex_sm["_study_idx"].astype(int)
    rows = pd.DataFrame(rows)
    return ex_st, ex_sm, rows


def double_coding(r, st_all, sm_all, rows_all, eff, sm) -> pd.DataFrame:
    """Two coders' independent codes for 35 randomly selected included studies (p. 136)."""
    inc_idx = [i for i in range(N_STUDIES)]
    chosen = sorted(r.choice(inc_idx, size=N_DOUBLE_CODED, replace=False))
    out = []
    err = {"region": 0.04, "tech_level": 0.18, "firm_size_class": 0.10, "sector": 0.12,
           "performance_construct": 0.05, "innovativeness_type": 0.14, "novelty": 0.14}
    options = {"region": ["Western", "non-Western", "not codable"],
               "tech_level": ["high-tech", "low-tech", "not codable"],
               "firm_size_class": ["large", "small", "not reported"],
               "sector": ["manufacturing", "services", "mixed"],
               "performance_construct": ["market position", "financial position", "firm value"],
               "innovativeness_type": ["input", "output", "culture"],
               "novelty": ["radical", "incremental", "not specified"]}

    def two_coders(field, truth):
        c1, c2 = truth, truth
        if r.random() < err[field] * 0.35:
            c1 = pick(r, [o for o in options[field] if o != truth])
        if r.random() < err[field] * 0.75:
            c2 = pick(r, [o for o in options[field] if o != truth])
        return c1, c2

    ip_rows = rows_all[rows_all["_ip"].fillna(False).astype(bool)]
    for si in chosen:
        for s in sm.index[sm["_study_idx"] == si]:
            srow = sm.loc[s]
            truth = {
                "region": ("Western" if srow["country"] in WESTERN else
                           "non-Western" if srow["country"] in NON_WESTERN else "not codable"),
                "tech_level": {"high": "high-tech", "low": "low-tech"}.get(srow["_grp"], "not codable"),
                "firm_size_class": ("not reported" if (pd.isna(srow["employees_mean"]) and srow["size_note"] == "")
                                    else "large" if srow["_large"] else "small"),
                "sector": {"manufacturing": "manufacturing", "services": "services"}.get(srow["sector_reported"],
                                                                                         "mixed"),
            }
            sid = sm_all.loc[s, "sample_id"]
            for f, t in truth.items():
                c1, c2 = two_coders(f, t)
                out.append({"study_id": st_all.loc[si, "study_id"], "unit": "sample", "unit_ref": sid,
                            "field": f, "coder_1": c1, "coder_2": c2, "consensus": t})
            for _, e in ip_rows[ip_rows["sample_id"] == sid].iterrows():
                lab = e["var2_label"]
                pc = next(o for (o, _sub), d in PERF_LABELS.items() for v in d.values() if lab in v)
                ic = next(k for k, v in INNOV_LABELS.items() if e["var1_label"] in v)
                truth_e = {"performance_construct": {"MP": "market position", "FP": "financial position",
                                                     "FV": "firm value"}[pc],
                           "innovativeness_type": ic[0], "novelty": ic[1] or "not specified"}
                for f, t in truth_e.items():
                    c1, c2 = two_coders(f, t)
                    out.append({"study_id": st_all.loc[si, "study_id"], "unit": "effect", "unit_ref": e["es_id"],
                                "field": f, "coder_1": c1, "coder_2": c2, "consensus": t})
    return pd.DataFrame(out).sort_values(["study_id", "unit", "unit_ref", "field"]).reset_index(drop=True)


# --------------------------------------------------------------------------- #
# 10. Codebook
# --------------------------------------------------------------------------- #
CODEBOOK = {
    "studies.csv": {
        "description": ("One row per candidate study retrieved by the literature search: the 153 studies "
                        "the meta-analysis keeps plus candidates that the inclusion rules on p. 136 remove."),
        "mimics": "Study-level sheet of a meta-analytic coding form (bibliographic and screening information)",
        "unit": "study (journal article, working paper, dissertation or conference paper)",
        "key": ["study_id"],
        "columns": {
            "study_id": "Synthetic study identifier (links samples.csv and effect_sizes.csv)",
            "citation_label": "Synthetic author-year label (no real authors)",
            "pub_year": ("Year of publication (or year the working paper/dissertation is dated)", "year"),
            "pub_type": ("Publication type", "journal article / working paper / doctoral dissertation / "
                         "conference paper"),
            "outlet_label": ("Synthetic outlet label. Journal_01 to Journal_15 are the 15 journals searched "
                             "electronically and issue by issue (p. 136, footnote 2); other labels are outlets "
                             "found through reference lists, or unpublished series", "label"),
            "outlet_field": ("Discipline of the outlet", "marketing / management / international business"),
            "search_route": ("How the study was found", "electronic database search / issue-by-issue search / "
                             "listserv request / reference lists of earlier reviews"),
            "analysis_level": ("Level at which innovativeness and performance are measured in the study",
                               "firm / business unit / product / project"),
            "dataset_label": ("Synthetic label of the underlying dataset; two studies with the same label "
                              "analyse the same data", "label"),
            "n_samples_reported": ("Number of independent samples the study reports", "count"),
        },
    },
    "samples.csv": {
        "description": ("One row per independent sample within a study, with the context information a coder "
                        "copies from the study (Table 1 criteria, p. 137). Moderator codes are NOT given: "
                        "derive them from these fields."),
        "mimics": "Sample-level sheet of a meta-analytic coding form",
        "unit": "independent sample",
        "key": ["sample_id"],
        "columns": {
            "sample_id": "Synthetic sample identifier: study_id plus a running number",
            "study_id": "Study the sample belongs to (links studies.csv)",
            "n_reported": ("Sample size reported by the study", "count of n_unit"),
            "n_unit": ("Unit of the reported sample size", "firms / business units / firm-years"),
            "country": ("Country (or countries) where the sample was drawn", "country name or 'multiple countries'"),
            "industry_description": ("Industry of the sample as described in the study", "text"),
            "sector_reported": ("Sector as described in the study",
                                "manufacturing / services / manufacturing and services"),
            "employees_mean": ("Mean number of employees of the sample firms; missing when not reported",
                               "employees"),
            "size_note": ("Verbal description of firm size when no employee figure is given; empty if none",
                          "text"),
            "adv_sales_pct": ("Mean advertising expenditure as a percentage of sales; missing when not reported",
                              "percent of sales"),
            "data_period": ("Years covered by archival data, or year the survey was fielded", "text"),
        },
    },
    "effect_sizes.csv": {
        "description": ("One row per bivariate statistic extracted from a primary study: every pair of "
                        "measures the study relates (innovativeness, performance, control and omitted "
                        "variables), as printed, before conversion to r and before any correction."),
        "mimics": "Effect-size sheet of a meta-analytic coding form",
        "unit": "extracted bivariate statistic (effect size) within a sample",
        "key": ["es_id"],
        "columns": {
            "es_id": "Synthetic effect-size identifier",
            "study_id": "Study (links studies.csv)",
            "sample_id": "Independent sample (links samples.csv)",
            "var1_label": ("First measure, labelled as in the study; when innovativeness is involved it is "
                           "always var1", "text"),
            "var1_source": ("How var1 was measured", "archival / survey scale (multi-item) / survey item "
                            "(single item)"),
            "var1_alpha": ("Reliability (Cronbach's alpha) of var1 as reported; missing for archival "
                           "measures, single items and scales whose alpha the study does not report", "0-1"),
            "var2_label": ("Second measure, labelled as in the study", "text"),
            "var2_source": ("How var2 was measured", "archival / survey scale / survey item"),
            "var2_alpha": ("Reliability (Cronbach's alpha) of var2 as reported; missing as for var1_alpha", "0-1"),
            "measurement_order": ("Timing of the two measures in the study's design",
                                  "same period / var1 measured first / var2 measured first"),
            "stat_type": ("Type of statistic reported", "r / t / F / chi-square / standardized regression "
                          "coefficient"),
            "stat_value": ("Value of the statistic as printed (r, t, F, chi-square or beta)", "statistic"),
            "stat_df1": ("Numerator degrees of freedom (F and chi-square); missing otherwise", "df"),
            "stat_df2": ("Denominator / error degrees of freedom (t and F); missing otherwise", "df"),
            "direction": ("Direction of the association stated in the text for F and chi-square (which carry "
                          "no sign); empty otherwise", "positive / negative"),
            "n": ("Sample size behind this statistic (can be below the sample's n_reported because of "
                  "missing data)", "count of the sample's n_unit"),
            "source_location": ("Where in the primary study the statistic was found", "text"),
        },
    },
    "double_coding.csv": {
        "description": ("Independent codes of two coders for the 35 randomly selected studies used to assess "
                        "intercoder reliability (p. 136), with the code agreed after discussion."),
        "mimics": "Intercoder reliability log of a meta-analysis",
        "unit": "coded field of a sample or of an innovativeness-performance effect in a double-coded study",
        "key": ["unit_ref", "field"],
        "columns": {
            "study_id": "Study (links studies.csv)",
            "unit": ("Whether the code describes a sample or an effect size", "sample / effect"),
            "unit_ref": "sample_id (unit = sample) or es_id (unit = effect)",
            "field": ("Coded field", "region / tech_level / firm_size_class / sector / performance_construct / "
                      "innovativeness_type / novelty"),
            "coder_1": ("Code assigned by the first coder", "category"),
            "coder_2": ("Code assigned by the second coder", "category"),
            "consensus": ("Code agreed after discussion", "category"),
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    for name, df in build(r).items():
        ms.save_csv(df, DATA_DIR, name, decimals={"adv_sales_pct": 2, "var1_alpha": 2, "var2_alpha": 2,
                                                  "stat_value": 3})
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
