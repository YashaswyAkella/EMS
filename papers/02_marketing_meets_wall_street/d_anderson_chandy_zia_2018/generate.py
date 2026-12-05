"""
Synthetic raw data for:
    Anderson, S. J., Chandy, R., & Zia, B. (2018), "Pathways to Profits: The Impact of
    Marketing vs. Finance Skills on Business Performance," Management Science, 64(12), 5559-5583.

What the paper describes (paraphrased; journal page numbers):
    - Stage 1: 12 research assistants approach about 10,000 small businesses in greater Cape Town
      (July-Sept 2012) and obtain 2,168 short recruiting surveys; 116 non-operational businesses and
      101 duplicate / incomplete / inconsistent records are dropped, leaving a frame of 1,951 (pp. 5563-5564)
                                                                   -> data/recruitment_survey.csv
    - Stage 2-3: businesses ranked on a composite of education, years in operation, registration,
      motivation, commitment and interviewer impressions; the top 1,500 are invited to a registration
      session; 852 attend and complete the baseline (p. 5564)      -> data/invitation_log.csv
    - Paper-based baseline survey run by the training partner (p. 5564, endnote 5; Table 1)
                                                                   -> data/baseline_survey.csv
    - Computer randomisation after the baseline, stratified on gender, education, firm size and
      formality: 266 finance, 270 marketing, 316 control (pp. 5563-5564)  -> data/randomization.csv
    - Two 10-module courses, 13 classes of about 20 per course on alternate weekdays, Oct-Dec 2012;
      certificate for 6+ modules (pp. 5564-5566; Table 2)          -> data/training_sessions.csv,
                                                                      data/training_attendance.csv,
                                                                      data/training_evaluation.csv
    - Electronic midline (May-June 2013) and end-line (Oct-Nov 2013) surveys: three sales anchors and
      a final sales figure, 12 cost categories entered per day / week / month, tool-computed and
      adjusted profits (pp. 5566-5567; Figure 1; Tables 3-8)       -> data/followup_survey.csv,
                                                                      data/followup_cost_items.csv
    - Business-practice questions asked at midline (Tables 9-10)   -> data/midline_practices.csv

Everything that the paper does not report (weights of the screening composite, survey wording,
cost shares, wage levels, the size of treatment effects for sub-groups, ...) is an assumption and is
marked as such below and in the README.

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

TITLE = "Anderson, Chandy & Zia (2018), Pathways to Profits"
SEED = 20270364
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants taken from the paper
# --------------------------------------------------------------------------- #
N_SURVEYS = 2168          # recruiting surveys obtained (p. 5563)
N_NONOP = 116             # dropped as non-operational (p. 5564)
N_DUP, N_MISSKEY, N_NOTOWNER = 40, 35, 26  # the 101 duplicate / missing / inconsistent records (p. 5564); split assumed
N_FRAME = 1951            # sampling frame (p. 5564)
N_INVITE = 1500           # invited to a registration session (p. 5564)
N_BASE = 852              # attended registration and completed the baseline (pp. 5563-5564)
N_REG_INCOMPLETE = 23     # assumed: attended a session but did not finish the baseline form
N_RA = 12                 # research assistants (p. 5563)
N_CLASS = 13              # classes per course of about 20 seats (p. 5564)
ARMS = ("finance", "marketing", "control")
ARM_N = {"finance": 266, "marketing": 270, "control": 316}  # p. 5563; Table 1
N_ATTEND = {"finance": 205, "marketing": 232}   # attended >= 1 module: 77% / 86% of assigned (Table 2)
N_CERT = {"finance": 178, "marketing": 197}     # completion certificate: 67% / 73% of assigned (Table 2)
# Follow-up counts by arm implied by Table 3 (presence) and Table 4 / Figure 1 (operating firms)
N_MID = {"finance": 203, "marketing": 212, "control": 255}       # 670 interviewed at midline
N_END = {"finance": 188, "marketing": 184, "control": 239}       # 611 interviewed at end line
N_EITHER = {"finance": 221, "marketing": 225, "control": 276}    # 722 (87%) reached at least once
N_OPER_MID = {"finance": 181, "marketing": 189, "control": 218}  # 588 operating at midline
N_OPER_END = {"finance": 146, "marketing": 144, "control": 186}  # 476 operating at end line
ROUNDS = ("midline", "endline")
MONTH = 52 / 12           # weeks per month used by the survey tool (assumed)

# --------------------------------------------------------------------------- #
# 2. Assumed structure of the synthetic economy (calibrated to Tables 1, 2 and 5-10)
# --------------------------------------------------------------------------- #
# label, share, log-sales shift, materials/sales, stock (resale) share of materials,
# energy/sales, customers-per-day shift
INDUSTRIES = [
    ("Grocery and convenience retail", 0.16, 0.25, 0.70, 0.88, 0.020, 0.9),
    ("Takeaway food and restaurant", 0.10, 0.00, 0.45, 0.30, 0.070, 0.6),
    ("Hair and beauty salon", 0.12, -0.45, 0.15, 0.30, 0.050, -0.3),
    ("Clothing and textile retail", 0.07, 0.05, 0.55, 0.88, 0.020, -0.2),
    ("Tailoring and sewing", 0.05, -0.55, 0.25, 0.20, 0.030, -0.8),
    ("Tavern and liquor retail", 0.05, 0.35, 0.60, 0.88, 0.030, 0.5),
    ("Construction and building services", 0.05, 0.40, 0.40, 0.20, 0.020, -1.5),
    ("Motor vehicle repair", 0.05, 0.10, 0.35, 0.40, 0.040, -1.0),
    ("Transport and delivery services", 0.03, 0.20, 0.05, 0.20, 0.030, -0.5),
    ("Furniture and woodwork manufacturing", 0.04, 0.05, 0.45, 0.15, 0.040, -1.5),
    ("Arts and crafts", 0.03, -0.55, 0.35, 0.20, 0.020, -1.0),
    ("Phone and electronics sales and repair", 0.05, 0.00, 0.50, 0.80, 0.030, 0.2),
    ("Childcare and education services", 0.04, -0.30, 0.10, 0.10, 0.040, -0.7),
    ("Printing, internet and business services", 0.05, -0.15, 0.20, 0.30, 0.080, 0.0),
    ("Catering and events", 0.04, 0.00, 0.45, 0.30, 0.050, -1.6),
    ("Other personal services", 0.07, -0.35, 0.15, 0.30, 0.050, -0.4),
]
IND_LABEL = np.array([x[0] for x in INDUSTRIES], dtype=object)
IND_SHARE = np.array([x[1] for x in INDUSTRIES])
IND_SHARE = IND_SHARE / IND_SHARE.sum()
IND_SCALE = np.array([x[2] for x in INDUSTRIES])
IND_MAT = np.array([x[3] for x in INDUSTRIES])
IND_STOCK = np.array([x[4] for x in INDUSTRIES])
IND_EN = np.array([x[5] for x in INDUSTRIES])
IND_CUST = np.array([x[6] for x in INDUSTRIES])
FEMALE_IND = [1, 2, 4, 12, 14]
MALE_IND = [5, 6, 7, 8, 9]
FOREIGN_IND = [0, 3, 11]
FOOD_IND = [1, 14]
TRANSPORT_IND = 8
EQUIP_IND = [6, 7, 9, 13]

# short descriptions used in the open-ended recruiting-survey text (invented wording)
IND_TEXT = [
    ("spaza shop", "bread, milk, airtime and household goods"),
    ("takeaway", "fried chicken, chips and cooked meals"),
    ("hair salon", "braiding, haircuts and nail treatments"),
    ("clothing shop", "ladies' and children's clothing"),
    ("sewing business", "school uniforms, alterations and outfits for functions"),
    ("tavern", "beer, soft drinks and snacks"),
    ("building business", "paving, plastering and small renovations"),
    ("car repair workshop", "servicing, panel beating and tyre repairs"),
    ("transport business", "deliveries and moving goods for customers"),
    ("furniture workshop", "beds, cupboards and kitchen units made to order"),
    ("craft business", "beadwork, wire art and decorations"),
    ("cellphone shop", "phone repairs, accessories and airtime"),
    ("creche", "day care and pre-school for small children"),
    ("internet cafe", "printing, copying, typing and internet access"),
    ("catering business", "food for funerals, weddings and events"),
    ("laundry and cleaning service", "washing, ironing and cleaning"),
]
CUSTOMER_TEXT = [
    "customers are mostly people from the area",
    "regular customers pay cash",
    "some customers buy on credit and pay at month end",
    "walk-in customers and a few small businesses",
    "busiest at month end when people get paid",
    "customers come from the taxi rank and nearby houses",
]
NONOP_TEXT = [
    "Planning to open a {noun} once enough money is saved; no customers yet.",
    "Wants to start a {noun}; still looking for premises and equipment.",
    "Used to run a {noun} but closed some months ago; hopes to reopen.",
    "Busy registering a {noun}; not trading yet.",
]
OPER_TEXT = [
    "Runs a {noun} offering {products}; {cust}.",
    "{Noun} offering {products}; {cust}.",
    "Started trading with a {noun} and now offers {products}; {cust}.",
    "Owner of a {noun}: {products}; {cust}.",
]

EDU_LABEL = np.array(
    [
        "No schooling",
        "Primary (some or completed)",
        "Some secondary",
        "Matric (Grade 12)",
        "Post-matric certificate or diploma",
        "University degree",
    ],
    dtype=object,
)
EDU_CUTS = [-2.20, -1.25, -0.02, 1.00, 1.75]     # assumed: frame shares about 1%, 9%, 39%, 33%, 12%, 6%
JOB_SIZE_LABEL = np.array(
    ["Never employed", "1-4", "5-9", "10-19", "20-49", "50-99", "100-249", "250-999", "1000 or more"],
    dtype=object,
)
STRUCTURES = np.array(
    ["Independent commercial store", "Shared premises or market stall", "Shipping container", "Structure at home"],
    dtype=object,
)
NATIONALITIES = np.array(["Zimbabwe", "Somalia", "Malawi", "DR Congo", "Nigeria", "Ethiopia", "Other"], dtype=object)

# outcome process (assumed; calibrated to the control-group means in Tables 5-8)
MU_LOG_SALES = np.log(7300)     # median true monthly sales of a typical frame business (Rand)
SIG_LOG_SALES = 1.15
CLUSTER_SD = 3.4                # grid units; spread of businesses around an area centre
KM_PER_UNIT = 1.28              # grid units -> km in the saved files (calibrates the distances on pp. 5569, 5578)
G_ROUND = {"baseline": 0.0, "midline": 0.0, "endline": -0.04}
SIG_ETA, RHO_ETA = 0.32, 0.45   # firm-specific shocks to sales in the two follow-up rounds
KAPPA_MU, KAPPA_SD = 0.62, 0.11  # baseline cost-to-sales ratio of a firm (assumed; profit share in Tables 5-8)
# treatment effects (assumed shapes; magnitudes tuned so the ITT estimates have the paper's signs)
MKT_M0, MKT_M1 = 0.02, 2.80     # marketing: sales growth = M0 + M1 * (1 - exposure percentile)^3
MKT_INV = 0.20                  # marketing: extra stock bought per Rand of sales (inventory build-up)
FIN_S1 = 0.45                   # finance: sales growth = S1 * establishment percentile^3
FIN_E0, FIN_E1 = 0.04, 0.20     # finance: efficiency gain (share of spending saved), rising with establishment
PH_MKT = {"midline": 0.27, "endline": 1.0}
PH_FIN_S = {"midline": 0.12, "endline": 1.0}
PH_FIN_E = {"midline": 0.6, "endline": 0.8}    # savings on supplies, materials and energy
PH_FIN_ST = {"midline": 1.2, "endline": 0.0}   # leaner stock purchases (working-capital module)
PH_EMP = {"midline": 0.45, "endline": 1.0}
MKT_PT, MKT_FT = 0.80, 0.25     # marketing: extra part-time / full-time workers at end line
FIN_PT, FIN_FT = 0.25, 0.05
PT_ROUND = {"baseline": 1.0, "midline": 0.90, "endline": 0.72}
P_SLUMP, SLUMP_CUT = 0.10, 0.50  # chance of a bad sales month (stock already bought); training halves it
PH_SLUMP = {"midline": 0.5, "endline": 1.0}
REVISE_NEG = 0.5                 # share of respondents who revise costs when the tool shows a loss

_TRUTH: dict = {}  # latent quantities kept for maintainers' calibration checks (not saved)


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #
def _choose(r: np.random.Generator, pool: np.ndarray, n: int, w: np.ndarray | None = None) -> np.ndarray:
    """n distinct elements of pool, drawn with probability proportional to w."""
    pool = np.asarray(pool)
    if w is None:
        return r.choice(pool, size=n, replace=False)
    w = np.asarray(w, float)
    return r.choice(pool, size=n, replace=False, p=w / w.sum())


def _round_to(x: np.ndarray, step: float) -> np.ndarray:
    return np.round(np.asarray(x, float) / step) * step


def _money_round(x: np.ndarray) -> np.ndarray:
    """Round reported Rand amounts the way respondents do (coarser for bigger numbers)."""
    x = np.asarray(x, float)
    out = np.where(x < 200, _round_to(x, 5), np.where(x < 2000, _round_to(x, 10), np.where(x < 20000, _round_to(x, 100), _round_to(x, 500))))
    return out


def _scale5(latent: np.ndarray, r: np.random.Generator, noise: float, shift: float) -> np.ndarray:
    v = latent + noise * r.normal(size=len(latent)) + shift
    return (np.digitize(v, [-1.5, -0.6, 0.3, 1.1]) + 1).astype(float)


def _nb(r: np.random.Generator, mean: np.ndarray, k: float) -> np.ndarray:
    """Negative-binomial counts (gamma-Poisson) with the given mean and shape k."""
    lam = np.asarray(mean, float) * r.gamma(k, 1.0 / k, size=np.shape(mean))
    return r.poisson(lam)


def _bdays(start: str, end: str) -> np.ndarray:
    return np.array(pd.bdate_range(start, end).strftime("%Y-%m-%d"))


def _capital_text(r: np.random.Generator, v: float) -> str:
    """Start-up capital as written on the paper form (free text)."""
    if np.isnan(v):
        return ["", "unknown", "don't know", "not sure"][r.integers(4)]
    iv = int(v)
    style = r.random()
    if style < 0.35:
        return str(iv)
    if style < 0.55:
        return f"R{iv}"
    if style < 0.70:
        return f"R {iv:,}".replace(",", " ")
    if style < 0.82:
        return f"{iv:,}"
    if style < 0.92 and iv >= 1000 and iv % 1000 == 0:
        return f"{iv // 1000}k"
    return f"R{iv:,}.00"


# --------------------------------------------------------------------------- #
# 3. Build the raw files
# --------------------------------------------------------------------------- #
def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    # ------------------------------------------------------------------ geography
    # Synthetic grid (not real coordinates): 24 neighbourhood clusters, 6 training venues.
    n_area = 24
    area_xy = np.column_stack([r.uniform(3, 36, n_area), r.uniform(3, 27, n_area)])
    area_w = r.lognormal(0, 0.45, n_area)
    area_w /= area_w.sum()
    area_code = np.array(ms.ids("A", n_area, width=2), dtype=object)
    big = np.argsort(-area_w)[:6]
    venue_xy = area_xy[np.sort(big)] + r.normal(0, 1.0, (6, 2))
    venue_id = np.array([f"V{i}" for i in range(1, 7)], dtype=object)

    # ------------------------------------------------------------------ unique businesses surveyed
    nU = N_SURVEYS - N_DUP
    status = np.array(["frame"] * N_FRAME + ["nonop"] * N_NONOP + ["misskey"] * N_MISSKEY + ["notowner"] * N_NOTOWNER)
    status = status[r.permutation(nU)]
    area = r.choice(n_area, size=nU, p=area_w)
    bx = area_xy[area, 0] + r.normal(0, CLUSTER_SD, nU)
    by = area_xy[area, 1] + r.normal(0, CLUSTER_SD, nU)
    ind = r.choice(len(INDUSTRIES), size=nU, p=IND_SHARE)
    z_s = r.normal(size=nU)                                         # latent business scale
    h = 0.25 * z_s + np.sqrt(1 - 0.25**2) * r.normal(size=nU)        # owner's human capital
    mot = 0.20 * h + np.sqrt(1 - 0.20**2) * r.normal(size=nU)        # motivation
    p_fem = np.where(np.isin(ind, FEMALE_IND), 0.75, np.where(np.isin(ind, MALE_IND), 0.12, 0.37))
    female = r.random(nU) < p_fem
    foreign = r.random(nU) < np.where(np.isin(ind, FOREIGN_IND), 0.24, 0.075)
    e_lat = ms.zscore(0.30 * h + 0.9 * foreign + r.normal(size=nU))  # breadth of exposure
    S0 = np.exp(MU_LOG_SALES + IND_SCALE[ind] + SIG_LOG_SALES * z_s + 0.10 * h)    # true monthly sales
    ft0 = np.minimum(_nb(r, np.exp(0.0 + 0.65 * z_s), 0.45), 40)
    pt0 = np.minimum(_nb(r, np.exp(-0.25 + 0.40 * z_s), 0.45), 30)
    yrs_true = np.exp(np.log(2.9) + 0.35 * z_s + 0.86 * r.normal(size=nU))

    # recruiting-survey answers (first visit)
    edu = np.digitize(0.85 * h + 0.55 * r.normal(size=nU), EDU_CUTS)
    years_rep = np.where(yrs_true < 2, _round_to(yrs_true, 0.5), np.round(yrs_true))
    years_rep = np.maximum(years_rep, 0.5)
    registered = r.random(nU) < ms.logistic(-0.90 + 0.95 * z_s + 0.35 * h)
    motivation = _scale5(mot, r, 0.6, 0.9)
    commitment = _scale5(0.7 * mot, r, 0.7, 0.8)
    ra_asp = _scale5(0.5 * mot + 0.4 * h + 0.2 * z_s, r, 0.6, 0.2)
    ra_eng = _scale5(0.8 * h - 0.4 * foreign, r, 0.6, 0.4)
    ra_lit = _scale5(0.85 * h, r, 0.55, 0.5)
    ra_num = _scale5(0.8 * h, r, 0.6, 0.3)
    sales_rec = _money_round(S0 * np.exp(r.normal(-0.10, 0.55, nU)))
    cust = r.poisson(np.exp(1.6 + 0.45 * z_s + IND_CUST[ind])) + 1
    workers = np.maximum(ft0 + pt0 + r.integers(-1, 2, nU), 0)
    role = np.where(r.random(nU) < 0.85, "Owner", "Co-owner").astype(object)
    noun = np.array([IND_TEXT[k][0] for k in ind], dtype=object)
    desc = np.empty(nU, dtype=object)
    for i in range(nU):
        n_, prod = IND_TEXT[ind[i]]
        t = OPER_TEXT[r.integers(len(OPER_TEXT))]
        desc[i] = t.format(noun=n_, Noun=n_[0].upper() + n_[1:], products=prod, cust=CUSTOMER_TEXT[r.integers(len(CUSTOMER_TEXT))])

    # non-operational businesses: idea-stage or closed (text + zero sales and customers)
    nonop = status == "nonop"
    for i in np.where(nonop)[0]:
        desc[i] = NONOP_TEXT[r.integers(len(NONOP_TEXT))].format(noun=noun[i])
    sales_rec[nonop] = 0
    cust[nonop] = 0
    workers[nonop] = r.integers(0, 2, nonop.sum())
    years_rep[nonop] = r.choice([0.0, 0.5], nonop.sum())
    # respondent is not the owner
    notown = status == "notowner"
    role[notown] = r.choice(["Employee", "Relative of owner"], notown.sum())

    contact = r.integers(1_000_000, 9_999_999, size=3 * nU)
    _, first = np.unique(contact, return_index=True)
    contact = contact[np.sort(first)][:nU]
    rec_days = _bdays("2012-07-02", "2012-09-07")      # 10 weeks from July 2012 (p. 5563)
    day_idx = r.integers(0, len(rec_days), nU)
    ra_pair = np.column_stack([np.arange(n_area) % N_RA, (np.arange(n_area) + 5) % N_RA])
    ra = ra_pair[area, r.integers(0, 2, nU)]

    rec = pd.DataFrame(
        {
            "_u": np.arange(nU),
            "_day": day_idx,
            "ra_id": [f"RA{k + 1:02d}" for k in ra],
            "area_code": area_code[area],
            "contact_key": [f"C{c}" for c in contact],
            "respondent_role": role,
            "business_description": desc,
            "industry": IND_LABEL[ind],
            "years_operating": years_rep,
            "registered": np.where(registered, "Yes", "No").astype(object),
            "education": EDU_LABEL[edu],
            "motivation": motivation,
            "commitment": commitment,
            "sales_last_month": sales_rec,
            "customers_per_day": cust.astype(float),
            "n_workers": workers.astype(float),
            "ra_aspirations": ra_asp,
            "ra_english": ra_eng,
            "ra_literacy": ra_lit,
            "ra_numeracy": ra_num,
        }
    )
    # incomplete key screening fields
    key_fields = ["education", "years_operating", "registered", "motivation", "commitment",
                  "ra_aspirations", "ra_english", "ra_literacy", "ra_numeracy"]
    for i in np.where(status == "misskey")[0]:
        k = 1 + int(r.random() < 0.3)
        for c in r.choice(key_fields, size=k, replace=False):
            rec.at[i, c] = np.nan
    # item non-response on fields that are not used for screening (frame businesses only)
    fr = np.where(status == "frame")[0]
    for c, rate in (("sales_last_month", 0.03), ("customers_per_day", 0.015), ("n_workers", 0.01)):
        m = fr[r.random(len(fr)) < rate]
        rec.loc[m, c] = np.nan

    # duplicates: the same business surveyed again later by another RA
    early = fr[day_idx[fr] < len(rec_days) - 12]
    dup_of = _choose(r, early, N_DUP)
    dups = rec.loc[dup_of].copy()
    dups["_day"] = np.minimum(day_idx[dup_of] + r.integers(3, 12, N_DUP), len(rec_days) - 1)
    other = np.where(ra_pair[area[dup_of], 0] == ra[dup_of], ra_pair[area[dup_of], 1], ra_pair[area[dup_of], 0])
    dups["ra_id"] = [f"RA{k + 1:02d}" for k in other]
    dups["motivation"] = np.clip(dups["motivation"] + r.integers(-1, 2, N_DUP), 1, 5)
    dups["commitment"] = np.clip(dups["commitment"] + r.integers(-1, 2, N_DUP), 1, 5)
    for c in ("ra_aspirations", "ra_english", "ra_literacy", "ra_numeracy"):
        dups[c] = np.clip(dups[c] + r.integers(-1, 2, N_DUP), 1, 5)
    dups["sales_last_month"] = _money_round(S0[dup_of] * np.exp(r.normal(-0.1, 0.55, N_DUP)))
    dups["customers_per_day"] = (r.poisson(np.exp(1.6 + 0.45 * z_s[dup_of] + IND_CUST[ind[dup_of]])) + 1).astype(float)
    for j, i in enumerate(dup_of):
        n_, prod = IND_TEXT[ind[i]]
        dups.iat[j, dups.columns.get_loc("business_description")] = OPER_TEXT[r.integers(len(OPER_TEXT))].format(
            noun=n_, Noun=n_[0].upper() + n_[1:], products=prod, cust=CUSTOMER_TEXT[r.integers(len(CUSTOMER_TEXT))]
        )
    rec_all = pd.concat([rec, dups], ignore_index=True)
    rec_all["_tie"] = r.random(len(rec_all))
    rec_all = rec_all.sort_values(["_day", "_tie"]).reset_index(drop=True)
    rec_all.insert(0, "recruit_id", ms.ids("R", len(rec_all), width=4))
    rec_all.insert(1, "survey_date", rec_days[rec_all["_day"].to_numpy()])
    first_id = rec_all.drop_duplicates("_u", keep="first").set_index("_u")["recruit_id"]
    rid_of_u = first_id.reindex(np.arange(nU)).to_numpy()
    recruitment = rec_all.drop(columns=["_u", "_day", "_tie"])

    # ------------------------------------------------------------------ screening composite and invitations
    # Assumed rule (the paper lists the ingredients but not the weights, p. 5564): equal-weighted
    # average of z-scores (within the 1,951-business frame) of nine screening answers.
    fu = fr  # unique index of frame businesses
    X = np.column_stack(
        [
            edu[fu],
            np.log1p(years_rep[fu]),
            registered[fu].astype(float),
            motivation[fu],
            commitment[fu],
            ra_asp[fu],
            ra_eng[fu],
            ra_lit[fu],
            ra_num[fu],
        ]
    ).astype(float)
    Z = (X - X.mean(0)) / X.std(0, ddof=1)
    comp = np.round(Z.mean(1), 10)
    rid_num = np.array([int(s[1:]) for s in rid_of_u[fu]])
    order = np.lexsort((rid_num, -comp))
    invited_u = fu[order[:N_INVITE]]
    rank_of = {u: k + 1 for k, u in enumerate(fu[order])}

    d_venue_u = np.sqrt(((np.column_stack([bx, by])[:, None, :] - venue_xy[None, :, :]) ** 2).sum(-1)).min(1)
    w_take = np.exp(0.8 * mot[invited_u] + 0.3 * h[invited_u] + 0.3 * z_s[invited_u] - 0.05 * d_venue_u[invited_u])
    attended_u = _choose(r, invited_u, N_BASE + N_REG_INCOMPLETE, w_take)
    incomplete_u = _choose(r, attended_u, N_REG_INCOMPLETE)
    base_u = np.array([u for u in attended_u if u not in set(incomplete_u)])
    base_u = base_u[np.argsort([rank_of[u] for u in base_u])]

    call_days = _bdays("2012-09-03", "2012-09-14")
    reg_days = _bdays("2012-09-10", "2012-09-28")
    reg_sessions = np.sort(r.choice(len(reg_days), 12, replace=False))
    inv_rank = np.array([rank_of[u] for u in invited_u])
    call_idx = np.minimum((inv_rank - 1) * len(call_days) // N_INVITE, len(call_days) - 1)
    att_set = set(attended_u.tolist())
    inc_set = set(incomplete_u.tolist())
    session_of = {}
    for u, ci in zip(invited_u, call_idx):
        if u in att_set:
            ok = [k for k, d in enumerate(reg_sessions) if reg_days[d] >= call_days[ci]]
            ok = ok if ok else [len(reg_sessions) - 1]
            session_of[u] = ok[min(int(r.integers(0, 3)), len(ok) - 1)]
    outcome = np.where(
        np.isin(invited_u, attended_u),
        "Reached",
        r.choice(["Reached", "Reached", "Reached", "Message left", "Number not in service"], N_INVITE),
    )
    inv = pd.DataFrame(
        {
            "recruit_id": rid_of_u[invited_u],
            "invite_rank": inv_rank,
            "call_date": call_days[call_idx],
            "call_outcome": outcome,
            "session_id": [f"REG{session_of[u] + 1:02d}" if u in session_of else np.nan for u in invited_u],
            "session_date": [reg_days[reg_sessions[session_of[u]]] if u in session_of else np.nan for u in invited_u],
            "attended_registration": np.isin(invited_u, attended_u).astype(int),
            "baseline_complete": np.array([1 if (u in att_set and u not in inc_set) else 0 for u in invited_u]),
        }
    ).sort_values("recruit_id").reset_index(drop=True)

    # ------------------------------------------------------------------ baseline survey (852)
    n = N_BASE
    b_sess = np.array([session_of[u] for u in base_u])
    perm = np.lexsort((r.random(n), b_sess))
    base_u = base_u[perm]
    b_sess = b_sess[perm]
    firm_id = np.array(ms.ids("F", n, width=3), dtype=object)
    U = base_u
    zs, hb, mb, eb = z_s[U], h[U], mot[U], e_lat[U]
    fem, forg, indb = female[U], foreign[U], ind[U]

    race = np.where(
        forg,
        r.choice(["Black African", "Indian/Asian", "Other"], n, p=[0.86, 0.06, 0.08]),
        r.choice(["Black African", "Coloured", "Indian/Asian", "White"], n, p=[0.60, 0.29, 0.04, 0.07]),
    ).astype(object)
    nationality = np.where(forg, r.choice(NATIONALITIES, n, p=[0.32, 0.22, 0.14, 0.12, 0.08, 0.07, 0.05]), "South Africa").astype(object)
    edu_b = edu[U].copy()
    flip = r.random(n) < 0.06
    edu_b[flip] = np.clip(edu_b[flip] + r.choice([-1, 1], flip.sum()), 0, 5)
    age = np.clip(np.round(37.4 + 9.8 * r.normal(size=n) + 1.2 * zs), 19, 72).astype(int)
    birth_year = 2012 - age
    n_child = np.minimum(_nb(r, np.full(n, 1.90), 5.0), 9)
    n_jobs = np.minimum(_nb(r, np.exp(0.36 + 0.60 * eb), 1.8), 15)
    job_size = np.where(n_jobs == 0, 0, np.clip(np.round(4.0 + 1.9 * eb + 1.3 * r.normal(size=n)), 1, 8)).astype(int)
    job_prod = np.where(n_jobs == 0, 0, np.minimum(_nb(r, np.exp(0.90 + 0.40 * eb), 3.0), 20))
    migrant = r.random(n) < ms.logistic(-0.1 + 0.9 * eb + 2.0 * forg)
    yrs_out = np.where(migrant, np.round(np.exp(np.log(12.0) + 0.50 * eb + 1.10 * r.normal(size=n)), 1), 0.0)
    yrs_out = np.minimum(yrs_out, age - 15)
    n_lang = np.clip(1 + r.poisson(np.exp(0.33 + 0.40 * eb + 0.25 * forg)), 1, 8)
    store_p = ms.logistic(-0.70 + 0.95 * zs)
    structure = np.where(
        r.random(n) < store_p, 0, r.choice([1, 2, 3], n, p=[0.36, 0.28, 0.36])
    )
    reg_b = registered[U].copy()
    flip = r.random(n) < 0.04
    reg_b[flip] = ~reg_b[flip]
    age_bus = np.maximum(yrs_true[U] * np.exp(r.normal(0, 0.15, n)), 0.25)
    start_total = np.round((2012 + 8 / 12 - age_bus) * 12).astype(int)     # months since year 0
    start_year = start_total // 12
    start_month = start_total % 12 + 1
    hours_day = np.clip(_round_to(8.7 + 2.9 * r.normal(size=n) + 0.3 * zs, 0.5), 3, 16)
    days_week = r.choice([4, 5, 6, 7], n, p=[0.04, 0.20, 0.46, 0.30])
    credit = r.random(n) < ms.logistic(-3.4 + 0.7 * zs + 0.5 * reg_b)
    cap = np.exp(np.log(7000) + 0.45 * zs + 1.35 * r.normal(size=n))
    cap = _round_to(cap, np.where(cap < 2000, 100, 500))
    cap[r.choice(n, 2, replace=False)] = [2_000_000.0, 5_000_000.0]          # two extreme answers
    cap[r.random(n) < 0.07] = np.nan
    cap_txt = np.array([_capital_text(r, v) for v in cap], dtype=object)
    bxy = np.column_stack([bx[U], by[U]])

    # ------------------------------------------------------------------ randomisation (stratified)
    size_hi = (ft0[U] + pt0[U]) >= 2
    stratum = np.array(
        [f"{'F' if f else 'M'}-{'E1' if e >= 3 else 'E0'}-{'S1' if s else 'S0'}-{'R1' if g else 'R0'}"
         for f, e, s, g in zip(fem, edu_b, size_hi, reg_b)],
        dtype=object,
    )
    p_arm = np.array([ARM_N[a] for a in ARMS], float) / n
    arm_k = np.full(n, -1)
    for s in sorted(set(stratum)):
        idx = r.permutation(np.where(stratum == s)[0])
        cnt = np.floor(len(idx) * p_arm).astype(int)
        rem = len(idx) - cnt.sum()
        if rem > 0:
            cnt[r.choice(3, size=rem, replace=False, p=p_arm)] += 1
        arm_k[idx] = np.repeat(np.arange(3), cnt)
    target = np.array([ARM_N[a] for a in ARMS])
    while True:
        have = np.bincount(arm_k, minlength=3)
        if (have == target).all():
            break
        over, under = int(np.argmax(have - target)), int(np.argmin(have - target))
        mv = r.choice(np.where(arm_k == over)[0])
        arm_k[mv] = under
    arm = np.array(ARMS, dtype=object)[arm_k]
    FIN = (arm == "finance").astype(float)
    MKT = (arm == "marketing").astype(float)

    # ------------------------------------------------------------------ classes and sessions
    venue_classes = [3, 2, 2, 2, 2, 2]
    classes = []
    for course, days, seats in (
        ("finance", ("Monday", "Wednesday", "Friday"), [21] * 6 + [20] * 7),
        ("marketing", ("Tuesday", "Thursday", "Saturday"), [21] * 10 + [20] * 3),
    ):
        k = 0
        for v, nc in enumerate(venue_classes):
            for j in range(nc):
                classes.append(
                    {
                        "class_id": f"{'FIN' if course == 'finance' else 'MKT'}{k + 1:02d}",
                        "course": course,
                        "venue": v,
                        "weekday": days[(v + j) % 3],
                        "time_slot": "09:00-13:00" if (j % 2 == 0) else "14:00-18:00",
                        "seats": seats[k],
                    }
                )
                k += 1
    cls = pd.DataFrame(classes)
    dist_v = np.sqrt(((bxy[:, None, :] - venue_xy[None, :, :]) ** 2).sum(-1))
    class_of = np.full(n, None, dtype=object)
    for course in ("finance", "marketing"):
        free = {row.class_id: row.seats for row in cls[cls.course == course].itertuples()}
        for i in r.permutation(np.where(arm == course)[0]):
            for v in np.argsort(dist_v[i]):
                cands = [c for c in cls[(cls.course == course) & (cls.venue == v)].class_id if free[c] > 0]
                if cands:
                    c = cands[int(r.integers(len(cands)))]
                    free[c] -= 1
                    class_of[i] = c
                    break
    wk0 = pd.Timestamp("2012-10-08")  # Monday of training week 1 (Oct-Dec 2012, p. 5564)
    wd = {"Monday": 0, "Tuesday": 1, "Wednesday": 2, "Thursday": 3, "Friday": 4, "Saturday": 5}
    sess_rows = []
    for row in cls.itertuples():
        for m in range(1, 11):
            d = wk0 + pd.Timedelta(days=7 * (m - 1) + wd[row.weekday])
            sess_rows.append(
                {
                    "class_id": row.class_id,
                    "course": row.course,
                    "module": m,
                    "session_date": d.strftime("%Y-%m-%d"),
                    "weekday": row.weekday,
                    "time_slot": row.time_slot,
                    "venue_id": venue_id[row.venue],
                    "venue_x_km": venue_xy[row.venue, 0] * KM_PER_UNIT,
                    "venue_y_km": venue_xy[row.venue, 1] * KM_PER_UNIT,
                }
            )
    sessions = pd.DataFrame(sess_rows)
    sess_date = {(s.class_id, s.module): s.session_date for s in sessions.itertuples()}

    # ------------------------------------------------------------------ attendance and evaluation
    venue_of_class = dict(zip(cls.class_id, cls.venue))
    dist_class = np.array([dist_v[i, venue_of_class[c]] if c is not None else np.nan for i, c in enumerate(class_of)])
    att_rows, ev_rows = [], []
    mod_w = np.array([1.35, 1.25, 1.15, 1.05, 1.0, 0.95, 0.9, 0.85, 0.7, 1.0])
    K = np.zeros(n, int)
    for course in ("finance", "marketing"):
        idx = np.where(arm == course)[0]
        w = np.exp(0.6 * mb[idx] - 0.04 * dist_class[idx])
        att = _choose(r, idx, N_ATTEND[course], w)
        cert = _choose(r, att, N_CERT[course], np.exp(0.6 * mb[att] - 0.03 * dist_class[att]))
        nocert = np.setdiff1d(att, cert)
        pk = [0.40, 0.29, 0.17, 0.09, 0.05] if course == "finance" else [0.44, 0.29, 0.15, 0.08, 0.04]
        K[cert] = r.choice([6, 7, 8, 9, 10], len(cert), p=pk)
        K[nocert] = r.choice([1, 2, 3, 4, 5], len(nocert), p=[0.30, 0.22, 0.18, 0.16, 0.14])
    same_course = {c: cls[cls.course == cls.set_index("class_id").loc[c, "course"]].class_id.tolist() for c in cls.class_id}
    attended_mods = {}
    for i in np.where(K > 0)[0]:
        mods = np.sort(r.choice(np.arange(1, 11), K[i], replace=False, p=mod_w / mod_w.sum()))
        attended_mods[i] = mods
        for m in mods:
            c = class_of[i]
            if r.random() < 0.03:  # make-up session in another class of the same course
                c = [x for x in same_course[c] if x != c][int(r.integers(N_CLASS - 1))]
            att_rows.append({"firm_id": firm_id[i], "class_id": c, "module": int(m), "session_date": sess_date[(c, int(m))]})
            if r.random() < 0.012:  # signed the register twice
                att_rows.append({"firm_id": firm_id[i], "class_id": c, "module": int(m), "session_date": sess_date[(c, int(m))]})
    attendance = pd.DataFrame(att_rows)
    attendance["_o"] = attendance["session_date"] + attendance["firm_id"]
    attendance = attendance.sort_values(["_o", "module"], kind="mergesort").drop(columns="_o").reset_index(drop=True)

    for i in np.where(K > 0)[0]:
        fin_c = arm[i] == "finance"
        ability = 0.8 * hb[i] + 0.45 * r.normal()
        pre_f = r.binomial(16, ms.logistic(-0.88 + ability))
        pre_m = r.binomial(16, ms.logistic(-1.65 + 0.9 * ability))
        has10 = 10 in attended_mods[i]
        post_f = r.binomial(16, ms.logistic(-0.88 + ability + (0.45 if fin_c else 0.10))) if has10 else np.nan
        post_m = r.binomial(16, ms.logistic(-1.65 + 0.9 * ability + (1.10 if fin_c else 1.45))) if has10 else np.nan
        fb = r.random() < 0.9  # feedback form returned
        ev_rows.append(
            {
                "firm_id": firm_id[i],
                "course": arm[i],
                "pretest_finance": pre_f,
                "pretest_marketing": pre_m,
                "posttest_finance": post_f,
                "posttest_marketing": post_m,
                "exercise_score": float(np.clip(np.round(3.95 + (0.12 if fin_c else -0.12) + 0.5 * hb[i] + 1.15 * r.normal(), 1), 1, 7)),
                "engagement_score": float(np.clip(np.round(4.30 + (0.1 if fin_c else -0.1) + 0.4 * mb[i] + 1.5 * r.normal(), 1), 1, 7)),
                "sat_overall": float(r.choice([3, 4, 5, 6, 7], p=[0.01, 0.03, 0.10, 0.40, 0.46])) if fb else np.nan,
                "sat_length_difficulty": float(r.choice([1, 2, 3, 4, 5, 6, 7], p=[0.10, 0.08, 0.10, 0.16, 0.15, 0.19, 0.22])) if fb else np.nan,
                "sat_relevance": float(r.choice([3, 4, 5, 6, 7], p=[0.01, 0.04, 0.10, 0.45, 0.40])) if fb else np.nan,
                "sat_value": float(r.choice([2, 3, 4, 5, 6, 7], p=[0.01, 0.03, 0.05, 0.13, 0.33, 0.45] if fin_c else [0.02, 0.03, 0.07, 0.17, 0.34, 0.37])) if fb else np.nan,
                "wtp_rand": float(_round_to(np.exp(np.log(830 if fin_c else 710) + 0.65 * r.normal()), 50)) if fb else np.nan,
            }
        )
    evaluation = pd.DataFrame(ev_rows)
    evaluation["certificate_issued"] = np.array([int(len(set(attended_mods[i])) >= 6) for i in np.where(K > 0)[0]])

    # ------------------------------------------------------------------ follow-up samples (exact counts)
    agez = ms.zscore(age.astype(float))
    w_resp = np.exp(0.2 * agez - 0.5 * forg + 0.15 * zs)
    in_mid = np.zeros(n, bool)
    in_end = np.zeros(n, bool)
    oper_mid = np.zeros(n, bool)
    oper_end = np.zeros(n, bool)
    w_close = np.exp(-0.7 * zs - 0.3 * hb)
    for a in ARMS:
        idx = np.where(arm == a)[0]
        either = _choose(r, idx, N_EITHER[a], w_resp[idx])
        n_both = N_MID[a] + N_END[a] - N_EITHER[a]
        both = _choose(r, either, n_both, w_resp[either])
        rest = np.setdiff1d(either, both)
        mid_only = _choose(r, rest, N_MID[a] - n_both)
        end_only = np.setdiff1d(rest, mid_only)
        mids = np.concatenate([both, mid_only])
        ends = np.concatenate([both, end_only])
        in_mid[mids] = True
        in_end[ends] = True
        closed_m = _choose(r, mids, N_MID[a] - N_OPER_MID[a], w_close[mids])
        oper_mid[np.setdiff1d(mids, closed_m)] = True
        forced = np.intersect1d(closed_m, ends)
        cand = np.setdiff1d(ends, forced)
        extra = _choose(r, cand, N_END[a] - N_OPER_END[a] - len(forced), w_close[cand])
        oper_end[np.setdiff1d(ends, np.concatenate([forced, extra]))] = True

    # ------------------------------------------------------------------ outcome process
    # heterogeneity drivers (latent, so any reasonable composite recovers them only partly)
    e_pct = (np.argsort(np.argsort(eb)) + 0.5) / n
    est_lat = 0.75 * zs + 0.35 * ms.zscore(np.log1p(age_bus)) + 0.30 * reg_b
    est_pct = (np.argsort(np.argsort(est_lat)) + 0.5) / n
    m_i = MKT_M0 + MKT_M1 * (1 - e_pct) ** 3
    fs_i = FIN_S1 * est_pct**3
    eff_i = FIN_E0 + FIN_E1 * est_pct

    S0b = S0[U]
    ft_b, pt_b = ft0[U], pt0[U]
    mat = np.clip(0.82 * IND_MAT[indb] * np.exp(r.normal(0, 0.25, n)), 0.02, 0.85)
    stock_sh = np.clip(IND_STOCK[indb] + r.normal(0, 0.04, n), 0.02, 0.99)
    en_ratio = 0.7 * IND_EN[indb] * np.exp(r.normal(0, 0.60, n))
    en_fixed = r.uniform(50, 150, n)
    tr_ratio = np.where(indb == TRANSPORT_IND, 0.18, 0.02) * np.exp(r.normal(0, 0.5, n))
    has_eq = r.random(n) < np.where(np.isin(indb, EQUIP_IND), 0.85, 0.45)
    eq_ratio = np.where(np.isin(indb, EQUIP_IND), 0.03, 0.012) * np.exp(r.normal(0, 0.6, n))
    food_day = r.uniform(8, 22, n)
    phone_day = r.uniform(3, 10, n)
    landline = r.random(n) < 0.18 + 0.2 * (structure == 0)
    svc_ratio = 0.006 * np.exp(r.normal(0, 0.6, n))
    bank = r.random(n) < ms.logistic(0.2 + 0.8 * zs)
    promo = r.random(n) < 0.45
    fee_ratio = 0.012 * np.exp(r.normal(0, 0.5, n))
    small_fee = np.where(r.random(n) < 0.4, r.uniform(30, 150, n), 0.0)
    rent = np.select(
        [structure == 0, structure == 1, structure == 2],
        [1500 * np.exp(0.35 * zs + r.normal(0, 0.4, n)), 500 * np.exp(r.normal(0, 0.4, n)), 350 * np.exp(r.normal(0, 0.4, n))],
        default=np.where(r.random(n) < 0.3, 200.0, 0.0),
    )
    security = np.where(r.random(n) < 0.25, r.uniform(80, 400, n), 0.0)
    w_ft = 1400 * np.exp(0.15 * zs + r.normal(0, 0.25, n))
    w_pt = 650 * np.exp(r.normal(0, 0.3, n))
    paid_share = r.uniform(0.5, 0.95, n)
    p_loan = ms.logistic(-1.7 + 0.4 * zs + 0.8 * credit)
    loan_amt = 700 * np.exp(0.4 * zs + r.normal(0, 0.6, n))
    gas = np.isin(indb, FOOD_IND) | (r.random(n) < 0.15)
    sup_mult = np.exp(r.normal(-0.045, 0.30, n))
    days_b = days_week.astype(float)
    eta = ms.corr_normal(n, np.array([[1, RHO_ETA], [RHO_ETA, 1]]), r) * SIG_ETA

    def true_round(rd: str) -> dict:
        """True monthly sales, workers and cost components in one round."""
        if rd == "baseline":
            S, mk, fi, fe, fst, ph_e = S0b.copy(), 0.0, 0.0, 0.0, 0.0, 0.0
            S_plan = S
            FT, PT = ft_b.astype(float), pt_b.astype(float)
            days = days_b
        else:
            k = 0 if rd == "midline" else 1
            mk, fi = MKT * PH_MKT[rd], FIN * PH_FIN_S[rd]
            fe = FIN * eff_i * PH_FIN_E[rd]
            fst = FIN * eff_i * PH_FIN_ST[rd]
            ph_e = PH_EMP[rd]
            S = S0b * np.exp(G_ROUND[rd] + eta[:, k]) * (1 + m_i * mk + fs_i * fi)
            slump = r.random(n) < P_SLUMP * (1 - SLUMP_CUT * (FIN + MKT) * PH_SLUMP[rd])
            S_plan = S.copy()                       # purchases follow planned sales
            S = S * np.where(slump, np.exp(r.normal(-0.9, 0.3, n)), 1.0)
            FT = (np.minimum(r.poisson((ft_b * 0.62 + 0.22) * np.exp(0.70 * r.normal(size=n) + 0.3 * eta[:, k])), 60)
                  + MKT * r.poisson(MKT_FT * ph_e, n) + FIN * r.poisson(FIN_FT * ph_e, n))
            PT = (np.minimum(r.poisson(PT_ROUND[rd] * (pt_b * 0.70 + 0.45) * np.exp(0.55 * r.normal(size=n))), 40)
                  + MKT * r.poisson(MKT_PT * ph_e, n) + FIN * r.poisson(FIN_PT * ph_e, n))
            days = np.clip(days_b + r.choice([-1, 0, 0, 0, 0, 1], n), 3, 7)
        c = {}
        matS = mat * S_plan
        c["stock"] = matS * stock_sh * (1 + MKT_INV * mk) * (1 - fst) * np.exp(r.normal(0, 0.15, n))
        c["supplies"] = matS * (1 - stock_sh) * sup_mult * (1 - 1.5 * fe) * np.exp(r.normal(0, 0.15, n))
        c["energy"] = (en_ratio * S * (1 - fe) + en_fixed) * np.exp(r.normal(0, 0.10, n))
        c["transport"] = (tr_ratio * S + 60) * np.exp(r.normal(0, 0.25, n))
        c["equipment"] = has_eq * eq_ratio * S * np.exp(r.normal(0, 0.5, n))
        c["food"] = food_day * days * MONTH
        c["phone"] = phone_day * days * MONTH + landline * 250
        c["services"] = svc_ratio * S + bank * 60 + promo * 200 * mk
        c["fees"] = np.where(reg_b, 120 + fee_ratio * S, small_fee)
        c["rent"] = rent * np.exp(r.normal(0, 0.03, n))
        c["security"] = security
        paid_ft = r.binomial(FT.astype(int), paid_share)
        paid_pt = r.binomial(PT.astype(int), paid_share)
        c["wages_ft"] = paid_ft * w_ft
        c["wages_pt"] = paid_pt * w_pt
        c["staff_other"] = 0.04 * (c["wages_ft"] + c["wages_pt"])
        loan_now = r.random(n) < np.clip(p_loan + (0.15 * fi if rd != "baseline" else 0), 0, 1)
        c["loans"] = loan_now * loan_amt
        c = {key: val * psi for key, val in c.items()}
        return {"S": S, "FT": FT, "PT": PT, "days": days, "c": c}

    # rescale every firm's cost structure so that its baseline cost-to-sales ratio is kappa
    psi = np.ones(n)
    raw_cost = sum(true_round("baseline")["c"].values())
    kappa = np.clip(r.normal(KAPPA_MU, KAPPA_SD, n), 0.15, 1.40)
    psi = np.clip(kappa * S0b / raw_cost, 0.25, 4.0)
    base_true = true_round("baseline")
    base_cost = sum(base_true["c"].values())
    _TRUTH.update({"arm": arm, "firm_id": firm_id, "S0": S0b, "C0": base_cost, "e_pct": e_pct, "est_pct": est_pct})

    # baseline outcome questions on the paper form (single recall questions)
    P0 = S0b - base_cost
    b_sales = _money_round(S0b * np.exp(r.normal(-0.10, 0.35, n)))
    b_costs = _money_round(base_cost * np.exp(r.normal(-0.20, 0.40, n)))
    b_profit = np.where(P0 > 0, _money_round(np.maximum(P0, 0) * np.exp(r.normal(-0.30, 0.60, n))), 0.0)
    b_profit[(P0 > 0) & (r.random(n) < 0.08)] = 0.0
    for v in (b_sales, b_costs, b_profit):
        v[r.random(n) < 0.04] = np.nan

    baseline = pd.DataFrame(
        {
            "firm_id": firm_id,
            "recruit_id": rid_of_u[U],
            "session_id": [f"REG{s + 1:02d}" for s in b_sess],
            "baseline_date": [reg_days[reg_sessions[s]] for s in b_sess],
            "owner_gender": np.where(fem, "Female", "Male").astype(object),
            "race": race,
            "nationality": nationality,
            "education": EDU_LABEL[edu_b],
            "birth_year": birth_year,
            "n_children": n_child,
            "n_prev_salaried_jobs": n_jobs,
            "longest_job_firm_size": JOB_SIZE_LABEL[job_size],
            "longest_job_n_products": job_prod,
            "years_outside_province": yrs_out,
            "n_languages_fluent": n_lang,
            "industry": IND_LABEL[indb],
            "structure_type": STRUCTURES[structure],
            "registered": np.where(reg_b, "Yes", "No").astype(object),
            "start_year": start_year,
            "start_month": start_month,
            "n_fulltime": ft_b,
            "n_parttime": pt_b,
            "hours_per_day": hours_day,
            "days_per_week": days_week,
            "formal_credit_12m": np.where(credit, "Yes", "No").astype(object),
            "startup_capital": cap_txt,
            "sales_last_month": b_sales,
            "costs_last_month": b_costs,
            "profit_last_month": b_profit,
            "x_km": bxy[:, 0] * KM_PER_UNIT,
            "y_km": bxy[:, 1] * KM_PER_UNIT,
        }
    )
    randomization = pd.DataFrame(
        {
            "firm_id": firm_id,
            "stratum": stratum,
            "arm": arm,
            "class_id": class_of,
            "randomization_date": "2012-10-02",
        }
    )

    # ------------------------------------------------------------------ follow-up surveys
    CATS = [
        (1, "Loans for business", [("Repayment to bank or formal lender", "loans", 1.0)]),
        (2, "Stock and inventory", [("Stock bought for resale", "stock", 1.0)]),
        (3, "Supplies and materials", [("Raw materials and ingredients", "supplies", 0.8), ("Packaging and consumables", "supplies", 0.2)]),
        (4, "Employees", [("Wages of full-time workers", "wages_ft", 1.0), ("Wages of part-time workers", "wages_pt", 1.0), ("Other staff costs", "staff_other", 1.0)]),
        (5, "Location and rent", [("Rent for business premises", "rent", 1.0), ("Security, levies and storage", "security", 1.0)]),
        (6, "Energy and electricity", [("Electricity", "energy", 0.85), ("Gas, paraffin or other fuel", "energy", 0.15)]),
        (7, "Transport and travel", [("Transport to buy stock", "transport", 0.6), ("Delivery and client trips", "transport", 0.4)]),
        (8, "Equipment rental and repairs", [("Equipment rental", "equipment", 0.4), ("Repairs and maintenance", "equipment", 0.6)]),
        (9, "Food and water at work", [("Food and drinks while at work", "food", 1.0)]),
        (10, "Phone and communication", [("Airtime and data", "phone", 1.0)]),
        (11, "Services", [("Bank charges", "services", 0.3), ("Other business services", "services", 0.7)]),
        (12, "Fees and taxes", [("Licences, permits and municipal fees", "fees", 0.7), ("Taxes", "fees", 0.3)]),
    ]
    PERIOD_P = {
        "stock": ([0.10, 0.60, 0.30]), "supplies": ([0.15, 0.55, 0.30]), "wages_ft": ([0.0, 0.45, 0.55]),
        "wages_pt": ([0.10, 0.60, 0.30]), "staff_other": ([0.0, 0.3, 0.7]), "rent": ([0.0, 0.05, 0.95]),
        "security": ([0.0, 0.1, 0.9]), "energy": ([0.05, 0.45, 0.50]), "transport": ([0.45, 0.40, 0.15]),
        "equipment": ([0.0, 0.2, 0.8]), "food": ([0.85, 0.15, 0.0]), "phone": ([0.55, 0.35, 0.10]),
        "services": ([0.0, 0.1, 0.9]), "fees": ([0.0, 0.0, 1.0]), "loans": ([0.0, 0.25, 0.75]),
    }
    fu_rows, cost_rows = [], []
    prac_rows = []
    mid_days = _bdays("2013-05-06", "2013-06-28")
    end_days = _bdays("2013-10-01", "2013-11-29")
    truth_rounds = {}
    for rd, inset, operset, vdays in (("midline", in_mid, oper_mid, mid_days), ("endline", in_end, oper_end, end_days)):
        tr = true_round(rd)
        S, FT, PT, days = tr["S"], tr["FT"], tr["PT"], tr["days"]
        comp_true = tr["c"]
        visit = vdays[r.integers(0, len(vdays), n)]
        enum = r.integers(1, 15, n)
        # sales anchors and the final sales answer (entered before the cost sections)
        s_recall = _money_round(S * np.exp(r.normal(-0.12, 0.35, n)))
        best = _money_round(S * np.exp(r.normal(0.30, 0.18, n)))
        worst = _money_round(S * np.exp(r.normal(-0.40, 0.22, n)))
        typical = _round_to(S / (days * MONTH) * np.exp(r.normal(0, 0.25, n)), 10)
        typical = np.maximum(typical, 10)
        anchor_mean = (s_recall + (best + worst) / 2 + typical * days * MONTH) / 3
        s_final = _round_to(np.exp(0.6 * np.log(S) + 0.4 * np.log(anchor_mean) + r.normal(0, 0.06, n)), 50)
        costs_first = np.zeros(n)
        costs_final = np.zeros(n)
        for i in range(n):
            if not operset[i]:
                continue
            items = []  # [category_no, category, component, period, conversion, amount]
            for cno, clabel, comps in CATS:
                for comp_label, key, share in comps:
                    v = comp_true[key][i] * share
                    if key == "loans" and v > 0 and not credit[i]:
                        comp_label = "Repayment to informal lender or savings group" if r.random() < 0.7 else "Repayment to family or friends"
                    if key == "energy" and comp_label.startswith("Gas") and not gas[i]:
                        continue
                    if key == "energy" and comp_label == "Electricity" and not gas[i]:
                        v = comp_true[key][i]
                    if v <= 1:
                        continue
                    per = ("day", "week", "month")[int(r.choice(3, p=PERIOD_P[key]))]
                    conv = {"day": days[i] * MONTH, "week": MONTH, "month": 1.0}[per]
                    amt = max(float(_money_round(np.array([v / conv * np.exp(r.normal(0, 0.10))]))[0]), 5.0)
                    items.append([cno, clabel, comp_label, per, conv, amt])
            first = [it[4] * it[5] for it in items]          # monthly values on the first pass
            tot = sum(first)
            if tot > s_final[i] and r.random() < REVISE_NEG:
                # the summary page shows a loss; the respondent goes back and lowers the biggest items
                excess = tot - s_final[i] * (1 - r.uniform(0.0, 0.08))
                for j in np.argsort([-m for m in first]):
                    if excess <= 0:
                        break
                    conv = items[j][4]
                    new_amt = max(float(_money_round(np.array([(first[j] - min(excess, 0.8 * first[j])) / conv]))[0]), 5.0)
                    excess -= first[j] - new_amt * conv
                    items[j][5] = new_amt
            elif items and r.random() < 0.15:
                # one line item was corrected after the respondent reviewed the summary page
                j = int(r.integers(len(items)))
                first[j] = first[j] * (1 + r.choice([-1, 1]) * r.uniform(0.2, 0.6))
            for cno, clabel, comp_label, per, conv, amt in items:
                cost_rows.append(
                    {"firm_id": firm_id[i], "round": rd, "category_no": cno, "category": clabel,
                     "component": comp_label, "period": per, "amount": amt}
                )
            costs_first[i] = sum(first)
            costs_final[i] = sum(it[4] * it[5] for it in items)
        p_final = np.round(s_final - costs_final)
        p_first = np.round(s_final - costs_first)
        P_true = S - sum(comp_true.values())
        if rd == "endline":
            p_rec = np.where(P_true > 0, _money_round(np.maximum(P_true, 1) * np.exp(r.normal(-0.35, 0.55, n))), 0.0)
            p_rec[(P_true > 0) & (r.random(n) < 0.10)] = 0.0
            neg = (P_true <= 0) & (r.random(n) < 0.3)
            p_rec[neg] = _money_round(r.uniform(200, 1500, neg.sum()))
        else:
            p_rec = np.full(n, np.nan)
        truth_rounds[rd] = {"S": S, "P": P_true, "FT": FT, "PT": PT}
        reasons = ["Not enough customers", "Owner took a wage job", "Lost premises", "Theft, fire or damage",
                   "Illness or family reasons", "Other"]
        miss_status = ["Could not be located", "Refused", "Moved away", "Owner unavailable after three visits"]
        for i in range(n):
            row = {"firm_id": firm_id[i], "round": rd, "visit_date": visit[i], "enumerator_id": f"EN{enum[i]:02d}"}
            if not inset[i]:
                row["interview_status"] = miss_status[int(r.choice(4, p=[0.45, 0.15, 0.25, 0.15]))]
            else:
                row["interview_status"] = "Completed"
                row["operating"] = int(operset[i])
                if not operset[i]:
                    row["closure_reason"] = reasons[int(r.choice(6, p=[0.40, 0.18, 0.14, 0.08, 0.12, 0.08]))]
                else:
                    row.update(
                        {
                            "days_open_week": int(days[i]),
                            "sales_recall": s_recall[i],
                            "sales_best_month": best[i],
                            "sales_worst_month": worst[i],
                            "sales_typical_day": typical[i],
                            "sales_final": s_final[i],
                            "profit_recall": p_rec[i],
                            "profit_first_pass": p_first[i],
                            "profit_final": p_final[i],
                            "n_fulltime": int(FT[i]),
                            "n_parttime": int(PT[i]),
                        }
                    )
            fu_rows.append(row)

        if rd == "midline":
            # business practices: 30 yes/no questions, asked of operating businesses at midline
            fin_skill = 0.55 * hb + 0.30 * zs + 0.75 * r.normal(size=n)
            mkt_skill = 0.35 * hb + 0.20 * zs + 0.30 * eb + 0.85 * r.normal(size=n)
            P = {}
            for g, spec in PRACTICE_GROUPS.items():
                skill = fin_skill if g.startswith("fin") else mkt_skill
                for j, (col, a_j) in enumerate(spec["items"]):
                    p = ms.logistic(a_j + spec["loading"] * skill)
                    gap = 1 - spec["ctrl_mean"]
                    p = 1 - (1 - p) * (1 - (FIN * spec["eff_fin"] + MKT * spec["eff_mkt"]) / gap)
                    ans = (r.random(n) < p).astype(float)
                    dk = r.random(n) < 0.015
                    ans[dk] = 8.0
                    P[col] = ans
            for i in np.where(operset)[0]:
                row = {"firm_id": firm_id[i]}
                row.update({c: int(P[c][i]) for c in P})
                prac_rows.append(row)

    _TRUTH["rounds"] = truth_rounds
    followup = pd.DataFrame(fu_rows)
    cols = ["firm_id", "round", "visit_date", "enumerator_id", "interview_status", "operating", "closure_reason",
            "days_open_week", "sales_recall", "sales_best_month", "sales_worst_month", "sales_typical_day",
            "sales_final", "profit_recall", "profit_first_pass", "profit_final", "n_fulltime", "n_parttime"]
    followup = followup.reindex(columns=cols)
    for c in ("operating", "days_open_week", "n_fulltime", "n_parttime"):
        followup[c] = followup[c].astype("Int64")
    costs = pd.DataFrame(cost_rows)
    practices = pd.DataFrame(prac_rows)

    return {
        "recruitment_survey.csv": recruitment,
        "invitation_log.csv": inv,
        "baseline_survey.csv": baseline,
        "randomization.csv": randomization,
        "training_sessions.csv": sessions,
        "training_attendance.csv": attendance,
        "training_evaluation.csv": evaluation,
        "followup_survey.csv": followup,
        "followup_cost_items.csv": costs,
        "midline_practices.csv": practices,
    }


# business-practice items (invented short labels; the paper names the significant items on
# pp. 5574-5575 and lists all 30 in its online appendix). Intercepts set so that control-group
# means match Tables 9-10; eff_* are the ITT shifts in Tables 9-10 (probability units).
PRACTICE_GROUPS = {
    "fin_track": {
        "items": [("fin_trk_records", -1.0), ("fin_trk_assets", -2.2), ("fin_trk_liabilities", -2.1),
                  ("fin_trk_money_in_out", -1.5), ("fin_trk_separate_household", -1.7)],
        "loading": 1.9, "ctrl_mean": 0.326, "eff_fin": 0.139, "eff_mkt": 0.012,
    },
    "fin_analyse": {
        "items": [("fin_ana_cash_available", -1.4), ("fin_ana_sales_growth", -1.8), ("fin_ana_fixed_variable", -2.3),
                  ("fin_ana_margin_by_product", -2.1), ("fin_ana_compare_periods", -1.7)],
        "loading": 1.9, "ctrl_mean": 0.324, "eff_fin": 0.097, "eff_mkt": 0.032,
    },
    "fin_plan": {
        "items": [("fin_pln_budget", -2.3), ("fin_pln_budget_vs_actual", -2.8), ("fin_pln_income_statement", -2.9),
                  ("fin_pln_loan_affordability", -2.5), ("fin_pln_financial_target", -2.2)],
        "loading": 1.9, "ctrl_mean": 0.207, "eff_fin": 0.117, "eff_mkt": 0.050,
    },
    "mkt_research": {
        "items": [("mkt_res_suppliers", -0.1), ("mkt_res_former_customers", -0.6), ("mkt_res_new_customer_needs", -0.5),
                  ("mkt_res_competitors", 0.0), ("mkt_res_ask_current_customers", -0.4)],
        "loading": 0.9, "ctrl_mean": 0.511, "eff_fin": 0.030, "eff_mkt": 0.102,
    },
    "mkt_tactics": {
        "items": [("mkt_tac_quality_design", -0.65), ("mkt_tac_prices", -0.75), ("mkt_tac_advertising", -1.05),
                  ("mkt_tac_new_product", -0.85), ("mkt_tac_special_offer", -0.65)],
        "loading": 0.9, "ctrl_mean": 0.414, "eff_fin": 0.041, "eff_mkt": 0.069,
    },
    "mkt_sales": {
        "items": [("mkt_sal_own_capabilities", 0.2), ("mkt_sal_advise_customers", 0.6), ("mkt_sal_body_language", 0.1),
                  ("mkt_sal_rank_by_criteria", 0.0), ("mkt_sal_follow_up", 0.4)],
        "loading": 0.9, "ctrl_mean": 0.611, "eff_fin": 0.069, "eff_mkt": 0.081,
    },
}


# --------------------------------------------------------------------------- #
# 4. Codebook
# --------------------------------------------------------------------------- #
RAND = "Rand (ZAR)"
_PRACTICE_DESC = {
    "fin_trk_records": "Keeps written records of the business",
    "fin_trk_assets": "Records the business's assets",
    "fin_trk_liabilities": "Records what the business owes",
    "fin_trk_money_in_out": "Records all money coming in and going out",
    "fin_trk_separate_household": "Keeps business and household money apart (item assumed)",
    "fin_ana_cash_available": "Uses records to see how much cash is available",
    "fin_ana_sales_growth": "Uses records to check whether sales are growing",
    "fin_ana_fixed_variable": "Separates fixed from variable costs",
    "fin_ana_margin_by_product": "Knows the margin on each product (item assumed)",
    "fin_ana_compare_periods": "Compares results with earlier months (item assumed)",
    "fin_pln_budget": "Prepares a budget for the business",
    "fin_pln_budget_vs_actual": "Compares actual spending with the budget",
    "fin_pln_income_statement": "Prepares an income statement",
    "fin_pln_loan_affordability": "Uses records to judge whether a loan or investment is affordable",
    "fin_pln_financial_target": "Sets a sales or profit target for the coming year (item assumed)",
    "mkt_res_suppliers": "Talks to suppliers about products",
    "mkt_res_former_customers": "Asks former customers for feedback",
    "mkt_res_new_customer_needs": "Finds out what new customers need",
    "mkt_res_competitors": "Checks competitors' prices and products (item assumed)",
    "mkt_res_ask_current_customers": "Asks current customers what else they would buy (item assumed)",
    "mkt_tac_quality_design": "Improved the quality or design of a product or service",
    "mkt_tac_prices": "Changed prices",
    "mkt_tac_advertising": "Advertised in any form (item assumed)",
    "mkt_tac_new_product": "Introduced a new product or service (item assumed)",
    "mkt_tac_special_offer": "Ran a special offer or discount (item assumed)",
    "mkt_sal_own_capabilities": "Analyses the business's own strengths and weaknesses",
    "mkt_sal_advise_customers": "Advises customers on which product suits them",
    "mkt_sal_body_language": "Watches customers' body language when selling",
    "mkt_sal_rank_by_criteria": "Ranks products by customers' buying criteria",
    "mkt_sal_follow_up": "Follows up with customers after a sale (item assumed)",
}

CODEBOOK = {
    "recruitment_survey.csv": {
        "description": "One row per short recruiting survey taken door to door (July-Sept 2012), before any cleaning: "
        "includes non-operational businesses, repeat visits to the same business, incomplete forms and respondents who are not owners.",
        "mimics": "Stage-1 recruiting survey by research assistants (pp. 5563-5564)",
        "unit": "recruiting survey (business visit)",
        "key": ["recruit_id"],
        "columns": {
            "recruit_id": "Survey ID, numbered in the order the surveys were taken",
            "survey_date": ("Date of the visit", "YYYY-MM-DD"),
            "ra_id": "Research assistant who took the survey (12 RAs)",
            "area_code": "Neighbourhood cluster visited (synthetic code)",
            "contact_key": "Scrambled contact number of the business; the same business visited twice has the same key",
            "respondent_role": ("Who answered", "Owner / Co-owner / Employee / Relative of owner"),
            "business_description": "Open-ended description of the business, its products and customers (synthetic text)",
            "industry": "Industry as classified by the RA (16 categories)",
            "years_operating": ("Years the business has been operating", "years"),
            "registered": ("Business formally registered", "Yes / No"),
            "education": "Owner's highest education level (6 categories)",
            "motivation": ("How important growing the business is to the owner", "1 (low) - 5 (high)"),
            "commitment": ("How sure the owner is to attend a 10-week course", "1 (low) - 5 (high)"),
            "sales_last_month": ("Rough sales last month", RAND),
            "customers_per_day": ("Customers on a typical day", "count"),
            "n_workers": ("People working in the business apart from the owner", "count"),
            "ra_aspirations": ("RA impression: owner's business aspirations", "1 (low) - 5 (high)"),
            "ra_english": ("RA impression: owner's English", "1 (low) - 5 (high)"),
            "ra_literacy": ("RA impression: owner's literacy", "1 (low) - 5 (high)"),
            "ra_numeracy": ("RA impression: owner's numeracy", "1 (low) - 5 (high)"),
        },
    },
    "invitation_log.csv": {
        "description": "One row per business invited to a registration session (the 1,500 best on the screening "
        "composite), with the outcome of the notification call and of the registration session.",
        "mimics": "Stage-3 invitation and registration records (p. 5564; Figure 1)",
        "unit": "invited business",
        "key": ["recruit_id"],
        "columns": {
            "recruit_id": "Recruiting-survey ID (first visit of the business)",
            "invite_rank": "Rank on the screening composite (1 = best)",
            "call_date": ("Date of the notification call", "YYYY-MM-DD"),
            "call_outcome": "Result of the notification call",
            "session_id": "Registration session attended (blank if none)",
            "session_date": ("Date of that session", "YYYY-MM-DD"),
            "attended_registration": ("Came to a registration session", "1 = yes, 0 = no"),
            "baseline_complete": ("Completed the whole baseline form", "1 = yes, 0 = no"),
        },
    },
    "baseline_survey.csv": {
        "description": "One row per business in the experiment: the paper baseline form filled in at the registration "
        "session (owner background, prior exposure, business characteristics, last month's sales, costs and profits).",
        "mimics": "Baseline survey run by the training partner on paper (p. 5564, endnote 5; Table 1)",
        "unit": "business (study participant)",
        "key": ["firm_id"],
        "columns": {
            "firm_id": "Study ID of the business (links all experiment files)",
            "recruit_id": "Recruiting-survey ID of the business",
            "session_id": "Registration session at which the form was completed",
            "baseline_date": ("Date of the baseline", "YYYY-MM-DD"),
            "owner_gender": ("Owner's gender", "Female / Male"),
            "race": "Owner's population group as reported",
            "nationality": "Owner's country of citizenship",
            "education": "Owner's highest education level (6 categories)",
            "birth_year": ("Owner's year of birth", "year"),
            "n_children": ("Number of children", "count"),
            "n_prev_salaried_jobs": ("Salaried jobs held before running this business", "count"),
            "longest_job_firm_size": ("Employees at the firm of the longest-held salaried job", "size bracket"),
            "longest_job_n_products": ("Products or product lines sold by that firm (0 if never employed)", "count"),
            "years_outside_province": ("Years lived outside the current province", "years"),
            "n_languages_fluent": ("Languages spoken fluently", "count"),
            "industry": "Industry of the business (16 categories)",
            "structure_type": "Type of premises",
            "registered": ("Business formally registered", "Yes / No"),
            "start_year": ("Year the business started", "year"),
            "start_month": ("Month the business started", "1-12"),
            "n_fulltime": ("Full-time workers (excluding the owner)", "count"),
            "n_parttime": ("Part-time workers", "count"),
            "hours_per_day": ("Hours the owner works in the business on a typical day", "hours"),
            "days_per_week": ("Days per week the business is open", "days"),
            "formal_credit_12m": ("Business loan from a bank or formal lender in the last 12 months", "Yes / No"),
            "startup_capital": ("Money invested to start the business, as written on the form", "free text (Rand)"),
            "sales_last_month": ("Sales last month, single question", RAND),
            "costs_last_month": ("Total costs last month, single question", RAND),
            "profit_last_month": ("Profit last month, single question", RAND),
            "x_km": ("Business location, east-west (synthetic grid, not real coordinates)", "km"),
            "y_km": ("Business location, north-south (synthetic grid)", "km"),
        },
    },
    "randomization.csv": {
        "description": "One row per business: randomisation stratum, assigned arm and assigned class.",
        "mimics": "Computer randomisation after the baseline (pp. 5563-5564)",
        "unit": "business",
        "key": ["firm_id"],
        "columns": {
            "firm_id": "Study ID of the business",
            "stratum": "Stratum: gender (F/M) - matric or more (E1/E0) - 2+ workers (S1/S0) - registered (R1/R0)",
            "arm": ("Assigned group", "finance / marketing / control"),
            "class_id": "Class the business was assigned to (blank for control)",
            "randomization_date": ("Date of the randomisation", "YYYY-MM-DD"),
        },
    },
    "training_sessions.csv": {
        "description": "One row per class and module: when and where each of the 260 sessions took place.",
        "mimics": "Training partner's class schedule (pp. 5564-5566)",
        "unit": "class x module",
        "key": ["class_id", "module"],
        "columns": {
            "class_id": "Class (13 finance, 13 marketing)",
            "course": ("Course", "finance / marketing"),
            "module": ("Module number", "1-10"),
            "session_date": ("Date of the session", "YYYY-MM-DD"),
            "weekday": "Day of the week the class meets",
            "time_slot": "Time of the 4-hour class",
            "venue_id": "Training venue",
            "venue_x_km": ("Venue location, east-west (synthetic grid)", "km"),
            "venue_y_km": ("Venue location, north-south (synthetic grid)", "km"),
        },
    },
    "training_attendance.csv": {
        "description": "Sign-in register: one row per signature. Participants sometimes attended a make-up session "
        "in another class, and a few signed twice, so rows are not unique business-module pairs.",
        "mimics": "Class attendance registers of the training partner (Table 2)",
        "unit": "signature on a class register",
        "key": [],
        "columns": {
            "firm_id": "Study ID of the business",
            "class_id": "Class whose register was signed",
            "module": ("Module number", "1-10"),
            "session_date": ("Date of the session", "YYYY-MM-DD"),
        },
    },
    "training_evaluation.csv": {
        "description": "One row per participant who attended at least one module: test scores, instructor ratings, "
        "feedback form and certificate.",
        "mimics": "Course tests, instructor assessments and feedback forms (Table 2)",
        "unit": "participant who attended",
        "key": ["firm_id"],
        "columns": {
            "firm_id": "Study ID of the business",
            "course": ("Course attended", "finance / marketing"),
            "pretest_finance": ("Finance knowledge test at the first module attended", "0-16"),
            "pretest_marketing": ("Marketing knowledge test at the first module attended", "0-16"),
            "posttest_finance": ("Finance test at module 10 (blank if absent)", "0-16"),
            "posttest_marketing": ("Marketing test at module 10 (blank if absent)", "0-16"),
            "exercise_score": ("Instructor's average score on exercises and applications", "1-7"),
            "engagement_score": ("Instructor's average score on engagement and participation", "1-7"),
            "sat_overall": ("Feedback: overall satisfaction (blank if no form returned)", "1-7"),
            "sat_length_difficulty": ("Feedback: satisfaction with length and difficulty", "1-7"),
            "sat_relevance": ("Feedback: business relevance", "1-7"),
            "sat_value": ("Feedback: value for time and money", "1-7"),
            "wtp_rand": ("Feedback: what the participant would pay for the course in future", RAND),
            "certificate_issued": ("Completion certificate issued by the training partner", "1 = yes, 0 = no"),
        },
    },
    "followup_survey.csv": {
        "description": "One row per business and follow-up round (every business was sought in both rounds): visit "
        "outcome, whether the business still operates and, for operating businesses, the sales anchors, the final "
        "sales figure, the tool's profit figures and the number of workers.",
        "mimics": "Electronic midline (May-June 2013) and end-line (Oct-Nov 2013) surveys (pp. 5566-5567; Figure 1)",
        "unit": "business x round",
        "key": ["firm_id", "round"],
        "columns": {
            "firm_id": "Study ID of the business",
            "round": ("Survey round", "midline / endline"),
            "visit_date": ("Date of the last visit", "YYYY-MM-DD"),
            "enumerator_id": "Enumerator of the independent survey firm",
            "interview_status": "Outcome of the visit",
            "operating": ("Business still operating (interviewed businesses only)", "1 = yes, 0 = no"),
            "closure_reason": "Main reason the business closed (closed businesses only)",
            "days_open_week": ("Days the business was open per week last month", "days"),
            "sales_recall": ("Anchor 1: money that came in last month, simple recall", RAND),
            "sales_best_month": ("Anchor 2 input: sales in the best month of the past six", RAND),
            "sales_worst_month": ("Anchor 2 input: sales in the worst month of the past six", RAND),
            "sales_typical_day": ("Anchor 3 input: sales on a typical day last week", "Rand per day"),
            "sales_final": ("Final sales estimate for last month after seeing the three anchors", RAND),
            "profit_recall": ("Profit last month, simple recall question (end line only)", RAND),
            "profit_first_pass": ("Tool's profit (final sales minus costs) before the respondent reviewed the summary page", RAND),
            "profit_final": ("Tool's profit after the respondent's adjustments", RAND),
            "n_fulltime": ("Full-time workers", "count"),
            "n_parttime": ("Part-time workers", "count"),
        },
    },
    "followup_cost_items.csv": {
        "description": "One row per cost component reported by an operating business in a follow-up round, as entered "
        "in the survey tool (amount per day, week or month), after the respondent's adjustments. Components with no "
        "spending are not listed.",
        "mimics": "Cost sections of the electronic survey tool: 12 categories with sub-questions (p. 5566)",
        "unit": "business x round x cost component",
        "key": ["firm_id", "round", "component"],
        "columns": {
            "firm_id": "Study ID of the business",
            "round": ("Survey round", "midline / endline"),
            "category_no": ("Cost category number in the survey tool", "1-12"),
            "category": "Cost category",
            "component": "Sub-question within the category",
            "period": ("Period the amount refers to", "day / week / month"),
            "amount": ("Amount spent per period", RAND),
        },
    },
    "midline_practices.csv": {
        "description": "One row per business operating at midline: 30 yes/no business-practice questions "
        "(15 finance, 15 marketing; five per sub-area).",
        "mimics": "Business-practice module of the midline survey (Tables 9-10)",
        "unit": "business operating at midline",
        "key": ["firm_id"],
        "columns": {"firm_id": "Study ID of the business",
                    **{c: (d, "1 = yes, 0 = no, 8 = don't know") for c, d in _PRACTICE_DESC.items()}},
    },
}


def main() -> None:
    r = ms.rng(SEED)
    for name, df in build(r).items():
        ms.save_csv(df, DATA_DIR, name, decimals=2)
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
