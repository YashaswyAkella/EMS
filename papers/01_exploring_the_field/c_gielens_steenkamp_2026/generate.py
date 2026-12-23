"""
Synthetic raw data for:
    Gielens, K., & Steenkamp, J.-B. E. M. (2026), "An Investigation into the Evolution of
    Marketing-Mix Effectiveness: An Empirics-First Approach," Journal of Marketing, 90(4), 165-191.

Built from the open-access HTML full text (CC BY 4.0). The HTML has no page numbers, so the
pointers below name sections, tables, equations and footnotes. Web Appendices A-C (countries,
categories, summary statistics) were not consulted.

What the paper describes (paraphrased):
    - Household panels from Kantar, GfK and IRI (made available through AiMark) in 34 countries;
      purchases are recorded per consumer with SKU details and dates, and the authors aggregate
      them to weekly brand-category-country series (Data and Measures: Sample Composition)
          -> data/sku_week_purchases.csv  (SKU x week purchase totals of the panel sample)
             data/products.csv, data/brands.csv, data/periods.csv,
             data/countries.csv, data/categories.csv
    - distribution: each month, the share of a brand's SKUs that each retailer carries,
      averaged with the retailer's grocery share of the previous month as weight
      (Variable Operationalization; fn. 9)
          -> data/brand_retailer_month.csv, data/retailer_grocery_share.csv, data/retailers.csv
    - retailer concentration, promotion pressure, new products, purchase frequency and
      penetration (Table 4)
          -> data/category_retailer_month.csv, data/category_month_kpis.csv
    - brand reach across categories and countries (Table 4)     -> data/brand_footprint.csv
    - e-commerce and hard-discounter shares from Euromonitor (Table 4)
          -> data/euromonitor_channels.csv
    - market size, GDP per capita and its growth (Euromonitor), the Gini index (World Bank),
      and three Hofstede dimensions (Table 4); the inflation control of Eq. 1
          -> data/country_indicators.csv, data/cpi_monthly.csv
Answer keys (not part of any real delivery): answer_key_brands.csv,
answer_key_elasticity_paths.csv, answer_key_moderator_effects.csv.

Scale: 12 of the 34 countries, 4 of the 85 categories and about 190 focal brands (the paper
has 16,642), so the files stay small. README.md, Sections 1 and 5, maps this extract to the
full design and lists every assumption.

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

TITLE = "Gielens & Steenkamp (2026), An Investigation into the Evolution of Marketing-Mix Effectiveness"
SEED = 20270126
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants
# --------------------------------------------------------------------------- #
# Calendar. Panels run "up to 2020" (Sample Composition); the longest (Germany, UK) span
# 16 years, so the weekly grid starts with the week ending Sunday 2005-01-02.
N_WEEKS = 835
WEEK_END = pd.date_range("2005-01-02", periods=N_WEEKS, freq="7D")
PERIOD_BASE = 783  # the provider's running week number of the first week (assumed numbering)
WEEK_MONTH = np.array(WEEK_END.strftime("%Y-%m"))
MONTHS = np.array([f"{y}-{m:02d}" for y in range(2004, 2021) for m in range(1, 13)])[11:]
M_INDEX = {m: i for i, m in enumerate(MONTHS)}  # 2004-12 ... 2020-12 (one lead month)
W2M = np.array([M_INDEX[m] for m in WEEK_MONTH])
N_MONTHS = len(MONTHS)
YEARS = np.arange(2005, 2021)
WOY = (WEEK_END.dayofyear.values - 1) / 365.25  # fraction of the year, for seasonality

# The 34 countries and their regional grouping (Sample Composition; fn. 6). Table 7 uses five
# regions; where a country sits in them is our reading (the Middle East is not a Table 7 row).
STUDY_COUNTRIES = [
    ("CN", "China", "South/East Asia"), ("IN", "India", "South/East Asia"),
    ("ID", "Indonesia", "South/East Asia"), ("TH", "Thailand", "South/East Asia"),
    ("TW", "Taiwan", "South/East Asia"), ("VN", "Vietnam", "South/East Asia"),
    ("TR", "Turkey", "Middle East"),
    ("AR", "Argentina", "South America"), ("BO", "Bolivia", "South America"),
    ("BR", "Brazil", "South America"), ("CL", "Chile", "South America"),
    ("CO", "Colombia", "South America"), ("EC", "Ecuador", "South America"),
    ("PE", "Peru", "South America"),
    ("CAM", "Central American region (Guatemala, Costa Rica, Panama)", "North America"),
    ("MX", "Mexico", "North America"), ("US", "United States", "North America"),
    ("CZ", "Czech Republic", "Eastern Europe"), ("HU", "Hungary", "Eastern Europe"),
    ("PL", "Poland", "Eastern Europe"), ("RO", "Romania", "Eastern Europe"),
    ("RU", "Russia", "Eastern Europe"), ("SK", "Slovakia", "Eastern Europe"),
    ("AT", "Austria", "Western Europe"), ("BE", "Belgium", "Western Europe"),
    ("DE", "Germany", "Western Europe"), ("DK", "Denmark", "Western Europe"),
    ("ES", "Spain", "Western Europe"), ("FR", "France", "Western Europe"),
    ("IE", "Ireland", "Western Europe"), ("IT", "Italy", "Western Europe"),
    ("NL", "Netherlands", "Western Europe"), ("SE", "Sweden", "Western Europe"),
    ("GB", "United Kingdom", "Western Europe"),
]
T7_REGION = {"South/East Asia": "Asia", "Middle East": "", "South America": "Latin America",
             "North America": "North America", "Eastern Europe": "Eastern Europe",
             "Western Europe": "Western Europe"}
REGIONS = ["Western Europe", "Eastern Europe", "Asia", "Latin America", "North America"]

# The 12 countries in this extract. First panel years: Ireland and Vietnam (5 years) and
# Germany and the UK (16 years) are stated; the others are assumed. Provider, panel size,
# currency rates, price levels, population, GDP per capita, real growth and inflation are
# synthetic approximations.
#   iso: provider, first year, panel households, currency, LC per USD, price level (US = 1),
#        population (m), GDP per capita (USD), real growth (%/yr), inflation (%/yr), peer
EXTRACT = {
    "DE": ("GfK", 2005, 30000, "EUR", 0.80, 0.95, 81.5, 44000, 1.3, 1.4, "AT"),
    "AT": ("GfK", 2009, 8000, "EUR", 0.80, 1.00, 8.6, 48000, 1.2, 1.9, "DE"),
    "GB": ("Kantar", 2005, 30000, "GBP", 0.68, 0.95, 64.5, 42000, 1.5, 2.2, "IE"),
    "IE": ("Kantar", 2016, 6000, "EUR", 0.80, 1.05, 4.7, 52000, 5.5, 0.4, "GB"),
    "PL": ("GfK", 2010, 10000, "PLN", 3.50, 0.55, 38.0, 13500, 3.4, 1.6, "CZ"),
    "CZ": ("GfK", 2011, 6000, "CZK", 21.0, 0.60, 10.5, 19500, 2.2, 1.6, "PL"),
    "VN": ("Kantar", 2016, 5000, "VND", 22000.0, 0.40, 90.0, 1900, 6.0, 3.5, "TH"),
    "TH": ("Kantar", 2011, 6000, "THB", 32.0, 0.50, 67.0, 5900, 2.8, 1.2, "VN"),
    "CL": ("Kantar", 2012, 5000, "CLP", 650.0, 0.70, 17.5, 15000, 2.6, 3.0, "PE"),
    "PE": ("Kantar", 2013, 5000, "PEN", 3.20, 0.55, 30.5, 6400, 3.6, 2.6, "CL"),
    "MX": ("Kantar", 2011, 12000, "MXN", 17.0, 0.55, 118.0, 9700, 2.1, 4.0, "US"),
    "US": ("IRI", 2008, 60000, "USD", 1.00, 1.00, 315.0, 51000, 2.0, 1.7, "MX"),
}
XC = list(EXTRACT)  # extract country codes, fixed order
C_REGION = {c: T7_REGION[dict((a, g) for a, _, g in STUDY_COUNTRIES)[c]] for c in XC}
PEER_GROUP = {"DE": 0, "AT": 0, "GB": 1, "IE": 1, "PL": 2, "CZ": 2, "VN": 3, "TH": 3,
              "CL": 4, "PE": 4, "MX": 5, "US": 5}

# 85 categories (Sample Composition). The paper's list is in Web Appendix B, which we did not
# consult: the list below is ours. Only the first four carry panel data in this extract.
#   code: name, product type (Table 7 panels)
CATEGORY_LIST = [
    ("COF", "Coffee", "F"), ("CSD", "Carbonated soft drinks", "F"), ("LAU", "Laundry detergents", "H"),
    ("TPA", "Toothpaste", "P"),
    ("TEA", "Tea", "F"), ("WAT", "Bottled water", "F"), ("JUI", "Fruit juices and nectars", "F"),
    ("ENE", "Energy drinks", "F"), ("BEE", "Beer", "F"), ("RTD", "Ready-to-drink tea and coffee", "F"),
    ("MIL", "Milk", "F"), ("YOG", "Yogurt", "F"), ("CHE", "Cheese", "F"), ("BUT", "Butter", "F"),
    ("MAR", "Margarine and spreads", "F"), ("CRM", "Cream", "F"), ("EGG", "Eggs", "F"),
    ("CER", "Breakfast cereals", "F"), ("BRD", "Packaged bread", "F"), ("BIS", "Biscuits", "F"),
    ("CRA", "Crackers", "F"), ("CHO", "Chocolate confectionery", "F"),
    ("SUG", "Sugar confectionery", "F"), ("GUM", "Chewing gum", "F"), ("ICE", "Ice cream", "F"),
    ("SNK", "Savory snacks", "F"), ("NUT", "Nuts", "F"), ("PAS", "Pasta", "F"), ("RIC", "Rice", "F"),
    ("NOO", "Instant noodles", "F"), ("FLO", "Flour", "F"), ("SGR", "Sugar", "F"),
    ("OIL", "Cooking oil", "F"), ("SAU", "Cooking sauces", "F"), ("KET", "Ketchup", "F"),
    ("MAY", "Mayonnaise", "F"), ("SOU", "Soups", "F"), ("CVE", "Canned vegetables", "F"),
    ("CFI", "Canned fish", "F"), ("FVE", "Frozen vegetables", "F"), ("FRM", "Frozen ready meals", "F"),
    ("PMT", "Processed meat", "F"), ("BAB", "Baby food", "F"), ("INF", "Infant formula", "F"),
    ("DOG", "Dog food", "F"), ("CAT", "Cat food", "F"), ("JAM", "Jams and honey", "F"),
    ("SPR", "Sweet spreads", "F"), ("COC", "Cocoa drinks", "F"), ("PMK", "Powdered milk", "F"),
    ("SEA", "Seasonings", "F"), ("BOU", "Bouillon", "F"), ("DES", "Desserts", "F"),
    ("BAR", "Cereal bars", "F"), ("CRE", "Coffee creamers", "F"),
    ("SOF", "Fabric softeners", "H"), ("DSH", "Dishwashing liquids", "H"),
    ("ADW", "Automatic dishwashing", "H"), ("SUR", "Surface cleaners", "H"),
    ("TOI", "Toilet cleaners", "H"), ("BLE", "Bleach", "H"), ("AIR", "Air fresheners", "H"),
    ("INS", "Insecticides", "H"), ("TIS", "Toilet tissue", "H"), ("KIT", "Kitchen towels", "H"),
    ("FAC", "Facial tissues", "H"), ("BAG", "Refuse bags", "H"),
    ("TBR", "Toothbrushes", "P"), ("MOU", "Mouthwash", "P"), ("SHA", "Shampoo", "P"),
    ("CON", "Hair conditioner", "P"), ("SHO", "Shower gel", "P"), ("SOA", "Bar soap", "P"),
    ("DEO", "Deodorants", "P"), ("BOD", "Body lotion", "P"), ("FCE", "Facial care", "P"),
    ("HCO", "Hair colorants", "P"), ("HST", "Hair styling", "P"), ("RAZ", "Razors and blades", "P"),
    ("SHV", "Shaving preparations", "P"), ("FEM", "Feminine hygiene", "P"), ("DIA", "Baby diapers", "P"),
    ("WIP", "Baby wipes", "P"), ("SUN", "Sun care", "P"), ("HSO", "Liquid hand soap", "P"),
]
PTYPE = {"F": "Food and beverages", "H": "Household care", "P": "Personal care"}
XP = ["COF", "CSD", "LAU", "TPA"]
#   code: base volume unit, packs per household per week, mean pack (base units),
#         USD per base unit, seasonal amplitude of category volume
CAT_SPEC = {
    "COF": ("kg", 0.14, 0.40, 13.0, 0.06),
    "CSD": ("l", 0.50, 1.50, 1.10, 0.18),
    "LAU": ("kg or l", 0.11, 2.20, 3.20, 0.02),
    "TPA": ("l or kg", 0.17, 0.10, 26.0, 0.00),
}
NOT_TRACKED = {("CL", "COF"), ("PE", "COF"), ("VN", "LAU"), ("TH", "LAU")}  # assumed gaps
# Pack menus: (size, unit, packs per multipack, popularity). Toothpaste is sold in ml in the
# European panels and in g elsewhere (an assumed provider convention).
PACKS = {
    "COF": [(100, "g", 1, .10), (200, "g", 1, .15), (250, "g", 1, .25), (500, "g", 1, .30), (1000, "g", 1, .20)],
    "CSD": [(330, "ml", 6, .25), (500, "ml", 1, .15), (1000, "ml", 1, .15), (1500, "ml", 1, .25), (2000, "ml", 1, .20)],
    "LAU": [(1350, "g", 1, .20), (2600, "g", 1, .20), (5000, "g", 1, .10), (1000, "ml", 1, .15),
            (2000, "ml", 1, .25), (3000, "ml", 1, .10)],
    "TPA_ml": [(75, "ml", 1, .45), (100, "ml", 1, .25), (125, "ml", 1, .10), (75, "ml", 2, .20)],
    "TPA_g": [(90, "g", 1, .35), (100, "g", 1, .25), (150, "g", 1, .20), (100, "g", 2, .20)],
}
TPA_ML = {"DE", "AT", "GB", "IE", "PL", "CZ"}

# Retail formats by region: (format, grocery share around 2012, annual drift in points).
# Banner 7 is the provider's bucket for all other outlets (traditional trade, small stores).
RETAIL_TEMPLATE = {
    "Western Europe": [("supermarket", .22, -.2), ("discounter", .18, .45), ("hypermarket", .14, -.25),
                       ("supermarket", .12, -.1), ("discounter", .08, .25), ("online", .015, .25),
                       ("other outlets", .265, -.4)],
    "Eastern Europe": [("discounter", .20, .5), ("hypermarket", .15, -.2), ("supermarket", .12, .1),
                       ("discounter", .08, .3), ("supermarket", .07, 0.), ("convenience", .05, .1),
                       ("other outlets", .33, -.8)],
    "Asia": [("hypermarket", .10, .1), ("convenience", .10, .4), ("supermarket", .08, .2),
             ("supermarket", .05, .1), ("hypermarket", .04, 0.), ("online", .01, .25),
             ("other outlets", .62, -1.05)],
    "Latin America": [("hypermarket", .15, .1), ("supermarket", .14, .1), ("supermarket", .08, .05),
                      ("discounter", .05, .3), ("convenience", .04, .2), ("online", .005, .12),
                      ("other outlets", .535, -.87)],
    "North America": [("hypermarket", .20, .2), ("supermarket", .15, -.1), ("supermarket", .12, -.1),
                      ("hypermarket", .09, .1), ("discounter", .05, .15), ("online", .02, .4),
                      ("other outlets", .37, -.65)],
}
LIST_BREADTH = {"hypermarket": .9, "supermarket": .35, "discounter": -1.2, "convenience": -1.0,
                "online": 1.1, "other outlets": -.2}
FORMAT_PL = {"hypermarket": 1, "supermarket": 1, "discounter": 1, "convenience": 1, "online": 0,
             "other outlets": 0}

# Euromonitor channel mix by region (% of value around 2012) and drift (points per year).
CHANNELS = ["Hypermarkets", "Supermarkets", "Discounters", "Convenience stores",
            "Traditional grocery retailers", "E-commerce", "Other channels"]
CHANNEL_TEMPLATE = {
    "Western Europe": ([18, 34, 22, 5, 9, 2.5, 9.5], [-.3, -.2, .5, 0, -.3, .45, -.15]),
    "Eastern Europe": ([22, 22, 22, 6, 20, 1.0, 7.0], [-.3, .1, .8, .1, -.9, .3, -.1]),
    "Asia": ([14, 12, 0, 12, 55, 0.8, 6.2], [.1, .2, 0, .5, -1.1, .35, -.05]),
    "Latin America": ([20, 22, 4, 6, 40, 0.5, 7.5], [.1, .1, .4, .2, -.9, .15, -.05]),
    "North America": ([30, 28, 6, 8, 18, 3.0, 7.0], [.2, -.3, .2, 0, -.6, .6, -.1]),
}
# Private-label share of category volume by country (around 2012; synthetic) and by category.
PL_COUNTRY = {"DE": .36, "AT": .32, "GB": .40, "IE": .30, "PL": .22, "CZ": .18, "VN": .02,
              "TH": .04, "CL": .07, "PE": .05, "MX": .07, "US": .18}
PL_CAT = {"COF": .8, "CSD": .7, "LAU": .8, "TPA": .5}

# Effect sizes on the true annual change in each elasticity, per SD of the moderator, used by
# the DGP. Signs follow Table 8 where its p-value is below .10; predictors that are not
# significant there get no effect. "local" is a 0/1 shift, not a per-SD effect, and the brand's
# own baseline elasticity enters through KAPPA (per unit) instead of a per-SD effect.
MODERATORS = ["price_pos", "assort_pos", "distri_pos", "cat_reach", "int_reach", "local",
              "power", "brand_growth", "own_eff", "comp_vul", "ecomm", "hard_disc", "pl_share",
              "retail_conc", "brand_conc", "cat_promo", "cat_inno", "cat_growth", "cat_freq",
              "cat_pene", "cat_sow", "market_size", "gdp_cap", "gdp_growth", "gini", "pd", "ua", "mas"]
ES = {  # price, assortment, distribution
    "price_pos": (.047, 0, -.011), "assort_pos": (0, -.020, .013), "distri_pos": (0, -.018, 0),
    "cat_reach": (-.048, 0, .016), "int_reach": (-.047, 0, -.015), "local": (-.101, -.053, -.040),
    "power": (-.131, .044, -.046), "brand_growth": (-.072, .028, .015), "own_eff": (0, 0, 0),
    "comp_vul": (.061, -.009, -.022), "ecomm": (0, 0, .044), "hard_disc": (0, .032, .016),
    "pl_share": (0, 0, 0), "retail_conc": (0, 0, -.040), "brand_conc": (.059, -.036, -.019),
    "cat_promo": (-.085, .043, 0), "cat_inno": (.033, 0, -.015), "cat_growth": (-.047, 0, .017),
    "cat_freq": (.059, -.035, .044), "cat_pene": (-.090, 0, 0), "cat_sow": (-.057, .030, -.057),
    "market_size": (.037, 0, -.016), "gdp_cap": (-.087, 0, -.047), "gdp_growth": (-.064, -.035, 0),
    "gini": (0, 0, -.024), "pd": (-.052, 0, -.035), "ua": (0, 0, .017), "mas": (0, -.016, -.043),
}
INSTR = ["price", "assort", "dist"]
# Band for the true weekly elasticities (price, assortment, distribution); paths are clipped to it.
PATH_LO = np.array([-8.0, -1.0, -1.0])
PATH_HI = np.array([2.0, 3.0, 3.0])

# Table 7 region means of the annual change (price, assortment, distribution).
REGION_MEAN = {"Asia": (.026, -.006, .018), "Eastern Europe": (-.016, -.020, -.002),
               "Latin America": (-.009, -.002, .001), "North America": (.046, .000, -.013),
               "Western Europe": (-.002, -.008, -.005)}

# Calibration knobs (tuned so that the rolling-window pipeline in README Section 3 reproduces
# Tables 6 and 7 approximately; see README Section 5).
CAL = {
    "mu_med": (.56, .21, .14),        # median of the true baseline |elasticity|
    "mu_sig": (.85, .50, .80),        # log-scale dispersion of the baselines
    "comp": (.25, .20, .10),           # median competitive elasticity (absolute value)
    "comp_sig": (.15, .55, .55),
    "lam": (1.0, 1.0, 1.0),           # scale on the Table 8 effect sizes
    "kappa": (.12, .15, .15),         # convergence of the trend toward the mean baseline (per unit)
    "sd_u": (.25, .15, .13),          # idiosyncratic SD of the true annual change (before region scaling)
    "u_reg": {"Western Europe": (1.8, 1.0, 1.0), "Eastern Europe": (3.0, 1.5, 1.3),
              "Asia": (4.5, 1.2, 1.8), "Latin America": (.2, 2.0, 1.4),
              "North America": (.2, 1.6, 1.4)},   # region scale of the idiosyncratic change
    "wander": (.30, .08, .10),        # SD of the smooth wiggle around the linear path
    "xi_sd": .45,                     # weekly demand-shock SD (before region scaling)
    "promo_het": 1.3,                 # cross-brand dispersion of promotion frequency (log scale)
    "omega": .45, "omega_het": .5,    # listing volatility (logit scale) and its cross-brand dispersion
    "u_mix": (.8, .5, .5),            # tail weight of the idiosyncratic change (log-SD of its scale)
    "u_cap": (6.0, 4.0, 3.0),         # soft cap on the idiosyncratic drift over the whole span (units)
    "xi_pow": .5,                     # demand-shock SD falls with the brand's share (share^-xi_pow)
    "xi_max": 1.0,                    # cap on the weekly demand-shock SD
    "mu_share": .25,                  # bigger brands are less price elastic (log-scale slope)
    "xi_reg": {"Western Europe": 1.0, "Eastern Europe": 1.2, "Asia": 1.4, "Latin America": .9,
               "North America": .8},
    "promo": {"Western Europe": .14, "Eastern Europe": .12, "Asia": .08, "Latin America": .22,
              "North America": .22},
    "p_drift": .08,                   # SD of the slow brand-specific price drift (log scale)
    "rho_p": .0005,                   # log-price response to a 1-SD weekly demand shock (endogeneity)
    "rho_d": .8,                      # listings follow the brand's slow momentum (endogeneity)
}


# --------------------------------------------------------------------------- #
# 2. Helpers
# --------------------------------------------------------------------------- #
def ar1_rows(r: np.random.Generator, n: int, t: int, phi: float, sd_stat) -> np.ndarray:
    """n stationary AR(1) rows of length t with stationary SD sd_stat (scalar or per row)."""
    sd_stat = np.broadcast_to(np.asarray(sd_stat, float), (n,))
    e = r.normal(size=(n, t)) * (sd_stat * np.sqrt(1 - phi**2))[:, None]
    x = np.empty((n, t))
    x[:, 0] = r.normal(size=n) * sd_stat
    for k in range(1, t):
        x[:, k] = phi * x[:, k - 1] + e[:, k]
    return x


def logit(p):
    return np.log(p / (1 - p))


def zs(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, float)
    s = x.std()
    return (x - x.mean()) / (s if s > 0 else 1.0)


# --------------------------------------------------------------------------- #
# 3. Country-level series: CPI, indicators, Euromonitor channels, retailer shares
# --------------------------------------------------------------------------- #
def country_series(r):
    start_w = {}
    for c in XC:
        y0 = EXTRACT[c][1]
        start_w[c] = int(np.argmax(WEEK_END.year.values >= y0))
    # CPI: annual inflation follows an AR(1) around the country mean; a low-inflation spell in
    # 2014-2016 pushes some European and Asian countries below zero.
    cpi = {}
    infl_year = {}
    for c in XC:
        mean_pi = EXTRACT[c][9]
        pis = []
        dev = r.normal(0, .8)
        for y in range(2004, 2021):
            dev = .55 * dev + r.normal(0, .7 if c != "VN" else 1.6)
            pi = mean_pi + dev
            if 2014 <= y <= 2016 and c in {"IE", "PL", "CZ", "TH", "DE", "AT"}:
                pi -= 1.2 + .6 * r.random()
            if c == "VN" and y == 2008:
                pi += 12.0
            pis.append(pi)
        infl_year[c] = dict(zip(range(2004, 2021), pis))
        lv = [0.0]
        for m in MONTHS[1:]:
            y, mo = int(m[:4]), int(m[5:])
            step = infl_year[c][y] / 1200 + r.normal(0, .0015) + .0012 * np.cos(2 * np.pi * (mo - 1) / 12)
            lv.append(lv[-1] + step)
        lv = np.array(lv)
        base = lv[[i for i, m in enumerate(MONTHS) if m.startswith("2015")]].mean()
        cpi[c] = 100 * np.exp(lv - base)

    # Annual indicators (synthetic approximations around 2012 levels).
    ind = {}
    for c in XC:
        _, _, _, _, lcusd, _, pop, gdp, growth, pi, _ = EXTRACT[c]
        pop = pop * np.exp(r.normal(0, .03))
        gdp = gdp * np.exp(r.normal(0, .05))
        pop_g = {"VN": .010, "PE": .012, "MX": .012, "CL": .009, "US": .007, "IE": .012, "GB": .006,
                 "AT": .006, "TH": .004, "DE": .002, "PL": -.001, "CZ": .002}[c]
        yrs = YEARS - 2012
        pops = pop * np.exp(pop_g * yrs)
        real_g = growth + r.normal(0, 1.2, len(YEARS))
        real_g[YEARS == 2009] -= {"Western Europe": 5.0, "Eastern Europe": 4.0, "North America": 3.5,
                                  "Asia": 2.0, "Latin America": 2.5}[C_REGION[c]]
        real_g[YEARS == 2020] -= {"Western Europe": 6.5, "Eastern Europe": 4.5, "North America": 5.5,
                                  "Asia": 5.0, "Latin America": 9.0}[C_REGION[c]]
        fx = np.exp(np.cumsum(r.normal(0, .07 if c not in {"EUR"} else .05, len(YEARS))))
        nominal = np.cumsum(np.log1p(real_g / 100) + np.log1p(np.array([infl_year[c][y] for y in YEARS]) / 100))
        gdp_pc = gdp * np.exp(nominal - nominal[YEARS == 2012] - np.log(pops / pops[YEARS == 2012])
                              + np.log(1 + .0 * yrs)) / fx * fx[YEARS == 2012]
        ind[c] = {"population": pops, "gdp_per_capita_usd": gdp_pc, "real_gdp_growth_pct": real_g}

    # Hofstede-type scores and Gini: synthetic stand-ins drawn by region (not the published values).
    reg_cult = {"Western Europe": (40, 60, 55, 31), "Eastern Europe": (65, 80, 55, 30),
                "Asia": (70, 50, 40, 38), "Latin America": (65, 85, 45, 47),
                "North America": (60, 60, 65, 43)}
    culture = {}
    for c in XC:
        pd_, ua_, mas_, gini_ = reg_cult[C_REGION[c]]
        culture[c] = {
            "power_distance": int(np.clip(round(pd_ + r.normal(0, 10)), 10, 100)),
            "individualism": int(np.clip(round({"Western Europe": 70, "Eastern Europe": 55,
                                                "Asia": 22, "Latin America": 20,
                                                "North America": 60}[C_REGION[c]] + r.normal(0, 10)), 5, 95)),
            "masculinity": int(np.clip(round(mas_ + r.normal(0, 15)), 5, 100)),
            "uncertainty_avoidance": int(np.clip(round(ua_ + r.normal(0, 12)), 10, 100)),
            "long_term_orientation": int(np.clip(round(50 + r.normal(0, 18)), 5, 100)),
            "indulgence": int(np.clip(round(50 + r.normal(0, 15)), 5, 100)),
            "gini": float(np.clip(gini_ + r.normal(0, 3), 24, 55)),
        }

    # Euromonitor channel mix per country x category x year (% of retail value).
    euro = {}
    for c in XC:
        base, drift = CHANNEL_TEMPLATE[C_REGION[c]]
        base = np.array(base, float) * np.exp(r.normal(0, .15, len(base)))
        if c == "DE":
            base[2] *= 1.7
        if c in {"GB", "US"}:
            base[5] *= 1.6
        for p in XP:
            if (c, p) in NOT_TRACKED:
                continue
            adj = np.exp(r.normal(0, .12, len(base)))
            if p == "CSD":
                adj[4] *= 1.4
                adj[5] *= .5
            if p in {"LAU", "TPA"}:
                adj[5] *= 1.3
            rows = []
            for y in YEARS:
                v = base * adj + np.array(drift) * (y - 2012) * (1 + r.normal(0, .1, len(base)))
                if y == 2020:
                    v[5] *= 1.45
                v = np.clip(v, .05, None)
                v[2] = 0.0 if C_REGION[c] == "Asia" else v[2]
                rows.append(100 * v / v.sum())
            euro[(c, p)] = np.array(rows)

    # Retailer grocery shares (all categories) per month.
    retail = {}
    for c in XC:
        tmpl = RETAIL_TEMPLATE[C_REGION[c]]
        fmts = [f for f, _, _ in tmpl]
        base = np.array([s for _, s, _ in tmpl]) * np.exp(r.normal(0, .15, len(tmpl)))
        drift = np.array([d for _, _, d in tmpl]) / 100
        if c == "DE":
            base[1] *= 1.4
            base[4] *= 1.4
        yrs = (np.arange(N_MONTHS) - M_INDEX["2012-06"]) / 12
        noise = ar1_rows(r, len(tmpl), N_MONTHS, .8, .03)
        sh = np.clip(base[:, None] + drift[:, None] * yrs[None, :], .004, None) * np.exp(noise)
        covid = np.array([m >= "2020-04" for m in MONTHS])
        sh[np.array(fmts) == "online"] *= np.where(covid, 1.5, 1.0)
        retail[c] = (fmts, sh / sh.sum(axis=0, keepdims=True))
    return start_w, cpi, infl_year, ind, culture, euro, retail


# --------------------------------------------------------------------------- #
# 4. Brands, moderators and true elasticity paths
# --------------------------------------------------------------------------- #
def design(r, start_w, ind, culture, euro, retail):
    cells = [(c, p) for c in XC for p in XP if (c, p) not in NOT_TRACKED]
    # International brand pools per category: (scope, presence probability)
    scopes = [("global", .85), ("global", .8), ("west", .65), ("europe", .7), ("americas", .7),
              ("emerging", .6), ("asia", .8)]
    scope_regions = {"global": set(REGIONS), "west": {"Western Europe", "Eastern Europe", "North America"},
                     "europe": {"Western Europe", "Eastern Europe"},
                     "americas": {"North America", "Latin America"},
                     "emerging": {"Asia", "Latin America", "Eastern Europe"}, "asia": {"Asia"}}
    study_region = {a: T7_REGION[g] or "Eastern Europe" for a, _, g in STUDY_COUNTRIES}
    intl = {}
    for p in XP:
        for k, (scope, prob) in enumerate(scopes):
            code = f"I{p}{k + 1:02d}"
            intl[code] = {"cat": p, "scope": scope, "prob": prob, "strength": r.normal(.5 - .08 * k, .3)}

    brands = []  # one dict per brand series (country x category x brand), incl. PL and others
    for (c, p) in cells:
        reg = C_REGION[c]
        cs, ce = start_w[c], N_WEEKS - 1
        n_years = 2021 - EXTRACT[c][1]
        present = [code for code, b in intl.items()
                   if b["cat"] == p and reg in scope_regions[b["scope"]] and r.random() < b["prob"]]
        present.sort(key=lambda code: -intl[code]["strength"])
        n_f = int(r.choice([3, 4, 5, 6], p=[.25, .38, .25, .12])) + (1 if c in {"US", "DE", "GB"} else 0)
        n_int = min(len(present), max(1, n_f - 1 - int(r.random() < .45)))
        focal_codes = present[:n_int] + [f"L{c}{p}{k + 1:02d}" for k in range(n_f - n_int)]
        # fringe brands that fail one of the selection rules (Sample Composition)
        fringe = []
        for _ in range(int(min(2, r.poisson(.45)))):
            fringe.append("small")
        if r.random() < .16:
            fringe.append("entrant")
        if r.random() < .12 and n_years >= 7:
            fringe.append("interrupted")
        s_pl = PL_COUNTRY[c] * PL_CAT[p] * np.exp(r.normal(0, .15))
        s_oth = r.uniform(*{"Western Europe": (.10, .18), "Eastern Europe": (.12, .22), "Asia": (.22, .32),
                             "Latin America": (.20, .30), "North America": (.15, .25)}[reg])
        fr_sh = [r.uniform(.001, .004) if f == "small" else r.uniform(.015, .03) for f in fringe]
        room = 1 - s_pl - s_oth - sum(fr_sh)
        alpha = np.array([1.6 if code.startswith("I") else 1.0 for code in focal_codes])
        w = r.dirichlet(alpha * 1.3)
        w = np.sort(w)[::-1]
        order = np.argsort([-intl[code]["strength"] if code.startswith("I") else -r.normal(0, .3)
                            for code in focal_codes], kind="stable")
        shares = np.empty(len(focal_codes))
        shares[order] = w * room
        shares = np.maximum(shares, .016)
        shares *= room / shares.sum()
        for k, code in enumerate(focal_codes):
            st, en = cs, ce
            u = r.random()
            if u < .10:      # later entrant that still has more than three years of data
                st = cs + int(r.uniform(.1, .6) * max(1, (ce - cs - 190)))
            elif u < .13:    # leaves the market early
                en = ce - int(r.uniform(.1, .5) * max(1, (ce - cs - 190)))
            brands.append({"country": c, "cat": p, "code": code, "role": "focal", "start": st, "end": en,
                           "share": shares[k], "intl": code.startswith("I")})
        for f, s in zip(fringe, fr_sh):
            k = len([b for b in brands if b["country"] == c and b["cat"] == p and b["code"].startswith("L")]) + 1
            code = f"L{c}{p}{k:02d}"
            st, en = cs, ce
            if f == "entrant":
                st = ce - int(r.uniform(40, 125))
            brands.append({"country": c, "cat": p, "code": code, "role": f, "start": st, "end": en,
                           "share": s, "intl": False})
        brands.append({"country": c, "cat": p, "code": "PRIVATE LABEL", "role": "pl", "start": cs, "end": ce,
                       "share": s_pl, "intl": False})
        brands.append({"country": c, "cat": p, "code": "ALL OTHER BRANDS", "role": "others", "start": cs,
                       "end": ce, "share": s_oth, "intl": False})

    nb = len(brands)
    B = pd.DataFrame(brands)
    B["brand_id"] = 1001 + np.arange(nb)
    B["cell"] = [cells.index((c, p)) for c, p in zip(B["country"], B["cat"])]
    B["region"] = B["country"].map(C_REGION)
    national = B["role"].isin(["focal", "small", "entrant", "interrupted"]).values
    focal = (B["role"] == "focal").values

    # ---------------- presence masks (gaps) ----------------
    present = np.zeros((nb, N_WEEKS), bool)
    for i, b in B.iterrows():
        present[i, b["start"]: b["end"] + 1] = True
        if b["role"] == "interrupted":
            g0 = int(b["start"] + r.uniform(.3, .6) * (b["end"] - b["start"]))
            present[i, g0: g0 + int(r.uniform(31, 42))] = False
        if b["role"] == "focal":
            u = r.random()
            if u < .06:   # supply disruption of one or two weeks
                g0 = int(r.uniform(b["start"] + 20, b["end"] - 20))
                present[i, g0: g0 + int(r.integers(1, 3))] = False
            elif u < .09:  # a longer gap close to one end of the series
                L = int(r.integers(3, 9))
                g0 = int(b["start"] + r.integers(20, 60)) if r.random() < .5 else int(b["end"] - r.integers(20, 60))
                present[i, g0: g0 + L] = False

    # ---------------- footprint and reach ----------------
    ncat = {p: 0 for p in XP}
    n_tracked = {}
    other_cats = [code for code, _, _ in CATEGORY_LIST[4:]]
    for code, _, _ in CATEGORY_LIST:
        n_tracked[code] = 34 if code in {"CSD", "TPA"} else int(r.integers(14, 35))
    n_tracked["COF"], n_tracked["LAU"] = 32, 31
    foot = []
    brand_codes = sorted(set(B.loc[national, "code"]))
    related = {p: [code for code, _, t in CATEGORY_LIST[4:] if t == dict((a, t2) for a, _, t2 in CATEGORY_LIST)[p]]
               for p in XP}
    for code in brand_codes:
        sub = B[(B["code"] == code) & national]
        p = sub["cat"].iloc[0]
        if code.startswith("I"):
            ib = intl[code]
            ctry = set(sub["country"])
            for a, _, g in STUDY_COUNTRIES:
                if a in EXTRACT:
                    continue
                if study_region[a] in scope_regions[ib["scope"]] and r.random() < ib["prob"] * .9:
                    ctry.add(a)
            extra = list(r.choice(related[p], size=int(min(6, r.poisson(2.0))), replace=False))
        else:
            ctry = set(sub["country"])
            extra = list(r.choice(related[p], size=int(min(4, r.poisson(.7))), replace=False))
        for a in sorted(ctry):
            foot.append((code, a, p))
            for e in extra:
                if r.random() < .7:
                    foot.append((code, a, e))
    F = pd.DataFrame(foot, columns=["brand_code", "country", "category_code"]).drop_duplicates()
    n_ctry_cat = F.groupby(["brand_code", "category_code"])["country"].nunique()
    n_cat_ctry = F.groupby(["brand_code", "country"])["category_code"].nunique()
    n_ctry = F.groupby("brand_code")["country"].nunique()

    # ---------------- brand-level latent traits ----------------
    B["price_prem"] = np.where(B["intl"], .10, -.05) + r.normal(0, .22, nb)
    B.loc[B["role"] == "pl", "price_prem"] = np.log(.62) + r.normal(0, .05, (B["role"] == "pl").sum())
    B.loc[B["role"] == "others", "price_prem"] = np.log(.92)
    lshare = np.log(B["share"].values)
    n0 = 1 + r.poisson(np.clip(2.3 + 1.0 * (lshare - np.log(.06)), .5, 7))
    n0[~national] = np.where(B.loc[~national, "role"] == "pl", 2, 1)
    n0[B["role"].isin(["small"]).values] = 1 + r.poisson(.6, B["role"].isin(["small"]).sum())
    B["n0"] = n0
    B["theta"] = -2.0 + .45 * (lshare - np.log(.06)) + r.normal(0, .35, nb)
    B["growth"] = r.normal(0, .02, nb)
    B.loc[B["role"] == "pl", "growth"] = [{"Western Europe": .02, "Eastern Europe": .03}.get(g, .01)
                                          for g in B.loc[B["role"] == "pl", "region"]]

    # ---------------- cell-level latent traits ----------------
    ncell = len(cells)
    cell_df = pd.DataFrame(cells, columns=["country", "cat"])
    cell_df["years"] = [2021 - EXTRACT[c][1] for c in cell_df["country"]]
    cell_df["g_cat"] = [r.normal({"Western Europe": -.004, "Eastern Europe": .008, "Asia": .03,
                                  "Latin America": .015, "North America": .002}[C_REGION[c]], .02)
                        for c in cell_df["country"]]
    cell_df["rate_mult"] = np.exp(r.normal(0, .25, ncell))
    cell_df["promo_int"] = [np.clip(CAL["promo"][C_REGION[c]] * np.exp(r.normal(0, .3)), .02, .5)
                            for c in cell_df["country"]]
    cell_df["launch_rate"] = np.exp(r.normal(np.log(.75), .3, ncell))   # SKU launches per brand-year
    cell_df["units_per_trip"] = [{"COF": 1.15, "CSD": 1.6, "LAU": 1.1, "TPA": 1.3}[p] for p in cell_df["cat"]]
    cell_df["pene_k"] = r.uniform(.75, .95, ncell)
    # retail affinity of the category by banner (drives category-level retailer concentration)
    aff = r.normal(0, .3, (ncell, 7))
    cell_df["retail_conc"] = 0.0
    for j, (c, p) in enumerate(cells):
        fmts, sh = retail[c]
        st = W2M[start_w[c]]
        avg = sh[:, st:].mean(axis=1) * np.exp(aff[j])
        avg = avg / avg.sum()
        cell_df.loc[j, "retail_conc"] = np.sort(avg[:6])[::-1][:3].sum()
    # euromonitor averages over the panel years
    for col, k in [("ecomm", 5), ("hard_disc", 2)]:
        cell_df[col] = [euro[(c, p)][YEARS >= EXTRACT[c][1], k].mean() for c, p in cells]
    cell_df["pl_share"] = [B.loc[(B["cell"] == j) & (B["role"] == "pl"), "share"].iloc[0] for j in range(ncell)]
    cell_df["brand_conc"] = [np.sort(B.loc[(B["cell"] == j) & national, "share"].values)[::-1][:3].sum()
                             for j in range(ncell)]
    rate = np.array([CAT_SPEC[p][1] for p in cell_df["cat"]]) * cell_df["rate_mult"].values
    cell_df["freq"] = rate * 4.35 / cell_df["units_per_trip"].values / 1.1
    cell_df["pene"] = 1 - np.exp(-cell_df["pene_k"].values * cell_df["freq"].values)
    price_usd = np.array([CAT_SPEC[p][3] * EXTRACT[c][5] for c, p in cells])
    pack = np.array([CAT_SPEC[p][2] for p in cell_df["cat"]])
    spend_hh_usd = rate * 4.35 * pack * price_usd
    groc_hh_usd = np.array([{"Western Europe": 330, "Eastern Europe": 180, "Asia": 110, "Latin America": 160,
                             "North America": 360}[C_REGION[c]] * np.exp(r.normal(0, .08)) for c in cell_df["country"]])
    cell_df["groc_hh_usd"] = [dict(zip(cell_df["country"], groc_hh_usd))[c] for c in cell_df["country"]]
    cell_df["sow"] = spend_hh_usd / cell_df["groc_hh_usd"].values
    cell_df["inno"] = cell_df["launch_rate"].values * np.array([(B["cell"] == j).values[national].sum()
                                                                  for j in range(ncell)]) / 12
    B = B.merge(cell_df[["years", "g_cat"]].rename_axis("cell").reset_index(), on="cell", how="left")

    # ---------------- true elasticities (focal and fringe brands) ----------------
    nf = int(national.sum())
    mu = np.zeros((nb, 3))
    comp = np.zeros((nb, 3))
    mu[:, 0] = -np.clip(np.exp(r.normal(np.log(CAL["mu_med"][0]), CAL["mu_sig"][0], nb)
                               - CAL["mu_share"] * (lshare - np.log(.06))), .03, 4.5)
    mu[:, 1] = np.clip(np.exp(r.normal(np.log(CAL["mu_med"][1]), CAL["mu_sig"][1], nb)), .02, 2.0)
    mu[:, 2] = np.clip(np.exp(r.normal(np.log(CAL["mu_med"][2]), CAL["mu_sig"][2], nb)), .01, 2.0)
    comp[:, 0] = CAL["comp"][0] + CAL["comp_sig"][0] * r.normal(size=nb)
    comp[:, 1] = -np.exp(r.normal(np.log(CAL["comp"][1]), CAL["comp_sig"][1], nb))
    comp[:, 2] = -np.exp(r.normal(np.log(CAL["comp"][2]), CAL["comp_sig"][2], nb))
    mu[~national] = 0.0
    comp[~national] = 0.0

    # ---------------- moderators (latent values the files let you rebuild) ----------------
    idx = np.where(focal)[0]
    Bf = B.iloc[idx]
    cdf = cell_df.iloc[Bf["cell"].values].reset_index(drop=True)
    yrs_b = (Bf["end"].values - Bf["start"].values + 1) / 52.18
    mod = pd.DataFrame(index=Bf.index)
    rel = lambda col: Bf[col].values / Bf.groupby("cell")[col].transform("mean").values
    mod["price_pos"] = np.exp(Bf["price_prem"].values) / Bf.assign(e=np.exp(Bf["price_prem"])).groupby("cell")["e"].transform("mean").values
    mod["assort_pos"] = rel("n0")
    lp = 1 / (1 + np.exp(-Bf["theta"].values))
    mod["distri_pos"] = lp / pd.Series(lp, index=Bf.index).groupby(Bf["cell"]).transform("mean").values
    mod["cat_reach"] = [n_cat_ctry.get((code, c), 1) for code, c in zip(Bf["code"], Bf["country"])]
    mod["local"] = [int(n_ctry.get(code, 1) == 1) for code in Bf["code"]]
    mod["int_reach"] = [0.0 if loc else n_ctry_cat.get((code, p), 1) / n_tracked[p]
                        for code, p, loc in zip(Bf["code"], Bf["cat"], mod["local"])]
    mod["power"] = Bf["share"].values
    mod["brand_growth"] = (Bf["growth"].values + Bf["g_cat"].values) * np.maximum(yrs_b - 1, 1)
    mod["own_eff"] = 0.0
    for col in ["ecomm", "hard_disc", "pl_share", "retail_conc", "brand_conc"]:
        mod[col] = cdf[col].values
    mod["cat_promo"] = cdf["promo_int"].values
    mod["cat_inno"] = cdf["inno"].values
    mod["cat_growth"] = cdf["g_cat"].values * (cdf["years"].values - 1)
    mod["cat_freq"] = cdf["freq"].values
    mod["cat_pene"] = cdf["pene"].values
    mod["cat_sow"] = cdf["sow"].values
    for col, key in [("market_size", "population"), ("gdp_cap", "gdp_per_capita_usd")]:
        mod[col] = [np.log(ind[c][key][YEARS >= EXTRACT[c][1]]).mean() for c in Bf["country"]]
    mod["gdp_growth"] = [np.log(ind[c]["gdp_per_capita_usd"][-1] / ind[c]["gdp_per_capita_usd"][YEARS == EXTRACT[c][1]][0])
                         for c in Bf["country"]]
    mod["gini"] = [culture[c]["gini"] for c in Bf["country"]]
    mod["pd"] = [culture[c]["power_distance"] for c in Bf["country"]]
    mod["ua"] = [culture[c]["uncertainty_avoidance"] for c in Bf["country"]]
    mod["mas"] = [culture[c]["masculinity"] for c in Bf["country"]]

    delta = np.zeros((nb, 3))
    parts = np.zeros((nb, 3, 3))  # moderators, region shift, idiosyncratic
    for m in range(3):
        mod_part = np.zeros(len(idx))
        for k in MODERATORS:
            if k in ("local", "own_eff"):
                continue
            if k == "comp_vul":
                z = zs(np.abs(comp[idx, m]))
            else:
                z = zs(mod[k].values)
            mod_part += CAL["lam"][m] * ES[k][m] * z
        mod_part += ES["local"][m] * (mod["local"].values - mod["local"].values.mean())
        mod_part += -CAL["kappa"][m] * (mu[idx, m] - mu[idx, m].mean())
        s_mix = CAL["u_mix"][m]  # normal scale mixture: many small changes, a few large ones
        u = (CAL["sd_u"][m] * np.array([CAL["u_reg"][g][m] for g in Bf["region"]])
             * r.normal(size=len(idx)) * np.exp(s_mix * r.normal(size=len(idx)) - s_mix**2))
        cap = CAL["u_cap"][m] / yrs_b  # soft cap on the total idiosyncratic drift over the brand's span
        u = cap * np.tanh(u / cap)
        shift = np.zeros(len(idx))
        for g in REGIONS:
            sel = (Bf["region"] == g).values
            shift[sel] = REGION_MEAN[g][m] - (mod_part[sel] + u[sel]).mean()
        delta[idx, m] = mod_part + shift + u
        parts[idx, m, 0], parts[idx, m, 1], parts[idx, m, 2] = mod_part, shift, u

    wander = np.stack([ar1_rows(r, nb, N_WEEKS, .985, CAL["wander"][m]) for m in range(3)], axis=2)
    wander[~focal] = 0.0
    return cells, cell_df, B, present, F, n_tracked, intl, mu, comp, delta, parts, wander, mod, aff


# --------------------------------------------------------------------------- #
# 5. Weekly simulation: SKUs, prices, listings, shares and panel purchases
# --------------------------------------------------------------------------- #
def simulate(r, start_w, cpi, retail, cells, cell_df, B, present, mu, comp, delta, wander):
    nb = len(B)
    national = B["role"].isin(["focal", "small", "entrant", "interrupted"]).values
    focal = (B["role"] == "focal").values
    region = B["region"].values
    t_idx = np.arange(N_WEEKS)

    # panel households per country and week (recruitment drives step changes)
    hh = {}
    for c in XC:
        base = EXTRACT[c][2]
        h = base * np.exp(np.cumsum(r.normal(0, .002, N_WEEKS)))
        if c == "MX":
            h *= np.where(WEEK_END >= "2016-01-01", 1.25, 1.0)
        if c == "VN":
            h *= np.where(WEEK_END >= "2018-07-01", 1.30, 1.0)
        if c == "GB":
            h *= np.where(WEEK_END >= "2012-01-01", .90, 1.0)
        hh[c] = h * np.exp(r.normal(0, .01, N_WEEKS))

    # category volume (expected, panel sample) per cell and week
    ncell = len(cells)
    vol_cat = np.zeros((ncell, N_WEEKS))
    for j, (c, p) in enumerate(cells):
        unit, rate, pack, _, amp = CAT_SPEC[p]
        south = c in {"CL", "PE"}
        peak = 0.55 if p == "CSD" else 0.0
        if south:
            peak = (peak + .5) % 1
        season = 1 + amp * np.cos(2 * np.pi * (WOY - peak))
        yrs = (t_idx - (start_w[c] + N_WEEKS) / 2) / 52.18
        eta = ar1_rows(r, 1, N_WEEKS, .6, .04)[0]
        vol_cat[j] = hh[c] * rate * cell_df.loc[j, "rate_mult"] * pack * season * np.exp(cell_df.loc[j, "g_cat"] * yrs + eta)

    lncpi_w = {c: np.log(cpi[c][W2M]) for c in XC}

    # ---------------- SKUs ----------------
    sku_rows = []
    avail_list = []
    for i, b in B.iterrows():
        c, p = b["country"], b["cat"]
        menu = PACKS["TPA_ml" if (p == "TPA" and c in TPA_ML) else ("TPA_g" if p == "TPA" else p)]
        pop = np.array([m[3] for m in menu])
        st, en = int(b["start"]), int(b["end"])
        lr = cell_df.loc[b["cell"], "launch_rate"]
        life = 6.0
        spans = [(st, en, 1.0)]  # core SKU
        if b["role"] == "others":
            pass
        elif b["role"] == "pl":
            for _ in range(int(b["n0"]) - 1):
                spans.append((st, en, r.uniform(.3, .8)))
        else:
            for _ in range(int(b["n0"]) - 1):
                spans.append((st, min(en, st + int(r.exponential(life * 52))), float(np.exp(r.normal(-.6, .6)))))
            rate_b = lr * max(int(b["n0"]) - 1, .5) / 4.0
            for _ in range(int(r.poisson(rate_b * (en - st + 1) / 52))):
                s0 = int(r.integers(st, en + 1))
                spans.append((s0, min(en, s0 + int(r.exponential(life * 52))), float(np.exp(r.normal(-.8, .6)))))
        for k, (s0, s1, wgt) in enumerate(spans):
            a = np.zeros(N_WEEKS, bool)
            a[s0: s1 + 1] = True
            m = menu[int(r.choice(len(menu), p=pop / pop.sum()))]
            if b["role"] == "others":
                m = (int(round(CAT_SPEC[p][2] * 1000)), "g" if p in {"COF", "LAU"} else "ml", 1, 1)
                if p == "TPA" and c not in TPA_ML:
                    m = (100, "g", 1, 1)
            sku_rows.append({"brand_row": i, "pack_size": m[0], "pack_unit": m[1], "multipack": m[2],
                             "weight": wgt, "seasonal": False})
            avail_list.append(a)
        # seasonal edition (coffee and soft drinks)
        if national[i] and p in {"COF", "CSD"} and r.random() < .35:
            a = np.zeros(N_WEEKS, bool)
            w0 = r.uniform(0, 1)
            in_season = ((WOY - w0) % 1) < .23
            a[st: en + 1] = in_season[st: en + 1]
            m = menu[int(r.choice(len(menu), p=pop / pop.sum()))]
            sku_rows.append({"brand_row": i, "pack_size": m[0], "pack_unit": m[1], "multipack": m[2],
                             "weight": .35, "seasonal": True})
            avail_list.append(a)
    S = pd.DataFrame(sku_rows)
    avail = np.array(avail_list)
    # temporary out-of-stock episodes of three to six weeks (SKU level); never for the core SKU
    # or the pseudo-SKU of all other brands
    is_oth = B["role"].values[S["brand_row"].values] == "others"
    core = ~S.duplicated("brand_row").values
    oos = np.zeros(avail.shape, bool)
    for s_ in np.where(~is_oth & ~core)[0]:
        for _ in range(int(r.poisson(.12 * avail[s_].sum() / 52))):
            on = np.where(avail[s_])[0]
            g0 = int(r.choice(on))
            oos[s_, g0: g0 + int(r.integers(3, 7))] = True
    avail &= ~oos
    avail &= present[S["brand_row"].values]
    S["pack_vol"] = S["pack_size"] * S["multipack"] / 1000.0
    S["m"] = (S["pack_vol"] / S.groupby("brand_row")["pack_vol"].transform("median")) ** -.12 * np.exp(r.normal(0, .06, len(S)))

    # assortment = SKUs on the market each week
    A = np.zeros((nb, N_WEEKS))
    np.add.at(A, S["brand_row"].values, avail.astype(float))
    present &= A > 0

    # ---------------- prices ----------------
    cost = {}
    glob_cof = ar1_rows(r, 1, N_WEEKS, .985, .08)[0]
    for g in range(6):
        for p in XP:
            sd = {"COF": .05, "CSD": .04, "LAU": .04, "TPA": .03}[p]
            cost[(g, p)] = ar1_rows(r, 1, N_WEEKS, .98, sd)[0] + (glob_cof if p == "COF" else 0)
    xi_sd = np.clip(CAL["xi_sd"] * np.array([CAL["xi_reg"][g] for g in region])
                    * (B["share"].values / .05) ** -CAL["xi_pow"], .04, CAL["xi_max"])
    xi = ar1_rows(r, nb, N_WEEKS, .4, xi_sd)
    zeta = ar1_rows(r, nb, N_WEEKS, .995, .05)
    v = ar1_rows(r, nb, N_WEEKS, .98, CAL["p_drift"])  # slow brand-specific price drift
    lnP = np.zeros((nb, N_WEEKS))
    promo = np.zeros((nb, N_WEEKS), bool)
    for i, b in B.iterrows():
        c, p = b["country"], b["cat"]
        lvl = np.log(CAT_SPEC[p][3] * EXTRACT[c][5] * EXTRACT[c][4])
        f = cell_df.loc[b["cell"], "promo_int"] * np.exp(r.normal(0, CAL["promo_het"]))
        if b["role"] in ("pl", "others"):
            f = .03
        f = float(np.clip(f, .01, .45))
        starts = r.random(N_WEEKS) < f / 1.5
        pr = starts | (np.roll(starts, 1) & (r.random(N_WEEKS) < .5))
        depth = np.where(pr, r.uniform(.08, .30, N_WEEKS), 0.0)
        promo[i] = pr
        lnP[i] = (lvl + b["price_prem"] + lncpi_w[c] - np.log(100) + .9 * cost[(PEER_GROUP[c], p)]
                  + v[i] + CAL["rho_p"] * xi[i] / xi_sd[i] + np.log1p(-depth))

    # ---------------- listings and distribution (monthly) ----------------
    n_month = np.zeros((nb, N_MONTHS))
    for k in range(N_MONTHS):
        wk = W2M == k
        if wk.any():
            sub = avail[:, wk].any(axis=1)
            np.add.at(n_month[:, k], S["brand_row"].values, sub.astype(float))
    omega = ar1_rows(r, nb, N_MONTHS, .92, CAL["omega"] * np.exp(r.normal(0, CAL["omega_het"], nb)))
    zeta_m = np.zeros((nb, N_MONTHS))
    for k in range(N_MONTHS):
        wk = W2M == k
        if wk.any():
            zeta_m[:, k] = zeta[:, wk].mean(axis=1)
    listed = np.zeros((nb, 7, N_MONTHS), int)
    D_m = np.full((nb, N_MONTHS), np.nan)
    for i, b in B.iterrows():
        fmts, sh = retail[b["country"]]
        psi = np.array([LIST_BREADTH[f] for f in fmts]) + r.normal(0, .25, 7)
        U = r.random(7)
        n = n_month[i]
        if b["role"] in ("pl",):
            pl_ok = np.array([FORMAT_PL[f] for f in fmts])
            lst = np.where(pl_ok[:, None] == 1, n[None, :], 0)
        elif b["role"] == "others":
            lst = np.repeat(n[None, :], 7, axis=0)
        else:
            lp = b["theta"] + psi[:, None] + omega[i][None, :] + CAL["rho_d"] * zeta_m[i][None, :]
            prob = 1 / (1 + np.exp(-lp))
            lst = np.minimum(np.floor(n[None, :] * prob + U[:, None]), n[None, :]).astype(int)
            main = int(np.argmax(sh[:6, :].mean(axis=1)))
            lst[main] = np.maximum(lst[main], (n > 0).astype(int))
        listed[i] = lst
        lag = np.roll(sh, 1, axis=1)
        lag[:, 0] = sh[:, 0]
        with np.errstate(invalid="ignore", divide="ignore"):
            D_m[i] = np.where(n > 0, (lag * lst / np.where(n > 0, n, 1)).sum(axis=0), np.nan)
    D_w = D_m[:, W2M]

    # ---------------- competitor indices and shares ----------------
    lnshare = np.full((nb, N_WEEKS), -np.inf)
    beta_w = np.zeros((nb, N_WEEKS, 3))
    for j, (c, p) in enumerate(cells):
        rows = np.where(B["cell"].values == j)[0]
        nat = rows[national[rows]]
        comp_set = nat[B["share"].values[nat] >= .01]
        lp_real = lnP - lncpi_w[c][None, :]
        for i in nat:
            pr = present[i]
            tt = np.where(pr)[0]
            tbar = (B.loc[i, "start"] + B.loc[i, "end"]) / 2
            others = comp_set[comp_set != i]
            pres_o = present[others]
            cnt = np.maximum(pres_o.sum(axis=0), 1)
            cp = np.log(np.maximum((np.exp(lnP[others]) * pres_o).sum(axis=0) / cnt, 1e-9)) - lncpi_w[c]
            ca = np.log(np.maximum((A[others] * pres_o).sum(axis=0) / cnt, 1e-9))
            cd = np.log(np.maximum((np.nan_to_num(D_w[others]) * pres_o).sum(axis=0) / cnt, 1e-9))
            xs = [lp_real[i], np.log(np.maximum(A[i], 1e-9)), np.log(np.maximum(np.nan_to_num(D_w[i]), 1e-9)), cp, ca, cd]
            xs = [x - x[tt].mean() for x in xs]
            years = (t_idx - tbar) / 52.18
            bet = np.stack([mu[i, m] + delta[i, m] * years + wander[i, :, m] for m in range(3)], axis=1)
            bet = np.clip(bet, PATH_LO, PATH_HI)  # keep true paths inside a plausible band
            beta_w[i] = bet
            seas = r.normal(0, .03) * np.sin(2 * np.pi * WOY) + r.normal(0, .03) * np.cos(2 * np.pi * WOY)
            ls = (np.log(B.loc[i, "share"]) + B.loc[i, "growth"] * years + seas + zeta[i] + xi[i]
                  + bet[:, 0] * xs[0] + bet[:, 1] * xs[1] + bet[:, 2] * xs[2]
                  + comp[i, 0] * xs[3] + comp[i, 1] * xs[4] + comp[i, 2] * xs[5])
            lnshare[i] = np.where(pr, ls, -np.inf)
        # private label share
        pl = rows[B["role"].values[rows] == "pl"][0]
        yrs = (t_idx - (start_w[c] + N_WEEKS) / 2) / 52.18
        lnshare[pl] = np.log(B.loc[pl, "share"]) + B.loc[pl, "growth"] * yrs + ar1_rows(r, 1, N_WEEKS, .7, .05)[0]
        lnshare[pl, : start_w[c]] = -np.inf
    sh = np.exp(lnshare)
    n_capped = 0
    for j, (c, p) in enumerate(cells):
        rows = np.where(B["cell"].values == j)[0]
        oth = rows[B["role"].values[rows] == "others"][0]
        pl = rows[B["role"].values[rows] == "pl"][0]
        nat = rows[national[rows]]
        # private label and the bucket of all other brands share whatever the national brands
        # leave, in proportion to their own base levels (so private label loses volume share
        # when brands promote); national brands are scaled back only if they leave under 3%
        tot = sh[nat].sum(axis=0)
        room = .97
        scale = np.where(tot > room, room / np.maximum(tot, 1e-12), 1.0)
        n_capped += int(((scale < 1) & (t_idx >= start_w[c])).sum())
        sh[nat] *= scale[None, :]
        rest = 1 - sh[nat].sum(axis=0)
        oth_base = B.loc[oth, "share"] * np.exp(ar1_rows(r, 1, N_WEEKS, .7, .05)[0])
        pl_frac = sh[pl] / (sh[pl] + oth_base)
        live = t_idx >= start_w[c]
        sh[pl] = np.where(live, rest * pl_frac, 0.0)
        sh[oth] = np.where(live, rest * (1 - pl_frac), 0.0)

    # ---------------- panel purchases (sample) ----------------
    br = S["brand_row"].values
    cellv = B["cell"].values[br]
    exp_vol_brand = sh * vol_cat[B["cell"].values]                      # brand x week
    wgt = avail * S["weight"].values[:, None] * np.exp(r.normal(0, .12, avail.shape))
    tot_w = np.zeros((nb, N_WEEKS))
    np.add.at(tot_w, br, wgt)
    split = wgt / np.where(tot_w[br] > 0, tot_w[br], 1)
    exp_units = split * exp_vol_brand[br] / S["pack_vol"].values[:, None]
    occ = r.poisson(exp_units / 1.3)
    units = occ + r.poisson(.3 * occ)
    mix = np.zeros((nb, N_WEEKS))
    np.add.at(mix, br, split * S["m"].values[:, None])
    p_sku = np.exp(lnP[br]) * S["m"].values[:, None] / np.where(mix[br] > 0, mix[br], 1)
    spend = units * S["pack_vol"].values[:, None] * p_sku * np.exp(r.normal(0, .015, units.shape))
    return dict(S=S, avail=avail, A=A, units=units, occ=occ, spend=spend, lnP=lnP, promo=promo,
                listed=listed, n_month=n_month, D_m=D_m, hh=hh, vol_cat=vol_cat, sh=sh,
                beta_w=beta_w, present=present, n_capped=n_capped, cellv=cellv)


# --------------------------------------------------------------------------- #
# 6. Assemble the delivered files
# --------------------------------------------------------------------------- #
def build(r: np.random.Generator, return_internals: bool = False):
    start_w, cpi, infl_year, ind, culture, euro, retail = country_series(r)
    (cells, cell_df, B, present, F, n_tracked, intl, mu, comp, delta, parts, wander,
     mod, ret_aff) = design(r, start_w, ind, culture, euro, retail)
    sim = simulate(r, start_w, cpi, retail, cells, cell_df, B, present, mu, comp, delta, wander)
    S, units, spend = sim["S"], sim["units"], sim["spend"]
    national = B["role"].isin(["focal", "small", "entrant", "interrupted"]).values
    out = {}

    # --- countries (all 34; panel details only for the extract) ---
    rows = []
    for a, name, g in STUDY_COUNTRIES:
        e = EXTRACT.get(a)
        rows.append({"country": a, "country_name": name, "region": g, "region_table7": T7_REGION[g],
                     "in_extract": int(e is not None),
                     "panel_provider": e[0] if e else "",
                     "panel_first_week": str(WEEK_END[start_w[a]].date()) if e else "",
                     "panel_last_week": str(WEEK_END[-1].date()) if e else "",
                     "currency": e[3] if e else ""})
    out["countries.csv"] = pd.DataFrame(rows)

    # --- categories (85; panel data only for four) ---
    rows = []
    for code, name, t in CATEGORY_LIST:
        rows.append({"category_code": code, "category_name": name, "product_type": PTYPE[t],
                     "in_extract": int(code in XP),
                     "volume_unit": CAT_SPEC[code][0] if code in XP else "",
                     "n_countries_tracked": n_tracked[code]})
    out["categories.csv"] = pd.DataFrame(rows)

    # --- periods ---
    out["periods.csv"] = pd.DataFrame({"period_id": PERIOD_BASE + np.arange(N_WEEKS),
                                       "week_start": (WEEK_END - pd.Timedelta(days=6)).strftime("%Y-%m-%d"),
                                       "week_end": WEEK_END.strftime("%Y-%m-%d")})

    # --- retailers ---
    rows = []
    for c in XC:
        fmts, _ = retail[c]
        for k, f in enumerate(fmts):
            rows.append({"country": c, "retailer_no": k + 1,
                         "retailer_name": ("All other outlets" if f == "other outlets" else f"{c} banner {k + 1}"),
                         "format": f, "sells_private_label": FORMAT_PL[f]})
    out["retailers.csv"] = pd.DataFrame(rows)

    # --- brands ---
    btype = np.where(B["role"] == "pl", "private label", np.where(B["role"] == "others", "all other brands", "national brand"))
    # opaque brand codes (a separate generator keeps the main random stream unchanged)
    names = sorted(set(F["brand_code"]))
    nums = np.random.default_rng(SEED + 1).choice(np.arange(10000, 100000), size=len(names), replace=False)
    opaque = dict(zip(names, [f"BR{n}" for n in nums]))
    opaque.update({"PRIVATE LABEL": "PRIVATE LABEL", "ALL OTHER BRANDS": "ALL OTHER BRANDS"})
    out["brands.csv"] = pd.DataFrame({"brand_id": B["brand_id"], "country": B["country"], "category_code": B["cat"],
                                      "brand_code": B["code"].map(opaque), "brand_type": btype})

    # --- products ---
    S["sku_id"] = 10001 + np.arange(len(S))
    out["products.csv"] = pd.DataFrame({"sku_id": S["sku_id"], "brand_id": B["brand_id"].values[S["brand_row"].values],
                                        "pack_size": S["pack_size"], "pack_unit": S["pack_unit"],
                                        "multipack": S["multipack"]})

    # --- SKU x week purchases ---
    si, ti = np.nonzero(units)
    out["sku_week_purchases.csv"] = pd.DataFrame({"sku_id": S["sku_id"].values[si], "period_id": PERIOD_BASE + ti,
                                                  "units": units[si, ti], "spend": spend[si, ti]})

    # --- brand x retailer x month listings ---
    listed, n_month = sim["listed"], sim["n_month"]
    rows_b, rows_m, rows_r, rows_n = [], [], [], []
    for i in np.where(national)[0]:
        ks = np.where(n_month[i] > 0)[0]
        for k in ks:
            rows_b.append(B.loc[i, "brand_id"]); rows_m.append(k); rows_r.append(0); rows_n.append(int(n_month[i, k]))
            for rr in np.where(listed[i, :, k] > 0)[0]:
                rows_b.append(B.loc[i, "brand_id"]); rows_m.append(k); rows_r.append(rr + 1); rows_n.append(int(listed[i, rr, k]))
    out["brand_retailer_month.csv"] = pd.DataFrame({"brand_id": rows_b, "month": MONTHS[np.array(rows_m)],
                                                    "retailer_no": rows_r, "n_items": rows_n})

    # --- category x retailer x month volumes ---
    vol_sku = units * S["pack_vol"].values[:, None]
    cellv = sim["cellv"]
    ncell = len(cells)
    vol_cw = np.zeros((ncell, N_WEEKS))
    spd_cw = np.zeros((ncell, N_WEEKS))
    np.add.at(vol_cw, cellv, vol_sku)
    np.add.at(spd_cw, cellv, spend)
    vol_cm = np.zeros((ncell, N_MONTHS))
    spd_cm = np.zeros((ncell, N_MONTHS))
    np.add.at(vol_cm.T, W2M, vol_cw.T)
    np.add.at(spd_cm.T, W2M, spd_cw.T)
    aff = ret_aff  # the same banner affinities that set the latent retail concentration
    rows = []
    for j, (c, p) in enumerate(cells):
        fmts, shr = retail[c]
        k0 = W2M[start_w[c]]
        for k in range(k0, N_MONTHS):
            w = shr[:, k] * np.exp(aff[j] + r.normal(0, .04, 7))
            w = w / w.sum()
            for rr in range(7):
                rows.append((c, p, MONTHS[k], rr + 1, vol_cm[j, k] * w[rr], spd_cm[j, k] * w[rr] * np.exp(r.normal(0, .02))))
    out["category_retailer_month.csv"] = pd.DataFrame(rows, columns=["country", "category_code", "month", "retailer_no",
                                                                     "volume", "spend"])

    # --- retailer grocery shares ---
    rows = []
    for c in XC:
        fmts, shr = retail[c]
        k0 = W2M[start_w[c]] - 1
        for k in range(k0, N_MONTHS):
            for rr in range(7):
                rows.append((c, rr + 1, MONTHS[k], 100 * shr[rr, k]))
    out["retailer_grocery_share.csv"] = pd.DataFrame(rows, columns=["country", "retailer_no", "month", "grocery_share_pct"])

    # --- category KPIs (provider's standard measures) ---
    occ = sim["occ"]
    occ_cw = np.zeros((ncell, N_WEEKS))
    np.add.at(occ_cw, cellv, occ)
    occ_cm = np.zeros((ncell, N_MONTHS))
    np.add.at(occ_cm.T, W2M, occ_cw.T)
    promo = sim["promo"]
    pvol_cw = np.zeros((ncell, N_WEEKS))
    np.add.at(pvol_cw, cellv, vol_sku * promo[S["brand_row"].values])
    pvol_cm = np.zeros((ncell, N_MONTHS))
    np.add.at(pvol_cm.T, W2M, pvol_cw.T)
    first_week = np.array([np.argmax(a) if a.any() else -1 for a in sim["avail"]])
    rows = []
    for j, (c, p) in enumerate(cells):
        k0 = W2M[start_w[c]]
        rows_j = np.where(B["cell"].values == j)[0]
        nat = rows_j[national[rows_j]]
        tot = np.array([vol_sku[S["brand_row"].values == i].sum() for i in nat])
        top10 = set(nat[np.argsort(-tot)[:10]])
        new_sku = np.array([(S["brand_row"].values[s] in top10) and first_week[s] > start_w[c] + 8
                            for s in range(len(S))])
        new_m = np.bincount(W2M[first_week[new_sku]], minlength=N_MONTHS) if new_sku.any() else np.zeros(N_MONTHS, int)
        for k in range(k0, N_MONTHS):
            wk = W2M == k
            hh_m = sim["hh"][c][wk].mean()
            o = occ_cm[j, k] / 1.1 * np.exp(r.normal(0, .02))
            buyers = hh_m * (1 - np.exp(-cell_df.loc[j, "pene_k"] * o / hh_m)) * np.exp(r.normal(0, .02))
            groc = hh_m * cell_df.loc[j, "groc_hh_usd"] * EXTRACT[c][4] * cpi[c][k] / 100 * \
                (1.12 if MONTHS[k].endswith("-12") else 1.0) * np.exp(r.normal(0, .015))
            pv = (pvol_cm[j, k] + .08 * vol_cm[j, k]) * r.uniform(.92, 1.08)
            rows.append((c, p, MONTHS[k], int(round(hh_m)), int(round(buyers)), int(round(o)),
                         spd_cm[j, k], groc, pv, int(new_m[k])))
    out["category_month_kpis.csv"] = pd.DataFrame(rows, columns=[
        "country", "category_code", "month", "panel_households", "category_buyers", "purchase_occasions",
        "category_spend", "grocery_spend_all_households", "promo_volume", "new_items_top10_brands"])

    # --- brand footprint ---
    out["brand_footprint.csv"] = (F.assign(brand_code=F["brand_code"].map(opaque))
                                  .sort_values(["brand_code", "country", "category_code"]).reset_index(drop=True))

    # --- Euromonitor channels (wide by year, as exported) ---
    rows = []
    for (c, p), arr in euro.items():
        for k, ch in enumerate(CHANNELS):
            row = {"country": c, "category_code": p, "channel": ch}
            for y_i, y in enumerate(YEARS):
                val = arr[y_i, k]
                if C_REGION[c] in {"Asia", "Latin America"} and y < 2008:
                    val = np.nan  # coverage starts later in these markets
                row[str(y)] = val
            rows.append(row)
    out["euromonitor_channels.csv"] = pd.DataFrame(rows)

    # --- country indicators (long) ---
    rows = []
    for c in XC:
        for y_i, y in enumerate(YEARS):
            rows.append((c, "population", y, ind[c]["population"][y_i], "million persons", "Euromonitor"))
            rows.append((c, "gdp_per_capita", y, ind[c]["gdp_per_capita_usd"][y_i], "USD, current prices", "Euromonitor"))
            rows.append((c, "real_gdp_growth", y, ind[c]["real_gdp_growth_pct"][y_i], "% per year", "Euromonitor"))
        gy = sorted(r.choice(YEARS, size=int(r.integers(4, 12)), replace=False))
        for y in gy:
            rows.append((c, "gini_index", int(y), culture[c]["gini"] + r.normal(0, .8), "0-100", "World Bank"))
        for dim in ["power_distance", "individualism", "masculinity", "uncertainty_avoidance",
                    "long_term_orientation", "indulgence"]:
            rows.append((c, dim, np.nan, culture[c][dim], "index score", "Hofstede, Hofstede and Minkov (2010)"))
    ci = pd.DataFrame(rows, columns=["country", "indicator", "year", "value", "unit", "source"])
    ci["year"] = ci["year"].astype("Int64")
    out["country_indicators.csv"] = ci

    # --- CPI monthly ---
    out["cpi_monthly.csv"] = pd.DataFrame([(c, MONTHS[k], cpi[c][k]) for c in XC for k in range(N_MONTHS)],
                                          columns=["country", "month", "cpi_2015_100"])

    # --- answer keys ---
    foc = np.where((B["role"] == "focal").values)[0]
    tb = ((B["start"] + B["end"]) / 2).values
    ak = pd.DataFrame({
        "brand_id": B["brand_id"].values[national],
        "passes_selection": (B["role"].values[national] == "focal").astype(int),
        "selection_note": B["role"].map({"focal": "", "small": "average share below 1%",
                                         "entrant": "fewer than three years of data",
                                         "interrupted": "interruption longer than six months"}).values[national],
        "true_base_share": B["share"].values[national],
        "midpoint_period": PERIOD_BASE + np.round(tb[national]).astype(int),
    })
    for m, nm in enumerate(INSTR):
        ak[f"true_mean_{nm}"] = mu[national, m]
        ak[f"true_annual_change_{nm}"] = delta[national, m]
        ak[f"true_change_moderators_{nm}"] = parts[national, m, 0]
        ak[f"true_change_region_{nm}"] = parts[national, m, 1]
    for m, nm in enumerate(INSTR):
        ak[f"true_comp_{nm}"] = comp[national, m]
    out["answer_key_brands.csv"] = ak

    beta_w = sim["beta_w"]
    rows = []
    for i in foc:
        ws = np.arange(int(B.loc[i, "start"]), int(B.loc[i, "end"]) + 1, 4)
        for t in ws:
            rows.append((B.loc[i, "brand_id"], PERIOD_BASE + t, beta_w[i, t, 0], beta_w[i, t, 1], beta_w[i, t, 2]))
    out["answer_key_elasticity_paths.csv"] = pd.DataFrame(rows, columns=["brand_id", "period_id", "true_price",
                                                                          "true_assort", "true_dist"])
    rows = []
    for k in MODERATORS:
        for m, nm in enumerate(INSTR):
            if k == "own_eff":
                rows.append((nm, k, -CAL["kappa"][m], "per unit of the brand's true mean elasticity"))
            elif k == "local":
                rows.append((nm, k, ES[k][m], "shift for local brands (0/1)"))
            else:
                rows.append((nm, k, CAL["lam"][m] * ES[k][m], "per SD of the latent moderator across focal brands"))
    out["answer_key_moderator_effects.csv"] = pd.DataFrame(rows, columns=["instrument", "moderator",
                                                                          "true_effect", "scale"])
    if return_internals:
        return out, dict(B=B, cells=cells, cell_df=cell_df, mu=mu, comp=comp, delta=delta, mod=mod, sim=sim,
                         start_w=start_w)
    return out


# --------------------------------------------------------------------------- #
# 7. Codebook and main
# --------------------------------------------------------------------------- #
LC = "local currency (see countries.currency)"
BASE_UNIT = "category base unit: kg for g packs, litres for ml packs (see categories.volume_unit)"
YEAR_COLS = {str(y): ("Channel share of the category's retail value sales in that year; missing before 2008 "
                      "in the Asian and Latin American markets", "percent") for y in YEARS}

CODEBOOK = {
    "countries.csv": {
        "description": "One row per country of the paper's 34-market design; the panel columns are filled "
                       "only for the 12 countries delivered in this extract.",
        "mimics": "Panel providers' coverage list (Kantar, GfK and IRI household panels via AiMark)",
        "unit": "country",
        "key": ["country"],
        "columns": {
            "country": "Country code (ISO 3166 alpha-2; CAM = the Central American regional panel)",
            "country_name": "Country name",
            "region": {"desc": "Region as grouped in the paper's sample description",
                       "values": "South/East Asia / Middle East / South America / North America / "
                                 "Eastern Europe / Western Europe"},
            "region_table7": {"desc": "Table 7 region row the country falls under (our reading; empty for "
                                      "Turkey, which has no Table 7 row)",
                              "values": "Asia / Eastern Europe / Latin America / North America / Western Europe"},
            "in_extract": {"desc": "1 if this extract contains panel data for the country", "values": "0 / 1"},
            "panel_provider": {"desc": "Household-panel provider (empty outside the extract)",
                               "values": "GfK / Kantar / IRI"},
            "panel_first_week": ("Week-ending date of the first delivered week (empty outside the extract)",
                                 "YYYY-MM-DD"),
            "panel_last_week": ("Week-ending date of the last delivered week (empty outside the extract)",
                                "YYYY-MM-DD"),
            "currency": "ISO 4217 code of the currency in which spend is reported (empty outside the extract)",
        },
    },
    "categories.csv": {
        "description": "One row per category of the 85-category design; panel data are delivered for four.",
        "mimics": "Panel provider's harmonized category list",
        "unit": "category",
        "key": ["category_code"],
        "columns": {
            "category_code": "Category code (our own codes; the paper's list is in a web appendix we did not consult)",
            "category_name": "Category name",
            "product_type": {"desc": "Product type, as in the Table 7 panels",
                             "values": "Food and beverages / Household care / Personal care"},
            "in_extract": {"desc": "1 if the extract contains panel data for the category", "values": "0 / 1"},
            "volume_unit": {"desc": "Base unit in which pack contents add up to volume (empty outside the "
                                    "extract); laundry and toothpaste mix g and ml packs",
                            "values": "kg / l / kg or l / l or kg"},
            "n_countries_tracked": ("Number of the 34 country panels that track the category", "count"),
        },
    },
    "periods.csv": {
        "description": "One row per panel week: the provider's running week number and calendar dates.",
        "mimics": "Panel provider's period master (week calendar)",
        "unit": "week",
        "key": ["period_id"],
        "columns": {
            "period_id": "Provider's running week number",
            "week_start": ("First day of the week (Monday)", "YYYY-MM-DD"),
            "week_end": ("Last day of the week (Sunday)", "YYYY-MM-DD"),
        },
    },
    "retailers.csv": {
        "description": "One row per retailer (banner) reported in a country panel; banner 7 is the provider's "
                       "bucket for all other outlets.",
        "mimics": "Panel provider's shop-type / banner list (codes instead of names)",
        "unit": "country-retailer",
        "key": ["country", "retailer_no"],
        "columns": {
            "country": "Country code (links countries.csv)",
            "retailer_no": "Retailer number within the country (links the other retailer files)",
            "retailer_name": "Synthetic banner name; 'All other outlets' for the residual bucket",
            "format": {"desc": "Store format",
                       "values": "hypermarket / supermarket / discounter / convenience / online / other outlets"},
            "sells_private_label": {"desc": "1 if the banner sells its own private label", "values": "0 / 1"},
        },
    },
    "brands.csv": {
        "description": "One row per brand line in a country-category panel: national brands, the private-label "
                       "aggregate and the bucket of all other brands. No selection has been applied.",
        "mimics": "Panel provider's brand dictionary for the delivered categories",
        "unit": "brand-category-country",
        "key": ["brand_id"],
        "columns": {
            "brand_id": "Brand-line identifier (one brand in one category and country)",
            "country": "Country code (links countries.csv)",
            "category_code": "Category code (links categories.csv)",
            "brand_code": "Synthetic brand-name code; the same code in another country or category is the same "
                          "brand name (links brand_footprint.csv). PRIVATE LABEL and ALL OTHER BRANDS are the "
                          "provider's aggregate lines",
            "brand_type": {"desc": "Line type", "values": "national brand / private label / all other brands"},
        },
    },
    "products.csv": {
        "description": "One row per SKU (item) of the delivered brand lines.",
        "mimics": "Panel provider's product (item) dictionary",
        "unit": "SKU",
        "key": ["sku_id"],
        "columns": {
            "sku_id": "SKU identifier",
            "brand_id": "Brand line of the SKU (links brands.csv)",
            "pack_size": ("Content of one item", "g or ml (see pack_unit)"),
            "pack_unit": {"desc": "Unit of pack_size", "values": "g / ml"},
            "multipack": ("Number of items bundled in one purchased unit", "count"),
        },
    },
    "sku_week_purchases.csv": {
        "description": "One row per SKU and week with at least one purchase recorded by the panel sample; "
                       "a missing row means no recorded purchase that week. Totals over panel households, "
                       "not projected to the population.",
        "mimics": "Household-panel purchase records (Kantar / GfK / IRI via AiMark), summed by SKU and week",
        "unit": "SKU-week",
        "key": ["sku_id", "period_id"],
        "columns": {
            "sku_id": "SKU (links products.csv)",
            "period_id": "Week (links periods.csv)",
            "units": ("Purchased units (one unit = one multipack where multipack > 1)", "units"),
            "spend": ("Amount paid for those units, after any discount, nominal", LC),
        },
    },
    "brand_retailer_month.csv": {
        "description": "One row per national brand, month and retailer at which at least one of the brand's "
                       "SKUs was on sale, plus a retailer_no 0 row with the brand's total number of SKUs on "
                       "sale anywhere in that month.",
        "mimics": "Provider's monthly listing (numeric distribution by item and banner) report",
        "unit": "brand-month-retailer",
        "key": ["brand_id", "month", "retailer_no"],
        "columns": {
            "brand_id": "Brand line (links brands.csv)",
            "month": ("Calendar month", "YYYY-MM"),
            "retailer_no": "Retailer (links retailers.csv); 0 = all outlets together",
            "n_items": ("Number of the brand's SKUs on sale in the month at that retailer (retailer_no 0: "
                        "anywhere)", "count"),
        },
    },
    "category_retailer_month.csv": {
        "description": "One row per country, category, month and retailer: category purchases of the panel "
                       "sample by retailer.",
        "mimics": "Provider's category-by-shop-type purchase report",
        "unit": "country-category-month-retailer",
        "key": ["country", "category_code", "month", "retailer_no"],
        "columns": {
            "country": "Country code",
            "category_code": "Category code",
            "month": ("Calendar month", "YYYY-MM"),
            "retailer_no": "Retailer (links retailers.csv)",
            "volume": ("Category volume bought at the retailer, panel sample", BASE_UNIT),
            "spend": ("Category spend at the retailer, panel sample, nominal", LC),
        },
    },
    "retailer_grocery_share.csv": {
        "description": "One row per country, retailer and month: the retailer's share of total grocery "
                       "spending (all categories). Starts one month before the panel so a lagged weight "
                       "exists for the first month.",
        "mimics": "Provider's total-grocery shop-share report",
        "unit": "country-retailer-month",
        "key": ["country", "retailer_no", "month"],
        "columns": {
            "country": "Country code",
            "retailer_no": "Retailer (links retailers.csv)",
            "month": ("Calendar month", "YYYY-MM"),
            "grocery_share_pct": ("Retailer's share of grocery spending in the month", "percent"),
        },
    },
    "category_month_kpis.csv": {
        "description": "One row per country, category and month: the provider's standard category measures.",
        "mimics": "Provider's monthly category KPI report (buyers, trips, promotion, new items)",
        "unit": "country-category-month",
        "key": ["country", "category_code", "month"],
        "columns": {
            "country": "Country code",
            "category_code": "Category code",
            "month": ("Calendar month", "YYYY-MM"),
            "panel_households": ("Households reporting in the panel (average over the month's weeks)", "households"),
            "category_buyers": ("Panel households that bought the category at least once in the month",
                                "households"),
            "purchase_occasions": ("Category shopping trips in the month, panel sample", "trips"),
            "category_spend": ("Category spend in the month, panel sample, nominal", LC),
            "grocery_spend_all_households": ("Total grocery spend of the panel households in the month, all "
                                             "categories, nominal", LC),
            "promo_volume": ("Category volume bought on promotion in the month, panel sample", BASE_UNIT),
            "new_items_top10_brands": ("SKUs first sold in the month by the category's ten largest brands",
                                       "count"),
        },
    },
    "brand_footprint.csv": {
        "description": "One row per brand-name code, country and category in which the name is sold, across "
                       "all 34 countries (national brands of the delivered categories only; the names "
                       "appear in 58 of the 85 categories).",
        "mimics": "Provider's cross-country brand dictionary (which names appear in which panels)",
        "unit": "brand-country-category",
        "key": ["brand_code", "country", "category_code"],
        "columns": {
            "brand_code": "Brand-name code (links brands.csv)",
            "country": "Country code (links countries.csv; includes countries outside the extract)",
            "category_code": "Category code (links categories.csv; includes categories outside the extract)",
        },
    },
    "euromonitor_channels.csv": {
        "description": "One row per country, category and channel, one column per year: the channel's share "
                       "of retail value sales, as exported.",
        "mimics": "Euromonitor Passport channel-share export (wide, one column per year)",
        "unit": "country-category-channel",
        "key": ["country", "category_code", "channel"],
        "columns": {
            "country": "Country code",
            "category_code": "Category code",
            "channel": {"desc": "Retail channel",
                        "values": "Hypermarkets / Supermarkets / Discounters / Convenience stores / "
                                  "Traditional grocery retailers / E-commerce / Other channels"},
            **YEAR_COLS,
        },
    },
    "country_indicators.csv": {
        "description": "One row per country, indicator and year (no year for the time-invariant cultural "
                       "scores). Values are synthetic approximations, not published statistics.",
        "mimics": "Stacked exports from Euromonitor (population, GDP), the World Bank (Gini) and the "
                  "Hofstede, Hofstede and Minkov (2010) country scores",
        "unit": "country-indicator-year",
        "key": ["country", "indicator", "year"],
        "columns": {
            "country": "Country code",
            "indicator": {"desc": "Indicator",
                          "values": "population / gdp_per_capita / real_gdp_growth / gini_index / power_distance / "
                                    "individualism / masculinity / uncertainty_avoidance / "
                                    "long_term_orientation / indulgence"},
            "year": ("Year (empty for the cultural scores); the Gini index exists for some years only", "year"),
            "value": "Indicator value, in the unit given in the next column",
            "unit": "Unit of value",
            "source": "Source the row imitates",
        },
    },
    "cpi_monthly.csv": {
        "description": "One row per country and month: the consumer price index.",
        "mimics": "National statistics office CPI series (as distributed by a macro database)",
        "unit": "country-month",
        "key": ["country", "month"],
        "columns": {
            "country": "Country code",
            "month": ("Calendar month", "YYYY-MM"),
            "cpi_2015_100": ("Consumer price index", "2015 average = 100"),
        },
    },
    "answer_key_brands.csv": {
        "description": "ANSWER KEY (not part of any real delivery). One row per national brand line: whether "
                       "it should pass the paper's selection rules and its true elasticities. True changes are "
                       "zero for lines that fail the rules.",
        "mimics": "Not a real source: the simulator's true parameters",
        "unit": "brand-category-country",
        "key": ["brand_id"],
        "columns": {
            "brand_id": "Brand line (links brands.csv)",
            "passes_selection": {"desc": "1 if the line meets the share, interruption and length rules",
                                 "values": "0 / 1"},
            "selection_note": "Rule the line fails (empty if it passes)",
            "true_base_share": ("Base volume share used by the simulator", "share (0-1)"),
            "midpoint_period": ("Centre week of the brand's span, where the linear path equals the true mean",
                                "period_id"),
            **{f"true_mean_{nm}": (f"True {lab} elasticity at the centre of the brand's span", "elasticity")
               for nm, lab in [("price", "price"), ("assort", "assortment"), ("dist", "distribution")]},
            **{f"true_annual_change_{nm}": (f"True linear change of the {lab} elasticity per year (target of "
                                            "alpha1 x 52 in Eq. 2)", "elasticity per year")
               for nm, lab in [("price", "price"), ("assort", "assortment"), ("dist", "distribution")]},
            **{f"true_change_moderators_{nm}": (f"Part of true_annual_change_{nm} built from the moderators "
                                                "(effect sizes x standardized moderators, local-brand shift, "
                                                "convergence term)", "elasticity per year")
               for nm in INSTR},
            **{f"true_change_region_{nm}": (f"Region shift in true_annual_change_{nm} that sets region means "
                                            "to the Table 7 region means", "elasticity per year")
               for nm in INSTR},
            **{f"true_comp_{nm}": (f"True competitive {lab} elasticity (constant over time)", "elasticity")
               for nm, lab in [("price", "price"), ("assort", "assortment"), ("dist", "distribution")]},
        },
    },
    "answer_key_elasticity_paths.csv": {
        "description": "ANSWER KEY. One row per brand that passes selection and every fourth week of its "
                       "span: the true weekly elasticities (linear path plus a slow wiggle, clipped to "
                       "[-8, 2] for price and [-1, 3] for the other two).",
        "mimics": "Not a real source: the simulator's true elasticity paths",
        "unit": "brand-week (every fourth week)",
        "key": ["brand_id", "period_id"],
        "columns": {
            "brand_id": "Brand line (links brands.csv)",
            "period_id": "Week (links periods.csv)",
            "true_price": ("True own price elasticity in the week", "elasticity"),
            "true_assort": ("True own assortment elasticity in the week", "elasticity"),
            "true_dist": ("True own distribution elasticity in the week", "elasticity"),
        },
    },
    "answer_key_moderator_effects.csv": {
        "description": "ANSWER KEY. One row per instrument and Table 4 moderator: the true effect on the "
                       "annual change in the elasticity, set from the sign and size in Table 8.",
        "mimics": "Not a real source: the simulator's moderator effects",
        "unit": "instrument-moderator",
        "key": ["instrument", "moderator"],
        "columns": {
            "instrument": {"desc": "Marketing-mix instrument", "values": "price / assort / dist"},
            "moderator": "Moderator name (README Section 3 lists how each one is built from the raw files)",
            "true_effect": ("True effect on the annual change of the elasticity", "see scale"),
            "scale": "What one unit of the moderator means for true_effect",
        },
    },
}

DECIMALS = {
    "sku_week_purchases.csv": {"spend": 2},
    "category_retailer_month.csv": {"volume": 3, "spend": 2},
    "retailer_grocery_share.csv": 3,
    "category_month_kpis.csv": {"category_spend": 2, "grocery_spend_all_households": 0, "promo_volume": 3},
    "euromonitor_channels.csv": 2,
    "country_indicators.csv": 3,
    "cpi_monthly.csv": 3,
}


def main() -> None:
    r = ms.rng(SEED)
    for name, df in build(r).items():
        ms.save_csv(df, DATA_DIR, name, decimals=DECIMALS.get(name, 4))
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
