"""
Synthetic raw data for

    Rust, R. T., Lemon, K. N., & Zeithaml, V. A. (2004). Return on marketing: Using
    customer equity to focus marketing strategy. Journal of Marketing, 68(1), 109-127.

The paper's illustration (pp. 117-122, Appendix B) rests on a consumer survey:
three random samples recruited by a research firm in two north-eastern US
communities, one paper-and-pencil questionnaire per respondent covering one or
two industries (airlines, electronics stores, facial tissues, grocery, rental
cars), plus secondary and management inputs (population, margins, discount
rate, horizon, market shares, the cost of four marketing investments). The raw
files below mimic what the researchers would have held before any cleaning,
mean substitution, centring, principal components or CLV calculation:

    recruitment_contacts.csv   screening outcome of every person approached (p. 117)
    respondents.csv            one completed questionnaire per row: admin + demographics
    purchase_behaviour.csv     respondent x industry: last brand (Q1), spend (Q3),
                               frequency (Q4) and the relationship items, which were
                               asked about the most recent brand only (p. 117)
    brand_ratings.csv          respondent x industry x brand: stated next-purchase
                               probability (Q2) and the value/brand driver ratings;
                               airlines also rate three quality sub-drivers (ASSUMED)
    questionnaire_items.csv    the questionnaire, item by item (wording paraphrased)
    response_options.csv       answer categories of the spend and frequency questions
    market_inputs.csv          population and usage statistics per industry (p. 120)
    brand_inputs.csv           margins, discount rate, horizon, actual market shares
    investment_scenarios.csv   the four expenditures evaluated in Table 5 (inputs only)

Brands are pseudonymous (Airline_A ... Tissue_D); Airline_A plays the role of the
paper's focal airline. Run `python generate.py`; it writes data/*.csv,
data/codebook.csv and DATA_DICTIONARY.md next to this file.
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

TITLE = "Rust, Lemon & Zeithaml (2004), Return on Marketing"
SEED = 20270106
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design facts stated in the paper
# --------------------------------------------------------------------------- #
# p. 117: three random samples; counts of people approached, eligible,
# cooperating, disqualified and completed.
SAMPLES = {
    "S1": dict(community="city", industries=("electronics_stores", "rental_cars"),
               approached=246, eligible=153, cooperated=144, disqualified=7, completed=137,
               nq_income=15),
    "S2": dict(community="city", industries=("grocery", "facial_tissues"),
               approached=177, eligible=124, cooperated=122, disqualified=4, completed=118,
               nq_income=28),
    "S3": dict(community="small_town", industries=("airlines",),
               approached=229, eligible=119, cooperated=105, disqualified=5, completed=100,
               nq_income=12),
}
# ASSUMED: how the ineligible split between the purchase and the income screen
# (nq_income above), session dates, recruitment mode shares, disqualification reasons.
SESSION_DATES = {
    "S1": ["1998-12-05", "1998-12-12", "1999-01-09", "1999-01-16"],
    "S2": ["1998-12-06", "1998-12-13", "1999-01-10", "1999-01-17"],
    "S3": ["1998-12-05", "1998-12-12", "1998-12-19", "1999-01-09", "1999-01-16"],
}
VERSION = {"S1": "A", "S2": "B", "S3": "C"}
# p. 117: demographics (small town ~20,000 people; city adjoins a larger city).
DEMOG = {
    "small_town": dict(age=47.0, age_sd=12.0, income=91.0, income_sd=38.0, educ=17.0),
    "city": dict(age=39.0, age_sd=11.5, income=70.0, income_sd=30.0, educ=16.8),
}

# Questionnaire items (wording is ours; Appendix B lists the airline items).
BRAND_ITEMS = ["v_quality", "v_price", "v_convenience", "b_ad_attention", "b_info_attention",
               "b_citizenship", "b_events", "b_ethics", "b_image_fit"]
REL_ITEMS = ["r_loyalty_invest", "r_preferential", "r_know_procedures", "r_knows_me",
             "r_recognised_special", "r_community", "r_trust"]
SUB_ITEMS = ["s_cabin", "s_ontime", "s_staff"]  # ASSUMED (p. 121 mentions a cabin item)

WORDING = {
    "v_quality": ("value", "Overall quality of the brand", "1 = very low quality, 5 = very high quality"),
    "v_price": ("value", "How competitive the brand's prices are", "1 = not at all competitive, 5 = very competitive"),
    "v_convenience": ("value", "The brand is there when and where I need it", "1 = strongly disagree, 5 = strongly agree"),
    "b_ad_attention": ("brand", "I tend to notice the brand's advertising in the media", "1 = strongly disagree, 5 = strongly agree"),
    "b_info_attention": ("brand", "I read the information the brand sends me", "1 = strongly disagree, 5 = strongly agree"),
    "b_citizenship": ("brand", "The brand has a reputation as a good corporate citizen", "1 = strongly disagree, 5 = strongly agree"),
    "b_events": ("brand", "The brand sponsors events in the community", "1 = strongly disagree, 5 = strongly agree"),
    "b_ethics": ("brand", "The brand treats its customers and staff ethically", "1 = strongly disagree, 5 = strongly agree"),
    "b_image_fit": ("brand", "The brand's image suits my personality", "1 = strongly disagree, 5 = strongly agree"),
    "r_loyalty_invest": ("relationship", "I have built up a lot in this brand's loyalty programme", "1 = strongly disagree, 5 = strongly agree"),
    "r_preferential": ("relationship", "Special treatment from the loyalty programme matters to me", "1 = strongly disagree, 5 = strongly agree"),
    "r_know_procedures": ("relationship", "I am familiar with how this brand does things", "1 = strongly disagree, 5 = strongly agree"),
    "r_knows_me": ("relationship", "This brand holds a lot of information about me", "1 = strongly disagree, 5 = strongly agree"),
    "r_recognised_special": ("relationship", "This brand treats me as a valued, special customer", "1 = strongly disagree, 5 = strongly agree"),
    "r_community": ("relationship", "I feel part of a community of this brand's customers", "1 = strongly disagree, 5 = strongly agree"),
    "r_trust": ("relationship", "I trust this brand a great deal", "1 = strongly disagree, 5 = strongly agree"),
    "s_cabin": ("subdriver", "Comfort of the passenger cabin (seat space, legroom)", "1 = very poor, 5 = excellent"),
    "s_ontime": ("subdriver", "Flights leave and arrive on time", "1 = very poor, 5 = excellent"),
    "s_staff": ("subdriver", "Courtesy and helpfulness of the airline's staff", "1 = very poor, 5 = excellent"),
}
TISSUE_WORDING = {  # tissues: relationship items re-worded for a packaged good (ASSUMED)
    "r_know_procedures": "I know this brand's product range well",
    "v_convenience": "The brand is easy to find where I shop",
}

# Table 4 (airlines): driver coefficients. The DGP uses them as per-rating-point
# effects (inertia: per unit of the 0/1 LAST dummy) -- an ASSUMPTION, because the
# paper does not say whether Table 4 is on the raw or the standardised scale.
COEF = {
    "airlines": dict(inertia=.849, v_quality=.441, v_price=.199, v_convenience=.609,
                     b_ad_attention=.421, b_info_attention=.638, b_citizenship=.340,
                     b_events=.170, b_ethics=.421, b_image_fit=.390,
                     r_loyalty_invest=.295, r_preferential=.280, r_know_procedures=.238,
                     r_knows_me=.249, r_recognised_special=.167, r_community=.151, r_trust=.203),
    # ASSUMED for the other four industries (the paper reports no driver tables for them)
    "electronics_stores": dict(inertia=.70, v_quality=.48, v_price=.42, v_convenience=.45,
                               b_ad_attention=.30, b_info_attention=.33, b_citizenship=.15,
                               b_events=.10, b_ethics=.24, b_image_fit=.30,
                               r_loyalty_invest=.20, r_preferential=.18, r_know_procedures=.15,
                               r_knows_me=.12, r_recognised_special=.12, r_trust=.25),
    "rental_cars": dict(inertia=.60, v_quality=.38, v_price=.55, v_convenience=.62,
                        b_ad_attention=.25, b_info_attention=.30, b_citizenship=.12,
                        b_events=.08, b_ethics=.22, b_image_fit=.20,
                        r_loyalty_invest=.30, r_preferential=.32, r_know_procedures=.20,
                        r_knows_me=.18, r_recognised_special=.15, r_trust=.22),
    "grocery": dict(inertia=.95, v_quality=.45, v_price=.40, v_convenience=.75,
                    b_ad_attention=.18, b_info_attention=.25, b_citizenship=.15,
                    b_events=.12, b_ethics=.20, b_image_fit=.28,
                    r_loyalty_invest=.18, r_preferential=.16, r_know_procedures=.25,
                    r_knows_me=.10, r_recognised_special=.12, r_community=.10, r_trust=.25),
    "facial_tissues": dict(inertia=1.10, v_quality=.50, v_price=.45, v_convenience=.30,
                           b_ad_attention=.50, b_info_attention=.25, b_citizenship=.12,
                           b_ethics=.15, b_image_fit=.30, r_know_procedures=.25, r_trust=.30),
}

# Latent structure of the ratings (ASSUMED; chosen so that a principal components
# analysis with an eigenvalue cutoff of .5 retains 11 factors for airlines with
# the grouping of Table 2: loyalty-programme items together, 'special' and
# 'community' together, ethics with image, advertising with information).
LOAD = {
    "v_quality": {"halo": .30, "qual": .82},
    "v_price": {"halo": .15, "price": .93},
    "v_convenience": {"halo": .30, "conv": .86},
    "b_ad_attention": {"halo": .25, "adinfo": .88},
    "b_info_attention": {"halo": .30, "adinfo": .74, "cc": .12, "conv": .12},
    "b_citizenship": {"halo": .25, "cc": .86, "events": .12},
    "b_events": {"halo": .20, "events": .90, "cc": .12},
    "b_ethics": {"halo": .30, "ethimg": .72, "cc": .34},
    "b_image_fit": {"halo": .30, "ethimg": .86},
    "s_cabin": {"halo": .25, "cabin": .90},
    "s_ontime": {"halo": .20, "ontime": .90},
    "s_staff": {"halo": .30, "staff": .88},
}
LOAD_AIR_QUALITY = {"halo": .25, "cabin": .55, "ontime": .38, "staff": .32, "qual": .30}
REL_LOAD = {
    "r_loyalty_invest": {"lp": .93},
    "r_preferential": {"lp": .91},
    "r_know_procedures": {"lp": .80, "sp": .24},
    "r_knows_me": {"lp": .76, "sp": .30},
    "r_recognised_special": {"sp": .90, "lp": .18},
    "r_community": {"sp": .90},
    "r_trust": {"tr": .86, "lp": .22, "sp": .20},
}
CUTS = np.array([-1.55, -0.65, 0.30, 1.30])  # latent -> 1..5 answer


def _ind(brands, rel, sub, means, rel_means, avail, tilt, spend, freq, kappa, dk, n_bad, rho=.8,
         fit=None, aff=None, fit_heavy=None):
    zero = np.zeros(len(brands))
    return dict(brands=brands, rel=rel, sub=sub, means=means, rel_means=rel_means,
                avail=np.array(avail, float), tilt=np.array(tilt, float),
                spend=spend, freq=freq, kappa=kappa, dk=np.array(dk, float), bad=n_bad, rho=rho,
                fit=zero if fit is None else np.array(fit, float),
                aff=zero if aff is None else np.array(aff, float),
                fit_heavy=zero if fit_heavy is None else np.array(fit_heavy, float))


# Brand positioning (latent means per item, ASSUMED), answer categories and
# their shares (ASSUMED except the airline categories, Appendix B).
INDUSTRIES = {
    "airlines": _ind(
        brands=["Airline_A", "Airline_B", "Airline_C", "Airline_D"],
        rel=REL_ITEMS, sub=SUB_ITEMS,
        # Airline_A: hub carrier whose network suits frequent flyers (fit_heavy) and
        # whose loyalty programme is the strongest; Airline_D: low-cost carrier
        means={"v_quality": [-.10, .15, 0, -.45], "v_price": [-.15, -.10, 0, .80],
               "v_convenience": [-.40, .10, -.10, -.30], "b_ad_attention": [.15, .10, -.05, .10],
               "b_info_attention": [.20, 0, -.10, -.30], "b_citizenship": [.10, .20, -.10, -.20],
               "b_events": [0, .10, 0, -.10], "b_ethics": [0, .20, -.05, -.15],
               "b_image_fit": [.10, 0, -.10, -.10], "s_cabin": [.30, 0, 0, -.60],
               "s_ontime": [0, .15, 0, -.10], "s_staff": [.10, .15, 0, -.10]},
        rel_means={"lp": [.25, .05, -.05, -.60], "sp": [.10, 0, 0, -.20], "tr": [.10, .10, 0, -.15]},
        avail=[.10, .25, .05, -.25], tilt=[.45, 0, 0, -.20],
        spend=dict(labels=["under $300", "$300-599", "$600-899", "$900-1,199", "$1,200-1,499",
                           "$1,500-1,799", "$1,800-2,099", "$2,100 or more"],
                   p=[.24, .42, .18, .08, .04, .02, .01, .01], w=.10),
        freq=dict(labels=["once a week or more", "about every two weeks", "about once a month",
                          "3-4 times a year", "about once a year", "every two years or less often"],
                  p=[0, 0, .02, .26, .35, .37], w=.80),
        kappa=20.0, dk=[.005, .005, .010, .030], n_bad=4, rho=.85,
        fit=[2.0, .4, .4, .4], fit_heavy=[.8, 0, 0, 0]),
    "electronics_stores": _ind(
        brands=["ElecStore_A", "ElecStore_B", "ElecStore_C", "ElecStore_D"],
        rel=[x for x in REL_ITEMS if x != "r_community"], sub=[],
        means={"v_quality": [.20, .10, 0, -.20], "v_price": [0, .30, -.10, .40],
               "v_convenience": [.30, 0, .10, -.20], "b_ad_attention": [.30, .10, 0, -.20],
               "b_info_attention": [.20, 0, 0, -.20], "b_citizenship": [0, 0, .10, -.10],
               "b_events": [0, 0, .20, -.10], "b_ethics": [.10, 0, .10, -.10],
               "b_image_fit": [.10, 0, 0, -.10]},
        rel_means={"lp": [.20, 0, -.10, -.30], "sp": [0, 0, .10, -.10], "tr": [.10, 0, .10, -.20]},
        avail=[.35, .20, 0, -.20], tilt=[.20, 0, 0, 0],
        spend=dict(labels=["under $50", "$50-99", "$100-249", "$250-499", "$500-999", "$1,000 or more"],
                   p=[.18, .24, .28, .17, .09, .04], w=.40),
        freq=dict(labels=["once a week or more", "about every two weeks", "about once a month",
                          "every 2-3 months", "2-3 times a year", "once a year or less often"],
                  p=[.04, .07, .20, .27, .27, .15], w=.80),
        kappa=20.0, dk=[.005, .01, .01, .03], n_bad=2, rho=.75),
    "rental_cars": _ind(
        brands=["RentalCar_A", "RentalCar_B", "RentalCar_C", "RentalCar_D", "RentalCar_E"],
        rel=[x for x in REL_ITEMS if x != "r_community"], sub=[],
        means={"v_quality": [.20, .15, 0, -.10, -.30], "v_price": [-.20, -.10, 0, .30, .50],
               "v_convenience": [.30, .20, 0, -.10, -.30], "b_ad_attention": [.20, .20, 0, -.10, -.20],
               "b_info_attention": [.10, .10, 0, -.10, -.20], "b_citizenship": [0, .10, 0, -.10, -.10],
               "b_events": [0, 0, .10, -.10, 0], "b_ethics": [.10, .10, 0, -.10, -.10],
               "b_image_fit": [.10, .10, 0, -.10, -.20]},
        rel_means={"lp": [.30, .20, 0, -.30, -.40], "sp": [.10, 0, 0, -.10, -.10], "tr": [.10, .10, 0, -.10, -.20]},
        avail=[.40, .30, 0, -.20, -.40], tilt=[.30, .20, 0, -.20, -.20],
        spend=dict(labels=["under $100", "$100-199", "$200-299", "$300-499", "$500 or more"],
                   p=[.20, .37, .23, .14, .06], w=.45),
        freq=dict(labels=["once a month or more", "every 2-3 months", "3-4 times a year",
                          "1-2 times a year", "less than once a year"],
                  p=[.05, .10, .17, .45, .23], w=.85),
        kappa=20.0, dk=[.01, .01, .02, .03, .05], n_bad=2, rho=.75),
    "grocery": _ind(
        brands=["Grocery_A", "Grocery_B", "Grocery_C", "Grocery_D", "Grocery_E"],
        rel=REL_ITEMS, sub=[],
        means={"v_quality": [.60, .10, 0, -.10, -.30], "v_price": [-.60, .10, .20, .30, .40],
               "v_convenience": [-.20, .30, .20, 0, -.10], "b_ad_attention": [0, .20, .10, 0, -.10],
               "b_info_attention": [.20, .10, 0, 0, -.20], "b_citizenship": [.40, 0, 0, -.10, -.10],
               "b_events": [.30, .10, 0, -.10, -.10], "b_ethics": [.40, 0, 0, -.10, -.10],
               "b_image_fit": [.40, 0, 0, -.10, -.20]},
        rel_means={"lp": [.20, .20, .10, -.20, -.30], "sp": [.30, 0, 0, -.10, -.20], "tr": [.30, 0, 0, -.10, -.10]},
        avail=[-.30, .40, .30, 0, -.20], tilt=[0, .10, .10, 0, 0],
        spend=dict(labels=["under $25", "$25-49", "$50-99", "$100-149", "$150 or more"],
                   p=[.10, .22, .36, .20, .12], w=.55),
        freq=dict(labels=["3 or more times a week", "twice a week", "once a week",
                          "every two weeks", "once a month or less often"],
                  p=[.12, .25, .38, .17, .08], w=.70),
        kappa=20.0, dk=[.01, .005, .005, .01, .02], n_bad=2, rho=.75),
    "facial_tissues": _ind(
        brands=["Tissue_A", "Tissue_B", "Tissue_C", "Tissue_D"],
        rel=["r_know_procedures", "r_trust"], sub=[],
        means={"v_quality": [.30, .30, 0, -.50], "v_price": [-.10, -.10, .10, .70],
               "v_convenience": [.10, .10, 0, .10], "b_ad_attention": [.20, .30, -.10, -.40],
               "b_info_attention": [0, .10, 0, -.20], "b_citizenship": [0, .10, 0, -.10],
               "b_events": [0, 0, 0, 0], "b_ethics": [0, .10, 0, -.10],
               "b_image_fit": [.10, .20, 0, -.30]},
        rel_means={"lp": [0, 0, 0, 0], "sp": [0, 0, 0, 0], "tr": [.10, .20, 0, -.20]},
        avail=[.10, .30, 0, -.10], tilt=[0, 0, 0, 0],
        spend=dict(labels=["under $2", "$2.00-3.99", "$4.00-5.99", "$6.00-9.99", "$10 or more"],
                   p=[.12, .40, .28, .14, .06], w=.50),
        freq=dict(labels=["once a week or more", "about every two weeks", "about once a month",
                          "every 2-3 months", "less often"],
                  p=[.06, .20, .40, .24, .10], w=.70),
        kappa=20.0, dk=[.01, .01, .015, .03], n_bad=2, rho=.75),
}
TISSUE_SKIP = {"b_events"}  # not asked about tissues (ASSUMED)

# --------------------------------------------------------------------------- #
# 2. Secondary and management inputs
# --------------------------------------------------------------------------- #
US_ADULTS = 187_747_000  # p. 120 (Census)
MARKET = [
    # industry, scope, base label, base, user share, note
    ("airlines", "national", "US adults", US_ADULTS, 0.233,
     "Stated in the paper (p. 120): adults x share who are active airline users"),
    ("facial_tissues", "national", "US adults", US_ADULTS, 0.550, "ASSUMED"),
    ("rental_cars", "national", "US adults", US_ADULTS, 0.170, "ASSUMED"),
    ("electronics_stores", "local", "Adults in the city sampled", 205_000, 0.780, "ASSUMED"),
    ("grocery", "local", "Households in the local trade area", 15_000, 1.000, "ASSUMED"),
]
MARGIN = {"airlines": .15, "electronics_stores": .22, "rental_cars": .12,
          "grocery": .025, "facial_tissues": .16}  # airlines: p. 120; others ASSUMED
DISCOUNT, HORIZON = .10, 3  # p. 120 (airlines); used for every brand (ASSUMED elsewhere)
ACTUAL_SHARE = {  # 'true' market shares used for calibration (ASSUMED values)
    "airlines": [.36, .27, .22, .15],
    "electronics_stores": [.36, .29, .21, .14],
    "rental_cars": [.30, .26, .19, .14, .11],
    "grocery": [.14, .30, .27, .18, .11],
    "facial_tissues": [.27, .36, .22, .15],
}
FOCAL_EQUITY = dict(brand="Airline_A", share_price=60.0, shares_m=161.3)  # p. 121

# Table 5: inputs of the four evaluated expenditures (outputs are left to students)
SCENARIOS = [
    ("T5_1", "airlines", "Airline_A", "Upgrade of the coach passenger cabin (more legroom)",
     "s_cabin", 0.2, "national", 70_000_000,
     "Shift is in a quality sub-driver; translate it into the quality driver before using the model"),
    ("T5_2", "facial_tissues", "Tissue_A", "Advertising campaign", "b_ad_attention", 0.3,
     "national", 45_000_000, ""),
    ("T5_3", "airlines", "Airline_B", "Corporate ethics programme", "b_ethics", 0.1,
     "national", 50_000_000, ""),
    ("T5_4", "grocery", "Grocery_A", "Loyalty programme improvements",
     "r_loyalty_invest;r_preferential", 0.5, "local", 100_000,
     "Both loyalty-programme items shift by the stated amount"),
]


# --------------------------------------------------------------------------- #
# 3. Helpers
# --------------------------------------------------------------------------- #
def norm_ppf(p: float) -> float:
    lo, hi = -9.0, 9.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if 0.5 * (1 + math.erf(mid / math.sqrt(2))) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def ordered_codes(r, driver, w, probs):
    """Category codes 1..K with marginal shares `probs`; larger driver -> larger code."""
    y = w * driver + math.sqrt(1 - w * w) * r.normal(size=len(driver))
    cuts = [norm_ppf(c) for c in np.cumsum(probs)[:-1]]
    return np.digitize(y, cuts) + 1


def softmax(v):
    v = v - v.max(axis=1, keepdims=True)
    e = np.exp(v)
    return e / e.sum(axis=1, keepdims=True)


def to_scale(z, shift=0.0):
    return np.digitize(z + shift, CUTS) + 1


def stated_probabilities(r, P, kappa):
    """Turn model probabilities into what respondents write down (percentages)."""
    n, J = P.shape
    style = r.choice([5, 10, 1], size=n, p=[.55, .30, .15])
    adjust = r.random(n) > .07          # ~7% do not make their answers add to 100
    blank_zero = r.random(n) < .35      # some leave a box empty instead of writing 0
    out = np.empty((n, J))
    for i in range(n):
        s = r.dirichlet(kappa * P[i] + .04)
        v = np.round(s * 100 / style[i]) * style[i]
        if adjust[i]:
            v[np.argmax(v)] += 100 - v.sum()
            if v.min() < 0:  # extremely rare; fall back to unit rounding
                v = np.round(s * 100)
                v[np.argmax(v)] += 100 - v.sum()
        out[i] = v
        if blank_zero[i]:
            out[i][v == 0] = np.nan
    return out


# --------------------------------------------------------------------------- #
# 4. One industry module of the questionnaire
# --------------------------------------------------------------------------- #
def industry_module(r, ind, cfg, resp_ids):
    n, brands = len(resp_ids), cfg["brands"]
    J = len(brands)
    coef = COEF[ind]
    items = [x for x in BRAND_ITEMS if not (ind == "facial_tissues" and x in TISSUE_SKIP)]
    heavy = r.normal(size=n)  # heavy-user / business-traveller propensity (latent)

    spend = ordered_codes(r, heavy, cfg["spend"]["w"], cfg["spend"]["p"])
    freq = ordered_codes(r, -heavy, cfg["freq"]["w"], cfg["freq"]["p"])  # code 1 = most often

    # latent per-brand perceptions
    fac: dict[str, np.ndarray] = {}

    rho = cfg["rho"]  # share of perception variance common to all brands of a respondent

    def two_level(shape_j):
        return math.sqrt(rho) * r.normal(size=(n, 1)) + math.sqrt(1 - rho) * r.normal(size=(n, shape_j))

    def F(name):
        if name not in fac:
            fac[name] = two_level(J)
        return fac[name]

    F("halo")
    # brand affinity: respondents differ more in how they view some brands overall
    fac["halo"] = fac["halo"] + cfg["aff"][None, :] * r.normal(size=(n, J))
    scale_use = 0.2 * r.normal(size=n)
    lat = {}
    for it in cfg["sub"] + items:
        ld = LOAD_AIR_QUALITY if (it == "v_quality" and cfg["sub"]) else LOAD[it]
        z = sum(w * F(f) for f, w in ld.items())
        z = z + math.sqrt(max(1 - sum(w * w for w in ld.values()), .05)) * two_level(J)
        lat[it] = z + np.asarray(cfg["means"][it])[None, :] + scale_use[:, None]
    # route/location fit: how well each brand's network suits the respondent
    # (for some brands it is better for heavy users, e.g. a hub carrier)
    fh = cfg["fit_heavy"][None, :]
    fit = cfg["fit"][None, :] * (fh * heavy[:, None] + np.sqrt(1 - fh ** 2) * r.normal(size=(n, J)))
    lat["v_convenience"] = lat["v_convenience"] + fit

    # most recent brand (Q1): partly current perceptions, partly availability/routes
    v_past = (0.30 * sum(coef[x] * lat[x] for x in items) + 0.55 * lat["v_convenience"]
              + cfg["avail"][None, :] + cfg["tilt"][None, :] * heavy[:, None])
    p_past = softmax(v_past)
    last = np.array([r.choice(J, p=p_past[i]) for i in range(n)])
    LAST = (np.arange(J)[None, :] == last[:, None]).astype(float)

    shift = {"v_quality": .25, "v_convenience": .20, "v_price": 0.0, "b_image_fit": -.10,
             "b_events": -.25, "b_info_attention": -.10}
    X = {it: to_scale(lat[it], shift.get(it, 0.0)) for it in cfg["sub"] + items}

    # relationship items about the most recent brand only (p. 117)
    rm = {k: np.asarray(v)[last] for k, v in cfg["rel_means"].items()}
    g = {"lp": .55 * heavy + .835 * r.normal(size=n) + rm["lp"],
         "sp": .30 * heavy + .954 * r.normal(size=n) + rm["sp"],
         "tr": .45 * fac["halo"][np.arange(n), last] + .893 * r.normal(size=n) + rm["tr"]}
    rshift = {"r_loyalty_invest": -.35, "r_preferential": -.30, "r_knows_me": -.25,
              "r_recognised_special": -.30, "r_community": -.55, "r_know_procedures": .20,
              "r_trust": .25}
    R = {}
    for it in cfg["rel"]:
        ld = REL_LOAD[it]
        z = sum(w * g[f] for f, w in ld.items())
        z = z + math.sqrt(max(1 - sum(w * w for w in ld.values()), .05)) * r.normal(size=n)
        R[it] = to_scale(z, rshift.get(it, 0.0))

    # true next-purchase utility (Eq. 2 with Table 4-style coefficients)
    V = coef["inertia"] * LAST
    for it in items:
        V = V + coef[it] * X[it]
    rel_term = np.zeros(n)
    for it in cfg["rel"]:
        rel_term += coef[it] * (R[it] - R[it].mean())
    V = V + LAST * rel_term[:, None]
    P = softmax(V)
    S = stated_probabilities(r, P, cfg["kappa"])

    # obvious bad cases (paper: 100 airline questionnaires -> 96 usable)
    kinds = ["blank_probs", "straightline", "sum_over", "outlier"][: cfg["bad"]]
    if ind == "grocery":
        kinds = ["straightline", "sum_over"]
    bad_idx = r.choice(n, size=len(kinds), replace=False)
    for i, kind in zip(bad_idx, kinds):
        if kind == "blank_probs":
            S[i] = np.nan
        elif kind == "straightline":
            for it in X:
                X[it][i] = 5
            for it in R:
                R[it][i] = 5
            S[i] = np.round(100 / J)
        elif kind == "sum_over":
            v = np.zeros(J)
            v[: min(3, J - 1)] = 100
            S[i] = v
        elif kind == "outlier":
            freq[i], spend[i] = 1, len(cfg["spend"]["p"])

    # item non-response (blank) and 'don't know / not familiar' (code 9)
    ratings = {}
    for it, x in X.items():
        x = x.astype(float)
        x[r.random((n, J)) < .02] = np.nan
        x[r.random((n, J)) < cfg["dk"][None, :]] = 9
        ratings[it] = x
    rel_out = {}
    for it, x in R.items():
        x = x.astype(float)
        x[r.random(n) < .02] = np.nan
        rel_out[it] = x

    behaviour = pd.DataFrame({"respondent_id": resp_ids, "industry": ind,
                              "last_brand": [brands[k] for k in last],
                              "spend_code": spend, "freq_code": freq})
    for it in REL_ITEMS:
        behaviour[it] = rel_out.get(it, np.full(n, np.nan))
    rows = []
    for i in range(n):
        for k in range(J):
            row = {"respondent_id": resp_ids[i], "industry": ind, "brand": brands[k],
                   "next_purchase_pct": S[i, k]}
            for it in BRAND_ITEMS + SUB_ITEMS:
                row[it] = ratings[it][i, k] if it in ratings else np.nan
            rows.append(row)
    return behaviour, pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# 5. Recruitment and respondents
# --------------------------------------------------------------------------- #
def recruitment(r):
    contacts, resp = [], []
    for sid, s in SAMPLES.items():
        n = s["approached"]
        n_inel = n - s["eligible"]
        n_inc = s["nq_income"]
        n_pur = n_inel - n_inc
        n_ref = s["eligible"] - s["cooperated"]
        disp = (["NQ_PURCHASE"] * n_pur + ["NQ_INCOME"] * n_inc + ["REFUSED"] * n_ref
                + ["DISQUALIFIED"] * s["disqualified"] + ["COMPLETE"] * s["completed"])
        disp = list(r.permutation(disp))
        sessions = SESSION_DATES[sid]
        two = len(s["industries"]) == 2
        rid = 0
        for d in disp:
            sess = sessions[r.integers(len(sessions))]
            cdate = pd.Timestamp(sess) - pd.Timedelta(days=int(r.integers(2, 15)))
            mode = "telephone" if r.random() < .62 else "building intercept"
            p1 = p2 = inc = agreed = ""
            dq = ""
            if d == "NQ_PURCHASE":
                if two and r.random() < .55:
                    p1, p2 = "Y", "N"
                else:
                    p1 = "N"
            else:
                p1 = "Y"
                p2 = "Y" if two else ""
                inc = "N" if d == "NQ_INCOME" else "Y"
                if d == "REFUSED":
                    agreed = "N"
                elif d in ("DISQUALIFIED", "COMPLETE"):
                    agreed = "Y"
                if d == "DISQUALIFIED":
                    dq = r.choice(["works in marketing research or advertising",
                                   "failed re-screen at the facility",
                                   "questionnaire largely incomplete"], p=[.3, .4, .3])
            resp_id = ""
            if d == "COMPLETE":
                rid += 1
                resp_id = f"R{sid[1]}{rid:03d}"
                resp.append({"respondent_id": resp_id, "sample_id": sid, "session_date": sess})
            contacts.append({"sample_id": sid, "community": s["community"].replace("_", " "),
                             "recruit_mode": mode, "contact_date": cdate,
                             "scr_purchase_1": p1, "scr_purchase_2": p2,
                             "scr_income_20k_plus": inc, "agreed_to_attend": agreed,
                             "disposition": d, "dq_reason": dq, "respondent_id": resp_id})
    c = pd.DataFrame(contacts).sort_values(["contact_date", "sample_id"], kind="mergesort")
    c.insert(0, "contact_id", ms.ids("C", len(c)))
    c["contact_date"] = c["contact_date"].dt.strftime("%Y-%m-%d")
    # completed respondents are numbered in order of contact within each sample
    comp = c[c["respondent_id"] != ""].copy()
    comp["new_id"] = (comp["sample_id"].str[1] + comp.groupby("sample_id").cumcount().add(1)
                      .astype(str).str.zfill(3))
    comp["new_id"] = "R" + comp["new_id"]
    remap = dict(zip(comp["respondent_id"], comp["new_id"]))
    c["respondent_id"] = c["respondent_id"].map(remap).fillna("")
    resp = pd.DataFrame(resp)
    resp["respondent_id"] = resp["respondent_id"].map(remap)
    resp = resp.merge(c.loc[c["respondent_id"] != "", ["respondent_id", "contact_id", "community"]],
                      on="respondent_id")
    return c, resp.sort_values("respondent_id").reset_index(drop=True)


def demographics(r, resp):
    out = resp.copy()
    n = len(out)
    town = out["community"].eq("small town").to_numpy()
    groups = [(out["community"].eq(c).to_numpy(), DEMOG[k]) for c, k in
              (("small town", "small_town"), ("city", "city"))]
    age = np.where(town, r.normal(DEMOG["small_town"]["age"], DEMOG["small_town"]["age_sd"], n),
                   r.normal(DEMOG["city"]["age"], DEMOG["city"]["age_sd"], n))
    out["n_adults"] = r.choice([1, 2, 3, 4], size=n, p=[.18, .66, .12, .04])
    out["n_children"] = r.choice([0, 1, 2, 3, 4], size=n, p=[.45, .22, .24, .08, .01])
    inc = np.where(town, ms.lognormal_mean_sd(DEMOG["small_town"]["income"] - 10,
                                              DEMOG["small_town"]["income_sd"], n, r) + 10,
                   ms.lognormal_mean_sd(DEMOG["city"]["income"] - 10, DEMOG["city"]["income_sd"], n, r) + 10)
    for m, tgt in groups:  # centre each community on the averages reported on p. 117
        age[m] = age[m] - age[m].mean() + tgt["age"]
        inc[m] = inc[m] * tgt["income"] / inc[m].mean()
    out["age"] = np.clip(np.round(age), 19, 84)
    inc = np.maximum(inc, 21)
    heap = r.random(n) < .6
    inc = np.where(heap, np.round(inc / 10) * 10, np.round(inc / 5) * 5)
    out["hh_income_k"] = np.maximum(inc, 20)
    edu = np.where(town, r.normal(DEMOG["small_town"]["educ"], 2.0, n), r.normal(DEMOG["city"]["educ"], 2.1, n))
    for m, tgt in groups:
        edu[m] = edu[m] - edu[m].mean() + tgt["educ"]
    out["education_years"] = np.clip(np.round(edu), 10, 22)
    out["minutes_to_complete"] = np.clip(np.round(r.normal(30, 6, n) + np.where(town, -3, 2)), 14, 58)
    out["incentive_usd"] = 20
    out["questionnaire_version"] = out["sample_id"].map(VERSION)
    # raw quirks: item non-response, and one city respondent whose questionnaire
    # income contradicts the screener (>= $20k)
    out.loc[r.random(n) < .05, "hh_income_k"] = np.nan
    out.loc[r.random(n) < .01, "age"] = np.nan
    city_idx = np.flatnonzero(~town & out["hh_income_k"].notna().to_numpy())
    out.loc[city_idx[r.integers(len(city_idx))], "hh_income_k"] = 15
    for c in ["age", "n_adults", "n_children", "hh_income_k", "education_years", "minutes_to_complete"]:
        out[c] = out[c].astype("Int64")
    return out[["respondent_id", "contact_id", "sample_id", "community", "questionnaire_version",
                "session_date", "minutes_to_complete", "incentive_usd", "age", "n_adults",
                "n_children", "hh_income_k", "education_years"]]


# --------------------------------------------------------------------------- #
# 6. Questionnaire metadata and secondary inputs
# --------------------------------------------------------------------------- #
def questionnaire():
    rows, opts = [], []
    for ind, cfg in INDUSTRIES.items():
        q = 0
        items = [x for x in BRAND_ITEMS if not (ind == "facial_tissues" and x in TISSUE_SKIP)]
        brands = ", ".join(cfg["brands"])

        def add(col, block, about, wording, scale):
            nonlocal q
            q += 1
            rows.append({"industry": ind, "question_no": q, "column": col, "block": block,
                         "asked_about": about, "wording_paraphrased": wording, "response_scale": scale})

        add("last_brand", "behaviour", "one answer", f"Which brand did you buy from most recently? ({brands})",
            "brand name")
        add("next_purchase_pct", "behaviour", "each brand",
            "Chance (in %) that your next purchase will be from each brand; the answers should total 100",
            "0-100 per brand")
        add("spend_code", "behaviour", "one answer", "Typical amount spent per purchase", "code, see response_options")
        add("freq_code", "behaviour", "one answer", "How often you buy in this category", "code, see response_options")
        for it in items:
            blk, w, sc = WORDING[it]
            if ind == "facial_tissues":
                w = TISSUE_WORDING.get(it, w)
            add(it, blk, "each brand", w, sc + "; 9 = don't know")
        for it in cfg["rel"]:
            blk, w, sc = WORDING[it]
            if ind == "facial_tissues":
                w = TISSUE_WORDING.get(it, w)
            add(it, blk, "most recent brand only", w, sc)
        for it in cfg["sub"]:
            blk, w, sc = WORDING[it]
            add(it, blk, "each brand", w, sc + "; 9 = don't know")
        for qn, spec in (("spend_code", cfg["spend"]), ("freq_code", cfg["freq"])):
            for code, lab in enumerate(spec["labels"], start=1):
                opts.append({"industry": ind, "column": qn, "code": code, "label": lab})
    return pd.DataFrame(rows), pd.DataFrame(opts)


def inputs():
    m = pd.DataFrame(MARKET, columns=["industry", "market_scope", "population_base_label",
                                      "population_base", "user_share", "source_note"])
    m["customers_pop"] = np.round(m["population_base"] * m["user_share"]).astype(int)
    m = m[["industry", "market_scope", "population_base_label", "population_base", "user_share",
           "customers_pop", "source_note"]]
    b = []
    for ind, cfg in INDUSTRIES.items():
        for k, brand in enumerate(cfg["brands"]):
            focal = brand == FOCAL_EQUITY["brand"]
            b.append({"industry": ind, "brand": brand, "contribution_margin": MARGIN[ind],
                      "discount_rate": DISCOUNT, "horizon_years": HORIZON,
                      "actual_market_share": ACTUAL_SHARE[ind][k],
                      "share_price_jan1999_usd": FOCAL_EQUITY["share_price"] if focal else np.nan,
                      "shares_outstanding_m": FOCAL_EQUITY["shares_m"] if focal else np.nan})
    s = pd.DataFrame(SCENARIOS, columns=["scenario_id", "industry", "brand", "expenditure",
                                         "items_shifted", "rating_shift", "region",
                                         "investment_usd", "note"])
    return m, pd.DataFrame(b), s


def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    contacts, resp = recruitment(r)
    resp = demographics(r, resp)
    beh, rat = [], []
    for ind, cfg in INDUSTRIES.items():
        sid = next(k for k, s in SAMPLES.items() if ind in s["industries"])
        ids_ = resp.loc[resp["sample_id"] == sid, "respondent_id"].tolist()
        b, x = industry_module(r, ind, cfg, ids_)
        beh.append(b)
        rat.append(x)
    beh = pd.concat(beh, ignore_index=True)
    rat = pd.concat(rat, ignore_index=True)
    order = {ind: i for i, ind in enumerate(["electronics_stores", "rental_cars", "grocery",
                                             "facial_tissues", "airlines"])}
    beh = beh.sort_values(["respondent_id", "industry"], key=lambda s: s.map(order) if s.name == "industry" else s)
    rat = rat.sort_values(["respondent_id", "industry"], kind="mergesort",
                          key=lambda s: s.map(order) if s.name == "industry" else s)
    for c in REL_ITEMS + ["spend_code", "freq_code"]:
        beh[c] = beh[c].astype("Int64")
    for c in BRAND_ITEMS + SUB_ITEMS + ["next_purchase_pct"]:
        rat[c] = rat[c].astype("Int64")
    items, opts = questionnaire()
    m, b, s = inputs()
    return {
        "recruitment_contacts.csv": contacts,
        "respondents.csv": resp,
        "purchase_behaviour.csv": beh.reset_index(drop=True),
        "brand_ratings.csv": rat.reset_index(drop=True),
        "questionnaire_items.csv": items,
        "response_options.csv": opts,
        "market_inputs.csv": m,
        "brand_inputs.csv": b,
        "investment_scenarios.csv": s,
    }


# --------------------------------------------------------------------------- #
# 7. Codebook
# --------------------------------------------------------------------------- #
_RATE = "1-5 (see questionnaire_items for anchors); 9 = don't know; blank = no answer"
_RATE_SOME = _RATE.replace("blank = no answer", "blank = not asked in this industry, or no answer")


def _item_cols(items, about):
    out = {}
    for it in items:
        blk, w, _ = WORDING[it]
        w = w if w.startswith("I ") else w[0].lower() + w[1:]
        rate = _RATE_SOME if it in TISSUE_SKIP or it in SUB_ITEMS else _RATE
        out[it] = {"desc": f"{blk.capitalize()} item, {about}: {w}",
                   "values": rate if about == "rated for each brand" else
                   "1-5; blank = not asked in this industry, or no answer"}
    return out


CODEBOOK = {
    "recruitment_contacts.csv": {
        "description": "One row per person approached by the research firm's recruiters, with the "
                       "screener answers and the final disposition.",
        "mimics": "Recruiter contact sheets of a professional market research firm",
        "unit": "person approached",
        "key": ["contact_id"],
        "columns": {
            "contact_id": "Synthetic contact number (in order of contact date)",
            "sample_id": {"desc": "Which of the three random samples", "values":
                          "S1 = electronics stores + rental cars; S2 = grocery + facial tissues; S3 = airlines"},
            "community": {"desc": "Community where the sample was drawn", "values": "city / small town"},
            "recruit_mode": {"desc": "How the person was approached", "values": "telephone / building intercept"},
            "contact_date": ("Date of the screening contact", "YYYY-MM-DD"),
            "scr_purchase_1": {"desc": "Screener: bought from the (first) industry in the past 12 months",
                               "values": "Y / N; S1 = electronics stores, S2 = grocery, S3 = airlines"},
            "scr_purchase_2": {"desc": "Screener: bought from the second industry in the past 12 months "
                                       "(two-industry samples only)",
                               "values": "Y / N; S1 = rental cars, S2 = facial tissues; blank if not asked "
                                         "(screener stops at the first 'N')"},
            "scr_income_20k_plus": {"desc": "Screener: household income of at least $20,000 a year",
                                    "values": "Y / N; blank if the screener stopped earlier"},
            "agreed_to_attend": {"desc": "Eligible person agreed to come to the facility",
                                 "values": "Y / N; blank if not eligible"},
            "disposition": {"desc": "Final outcome of the contact", "values":
                            "NQ_PURCHASE / NQ_INCOME (not eligible) / REFUSED / DISQUALIFIED / COMPLETE"},
            "dq_reason": "Reason recorded for disqualified participants (blank otherwise)",
            "respondent_id": "Respondent number of completed questionnaires (blank otherwise)",
        },
    },
    "respondents.csv": {
        "description": "One row per completed questionnaire: administration details and the demographic "
                       "questions at the end of the survey.",
        "mimics": "Questionnaire cover sheet and demographics section",
        "unit": "respondent",
        "key": ["respondent_id"],
        "columns": {
            "respondent_id": "Synthetic respondent number (R1xxx = S1, R2xxx = S2, R3xxx = S3)",
            "contact_id": "Link to recruitment_contacts",
            "sample_id": {"desc": "Sample", "values": "S1 / S2 / S3"},
            "community": {"desc": "Community", "values": "city / small town"},
            "questionnaire_version": {"desc": "Questionnaire version", "values":
                                      "A = electronics stores + rental cars; B = grocery + facial tissues; C = airlines"},
            "session_date": ("Date the questionnaire was filled in at the facility", "YYYY-MM-DD"),
            "minutes_to_complete": ("Time taken, recorded by the facility", "minutes"),
            "incentive_usd": ("Payment for taking part", "USD"),
            "age": ("Respondent age (blank = no answer)", "years"),
            "n_adults": ("Adults in the household", "count"),
            "n_children": ("Children in the household", "count"),
            "hh_income_k": ("Approximate annual household income, as written in (blank = no answer)",
                            "USD thousands"),
            "education_years": ("Years of formal education", "years"),
        },
    },
    "purchase_behaviour.csv": {
        "description": "One row per respondent and industry: most recent brand, typical spend and "
                       "purchase frequency, and the relationship items, which refer to the most recent "
                       "brand only.",
        "mimics": "Questionnaire sections Q1, Q3-Q4 and the relationship block (Appendix B structure)",
        "unit": "respondent x industry",
        "key": ["respondent_id", "industry"],
        "columns": {
            "respondent_id": "Respondent number",
            "industry": {"desc": "Industry module", "values":
                         "airlines / electronics_stores / rental_cars / grocery / facial_tissues"},
            "last_brand": "Brand bought most recently (Q1)",
            "spend_code": {"desc": "Typical spend per purchase (Q3), category code",
                           "values": "see response_options.csv"},
            "freq_code": {"desc": "Purchase frequency (Q4), category code; 1 = most frequent",
                          "values": "see response_options.csv"},
            **_item_cols(REL_ITEMS, "about the most recent brand"),
        },
    },
    "brand_ratings.csv": {
        "description": "One row per respondent, industry and brand: the stated probability that the next "
                       "purchase will be from that brand, and the value- and brand-related driver ratings.",
        "mimics": "Questionnaire sections Q2 and the value/brand driver grids (Appendix B structure)",
        "unit": "respondent x industry x brand",
        "key": ["respondent_id", "industry", "brand"],
        "columns": {
            "respondent_id": "Respondent number",
            "industry": "Industry module",
            "brand": "Brand being rated (pseudonym)",
            "next_purchase_pct": ("Stated probability of buying this brand next time, as written "
                                  "(blank = box left empty)", "percent"),
            **_item_cols(BRAND_ITEMS, "rated for each brand"),
            **{k: {"desc": v["desc"].replace("Subdriver item", "Quality sub-driver (airlines only)"),
                   "values": v["values"]}
               for k, v in _item_cols(SUB_ITEMS, "rated for each brand").items()},
        },
    },
    "questionnaire_items.csv": {
        "description": "The questionnaire of each industry module, item by item, with paraphrased wording "
                       "and the answer scale.",
        "mimics": "Survey instrument (Appendix B lists the airline version)",
        "unit": "industry x question",
        "key": ["industry", "question_no"],
        "columns": {
            "industry": "Industry module",
            "question_no": "Question number within the module",
            "column": "Column that holds the answers (purchase_behaviour or brand_ratings)",
            "block": {"desc": "Questionnaire block", "values":
                      "behaviour / value / brand / relationship / subdriver"},
            "asked_about": {"desc": "Which brand(s) the question refers to", "values":
                            "one answer / each brand / most recent brand only"},
            "wording_paraphrased": "Question wording (paraphrased, not the original item)",
            "response_scale": "Answer scale and special codes",
        },
    },
    "response_options.csv": {
        "description": "Answer categories of the spend and frequency questions.",
        "mimics": "Survey instrument (pre-coded answer boxes)",
        "unit": "industry x question x code",
        "key": ["industry", "column", "code"],
        "columns": {
            "industry": "Industry module",
            "column": {"desc": "Question", "values": "spend_code / freq_code"},
            "code": "Answer code as stored in purchase_behaviour",
            "label": "Answer category printed on the questionnaire",
        },
    },
    "market_inputs.csv": {
        "description": "Population and usage statistics used to project average CLV to customer equity.",
        "mimics": "Census and secondary usage statistics (p. 117, p. 120)",
        "unit": "industry",
        "key": ["industry"],
        "columns": {
            "industry": "Industry",
            "market_scope": {"desc": "National industries are projected to the US; local ones to the "
                                     "local market", "values": "national / local"},
            "population_base_label": "What the population base counts",
            "population_base": ("Size of the population base", "persons or households"),
            "user_share": ("Share of the base that are customers of the industry", "proportion"),
            "customers_pop": ("Total customers across all brands (POP in Eq. 6)", "persons or households"),
            "source_note": "Whether the figure is stated in the paper or assumed for this data set",
        },
    },
    "brand_inputs.csv": {
        "description": "Management and financial inputs per brand.",
        "mimics": "Manager interviews, annual reports and the authors' assumptions (pp. 115-116, 120-121)",
        "unit": "brand",
        "key": ["brand"],
        "columns": {
            "industry": "Industry",
            "brand": "Brand (pseudonym)",
            "contribution_margin": ("Contribution margin per purchase", "proportion of spend"),
            "discount_rate": ("Firm's annual discount rate", "proportion"),
            "horizon_years": ("Time horizon for CLV", "years"),
            "actual_market_share": ("Actual market share used to calibrate the sample "
                                    "(share of customers preferring the brand)", "proportion"),
            "share_price_jan1999_usd": ("Opening share price in 1999 (focal airline only)", "USD"),
            "shares_outstanding_m": ("Shares outstanding at that time (focal airline only)", "millions"),
        },
    },
    "investment_scenarios.csv": {
        "description": "The four marketing expenditures evaluated in Table 5: inputs only (cost, "
                       "rating shift, region); the projected effects are for you to compute.",
        "mimics": "Table 5 inputs (pp. 121-122): the airline cabin cost is the company's reported figure; the other "
                  "three costs and all four rating shifts are the authors' what-if assumptions",
        "unit": "scenario",
        "key": ["scenario_id"],
        "columns": {
            "scenario_id": "Scenario number (row of Table 5)",
            "industry": "Industry",
            "brand": "Brand making the expenditure (pseudonym)",
            "expenditure": "What the money is spent on",
            "items_shifted": "Questionnaire column(s) whose mean rating the expenditure is expected to raise",
            "rating_shift": ("Expected shift in the rating, applied to every customer", "rating points (1-5 scale)"),
            "region": {"desc": "Population the customer equity refers to", "values": "national / local"},
            "investment_usd": ("Discounted expenditure E in Eq. 8", "USD"),
            "note": "Remarks on how to apply the shift",
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    for name, df in build(r).items():
        ms.save_csv(df, DATA_DIR, name, decimals=3)
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
