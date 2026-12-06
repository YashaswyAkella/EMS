"""
Synthetic raw data for:
    Chandy, R. K., & Tellis, G. J. (1998), "Organizing for Radical Product Innovation:
    The Overlooked Role of Willingness to Cannibalize," Journal of Marketing Research,
    35(4), 474-487.

What the methodology section describes (paraphrased; printed page numbers of the article):
    - A mail survey of senior managers responsible for innovation in strategic business
      units (SBUs) of three high-tech industries (computer hardware, photonics,
      telecommunications). SBUs were drawn by stratified random sampling on corporate
      size (four employee bands, roughly a quarter of the frame each). Pre-survey phone
      calls, a $1 incentive and two reminder letters (the second by priority mail with a
      fresh questionnaire) were used (p. 479). 504 SBUs were mailed, 21 questionnaires
      came back undeliverable, 194 completed surveys arrived within four weeks (p. 481).
          -> data/mailing_log.csv        (one row per SBU mailed)
    - One questionnaire per responding SBU (a single key informant) with the item-level
      answers to every scale in the Appendix (pp. 485-486), the write-in questions that
      anchor the specialized-investment items (p. 480 and footnote 2) and the size
      questions in footnote 5 (p. 481). Two outliers were deleted, leaving 192 SBUs
      (footnote 4, p. 481); 130 of them took part in the preceding technology (p. 482).
          -> data/survey_responses.csv   (one row per questionnaire received)

The paper reports no fieldwork dates, industry shares, item-level distributions,
or how outliers and item nonresponse were handled; those parts are assumed and are
listed in README section 5.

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

TITLE = "Chandy & Tellis (1998), Organizing for Radical Product Innovation"
SEED = 20270401  # any fixed integer; keeps the data identical on every run
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants taken from the paper (printed page numbers)
# --------------------------------------------------------------------------- #
N_MAILED = 504          # p. 481: surveys mailed to 504 SBUs
N_UNDELIVERABLE = 21    # p. 481: wrong address, addressee left, or company closed
N_COMPLETED = 194       # p. 481: completed surveys four weeks after the first mailing
N_OUTLIERS = 2          # p. 481, footnote 4: two outliers deleted
N_FINAL = 192           # p. 481, footnote 4; n of Tables 3, 5 and 6
N_INCUMBENT = 130       # p. 482 and Table 4: SBUs active in the preceding technology
INDUSTRIES = ["Computer hardware", "Photonics", "Telecommunications"]  # p. 479
SIZE_BANDS = {1: "fewer than 100", 2: "100-499", 3: "500-4,999", 4: "5,000 or more"}  # p. 479
CUTOFF_DAYS = 28        # p. 481: count taken four weeks after the first mailing

# Assumed (the paper is silent): fieldwork calendar, industry mix, extra returns
DATE_MAILED = pd.Timestamp("1997-02-10")
REMINDER1_DAY, REMINDER2_DAY = 10, 17
INDUSTRY_SHARES = [0.38, 0.26, 0.36]
N_INCOMPLETE = 4        # questionnaires returned blank or half-filled (not "completed")
N_DUPLICATE = 2         # SBUs that returned the original and the replacement copy

# --------------------------------------------------------------------------- #
# 2. Scales (Appendix, pp. 485-486). Items are numbered as in the Appendix.
#    "starred" = marked with an asterisk (reverse coded) in the Appendix.
#    "negative" = items whose wording runs against the construct; WTC items 3 and 5
#    read negatively but carry no asterisk in the printed Appendix (a quirk students
#    should catch). Only "negative" drives the coding; "starred" and "target" (the
#    Appendix mean / SD of each summed scale) are kept for reference and verification.
# --------------------------------------------------------------------------- #
SCALES = {
    "rpi": {"k": 2, "starred": [1, 2], "negative": [1, 2], "target": (8.68, 3.09)},
    "wtc": {"k": 8, "starred": [8], "negative": [3, 5, 8], "target": (34.99, 8.15)},
    "si": {"k": 11, "starred": [], "negative": [], "target": (26.77, 15.21)},
    "ia": {"k": 4, "starred": [1, 2, 3, 4], "negative": [1, 2, 3, 4], "target": (17.66, 6.37)},
    "ic": {"k": 2, "starred": [2], "negative": [2], "target": (8.44, 2.39)},
    "pci": {"k": 5, "starred": [], "negative": [], "target": (25.14, 5.79)},
    "fmf": {"k": 4, "starred": [3], "negative": [3], "target": (16.91, 4.35)},
}

# --------------------------------------------------------------------------- #
# 3. Data-generating process (assumed values, tuned so that the summed indices
#    reproduce Table 2 and the signs of Tables 3-6; see README section 5).
#    Latent variables are standardised "true scores" at the SBU level.
# --------------------------------------------------------------------------- #
DGP = {
    # correlations of internal markets, champion influence, future focus with size
    "rho_size": [0.07, -0.08, -0.03],
    # correlations among internal markets, champion influence, future-market focus
    "corr_exo": [[1.00, 0.30, 0.24], [0.30, 1.00, 0.57], [0.24, 0.57, 1.00]],
    # incumbency (participation in the preceding technology) rises with size
    "inc_size_slope": 0.7,
    # specialised-investment factor of incumbents
    "si_on": {"im": -0.14, "pci": 0.20, "fmf": -0.41, "size": 0.12},
    # willingness to cannibalise: specialised investments bite only for incumbents
    # ("si_inc"); incumbents sit somewhat higher at given organisational factors
    # ("inc"), which dilutes the pooled effect (Table 3 vs Table 4)
    "wtc_on": {"im": 0.24, "pci": 0.25, "fmf": 0.43, "si_inc": -0.22, "inc": 0.34},
    # radical product innovation: willingness to cannibalise plus direct effects of
    # champion influence and future-market focus (Table 6); size has no effect
    "rpi_on": {"wtc": 0.35, "pci": 0.24, "fmf": 0.35, "im": -0.04, "size": 0.00},
}

# Measurement: (loading, construct-direction mean, spread) of each item of a scale
MEAS = {
    "rpi": (0.78, 4.38, 1.95),
    "wtc": (0.67, 4.40, 1.44),
    "ia": (0.83, 4.47, 2.22),
    "ic": (0.74, 4.18, 1.36),
    "pci": (0.71, 5.12, 1.64),
    "fmf": (0.63, 4.23, 1.55),
}
SI_MEAS = {"inc": (0.72, 2.48, 3.05), "non": (0.50, 1.20, 0.80)}
IM_LOAD = {"ia": 0.88, "ic": 0.62}            # second-order factor loadings
COUNT_MEAS = (0.95, 0.474, 0.51)               # loading, log-mean intercept, slope
# loading and N(0,1) thresholds giving cumulative shares .22/.37/.52/.66/.79 for bands 1-5
ORD_MEAS = (0.72, [-0.7722, -0.3319, 0.0502, 0.4125, 0.8064])


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _std(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, float)
    return (x - x.mean()) / x.std()


def _residualise(e: np.ndarray, X: np.ndarray) -> np.ndarray:
    """In-sample residual of e on [1, X], rescaled to unit variance."""
    Z = np.column_stack([np.ones(len(e)), X])
    beta, *_ = np.linalg.lstsq(Z, e, rcond=None)
    res = e - Z @ beta
    return res / res.std()


def _conditional_normals(r, s, rho_s, corr, exact):
    """k standard normals with correlation `corr` among themselves and `rho_s` with the
    standardised vector s. With exact=True the sample moments equal the targets."""
    n, rho_s, corr = len(s), np.asarray(rho_s, float), np.asarray(corr, float)
    k = len(rho_s)
    L = np.linalg.cholesky(corr - np.outer(rho_s, rho_s))
    E = r.normal(size=(n, k))
    if exact:
        Z = np.column_stack([np.ones(n), s])
        B, *_ = np.linalg.lstsq(Z, E, rcond=None)
        E = E - Z @ B
        C = np.cov(E, rowvar=False, bias=True)
        E = E @ np.linalg.inv(np.linalg.cholesky(C)).T
    return np.outer(s, rho_s) + E @ L.T


def _add_noise_to_unit_var(r, systematic, X, exact):
    e = r.normal(size=len(systematic))
    if exact:
        e = _residualise(e, X)
    return systematic + np.sqrt(max(1e-6, 1 - systematic.var())) * e


def _poisson_inv(u: np.ndarray, lam: np.ndarray) -> np.ndarray:
    """Poisson draws by inverting the CDF at uniforms u. Unlike Generator.poisson this
    uses exactly one uniform per draw, so tuning the DGP does not shift later draws."""
    k = np.zeros(len(u), int)
    p = np.exp(-lam)
    cdf = p.copy()
    for j in range(1, 500):
        above = u > cdf
        if not above.any():
            break
        k[above] += 1
        p = p * lam / j
        cdf = cdf + p
    return k


def _items(r, z, k, loading, mean, spread):
    """Answers in construct direction (1..7, 7 = most of the construct)."""
    e = r.normal(size=(len(z), k))
    cont = mean + spread * (loading * np.asarray(z)[:, None] + np.sqrt(1 - loading**2) * e)
    return np.clip(np.rint(cont), 1, 7).astype(int)


def _as_circled(values: np.ndarray, negative: list[int]) -> np.ndarray:
    """Convert construct-direction answers to the codes circled on the form
    (1 = strongly agree ... 7 = strongly disagree). For an item worded in the
    construct's direction the circled code is 8 - value; for a negatively worded item
    agreement means *less* of the construct, so the circled code equals the value."""
    out = 8 - values
    for j in negative:
        out[:, j - 1] = values[:, j - 1]
    return out


# --------------------------------------------------------------------------- #
# 4. SBU-level simulation (used for the survey file; importable for calibration)
# --------------------------------------------------------------------------- #
def size_from_stratum(r: np.random.Generator, stratum: np.ndarray) -> dict:
    """Corporate employees within the sampling band, SBU share, SBU sales."""
    n = len(stratum)
    lo = np.array([np.nan, 8, 100, 500, 5000])[stratum]
    hi = np.array([np.nan, 99, 499, 4999, 120000])[stratum]
    corp = np.exp(r.uniform(np.log(lo), np.log(hi + 1)))
    share = np.where(
        stratum == 1,
        np.where(r.random(n) < 0.7, 1.0, r.uniform(0.4, 1.0, n)),
        np.where(
            stratum == 2,
            r.uniform(0.3, 1.0, n),
            np.where(stratum == 3, r.uniform(0.08, 0.7, n), np.exp(r.uniform(np.log(0.005), np.log(0.2), n))),
        ),
    )
    sbu_emp = np.maximum(5, corp * share)
    sales = sbu_emp * np.exp(r.normal(np.log(0.19), 0.45, n))  # USD millions
    return {"corp_emp": corp, "sbu_emp": sbu_emp, "sales": sales}


def simulate_sbus(r: np.random.Generator, stratum: np.ndarray, n_incumbent: int | None, exact: bool,
                  dgp: dict = DGP) -> pd.DataFrame:
    """Latent constructs and construct-direction item answers for len(stratum) SBUs."""
    n = len(stratum)
    sz = size_from_stratum(r, stratum)
    size_z = _std(np.log(sz["sbu_emp"]))

    im, pci, fmf = _conditional_normals(r, size_z, dgp["rho_size"], dgp["corr_exo"], exact).T

    score = dgp["inc_size_slope"] * size_z + r.logistic(size=n)
    k = n_incumbent if n_incumbent is not None else int(round(N_INCUMBENT / N_FINAL * n))
    inc = np.zeros(n, int)
    inc[np.argsort(-score)[:k]] = 1

    c = dgp["si_on"]
    w = _add_noise_to_unit_var(
        r, c["im"] * im + c["pci"] * pci + c["fmf"] * fmf + c["size"] * size_z,
        np.column_stack([im, pci, fmf, size_z]), exact,
    )
    b = dgp["wtc_on"]
    wtc = _add_noise_to_unit_var(
        r, b["im"] * im + b["pci"] * pci + b["fmf"] * fmf + b["si_inc"] * inc * w + b["inc"] * (inc - inc.mean()),
        np.column_stack([im, pci, fmf, inc * w, inc]), exact,
    )
    g = dgp["rpi_on"]
    rpi = _add_noise_to_unit_var(
        r, g["wtc"] * wtc + g["pci"] * pci + g["fmf"] * fmf + g["im"] * im + g["size"] * size_z,
        np.column_stack([wtc, pci, fmf, im, size_z]), exact,
    )

    out = {"inc": inc, "lat_im": im, "lat_pci": pci, "lat_fmf": fmf, "lat_wtc": wtc, "lat_rpi": rpi,
           "lat_si": w, "size_z": size_z, "corp_emp": sz["corp_emp"], "sbu_emp": sz["sbu_emp"],
           "sales": sz["sales"]}

    # --- radical product innovation: two Likert items, a count and an ordinal band
    lam, mu, sp = MEAS["rpi"]
    vals = {"rpi": _items(r, rpi, 2, lam, mu, sp)}
    lc, a, cc = COUNT_MEAS
    v = lc * rpi + np.sqrt(1 - lc**2) * r.normal(size=n)
    out["rpi_3_count"] = _poisson_inv(r.random(n), np.exp(a + cc * v))
    lo_, cuts = ORD_MEAS
    v = lo_ * rpi + np.sqrt(1 - lo_**2) * r.normal(size=n)
    out["rpi_4_salescat"] = np.digitize(v, cuts) + 1

    # --- multi-item Likert scales
    lam, mu, sp = MEAS["wtc"]
    vals["wtc"] = _items(r, wtc, 8, lam, mu, sp)
    lam, mu, sp = MEAS["pci"]
    vals["pci"] = _items(r, pci, 5, lam, mu, sp)
    lam, mu, sp = MEAS["fmf"]
    vals["fmf"] = _items(r, fmf, 4, lam, mu, sp)
    ia_true = IM_LOAD["ia"] * im + np.sqrt(1 - IM_LOAD["ia"] ** 2) * r.normal(size=n)
    ic_true = IM_LOAD["ic"] * im + np.sqrt(1 - IM_LOAD["ic"] ** 2) * r.normal(size=n)
    lam, mu, sp = MEAS["ia"]
    vals["ia"] = _items(r, ia_true, 4, lam, mu, sp)
    lam, mu, sp = MEAS["ic"]
    vals["ic"] = _items(r, ic_true, 2, lam, mu, sp)

    # --- specialised investments: incumbents answer about assets they own; SBUs that
    #     never sold the old technology mostly disagree (floor effect)
    (l1, m1, s1), (l0, m0, s0) = SI_MEAS["inc"], SI_MEAS["non"]
    e = r.normal(size=(n, 11))
    w0 = r.normal(size=n)
    cont = np.where(
        inc[:, None] == 1,
        m1 + s1 * (l1 * w[:, None] + np.sqrt(1 - l1**2) * e),
        m0 + s0 * (l0 * w0[:, None] + np.sqrt(1 - l0**2) * e),
    )
    vals["si"] = np.clip(np.rint(cont), 1, 7).astype(int)

    for scale, v in vals.items():
        circled = _as_circled(v, SCALES[scale]["negative"])
        for j in range(v.shape[1]):
            out[f"{scale}_{j + 1}"] = circled[:, j]
    return pd.DataFrame(out)


# --------------------------------------------------------------------------- #
# 5. Raw files
# --------------------------------------------------------------------------- #
INNOVATIONS = {  # (named radical innovation variants, preceding technology variants)
    "Computer hardware": [
        (["DVD-ROM drive", "DVD drives", "dvd rom"], ["CD-ROM drive", "CD-ROM", "cd rom drives"]),
        (["flat panel LCD monitor", "LCD flat-panel displays"], ["CRT monitors", "cathode ray tube display"]),
        (["flash memory cards", "flash card storage"], ["floppy disk", "floppy diskettes"]),
        (["RAID disk arrays", "RAID storage"], ["single large disk drives", "SLED disk drives"]),
        (["USB peripherals", "universal serial bus devices"], ["serial and parallel ports", "RS-232 ports"]),
    ],
    "Photonics": [
        (["erbium-doped fiber amplifier", "EDFA", "optical amplifiers (EDFA)"], ["electronic regenerators", "opto-electronic repeaters"]),
        (["dense WDM systems", "DWDM", "wavelength division multiplexing"], ["single-wavelength transmission", "single channel systems"]),
        (["VCSEL", "vertical cavity surface emitting lasers"], ["edge-emitting lasers", "edge emitting laser diodes"]),
        (["CCD digital imaging sensors", "digital image sensors"], ["photographic film", "film-based imaging"]),
        (["fiber Bragg gratings", "FBG filters"], ["thin-film filters", "dielectric thin film filters"]),
    ],
    "Telecommunications": [
        (["digital cellular handsets", "digital cellular (CDMA/TDMA)"], ["analog cellular handsets", "analog cellular"]),
        (["ADSL modems", "DSL"], ["analog voiceband modems", "dial-up modems"]),
        (["ATM switches", "ATM switching"], ["circuit switches", "TDM circuit switching"]),
        (["voice over IP gateways", "VoIP"], ["PBX systems", "PBX"]),
        (["SONET rings", "SONET/SDH transport"], ["asynchronous multiplexers", "asynchronous (DS3) multiplexing"]),
    ],
}


def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    # ---- sampling frame and mailing outcomes --------------------------------
    sbu_id = np.array(ms.ids("SBU", N_MAILED))
    stratum = r.permutation(np.repeat([1, 2, 3, 4], N_MAILED // 4))
    industry = r.choice(INDUSTRIES, size=N_MAILED, p=INDUSTRY_SHARES)

    # undeliverable (small firms more often closed or moved)
    p_undel = np.array([0, 0.07, 0.04, 0.035, 0.025])[stratum]
    undel = np.zeros(N_MAILED, bool)
    undel[r.choice(N_MAILED, N_UNDELIVERABLE, replace=False, p=p_undel / p_undel.sum())] = True
    reasons = np.array(["wrong address"] * 9 + ["addressee left company"] * 8 + ["company out of business"] * 4)
    undel_reason = np.full(N_MAILED, "", dtype=object)
    undel_idx = np.flatnonzero(undel)
    # out-of-business returns go to the smallest firms first
    order = undel_idx[np.argsort(stratum[undel_idx] + r.random(len(undel_idx)))]
    undel_reason[order] = np.concatenate([reasons[-4:], r.permutation(reasons[:-4])])

    # response among delivered SBUs (assumed: slightly lower for the largest band)
    delivered = np.flatnonzero(~undel)
    p_resp = np.array([0, 0.44, 0.42, 0.40, 0.35])[stratum[delivered]]
    responders = r.choice(delivered, N_COMPLETED + N_INCOMPLETE, replace=False, p=p_resp / p_resp.sum())
    completed = responders[:N_COMPLETED]
    incomplete = responders[N_COMPLETED:]

    # day of receipt (0 = mailing day); three waves around the two reminders
    def receipt_days(m):
        wave = r.choice(3, size=m, p=[0.45, 0.30, 0.25])
        lo = np.array([3, REMINDER1_DAY + 1, REMINDER2_DAY + 1])[wave]
        hi = np.array([REMINDER1_DAY, REMINDER2_DAY, CUTOFF_DAYS])[wave]
        return r.integers(lo, hi + 1)

    day = np.full(N_MAILED, np.nan)
    day[responders] = receipt_days(len(responders))

    # ---- SBUs that returned a usable questionnaire --------------------------
    # 192 analysis SBUs (exact latent moments) + 2 outliers + 4 incomplete returns
    final_idx = completed[:N_FINAL]
    outlier_idx = completed[N_FINAL:]
    sim_final = simulate_sbus(r, stratum[final_idx], N_INCUMBENT, exact=True)
    sim_extra = simulate_sbus(r, stratum[np.concatenate([outlier_idx, incomplete])], None, exact=False)
    sim = pd.concat([sim_final, sim_extra], ignore_index=True)
    sim["row"] = np.concatenate([final_idx, outlier_idx, incomplete])

    # outliers: respondents who counted every new product as radical (assumed reason)
    sim.loc[N_FINAL:N_FINAL + N_OUTLIERS - 1, "rpi_3_count"] = [35, 60]
    sim.loc[N_FINAL:N_FINAL + N_OUTLIERS - 1, "rpi_4_salescat"] = [6, 6]

    item_cols = [f"{s}_{j}" for s in SCALES for j in range(1, SCALES[s]["k"] + 1)]
    n_sim = len(sim)

    # respondent position (p. 479: most at director or vice-president level)
    position = r.choice(
        ["Vice president", "Director", "Manager", "President / CEO / general manager", "Other"],
        size=n_sim, p=[0.36, 0.31, 0.17, 0.11, 0.05],
    )

    # write-in innovation the SI items refer to (p. 480; footnote 2)
    named, preceding = [], []
    for i in range(n_sim):
        ind = industry[sim.loc[i, "row"]]
        pairs = INNOVATIONS[ind]
        a, b = pairs[r.integers(len(pairs))]
        named.append(a[r.integers(len(a))])
        preceding.append(b[r.integers(len(b))])
    no_radical = (r.random(n_sim) < 0.05).astype(int)

    # size questions (footnote 5): corporate band (self-report), SBU employees, SBU sales
    corp_cat = stratum[sim["row"].to_numpy()].copy()
    flip = r.random(n_sim) < 0.05  # list band out of date for a few SBUs
    corp_cat = np.where(flip, np.clip(corp_cat + r.choice([-1, 1], n_sim), 1, 4), corp_cat)
    emp = sim["sbu_emp"].to_numpy()
    emp_rep = np.where(emp < 100, np.rint(emp), np.where(emp < 1000, np.rint(emp / 10) * 10, np.rint(emp / 50) * 50))
    sales_rep = np.round(sim["sales"].to_numpy(), 1)

    survey = pd.DataFrame(
        {
            "sbu_id": sbu_id[sim["row"]],
            "date_received": [str((DATE_MAILED + pd.Timedelta(days=int(d))).date()) for d in day[sim["row"]]],
            "form_version": np.where(
                (day[sim["row"]] > REMINDER2_DAY) & (r.random(n_sim) < 0.7), "replacement (2nd reminder)", "original"
            ),
            "entry_note": "",
            "resp_position": position,
            "rpi_1": sim["rpi_1"], "rpi_2": sim["rpi_2"],
            "rpi_3_count": sim["rpi_3_count"].astype(float),
            "rpi_4_salescat": sim["rpi_4_salescat"].astype(float),
            "no_radical_in_industry": no_radical.astype(float),
            "radical_innovation_named": named,
            "preceding_technology_named": preceding,
            "sbu_in_preceding_tech": np.where(sim["inc"] == 1, 1.0, 2.0),
        }
    )
    for c in item_cols:
        if not c.startswith("rpi_"):
            survey[c] = sim[c].astype(float)
    survey["corp_employees_cat"] = corp_cat.astype(float)
    survey["sbu_employees"] = emp_rep
    survey["sbu_sales_musd"] = sales_rep
    for c in ["rpi_1", "rpi_2"]:
        survey[c] = survey[c].astype(float)

    # item nonresponse (MCAR) in completed forms; write-in sales most often skipped
    likert = item_cols  # all 7-point items (the count and band items are handled below)
    comp = np.arange(N_COMPLETED)
    mask = r.random((N_COMPLETED, len(likert))) < 0.004
    vals = survey.loc[comp, likert].to_numpy(float)
    vals[mask] = np.nan
    survey.loc[comp, likert] = vals
    for c, rate in [("rpi_3_count", 0.01), ("sbu_sales_musd", 0.12)]:
        m = r.random(N_FINAL) < rate  # never blank the two outlying answers
        survey.loc[np.flatnonzero(m), c] = np.nan

    # incomplete returns: two answered only the first page, two came back blank
    inc_rows = np.arange(N_COMPLETED, N_COMPLETED + N_INCOMPLETE)
    later = [c for c in survey.columns if c.split("_")[0] in ("wtc", "si", "ia", "ic", "pci", "fmf")]
    later += ["corp_employees_cat", "sbu_employees", "sbu_sales_musd", "sbu_in_preceding_tech"]
    survey.loc[inc_rows[:2], later] = np.nan
    survey.loc[inc_rows[:2], "entry_note"] = "pages 2-6 left blank"
    blank = [c for c in survey.columns if c not in ("sbu_id", "date_received", "form_version", "entry_note")]
    survey.loc[inc_rows[2:], blank] = np.nan
    survey.loc[inc_rows[2:], ["radical_innovation_named", "preceding_technology_named", "resp_position"]] = ""
    survey.loc[inc_rows[2], "entry_note"] = "returned blank: company policy on surveys"
    survey.loc[inc_rows[3], "entry_note"] = "returned blank, no reason given"

    # duplicates: two late respondents returned the original and the replacement copy
    late = np.flatnonzero((day[final_idx] > REMINDER2_DAY) & (day[final_idx] <= CUTOFF_DAYS - 6))
    dup_src = r.choice(late, N_DUPLICATE, replace=False)
    dups = survey.loc[dup_src].copy()
    survey.loc[dup_src, "form_version"] = "original"
    dups["form_version"] = "replacement (2nd reminder)"
    dups["date_received"] = [
        str((pd.Timestamp(d) + pd.Timedelta(days=int(r.integers(3, 6)))).date()) for d in dups["date_received"]
    ]
    for c in likert:  # the same person filled in the form again: a few answers move by one point
        ch = r.random(N_DUPLICATE) < 0.2
        dups.loc[ch, c] = np.clip(dups.loc[ch, c] + r.choice([-1, 1], ch.sum()), 1, 7)
    survey = pd.concat([survey, dups], ignore_index=True)

    # data-entry order = order of receipt
    survey = survey.sort_values(["date_received", "sbu_id"], kind="mergesort").reset_index(drop=True)
    survey.insert(0, "form_id", ms.ids("F", len(survey)))
    int_cols = likert + ["rpi_3_count", "rpi_4_salescat", "no_radical_in_industry", "sbu_in_preceding_tech",
                         "corp_employees_cat", "sbu_employees"]
    for c in int_cols:  # whole numbers, blank when not answered
        survey[c] = pd.to_numeric(survey[c]).round().astype("Int64")

    # ---- mailing log ---------------------------------------------------------
    rem1 = np.where(~undel & ~(day <= REMINDER1_DAY), str((DATE_MAILED + pd.Timedelta(days=REMINDER1_DAY)).date()), "")
    rem2 = np.where(~undel & ~(day <= REMINDER2_DAY), str((DATE_MAILED + pd.Timedelta(days=REMINDER2_DAY)).date()), "")
    mailing = pd.DataFrame(
        {
            "sbu_id": sbu_id,
            "industry": industry,
            "size_stratum": stratum,
            "date_mailed": str(DATE_MAILED.date()),
            "undeliverable_reason": undel_reason,
            "reminder1_date": rem1,
            "reminder2_priority_date": rem2,
        }
    )
    return {"mailing_log.csv": mailing, "survey_responses.csv": survey}


# --------------------------------------------------------------------------- #
# 6. Codebook (items paraphrased; exact wording in the paper's Appendix, pp. 485-486)
# --------------------------------------------------------------------------- #
LIKERT = "1 = strongly agree ... 7 = strongly disagree (code circled on the form)"
BANDS = "; ".join(f"{k} = {v}" for k, v in SIZE_BANDS.items())
STAR = " Marked with an asterisk (reverse coded) in the Appendix."
NEG_NOSTAR = " Worded against the construct, but carries no asterisk in the Appendix."


def _likert_cols(prefix: str, texts: list[str]) -> dict:
    return {f"{prefix}_{j}": (t, LIKERT) for j, t in enumerate(texts, start=1)}


SURVEY_COLUMNS = {
    "form_id": "Questionnaire serial number assigned at data entry, in order of receipt (unique key)",
    "sbu_id": "Synthetic SBU identifier; links to mailing_log.csv (not unique here: see README section 4)",
    "date_received": ("Date the returned questionnaire was logged", "YYYY-MM-DD"),
    "form_version": ("Copy of the questionnaire that came back", "original / replacement (2nd reminder)"),
    "entry_note": "Data-entry clerk's remark about the returned form (blank if none)",
    "resp_position": "Informant's job level as written on the form (blank if not given)",
    "rpi_1": ("Radical innovation, Likert item 1: the SBU seldom launches products that are radically different "
              "from existing ones." + STAR, LIKERT),
    "rpi_2": ("Radical innovation, Likert item 2: the SBU trails others in launching radical products." + STAR,
              LIKERT),
    "rpi_3_count": ("Radical innovation, numeric item: write-in number of radical product innovations the SBU "
                    "introduced in the last three years", "count"),
    "rpi_4_salescat": ("Radical innovation, ordinal item: share of SBU sales coming from radical innovations "
                       "introduced in the last three years",
                       "1 = under 1%; 2 = 1-5%; 3 = 5-10%; 4 = 10-20%; 5 = 20-30%; 6 = over 30% (edges as printed)"),
    "no_radical_in_industry": ("Box ticked when the informant saw no radical innovation in the industry in the last "
                               "three years and described the closest product instead (footnote 2)",
                               "1 = ticked, 0 = not ticked"),
    "radical_innovation_named": "Write-in: most radical product innovation introduced in the industry in the last "
                                "three years (free text as written)",
    "preceding_technology_named": "Write-in: established technology that this innovation followed; the si_* items "
                                  "refer to it (free text as written)",
    "sbu_in_preceding_tech": ("Did the SBU sell products based on that established technology? (wording assumed; "
                              "identifies incumbent SBUs)", "1 = yes, 2 = no"),
    **_likert_cols("wtc", [
        "Willingness to cannibalize 1: the SBU can readily reorganise around what a new product needs.",
        "Willingness to cannibalize 2: the SBU backs projects even if they may eat into sales of current products.",
        "Willingness to cannibalize 3: hard for us to alter set procedures to suit a new product." + NEG_NOSTAR,
        "Willingness to cannibalize 4: the SBU readily trades one set of capabilities for another to adopt a new "
        "technology.",
        "Willingness to cannibalize 5: we tend to resist new technologies that would make our plants obsolete."
        + NEG_NOSTAR,
        "Willingness to cannibalize 6: we readily give up sales of existing products to grow new-product sales.",
        "Willingness to cannibalize 7: we can readily change how we carry out tasks to suit a new product.",
        "Willingness to cannibalize 8: the SBU would not push hard on a new technology that devalues existing "
        "investments." + STAR,
    ]),
    **_likert_cols("si", [
        "Specialized investments 1: moving to the new technology means writing off much of our investment in the "
        "established one.",
        "Specialized investments 2: investments made in the established technology are hard to redeploy to the "
        "new one.",
        "Specialized investments 3: many of our manufacturing skills do not carry over to the new technology.",
        "Specialized investments 4: our present marketing capabilities are of little use for products based on "
        "the new technology.",
        "Specialized investments 5: we have large investments in facilities dedicated to the established "
        "technology.",
        "Specialized investments 6: much of our asset base would be worth little outside the established "
        "technology.",
        "Specialized investments 7: much of our technical know-how does not transfer to the new technology.",
        "Specialized investments 8: many current operating procedures do not apply in the new technology.",
        "Specialized investments 9: succeeding in the new technology requires big changes in how we do many tasks.",
        "Specialized investments 10: we would have to substantially reinvent the SBU to succeed in the new "
        "technology.",
        "Specialized investments 11: we would have to retrain or let go of staff to succeed in the new technology.",
    ]),
    **_likert_cols("ia", [
        "Internal autonomy 1: the corporate office has far more say than SBU managers over the SBU's product "
        "strategy." + STAR,
        "Internal autonomy 2: few strategic moves can be made in the SBU without corporate sign-off." + STAR,
        "Internal autonomy 3: even minor product-strategy questions go up to corporate for a final answer." + STAR,
        "Internal autonomy 4: every new-product decision needs corporate approval." + STAR,
    ]),
    **_likert_cols("ic", [
        "Internal competition 1: the SBU may enter markets that other SBUs of the company already serve.",
        "Internal competition 2: in strategic decisions the SBU must avoid taking customers from sister SBUs."
        + STAR,
    ]),
    **_likert_cols("pci", [
        "Product champion influence 1: product champions play a big role in this SBU.",
        "Product champion influence 2: senior managers here strongly back people who champion radical product "
        "ideas.",
        "Product champion influence 3: what product champions do visibly shapes product development here.",
        "Product champion influence 4: top managers here are often the keenest champions of radical ideas.",
        "Product champion influence 5: product champions carry a lot of weight in this SBU.",
    ]),
    **_likert_cols("fmf", [
        "Future-market focus 1: the SBU puts more weight on future customers than on current ones.",
        "Future-market focus 2: our market research targets customers' future needs more than their current needs.",
        "Future-market focus 3: we are slow to notice fundamental shifts in our industry." + STAR,
        "Future-market focus 4: the SBU looks to the future more than to the present.",
    ]),
    "corp_employees_cat": ("Employees of the whole company, tick-box band (footnote 5; same bands as the sampling "
                           "strata)", BANDS),
    "sbu_employees": ("Write-in: number of employees in the SBU, as written (large numbers are rounded by the "
                      "informant)", "persons"),
    "sbu_sales_musd": ("Write-in: SBU dollar sales in the last year (footnote 5); often left blank", "USD millions"),
}

CODEBOOK = {
    "mailing_log.csv": {
        "description": "One row per SBU in the mailed sample: sampling information and mailing outcomes.",
        "mimics": "Researchers' sampling frame and mail-survey tracking log",
        "unit": "SBU mailed",
        "key": ["sbu_id"],
        "columns": {
            "sbu_id": "Synthetic SBU identifier (links to survey_responses.csv)",
            "industry": ("Industry list the SBU was drawn from", "Computer hardware / Photonics / Telecommunications"),
            "size_stratum": ("Corporate-size sampling stratum taken from the list (employees of the whole company)",
                             BANDS),
            "date_mailed": ("Date of the first mailing (calendar assumed)", "YYYY-MM-DD"),
            "undeliverable_reason": ("Why the questionnaire came back undelivered; blank if delivered",
                                     "wrong address / addressee left company / company out of business"),
            "reminder1_date": ("First reminder letter sent; blank if a form had already arrived or the address was "
                               "undeliverable", "YYYY-MM-DD"),
            "reminder2_priority_date": ("Second reminder, by priority mail with a fresh questionnaire; blank if a "
                                        "form had already arrived or the address was undeliverable", "YYYY-MM-DD"),
        },
    },
    "survey_responses.csv": {
        "description": ("One row per questionnaire received (completed, incomplete, or a second copy from the same "
                        "SBU), with answers as circled on the form."),
        "mimics": "Keyed-in mail questionnaire answered by one senior manager per SBU",
        "unit": "returned questionnaire",
        "key": ["form_id"],
        "columns": SURVEY_COLUMNS,
    },
}


def main() -> None:
    r = ms.rng(SEED)
    for name, df in build(r).items():
        ms.save_csv(df, DATA_DIR, name, decimals=2)
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
