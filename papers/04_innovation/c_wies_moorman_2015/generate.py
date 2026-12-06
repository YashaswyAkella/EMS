"""
Synthetic raw data for:
    Wies, S., & Moorman, C. (2015), "Going Public: How Stock Market Listing Changes Firm
    Innovation Behavior," Journal of Marketing Research, 52(5), 694-709.

What the methodology section describes (paraphrased; printed page numbers of the article):
    - Datamonitor ProductLaunch Analytics: new CPG products launched by U.S. firms into U.S.
      food, drug and mass channels, 1980-2011 (p. 698)    -> data/productlaunch_records.csv
    - Two research assistants code every launch into an IRI Marketing Factbook category
      (pp. 698-699)                                        -> data/ra_category_coding.csv
    - ProductLaunch companies matched to firms (p. 698)    -> data/link_marketer_company.csv
    - ReferenceUSA: founding date, location, status (pp. 698-699, 704)
                                                           -> data/referenceusa_directory.csv
    - Identifiers used to reach Compustat, CRSP and SDC     -> data/identifier_links.csv
    - CRSP: listing history (public status; fallback founding date) (pp. 698-699)
                                                           -> data/crsp_listing_spells.csv
    - Compustat annual (pp. 698-699, 703)                  -> data/compustat_funda.csv
    - SDC Platinum Global New Issues: IPOs, seasoned offerings, withdrawn IPO filings
      (pp. 698, 704-705)                                   -> data/sdc_new_issues.csv
    - SDC Platinum Mergers & Acquisitions (p. 698)         -> data/sdc_mergers.csv
    - Factiva press coverage (p. 699)                      -> data/factiva_article_counts.csv
                                                              data/factiva_yearly_volume.csv
    - IRI Marketing Factbook (pp. 698-699, 703)            -> data/iri_factbook_category_year.csv
                                                              data/iri_factbook_manufacturer_shares.csv
    - SIC <-> IRI category crosswalk (ASSUMED; the paper matches Factbook categories to the
      firm's dominant industry but does not publish the mapping)
                                                           -> data/crosswalk_iri_sic.csv

The files contain the final-sample firms (207 IPO "changeover" firms, 158 always-private
benchmark firms) plus the kinds of units the paper's filters remove (single-product companies,
records without a company or with incomplete ratings, non-U.S. firms, firms that were public
before their first launch, IPOs after March 2009, firm-years after a delisting, firms with an
ambiguous Compustat match), and a separate group of public firms that later went private
(the corroborating analysis on pp. 703-704). Out-of-scope rows are a small sample, not the
paper's full funnel (215,668 records, p. 698).

Run from anywhere:
    python generate.py
It writes data/*.csv, data/codebook.csv and DATA_DICTIONARY.md next to this file.
"""
from __future__ import annotations

import calendar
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

TITLE = "Wies & Moorman (2015), Going Public"
SEED = 20270403  # any fixed integer; keeps the data identical on every run
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants taken from the paper (printed page numbers)
# --------------------------------------------------------------------------- #
FIRST_YEAR, LAST_YEAR = 1980, 2011  # p. 698: launches 1980-2011
YEARS = np.arange(FIRST_YEAR, LAST_YEAR + 1)
N_YEARS = len(YEARS)
N_CHANGEOVER = 207  # p. 698: firms undergoing an IPO (3,954 firm-years)
N_PRIVATE = 158  # p. 698: always-private benchmark firms (3,433 firm-years, 18,160 launches)
N_WITHDRAWN_IPO = 36  # p. 705: firms that filed to go public but withdrew
N_GOING_PRIVATE = 90  # p. 703: public firms that delisted ...
N_GOING_PRIVATE_3Y = 77  # p. 704: ... of which 77 have >= 3 years before and after
MIN_PRE_POST = 3  # p. 698: at least three years of data before and after the IPO
IPO_CUTOFF = "2009-03-31"  # p. 698, footnote 1
# Figure 1 (p. 700): number of sample IPOs per year, read off the chart (approximate).
# 2009 keeps the four IPOs completed by March 2009; later IPOs are added as out-of-scope firms.
IPO_PER_YEAR = {
    1986: 2, 1987: 10, 1988: 1, 1989: 3, 1990: 1, 1991: 8, 1992: 8, 1993: 15, 1994: 24,
    1995: 18, 1996: 16, 1997: 21, 1998: 19, 1999: 11, 2000: 7, 2001: 8, 2002: 5, 2003: 5,
    2004: 4, 2005: 4, 2006: 5, 2007: 5, 2008: 3, 2009: 4,
}
assert sum(IPO_PER_YEAR.values()) == N_CHANGEOVER

# Out-of-scope units (ASSUMED counts; the paper only reports its funnel in records, p. 698)
N_CH_LATE = 3  # IPO after March 2009 (Figure 1 still shows IPOs in 2009-2010)
N_CH_SHORTPRE = 5  # IPO before, or fewer than 3 years after, the first recorded launch
N_CH_NONUS = 3  # IPO firms incorporated outside the U.S.
N_CH_AMBIG = 4  # IPO firms without an unambiguous Compustat match
N_PV_NONUS = 3  # private firms incorporated outside the U.S.
N_ALWAYS_PUBLIC = 40  # listed before their first launch and never delisted
N_COMPUSTAT_ONLY = 60  # CPG peers in Compustat without ProductLaunch records
N_SINGLE_PRODUCT = 2000  # companies with one launch only (paper: dropped, p. 698)
N_NO_COMPANY = 150  # launch records without an identifiable company (p. 698)
N_INCOMPLETE = 280  # records with missing category or innovation ratings (p. 698)

# IRI Factbook categories (real category names; all numbers below are ASSUMED):
# code, category, department, SIC of the matching industry, base purchase frequency
# (trips per buying household per year), target concentration of listed manufacturers,
# base dollar sales (USD millions, 2000s level), base household penetration (%),
# ProductLaunch-style category labels that nest inside the IRI category.
CATEGORIES = [
    (101, "Carbonated soft drinks", "Beverages", 2086, 10.5, 0.36, 9000, 92, ["Regular soft drinks", "Diet soft drinks"]),
    (102, "Bottled water", "Beverages", 2086, 5.0, 0.12, 1500, 55, ["Still water", "Sparkling water"]),
    (103, "Sports and energy drinks", "Beverages", 2086, 3.8, 0.50, 600, 35, ["Sports drinks", "Energy drinks"]),
    (104, "Juices and juice drinks", "Beverages", 2037, 5.5, 0.22, 3500, 80, ["Refrigerated juices", "Shelf-stable juices", "Frozen concentrates"]),
    (105, "Coffee", "Beverages", 2095, 4.3, 0.30, 3000, 70, ["Ground coffee", "Instant coffee"]),
    (106, "Tea", "Beverages", 2099, 2.8, 0.20, 600, 45, ["Tea bags", "Ready-to-drink tea"]),
    (111, "Cold cereal", "Food", 2043, 5.5, 0.32, 6500, 92, ["Ready-to-eat cereal", "Granola"]),
    (112, "Hot cereal", "Food", 2043, 2.6, 0.60, 700, 40, ["Oatmeal", "Other hot cereal"]),
    (121, "Salty snacks", "Food", 2096, 6.0, 0.72, 7000, 93, ["Potato chips", "Tortilla chips", "Pretzels", "Popcorn"]),
    (122, "Crackers", "Food", 2052, 3.8, 0.36, 2000, 80, ["Crackers", "Rice cakes"]),
    (123, "Cookies", "Food", 2052, 4.2, 0.24, 3500, 85, ["Cookies", "Snack cakes"]),
    (131, "Chocolate candy", "Food", 2066, 4.2, 0.40, 4500, 80, ["Chocolate bars", "Boxed chocolates"]),
    (132, "Non-chocolate candy", "Food", 2064, 3.4, 0.04, 2500, 70, ["Hard candy", "Chewy candy", "Mints"]),
    (133, "Chewing gum", "Food", 2067, 3.8, 0.82, 1500, 60, ["Sugared gum", "Sugarless gum"]),
    (141, "Ice cream", "Frozen", 2024, 3.8, 0.04, 4000, 80, ["Ice cream", "Frozen yogurt"]),
    (142, "Frozen novelties", "Frozen", 2024, 3.0, 0.16, 1800, 60, ["Ice pops", "Ice cream bars"]),
    (143, "Frozen dinners and entrees", "Frozen", 2038, 5.5, 0.22, 5000, 75, ["Single-serve dinners", "Multi-serve entrees"]),
    (144, "Frozen pizza", "Frozen", 2038, 3.4, 0.28, 2500, 65, ["Frozen pizza", "Frozen pizza snacks"]),
    (151, "Yogurt", "Dairy", 2026, 6.2, 0.30, 2500, 70, ["Cup yogurt", "Drinkable yogurt"]),
    (152, "Cheese", "Dairy", 2022, 5.5, 0.03, 6000, 90, ["Natural cheese", "Processed cheese"]),
    (161, "Soup", "Food", 2032, 3.8, 0.72, 3500, 85, ["Canned soup", "Dry soup mixes"]),
    (162, "Canned vegetables", "Food", 2033, 4.2, 0.05, 2500, 85, ["Canned vegetables", "Canned beans"]),
    (163, "Spices and seasonings", "Food", 2099, 2.6, 0.20, 1500, 80, ["Spices", "Seasoning mixes"]),
    (164, "Sauces and salad dressings", "Food", 2035, 2.8, 0.22, 2500, 80, ["Salad dressings", "Pasta sauces", "Condiments"]),
    (165, "Baby food", "Food", 2032, 6.0, 0.80, 1200, 15, ["Strained baby food", "Infant cereal"]),
    (171, "Bread", "Food", 2051, 14.5, 0.02, 7000, 97, ["Bread", "Rolls and buns"]),
    (181, "Dog food", "Pet", 2047, 5.0, 0.24, 4000, 45, ["Dry dog food", "Wet dog food", "Dog treats"]),
    (182, "Cat food", "Pet", 2047, 5.8, 0.30, 2500, 35, ["Dry cat food", "Wet cat food"]),
    (201, "Shampoo and conditioner", "Health and beauty", 2844, 2.8, 0.14, 2200, 85, ["Shampoos", "Conditioners", "2-in-1 hair care"]),
    (202, "Hair coloring", "Health and beauty", 2844, 1.6, 0.40, 800, 20, ["Hair color", "Hair color treatments"]),
    (203, "Hair styling", "Health and beauty", 2844, 1.9, 0.12, 700, 40, ["Hair spray", "Styling gel and mousse"]),
    (204, "Deodorant", "Health and beauty", 2844, 3.2, 0.24, 1600, 85, ["Antiperspirants", "Deodorants"]),
    (205, "Skin care", "Health and beauty", 2844, 2.1, 0.07, 1800, 65, ["Facial moisturizers", "Hand and body lotions", "Sun care"]),
    (206, "Cosmetics", "Health and beauty", 2844, 2.4, 0.10, 2500, 50, ["Lip cosmetics", "Eye cosmetics", "Face cosmetics", "Nail polish"]),
    (207, "Oral care", "Health and beauty", 2844, 3.2, 0.34, 2200, 92, ["Toothpaste", "Mouthwash", "Toothbrushes"]),
    (211, "Cold and allergy remedies", "Health and beauty", 2834, 1.9, 0.10, 2800, 55, ["Cold remedies", "Allergy remedies", "Cough drops"]),
    (212, "Vitamins and supplements", "Health and beauty", 2834, 2.8, 0.02, 3000, 50, ["Multivitamins", "Herbal supplements", "Sports nutrition"]),
    (213, "Pain relievers", "Health and beauty", 2834, 2.3, 0.16, 2500, 75, ["Internal analgesics", "Topical analgesics"]),
    (214, "First aid", "Health and beauty", 3842, 1.05, 0.90, 600, 50, ["Bandages", "First aid ointments"]),
    (301, "Laundry care", "Household", 2841, 3.9, 0.40, 4500, 95, ["Laundry detergent", "Fabric softener", "Bleach"]),
    (302, "Dish detergent", "Household", 2841, 3.1, 0.30, 1500, 90, ["Hand dish detergent", "Automatic dish detergent"]),
    (303, "Bar soap and body wash", "Household", 2841, 3.1, 0.16, 1800, 90, ["Bar soap", "Body wash", "Liquid hand soap"]),
    (311, "Household cleaners", "Household", 2842, 2.5, 0.14, 1800, 85, ["All-purpose cleaners", "Bathroom cleaners", "Floor care"]),
    (312, "Air fresheners", "Household", 2842, 2.5, 0.24, 800, 60, ["Aerosol air fresheners", "Candles and gels"]),
    (321, "Paper towels and tissue", "Household", 2676, 4.8, 0.30, 6000, 95, ["Paper towels", "Bathroom tissue", "Facial tissue"]),
    (322, "Diapers", "Household", 2676, 5.2, 0.50, 3500, 20, ["Disposable diapers", "Training pants", "Baby wipes"]),
    (323, "Feminine hygiene", "Household", 2676, 3.1, 0.34, 1800, 45, ["Sanitary napkins", "Tampons"]),
]
# ProductLaunch-style labels that straddle two IRI categories: only the RA coding tells you
# which IRI category the launch belongs to (pp. 698-699).
AMBIGUOUS_PLA = {
    "Snack and nutrition bars": (111, 131),
    "Frozen desserts": (141, 142),
    "Juice and sports beverages": (104, 103),
    "Medicated skin care": (205, 214),
    "Personal cleansing": (303, 205),
}
SIC_DESC = {
    2022: "Cheese", 2024: "Ice cream and frozen desserts", 2026: "Fluid milk and yogurt",
    2032: "Canned specialties", 2033: "Canned fruits, vegetables and preserves",
    2035: "Pickles, sauces and salad dressings", 2037: "Frozen fruits, juices and vegetables",
    2038: "Frozen specialties", 2043: "Breakfast cereals", 2047: "Dog and cat food",
    2051: "Bread and bakery products", 2052: "Cookies and crackers",
    2064: "Candy and confectionery", 2066: "Chocolate and cocoa products", 2067: "Chewing gum",
    2086: "Soft drinks and carbonated waters", 2095: "Roasted coffee",
    2096: "Potato chips and similar snacks", 2099: "Food preparations, n.e.c.",
    2676: "Sanitary paper products", 2834: "Pharmaceutical preparations",
    2841: "Soap and detergents", 2842: "Specialty cleaning and polishing preparations",
    2844: "Perfumes, cosmetics and toilet preparations", 3842: "Surgical appliances and supplies",
}
# Share of firms whose dominant industry is each SIC (ASSUMED; tuned so that the firm-year
# means of purchase frequency and concentration resemble Table 2)
SIC_WEIGHTS = {
    2844: 0.21, 2834: 0.14, 2099: 0.06, 2086: 0.045, 2038: 0.035, 2064: 0.045, 2047: 0.03,
    2842: 0.045, 2841: 0.03, 2052: 0.025, 2096: 0.055, 2095: 0.02, 2035: 0.03, 2024: 0.03,
    2033: 0.025, 2037: 0.015, 2026: 0.015, 2022: 0.02, 2032: 0.05, 2043: 0.03, 2066: 0.02,
    2676: 0.02, 2051: 0.01, 2067: 0.04, 3842: 0.04,
}
MFR_POOL = {"Beverages": 25, "Food": 60, "Frozen": 20, "Dairy": 15, "Pet": 12,
            "Health and beauty": 60, "Household": 30}
STATES = ["NY", "NJ", "CA", "IL", "OH", "PA", "TX", "MN", "MI", "WI", "GA", "FL", "MA", "CT", "MO",
          "NC", "WA", "CO", "IN", "TN", "VA", "OR", "KY", "AZ", "UT", "MD", "LA", "IA", "NE", "SC"]
STATE_W = np.array([10, 8, 12, 8, 6, 6, 6, 5, 4, 4, 4, 4, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1], float)
FLAG_COLS = ["new_market", "new_positioning", "new_merchandising", "new_packaging",
             "new_formulation", "new_technology"]
FLAG_W = np.array([0.25, 0.15, 0.06, 0.14, 0.25, 0.15])

# --------------------------------------------------------------------------- #
# 2. Data-generating process (ASSUMED parameters; directions follow Table 3, p. 701)
# --------------------------------------------------------------------------- #
# Launch counts are a hurdle: P(any launch) is logistic, then n = 1 + negative binomial.
LAUNCH = {"m_ch": -0.15, "m_pv": 0.10, "sd_hi": 2.08, "sd_lo": 2.00, "n_major": 2, "major_mu": (95, 140),
          "m_gp": -0.1, "sd_gp": 1.3, "m_ap": -0.3, "sd_ap": 1.2, "k0": 0.6, "k1": 0.08, "kmax": 40.0,
          "h0": -1.10, "h1": 0.9, "hpub": 0.75, "hsize": 0.3, "pub": 0.35, "size": 0.60}
PUB_RAMP = [0.6, 0.7, 0.8, 0.9, 1.0]  # public effect builds up over event years 0..4 (p. 705)
SKU = {"base": 1.40, "pub": 0.18, "gp_mult": 2.0, "ln_n": -0.10, "pf": -0.07, "nb_k": 0.25, "firm_sd": 0.35,
       "p_topcode": 1.5e-4}
BT = {"base": -2.65, "firm_sd": 0.5, "pub": -0.60, "spike": 0.35, "seo": -0.30,
      "growth": 0.30, "instab": -0.06, "approp": 0.45, "hhi": 0.25}
BT_RAMP = [0.5, 0.65, 0.8, 0.95, 1.0]  # spike before the IPO, gradual decline after (p. 701)
NEWCAT = {"c0": 0.42, "pub": -0.60, "age": -0.006, "ln_n": -0.62, "pre": 0.10, "firm_sd": 0.25}


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def nb(r: np.random.Generator, mean, k: float) -> np.ndarray:
    """Negative binomial draws with the given mean and size parameter k (variance mu + mu^2/k)."""
    mean = np.maximum(np.asarray(mean, float), 1e-9)
    return r.negative_binomial(k, k / (k + mean))


def iso_dates(years, day_of_year) -> np.ndarray:
    d = (np.array(np.asarray(years) - 1970, dtype="datetime64[Y]").astype("datetime64[D]")
         + np.asarray(day_of_year).astype("timedelta64[D]"))
    return np.datetime_as_string(d, unit="D")


def random_date(r: np.random.Generator, year: int, lo_month: int = 1, hi_month: int = 12) -> str:
    m = int(r.integers(lo_month, hi_month + 1))
    d = int(r.integers(1, calendar.monthrange(year, m)[1] + 1))
    return f"{year}-{m:02d}-{d:02d}"


def month_end(year: int, month: int) -> str:
    return f"{year}-{month:02d}-{calendar.monthrange(year, month)[1]:02d}"


def zipf_shares(k: int, total: float, target_hhi: float) -> np.ndarray:
    """Shares of k listed manufacturers summing to `total` with a given sum of squares."""
    ranks = np.arange(1, k + 1, dtype=float)
    lo, hi = 0.0, 12.0
    for _ in range(80):
        a = (lo + hi) / 2
        s = ranks ** -a
        s = total * s / s.sum()
        if (s ** 2).sum() < target_hhi:
            lo = a
        else:
            hi = a
    return s


# --------------------------------------------------------------------------- #
# 3. IRI Marketing Factbook (category-year) and industry aggregates
# --------------------------------------------------------------------------- #
def build_iri(r: np.random.Generator):
    cats = pd.DataFrame(CATEGORIES, columns=["iri_code", "iri_category", "department", "sic", "pf", "hhi",
                                             "sales", "pen", "pla"])
    n_c = len(cats)
    sics = sorted(cats["sic"].unique())
    ind_shock = {s: ms.ar1(1, N_YEARS, phi=0.55, sigma=0.04, rng_=r)[0] for s in sics}
    sales = np.empty((n_c, N_YEARS))
    pf = np.empty((n_c, N_YEARS))
    pen = np.empty((n_c, N_YEARS))
    for c, row in cats.iterrows():
        g = r.normal(0.035, 0.02)
        sd = r.uniform(0.01, 0.04)
        lev = np.log(row["sales"] * 0.6) + r.normal(0, 0.1)
        path = np.empty(N_YEARS)
        path[0] = lev
        for t in range(1, N_YEARS):
            path[t] = path[t - 1] + g + ind_shock[row["sic"]][t] + sd * r.normal()
        sales[c] = np.exp(path)
        pf[c] = row["pf"] * np.exp(0.004 * (YEARS - 1995) + ms.ar1(1, N_YEARS, 0.7, 0.07, r)[0])
        pen[c] = np.clip(row["pen"] + ms.ar1(1, N_YEARS, 0.8, 1.5, r)[0], 3, 99)
    pf = np.clip(pf, 0.9, 15.9)

    # Listed manufacturers and their dollar shares (Factbook lists the top manufacturers plus an
    # "All other" line); manufacturers come from a department-level pool, so big ones span categories.
    pools = {}
    start_no = 1
    for dept, k in MFR_POOL.items():
        pools[dept] = [f"Mfr {i:03d}" for i in range(start_no, start_no + k)]
        start_no += k
    share_rows = []
    for c, row in cats.iterrows():
        target = row["hhi"]
        k = int(r.integers(4, 11))
        if target < 0.08:
            k, total = 10, r.uniform(0.5, 0.6)
        elif target > 0.6:
            total = r.uniform(0.93, 0.98)
        else:
            total = r.uniform(0.7, 0.92)
        total = max(total, np.sqrt(target) + 0.03)
        base = zipf_shares(k, total, target)
        pool = pools[row["department"]]
        w = 1.0 / np.arange(1, len(pool) + 1)
        names = r.choice(pool, size=k, replace=False, p=w / w.sum())
        noise = ms.ar1(k, N_YEARS, phi=0.85, sigma=0.10, rng_=r)
        tot_t = np.clip(total + ms.ar1(1, N_YEARS, 0.8, 0.015, r)[0], 0.4, 0.995)
        for t, yr in enumerate(YEARS):
            s = np.log(base) + noise[:, t]
            s = np.exp(s - s.max())
            s = tot_t[t] * s / s.sum()
            s_pct = np.round(100 * s, 1)
            order = np.argsort(-s_pct)
            for rank, j in enumerate(order, start=1):
                share_rows.append((row["iri_code"], int(yr), names[j], rank, s_pct[j]))
            share_rows.append((row["iri_code"], int(yr), "All other", np.nan,
                               round(100 - s_pct.sum(), 1)))
    shares = pd.DataFrame(share_rows, columns=["iri_code", "year", "manufacturer", "share_rank",
                                               "dollar_share_pct"])

    cat_year = pd.DataFrame({
        "iri_code": np.repeat(cats["iri_code"].values, N_YEARS),
        "iri_category": np.repeat(cats["iri_category"].values, N_YEARS),
        "department": np.repeat(cats["department"].values, N_YEARS),
        "year": np.tile(YEARS, n_c),
        "dollar_sales_musd": sales.ravel(),
        "hh_penetration_pct": pen.ravel(),
        "purchase_frequency": pf.ravel(),
    })
    crosswalk = pd.DataFrame({"iri_code": cats["iri_code"], "sic": cats["sic"],
                              "sic_description": cats["sic"].map(SIC_DESC)})
    return cats, cat_year, shares, crosswalk


def industry_year_measures(cat_year: pd.DataFrame, shares: pd.DataFrame, crosswalk: pd.DataFrame) -> pd.DataFrame:
    """Industry (SIC) x year controls built the way the README suggests (ASSUMED implementation)."""
    cy = cat_year.merge(crosswalk[["iri_code", "sic"]], on="iri_code")
    pf = cy.groupby(["sic", "year"])["purchase_frequency"].mean().rename("pf")
    sales = cy.groupby(["sic", "year"])["dollar_sales_musd"].sum().rename("ind_sales")
    sh = shares[shares["manufacturer"] != "All other"].merge(cy[["iri_code", "year", "sic", "dollar_sales_musd"]],
                                                             on=["iri_code", "year"])
    sh = sh.assign(m_sales=sh["dollar_share_pct"] / 100 * sh["dollar_sales_musd"])
    msales = sh.groupby(["sic", "year", "manufacturer"])["m_sales"].sum().reset_index()
    msales = msales.merge(sales.reset_index(), on=["sic", "year"])
    msales["sq"] = (msales["m_sales"] / msales["ind_sales"]) ** 2
    hhi = msales.groupby(["sic", "year"])["sq"].sum().rename("hhi")
    out = pd.concat([pf, sales, hhi], axis=1).reset_index().sort_values(["sic", "year"])
    out["growth3"] = out.groupby("sic")["ind_sales"].transform(lambda s: (s / s.shift(3)) ** (1 / 3) - 1)
    g1 = out.groupby("sic")["ind_sales"].transform(lambda s: s / s.shift(1) - 1)
    out["instab"] = g1.groupby(out["sic"]).transform(lambda s: s.rolling(5).std())
    return out.reset_index(drop=True)


# --------------------------------------------------------------------------- #
# 4. Firms: types, identifiers, windows, IPO / delisting events
# --------------------------------------------------------------------------- #
def build_firms(r: np.random.Generator) -> pd.DataFrame:
    sic_list = np.array(list(SIC_WEIGHTS))
    sic_p = np.array(list(SIC_WEIGHTS.values()))
    sic_p = sic_p / sic_p.sum()
    rows = []

    def base(ftype):
        return {"ftype": ftype, "sic": int(r.choice(sic_list, p=sic_p)), "incorp": "USA",
                "hq_state": str(r.choice(STATES, p=STATE_W / STATE_W.sum())),
                "ipo_date": None, "ipo_year": np.nan, "delist_date": None, "delist_year": np.nan,
                "delist_reason": None, "listing_start": None, "acq_extra": 0}

    def changeover_window(f, ipo_year, ipo_date, allow_delist=True):
        pre = min(ipo_year - FIRST_YEAR, MIN_PRE_POST + int(round(r.gamma(2.0, 3.4))))
        f.update(start=ipo_year - pre, ipo_year=ipo_year, ipo_date=ipo_date, end=LAST_YEAR)
        if allow_delist and r.random() < 0.68:
            d = ipo_year + 1 + int(r.geometric(0.17))  # >= 3 listed years incl. the IPO year (p. 698)
            if d <= LAST_YEAR - 1:
                reason = r.choice(["acquired", "went private", "dropped by exchange"], p=[0.7, 0.2, 0.1])
                ddate = random_date(r, d)
                if ddate <= ipo_date:
                    ddate = f"{d}-12-15"
                f.update(delist_year=d, delist_date=ddate, delist_reason=str(reason), end=d)
                if reason == "acquired":
                    f["acq_extra"] = int(r.integers(1, 5))
        return f

    ipo_years = np.repeat(list(IPO_PER_YEAR), list(IPO_PER_YEAR.values()))
    for y in ipo_years:
        f = base("CH")
        hi = 3 if y == 2009 else 12
        changeover_window(f, int(y), random_date(r, int(y), 1, hi))
        rows.append(f)
    for y, mlo in [(2009, 6), (2010, 1), (2010, 1)]:
        f = base("CH_LATE")
        f.update(start=int(r.integers(1994, 2004)), end=LAST_YEAR, ipo_year=y, ipo_date=random_date(r, y, mlo, 12))
        rows.append(f)
    for j in range(N_CH_SHORTPRE):
        f = base("CH_SHORTPRE")
        y = int(r.integers(1986, 1999))
        start = y + int(r.integers(1, 4)) if j < 2 else y - int(r.integers(1, 3))
        f.update(start=start, end=LAST_YEAR, ipo_year=y, ipo_date=random_date(r, y))
        rows.append(f)
    for ftype, n in [("CH_NONUS", N_CH_NONUS), ("CH_AMBIG", N_CH_AMBIG)]:
        for _ in range(n):
            f = base(ftype)
            y = int(r.choice(ipo_years))
            changeover_window(f, y, random_date(r, y, 1, 3 if y == 2009 else 12))
            rows.append(f)
    for ftype, n in [("PV", N_PRIVATE), ("PV_NONUS", N_PV_NONUS)]:
        for _ in range(n):
            f = base(ftype)
            start = FIRST_YEAR if r.random() < 0.27 else int(r.integers(1981, 2008))
            f.update(start=start, end=LAST_YEAR)
            rows.append(f)
    for j in range(N_GOING_PRIVATE):
        f = base("GP")
        if j < N_GOING_PRIVATE_3Y:
            d = int(r.integers(1985, 2009))
            start = max(FIRST_YEAR, d - MIN_PRE_POST - int(round(r.gamma(2.0, 3.0))))
        elif j < N_GOING_PRIVATE_3Y + 7:
            d = int(r.integers(1986, 2008))
            start = d - int(r.integers(1, 3))
        else:
            d = int(r.integers(2009, 2011))
            start = d - MIN_PRE_POST - int(r.integers(0, 10))
        f.update(start=start, end=LAST_YEAR, delist_year=d, delist_date=random_date(r, d),
                 delist_reason="went private", listing_start=random_date(r, int(r.integers(1955, 1980))))
        rows.append(f)
    for _ in range(N_ALWAYS_PUBLIC):
        f = base("AP")
        f.update(start=int(r.integers(1980, 1996)), end=LAST_YEAR,
                 listing_start=random_date(r, int(r.integers(1950, 1980))))
        rows.append(f)
    firms = pd.DataFrame(rows)
    for c in ["CH_NONUS", "PV_NONUS"]:
        m = firms["ftype"] == c
        firms.loc[m, "incorp"] = ["Canada", "United Kingdom", "Netherlands"][: int(m.sum())]
        firms.loc[m, "hq_state"] = None
    firms = firms.sample(frac=1.0, random_state=int(r.integers(1_000_000_000))).reset_index(drop=True)
    n = len(firms)
    firms["company_id"] = [f"C{v:05d}" for v in r.choice(np.arange(10000, 99999), n, replace=False)]

    # Founding years (ReferenceUSA); ages must be >= 2 in the first window year (Table 2 min = 2)
    found = np.empty(n)
    for i, f in firms.iterrows():
        if f["ftype"].startswith("CH"):
            age_ipo = int(np.clip(round(np.exp(r.normal(np.log(14), 0.85))), 3, 150))
            fy = f["ipo_year"] - age_ipo
        elif f["ftype"].startswith("PV"):
            fy = r.uniform(1840, 1950) if r.random() < 0.40 else r.uniform(1950, f["start"] - 2)
        elif f["ftype"] == "GP":
            fy = r.uniform(1880, 1975)
        else:
            fy = r.uniform(1850, 1965)
        found[i] = min(int(fy), f["start"] - 2)
    oldest = firms.index[firms["ftype"] == "PV"][0]
    found[oldest] = 1806  # Table 2: maximum firm age is 205 years
    firms["founding_year"] = found.astype(int)

    # Latent firm traits
    z = np.zeros(n)
    major = np.zeros(n, dtype=bool)
    for grp in ["CH", "PV"]:
        idx = np.flatnonzero(firms["ftype"] == grp)
        q = (np.arange(len(idx)) + 0.5) / len(idx)
        zq = np.sqrt(2) * _erfinv(2 * q - 1)
        perm = r.permutation(len(idx))
        z[idx] = zq[perm]
        major[idx[perm >= len(idx) - LAUNCH["n_major"]]] = True  # the very largest launchers
    other = ~firms["ftype"].isin(["CH", "PV"])
    z[other.values] = r.normal(size=int(other.sum()))
    zz = np.where(z > 0, LAUNCH["sd_hi"] * z, LAUNCH["sd_lo"] * z)  # right tail: a few very large launchers
    alpha = np.where(firms["ftype"].str.startswith("CH"), LAUNCH["m_ch"] + zz,
                     np.where(firms["ftype"].str.startswith("PV"), LAUNCH["m_pv"] + zz,
                              np.where(firms["ftype"] == "GP", LAUNCH["m_gp"] + LAUNCH["sd_gp"] * z,
                                       LAUNCH["m_ap"] + LAUNCH["sd_ap"] * z)))
    alpha[major] = np.log(r.uniform(*LAUNCH["major_mu"], int(major.sum())))
    firms["alpha"] = alpha
    firms["theta"] = r.normal(0, SKU["firm_sd"], n)
    firms["kappa"] = np.where(major, r.normal(-0.3, 0.15, n), r.normal(0, BT["firm_sd"], n))
    firms["u_nc"] = r.normal(0, NEWCAT["firm_sd"], n)
    firms["visibility"] = np.select([firms["ftype"].str.startswith("CH"), firms["ftype"].isin(["GP", "AP"])],
                                    [0.40, 0.15], 0.0)

    # Seasoned equity offerings (p. 704: max 9 per firm, mean .61, SD 1.40)
    seo_n = r.choice(np.arange(10), size=n, p=[0.75, 0.12, 0.045, 0.03, 0.02, 0.012, 0.008, 0.006, 0.005, 0.004])
    firms["n_seo"] = np.where(firms["ftype"].str.startswith("CH"), seo_n, 0)
    span = np.where(firms["ftype"] == "CH", firms["end"] - firms["ipo_year"], -1)
    firms.loc[int(np.argmax(span)), "n_seo"] = 9  # p. 704: the most active issuer has nine SEOs
    seo_dates = []
    for i, f in firms.iterrows():
        dates = []
        if f["n_seo"] > 0:
            hi_y = int(f["delist_year"]) if not np.isnan(f["delist_year"]) else LAST_YEAR
            if hi_y > f["ipo_year"]:
                ys = np.sort(r.integers(int(f["ipo_year"]) + 1, hi_y + 1, int(f["n_seo"])))
                dates = sorted(random_date(r, int(y)) for y in ys)
                if not np.isnan(f["delist_year"]):
                    dates = [d if d < f["delist_date"] else f"{int(f['delist_year'])}-01-02" for d in dates]
        seo_dates.append(dates)
    firms["seo_dates"] = seo_dates
    firms["n_seo"] = [len(d) for d in seo_dates]
    # Withdrawn IPO filings among private benchmark firms (ASSUMED overlap; p. 705 calls them a new sample)
    pv_idx = firms.index[firms["ftype"] == "PV"].to_numpy()
    wd = r.choice(pv_idx, N_WITHDRAWN_IPO, replace=False)
    firms["withdrawn_filing_year"] = np.nan
    for i in wd:
        lo = int(firms.at[i, "start"]) + 2
        if lo <= 2009:
            firms.at[i, "withdrawn_filing_year"] = int(r.integers(lo, 2010))
        else:
            firms.at[i, "withdrawn_filing_year"] = 2009
    # Acquirers of acquired changeover firms: always-public firms
    ap_ids = firms.loc[firms["ftype"] == "AP", "company_id"].to_numpy()
    firms["acquirer"] = None
    m = firms["delist_reason"] == "acquired"
    firms.loc[m, "acquirer"] = r.choice(ap_ids, int(m.sum()))
    # Compustat industry code disagrees with the directory for a few changeover firms (quirk)
    firms["sich_alt"] = np.nan
    m = firms["ftype"].str.startswith("CH") & (r.random(n) < 0.08)
    firms.loc[m, "sich_alt"] = r.choice(sic_list, int(m.sum()))
    return firms


def _erfinv(y: np.ndarray) -> np.ndarray:
    """Inverse error function (Giles' approximation, ample for quantile assignment)."""
    y = np.asarray(y, float)
    w = -np.log((1.0 - y) * (1.0 + y))
    out = np.empty_like(y)
    s = w < 5.0
    ws = w[s] - 2.5
    p = 2.81022636e-08
    for c in [3.43273939e-07, -3.5233877e-06, -4.39150654e-06, 0.00021858087, -0.00125372503,
              -0.00417768164, 0.246640727, 1.50140941]:
        p = c + p * ws
    out[s] = p * y[s]
    wl = np.sqrt(w[~s]) - 3.0
    p = -0.000200214257
    for c in [0.000100950558, 0.00134934322, -0.00367342844, 0.00573950773, -0.0076224613,
              0.00943887047, 1.00167406, 2.83297682]:
        p = c + p * wl
    out[~s] = p * y[~s]
    return out


# --------------------------------------------------------------------------- #
# 5. Compustat, CRSP, SDC, links
# --------------------------------------------------------------------------- #
DEPT_AD = {"Beverages": 0.06, "Food": 0.04, "Frozen": 0.035, "Dairy": 0.025, "Pet": 0.05,
           "Health and beauty": 0.08, "Household": 0.06}
DEPT_RD = {"Beverages": 0.008, "Food": 0.008, "Frozen": 0.006, "Dairy": 0.005, "Pet": 0.01,
           "Health and beauty": 0.025, "Household": 0.015}


def build_compustat(r, firms, cats, size_paths):
    sic_dept = cats.groupby("sic")["department"].first().to_dict()
    sics = sorted(SIC_WEIGHTS)
    ad_shock = {s: ms.ar1(1, N_YEARS + 2, 0.75, 0.12, r)[0] for s in sics}
    fye = [12, 6, 9, 3, 1, 4, 8, 10]
    fye_p = [0.62, 0.10, 0.10, 0.06, 0.04, 0.03, 0.03, 0.02]
    peers = pd.DataFrame({"sic": r.choice(sics, N_COMPUSTAT_ONLY), "ftype": "CS"})
    peers["sale0"] = r.normal(5.3, 1.2, len(peers))
    # gvkeys: one per listed firm, CH_AMBIG get gvkeys that the link table cannot resolve
    listed = firms[firms["ftype"].str.startswith("CH") | firms["ftype"].isin(["GP", "AP"])].index
    gv = ms.gvkeys(len(listed) + len(peers))
    gv = r.permutation(gv)
    firms["gvkey"] = np.nan
    firms.loc[listed, "gvkey"] = gv[: len(listed)]
    peers["gvkey"] = gv[len(listed):]
    a_mean = firms["alpha"].mean()
    firms["sale0"] = np.select([firms["ftype"] == "AP", firms["ftype"] == "GP"],
                               [r.normal(6.8, 1.0, len(firms)), r.normal(5.5, 0.9, len(firms))],
                               4.2 + 0.45 * (firms["alpha"] - a_mean) + r.normal(0, 0.6, len(firms)))
    rows = []

    def emit(gvkey, sic, sic_alt, sale0, years_, spath, ad_r, rd_r, rep_ad, rep_rd, fmonth, at_r, emp_r):
        for yr in years_:
            t = yr - FIRST_YEAR
            s_t = spath[t + 2] if spath is not None else 0.0
            sale = float(np.exp(sale0 + 0.9 * s_t + 0.035 * (yr - 1995) + r.normal(0, 0.08)))
            at = sale * at_r * float(np.exp(r.normal(0, 0.06)))
            emp = sale / (200 * emp_r) * float(np.exp(r.normal(0, 0.25)))
            xad = sale * ad_r * float(np.exp(ad_shock[sic][t + 2] + r.normal(0, 0.12)))
            xrd = sale * rd_r * float(np.exp(r.normal(0, 0.2)))
            sich = sic if np.isnan(sic_alt) else int(sic_alt)
            datayear = yr + (1 if fmonth <= 5 else 0)
            rows.append({"gvkey": int(gvkey), "fyear": int(yr), "datadate": month_end(datayear, fmonth),
                         "sale": sale, "at": at, "emp": emp,
                         "xad": xad if r.random() < rep_ad else np.nan,
                         "xrd": xrd if r.random() < rep_rd else np.nan,
                         "sich": sich if r.random() > 0.05 else np.nan})

    def firm_ratios(sic):
        dept = sic_dept[sic]
        ad_r = DEPT_AD[dept] * float(np.exp(r.normal(0, 0.4)))
        rd_r = DEPT_RD[dept] * (1.6 if sic == 2834 else 1.0) * float(np.exp(r.normal(0, 0.5)))
        rep_ad = 0.95 if r.random() < 0.7 else 0.03
        rep_rd = 0.95 if r.random() < 0.45 else 0.02
        return ad_r, rd_r, rep_ad, rep_rd

    for i in listed:
        f = firms.loc[i]
        if f["ftype"].startswith("CH"):
            back = int(r.choice([0, 1, 2], p=[0.4, 0.35, 0.25]))  # prospectus back-fill (quirk)
            y0 = int(f["ipo_year"]) - back
            y1 = int(f["delist_year"]) if not np.isnan(f["delist_year"]) else LAST_YEAR
            yrs = range(max(FIRST_YEAR, y0), y1 + 1)
        elif f["ftype"] == "GP":
            yrs = range(FIRST_YEAR, int(f["delist_year"]))
        else:
            yrs = range(FIRST_YEAR, LAST_YEAR + 1)
        ad_r, rd_r, rep_ad, rep_rd = firm_ratios(int(f["sic"]))
        emit(f["gvkey"], int(f["sic"]), f["sich_alt"], f["sale0"], yrs, size_paths[i], ad_r, rd_r, rep_ad, rep_rd,
             int(r.choice(fye, p=fye_p)), float(np.exp(r.normal(-0.05, 0.25))), float(np.exp(r.normal(0, 0.8))))
    for _, p in peers.iterrows():
        y0 = FIRST_YEAR if r.random() < 0.6 else int(r.integers(1981, 1996))
        y1 = LAST_YEAR if r.random() < 0.7 else int(r.integers(max(y0 + 10, 1995), 2012))
        ad_r, rd_r, rep_ad, rep_rd = firm_ratios(int(p["sic"]))
        spath = ms.ar1(1, N_YEARS + 2, 0.8, 0.2, r)[0]
        emit(p["gvkey"], int(p["sic"]), np.nan, p["sale0"], range(y0, min(y1, LAST_YEAR) + 1), spath, ad_r, rd_r,
             rep_ad, rep_rd, int(r.choice(fye, p=fye_p)), float(np.exp(r.normal(-0.05, 0.25))),
             float(np.exp(r.normal(0, 0.35))))
    comp = pd.DataFrame(rows).sort_values(["gvkey", "fyear"]).reset_index(drop=True)
    return comp


def appropriation_emphasis(comp: pd.DataFrame) -> pd.DataFrame:
    """Industry-year mean of (advertising - R&D) / assets; missing items treated as 0 (ASSUMED)."""
    c = comp.dropna(subset=["sich"]).copy()
    c["ae"] = (c["xad"].fillna(0) - c["xrd"].fillna(0)) / c["at"]
    c["sich"] = c["sich"].astype(int)
    return c.groupby(["sich", "fyear"])["ae"].mean().rename("approp").reset_index().rename(
        columns={"sich": "sic", "fyear": "year"})


# --------------------------------------------------------------------------- #
# 6. Launch-level data-generating process
# --------------------------------------------------------------------------- #
def simulate_launches(r, firms, cats, ind, size_paths):
    cat_codes = cats["iri_code"].to_numpy()
    cat_dept = dict(zip(cats["iri_code"], cats["department"]))
    cat_sic = dict(zip(cats["iri_code"], cats["sic"]))
    pla_labels = dict(zip(cats["iri_code"], cats["pla"]))
    amb_by_code = {}
    for lab, (c1, c2) in AMBIGUOUS_PLA.items():
        amb_by_code.setdefault(c1, []).append(lab)
        amb_by_code.setdefault(c2, []).append(lab)
    ind_key = ind.set_index(["sic", "year"])
    delta = r.normal(0, 0.06, N_YEARS)
    tau_bt = r.normal(0, 0.10, N_YEARS)
    tau_nc = r.normal(0, 0.10, N_YEARS)
    tau_sku = r.normal(0, 0.04, N_YEARS)

    # z-scores of the Eq. 5 moderators over main-sample firm-years (used only for public years)
    main = firms[firms["ftype"].isin(["CH", "PV"])]
    vals = []
    for _, f in main.iterrows():
        for yr in range(int(f["start"]), int(f["end"]) + 1):
            vals.append(ind_key.loc[(f["sic"], yr), ["growth3", "instab", "approp", "hhi"]].to_numpy(float))
    vals = np.array(vals)
    mu_m, sd_m = np.nanmean(vals, axis=0), np.nanstd(vals, axis=0)

    # marketer codes: 1-3 per company
    codes = r.choice(np.arange(10000, 99999), size=4000, replace=False)
    code_iter = iter(codes)
    link_rows, out, truth = [], [], []
    for i, f in firms.iterrows():
        n_codes = 1 + int(r.random() < 0.15) + int(r.random() < 0.04)
        f_codes = [f"MK{next(code_iter)}" for _ in range(n_codes)]
        link_rows += [(c, f["company_id"]) for c in f_codes]
        code_p = np.array([0.8] + [0.2 / (n_codes - 1)] * (n_codes - 1)) if n_codes > 1 else np.array([1.0])
        sic = int(f["sic"])
        c_ind = [c for c in cat_codes if cat_sic[c] == sic]
        c_dept = [c for c in cat_codes if cat_dept[c] == cat_dept[c_ind[0]] and c not in c_ind]
        k_base = 1 + int(r.poisson(0.35 * max(0.0, f["alpha"] + 1)))
        core = int(r.choice(c_ind))
        rest = [c for c in c_ind if c != core]
        r.shuffle(rest)
        extra = list(r.permutation(c_dept))
        base_cats = ([core] + rest + extra)[: max(1, k_base)]
        hist: list[int] = []
        hist_w: list[float] = []
        ftype = f["ftype"]
        ipo_y = f["ipo_year"]
        d_y = f["delist_year"]
        acq_end = min(LAST_YEAR, int(d_y + f["acq_extra"])) if f["delist_reason"] == "acquired" else None
        end = acq_end if acq_end is not None else LAST_YEAR
        seo_years = [int(d[:4]) for d in f["seo_dates"]]
        for yr in range(int(f["start"]), end + 1):
            t = yr - FIRST_YEAR
            k_ev = yr - ipo_y if not np.isnan(ipo_y) else np.nan
            post_deal = acq_end is not None and yr > d_y
            if ftype.startswith("CH"):
                public = (yr >= ipo_y) and (np.isnan(d_y) or yr <= d_y or post_deal)
                if public and not post_deal and k_ev >= 0:
                    pe = PUB_RAMP[min(int(k_ev), 4)]
                    pe_bt = BT_RAMP[min(int(k_ev), 4)]
                else:
                    pe = pe_bt = float(public)
            elif ftype == "GP":
                public = yr < d_y
                pe = float(public)
                pe_bt = 1.0  # going private does not restore breakthrough rates (no change found, pp. 703-704)
            elif ftype == "AP":
                public, pe, pe_bt = True, 1.0, 1.0
            else:
                public, pe, pe_bt = False, 0.0, 0.0
            P = float(public)
            s_t = size_paths[i][t + 2]
            p_any = ms.logistic(LAUNCH["h0"] + LAUNCH["h1"] * f["alpha"] + delta[t] + LAUNCH["hpub"] * pe
                                + LAUNCH["hsize"] * s_t - 0.5 * post_deal)
            mu = np.exp(f["alpha"] + delta[t] + LAUNCH["pub"] * pe + LAUNCH["size"] * s_t)
            if post_deal:
                mu *= 0.5
            k_disp = min(LAUNCH["kmax"], LAUNCH["k0"] + LAUNCH["k1"] * np.exp(f["alpha"]))
            n = 1 + int(nb(r, mu, k_disp)) if r.random() < p_any else 0
            if yr == f["start"]:
                n = max(n, 2)  # a firm enters the launch data with at least two products
            truth.append((f["company_id"], yr, n, P))
            if n == 0:
                continue
            # --- category of each launch (new-to-the-firm entries, pp. 698-699) ---
            if yr == f["start"]:
                kb = min(len(base_cats), n)
                hist = list(base_cats[:kb])
                hist_w = [3.0] + [1.0] * (kb - 1)
                cats_t = list(hist) + list(r.choice(hist, n - kb, p=np.array(hist_w) / sum(hist_w)))
            else:
                age = yr - f["founding_year"]
                pre = 1.0 if (not np.isnan(k_ev) and k_ev in (-2, -1)) else 0.0
                idx = (NEWCAT["c0"] + tau_nc[t] + NEWCAT["pub"] * P + NEWCAT["age"] * (age - 40)
                       + NEWCAT["ln_n"] * np.log1p(n) + NEWCAT["pre"] * pre + f["u_nc"])
                new = []
                if idx + r.normal() > 0:
                    m_new = 2 if (n >= 2 and r.random() < 0.03) else 1
                    for _ in range(m_new):
                        cand = [c for c in c_ind if c not in hist and c not in new]
                        if not cand or r.random() < 0.3:
                            cand = [c for c in c_dept if c not in hist and c not in new] or cand
                        if not cand:
                            cand = [c for c in cat_codes if c not in hist and c not in new]
                        new.append(int(r.choice(cand)))
                w = np.array(hist_w) / sum(hist_w)
                cats_t = new + list(r.choice(hist, n - len(new), p=w))
                hist += new
                hist_w += [1.0] * len(new)
            cats_t = np.array(cats_t, dtype=int)
            r.shuffle(cats_t)
            # --- SKUs per launch (innovation variety) ---
            pf_t = ind_key.at[(sic, yr), "pf"]
            lam = SKU["base"] * np.exp(f["theta"] + tau_sku[t] + SKU["pub"] * P * (SKU["gp_mult"] if ftype == "GP" else 1.0) + SKU["ln_n"] * (np.log1p(n) - 1.0)
                                       + SKU["pf"] * (pf_t - 4.0) + r.normal(0, 0.3, n))
            skus = np.minimum(1 + nb(r, lam, SKU["nb_k"]), 99)  # 99 = largest value in Table 2
            skus[r.random(n) < SKU["p_topcode"]] = 99  # rare full-assortment launches hit the top-code
            # --- breakthrough ratings ---
            seo_cum = sum(1 for y in seo_years if y <= yr) if public else 0
            zmod = (ind_key.loc[(sic, yr), ["growth3", "instab", "approp", "hhi"]].to_numpy(float) - mu_m) / sd_m
            zmod = np.nan_to_num(zmod)
            inter = P * (BT["growth"] * zmod[0] + BT["instab"] * zmod[1] + BT["approp"] * zmod[2] + BT["hhi"] * zmod[3])
            spike = 1.0 if (ftype.startswith("CH") and k_ev == -1) else 0.0
            logit = (BT["base"] + f["kappa"] + tau_bt[t] + BT["pub"] * pe_bt + BT["spike"] * spike + inter
                     + BT["seo"] * seo_cum)
            bt = r.random(n) < ms.logistic(logit)
            flags = np.zeros((n, 6), dtype=bool)
            for j in np.flatnonzero(bt):
                k = int(r.choice([1, 2, 3], p=[0.6, 0.3, 0.1]))
                flags[j, r.choice(6, k, replace=False, p=FLAG_W / FLAG_W.sum())] = True
            # --- labels, dates, marketer codes ---
            labels = []
            for c in cats_t:
                if c in amb_by_code and r.random() < 0.3:
                    labels.append(str(r.choice(amb_by_code[c])))
                else:
                    labels.append(str(r.choice(pla_labels[c])))
            doy = r.integers(0, 365, n)
            mk = r.choice(f_codes, n, p=code_p) if yr > f["start"] else np.repeat(f_codes[0], n)
            out.append(pd.DataFrame({"yr": yr, "doy": doy, "marketer_code": mk, "pla_category": labels,
                                     "true_iri": cats_t, "n_skus": skus, **{c: flags[:, j] for j, c in enumerate(FLAG_COLS)}}))
    launches = pd.concat(out, ignore_index=True)
    links = pd.DataFrame(link_rows, columns=["marketer_code", "company_id"])
    truth = pd.DataFrame(truth, columns=["company_id", "year", "n_true", "public"])
    return launches, links, truth, code_iter


def press_counts(r, firms, size_paths):
    """Factiva article counts per company-year and the yearly search-universe total (ASSUMED weighting)."""
    a_mean = firms["alpha"].mean()
    coverage = 400 * 1.11 ** (YEARS - FIRST_YEAR)  # archive coverage grows over time
    rows = []
    for i, f in firms.iterrows():
        last = int(f["delist_year"]) if f["delist_reason"] == "acquired" else LAST_YEAR
        for yr in range(max(FIRST_YEAR, int(f["start"]) - 2), last + 1):
            t = yr - FIRST_YEAR
            ipo_y, d_y = f["ipo_year"], f["delist_year"]
            if f["ftype"].startswith("CH"):
                public = yr >= ipo_y and (np.isnan(d_y) or yr <= d_y)
            elif f["ftype"] == "GP":
                public = yr < d_y
            else:
                public = f["ftype"] == "AP"
            runup = 0.35 if (f["ftype"].startswith("CH") and yr - ipo_y in (-2, -1, 0)) else 0.0  # IPO publicity
            lw = (-5.9 + 0.9 * (f["alpha"] - a_mean) + 0.8 * size_paths[i][t + 2] + f["visibility"]
                  + 0.25 * public + runup + r.normal(0, 0.5))
            rows.append((f["company_id"], yr, int(r.poisson(coverage[t] * np.exp(lw)))))
    counts = pd.DataFrame(rows, columns=["company_id", "year", "n_articles"])
    tot = counts.groupby("year")["n_articles"].sum()
    mult = 1.08 + 0.04 * r.random(len(tot))  # companies outside the directory add a few articles
    volume = pd.DataFrame({"year": tot.index.astype(int), "universe_articles": np.round(tot.values * mult).astype(int)})
    return counts, volume


# --------------------------------------------------------------------------- #
# 7. Assemble all raw files
# --------------------------------------------------------------------------- #
def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    cats, cat_year, shares, crosswalk = build_iri(r)
    firms = build_firms(r)
    size_paths = ms.ar1(len(firms), N_YEARS + 2, phi=0.8, sigma=0.2, rng_=r)
    comp = build_compustat(r, firms, cats, size_paths)
    ind = industry_year_measures(cat_year, shares, crosswalk)
    ind = ind.merge(appropriation_emphasis(comp), on=["sic", "year"], how="left")
    launches, links, truth, code_iter = simulate_launches(r, firms, cats, ind, size_paths)

    # Out-of-scope launch records ------------------------------------------------
    all_labels = [lab for labs in cats["pla"] for lab in labs]
    single = pd.DataFrame({
        "yr": r.integers(FIRST_YEAR, LAST_YEAR + 1, N_SINGLE_PRODUCT),
        "doy": r.integers(0, 365, N_SINGLE_PRODUCT),
        "marketer_code": [f"MK{next(code_iter)}" for _ in range(N_SINGLE_PRODUCT)],
        "pla_category": r.choice(all_labels, N_SINGLE_PRODUCT),
        "n_skus": np.minimum(1 + nb(r, np.full(N_SINGLE_PRODUCT, 0.9), 0.4), 99),
    })
    nocomp = pd.DataFrame({
        "yr": r.integers(FIRST_YEAR, LAST_YEAR + 1, N_NO_COMPANY),
        "doy": r.integers(0, 365, N_NO_COMPANY),
        "marketer_code": None,
        "pla_category": r.choice(all_labels, N_NO_COMPANY),
        "n_skus": np.minimum(1 + nb(r, np.full(N_NO_COMPANY, 1.0), 0.4), 99),
    })
    for df_ in (single, nocomp):
        bt = r.random(len(df_)) < 0.08
        for j, c in enumerate(FLAG_COLS):
            df_[c] = bt & (r.random(len(df_)) < FLAG_W[j] * 1.8)
    # incomplete copies of real launches (same company and category, ratings or category missing)
    inc = launches.iloc[r.choice(len(launches), N_INCOMPLETE, replace=False)].copy()
    inc["doy"] = np.minimum(inc["doy"] + r.integers(1, 20, N_INCOMPLETE), 364)
    inc["miss"] = np.where(r.random(N_INCOMPLETE) < 0.35, "category", "ratings")
    recs = pd.concat([launches.assign(miss=""), single.assign(miss="", true_iri=np.nan),
                      nocomp.assign(miss="", true_iri=np.nan), inc], ignore_index=True)
    recs["launch_date"] = iso_dates(recs["yr"].to_numpy(), recs["doy"].to_numpy())
    recs["sortkey"] = r.random(len(recs))
    recs = recs.sort_values(["launch_date", "sortkey"]).reset_index(drop=True)
    recs["record_id"] = [f"R{v:07d}" for v in range(1, len(recs) + 1)]
    flag_txt = {}
    for c in FLAG_COLS:
        flag_txt[c] = np.where(recs[c].astype(bool), "Y", "N").astype(object)
        flag_txt[c][(recs["miss"] == "ratings").to_numpy()] = None
    pla_cat = recs["pla_category"].astype(object).where(recs["miss"] != "category", None)
    pla = pd.DataFrame({"record_id": recs["record_id"], "launch_date": recs["launch_date"],
                        "marketer_code": recs["marketer_code"], "pla_category": pla_cat,
                        "n_skus": recs["n_skus"].astype(int), **flag_txt})

    # RA coding: two coders assign each categorised record of a linked company to an IRI category.
    coded = recs[recs["true_iri"].notna() & (recs["miss"] != "category")]
    true_c = coded["true_iri"].astype(int).to_numpy()
    lab = coded["pla_category"].to_numpy()
    ra1, ra2 = true_c.copy(), true_c.copy()
    cat_dept = dict(zip(cats["iri_code"], cats["department"]))
    dept_cats = {d: cats.loc[cats["department"] == d, "iri_code"].to_numpy() for d in cats["department"].unique()}
    for j in range(len(true_c)):
        if lab[j] in AMBIGUOUS_PLA:
            pair = AMBIGUOUS_PLA[lab[j]]
            other_c = pair[1] if true_c[j] == pair[0] else pair[0]
            if r.random() < 0.01:
                ra1[j] = other_c
            if r.random() < 0.10:
                ra2[j] = other_c
        elif r.random() < 0.002:
            pool = [c for c in dept_cats[cat_dept[true_c[j]]] if c != true_c[j]]
            ra2[j] = int(r.choice(pool))
    ra = pd.DataFrame({"record_id": coded["record_id"].to_numpy(), "ra1_iri_code": ra1, "ra2_iri_code": ra2})

    # Directory, identifiers, CRSP, SDC ----------------------------------------
    status = np.select(
        [firms["delist_reason"] == "acquired", firms["delist_reason"].isin(["went private", "dropped by exchange"]),
         firms["ftype"].str.startswith("PV")],
        ["Subsidiary of another company", "Private company", "Private company"], "Public company")
    found_rep = firms["founding_year"].astype(float).copy()
    ch_idx = firms.index[firms["ftype"] == "CH"].to_numpy()
    found_rep.loc[r.choice(ch_idx, 8, replace=False)] = np.nan  # not in ReferenceUSA -> CRSP fallback (p. 699)
    directory = pd.DataFrame({"company_id": firms["company_id"], "hq_state": firms["hq_state"],
                              "incorporation_country": firms["incorp"], "founding_year": found_rep,
                              "primary_sic": firms["sic"], "status_at_lookup": status})
    cusips = [f"Z{v:05d}" for v in r.choice(np.arange(10000, 99999), len(firms) + 10, replace=False)]
    firms["cusip6"] = cusips[: len(firms)]
    is_listed = firms["gvkey"].notna()
    has_sdc = is_listed | firms["withdrawn_filing_year"].notna()
    match = np.select([firms["ftype"] == "CH_AMBIG", is_listed, firms["withdrawn_filing_year"].notna()],
                      ["multiple candidate gvkeys", "unique match", "never listed"], "never listed")
    idl = pd.DataFrame({"company_id": firms["company_id"],
                        "cusip6": firms["cusip6"].where(has_sdc, None),
                        "gvkey": firms["gvkey"].where(firms["ftype"] != "CH_AMBIG"),
                        "compustat_match": match})
    crsp_rows = []
    permnos = ms.permnos(int(is_listed.sum()), rng_=r)
    for p_, (_, f) in zip(permnos, firms[is_listed].iterrows()):
        if f["ftype"].startswith("CH"):
            start = str((pd.Timestamp(f["ipo_date"]) + pd.Timedelta(days=int(r.integers(0, 2)))).date())
            exch = str(r.choice(["NASDAQ", "NYSE", "AMEX"], p=[0.7, 0.2, 0.1]))
        else:
            start = f["listing_start"]
            exch = str(r.choice(["NYSE", "NASDAQ", "AMEX"], p=[0.7, 0.2, 0.1]))
        crsp_rows.append({"permno": int(p_), "gvkey": int(f["gvkey"]), "listing_start": start,
                          "listing_end": f["delist_date"], "delist_reason": f["delist_reason"] or "still listed",
                          "exchange": exch})
    crsp = pd.DataFrame(crsp_rows)

    issues = []
    for _, f in firms[firms["ftype"].str.startswith("CH")].iterrows():
        ipo_d = pd.Timestamp(f["ipo_date"])
        filing = str((ipo_d - pd.Timedelta(days=int(r.integers(60, 200)))).date())
        amt = float(np.exp(r.normal(np.log(35), 0.8))) if r.random() < 0.5 else np.nan  # 104 of 207 (p. 704)
        issues.append((f["cusip6"], "IPO", filing, f["ipo_date"], None, amt))
        for d in f["seo_dates"]:
            fd = str((pd.Timestamp(d) - pd.Timedelta(days=int(r.integers(20, 90)))).date())
            issues.append((f["cusip6"], "Follow-on offering", fd, d, None,
                           float(np.exp(r.normal(np.log(60), 0.8))) if r.random() < 0.8 else np.nan))
    for _, f in firms[firms["withdrawn_filing_year"].notna()].iterrows():
        fd = random_date(r, int(f["withdrawn_filing_year"]))
        wd = str((pd.Timestamp(fd) + pd.Timedelta(days=int(r.integers(90, 400)))).date())
        issues.append((f["cusip6"], "IPO", fd, None, wd, np.nan))
    sdc_ni = pd.DataFrame(issues, columns=["cusip6", "issue_type", "filing_date", "issue_date", "withdrawn_date",
                                           "offer_amount_musd"])
    sdc_ni = sdc_ni.sort_values(["filing_date", "cusip6"]).reset_index(drop=True)
    sdc_ni.insert(0, "issue_id", [f"NI{v:05d}" for v in range(1, len(sdc_ni) + 1)])

    deals = []
    cus = dict(zip(firms["company_id"], firms["cusip6"]))
    for _, f in firms[firms["delist_reason"].notna()].iterrows():
        eff = pd.Timestamp(f["delist_date"])
        ann = str((eff - pd.Timedelta(days=int(r.integers(60, 240)))).date())
        if f["delist_reason"] == "acquired":
            deals.append((ann, f["delist_date"], f["cusip6"], cus[f["acquirer"]], "Acquisition", 100.0, "Completed"))
        elif f["delist_reason"] == "went private":
            deals.append((ann, f["delist_date"], f["cusip6"], None, "Leveraged buyout", 100.0, "Completed"))
    pool_t = firms[firms["ftype"].isin(["CH", "PV"])]["cusip6"].to_numpy()
    ap_c = firms.loc[firms["ftype"] == "AP", "cusip6"].to_numpy()
    for _ in range(8):  # minority stakes: no change of control (quirk)
        y = int(r.integers(1988, 2011))
        d = random_date(r, y)
        deals.append((d, d, str(r.choice(pool_t)), str(r.choice(ap_c)), "Stake purchase",
                      float(r.choice([10.0, 15.0, 19.9, 25.0, 33.0])), "Completed"))
    for _ in range(5):  # announced but withdrawn deals (quirk)
        y = int(r.integers(1988, 2011))
        deals.append((random_date(r, y), None, str(r.choice(pool_t)), str(r.choice(ap_c)), "Acquisition", 100.0,
                      "Withdrawn"))
    sdc_ma = pd.DataFrame(deals, columns=["date_announced", "date_effective", "target_cusip6", "acquirer_cusip6",
                                          "deal_type", "pct_acquired", "deal_status"])
    sdc_ma = sdc_ma.sort_values(["date_announced", "target_cusip6"]).reset_index(drop=True)
    sdc_ma.insert(0, "deal_id", [f"MA{v:05d}" for v in range(1, len(sdc_ma) + 1)])

    counts, volume = press_counts(r, firms, size_paths)

    comp_out = comp.copy()
    comp_out["sich"] = comp_out["sich"].astype("Int64")
    ind_cols = ["iri_code", "iri_category", "department", "year", "dollar_sales_musd", "hh_penetration_pct",
                "purchase_frequency"]
    return {
        "productlaunch_records.csv": pla,
        "ra_category_coding.csv": ra,
        "link_marketer_company.csv": links.sort_values("marketer_code").reset_index(drop=True),
        "referenceusa_directory.csv": directory.sort_values("company_id").reset_index(drop=True),
        "identifier_links.csv": idl.assign(gvkey=idl["gvkey"].astype("Int64")).sort_values("company_id").reset_index(drop=True),
        "crsp_listing_spells.csv": crsp.sort_values("permno").reset_index(drop=True),
        "compustat_funda.csv": comp_out,
        "sdc_new_issues.csv": sdc_ni,
        "sdc_mergers.csv": sdc_ma,
        "factiva_article_counts.csv": counts,
        "factiva_yearly_volume.csv": volume,
        "iri_factbook_category_year.csv": cat_year[ind_cols],
        "iri_factbook_manufacturer_shares.csv": shares,
        "crosswalk_iri_sic.csv": crosswalk,
    }


FLAG_DESC = {
    "new_market": "Launch targets a market new to the product type",
    "new_positioning": "Substantially new consumer benefit through positioning",
    "new_merchandising": "Substantially new consumer benefit through merchandising",
    "new_packaging": "Substantially new consumer benefit through packaging",
    "new_formulation": "Substantially new consumer benefit through formulation",
    "new_technology": "Substantially new consumer benefit through technology",
}
CODEBOOK = {
    "productlaunch_records.csv": {
        "description": "One row per new product introduction recorded by the launch-tracking service, "
                       "including records the paper drops (no company, incomplete ratings, one-product companies).",
        "mimics": "Datamonitor ProductLaunch Analytics (U.S. CPG introductions, 1980-2011)",
        "unit": "product introduction (launch record)",
        "key": ["record_id"],
        "columns": {
            "record_id": "Synthetic launch record identifier (chronological)",
            "launch_date": ("Date the introduction was recorded", "YYYY-MM-DD"),
            "marketer_code": "Code of the marketing company as recorded at launch; blank = company not identified. "
                             "Several codes can belong to one firm (see link_marketer_company.csv)",
            "pla_category": "Launch-database product category label; blank = category not recorded. "
                            "Some labels span two IRI categories",
            "n_skus": ("Number of SKUs (sizes, flavors, formulations) introduced with the launch", "count, 1-99"),
            **{c: (d + "; blank = launch not rated", "Y / N / blank") for c, d in FLAG_DESC.items()},
        },
    },
    "ra_category_coding.csv": {
        "description": "Two research assistants' independent assignment of each categorised launch record of a "
                       "linked company to an IRI Marketing Factbook category.",
        "mimics": "Research-assistant coding from product descriptions (pp. 698-699)",
        "unit": "launch record",
        "key": ["record_id"],
        "columns": {
            "record_id": "Launch record identifier (productlaunch_records.csv)",
            "ra1_iri_code": "IRI category code assigned by coder 1 (see iri_factbook_category_year.csv)",
            "ra2_iri_code": "IRI category code assigned by coder 2",
        },
    },
    "link_marketer_company.csv": {
        "description": "Match of launch-database marketer codes to directory companies (one firm can have "
                       "several marketer codes). Codes of one-launch companies were never looked up.",
        "mimics": "Research team's name match of ProductLaunch companies to ReferenceUSA",
        "unit": "marketer code",
        "key": ["marketer_code"],
        "columns": {
            "marketer_code": "Launch-database marketer code",
            "company_id": "Synthetic directory company identifier",
        },
    },
    "referenceusa_directory.csv": {
        "description": "One row per company found in the business directory, with location, incorporation, "
                       "founding year, industry and status at the time of the look-up.",
        "mimics": "ReferenceUSA business directory",
        "unit": "company",
        "key": ["company_id"],
        "columns": {
            "company_id": "Synthetic company identifier",
            "hq_state": "U.S. state of headquarters (blank if headquartered abroad)",
            "incorporation_country": "Country of incorporation",
            "founding_year": ("Founding year; blank when the directory has no entry", "year"),
            "primary_sic": "Primary four-digit SIC code in the directory",
            "status_at_lookup": "Ownership status when looked up (a snapshot, not a history)",
        },
    },
    "identifier_links.csv": {
        "description": "Identifiers that connect directory companies to SDC (CUSIP-style issuer code) and "
                       "Compustat/CRSP (gvkey), with the outcome of the Compustat look-up.",
        "mimics": "Research team's identifier crosswalk",
        "unit": "company",
        "key": ["company_id"],
        "columns": {
            "company_id": "Synthetic company identifier",
            "cusip6": "Synthetic six-character issuer code used by SDC (blank if the company never filed)",
            "gvkey": "Synthetic Compustat company key (blank if never listed or no unambiguous match)",
            "compustat_match": "Outcome of the Compustat look-up",
        },
    },
    "crsp_listing_spells.csv": {
        "description": "One row per listed security: first and last trading dates and the reason trading ended.",
        "mimics": "CRSP stock header / delisting information",
        "unit": "security (listing spell)",
        "key": ["permno"],
        "columns": {
            "permno": "Synthetic CRSP-style security key",
            "gvkey": "Synthetic Compustat company key (CRSP-Compustat link)",
            "listing_start": ("First trading date", "YYYY-MM-DD"),
            "listing_end": ("Last trading date; blank if still trading at the end of 2011", "YYYY-MM-DD"),
            "delist_reason": "Why trading ended (acquired, went private, dropped by exchange, still listed)",
            "exchange": "Listing exchange",
        },
    },
    "compustat_funda.csv": {
        "description": "Annual accounting items of listed CPG firms (sample firms in listed years, prospectus "
                       "back-fill before some IPOs, and industry peers without launch records).",
        "mimics": "Compustat North America Fundamentals Annual",
        "unit": "firm-fiscal year",
        "key": ["gvkey", "fyear"],
        "columns": {
            "gvkey": "Synthetic Compustat company key",
            "fyear": "Fiscal year (Compustat convention: fiscal years ending January-May belong to the prior year)",
            "datadate": ("Fiscal year-end date", "YYYY-MM-DD"),
            "sale": ("Net sales", "USD millions"),
            "at": ("Total assets", "USD millions"),
            "emp": ("Employees", "thousands"),
            "xad": ("Advertising expense; blank = not reported", "USD millions"),
            "xrd": ("R&D expense; blank = not reported", "USD millions"),
            "sich": ("Historical four-digit SIC code; blank = not reported", "SIC code"),
        },
    },
    "sdc_new_issues.csv": {
        "description": "Equity issues by the companies: IPOs, follow-on (seasoned) offerings and IPO filings "
                       "that were withdrawn.",
        "mimics": "SDC Platinum Global New Issues (with S-1 filing dates from EDGAR)",
        "unit": "equity issue or filing",
        "key": ["issue_id"],
        "columns": {
            "issue_id": "Synthetic issue identifier",
            "cusip6": "Synthetic six-character issuer code (see identifier_links.csv)",
            "issue_type": "IPO or follow-on offering",
            "filing_date": ("Registration filing date", "YYYY-MM-DD"),
            "issue_date": ("Date the issue was completed; blank if withdrawn", "YYYY-MM-DD"),
            "withdrawn_date": ("Date the filing was withdrawn; blank if completed", "YYYY-MM-DD"),
            "offer_amount_musd": ("Proceeds of the offer; blank = not available", "USD millions"),
        },
    },
    "sdc_mergers.csv": {
        "description": "Announced deals in which a company in the files was the target.",
        "mimics": "SDC Platinum Mergers & Acquisitions",
        "unit": "deal",
        "key": ["deal_id"],
        "columns": {
            "deal_id": "Synthetic deal identifier",
            "date_announced": ("Announcement date", "YYYY-MM-DD"),
            "date_effective": ("Completion date; blank if not completed", "YYYY-MM-DD"),
            "target_cusip6": "Issuer code of the target",
            "acquirer_cusip6": "Issuer code of the acquirer (blank for management or investor groups)",
            "deal_type": "Acquisition, leveraged buyout or minority stake purchase",
            "pct_acquired": ("Share of the target acquired in the deal", "percent"),
            "deal_status": "Completed or withdrawn",
        },
    },
    "factiva_article_counts.csv": {
        "description": "Number of newspaper articles mentioning the company per calendar year.",
        "mimics": "Factiva news search by company name",
        "unit": "company-year",
        "key": ["company_id", "year"],
        "columns": {
            "company_id": "Synthetic company identifier",
            "year": "Calendar year",
            "n_articles": ("Articles about the company in the year", "count"),
        },
    },
    "factiva_yearly_volume.csv": {
        "description": "Total articles retrieved for the whole search universe per year (used to weight the "
                       "company counts; the archive's coverage grows over time).",
        "mimics": "Factiva search totals (ASSUMED weighting base; see README)",
        "unit": "year",
        "key": ["year"],
        "columns": {
            "year": "Calendar year",
            "universe_articles": ("Articles retrieved for all companies searched", "count"),
        },
    },
    "iri_factbook_category_year.csv": {
        "description": "Category-level market facts per year.",
        "mimics": "IRI Marketing Factbook (category pages)",
        "unit": "IRI category-year",
        "key": ["iri_code", "year"],
        "columns": {
            "iri_code": "IRI category code (synthetic numbering)",
            "iri_category": "IRI category name",
            "department": "Store department of the category",
            "year": "Calendar year",
            "dollar_sales_musd": ("Category dollar sales", "USD millions"),
            "hh_penetration_pct": ("Share of households buying the category in the year", "percent"),
            "purchase_frequency": ("Purchase occasions per buying household per year", "trips per year"),
        },
    },
    "iri_factbook_manufacturer_shares.csv": {
        "description": "Dollar shares of the leading manufacturers in each category-year, plus an 'All other' line.",
        "mimics": "IRI Marketing Factbook (manufacturer share tables)",
        "unit": "category-year-manufacturer",
        "key": ["iri_code", "year", "manufacturer"],
        "columns": {
            "iri_code": "IRI category code",
            "year": "Calendar year",
            "manufacturer": "Synthetic manufacturer label ('All other' = remaining manufacturers)",
            "share_rank": ("Rank among listed manufacturers (blank for 'All other')", "1 = largest"),
            "dollar_share_pct": ("Share of category dollar sales (rounded to 0.1)", "percent"),
        },
    },
    "crosswalk_iri_sic.csv": {
        "description": "Assignment of each IRI category to the four-digit SIC industry it belongs to "
                       "(ASSUMED; stands in for the authors' undocumented matching).",
        "mimics": "Researcher-built crosswalk (not a commercial source)",
        "unit": "IRI category",
        "key": ["iri_code"],
        "columns": {
            "iri_code": "IRI category code",
            "sic": "Four-digit SIC code of the industry",
            "sic_description": "Short description of the SIC industry",
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    dec = {"productlaunch_records.csv": 0, "compustat_funda.csv": 3, "sdc_new_issues.csv": 1,
           "iri_factbook_category_year.csv": 2, "iri_factbook_manufacturer_shares.csv": 1}
    for name, df in build(r).items():
        ms.save_csv(df, DATA_DIR, name, decimals=dec.get(name, 3))
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
