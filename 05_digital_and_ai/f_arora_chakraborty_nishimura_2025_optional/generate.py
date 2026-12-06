"""
Synthetic raw data for:
    Arora, Chakraborty & Nishimura (2025), "AI-Human Hybrids for Marketing Research: Leveraging
    Large Language Models (LLMs) as Collaborators," Journal of Marketing, 89(2), 43-70.

What the paper describes (paraphrased; printed page numbers of the journal):
  Study 1, qualitative research on Friendsgiving (pp. 49-56)
    - day 1 of an online in-depth interview study run in 2019 with 23 respondents, replicated in four
      LLM-human hybrid conditions in which the LLM takes over the respondents, sample selection and/or
      moderation (Table 5, p. 50; pp. 50-51)
          -> data/s1_discussion_guide.csv, data/s1_interview_participants.csv,
             data/s1_interview_turns.csv, data/s1_interview_sentences.csv
    - an evaluation survey on Prolific: 250 raters, four question-answer pairs each (two human,
      two LLM), rated on four 5-point dimensions (pp. 52-53, Tables 9-10)
          -> data/s1_prolific_raters.csv, data/s1_prolific_ratings.csv
    - thematic analysis of five questions by ten human analysts and by the LLM (highlighted
      sentences, themes, summaries), judged by five experts (pp. 54-56, Figure 3, Tables 11-13)
          -> highlight flags in data/s1_interview_sentences.csv,
             data/s1_analysis_themes.csv, data/s1_judge_summaries.csv
  Study 2, quantitative concept test of a refrigerated dog food (pp. 57-65)
    - the company's 2019 online survey, 605 completes (pp. 57-58, Table 15)  -> data/s2_human_survey.csv
    - one synthetic persona per respondent profile (Table 14, p. 58)         -> data/s2_personas.csv
    - every call to the LLM: zero-shot (LLM1), few-shot with the persona's earlier answers (LLM2),
      few-shot plus retrieval-augmented generation (LLM3) (Figure 1, p. 47; pp. 58-65)
          -> data/s2_llm_calls.csv
    - the RAG knowledge base built from transcripts of 16 respondents of an earlier qualitative
      study (p. 64)                                                          -> data/s2_rag_chunks.csv
    - value labels of the questionnaire and of the LLM prompt (pp. 47, 58)   -> data/s2_answer_codes.csv

No text from the paper is reproduced. Interview transcripts are delivered as sentence-level text
statistics, content codes and stand-in embeddings (an assumed simplification; the authors worked
with the transcripts themselves). Everything not stated in the paper is marked "assumed" below.

Calibration devices (so that one seed reproduces the paper's figures rather than a noisy draw of them):
in the focal Study 2 cell (sliceable roll x human grade) answer categories are allocated exactly to
the shares read off Figures 5-9 and assigned by the rank of a Gaussian-copula latent; in the Prolific
ratings the random effects and noise are drawn and then made uncorrelated with the Table 10
regressors in this sample. Sampling variability is therefore smaller than in real data.

Run from anywhere:
    python generate.py
It writes data/*.csv, data/codebook.csv and DATA_DICTIONARY.md next to this file.
"""
from __future__ import annotations

import math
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

TITLE = "Arora, Chakraborty & Nishimura (2025), AI-Human Hybrids for Marketing Research"
SEED = 20270506  # any fixed integer; keeps the data identical on every run
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants taken from the paper (page = printed journal page)
# --------------------------------------------------------------------------- #
# ---- Study 1 --------------------------------------------------------------
N_HUMAN_INTERVIEWEES = 23          # p. 54: analysts read the answers of 23 respondents
N_HOSTS = 12                       # assumed split of the 23 into hosts / attendees (roles: p. 50)
N_LLM_PERSONAS = 10                # p. 51: the LLM proposed 10 unique personas (hybrid 2)
N_GUIDE_QS = 15                    # assumed length of the day-1 guide (Table 9 numbers reach 14)
HOST_ONLY = [6, 7, 8, 9]           # Table 9, p. 53: Q6 is a host question (7-9 assumed)
ATTENDEE_ONLY = [10, 11, 12]       # Table 9: Q10 is an attendee question (11-12 assumed)
ANALYSIS_QS = [3, 13, 14, 6, 10]   # Table 9; assumed to be "Questions 1-5" of Tables 12-13, in this order
PROBE_THRESHOLD = 80               # p. 51: the LLM moderator probes when the average score is below 80
MAX_LLM_PROBES = 2                 # assumed cap on follow-up probes per guide question
P_HUMAN_PROBE = 0.30               # assumed share of answers a human moderator probes
N_RATERS = 250                     # p. 52: Prolific participants
N_FAILED_ATTENTION = 2             # footnote 3, p. 53: two raters failed the attention check
# p. 55: humans highlight 35 sentences per task on average, the LLM 19 (spread across the ten tasks assumed)
HIGHLIGHTS_HUMAN = [29, 31, 33, 34, 35, 35, 36, 37, 39, 41]   # mean 35
HIGHLIGHTS_LLM = [15, 16, 17, 18, 19, 19, 20, 21, 22, 23]     # mean 19
INTERVIEW_DATE = "2019-11-21"      # Table 6, p. 51: date given in the interview context

# Table 12, p. 56: themes in the all-human baseline (HH) and, for each LLM-based bin, the number of
# baseline themes recovered and of new themes. With whole numbers of themes the printed recovery
# and new-theme percentages of Questions 4 and 5 cannot both hold; we assume the two recovery rows
# are transposed (this keeps every column mean of Table 12: 96/86/77% and 23/14/14%).
TABLE12 = {
    1: (4, {"HL": (4, 1), "LH": (4, 1), "LL": (3, 1)}),
    2: (4, {"HL": (4, 1), "LH": (3, 0), "LL": (4, 0)}),
    3: (4, {"HL": (4, 0), "LH": (4, 1), "LL": (3, 1)}),
    4: (5, {"HL": (4, 2), "LH": (4, 1), "LL": (3, 1)}),
    5: (4, {"HL": (4, 1), "LH": (3, 0), "LL": (3, 0)}),
}
# Table 13, p. 56: bin each judge preferred and the "Response #" position it had
JUDGE_BEST = {1: ("LH", 3), 2: ("HL", 2), 3: ("HL", 2), 4: ("HL", 2), 5: ("LH", 4)}
JUDGE_REASONS = {  # paraphrased reason categories (Table 13 comments)
    1: "thoroughness;concrete_new_rituals;pros_and_cons_split",
    2: "concrete_examples",
    3: "broader_context;concise_format",
    4: "conversational_tone;detail_storytelling_balance",
    5: "thoroughness;functional_and_emotional_lens",
}
# Table 10, p. 53 targets for the rating model (latent scale; tuned so that a linear mixed model on the
# rounded 1-5 ratings returns roughly the printed intercepts and LLM effects).
RATING_DIMS = ["clarity", "relevance", "depth", "insightfulness"]
RATING_B0 = np.array([3.83, 3.37, 2.96, 2.88])      # baseline rater, human answer, length 0
RATING_LLM = np.array([0.175, -0.14, 0.73, 0.555])  # Table 10: .137, -.085, .680***, .498*** (latent; rounding
                                                     # at the top of the scale attenuates the estimates a little)
RATING_LEN = np.array([0.0, 0.0007, 0.001, 0.002])   # per word of answer; Table 10 prints -.0001/.0007/.001/.007,
                                                     # .002 for insightfulness is assumed (see README section 5)

# ---- Study 2 --------------------------------------------------------------
N_COMPLETES, N_RESEALABLE, N_SLICEABLE = 605, 304, 301   # pp. 58-59
N_RAG_TRANSCRIPTS = 16                                   # p. 64
SCREENOUTS = {"screenout_no_dog": 24, "screenout_shopper": 41, "screenout_interest": 96, "partial": 28}  # assumed
TABLE15 = {  # p. 59, percentages of the 605 respondents
    "gender": (["female", "male"], [49.6, 50.4]),
    "age": (["18-34", "35-54", "55-64", "65+"], [28.1, 45.1, 18.2, 8.6]),
    "income": (["<25k", "25-49.9k", "50-99.9k", "100k+"], [7.6, 19.3, 46.4, 26.6]),
    "urbanicity": (["rural", "urban", "suburban"], [24.6, 38.8, 36.5]),
    "education": (["<12 years", "high school", "some college", "college"], [0.7, 14.9, 27.9, 56.5]),
    "ethnicity": (["white", "black", "asian", "other"], [84.5, 3.8, 8.2, 3.6]),
}
ATT = [f"att{k}" for k in range(1, 8)]
CE = ["pl", "like", "uniq"]
ITEMS = CE + ATT + ["freq"]
# Sliceable roll x human grade cell. Everything below is on a "favourability" scale where a higher
# number is more favourable (attitudes: 5 = strongly agree, as plotted in Figures 6-7 and 9). The raw
# files store the questionnaire codes instead (1 = most favourable; see README section 4).
HUM_CE_MEAN = {"pl": 6 - 1.66, "like": 6 - 1.43, "uniq": 6 - 2.12}   # Figure 5, p. 59 (raw-code means 1.66/1.43/2.12)
HUM_CE_SD = {"pl": 0.71, "like": 0.67, "uniq": 0.99}   # read off the Figure 5 error bars (+-1 SE) x sqrt(301); approximate
HUM_ATT_MEAN = [4.25, 3.95, 4.41, 4.44, 4.32, 4.18, 4.45]          # Figure 6, p. 60
HUM_ATT_SD = [0.87, 1.04, 0.79, 0.72, 0.83, 0.79, 0.74]            # Figure 6 error bars x sqrt(301) (att4/att7: Figure 7)
HUM_ATT_COUNTS = {"att4": [3, 1, 21, 112, 163], "att7": [3, 2, 21, 107, 167]}   # Figure 7, p. 61 (read off the bars)
HUM_FREQ_COUNTS = [52, 116, 89, 32, 5, 2, 0, 0, 3]                 # Figure 8, p. 62 (questionnaire order, read off)
LLM1_CE = {"pl": (6 - 1.58, 0.55), "like": (6 - 1.40, 0.50), "uniq": (6 - 2.48, 0.60)}   # Figure 5 means and error bars
LLM1_ATT_MEAN = [3.72, 3.97, 4.02, 4.03, 3.99, 3.90, 4.45]         # Figure 6
LLM1_ATT_SD = [0.48, 0.27, 0.17, 0.17, 0.17, 0.31, 0.50]           # Figure 6 error bars (att4/att7: Figure 7)
LLM1_ATT_COUNTS = {"att4": [0, 0, 0, 291, 9], "att7": [0, 0, 0, 165, 135]}   # Figure 7
LLM1_FREQ_COUNTS = [95, 74, 95, 35, 2, 0, 0, 0, 0]                 # Figure 8
LLM2_ATT_MEAN = [4.08, 4.17, 4.14, 4.20, 4.15, 4.10, 4.30]         # Figure 9A, p. 63 (items 1-3); 4-7 assumed
LLM3_ATT_MEAN = [4.20, 4.28, 4.13, 4.25, 4.20, 4.12, 4.35]         # Figure 9A (items 1-3); 4-7 assumed
LLM2_ATT_SD = [0.33, 0.50, 0.36, 0.59, 0.70, 0.66, 0.61]           # items 1-3: Figure 9A error bars; 4-7 assumed so
                                                                    # that the 7-item mean |SD gap| is ~.29 (Table 16)
LLM3_ATT_SD = [0.44, 0.50, 0.41, 0.57, 0.68, 0.64, 0.59]           # items 1-3: Figure 9A; 4-7 assumed (gap ~.28, Table 16)

# Figure 10, p. 64: correlations among the seven attitude items (lower triangle, rows 2-7)
_FIG10 = {
    "human": [[.67], [.62, .52], [.68, .49, .63], [.65, .53, .56, .69], [.66, .57, .56, .65, .69],
              [.66, .50, .62, .73, .66, .59]],
    "LLM2": [[.39], [.56, .63], [.51, .65, .69], [.56, .60, .79, .83], [.48, .63, .73, .89, .82],
             [.49, .60, .67, .79, .73, .78]],
    "LLM3": [[.47], [.33, .43], [.60, .67, .38], [.65, .67, .43, .83], [.58, .61, .45, .78, .77],
             [.46, .53, .32, .62, .58, .55]],
}
LLM3_TOWARD_HUMAN = 0.50   # assumed: LLM3 targets move halfway from Figure 10 toward the human matrix, so that
                           # LLM3 recovers the human correlations best, as the text and Table 16 state (p. 65)
KAPPA_VERSIONS = 0.75      # assumed: within-person correlation of answers to the fresh and human-grade versions
W_DEMO_HUMAN, W_DEMO_LLM1, W_DEMO_LLM23 = 0.15, 0.60, 0.20   # assumed weight of demographics in answers (zero-shot
                                                             # LLM1 answers vary across personas mainly via the persona)
CELL_SHIFT = {("sliceable_roll", "human_grade"): 0.0, ("sliceable_roll", "fresh"): -0.12,
              ("resealable_bag", "human_grade"): -0.04, ("resealable_bag", "fresh"): -0.16}  # assumed
P_INVALID_REPLY = 0.035    # assumed share of LLM replies that fail the validation check (Figure 1, p. 47)

# Prompt order of the nine purchase-frequency options (Table 14, p. 58) expressed as questionnaire codes
# (questionnaire order: 1 = multiple times per week ... 9 = less than once a year).
FREQ_PROMPT_ORDER = [7, 9, 5, 8, 1, 6, 3, 4, 2]   # prompt option k -> questionnaire code
FREQ_LABELS = ["multiple times per week", "once a week", "2-3 times per month", "once a month",
               "once every 2-3 months", "once every 4-6 months", "once every 6-11 months",
               "once a year", "less than once a year"]

# --------------------------------------------------------------------------- #
# 2. Numerical helpers (numpy only)
# --------------------------------------------------------------------------- #


def _erfc(x):
    """Complementary error function (Chebyshev fit from Numerical Recipes, rel. error < 1.2e-7)."""
    x = np.asarray(x, float)
    z = np.abs(x)
    t = 1.0 / (1.0 + 0.5 * z)
    poly = -z * z - 1.26551223 + t * (1.00002368 + t * (0.37409196 + t * (0.09678418 + t * (
        -0.18628806 + t * (0.27886807 + t * (-1.13520398 + t * (1.48851587 + t * (
            -0.82215223 + t * 0.17087277))))))))
    ans = t * np.exp(poly)
    return np.where(x >= 0, ans, 2.0 - ans)


def _ncdf(x):
    return 0.5 * _erfc(-np.asarray(x, float) / math.sqrt(2.0))


_A = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02, 1.383577518672690e02,
      -3.066479806614716e01, 2.506628277459239e00]
_B = [-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02, 6.680131188771972e01,
      -1.328068155288572e01]
_C = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00, -2.549732539343734e00,
      4.374664141464968e00, 2.938163982698783e00]
_D = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00, 3.754408661907416e00]


def _nppf(p):
    """Inverse standard-normal CDF (Acklam's rational approximation, rel. error ~1e-9)."""
    p = np.clip(np.asarray(p, float), 1e-12, 1 - 1e-12)
    q = np.minimum(p, 1 - p)
    t = np.sqrt(-2.0 * np.log(q))
    tail = (((((_C[0] * t + _C[1]) * t + _C[2]) * t + _C[3]) * t + _C[4]) * t + _C[5]) / \
           ((((_D[0] * t + _D[1]) * t + _D[2]) * t + _D[3]) * t + 1.0)
    rr = q - 0.5
    s = rr * rr
    central = (((((_A[0] * s + _A[1]) * s + _A[2]) * s + _A[3]) * s + _A[4]) * s + _A[5]) * rr / \
              (((((_B[0] * s + _B[1]) * s + _B[2]) * s + _B[3]) * s + _B[4]) * s + 1.0)
    x = np.where(q < 0.02425, tail, central)
    return np.where(p < 0.5, x, -x)


def _alloc(n: int, shares) -> np.ndarray:
    """Largest-remainder allocation of n units to categories with the given shares."""
    w = np.asarray(shares, float)
    raw = n * w / w.sum()
    base = np.floor(raw).astype(int)
    order = np.argsort(-(raw - base), kind="stable")
    base[order[: n - base.sum()]] += 1
    return base


def _assign(n: int, labels, shares, r: np.random.Generator) -> np.ndarray:
    """Exactly-allocated categorical labels in random order."""
    return r.permutation(np.repeat(np.asarray(labels, dtype=object), _alloc(n, shares)))


def _probs_rounded_normal(mean: float, sd: float, k: int = 5) -> np.ndarray:
    """Probabilities on 1..k of a rounded normal whose mean and sd match the targets (grid search)."""
    mus = np.linspace(-1.0, k + 3.0, 401)
    sds = np.linspace(0.05, 3.0, 296)
    m, s = np.meshgrid(mus, sds, indexing="ij")
    cuts = np.arange(1.5, k, 1.0)
    cdf = _ncdf((cuts - m[..., None]) / s[..., None])
    cdf = np.concatenate([np.zeros(m.shape + (1,)), cdf, np.ones(m.shape + (1,))], axis=-1)
    p = np.diff(cdf, axis=-1)
    v = np.arange(1, k + 1)
    mu_x = (p * v).sum(-1)
    sd_x = np.sqrt((p * (v - mu_x[..., None]) ** 2).sum(-1))
    loss = (mu_x - mean) ** 2 + (sd_x - sd) ** 2
    i, j = np.unravel_index(np.argmin(loss), loss.shape)
    return p[i, j]


def _probs_concentrated(mean: float, sd: float, k: int = 5) -> np.ndarray:
    """Probabilities on 1..k with mass on at most three adjacent values (LLM-style answers)."""
    c = int(round(mean))
    d = mean - c
    s2 = sd ** 2 + d ** 2
    up, dn = max((s2 + d) / 2, 0.0), max((s2 - d) / 2, 0.0)
    p = np.zeros(k)
    p[c - 1] = max(1.0 - up - dn, 0.0)
    if c < k:
        p[c] = up
    if c > 1:
        p[c - 2] = dn
    return p / p.sum()


def _counts_to_probs(counts) -> np.ndarray:
    c = np.asarray(counts, float)
    return c / c.sum()


def _cuts(p) -> np.ndarray:
    """Cut points on a N(0,1) latent scale for categories 1..k with probabilities p."""
    return _nppf(np.clip(np.cumsum(p)[:-1], 1e-10, 1 - 1e-10))


def _cut(z: np.ndarray, cuts: np.ndarray) -> np.ndarray:
    return 1 + (np.asarray(z)[..., None] > cuts).sum(-1)


def _rank_cut(z: np.ndarray, p) -> np.ndarray:
    """Categories 1..k with exactly allocated counts (largest remainder), assigned by the rank of z. Used for
    the focal cell (sliceable roll x human grade) so that Figures 5-8 are reproduced up to reading error."""
    out = np.empty(len(z), dtype=int)
    out[np.argsort(np.asarray(z, float), kind="stable")] = np.repeat(np.arange(1, len(p) + 1), _alloc(len(z), p))
    return out


def _sd_of(p) -> float:
    v = np.arange(1, len(p) + 1)
    m = float((p * v).sum())
    return math.sqrt(float((p * (v - m) ** 2).sum()))


_GLX, _GLW = np.polynomial.legendre.leggauss(96)


def _implied_r(rho: float, ca, cb, sa: float, sb: float) -> float:
    """Pearson correlation of two ordinal items cut from a bivariate normal with correlation rho."""
    if rho <= 0:
        return 0.0
    rr = 0.5 * rho * (_GLX + 1.0)
    ww = 0.5 * rho * _GLW
    one = 1.0 - rr ** 2
    a, b = ca[:, None, None], cb[None, :, None]
    dens = np.exp(-(a * a - 2.0 * rr * a * b + b * b) / (2.0 * one)) / (2.0 * math.pi * np.sqrt(one))
    return float((dens * ww).sum()) / (sa * sb)


def _latent_r(target: float, pa, pb) -> float:
    """Latent correlation that reproduces an observed Pearson correlation between two ordinal items."""
    ca, cb = _cuts(pa), _cuts(pb)
    ca, cb = ca[np.abs(ca) < 6], cb[np.abs(cb) < 6]
    sa, sb = _sd_of(pa), _sd_of(pb)
    lo, hi = 0.0, 0.99
    if _implied_r(hi, ca, cb, sa, sb) <= target:
        return hi
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if _implied_r(mid, ca, cb, sa, sb) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _full(lower) -> np.ndarray:
    k = len(lower) + 1
    m = np.eye(k)
    for i, row in enumerate(lower, start=1):
        for j, v in enumerate(row):
            m[i, j] = m[j, i] = v
    return m


def _latent_block(target: np.ndarray, probs: list) -> np.ndarray:
    k = target.shape[0]
    out = np.eye(k)
    for i in range(k):
        for j in range(i):
            out[i, j] = out[j, i] = _latent_r(target[i, j], probs[i], probs[j])
    return out


def _round5(x):
    return np.clip(5 * np.round(np.asarray(x, float) / 5), 0, 100).astype(int)


def _unit(r: np.random.Generator, n: int, dim: int) -> np.ndarray:
    v = r.normal(size=(n, dim))
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def _moment_match(z: np.ndarray) -> np.ndarray:
    """Centre and scale each column of latent draws to mean 0, sd 1, so that the answer distributions of
    the synthetic sample sit close to the paper's figures (sampling noise in the cut answers remains)."""
    z = np.asarray(z, float)
    return (z - z.mean(0)) / z.std(0)


def _orthogonalize(e: np.ndarray, x: np.ndarray, w=None) -> np.ndarray:
    """Remove from each column of e its in-sample (optionally weighted) projection on the columns of x."""
    sw = np.sqrt(np.ones(len(x)) if w is None else np.asarray(w, float))
    ew = e * (sw[:, None] if np.ndim(e) == 2 else sw)
    beta, *_ = np.linalg.lstsq(x * sw[:, None], ew, rcond=None)
    return e - x @ beta


def _as_int(df: pd.DataFrame, cols) -> None:
    """Whole-number columns that contain missing values: store as nullable integers (no '.0' in the CSV)."""
    for c in cols:
        df[c] = pd.to_numeric(df[c]).astype("Int64")


# --------------------------------------------------------------------------- #
# 3. Study 1: in-depth interviews, Prolific evaluation, analysts and judges
# --------------------------------------------------------------------------- #
S1_PARAMS = {  # all assumed except where noted; tuned so the directions on pp. 51-55 hold
    # n_main / n_probe: (minimum, Poisson mean) sentences per turn; wps = words per sentence;
    # spw = syllables per word; ppoly = share of 3+ syllable words (footnote 2, p. 52: LLM text needs
    # 12+ years of schooling, human text a fifth grader); p_filler = share of filler sentences;
    # p_rep = chance a sentence returns to an idea already mentioned; w_excl = share of ideas drawn
    # from the source's exclusive pool (p. 52: some ideas only in LLM data, some only in human data);
    # style = weight of the LLM "style" direction in the embeddings.
    "all_human": dict(resp="human", sample="human", mod="human", n_main=(1, 3.2), n_probe=(1, 1.8),
                      wps=12.0, spw=1.34, ppoly=0.06, p_filler=0.18, p_rep=0.25, w_excl=0.22, style=0.0),
    "hybrid1": dict(resp="llm", sample="human", mod="human", n_main=(3, 3.0), n_probe=(2, 2.0),
                    wps=23.0, spw=1.64, ppoly=0.17, p_filler=0.04, p_rep=0.30, w_excl=0.34, style=1.0),
    "hybrid2": dict(resp="llm", sample="llm", mod="human", n_main=(3, 3.0), n_probe=(2, 2.0),
                    wps=23.0, spw=1.64, ppoly=0.17, p_filler=0.04, p_rep=0.35, w_excl=0.42, style=1.0),
    "hybrid3": dict(resp="llm", sample="human", mod="llm", n_main=(3, 2.5), n_probe=(2, 2.5),
                    wps=22.0, spw=1.62, ppoly=0.16, p_filler=0.05, p_rep=0.20, w_excl=0.24, style=0.6),
    "hybrid4": dict(resp="llm", sample="llm", mod="llm", n_main=(3, 2.5), n_probe=(2, 2.0),
                    wps=23.0, spw=1.64, ppoly=0.17, p_filler=0.05, p_rep=0.40, w_excl=0.40, style=1.0),
}
S1_PREFIX = {"all_human": "hum", "hybrid1": "hy1", "hybrid2": "hy2", "hybrid3": "hy3", "hybrid4": "hy4"}
S1_DATES = {"all_human": INTERVIEW_DATE, "hybrid1": "2023-10-16", "hybrid2": "2023-10-23",
            "hybrid3": "2023-11-06", "hybrid4": "2023-11-13"}   # LLM run dates assumed
GUIDE_TOPICS = {  # paraphrased from Table 9, p. 53; other questions are not described in the paper
    3: "what they like or dislike about Friendsgiving and look forward to",
    6: "how the host plans and prepares the party",
    10: "what the attendee will bring and how they decide",
    13: "the menu and how dishes and drinks are chosen",
    14: "resources used to plan the meal",
}
EMB_DIM = 16       # assumed; the paper's sentence embeddings have 768 dimensions (p. 52)
EMB_NOISE = 0.75   # assumed; tuned so that LLM-human highlight similarity is close to .78 (p. 55)


def _eligible(role: str) -> list[int]:
    qs = [q for q in range(1, N_GUIDE_QS + 1) if q not in HOST_ONLY + ATTENDEE_ONLY]
    qs += HOST_ONLY if role == "host" else ATTENDEE_ONLY
    return sorted(qs)


def build_study1(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    # ---- discussion guide -------------------------------------------------
    gq = np.arange(1, N_GUIDE_QS + 1)
    guide = pd.DataFrame({
        "guide_q": gq,
        "asked_to": np.where(np.isin(gq, HOST_ONLY), "host", np.where(np.isin(gq, ATTENDEE_ONLY), "attendee", "all")),
        "topic": [GUIDE_TOPICS.get(int(q), "not described in the paper") for q in gq],
        "analysis_q": [float(ANALYSIS_QS.index(q) + 1) if q in ANALYSIS_QS else np.nan for q in gq],
    })

    # ---- participants (Table 5, p. 50) --------------------------------------
    n = N_HUMAN_INTERVIEWEES
    hum = pd.DataFrame({
        "participant_id": [f"hum_{i:02d}" for i in range(1, n + 1)],
        "gender": _assign(n, ["female", "male"], [13, 10], r),                         # assumed
        "age": r.integers(22, 39, n),                                                   # assumed
        "ethnicity": _assign(n, ["white", "black", "hispanic", "asian"], [12, 4, 4, 3], r),  # assumed
        "party_role": _assign(n, ["host", "attendee"], [N_HOSTS, n - N_HOSTS], r),
        "segment": "",
    })
    personas = pd.DataFrame({  # hybrid 2: segments the LLM proposed (paraphrased from p. 51); details assumed
        "participant_id": [f"hy2_{i:02d}" for i in range(1, N_LLM_PERSONAS + 1)],
        "segment": ["dietary_restriction", "dietary_restriction", "expat_or_intl_student",
                    "expat_or_intl_student", "underrepresented_group", "underrepresented_group",
                    "chef_menu_developer", "chef_menu_developer", "general", "general"],
        "party_role": ["attendee", "host", "attendee", "attendee", "host", "attendee",
                       "host", "host", "host", "attendee"],
        "gender": ["female", "male", "female", "male", "nonbinary", "female", "male", "female",
                   "female", "male"],
        "ethnicity": ["white", "asian", "asian", "hispanic", "black", "white", "hispanic", "white",
                      "black", "white"],
    })
    personas["age"] = np.array([27, 34, 22, 24, 31, 29, 41, 37, 33, 26]) + r.integers(-2, 3, N_LLM_PERSONAS)

    parts = []
    for cond in ["all_human", "hybrid1", "hybrid2", "hybrid3", "hybrid4"]:
        pr = S1_PARAMS[cond]
        if cond == "all_human":
            d = hum.copy()
            d["profile_source_id"] = ""
        elif cond in ("hybrid1", "hybrid3"):
            d = hum.copy()
            d["profile_source_id"] = d["participant_id"]
            d["participant_id"] = d["participant_id"].str.replace("hum_", S1_PREFIX[cond] + "_", regex=False)
        elif cond == "hybrid2":
            d = personas.copy()
            d["profile_source_id"] = ""
        else:  # hybrid 4 reuses the hybrid-2 personas (assumed)
            d = personas.copy()
            d["profile_source_id"] = d["participant_id"]
            d["participant_id"] = d["participant_id"].str.replace("hy2_", "hy4_", regex=False)
        d["condition"] = cond
        d["respondent"] = pr["resp"]
        d["sample_selected_by"] = pr["sample"]
        d["moderator"] = pr["mod"]
        d["session_date"] = S1_DATES[cond]
        parts.append(d)
    participants = pd.concat(parts, ignore_index=True)[
        ["participant_id", "condition", "respondent", "sample_selected_by", "moderator",
         "profile_source_id", "session_date", "gender", "age", "ethnicity", "party_role", "segment"]]

    # ---- idea pools: 15 content codes per guide question --------------------
    pools = {}
    for q in gq:
        labels = np.array([f"q{q:02d}_i{k:02d}" for k in range(1, 16)], dtype=object)
        perm = r.permutation(15)
        shared, h_only, l_only = labels[perm[:8]], labels[perm[8:11]], labels[perm[11:]]

        def zipf(m):
            w = 1.0 / np.arange(1, m + 1) ** 0.8
            return w / w.sum()

        pools[int(q)] = {"shared": (shared, zipf(8)), "human": (h_only, zipf(3)), "llm": (l_only, zipf(4))}

    # ---- interview turns and sentences --------------------------------------
    turn_rows, sent_rows = [], []
    human_probed = {}  # (human participant, q) -> probed?  (hybrid 1 reuses the original probes, p. 50)

    def draw_sentences(pr, q, n_sent, mentioned, turn_id):
        out_codes = []
        for k in range(n_sent):
            if r.random() < pr["p_filler"]:
                code = "none"
            elif mentioned and r.random() < pr["p_rep"]:
                code = mentioned[int(r.integers(len(mentioned)))]
            else:
                pool = pools[q]["human" if pr["resp"] == "human" else "llm"] if r.random() < pr["w_excl"] \
                    else pools[q]["shared"]
                code = str(pool[0][int(r.choice(len(pool[0]), p=pool[1]))])
            if code != "none" and code not in mentioned:
                mentioned.append(code)
            out_codes.append(code)
            if code == "none":
                nw = 2 + int(r.poisson(3.0))
                npoly = int(r.binomial(nw, 0.02))
                extra = 2 * npoly + int(r.poisson(max(0.1, nw * 0.2 - 2 * npoly)))
            else:
                nw = 3 + int(r.poisson(r.gamma(4.0, (pr["wps"] - 3.0) / 4.0)))
                npoly = int(r.binomial(nw, pr["ppoly"]))
                extra = 2 * npoly + int(r.poisson(max(0.1, nw * (pr["spw"] - 1.0) - 2 * npoly)))
            sent_rows.append({"sentence_id": f"{turn_id}_s{k + 1:02d}", "turn_id": turn_id,
                              "sentence_no": k + 1, "n_words": nw, "n_syllables": nw + extra,
                              "n_polysyllables": npoly, "idea_code": code})
        return out_codes

    for _, p in participants.iterrows():
        cond, pid = p["condition"], p["participant_id"]
        pr = S1_PARAMS[cond]
        for q in _eligible(p["party_role"]):
            mentioned: list[str] = []
            cum_sent, cum_excl = 0, 0
            turn_no = 0
            while True:
                tid = f"{pid}_q{q:02d}_t{turn_no}"
                lo, lam = pr["n_main"] if turn_no == 0 else pr["n_probe"]
                n_sent = lo + int(r.poisson(lam))
                codes = draw_sentences(pr, q, n_sent, mentioned, tid)
                cum_sent += n_sent
                cum_excl += sum(1 for c in codes if c != "none" and c in set(pools[q]["llm"][0]))
                row = {"turn_id": tid, "condition": cond, "participant_id": pid, "guide_q": q,
                       "turn_no": turn_no,
                       "prompted_by": "guide" if turn_no == 0 else ("llm_probe" if pr["mod"] == "llm" else "human_probe"),
                       "mod_relevance": np.nan, "mod_depth": np.nan, "mod_clarity": np.nan, "mod_insight": np.nan}
                probe_next = False
                if pr["mod"] == "llm":  # p. 51 and Table 8: score every turn, probe below 80
                    n_id = len(mentioned)
                    sc = np.array([
                        72 + 1.0 * cum_sent + 1.5 * n_id + r.normal(0, 6),
                        40 + 2.5 * cum_sent + 3.0 * n_id + r.normal(0, 7),
                        88 + r.normal(0, 5),
                        42 + 1.5 * cum_sent + 4.0 * n_id + 2.0 * cum_excl + r.normal(0, 7)])
                    sc = _round5(sc)
                    row.update(mod_relevance=sc[0], mod_depth=sc[1], mod_clarity=sc[2], mod_insight=sc[3])
                    probe_next = sc.mean() < PROBE_THRESHOLD and turn_no < MAX_LLM_PROBES
                elif turn_no == 0:
                    if cond == "hybrid1":
                        probe_next = human_probed[(p["profile_source_id"], q)]
                    else:
                        probe_next = bool(r.random() < P_HUMAN_PROBE)
                    if cond == "all_human":
                        human_probed[(pid, q)] = probe_next
                turn_rows.append(row)
                if not probe_next:
                    break
                turn_no += 1

    turns = pd.DataFrame(turn_rows)
    sents = pd.DataFrame(sent_rows)
    sents = sents.merge(turns[["turn_id", "condition", "participant_id", "guide_q"]], on="turn_id", how="left")

    # ---- stand-in sentence embeddings ---------------------------------------
    codes = sorted(c for c in sents["idea_code"].unique() if c != "none")
    idea_vec = dict(zip(codes, _unit(r, len(codes), EMB_DIM)))
    idea_vec["none"] = _unit(r, 1, EMB_DIM)[0]
    topic_vec = dict(zip([int(q) for q in gq], 0.7 * _unit(r, len(gq), EMB_DIM)))
    style_vec = 0.45 * _unit(r, 1, EMB_DIM)[0]
    style_w = sents["condition"].map({c: S1_PARAMS[c]["style"] for c in S1_PARAMS}).to_numpy(float)
    emb = (np.vstack([idea_vec[c] for c in sents["idea_code"]])
           + np.vstack([topic_vec[int(q)] for q in sents["guide_q"]])
           + style_w[:, None] * style_vec
           + r.normal(0, EMB_NOISE, size=(len(sents), EMB_DIM)))
    for k in range(EMB_DIM):
        sents[f"emb_{k + 1}"] = emb[:, k]

    # ---- analysts' highlights (p. 55): ten tasks = 5 questions x 2 data sources ----
    sents["hl_human_analyst"] = np.nan
    sents["hl_llm_analyst"] = np.nan
    tasks = [(q, cond) for q in ANALYSIS_QS for cond in ("all_human", "hybrid3")]
    pool_size = [int(((sents["guide_q"] == q) & (sents["condition"] == c) & (sents["idea_code"] != "none")).sum())
                 for q, c in tasks]
    rank = np.argsort(np.argsort(np.array(pool_size) + r.random(len(tasks)) * 0.1))   # larger pools, more highlights
    for t_i, (q, cond) in enumerate(tasks):
        idx = sents.index[(sents["guide_q"] == q) & (sents["condition"] == cond)]
        sub = sents.loc[idx]
        subst = sub.index[sub["idea_code"] != "none"]
        # the human analyst marks many sentences, longer ones more often, even if they repeat an idea
        n_h = min(HIGHLIGHTS_HUMAN[rank[t_i]], len(subst))
        w = sub.loc[subst, "n_words"].to_numpy(float)
        hl_h = r.choice(subst, size=n_h, replace=False, p=w / w.sum())
        hl_h_set = set(hl_h.tolist())
        # the LLM keeps sentences that are sufficiently distinct: one per idea first, then a second round
        n_l = min(HIGHLIGHTS_LLM[rank[t_i]], len(subst))
        chosen: list = []
        ideas_by_freq = sub.loc[subst, "idea_code"].value_counts()
        ideas = sorted(ideas_by_freq.index, key=lambda c: (-ideas_by_freq[c], c))
        rounds = 0
        while len(chosen) < n_l and rounds < 5:
            for c in ideas:
                if len(chosen) >= n_l:
                    break
                cand = [i for i in subst[sub.loc[subst, "idea_code"].to_numpy() == c] if i not in chosen]
                if not cand:
                    continue
                in_h = [i for i in cand if i in hl_h_set]
                pick = in_h if (in_h and r.random() < 0.35) else cand
                chosen.append(pick[int(r.integers(len(pick)))])
            rounds += 1
        sents.loc[idx, "hl_human_analyst"] = 0.0
        sents.loc[idx, "hl_llm_analyst"] = 0.0
        sents.loc[hl_h, "hl_human_analyst"] = 1.0
        sents.loc[chosen, "hl_llm_analyst"] = 1.0

    # ---- Prolific evaluation (pp. 52-53, Table 10) ---------------------------
    words = sents.groupby(["participant_id", "guide_q"])["n_words"].sum()
    raters = pd.DataFrame({
        "rater_id": [f"PR{i:04d}" for i in range(1, N_RATERS + 1)],
        "block": _assign(N_RATERS, [1, 2, 3, 4, 5], [1] * 5, r).astype(int),
        "gender": _assign(N_RATERS, ["female", "male"], [1, 1], r),                    # balanced, p. 52
        "age_group": _assign(N_RATERS, ["18-24", "25-34", "35-44", "45-54", "55+"], [13, 31, 24, 15, 17], r),  # assumed
        "education": _assign(N_RATERS, ["high_school", "some_college", "bachelor", "graduate"], [24, 27, 34, 15], r),  # assumed
    })
    raters["approval_rate"] = np.round(np.clip(100 - r.gamma(1.2, 0.9, N_RATERS), 90.0, 100.0), 1)
    fails = r.choice(N_RATERS, N_FAILED_ATTENTION, replace=False)
    raters["attention_check"] = "pass"
    raters.loc[fails, "attention_check"] = "fail"
    raters["completed_on"] = [f"2024-11-{d:02d}" for d in r.integers(4, 15, N_RATERS)]   # November 2024, p. 52
    raters["duration_min"] = np.round(ms.lognormal_mean_sd(9.0, 4.0, N_RATERS, r), 1)

    pidx = participants.set_index("participant_id")
    demo_eff = {"gender": {"female": 0.06, "male": 0.0},                                  # assumed, small
                "age_group": {"18-24": 0.0, "25-34": 0.03, "35-44": 0.06, "45-54": 0.08, "55+": 0.12},
                "education": {"high_school": 0.0, "some_college": -0.02, "bachelor": -0.05, "graduate": -0.08}}
    lenient = r.normal(0, 0.45, N_RATERS)
    dim_rater = r.normal(0, 0.20, (N_RATERS, 4))
    q_eff = {q: r.normal(0, 0.10, 4) for q in ANALYSIS_QS}
    design = []   # which answers each rater saw: two human and two hybrid-3 answers to the block's question
    for i, rt in raters.iterrows():
        q = ANALYSIS_QS[int(rt["block"]) - 1]
        elig = participants["party_role"].isin(["host"] if q in HOST_ONLY else ["attendee"] if q in ATTENDEE_ONLY
                                               else ["host", "attendee"])
        pool_h = participants.loc[elig & (participants["condition"] == "all_human"), "participant_id"].to_numpy()
        pool_l = participants.loc[elig & (participants["condition"] == "hybrid3"), "participant_id"].to_numpy()
        shown = list(r.choice(pool_h, 2, replace=False)) + list(r.choice(pool_l, 2, replace=False))
        shown = [shown[k] for k in r.permutation(4)]
        for pos, pid in enumerate(shown, start=1):
            design.append((i, pos, q, pid, float(pidx.loc[pid, "respondent"] == "llm"), float(words.loc[(pid, q)])))
    des = pd.DataFrame(design, columns=["i", "position", "guide_q", "participant_id", "llm", "length"])
    # rater and question effects are drawn, then made uncorrelated with the Table 10 covariates in this
    # sample (rater demographics, mean length of the answers seen); question effects are centred
    p_r = raters["attention_check"].to_numpy() == "pass"
    dummies = np.column_stack([(raters[c] == lv).to_numpy(float) for c in ("gender", "age_group", "education")
                               for lv in sorted(raters[c].unique())[1:]])
    mean_len = des.groupby("i")["length"].mean().reindex(range(N_RATERS)).to_numpy()
    x_r = np.column_stack([np.ones(N_RATERS), mean_len, dummies])
    lenient[p_r] = _orthogonalize(lenient[p_r], x_r[p_r])
    dim_rater[p_r] = _orthogonalize(dim_rater[p_r], x_r[p_r])
    q_mat = np.vstack([q_eff[q] for q in ANALYSIS_QS])
    q_eff = dict(zip(ANALYSIS_QS, q_mat - q_mat.mean(0)))
    x_all = np.column_stack([np.ones(len(des)), des["llm"], des["length"], dummies[des["i"].to_numpy()]])
    # answer-specific quality and rating noise are drawn, then made uncorrelated with answer source and
    # length within this sample, so the sample estimates sit near Table 10 (SEs stay realistic)
    keys = sorted(set(zip(des["participant_id"], des["guide_q"])))
    a_eff = r.normal(0, 0.20, (len(keys), 4))
    x_ans = np.column_stack([np.ones(len(keys)), [float(pidx.loc[p, "respondent"] == "llm") for p, _ in keys],
                             [float(words.loc[(p, q)]) for p, q in keys]])
    passed = raters["attention_check"].to_numpy()[des["i"].to_numpy()] == "pass"
    n_seen = des[passed].groupby(["participant_id", "guide_q"]).size()
    n_seen = n_seen.reindex(pd.MultiIndex.from_tuples(keys), fill_value=0).to_numpy(float)
    a_map = dict(zip(keys, _orthogonalize(a_eff, x_ans, w=n_seen)))   # weighted by times rated
    noise = r.normal(0, 0.80, (len(des), 4))
    noise[passed] = _orthogonalize(noise[passed], x_all[passed])
    demo = np.array([sum(demo_eff[c][raters.loc[i, c]] for c in demo_eff) for i in des["i"]])
    latent = (RATING_B0 + RATING_LLM * des["llm"].to_numpy()[:, None] + RATING_LEN * des["length"].to_numpy()[:, None]
              + np.vstack([a_map[(p, q)] for p, q in zip(des["participant_id"], des["guide_q"])])
              + np.vstack([q_eff[q] for q in des["guide_q"]])
              + lenient[des["i"].to_numpy()][:, None] + dim_rater[des["i"].to_numpy()] + demo[:, None] + noise)
    scores = np.clip(np.round(latent), 1, 5).astype(int)
    scores[~passed] = r.integers(1, 6, (int((~passed).sum()), 4))   # careless answering
    ratings = pd.DataFrame({"rater_id": raters["rater_id"].to_numpy()[des["i"].to_numpy()],
                            "position": des["position"], "guide_q": des["guide_q"],
                            "participant_id": des["participant_id"]})
    for k, dim in enumerate(RATING_DIMS):
        ratings[dim] = scores[:, k]

    # ---- analysts' themes (Table 12) and judges' summaries (Table 13) ---------
    theme_rows = []
    bins = {"HH": ("human_generated", "human"), "HL": ("human_generated", "llm"),
            "LH": ("llm_generated", "human"), "LL": ("llm_generated", "llm")}
    for aq, (n_hh, spec) in TABLE12.items():
        q = ANALYSIS_QS[aq - 1]
        base = [f"aq{aq}_th{k}" for k in range(1, n_hh + 1)]
        nxt = n_hh + 1
        new_hl = [f"aq{aq}_th{nxt + k}" for k in range(spec["HL"][1])]
        nxt += spec["HL"][1]
        n_new_llmdata = max(spec["LH"][1], spec["LL"][1])
        new_llmdata = [f"aq{aq}_th{nxt + k}" for k in range(n_new_llmdata)]
        out = {"HH": base}
        for b in ("HL", "LH", "LL"):
            n_rec, n_new = spec[b]
            rec = sorted(r.choice(base, n_rec, replace=False).tolist())
            new = new_hl[:n_new] if b == "HL" else new_llmdata[:n_new]
            out[b] = rec + new
        for b, codes in out.items():
            src, an = bins[b]
            an_id = "llm" if an == "llm" else f"AN{2 * aq - (1 if src == 'human_generated' else 0):02d}"
            for k, code in enumerate(r.permutation(np.array(codes, dtype=object)), start=1):
                theme_rows.append({"analysis_q": aq, "guide_q": q, "bin": b, "data_source": src,
                                   "analyst": an, "analyst_id": an_id, "theme_no": k, "theme_code": code})
    themes = pd.DataFrame(theme_rows)

    summ_rows = []
    words_mean = {"HH": 105, "HL": 150, "LH": 120, "LL": 160}   # assumed
    for aq in range(1, 6):
        best_bin, best_pos = JUDGE_BEST[aq]
        others = [b for b in ["HH", "HL", "LH", "LL"] if b != best_bin]
        free = [pos for pos in [1, 2, 3, 4] if pos != best_pos]
        free = [free[k] for k in r.permutation(3)]
        pos_of = dict(zip(others, free))
        pos_of[best_bin] = best_pos
        for b in ["HH", "HL", "LH", "LL"]:
            src, an = bins[b]
            summ_rows.append({"analysis_q": aq, "guide_q": ANALYSIS_QS[aq - 1], "bin": b, "data_source": src,
                              "analyst": an, "display_position": pos_of[b],
                              "summary_words": int(round(r.normal(words_mean[b], 18))),
                              "judge_id": f"J{aq}", "chosen_best": int(b == best_bin),
                              "reason_codes": JUDGE_REASONS[aq] if b == best_bin else ""})
    summaries = pd.DataFrame(summ_rows)

    sents = sents[["sentence_id", "turn_id", "sentence_no", "n_words", "n_syllables", "n_polysyllables",
                   "idea_code"] + [f"emb_{k}" for k in range(1, EMB_DIM + 1)]
                  + ["hl_human_analyst", "hl_llm_analyst"]]
    _as_int(guide, ["analysis_q"])
    _as_int(turns, ["mod_relevance", "mod_depth", "mod_clarity", "mod_insight"])
    _as_int(sents, ["hl_human_analyst", "hl_llm_analyst"])
    return {
        "s1_discussion_guide.csv": guide,
        "s1_interview_participants.csv": participants,
        "s1_interview_turns.csv": turns,
        "s1_interview_sentences.csv": sents,
        "s1_prolific_raters.csv": raters,
        "s1_prolific_ratings.csv": ratings,
        "s1_analysis_themes.csv": themes,
        "s1_judge_summaries.csv": summaries,
    }


# --------------------------------------------------------------------------- #
# 4. Study 2: human survey, personas, LLM call log, RAG knowledge base
# --------------------------------------------------------------------------- #
INCOME_BRACKETS = [(1, "<15k", 10000), (2, "15-24.9k", 20000), (3, "25-34.9k", 30000), (4, "35-49.9k", 42500),
                   (5, "50-74.9k", 62500), (6, "75-99.9k", 87500), (7, "100-129.9k", 115000),
                   (8, "130-199.9k", 165000), (9, "200k+", 250000)]   # assumed bracket scheme (p. 58 example: 115,000)
EDU_CODES = [(1, "less than high school"), (2, "high school graduate"), (3, "some college or associate degree"),
             (4, "bachelor's degree"), (5, "graduate degree")]       # assumed coding
ETH_PROMPT = {"white": "White or Caucasian", "black": "Black or African American", "asian": "Asian",
              "native_american": "American Indian or Alaska Native", "pacific_islander": "Pacific Islander",
              "other": "some other race", "multiracial": "multiracial"}
RAG_TOPICS = ["pet_relationship", "fresh_vs_frozen", "premium_motives", "claim_human_grade", "claim_natural",
              "claim_fresh", "claim_never_frozen", "price_value", "storage_handling", "feeding_routine",
              "vet_trust", "ingredient_trust"]   # paraphrased from p. 64; split into codes is assumed
RAG_RELEVANT = {"pl": ["price_value", "premium_motives", "fresh_vs_frozen"],
                "like": ["fresh_vs_frozen", "pet_relationship", "premium_motives"],
                "uniq": ["claim_human_grade", "fresh_vs_frozen", "claim_never_frozen"],
                "att1": ["premium_motives", "claim_human_grade", "claim_natural"],
                "att2": ["feeding_routine", "price_value", "vet_trust"],
                "att3": ["storage_handling", "feeding_routine", "claim_fresh"],
                "att4": ["claim_natural", "claim_human_grade", "ingredient_trust"],
                "att5": ["claim_human_grade", "premium_motives", "ingredient_trust"],
                "att6": ["vet_trust", "storage_handling", "claim_never_frozen"],
                "att7": ["pet_relationship", "premium_motives", "claim_fresh"]}   # assumed retrieval relevance
RAG_TOP_K = 3   # assumed


def _marginals() -> dict[str, dict[str, np.ndarray]]:
    """Favourability-scale category probabilities for the sliceable x human-grade cell."""
    hum, l1, l2, l3 = {}, {}, {}, {}
    for it in CE:
        hum[it] = _probs_rounded_normal(HUM_CE_MEAN[it], HUM_CE_SD[it])
        l1[it] = _probs_concentrated(*LLM1_CE[it])
        l2[it] = l3[it] = l1[it]   # assumed: context does not change the concept-evaluation answers
    for k, it in enumerate(ATT):
        hum[it] = _counts_to_probs(HUM_ATT_COUNTS[it]) if it in HUM_ATT_COUNTS else \
            _probs_rounded_normal(HUM_ATT_MEAN[k], HUM_ATT_SD[k])
        l1[it] = _counts_to_probs(LLM1_ATT_COUNTS[it]) if it in LLM1_ATT_COUNTS else \
            _probs_concentrated(LLM1_ATT_MEAN[k], LLM1_ATT_SD[k])
        l2[it] = _probs_concentrated(LLM2_ATT_MEAN[k], LLM2_ATT_SD[k])
        l3[it] = _probs_concentrated(LLM3_ATT_MEAN[k], LLM3_ATT_SD[k])
    # frequency: favourability f = 10 - questionnaire code
    hum["freq"] = _counts_to_probs(HUM_FREQ_COUNTS[::-1])
    l1["freq"] = _counts_to_probs(LLM1_FREQ_COUNTS[::-1])
    return {"human": hum, "LLM1": l1, "LLM2": l2, "LLM3": l3}


def _latent_human(marg) -> np.ndarray:
    """11 x 11 latent correlation of the human answers (order: ITEMS)."""
    att = _latent_block(_full(_FIG10["human"]), [marg[a] for a in ATT])
    m = np.eye(len(ITEMS))
    m[3:10, 3:10] = att
    ce = {("pl", "like"): 0.65, ("pl", "uniq"): 0.45, ("like", "uniq"): 0.50}   # assumed
    for (a, b), v in ce.items():
        m[ITEMS.index(a), ITEMS.index(b)] = m[ITEMS.index(b), ITEMS.index(a)] = v
    for a in ATT:  # assumed links between concept evaluation, attitudes and frequency
        for c, v in (("pl", 0.45), ("like", 0.45), ("uniq", 0.35), ("freq", 0.30)):
            m[ITEMS.index(a), ITEMS.index(c)] = m[ITEMS.index(c), ITEMS.index(a)] = v
    for c, v in (("pl", 0.50), ("like", 0.35), ("uniq", 0.20)):
        m[ITEMS.index("freq"), ITEMS.index(c)] = m[ITEMS.index(c), ITEMS.index("freq")] = v
    return ms.nearest_psd(m)


def _latent_llm(marg, target_att: np.ndarray) -> np.ndarray:
    """10 x 10 latent correlation for the few-shot runs (order: CE + ATT)."""
    k = len(CE) + len(ATT)
    m = np.eye(k)
    m[3:, 3:] = _latent_block(target_att, [marg[a] for a in ATT])
    m[0, 1] = m[1, 0] = 0.50   # assumed
    m[0, 2] = m[2, 0] = 0.30
    m[1, 2] = m[2, 1] = 0.35
    m[:3, 3:] = m[3:, :3] = 0.35
    return ms.nearest_psd(m)


def build_study2(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    marg = _marginals()
    cuts = {src: {it: _cuts(p) for it, p in d.items()} for src, d in marg.items()}

    # ---- completes: demographics that reproduce Table 15 exactly -------------
    n = N_COMPLETES
    df = pd.DataFrame({"package_pref": _assign(n, ["resealable_bag", "sliceable_roll"], [N_RESEALABLE, N_SLICEABLE], r)})
    for var, (labels, shares) in TABLE15.items():
        df[f"_{var}"] = _assign(n, labels, shares, r)
    age_rng = {"18-34": (18, 34), "35-54": (35, 54), "55-64": (55, 64), "65+": (65, 82)}
    df["age"] = [int(r.integers(age_rng[a][0], age_rng[a][1] + 1)) for a in df["_age"]]
    df["gender"] = df["_gender"]
    inc_map = {"<25k": [1, 2], "25-49.9k": [3, 4], "50-99.9k": [5, 6], "100k+": [7, 8, 9]}
    inc_w = {"<25k": [0.45, 0.55], "25-49.9k": [0.45, 0.55], "50-99.9k": [0.55, 0.45], "100k+": [0.5, 0.35, 0.15]}
    df["income_bracket"] = [int(r.choice(inc_map[b], p=inc_w[b])) for b in df["_income"]]
    edu_map = {"<12 years": [1], "high school": [2], "some college": [3], "college": [4, 5]}
    df["education"] = [int(r.choice(edu_map[b], p=[1.0] if len(edu_map[b]) == 1 else [0.64, 0.36]))
                       for b in df["_education"]]
    other = ["native_american", "pacific_islander", "other", "multiracial"]
    df["ethnicity"] = [e if e != "other" else str(r.choice(other, p=[0.25, 0.1, 0.35, 0.3])) for e in df["_ethnicity"]]
    df["urbanicity"] = df["_urbanicity"]
    df["region"] = r.choice(["northeast", "midwest", "south", "west"], n, p=[0.17, 0.21, 0.38, 0.24])  # assumed
    old, young = df["age"] >= 62, df["age"] < 25
    emp = r.choice(["full_time", "part_time", "self_employed", "homemaker", "unemployed"], n,
                   p=[0.62, 0.13, 0.10, 0.10, 0.05])
    emp = np.where(old & (r.random(n) < 0.7), "retired", emp)
    emp = np.where(young & (r.random(n) < 0.35), "student", emp)
    df["employment"] = emp
    p_married = np.clip(0.25 + 0.012 * (df["age"] - 25), 0.2, 0.7)
    u = r.random(n)
    df["marital"] = np.where(u < p_married, "married",
                             np.where(u < p_married + 0.12, "living_with_partner",
                                      np.where(df["age"] > 45, np.where(r.random(n) < 0.6, "divorced_separated", "widowed"),
                                               "single")))
    base_hh = np.where(df["marital"].isin(["married", "living_with_partner"]), 2, 1)
    df["hh_size"] = (base_hh + r.poisson(np.where(df["age"] < 55, 1.0, 0.2))).clip(1, 7)
    df["dog_owner"] = 1
    df["n_dogs"] = 1 + r.poisson(0.45, n)
    df["dog_stage"] = r.choice(["puppy", "adult", "senior"], n, p=[0.15, 0.65, 0.20])
    df["dog_size"] = r.choice(["small", "medium", "large"], n, p=[0.35, 0.38, 0.27])
    df["petfood_role"] = r.choice([1, 2], n, p=[0.7, 0.3])
    df["concept_interest"] = r.choice([1, 2], n, p=[0.45, 0.55])
    df["version_order"] = r.choice(["fresh_first", "human_grade_first"], n)
    df["status"] = "complete"

    # demographic index that tilts answers a little (assumed: income up, age down)
    inc_mid = np.array([b[2] for b in INCOME_BRACKETS])[df["income_bracket"].to_numpy() - 1]
    demo = ms.zscore(0.6 * ms.zscore(np.log(inc_mid)) - 0.5 * ms.zscore(df["age"].to_numpy(float)))

    # ---- human answers: Gaussian copula with ordinal cut points --------------
    r_item = _latent_human(marg["human"])
    r_both = np.kron(np.array([[1.0, KAPPA_VERSIONS], [KAPPA_VERSIONS, 1.0]]), r_item)
    z = np.zeros((n, 2 * len(ITEMS)))
    for pkg in ["resealable_bag", "sliceable_roll"]:
        rows = np.flatnonzero(df["package_pref"].to_numpy() == pkg)
        zg = (math.sqrt(1 - W_DEMO_HUMAN ** 2) * ms.corr_normal(len(rows), r_both, r)
              + W_DEMO_HUMAN * demo[rows][:, None])
        z[rows] = _moment_match(zg)
    foc = np.flatnonzero(df["package_pref"].to_numpy() == "sliceable_roll")   # focal cell rows
    for v_i, (ver, pre) in enumerate([("fresh", "fr"), ("human_grade", "hg")]):
        shift = np.array([CELL_SHIFT[(pkg, ver)] for pkg in df["package_pref"]])
        for k, it in enumerate(ITEMS):
            zk = z[:, v_i * len(ITEMS) + k] + shift
            f = _cut(zk, cuts["human"][it])
            if ver == "human_grade":
                f[foc] = _rank_cut(zk[foc], marg["human"][it])
            df[f"{pre}_{it}"] = (10 - f) if it == "freq" else (6 - f)   # questionnaire codes (1 = most favourable)

    # ---- screen-outs and break-offs (the survey filters, p. 58) --------------
    extra = []
    for status, m in SCREENOUTS.items():
        e = pd.DataFrame({"status": [status] * m})
        e["gender"] = r.choice(["female", "male"], m)
        e["age"] = r.integers(18, 80, m)
        e["region"] = r.choice(["northeast", "midwest", "south", "west"], m, p=[0.17, 0.21, 0.38, 0.24])
        e["dog_owner"] = 0 if status == "screenout_no_dog" else 1
        if status != "screenout_no_dog":
            e["n_dogs"] = 1 + r.poisson(0.45, m)
            e["dog_stage"] = r.choice(["puppy", "adult", "senior"], m, p=[0.15, 0.65, 0.20])
            e["dog_size"] = r.choice(["small", "medium", "large"], m, p=[0.35, 0.38, 0.27])
            e["petfood_role"] = 3 if status == "screenout_shopper" else r.choice([1, 2], m, p=[0.7, 0.3])
        if status in ("screenout_interest", "partial"):
            e["concept_interest"] = r.choice([3, 4, 5], m, p=[0.5, 0.3, 0.2]) if status == "screenout_interest" \
                else r.choice([1, 2], m)
        if status == "partial":
            e["package_pref"] = r.choice(["resealable_bag", "sliceable_roll"], m)
            e["version_order"] = r.choice(["fresh_first", "human_grade_first"], m)
            zz = ms.corr_normal(m, r_item, r)
            stop = r.integers(1, len(ITEMS) + 1, m)   # items answered in the first block before breaking off
            for k, it in enumerate(ITEMS):
                f = _cut(zz[:, k], cuts["human"][it])
                code = (10 - f) if it == "freq" else (6 - f)
                code = np.where(k < stop, code, -1)
                first_fr = e["version_order"].to_numpy() == "fresh_first"
                e[f"fr_{it}"] = np.where(first_fr & (code > 0), code, np.nan)
                e[f"hg_{it}"] = np.where(~first_fr & (code > 0), code, np.nan)
        extra.append(e)
    allr = pd.concat([df] + extra, ignore_index=True)
    n_all = len(allr)
    dur_mean = allr["status"].map({"complete": 16.0, "partial": 7.0}).fillna(2.5).to_numpy()
    allr["duration_min"] = np.round(dur_mean * r.lognormal(-0.08, 0.4, n_all), 1)
    start = pd.Timestamp("2019-08-12 07:00") + pd.to_timedelta(r.integers(0, 15 * 24 * 60, n_all), unit="m")
    allr["_start"] = start
    allr = allr.sort_values("_start", kind="stable").reset_index(drop=True)
    allr["resp_id"] = [f"R{10001 + i}" for i in range(n_all)]
    allr["start_time"] = allr["_start"].dt.strftime("%Y-%m-%d %H:%M")
    item_cols = [f"{pre}_{it}" for pre in ("fr", "hg") for it in ITEMS]
    survey_cols = (["resp_id", "status", "start_time", "duration_min", "gender", "age", "region", "dog_owner",
                    "n_dogs", "dog_stage", "dog_size", "petfood_role", "concept_interest", "package_pref",
                    "version_order"] + item_cols
                   + ["urbanicity", "marital", "hh_size", "education", "income_bracket", "employment", "ethnicity"])
    survey = allr[survey_cols].copy()

    # ---- personas: one per complete, built from the respondent's profile (Table 14, p. 58) ----
    comp = allr[allr["status"] == "complete"].reset_index(drop=True)
    comp_demo = ms.zscore(0.6 * ms.zscore(np.log(np.array([b[2] for b in INCOME_BRACKETS])[comp["income_bracket"].to_numpy().astype(int) - 1]))
                          - 0.5 * ms.zscore(comp["age"].to_numpy(float)))
    order = r.permutation(len(comp))   # persona numbering does not follow respondent numbering
    comp = comp.iloc[order].reset_index(drop=True)
    comp_demo = comp_demo[order]
    personas = pd.DataFrame({
        "persona_id": [f"P{i:04d}" for i in range(1, len(comp) + 1)],
        "source_resp_id": comp["resp_id"],
        "package": comp["package_pref"],
        "gender": comp["gender"],
        "age": comp["age"],
        "ethnicity": comp["ethnicity"].map(ETH_PROMPT),
        "region": comp["region"],
        "urbanicity": comp["urbanicity"],
        "household_size": comp["hh_size"],
        "marital_status": comp["marital"].str.replace("_", " ", regex=False),
        "education": comp["education"].map(dict(EDU_CODES)),
        "income_usd": comp["income_bracket"].map({b[0]: b[2] for b in INCOME_BRACKETS}),
        "employment": comp["employment"].str.replace("_", " ", regex=False),
    })

    # ---- LLM answers ---------------------------------------------------------
    answers = []   # (condition, persona index, version, item, favourability value)
    npers = len(personas)
    sl = np.flatnonzero(personas["package"].to_numpy() == "sliceable_roll")
    for v_i, ver in enumerate(["fresh", "human_grade"]):
        shift = np.array([CELL_SHIFT[(pkg, ver)] for pkg in personas["package"]])
        for it in ITEMS:   # LLM1: each question asked on its own (zero-shot)
            zl = math.sqrt(1 - W_DEMO_LLM1 ** 2) * r.normal(size=npers) + W_DEMO_LLM1 * comp_demo
            for pkg in ["resealable_bag", "sliceable_roll"]:
                rows = np.flatnonzero(personas["package"].to_numpy() == pkg)
                zl[rows] = _moment_match(zl[rows][:, None])[:, 0]
            f = _cut(zl + shift, cuts["LLM1"][it])
            if ver == "human_grade":
                f[sl] = _rank_cut(zl[sl], marg["LLM1"][it])
            for i in range(npers):
                answers.append(("LLM1", i, ver, it, int(f[i])))
    for cond, mean_key in (("LLM2", "LLM2"), ("LLM3", "LLM3")):
        if cond == "LLM2":
            target = _full(_FIG10["LLM2"])
        else:
            hum_t, l3_t = _full(_FIG10["human"]), _full(_FIG10["LLM3"])
            target = l3_t + LLM3_TOWARD_HUMAN * (hum_t - l3_t)
        rl = _latent_llm(marg[mean_key], target)
        zl = ms.corr_normal(len(sl), rl, r)
        zl = _moment_match(math.sqrt(1 - W_DEMO_LLM23 ** 2) * zl + W_DEMO_LLM23 * comp_demo[sl][:, None])
        for k, it in enumerate(CE + ATT):
            f = _rank_cut(zl[:, k], marg[mean_key][it])
            for j, i in enumerate(sl):
                answers.append((cond, int(i), "human_grade", it, int(f[j])))
    ans = pd.DataFrame(answers, columns=["condition", "pidx", "version", "item", "fav"])
    # questionnaire code, then the code the LLM was asked to reply with (frequency options were shuffled)
    code = np.where(ans["item"] == "freq", 10 - ans["fav"], 6 - ans["fav"])
    prompt_code = code.copy()
    is_f = (ans["item"] == "freq").to_numpy()
    inv = {qc: k + 1 for k, qc in enumerate(FREQ_PROMPT_ORDER)}
    prompt_code[is_f] = [inv[int(c)] for c in code[is_f]]
    ans["reply_code"] = prompt_code

    # ---- RAG knowledge base (p. 64) --------------------------------------------
    chunk_rows = []
    for t in range(1, N_RAG_TRANSCRIPTS + 1):
        for c in range(1, int(r.integers(8, 13)) + 1):
            topic = str(r.choice(RAG_TOPICS))
            chunk_rows.append({"transcript_id": f"T{t:02d}", "chunk_no": c, "topic_code": topic,
                               "n_tokens": int(r.integers(140, 380)),
                               "snippet": f"[synthetic excerpt] T{t:02d} pet owner on {topic.replace('_', ' ')}"})
    chunks = pd.DataFrame(chunk_rows)
    chunks.insert(0, "chunk_id", [f"K{i:04d}" for i in range(1, len(chunks) + 1)])
    chunk_ids_by_topic = {tp: chunks.loc[chunks["topic_code"] == tp, "chunk_id"].tolist() for tp in RAG_TOPICS}
    chunk_tokens = dict(zip(chunks["chunk_id"], chunks["n_tokens"]))

    # ---- the API call log (Figure 1, p. 47: parse, validate, re-ask on failure) ----
    valid_tpl = ["{a}", "{a}.", "Answer: {a}", "I would choose {a}."]
    valid_p = [0.86, 0.06, 0.05, 0.03]
    invalid_txt = ["Agree.", "Somewhat likely", "{a} or {b}", "N/A",
                   "[synthetic] As a language model I do not own a dog."]
    run_start = {"LLM1": pd.Timestamp("2023-10-03 09:00:00"), "LLM2": pd.Timestamp("2023-11-14 10:00:00"),
                 "LLM3": pd.Timestamp("2023-11-21 10:00:00")}   # assumed run dates
    call_rows = []
    ans = ans.sort_values(["condition", "pidx", "version"], kind="stable")
    item_order = {it: k for k, it in enumerate(ITEMS)}
    ans["q_order"] = ans["item"].map(item_order) + 1
    ans = ans.sort_values(["condition", "pidx", "version", "q_order"], kind="stable").reset_index(drop=True)
    clock = {c: 0.0 for c in run_start}
    pid_arr = personas["persona_id"].to_numpy()
    for row in ans.itertuples(index=False):
        cond, it = row.condition, row.item
        history = "" if cond == "LLM1" else ";".join(ITEMS[: row.q_order - 1])
        rag = ""
        rag_tok = 0
        if cond == "LLM3":
            cand = sorted({cid for tp in RAG_RELEVANT[it] for cid in chunk_ids_by_topic[tp]})
            picked = sorted(r.choice(cand, RAG_TOP_K, replace=False).tolist())
            rag = ";".join(picked)
            rag_tok = sum(chunk_tokens[c] for c in picked) + 30
        n_hist = 0 if not history else len(history.split(";"))
        attempt = 1
        while True:
            last = attempt == 3
            ok = last or r.random() >= P_INVALID_REPLY
            if ok:
                tpl = valid_tpl[int(r.choice(4, p=valid_p))]
                reply = tpl.format(a=int(row.reply_code))
                comp_tok = 1 if tpl == "{a}" else len(tpl.split()) + 1
            else:
                tpl = invalid_txt[int(r.integers(len(invalid_txt)))]
                a = int(row.reply_code)
                a = min(a, (9 if it == "freq" else 5) - 1)   # hedged replies name two adjacent codes
                reply = tpl.format(a=a, b=a + 1)
                comp_tok = len(reply.split()) + 2
            clock[cond] += float(r.uniform(0.7, 2.6))
            call_rows.append({
                "persona_id": pid_arr[row.pidx], "condition": cond, "concept_version": row.version,
                "q_order": int(row.q_order), "question_id": it, "attempt": attempt, "temperature": 1.0,
                "history_qids": history, "rag_chunk_ids": rag,
                "prompt_tokens": int(240 + r.integers(-12, 13) + 28 * n_hist + rag_tok),
                "completion_tokens": int(comp_tok), "raw_reply": reply, "passed_validation": int(ok),
                "call_time": (run_start[cond] + pd.Timedelta(seconds=clock[cond])).strftime("%Y-%m-%d %H:%M:%S"),
            })
            if ok:
                break
            attempt += 1
    calls = pd.DataFrame(call_rows)
    calls.insert(0, "call_id", [f"C{i:06d}" for i in range(1, len(calls) + 1)])

    # ---- value labels ----------------------------------------------------------
    lab = []
    scales = {  # pl/like/uniq anchors assumed (the paper gives only the direction); att anchors: p. 58
        "pl": ["definitely would buy", "probably would buy", "might or might not buy", "probably would not buy",
               "definitely would not buy"],
        "like": ["like it extremely", "like it very much", "like it somewhat", "like it a little", "do not like it"],
        "uniq": ["extremely unique", "very unique", "somewhat unique", "slightly unique", "not at all unique"],
        "att": ["strongly agree", "somewhat agree", "neither agree nor disagree", "somewhat disagree",
                "strongly disagree"],
        "freq": FREQ_LABELS,
    }
    for inst in ("questionnaire", "llm_prompt"):
        for q, labels in scales.items():
            if inst == "llm_prompt" and q == "freq":
                labels = [FREQ_LABELS[c - 1] for c in FREQ_PROMPT_ORDER]
            for c, l in enumerate(labels, start=1):
                lab.append({"instrument": inst, "question_id": q, "code": c, "label": l})
    for q, labels in {
        "petfood_role": ["main pet-food shopper", "shares pet-food shopping", "not involved in pet-food shopping"],
        "concept_interest": ["very likely to buy", "somewhat likely", "not sure", "somewhat unlikely", "very unlikely"],
        "education": [e[1] for e in EDU_CODES],
        "income_bracket": [f"{b[1]} USD" for b in INCOME_BRACKETS],
    }.items():
        for c, l in enumerate(labels, start=1):
            lab.append({"instrument": "questionnaire", "question_id": q, "code": c, "label": l})
    codes_df = pd.DataFrame(lab)

    _as_int(survey, ["dog_owner", "n_dogs", "petfood_role", "concept_interest", "hh_size", "education",
                     "income_bracket"] + item_cols)
    _as_int(personas, ["household_size", "income_usd"])
    return {
        "s2_human_survey.csv": survey,
        "s2_personas.csv": personas,
        "s2_llm_calls.csv": calls,
        "s2_rag_chunks.csv": chunks,
        "s2_answer_codes.csv": codes_df,
    }


def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    """Return one DataFrame per raw source file."""
    out = build_study1(r)
    out.update(build_study2(r))
    return out


# --------------------------------------------------------------------------- #
# 5. Codebook
# --------------------------------------------------------------------------- #
_ITEM_DESC = {  # paraphrased; exact wording: p. 60 (attitudes) and the authors' Web Appendix
    "pl": "purchase likelihood of the concept",
    "like": "overall liking of the concept",
    "uniq": "perceived uniqueness of the concept",
    "att1": "attitude: offers more benefits than other premium dog foods",
    "att2": "attitude: would serve it as the dog's main food",
    "att3": "attitude: convenient way to serve fresh food",
    "att4": "attitude: made with the healthiest ingredients",
    "att5": "attitude: best-quality product",
    "att6": "attitude: safest food for the dog",
    "att7": "attitude: feel good about what I feed my dog",
    "freq": "expected purchase frequency",
}
_ITEM_UNITS = {"pl": "1-5, 1 = definitely would buy (anchors assumed)", "like": "1-5, 1 = like it extremely (anchors assumed)",
               "uniq": "1-5, 1 = extremely unique (anchors assumed)", "freq": "1-9, see s2_answer_codes.csv"}
_SURVEY_ITEM_COLS = {}
for _pre, _ver in (("fr", "fresh (not human-grade) version"), ("hg", "human-grade version")):
    for _it in ITEMS:
        _SURVEY_ITEM_COLS[f"{_pre}_{_it}"] = (f"{_ver}: {_ITEM_DESC[_it]}",
                                               _ITEM_UNITS.get(_it, "1-5, 1 = strongly agree, 5 = strongly disagree (p. 58)"))
_EMB_COLS = {f"emb_{k}": (f"Stand-in sentence embedding, dimension {k} (the paper uses 768-dimensional BERT "
                          "sentence embeddings, p. 52; assumed simplification)", "unitless")
             for k in range(1, EMB_DIM + 1)}
_MOD = "LLM moderator's score of the exchange so far on {} (hybrids 3 and 4 only; p. 51, Table 8)"

CODEBOOK = {
    "s1_discussion_guide.csv": {
        "description": "One row per question of the day-1 discussion guide that all five interview conditions used.",
        "mimics": "Discussion-guide metadata of the 2019 online in-depth interviews (topics paraphrased)",
        "unit": "guide question",
        "key": ["guide_q"],
        "columns": {
            "guide_q": ("Question number in the guide (numbering as in Table 9, p. 53; guide length assumed)", "1-15"),
            "asked_to": ("Who was asked the question (Table 9; host/attendee split of questions 7-9 and 11-12 assumed)",
                         "all / host / attendee"),
            "topic": "Short paraphrase of the topic; only the five Table 9 questions are described in the paper",
            "analysis_q": ("Question number used in Tables 12-13 and in the Prolific study; mapping to the Table 9 order "
                           "is assumed", "1-5; empty if not used"),
        },
    },
    "s1_interview_participants.csv": {
        "description": "One row per interview participant (human or synthetic) in each of the five conditions of Table 5.",
        "mimics": "Respondent roster of the original interviews plus the persona lists of the LLM-hybrid runs",
        "unit": "participant x condition",
        "key": ["participant_id"],
        "columns": {
            "participant_id": "Synthetic participant key; the prefix gives the condition (hum, hy1-hy4)",
            "condition": ("Interview condition (Table 5, p. 50)", "all_human / hybrid1 / hybrid2 / hybrid3 / hybrid4"),
            "respondent": ("Who answered the questions", "human / llm"),
            "sample_selected_by": ("Who chose the respondent profiles", "human / llm"),
            "moderator": ("Who asked the follow-up probes", "human / llm"),
            "profile_source_id": "participant_id whose profile the persona copies (hybrids 1 and 3 copy the human sample; "
                                 "hybrid 4 reuses the hybrid-2 personas, assumed); empty otherwise",
            "session_date": ("Interview date (human) or date of the LLM run (hybrids; assumed)", "YYYY-MM-DD"),
            "gender": ("Gender in the profile", "female / male / nonbinary"),
            "age": ("Age in the profile", "years"),
            "ethnicity": ("Ethnicity in the profile", "white / black / hispanic / asian"),
            "party_role": ("Role at this year's Friendsgiving (p. 50)", "host / attendee"),
            "segment": ("Segment the LLM targeted when it proposed the sample (hybrids 2 and 4; paraphrased from p. 51)",
                        "dietary_restriction / expat_or_intl_student / underrepresented_group / chef_menu_developer / general"),
        },
    },
    "s1_interview_turns.csv": {
        "description": "One row per answer turn: the answer to a guide question or to a follow-up probe.",
        "mimics": "Turn index of the interview transcripts, with the LLM moderator's scoring log (Table 8)",
        "unit": "participant x guide question x turn",
        "key": ["turn_id"],
        "columns": {
            "turn_id": "Turn key: participant_id, guide question and turn number",
            "condition": ("Interview condition", "all_human / hybrid1-hybrid4"),
            "participant_id": "Participant key (s1_interview_participants.csv)",
            "guide_q": ("Guide question (s1_discussion_guide.csv)", "1-15"),
            "turn_no": ("0 = answer to the guide question; 1, 2 = answers to follow-up probes", "0-2"),
            "prompted_by": ("What prompted the turn", "guide / human_probe / llm_probe"),
            "mod_relevance": (_MOD.format("relevance"), "0-100, steps of 5"),
            "mod_depth": (_MOD.format("depth"), "0-100, steps of 5"),
            "mod_clarity": (_MOD.format("clarity"), "0-100, steps of 5"),
            "mod_insight": (_MOD.format("insightfulness"), "0-100, steps of 5"),
        },
    },
    "s1_interview_sentences.csv": {
        "description": ("One row per sentence of every answer turn, delivered as text statistics, a content code and a "
                        "stand-in embedding instead of the words (assumed simplification), plus the analysts' highlights."),
        "mimics": "Sentence-split interview transcripts after text processing; analysts' highlighting sheets (p. 55)",
        "unit": "sentence",
        "key": ["sentence_id"],
        "columns": {
            "sentence_id": "Sentence key: turn_id plus sentence number",
            "turn_id": "Turn key (s1_interview_turns.csv)",
            "sentence_no": ("Position of the sentence in the turn", "1, 2, ..."),
            "n_words": ("Words in the sentence", "count"),
            "n_syllables": ("Syllables in the sentence", "count"),
            "n_polysyllables": ("Words with three or more syllables", "count"),
            "idea_code": ("Content code of the sentence (stand-in for its text; 'none' = filler such as greetings)",
                          "qNN_iKK or none"),
            **_EMB_COLS,
            "hl_human_analyst": ("1 if the human analyst assigned to this question and data source highlighted the "
                                 "sentence (pp. 54-55); empty outside the ten analysis tasks", "0/1"),
            "hl_llm_analyst": ("1 if the LLM analyst highlighted the sentence; empty outside the ten analysis tasks", "0/1"),
        },
    },
    "s1_prolific_raters.csv": {
        "description": "One row per Prolific participant recruited to evaluate interview answers.",
        "mimics": "Prolific participant export with screener and demographic fields (p. 52)",
        "unit": "rater",
        "key": ["rater_id"],
        "columns": {
            "rater_id": "Synthetic rater key",
            "block": ("Survey block; each block shows answers to one of the five Table 9 questions (block = question "
                      "is assumed; Table 10 reports 5 blocks)", "1-5 = analysis_q"),
            "gender": ("Gender (sample balanced on gender, p. 52)", "female / male"),
            "age_group": ("Age group (distribution assumed)", "18-24 / 25-34 / 35-44 / 45-54 / 55+"),
            "education": ("Highest education (high school or more required, p. 52)",
                          "high_school / some_college / bachelor / graduate"),
            "approval_rate": ("Prolific approval rate at recruitment (90% minimum, p. 52)", "percent"),
            "attention_check": ("Result of the attention check (footnote 3, p. 53)", "pass / fail"),
            "completed_on": ("Completion date (November 2024, p. 52)", "YYYY-MM-DD"),
            "duration_min": ("Time spent on the survey", "minutes"),
        },
    },
    "s1_prolific_ratings.csv": {
        "description": "One row per rater and question-answer pair shown (four per rater: two human, two LLM hybrid 3).",
        "mimics": "Prolific/online-survey response export, long format (pp. 52-53, Table 10)",
        "unit": "rater x answer shown",
        "key": ["rater_id", "position"],
        "columns": {
            "rater_id": "Rater key (s1_prolific_raters.csv)",
            "position": ("Order in which the pair was shown", "1-4"),
            "guide_q": ("Guide question of the pair", "3, 6, 10, 13, 14"),
            "participant_id": "Participant whose whole answer to guide_q was shown (all turns; assumed); links to the interview files",
            "clarity": ("Rating: clear and unambiguous", "1-5"),
            "relevance": ("Rating: relevant to the research question", "1-5"),
            "depth": ("Rating: detailed", "1-5"),
            "insightfulness": ("Rating: fresh perspective or novel suggestion", "1-5"),
        },
    },
    "s1_analysis_themes.csv": {
        "description": "One row per theme reported in each of the 20 analyses (5 questions x 4 generator-analyst bins).",
        "mimics": "Analysts' theme lists after the authors' manual matching of themes across bins (Table 12, p. 56)",
        "unit": "analysis question x bin x theme",
        "key": ["analysis_q", "bin", "theme_no"],
        "columns": {
            "analysis_q": ("Question 1-5 of Tables 12-13", "1-5"),
            "guide_q": ("Guide question number", "3, 6, 10, 13, 14"),
            "bin": ("Who generated the data and who analysed it (Figure 3, p. 54)",
                    "HH / HL / LH / LL (first letter = data, second = analyst; H = human, L = LLM)"),
            "data_source": ("Source of the answers analysed (human interviews or LLM hybrid 3)", "human_generated / llm_generated"),
            "analyst": ("Who analysed", "human / llm"),
            "analyst_id": "Human analyst key (AN01-AN10, one per question and data source, p. 54) or 'llm'",
            "theme_no": ("Order of the theme in the analyst's output", "1, 2, ..."),
            "theme_code": "Theme code after manual matching: the same code in two bins means the same theme",
        },
    },
    "s1_judge_summaries.csv": {
        "description": "One row per written summary (5 questions x 4 bins) with the expert judge's verdict.",
        "mimics": "Expert-judge evaluation sheet (Table 13, p. 56)",
        "unit": "analysis question x bin",
        "key": ["analysis_q", "bin"],
        "columns": {
            "analysis_q": ("Question 1-5 of Tables 12-13", "1-5"),
            "guide_q": ("Guide question number", "3, 6, 10, 13, 14"),
            "bin": ("Generator-analyst bin (Figure 3)", "HH / HL / LH / LL"),
            "data_source": ("Source of the answers summarised", "human_generated / llm_generated"),
            "analyst": ("Who wrote the summary", "human / llm"),
            "display_position": ("Position shown to the judge (the 'Response #' of Table 13; positions of the "
                                 "non-chosen summaries assumed)", "1-4"),
            "summary_words": ("Length of the summary (assumed)", "words"),
            "judge_id": "Expert judge key (one judge per question, p. 55)",
            "chosen_best": ("1 if the judge picked this summary as the best", "0/1"),
            "reason_codes": "Paraphrased reasons given for the chosen summary (Table 13); empty otherwise",
        },
    },
    "s2_human_survey.csv": {
        "description": ("One row per person who started the 2019 concept-test survey, including screen-outs and "
                        "break-offs; answers are questionnaire codes (see s2_answer_codes.csv)."),
        "mimics": "Online-survey export (wide), refrigerated dog-food concept test (pp. 57-58, Table 15)",
        "unit": "survey respondent",
        "key": ["resp_id"],
        "columns": {
            "resp_id": "Synthetic respondent key (in order of survey start)",
            "status": ("Survey disposition", "complete / screenout_no_dog / screenout_shopper / screenout_interest / partial"),
            "start_time": ("Survey start (August 2019, assumed from Table 14)", "YYYY-MM-DD HH:MM"),
            "duration_min": ("Time in the survey", "minutes"),
            "gender": ("Gender (screener)", "female / male"),
            "age": ("Age (screener)", "years"),
            "region": ("US Census region derived from the ZIP code (screener)", "northeast / midwest / south / west"),
            "dog_owner": ("Owns a dog (screener)", "0/1"),
            "n_dogs": ("Number of dogs", "count"),
            "dog_stage": ("Life stage of the (main) dog", "puppy / adult / senior"),
            "dog_size": ("Weight class of the (main) dog", "small / medium / large"),
            "petfood_role": ("Responsibility for buying pet food (screener; 3 ends the survey)", "1-3, see s2_answer_codes.csv"),
            "concept_interest": ("Likelihood to buy the refrigerated concept (screener; only likely buyers continue, p. 58; "
                                 "cut-off at codes 1-2 assumed)", "1-5, 1 = very likely"),
            "package_pref": ("Package the respondent prefers and evaluates (p. 58)", "resealable_bag / sliceable_roll"),
            "version_order": ("Which of the two versions was shown first (assumed randomised)", "fresh_first / human_grade_first"),
            **_SURVEY_ITEM_COLS,
            "urbanicity": ("Area of residence", "urban / suburban / rural"),
            "marital": ("Marital status", "married / living_with_partner / single / divorced_separated / widowed"),
            "hh_size": ("Household size", "persons"),
            "education": ("Highest education", "1-5, see s2_answer_codes.csv"),
            "income_bracket": ("Annual household income bracket (scheme assumed)", "1-9, see s2_answer_codes.csv"),
            "employment": ("Employment status", "full_time / part_time / self_employed / homemaker / unemployed / retired / student"),
            "ethnicity": ("Race", "white / black / asian / native_american / pacific_islander / other / multiracial"),
        },
    },
    "s2_personas.csv": {
        "description": "One row per synthetic respondent: the profile written into the LLM's system role.",
        "mimics": "Persona table of the synthetic-respondent pipeline (Table 14 and Figure 1, pp. 47 and 58)",
        "unit": "persona",
        "key": ["persona_id"],
        "columns": {
            "persona_id": "Synthetic persona key",
            "source_resp_id": "resp_id of the human respondent whose profile the persona copies (one-to-one, assumed)",
            "package": ("Package the persona evaluates (same as the source respondent)", "resealable_bag / sliceable_roll"),
            "gender": ("Gender stated in the prompt", "female / male"),
            "age": ("Age stated in the prompt", "years"),
            "ethnicity": ("Race as worded in the prompt", "text"),
            "region": ("US region stated in the prompt", "northeast / midwest / south / west"),
            "urbanicity": ("Area stated in the prompt", "urban / suburban / rural"),
            "household_size": ("Household size stated in the prompt", "persons"),
            "marital_status": ("Marital status as worded in the prompt", "text"),
            "education": ("Education as worded in the prompt", "text"),
            "income_usd": ("Household income stated in the prompt (midpoint of the respondent's bracket, assumed)", "USD per year"),
            "employment": ("Employment status as worded in the prompt", "text"),
        },
    },
    "s2_llm_calls.csv": {
        "description": ("One row per API call: persona, condition, question, attempt and the model's raw reply. Replies "
                        "that fail validation are re-asked (Figure 1, p. 47)."),
        "mimics": "Request/response log of the synthetic-survey pipeline (one model at temperature 1, p. 58)",
        "unit": "API call",
        "key": ["call_id"],
        "columns": {
            "call_id": "Sequential call key",
            "persona_id": "Persona key (s2_personas.csv)",
            "condition": ("LLM1 = zero-shot; LLM2 = few-shot with the persona's earlier answers; LLM3 = few-shot plus RAG "
                          "(pp. 62-64). LLM2 and LLM3 were run for the sliceable, human-grade cell only (assumed)",
                          "LLM1 / LLM2 / LLM3"),
            "concept_version": ("Concept version asked about", "fresh / human_grade"),
            "q_order": ("Position of the question in the persona's run", "1-11"),
            "question_id": ("Question asked (paraphrased items: see codebook of s2_human_survey.csv)", "pl, like, uniq, att1-att7, freq"),
            "attempt": ("Attempt number for this question (re-asked after a failed validation)", "1-3"),
            "temperature": ("Sampling temperature", "1.0"),
            "history_qids": "Earlier questions whose question-answer pairs were included in the prompt (few-shot); empty for LLM1",
            "rag_chunk_ids": "Knowledge-base chunks retrieved and appended to the prompt (LLM3 only; s2_rag_chunks.csv)",
            "prompt_tokens": ("Tokens sent", "tokens"),
            "completion_tokens": ("Tokens returned", "tokens"),
            "raw_reply": "Reply text as returned; the answer code must be parsed from it (frequency codes follow the prompt's "
                         "option order, see s2_answer_codes.csv)",
            "passed_validation": ("1 if the pipeline could parse exactly one valid code from the reply", "0/1"),
            "call_time": ("Time of the call (run dates assumed)", "YYYY-MM-DD HH:MM:SS"),
        },
    },
    "s2_rag_chunks.csv": {
        "description": "One row per chunk of the RAG knowledge base built from an earlier qualitative study (16 transcripts).",
        "mimics": "Chunk table of a vector database used for retrieval-augmented generation (Figure 2, p. 48; p. 64)",
        "unit": "transcript chunk",
        "key": ["chunk_id"],
        "columns": {
            "chunk_id": "Chunk key (referenced in s2_llm_calls.rag_chunk_ids)",
            "transcript_id": "Transcript (respondent) of the earlier qualitative study",
            "chunk_no": ("Position of the chunk in the transcript", "1, 2, ..."),
            "topic_code": "Main topic of the chunk (categories paraphrased from p. 64)",
            "n_tokens": ("Length of the chunk", "tokens"),
            "snippet": "Placeholder text (obviously synthetic; the real chunks are interview text)",
        },
    },
    "s2_answer_codes.csv": {
        "description": "Value labels: what each answer code means in the questionnaire and in the LLM prompt.",
        "mimics": "Survey data map / prompt answer-format specification (pp. 47, 58; Table 14)",
        "unit": "instrument x question x code",
        "key": ["instrument", "question_id", "code"],
        "columns": {
            "instrument": ("Where the code is used", "questionnaire / llm_prompt"),
            "question_id": ("Question or scale (att applies to att1-att7)", "pl, like, uniq, att, freq, petfood_role, "
                            "concept_interest, education, income_bracket"),
            "code": ("Answer code", "integer"),
            "label": "Meaning of the code (anchors of pl/like/uniq and the income/education schemes are assumed)",
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    files = build(r)
    decimals = {"s1_interview_sentences.csv": 3}
    for name, df in files.items():
        ms.save_csv(df, DATA_DIR, name, decimals=decimals.get(name, 2))
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
