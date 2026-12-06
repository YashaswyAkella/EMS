"""
Synthetic raw data (OPERATIONALISATION DATASET) for:
    Grewal, D., Satornino, C. B., Davenport, T., & Guha, A. (2025), "How generative AI is shaping
    the future of marketing," Journal of the Academy of Marketing Science, 53, 702-722
    (published online 14 December 2024). https://doi.org/10.1007/s11747-024-01064-3

The paper is conceptual: it analyses no dataset. Its evidence base (paraphrased) is
    - a survey of more than 300 chief data officers run for an industry report by a co-author team (p. 703),
    - interviews from that survey plus 10 further senior executives (p. 706, fn. 2), summarised in Table 2
      (pp. 708-709), and
    - a targeted literature review (Table 3, p. 712).
It contributes a 2 x 2 selection framework for Gen AI tools, input (general vs custom) x level of human
augmentation of the output (low vs high), with trade-offs in privacy risk, speed, accuracy and cost
(Fig. 2, p. 714; pp. 714-715), five propositions P1-P5 (p. 713), and a research agenda (Table 4, p. 717).

This script builds the raw records a researcher would collect to TEST that framework:
    - a survey of chief data officers (frame like the one on p. 703)        -> data/firm_survey.csv
    - a lookup of Gen AI marketing tasks (cf. Table 1, p. 704)              -> data/task_catalogue.csv
    - an inventory of each firm's Gen AI use cases and their configuration  -> data/use_case_register.csv
      (input customisation, human augmentation, hosting, costs, 12-month follow-up status)
    - use-case owners' item-level ratings of task characteristics (P1-P5)   -> data/task_assessment_items.csv
    - an audit sample of individual Gen AI outputs (speed, cost, errors,    -> data/output_audit_log.csv
      privacy / IP / bias flags, quality ratings; Fig. 2 and pp. 715-716)
    - A/B tests of human-made vs Gen AI ad creatives (cf. p. 713)           -> data/creative_ab_tests.csv
Every number that is not taken from the paper is marked "assumed".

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

TITLE = "Grewal, Satornino, Davenport & Guha (2024), How Generative AI Is Shaping the Future of Marketing"
SEED = 20270501  # any fixed integer; keeps the data identical on every run
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants (paper facts carry a page reference; everything else is assumed)
# --------------------------------------------------------------------------- #
N_FIRMS = 320                      # p. 703: survey of "more than 300" chief data officers (320 assumed)
N_PARTIAL_DUPLICATES = 8           # assumed quirk: earlier partial submissions by the same firm
SURVEY_START, SURVEY_END = "2024-02-01", "2024-04-30"     # assumed fieldwork window
AUDIT_START, AUDIT_END = "2024-05-01", "2024-10-31"       # assumed six-month output audit window
FOLLOWUP_DATE = "2025-04-15"                              # assumed follow-up survey, ~12 months later
AUDIT_MONTHS = 6

SHARE_TRANSFORM = 0.78    # p. 703: more than three-quarters expect Gen AI to transform their business
SHARE_INVEST_MORE = 0.56  # p. 703: over half plan to invest more in Gen AI
LOCUS_SHARES = (0.50, 0.30, 0.20)  # p. 703: experimentation at individual level 50%, whole organisation ~20%
P_PROD_ORG_LEVEL = 0.08   # tuned so that ~6% of firms have a production deployment (p. 718, citing a survey)
P_UNEDITED_DISCRETION = 0.68  # p. 713: with discretion, 68% submitted the initial Gen AI output unedited

# Industries (real categories). adoption: number of use cases; the paper reports (p. 703, citing an
# industry report) that adoption is more prominent in marketing, media and consumer technology than in
# legal services, insurance or data analytics. regulated / safety_vp are assumed.
INDUSTRIES = pd.DataFrame(
    [
        # name, sampling weight, adoption tier, regulated, value-proposition safety emphasis
        ("Marketing and advertising services", 0.10, "high", 0, 0.0),
        ("Media and entertainment", 0.09, "high", 0, 0.0),
        ("Consumer technology", 0.10, "high", 0, 0.0),
        ("Retail", 0.11, "mid", 0, 0.0),
        ("Consumer packaged goods", 0.09, "mid", 0, 0.0),
        ("Telecommunications", 0.07, "mid", 0, 0.1),
        ("Banking and financial services", 0.11, "mid", 1, 0.5),
        ("Insurance", 0.07, "low", 1, 0.5),
        ("Healthcare", 0.07, "mid", 1, 0.6),
        ("Higher education", 0.06, "mid", 0, 0.8),  # p. 713: safety valued by educational institutions
        ("Legal services", 0.06, "low", 1, 0.7),
        ("Data and analytics services", 0.07, "low", 0, 0.2),
    ],
    columns=["industry", "weight", "adoption", "regulated", "safety_vp"],
)
ADOPT_LAMBDA = {"high": 5.0, "mid": 4.0, "low": 2.6}       # assumed mean number of use cases
ADOPT_NONE = {"high": 0.03, "mid": 0.07, "low": 0.18}      # assumed share of firms with no use case

REGIONS = ["North America", "Europe", "Asia-Pacific", "Latin America"]
REGION_P = [0.50, 0.28, 0.16, 0.06]                         # assumed
REGION_WAGE = {"North America": 78.0, "Europe": 64.0, "Asia-Pacific": 42.0, "Latin America": 30.0}  # assumed USD/h

# Gen AI marketing tasks. Task names paraphrase the kinds of Gen AI tasks in Table 1 (p. 704) and the
# examples in Table 2 (pp. 708-709) and on pp. 714-715. All numeric columns are assumed:
#   p_ext  share of use cases whose output reaches people outside the firm
#   manual minutes a skilled employee needs to produce one output without Gen AI
#   B, S, R, P  task means of: need for broad information, need for firm-specific information,
#               consequence of errors, privacy sensitivity (latent, roughly z-units)
#   cx      task complexity (raises draft error rates); vol  relative monthly output volume; w  popularity
TASKS = pd.DataFrame(
    [
        ("T01", "Draft advertising copy variants", "Promotion", "text", "feeling", 0.95, 90, 0.8, 0.0, 0.6, -0.6, 0.0, 1.0, 1.2),
        ("T02", "Generate images for campaigns", "Promotion", "image", "feeling", 0.90, 240, 0.9, -0.3, 0.6, -0.8, 0.2, 0.5, 0.8),
        ("T03", "Draft social media posts", "Promotion", "text", "feeling", 1.00, 45, 0.8, -0.2, 0.9, -0.7, 0.0, 1.0, 1.3),
        ("T04", "Write product descriptions", "Product", "text", "mechanical", 0.95, 30, -0.2, 0.9, 0.2, -0.5, 0.0, 2.0, 1.0),
        ("T05", "Summarise customer reviews", "Marketing research", "text", "mechanical", 0.35, 60, 0.0, -0.2, -0.6, -0.2, 0.0, 0.5, 1.0),
        ("T06", "Draft personalised e-mail offers", "Promotion", "text", "thinking", 1.00, 25, -0.1, 0.7, 0.4, 0.9, 0.2, 6.0, 0.8),
        ("T07", "Draft sales proposals and call scripts", "Sales", "text", "thinking", 0.60, 180, 0.2, 0.8, 0.5, 0.6, 0.5, 0.3, 0.8),
        ("T08", "Act as a practice counterpart in sales training", "Sales", "text", "feeling", 0.00, 60, 0.6, 0.1, -0.8, -0.3, 0.2, 0.5, 0.4),
        ("T09", "Draft first replies to customer complaints", "Customer service", "text", "feeling", 0.90, 20, -0.3, 1.0, 0.8, 1.1, 0.2, 4.0, 0.8),
        ("T10", "Summarise recurring complaint themes", "Customer service", "text", "thinking", 0.05, 120, -0.1, 0.5, -0.5, 0.6, 0.3, 0.05, 0.6),
        ("T11", "Answer customer questions with store- or account-specific facts", "Customer service", "text", "mechanical", 1.00, 3, -0.8, 1.3, -0.4, 0.1, 0.0, 12.0, 0.6),
        ("T12", "Generate synthetic survey respondents", "Marketing research", "text", "thinking", 0.00, 300, 1.0, -0.4, -0.2, -0.3, 0.5, 0.3, 0.4),
        ("T13", "Generate new product ideas", "Product", "text", "thinking", 0.00, 240, 1.2, -0.1, -0.7, 0.1, 0.3, 0.2, 0.8),
        ("T14", "Summarise qualitative interview transcripts", "Marketing research", "text", "mechanical", 0.00, 180, -0.4, 0.3, -0.4, 0.7, 0.2, 0.1, 0.6),
        ("T15", "Draft or critique marketing plans and positioning statements", "Segmentation, targeting and positioning", "text", "thinking", 0.05, 600, 1.0, 0.4, -0.2, 0.2, 0.8, 0.01, 0.6),
        ("T16", "Write or improve analytics code", "Marketing operations", "code", "mechanical", 0.00, 240, 0.3, 0.3, 0.1, 0.8, 0.6, 0.4, 1.0),
        ("T17", "Draft regulatory or investor disclosure text", "Compliance and reporting", "text", "thinking", 1.00, 900, -0.6, 1.3, 1.8, 0.9, 1.0, 0.002, 0.25),
        ("T18", "Translate and localise marketing content", "Promotion", "text", "mechanical", 0.90, 60, 0.2, 0.0, 0.3, -0.4, 0.1, 1.5, 0.6),
        ("T19", "Draft product label and packaging claims", "Product", "text", "thinking", 1.00, 120, -0.3, 0.8, 1.2, -0.2, 0.4, 0.1, 0.4),
    ],
    columns=["task_code", "task_label", "area", "modality", "ai_type", "p_ext", "manual",
             "B", "S", "R", "P", "cx", "vol", "w"],
)
# Industry-specific task popularity multipliers (assumed)
TASK_MULT = {
    ("Retail", "T11"): 3.0, ("Telecommunications", "T11"): 2.0, ("Telecommunications", "T09"): 1.5,
    ("Banking and financial services", "T09"): 1.5, ("Insurance", "T09"): 1.5,
    ("Banking and financial services", "T17"): 3.0, ("Insurance", "T17"): 3.0, ("Healthcare", "T17"): 2.0,
    ("Legal services", "T17"): 2.0, ("Marketing and advertising services", "T02"): 1.6,
    ("Media and entertainment", "T02"): 1.6, ("Consumer packaged goods", "T13"): 1.5,
    ("Consumer technology", "T13"): 1.5, ("Consumer packaged goods", "T12"): 1.5,
}

# Configuration menus. The paper describes both choices as continua (p. 705, p. 714): input runs from a
# general model, through a general model fed curated internal documents (retrieval-augmented), to a
# model trained on custom data; augmentation runs from none, through programmed restrictions, to human
# review. The four-level coding and the numeric "custom level" below are assumed.
INPUT_TYPES = ["general", "general_rag", "fine_tuned", "custom_trained"]
INPUT_SHARES = [0.50, 0.28, 0.14, 0.08]                     # assumed
CUSTOM_LEVEL = np.array([0.0, 0.4, 0.7, 1.0])               # assumed position on the general-custom axis
AUG_TYPES = ["none", "programmed_filter", "user_discretion", "mandatory_review"]
AUG_SHARES = [0.28, 0.14, 0.26, 0.32]                       # assumed
AUG_LEVEL = np.array([0.0, 0.3, 0.5, 1.0])                  # assumed position on the augmentation axis
STAGES = ["experiment", "pilot", "production"]


def _ordered_cut(latent: np.ndarray, shares) -> np.ndarray:
    """Cut a latent index into ordered categories with (approximately) the given shares."""
    qs = np.quantile(latent, np.cumsum(shares)[:-1])
    return np.searchsorted(qs, latent, side="right")


def _dates_between(start: str, end: str, n: int, r: np.random.Generator) -> pd.Series:
    days = pd.date_range(start, end, freq="D")
    return pd.Series(days[r.integers(0, len(days), n)]).dt.strftime("%Y-%m-%d")


def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    # ======================================================================= #
    # 2. Firms: survey of chief data officers (p. 703)
    # ======================================================================= #
    nF = N_FIRMS
    firm_id = np.array(ms.ids("F", nF))
    f_ind = r.choice(len(INDUSTRIES), size=nF, p=(INDUSTRIES.weight / INDUSTRIES.weight.sum()).values)
    industry = INDUSTRIES.industry.values[f_ind]
    tier = INDUSTRIES.adoption.values[f_ind]
    regulated = INDUSTRIES.regulated.values[f_ind]
    large = r.random(nF) < 0.72                                  # assumed: CDO surveys over-represent large firms
    employees = np.where(
        large,
        np.maximum(500, np.round(np.exp(r.normal(np.log(6000), 1.1, nF)))),
        np.clip(np.round(np.exp(r.normal(np.log(90), 0.9, nF))), 5, 499),
    ).astype(int)
    revenue = employees * np.exp(r.normal(np.log(0.25), 0.5, nF))  # USD millions; assumed 250k per employee
    rev_band = pd.cut(
        revenue, [0, 10, 100, 1000, 10000, np.inf],
        labels=["under 10M", "10M-100M", "100M-1B", "1B-10B", "over 10B"], right=False,
    ).astype(str)
    region = r.choice(REGIONS, size=nF, p=REGION_P)
    role = np.where(
        large,
        r.choice(["Chief Data Officer", "Chief Data and Analytics Officer", "Chief Analytics Officer"],
                 size=nF, p=[0.6, 0.25, 0.15]),
        r.choice(["Chief Executive Officer", "Chief Technology Officer", "Head of Marketing"],
                 size=nF, p=[0.45, 0.35, 0.20]),
    )
    survey_date = _dates_between(SURVEY_START, SURVEY_END, nF, r).values

    # Internal data readiness (curated, current, high-quality content; p. 711): two 7-point items
    readiness = 0.6 * large + r.normal(0, 1, nF)
    dr_items = ms.likert(readiness, 2, r, loading=[0.85, 0.8], points=7)

    # Expectations and plans (p. 703)
    enthusiasm = 0.3 * (tier == "high") - 0.3 * (tier == "low") + r.normal(0, 1, nF)
    q_transform = ms.likert(enthusiasm, 1, r, loading=0.8, points=7, shift=1.12)[:, 0]
    p_inc = ms.logistic(np.log(SHARE_INVEST_MORE / (1 - SHARE_INVEST_MORE)) + 0.6 * ms.zscore(enthusiasm))
    u = r.random(nF)
    invest_plan = np.where(
        u < p_inc, "increase",
        r.choice(["no change", "decrease", "not sure"], size=nF, p=[0.62, 0.14, 0.24]),
    )
    # Locus of experimentation (p. 703): 50% individual, ~30% department (assumed), ~20% organisation
    locus_latent = 0.5 * large + 0.4 * ms.zscore(readiness) + r.normal(0, 1, nF)
    locus_idx = _ordered_cut(locus_latent, LOCUS_SHARES)
    locus = np.array(["individual employees", "departments", "whole organisation"])[locus_idx]
    wage = np.array([REGION_WAGE[g] for g in region]) * np.exp(r.normal(0, 0.15, nF))

    # Number of Gen AI use cases per firm (adoption more prominent in some sectors, p. 703)
    lam = np.array([ADOPT_LAMBDA[t] for t in tier]) + 0.6 * (locus_idx == 2) - 0.4 * (locus_idx == 0)
    n_uc = 1 + r.poisson(np.maximum(lam - 1, 0.2))
    n_uc = np.minimum(n_uc, 10)
    n_uc[r.random(nF) < np.array([ADOPT_NONE[t] for t in tier])] = 0

    # Firm-level traits that shape configuration choices (assumed)
    firm_safety = INDUSTRIES.safety_vp.values[f_ind] + r.normal(0, 0.6, nF)   # value-proposition emphasis
    firm_re_cust = r.normal(0, 0.4, nF)
    firm_re_aug = r.normal(0, 0.4, nF)
    followed_up = r.random(nF) > 0.12                         # assumed 12% firm-level follow-up attrition

    # ======================================================================= #
    # 3. Use cases: which task, configuration choices (P1-P5), costs
    # ======================================================================= #
    uc_firm, uc_task = [], []
    for f in range(nF):
        if n_uc[f] == 0:
            continue
        w = TASKS.w.values * np.array([TASK_MULT.get((industry[f], c), 1.0) for c in TASKS.task_code])
        k = int(min(n_uc[f], len(TASKS)))
        uc_firm.append(np.full(k, f))
        uc_task.append(r.choice(len(TASKS), size=k, replace=False, p=w / w.sum()))
    uc_firm = np.concatenate(uc_firm)
    uc_task = np.concatenate(uc_task)
    nU = len(uc_firm)
    T = TASKS.iloc[uc_task].reset_index(drop=True)
    ext = (r.random(nU) < T.p_ext.values).astype(int)
    reg_u = regulated[uc_firm]

    # Latent task characteristics (the constructs in P1-P5, p. 713)
    B = T.B.values + r.normal(0, 0.7, nU)                                  # need for a wide range of information
    S = T.S.values + r.normal(0, 0.7, nU)                                  # need for firm-specific information
    R = T.R.values + 0.55 * ext - 0.3 + 0.4 * reg_u + r.normal(0, 0.6, nU)  # consequences of output errors
    P = T.P.values + 0.5 * reg_u + r.normal(0, 0.7, nU)                    # privacy sensitivity
    V = firm_safety[uc_firm] + r.normal(0, 0.4, nU)                        # value proposition tied to error-free output

    # Stage at the time of the survey depends on where the firm experiments (p. 703; p. 718)
    lf = locus_idx[uc_firm]
    us = r.random(nU)
    p_pilot = np.select([lf == 0, lf == 1], [0.15, 0.55], 0.92 - P_PROD_ORG_LEVEL)
    p_prod = np.where(lf == 2, P_PROD_ORG_LEVEL, 0.0)
    stage_idx = np.where(us < p_prod, 2, np.where(us < p_prod + p_pilot, 1, 0))

    # P1-P3: input customisation rises with need for firm-specific information, error risk and privacy
    # sensitivity, and falls with need for broad information. Firm size and data readiness proxy for
    # the capability to build custom inputs (pp. 705, 710, 711).
    cust_star = (-0.45 * B + 0.85 * S + 0.35 * R + 0.55 * P + 0.45 * large[uc_firm]
                 + 0.35 * ms.zscore(readiness)[uc_firm] + firm_re_cust[uc_firm] + r.normal(0, 0.8, nU))
    inp = _ordered_cut(cust_star, INPUT_SHARES)
    inp = np.where((inp == 3) & (~large[uc_firm] | (stage_idx == 0)), 2, inp)  # assumed feasibility limits
    # P4-P5: human augmentation rises with error risk and with a value proposition built on error-free output
    aug_star = 0.9 * R + 0.55 * V + firm_re_aug[uc_firm] + r.normal(0, 0.8, nU)
    aug = _ordered_cut(aug_star, AUG_SHARES)

    cl = CUSTOM_LEVEL[inp]
    gl = 1.0 - cl
    # Hosting (p. 716: open models run in private clouds; enterprise agreements against content leakage)
    uh = r.random(nU)
    lg = large[uc_firm].astype(float)
    p_priv = np.select(
        [inp == 0, inp == 1, inp == 2], [ms.logistic(-2.2 + 0.5 * P + 0.6 * lg),
                                         ms.logistic(-0.5 + 0.5 * P + 0.4 * lg),
                                         ms.logistic(0.2 + 0.5 * P)], 1.0)
    p_ent = ms.logistic(-0.6 + 1.6 * lg + 0.5 * P)
    host_idx = np.where(uh < p_priv, 2, np.where((inp > 0) | (r.random(nU) < p_ent), 1, 0))
    hosting = np.array(["vendor_public", "vendor_enterprise", "private_cloud"])[host_idx]

    # Costs (all assumed): setup in USD thousands, platform in USD thousands per month
    stage_setup = np.array([0.15, 1.0, 2.0])[stage_idx]
    stage_platform = np.array([0.1, 1.0, 3.0])[stage_idx]
    size_f = np.where(large[uc_firm], 1.2, 0.7)
    setup = (np.array([6.0, 150.0, 380.0, 2400.0])[inp] * stage_setup * size_f * np.exp(r.normal(0, 0.45, nU))
             + stage_setup * (18.0 * (aug == 1) + 4.0 * (aug == 3) + 25.0 * (host_idx == 2)))
    platform = (np.array([0.6, 7.0, 14.0, 60.0])[inp] * stage_platform * np.exp(r.normal(0, 0.35, nU))
                + 2.0 * stage_platform * (host_idx == 2))
    volume = np.maximum(1, np.round(np.array([80.0, 1200.0, 18000.0])[stage_idx] * T.vol.values
                                    * np.exp(r.normal(0, 0.6, nU)))).astype(int)
    months_back = r.integers(1, 14, nU)                     # assumed: use cases started 1-13 months before
    start_m = (survey_date[uc_firm].astype("datetime64[D]").astype("datetime64[M]")
               - months_back.astype("timedelta64[M]"))
    start_month = np.datetime_as_string(start_m.astype("datetime64[D]"), unit="D")

    # ======================================================================= #
    # 4. Output-level audit sample: Fig. 2 trade-offs (pp. 714-715) and limitations (pp. 715-716)
    # ======================================================================= #
    type_eff = T.ai_type.map({"mechanical": -0.3, "thinking": 0.0, "feeling": 0.3}).values  # p. 718 (assumed size)
    re_err = r.normal(0, 0.35, nU)
    # Draft (pre-augmentation) error: general inputs hallucinate firm-specific facts; narrow custom inputs
    # struggle with tasks that need broad information; custom inputs are more reliable (pp. 707, 711)
    logit_draft = (-2.3 + 1.0 * S * gl + 0.6 * B * cl + 0.45 * T.cx.values + type_eff - 0.8 * cl + re_err)
    n_aud = np.clip(np.round(volume * AUDIT_MONTHS * 0.3), 3, 30).astype(int)
    idx = np.repeat(np.arange(nU), n_aud)
    nO = len(idx)
    a_o = aug[idx]
    draft_err = r.random(nO) < ms.logistic(logit_draft[idx])
    held = (a_o == 1) & (r.random(nO) < 0.05 + 0.30 * draft_err)        # filter holds some outputs for review
    edited_disc = (a_o == 2) & (r.random(nO) < 1 - P_UNEDITED_DISCRETION)  # p. 713: edits not targeted at errors
    caught = np.select(
        [a_o == 1, a_o == 2, a_o == 3],
        [held & (r.random(nO) < 0.7), edited_disc & (r.random(nO) < 0.6), r.random(nO) < 0.85],
        False,
    ) & draft_err
    err = draft_err & ~caught
    style_edit = (a_o == 3) & (r.random(nO) < 0.30)
    edited = np.where(a_o == 0, np.nan,
                      np.where(a_o == 1, np.where(held, caught.astype(float), np.nan),
                               np.where(a_o == 2, edited_disc.astype(float),
                                        (caught | style_edit).astype(float))))
    held_col = np.where(a_o == 1, held.astype(float), np.nan)

    manual = T.manual.values[idx].astype(float)
    Rp = np.maximum(R, 0)[idx]
    mod = T.modality.values[idx]
    model_sec = (np.select([mod == "image", mod == "code"], [20.0, 12.0], 7.0)
                 * np.array([1.0, 1.5, 1.2, 1.4])[inp[idx]] * np.exp(r.normal(0, 0.35, nO)))
    # reviewers of custom-input output also check firm-specific facts against internal records (assumed)
    rev_full = 0.10 * manual * (1 + 0.15 * Rp) * (1 + 0.3 * cl[idx]) * np.exp(r.normal(0, 0.5, nO))
    rev_disc = 0.08 * manual * np.exp(r.normal(0, 0.6, nO))
    rev_held = 0.05 * manual * np.exp(r.normal(0, 0.5, nO))
    review_min = np.select([a_o == 3, (a_o == 2) & edited_disc, held], [rev_full, rev_disc, rev_held], 0.0)
    review_min = np.where(review_min > 0, np.clip(review_min, 0.2, 600), 0.0)
    queue = np.select(
        [a_o == 3, held],
        [np.exp(r.normal(np.log(60 * (1 + 0.25 * Rp) * (1 + 0.3 * cl[idx])), 0.8, nO)),
         np.exp(r.normal(np.log(240), 0.7, nO))],
        0.0,
    )
    turnaround = model_sec / 60 + queue + review_min
    compute_cost = (np.array([0.02, 0.25, 0.6, 1.8])[inp[idx]]
                    * np.select([mod == "image", mod == "code"], [6.0, 1.5], 1.0)
                    * np.exp(r.normal(0, 0.3, nO)))

    hosting_eff = np.array([0.0, -1.3, -2.2])[host_idx]
    logit_priv = -3.9 + 1.0 * P + hosting_eff - 0.6 * cl - 0.35 * (aug == 3) - 0.1 * (aug == 2)
    privacy_flag = r.random(nO) < ms.logistic(logit_priv[idx])
    is_img = (T.modality.values == "image").astype(float)
    logit_ipr = -4.8 + 1.6 * is_img + 0.9 * gl - 1.0 * (aug == 3)
    ipr_flag = r.random(nO) < ms.logistic(logit_ipr[idx])
    is_feel = (T.ai_type.values == "feeling").astype(float)
    logit_bias = -4.6 + 0.8 * gl + 0.5 * is_feel - 0.5 * (aug == 3)
    bias_flag = r.random(nO) < ms.logistic(logit_bias[idx])

    # Quality / usefulness rated by the internal requester (1-5). Fit matters (P1, P3): general inputs
    # help tasks needing broad information, custom inputs help tasks needing firm-specific information;
    # human augmentation raises effectiveness (pp. 713, 715). All weights assumed.
    q_fit = 0.35 * B * (gl - cl) + 0.35 * S * (cl - gl)
    re_q = r.normal(0, 0.3, nU)
    q_star = (0.3 + q_fit[idx] + 0.5 * (a_o == 3) + 0.2 * ((a_o == 2) & edited_disc) - 1.3 * err
              + re_q[idx] + r.normal(0, 0.8, nO))
    quality = (np.digitize(q_star, [-1.5, -0.5, 0.5, 1.4]) + 1).astype(float)
    quality[r.random(nO) < 0.12] = np.nan                                    # assumed: not every output rated

    out_dates = _dates_between(AUDIT_START, AUDIT_END, nO, r).values
    audit = pd.DataFrame({
        "output_id": ms.ids("O", nO, width=6),
        "use_case_id": np.array(ms.ids("UC", nU, width=5))[idx],
        "created_date": out_dates,
        "model_seconds": model_sec,
        "held_for_review": held_col,
        "edited_by_human": edited,
        "review_minutes": review_min,
        "turnaround_minutes": turnaround,
        "compute_cost_usd": compute_cost,
        "audit_error": err.astype(int),
        "privacy_flag": privacy_flag.astype(int),
        "ipr_flag": ipr_flag.astype(int),
        "bias_flag": bias_flag.astype(int),
        "quality_rating": quality,
    }).sort_values(["use_case_id", "created_date", "output_id"]).reset_index(drop=True)
    audit["output_id"] = ms.ids("O", nO, width=6)  # renumber in chronological order within use case
    for c in ["held_for_review", "edited_by_human", "quality_rating"]:
        audit[c] = audit[c].astype("Int64")

    # ======================================================================= #
    # 5. Twelve-month follow-up: misalignment hurts (p. 703; pp. 713-715). Net value uses expected
    #    performance of the chosen configuration (all weights assumed).
    # ======================================================================= #
    catch_rate = np.array([0.0, (0.05 + 0.30) * 0.7, (1 - P_UNEDITED_DISCRETION) * 0.6, 0.85])[aug]
    e_err = ms.logistic(logit_draft) * (1 - catch_rate)
    e_priv = ms.logistic(logit_priv)
    q_aug = 0.5 * (aug == 3) + 0.2 * (1 - P_UNEDITED_DISCRETION) * (aug == 2)
    # a better-reviewed output is worth more when the stakes are high (assumed)
    e_q = 0.3 + q_fit + q_aug * ms.logistic(R)
    wage_u = wage[uc_firm]
    e_review = np.select([aug == 3, aug == 2, aug == 1],
                         [0.10 * T.manual.values * (1 + 0.15 * np.maximum(R, 0)) * (1 + 0.3 * cl) * 1.13,
                          (1 - P_UNEDITED_DISCRETION) * 0.08 * T.manual.values * 1.2,
                          0.08 * 0.05 * T.manual.values * 1.13], 0.0)
    cost_u = ((setup * 1000 / 24 + platform * 1000) / volume
              + np.array([0.02, 0.25, 0.6, 1.8])[inp] + e_review / 60 * wage_u)
    manual_cost = T.manual.values / 60 * wage_u
    slow = np.array([0.0, 0.05, 0.05, 0.3])[aug]  # assumed penalty for slower delivery (human review queues)
    # Strategic misalignment (p. 703; pp. 713-715): distance between the chosen configuration and the one
    # the propositions imply for this task (same indices as the choice equations, without noise)
    ideal_inp = _ordered_cut(-0.45 * B + 0.85 * S + 0.35 * R + 0.55 * P, INPUT_SHARES)
    ideal_aug = _ordered_cut(0.9 * R + 0.55 * V, AUG_SHARES)
    misfit_inp = np.abs(cl - CUSTOM_LEVEL[ideal_inp])
    misfit_aug = np.abs(AUG_LEVEL[aug] - AUG_LEVEL[ideal_aug])
    # Expected performance also matters: the damage done by an error grows with its consequences (R) and
    # with how much the value proposition rests on error-free output (V), cf. P4-P5 (p. 713). Weights assumed.
    nv = (-1.6 * misfit_inp - 1.6 * misfit_aug + 0.5 * e_q - 4.0 * e_err * np.exp(0.6 * R + 0.3 * V)
          - 12.0 * e_priv * np.exp(0.4 * P) - 0.2 * np.log(cost_u / manual_cost) - slow
          + r.normal(0, 0.5, nU))
    q_lo, q_hi = np.quantile(nv, [0.28, 0.72])
    status = np.where(nv < q_lo, "discontinued",
                      np.where((nv > q_hi) | (stage_idx == 2), "in_production", "piloting"))
    status = np.where(followed_up[uc_firm], status, None)

    use_case_id = np.array(ms.ids("UC", nU, width=5))
    register = pd.DataFrame({
        "use_case_id": use_case_id,
        "firm_id": firm_id[uc_firm],
        "task_code": T.task_code.values,
        "start_month": start_month,
        "stage_at_survey": np.array(STAGES)[stage_idx],
        "output_audience": np.where(ext == 1, "external", "internal"),
        "input_type": np.array(INPUT_TYPES)[inp],
        "augmentation": np.array(AUG_TYPES)[aug],
        "hosting": hosting,
        "setup_cost_kusd": setup,
        "platform_cost_kusd_month": platform,
        "outputs_per_month": volume,
        "followup_status": status,
    })

    # ======================================================================= #
    # 6. Item-level task assessments by use-case owners (constructs of P1-P5)
    # ======================================================================= #
    items = {}
    specs = [("BRD", B, []), ("FSI", S, [2]), ("ERR", R, [1]), ("PRV", P, []), ("VPL", V, [2])]
    for code, lat, rev in specs:
        mat = ms.likert(lat, 3, r, loading=[0.85, 0.8, 0.75], points=7, reverse=rev)
        for j in range(3):
            items[f"{code}{j + 1}"] = mat[:, j]
    assess = pd.DataFrame(items)
    for c in assess.columns:  # assumed quirk: "don't know" coded 99 (privacy items more often)
        rate = 0.04 if c.startswith("PRV") else 0.015
        assess.loc[r.random(nU) < rate, c] = 99
    area_role = {
        "Promotion": "Marketing manager", "Product": "Product manager", "Marketing research": "Insights manager",
        "Sales": "Sales manager", "Customer service": "Customer service manager",
        "Segmentation, targeting and positioning": "Marketing director", "Marketing operations": "Analytics lead",
        "Compliance and reporting": "Compliance lead",
    }
    comp = pd.to_datetime(pd.Series(survey_date[uc_firm])) + pd.to_timedelta(r.integers(0, 21, nU), unit="D")
    assess.insert(0, "use_case_id", use_case_id)
    assess.insert(1, "respondent_role", T.area.map(area_role).values)
    assess.insert(2, "completed_date", comp.dt.strftime("%Y-%m-%d").values)
    assess = assess.loc[r.random(nU) > 0.07].reset_index(drop=True)          # assumed 7% owner non-response

    # ======================================================================= #
    # 7. Firm survey file (with duplicate partial submissions as a quirk)
    # ======================================================================= #
    firms = pd.DataFrame({
        "firm_id": firm_id,
        "survey_date": survey_date,
        "response_status": "complete",
        "respondent_role": role,
        "industry": industry,
        "hq_region": region,
        "employees": employees,
        "revenue_band_usd": rev_band,
        "data_ready_1": dr_items[:, 0],
        "data_ready_2": dr_items[:, 1],
        "genai_transformative": q_transform,
        "genai_invest_plan": invest_plan,
        "experimentation_locus": locus,
        "reviewer_cost_usd_hour": wage,
    })
    dup = firms.iloc[np.sort(r.choice(nF, N_PARTIAL_DUPLICATES, replace=False))].copy()
    dup["response_status"] = "partial"
    earlier = pd.to_datetime(dup.survey_date) - pd.to_timedelta(r.integers(3, 20, len(dup)), unit="D")
    dup["survey_date"] = earlier.clip(lower=pd.Timestamp(SURVEY_START)).dt.strftime("%Y-%m-%d").values
    # a partial response stops early: later questions are blank, an early one is sometimes answered
    keep_transform = r.random(len(dup)) < 0.5
    dup["genai_transformative"] = np.where(keep_transform, dup["genai_transformative"].values, np.nan)
    for c in ["data_ready_1", "data_ready_2", "genai_invest_plan", "experimentation_locus", "reviewer_cost_usd_hour"]:
        dup[c] = np.nan
    firms = pd.concat([firms, dup], ignore_index=True)
    firms = firms.iloc[r.permutation(len(firms))].reset_index(drop=True)
    firms.insert(0, "response_id", ms.ids("R", len(firms)))
    firms.loc[r.random(len(firms)) < 0.03, "employees"] = np.nan              # assumed: size not reported
    for c in ["employees", "data_ready_1", "data_ready_2", "genai_transformative"]:
        firms[c] = firms[c].astype("Int64")

    # ======================================================================= #
    # 8. A/B tests of ad creatives: human-made vs Gen AI (p. 713; ratios assumed, direction only)
    # ======================================================================= #
    content_tasks = {"T01", "T02", "T03", "T06", "T18"}
    has_content = pd.Series(T.task_code.isin(content_tasks).values).groupby(uc_firm).any()
    elig = has_content.index.values[has_content.values]
    runs = elig[r.random(len(elig)) < 0.45]
    n_tests = 1 + r.poisson(0.5, len(runs))
    t_firm = np.repeat(runs, n_tests)
    nT = len(t_firm)
    channel = r.choice(["paid_search", "paid_social", "display", "email"], size=nT, p=[0.3, 0.35, 0.15, 0.2])
    base_ctr = pd.Series(channel).map({"paid_search": 0.035, "paid_social": 0.012, "display": 0.004,
                                       "email": 0.025}).values * np.exp(r.normal(0, 0.3, nT))
    base_lead = 0.05 * np.exp(r.normal(0, 0.3, nT))
    cpm = pd.Series(channel).map({"paid_search": 30.0, "paid_social": 9.0, "display": 3.0, "email": 1.0}).values
    t_start = pd.to_datetime(_dates_between(AUDIT_START, "2024-09-30", nT, r))
    t_end = t_start + pd.to_timedelta(r.integers(14, 29, nT), unit="D")
    base_imp = np.exp(r.normal(np.log(60000), 0.8, nT))
    arms = ["human_created", "genai_unedited", "genai_human_edited"]
    ctr_mult = np.array([1.0, 1.45, 1.35])      # assumed: Gen AI creatives draw more clicks (p. 713)
    lead_mult = np.array([1.0, 0.40, 0.75])     # assumed: human-made creatives convert clicks into more leads
    hours_med = np.array([14.0, 0.6, 3.5])      # assumed staff hours per arm
    rows = []
    for a in range(3):
        imp = np.round(base_imp * r.uniform(0.95, 1.05, nT)).astype(np.int64)
        clicks = r.binomial(imp, np.clip(base_ctr * ctr_mult[a], 0, 1))
        leads = r.binomial(clicks, np.clip(base_lead * lead_mult[a], 0, 1))
        rows.append(pd.DataFrame({
            "test_id": ms.ids("AB", nT, width=4),
            "firm_id": firm_id[t_firm],
            "channel": channel,
            "start_date": t_start.dt.strftime("%Y-%m-%d").values,
            "end_date": t_end.dt.strftime("%Y-%m-%d").values,
            "arm": arms[a],
            "n_creatives": r.integers(2, 7, nT),
            "creative_hours": np.round(hours_med[a] * np.exp(r.normal(0, 0.4, nT)), 1),
            "impressions": imp,
            "clicks": clicks,
            "leads": leads,
            "media_cost_usd": imp * cpm / 1000 * np.exp(r.normal(0, 0.1, nT)),
        }))
    ab = pd.concat(rows, ignore_index=True).sort_values(["test_id", "arm"]).reset_index(drop=True)

    catalogue = pd.DataFrame({
        "task_code": TASKS.task_code,
        "task_label": TASKS.task_label,
        "marketing_area": TASKS.area,
        "output_modality": TASKS.modality,
        "ai_task_type": TASKS.ai_type,
        "manual_minutes_benchmark": TASKS.manual,
    })

    return {
        "firm_survey.csv": firms,
        "task_catalogue.csv": catalogue,
        "use_case_register.csv": register,
        "task_assessment_items.csv": assess,
        "output_audit_log.csv": audit,
        "creative_ab_tests.csv": ab,
    }


# --------------------------------------------------------------------------- #
# 9. Codebook (every column documented)
# --------------------------------------------------------------------------- #
_LIK = "1 = strongly disagree ... 7 = strongly agree; 99 = don't know"
CODEBOOK = {
    "firm_survey.csv": {
        "description": "One row per survey submission by a senior data/analytics executive about the firm's Gen AI "
                       "adoption. A few firms submitted twice (an earlier partial and a later complete response).",
        "mimics": "Executive survey of chief data officers on Gen AI adoption (the type of survey described on p. 703)",
        "unit": "survey response (firm)",
        "key": ["response_id"],
        "columns": {
            "response_id": "Synthetic survey response identifier",
            "firm_id": "Synthetic firm identifier (links to use_case_register.csv and creative_ab_tests.csv)",
            "survey_date": ("Date the response was submitted", "YYYY-MM-DD"),
            "response_status": ("Whether the questionnaire was completed", "complete / partial"),
            "respondent_role": "Job title of the respondent",
            "industry": "Industry of the firm (real category, synthetic firm)",
            "hq_region": "Region of the firm's headquarters",
            "employees": ("Number of employees (missing when not reported)", "count"),
            "revenue_band_usd": ("Annual revenue band", "USD bands"),
            "data_ready_1": ("Internal content is well curated and of high quality (item written for this dataset)", "1-7"),
            "data_ready_2": ("Internal content is kept current and easy to retrieve (item written for this dataset)", "1-7"),
            "genai_transformative": ("Agreement that Gen AI will transform the firm's business environment", "1-7"),
            "genai_invest_plan": ("Planned change in Gen AI investment over the next 12 months",
                                  "increase / no change / decrease / not sure"),
            "experimentation_locus": ("Where Gen AI experimentation mainly happens",
                                      "individual employees / departments / whole organisation"),
            "reviewer_cost_usd_hour": ("Fully loaded cost of one employee hour spent reviewing Gen AI output", "USD per hour"),
        },
    },
    "task_catalogue.csv": {
        "description": "Lookup table of Gen AI marketing tasks used in the register (task wording paraphrased, "
                       "inspired by Table 1 and the examples in the text).",
        "mimics": "Internal task taxonomy kept by an AI governance office",
        "unit": "task",
        "key": ["task_code"],
        "columns": {
            "task_code": "Task code (links to use_case_register.csv)",
            "task_label": "Short description of the task",
            "marketing_area": "Marketing function the task belongs to",
            "output_modality": ("Type of output produced", "text / image / code"),
            "ai_task_type": ("Assumed classification into mechanical / thinking / feeling tasks", "mechanical / thinking / feeling"),
            "manual_minutes_benchmark": ("Time a skilled employee needs to produce one output without Gen AI", "minutes"),
        },
    },
    "use_case_register.csv": {
        "description": "One row per Gen AI use case a firm was running at the time of the survey: the task, how the "
                       "tool was configured (input and human augmentation), hosting, costs, volumes and the status "
                       "reported in a follow-up survey about 12 months later.",
        "mimics": "AI use-case inventory maintained by the CDO office, merged with a follow-up survey",
        "unit": "Gen AI use case",
        "key": ["use_case_id"],
        "columns": {
            "use_case_id": "Synthetic use-case identifier",
            "firm_id": "Synthetic firm identifier (links to firm_survey.csv)",
            "task_code": "Task code (links to task_catalogue.csv)",
            "start_month": ("First month the use case ran", "YYYY-MM-DD (first day of month)"),
            "stage_at_survey": ("Deployment stage at the time of the survey", "experiment / pilot / production"),
            "output_audience": ("Who receives the delivered output", "internal / external"),
            "input_type": ("What the model draws on: a general model; a general model fed curated internal documents "
                           "at query time; a general model further trained on firm content; a model trained mainly on "
                           "custom data", "general / general_rag / fine_tuned / custom_trained"),
            "augmentation": ("What happens between the model and the end user: nothing; programmed filters that hold "
                             "flagged output for later human review; the end user decides whether to review/edit; a "
                             "human must review every output before release",
                             "none / programmed_filter / user_discretion / mandatory_review"),
            "hosting": ("Where the model runs", "vendor_public / vendor_enterprise (contract bars reuse of inputs) / private_cloud"),
            "setup_cost_kusd": ("One-off cost to build and integrate the use case", "USD thousands"),
            "platform_cost_kusd_month": ("Recurring licence, hosting and maintenance cost", "USD thousands per month"),
            "outputs_per_month": ("Average number of outputs delivered per month (owner's report)", "count"),
            "followup_status": ("Status reported about 12 months after the survey; missing if the firm did not answer "
                                "the follow-up", "discontinued / piloting / in_production"),
        },
    },
    "task_assessment_items.csv": {
        "description": "One row per use case: the use-case owner's ratings of the task on 15 seven-point items "
                       "(items written for this dataset; the paper has no survey instrument). Some use cases "
                       "have no row (owner did not respond).",
        "mimics": "Key-informant survey of use-case owners, item-level export",
        "unit": "Gen AI use case (owner's assessment)",
        "key": ["use_case_id"],
        "columns": {
            "use_case_id": "Synthetic use-case identifier (links to use_case_register.csv)",
            "respondent_role": "Role of the use-case owner who answered",
            "completed_date": ("Date the assessment was completed", "YYYY-MM-DD"),
            "BRD1": ("Doing this task well requires knowledge from many different domains", _LIK),
            "BRD2": ("Good output for this task draws on a broad range of general information", _LIK),
            "BRD3": ("The task benefits from ideas and examples beyond our own industry", _LIK),
            "FSI1": ("The output must reflect facts that only our firm holds (products, prices, customers)", _LIK),
            "FSI2": ("The task cannot be done well without proprietary data", _LIK),
            "FSI3": ("REVERSE-WORDED: publicly available information is enough to do this task well", _LIK),
            "ERR1": ("A mistake in this output could seriously harm customers or the brand", _LIK),
            "ERR2": ("REVERSE-WORDED: an error in this output would go largely unnoticed and cause little harm", _LIK),
            "ERR3": ("Errors in this output could create legal or financial exposure", _LIK),
            "PRV1": ("Producing this output requires entering confidential or personal data", _LIK),
            "PRV2": ("Leakage of the inputs or outputs of this task would be very damaging", _LIK),
            "PRV3": ("Customers would object if their data were used for this task by an outside provider", _LIK),
            "VPL1": ("Customers choose us because what we deliver is reliable and error-free", _LIK),
            "VPL2": ("Protecting users from inappropriate content is part of what we promise", _LIK),
            "VPL3": ("REVERSE-WORDED: our customers care more about speed and price than about flawless output", _LIK),
        },
    },
    "output_audit_log.csv": {
        "description": "One row per Gen AI output sampled for audit (up to 30 per use case, May-October 2024): "
                       "timing, human involvement, cost, independent audit findings and the requester's rating.",
        "mimics": "Gen AI governance audit sample joined to platform logs",
        "unit": "Gen AI output",
        "key": ["output_id"],
        "columns": {
            "output_id": "Synthetic output identifier",
            "use_case_id": "Synthetic use-case identifier (links to use_case_register.csv)",
            "created_date": ("Date the output was requested", "YYYY-MM-DD"),
            "model_seconds": ("Model generation time (including retrieval)", "seconds"),
            "held_for_review": ("Programmed filter held the output for later human review (missing unless "
                                "augmentation = programmed_filter)", "0/1"),
            "edited_by_human": ("A human changed the draft before release (missing when no human saw it before release)", "0/1"),
            "review_minutes": ("Human time spent reviewing or editing this output (0 if none)", "minutes"),
            "turnaround_minutes": ("Time from request to delivery to the end user", "minutes"),
            "compute_cost_usd": ("Variable model cost charged for this output (tokens, GPU time)", "USD"),
            "audit_error": ("Audit found a factual error or fabricated content in the delivered output", "0/1"),
            "privacy_flag": ("Audit found confidential or personal data exposed (in prompts sent out or in the output)", "0/1"),
            "ipr_flag": ("Audit found possible infringement of someone else's intellectual property", "0/1"),
            "bias_flag": ("Audit found biased or stereotyping content", "0/1"),
            "quality_rating": ("Requester's rating of the usefulness of the delivered output (missing if not rated)",
                               "1 = useless ... 5 = excellent"),
        },
    },
    "creative_ab_tests.csv": {
        "description": "One row per arm of a randomised test in which a firm ran human-made and Gen AI ad creatives "
                       "side by side (traffic split at random across the three arms).",
        "mimics": "Advertising platform experiment report",
        "unit": "test arm",
        "key": ["test_id", "arm"],
        "columns": {
            "test_id": "Synthetic test identifier",
            "firm_id": "Synthetic firm identifier (links to firm_survey.csv)",
            "channel": ("Advertising channel", "paid_search / paid_social / display / email"),
            "start_date": ("First day of the test", "YYYY-MM-DD"),
            "end_date": ("Last day of the test", "YYYY-MM-DD"),
            "arm": ("Who made the creatives", "human_created / genai_unedited / genai_human_edited"),
            "n_creatives": ("Number of creative variants in the arm", "count"),
            "creative_hours": ("Staff hours spent producing the arm's creatives", "hours"),
            "impressions": ("Ad impressions (e-mails delivered for the email channel)", "count"),
            "clicks": ("Clicks", "count"),
            "leads": ("Leads (sign-ups or enquiries) attributed to the arm", "count"),
            "media_cost_usd": ("Media cost of the impressions", "USD"),
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    decimals = {
        "firm_survey.csv": {"reviewer_cost_usd_hour": 2},
        "task_catalogue.csv": None,
        "use_case_register.csv": {"setup_cost_kusd": 1, "platform_cost_kusd_month": 2},
        "task_assessment_items.csv": None,
        "output_audit_log.csv": {"model_seconds": 1, "review_minutes": 1, "turnaround_minutes": 2,
                                 "compute_cost_usd": 3},
        "creative_ab_tests.csv": {"media_cost_usd": 2},
    }
    for name, df in build(r).items():
        ms.save_csv(df, DATA_DIR, name, decimals=decimals[name])
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
