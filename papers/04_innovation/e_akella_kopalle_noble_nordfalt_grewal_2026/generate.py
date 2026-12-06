"""
Synthetic raw data for:
    Akella, L. Y., Kopalle, P. K., Noble, S. M., Nordfält, J., & Grewal, D. (2026), "The Impact of
    Interdepartmental Distance on Joint Sales in Retail Stores," Journal of Marketing (online first,
    pp. 1-22). https://doi.org/10.1177/00222429261419762

What the paper describes (paraphrased; printed page numbers of the online-first article):
    Study 1 (pp. 8-12)
    - A Swedish grocery chain: weekly sales at department and category level, 64 stores, 52 weeks
                                                        -> data/s1_dept_week_sales.csv
                                                           data/s1_category_week_sales_sample.csv (4 weeks)
                                                           data/s1_department_master.csv
                                                           data/s1_category_master.csv
    - Store classification: larger vs. smaller supermarket, SKU ranges (Table 2)
                                                        -> data/s1_stores.csv
    - Store blueprints: entrance, exit, department locations, layout type and number of categories
      per department, read off by eight research assistants and verified by two authors (p. 8)
                                                        -> data/s1_blueprints.csv
                                                           data/s1_blueprint_departments.csv
                                                           data/s1_blueprint_checks.csv
    Study 2 (pp. 15-17)
    - Online experiment (200 Prolific respondents, 5 within-subject department pairs on a store map)
                                                        -> data/s2_store_map.csv
                                                           data/s2_responses.csv

There is no basket or loyalty-card data in the paper: "joint sales" is the sum of two departments'
weekly sales (p. 8, Table 2), so the raw inputs are department-week sales, not transactions.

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

TITLE = "Akella, Kopalle, Noble, Nordfält & Grewal (2026), Interdepartmental Distance and Joint Sales"
SEED = 20270405
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants taken from the paper (page / table references)
# --------------------------------------------------------------------------- #
N_STORES = 64                 # p. 8: 64 stores
N_LARGER = 32                 # p. 14: "all the 32 larger supermarkets" (so 32 smaller: assumed)
N_WEEKS = 52                  # p. 8: 52 weeks
DEPTS_MIN, DEPTS_MAX = 25, 28  # p. 8: at least 25 and at most 28 departments per store
N_PAIR_WEEKS = 1_117_477      # Tables 5 and 6: N of the store x department-pair x week panel
SKU_LARGER = (12_000, 19_000)  # Table 2
SKU_SMALLER = (7_000, 11_000)  # Table 2
N_RA = 8                      # p. 8: eight research assistants coded the blueprints
# Number of departments per store (25-28, p. 8). The split is assumed: Table 4 reports Size mean .490
# with 32 of 64 stores larger, so larger stores must contribute slightly fewer pair-weeks.
N_DEPTS_LARGER = {25: 8, 26: 12, 27: 8, 28: 4}
N_DEPTS_SMALLER = {25: 4, 26: 8, 27: 12, 28: 8}
AREA_LARGER = {17: 146.33, 20: 32.6, 21: 31.44}  # p. 14: mean areas (sq m) in larger supermarkets
S2_N_RECRUITED = 200          # p. 16: 200 Prolific respondents, 1 failed the attention check
S2_PAIRS = [3, 6, 15, 24, 33]  # p. 16: every pair contains Department 5
S2_MEAN_BUY = {3: 5.63, 6: 3.81, 15: 5.52, 24: 4.87, 33: 2.59}    # p. 16 and Table 8
S2_MEAN_UNREL = {3: 5.51, 6: 4.84, 15: 5.27, 24: 8.73, 33: 8.51}  # pp. 16-17 and Table 8

# --------------------------------------------------------------------------- #
# 2. Department types. Names are the 28 department labels in the paper's Figure 5.
#    Numbers 17, 20 and 21 follow p. 14 (bread, manual deli, fish); the other numbers,
#    and everything else in this table, are assumptions (the real list is in the
#    paper's Web Appendix A, which is not reproduced here).
#    share = weekly sales share of a typical store (calibrated, see README section 5)
#    zone  = preferred zone (entry area, perimeter wall, centre store)
#    kind  = fresh / dry / freeflow-prone (drives the typical layout type)
# --------------------------------------------------------------------------- #
DEPARTMENTS = [
    # no, name,                                  categories, kind,      zone pref (entry, perim, interior), optional, area_l (sq m)
    (1, "Flowers and flower accessories",            2, "freeflow", (0.60, 0.20, 0.20), True, 25.0),
    (2, "Frozen",                                    10, "fresh",   (0.05, 0.80, 0.15), False, 95.0),
    (3, "Cold drinks",                                6, "fresh",   (0.10, 0.70, 0.20), False, 60.0),
    (4, "Confectionery",                              7, "dry",     (0.20, 0.20, 0.60), False, 55.0),
    (5, "Gluten free",                                1, "dry",     (0.05, 0.15, 0.80), True, 10.0),
    (6, "Other staple commodities",                   3, "dry",     (0.05, 0.10, 0.85), False, 30.0),
    (7, "Breakfast",                                  4, "dry",     (0.05, 0.10, 0.85), False, 35.0),
    (8, "Hot beverages",                              4, "dry",     (0.05, 0.10, 0.85), False, 30.0),
    (9, "Baking",                                     5, "dry",     (0.05, 0.10, 0.85), False, 30.0),
    (10, "Cans, soups, sauce, and world food",        9, "dry",     (0.05, 0.10, 0.85), False, 60.0),
    (11, "Seasoning",                                 3, "dry",     (0.05, 0.10, 0.85), False, 18.0),
    (12, "Snacks",                                    5, "dry",     (0.15, 0.15, 0.70), False, 45.0),
    (13, "Dry foods",                                 9, "dry",     (0.05, 0.10, 0.85), False, 60.0),
    (14, "Pets",                                      3, "dry",     (0.05, 0.20, 0.75), True, 25.0),
    (15, "Household chemicals",                      11, "dry",     (0.05, 0.25, 0.70), False, 60.0),
    (16, "Health and beauty",                        24, "freeflow", (0.10, 0.25, 0.65), False, 70.0),
    (17, "Bread",                                     5, "fresh",   (0.25, 0.55, 0.20), False, 146.33),
    (18, "Processed meat",                            5, "fresh",   (0.05, 0.80, 0.15), False, 45.0),
    (19, "Cold cuts",                                 5, "fresh",   (0.05, 0.80, 0.15), False, 50.0),
    (20, "Manual deli",                               2, "freeflow", (0.10, 0.80, 0.10), False, 32.6),
    (21, "Fish",                                      3, "freeflow", (0.05, 0.85, 0.10), False, 31.44),
    (22, "Fresh meat and poultry",                    7, "fresh",   (0.05, 0.85, 0.10), False, 85.0),
    (23, "Foods, salads, and chilled sauce",          4, "fresh",   (0.10, 0.75, 0.15), False, 40.0),
    (24, "Dairy",                                    12, "fresh",   (0.05, 0.85, 0.10), False, 110.0),
    (25, "Cheese and platter",                        5, "fresh",   (0.05, 0.80, 0.15), False, 45.0),
    (26, "For babies and children",                   3, "dry",     (0.05, 0.15, 0.80), True, 22.0),
    (27, "Fruits and vegetables",                    13, "freeflow", (0.75, 0.15, 0.10), False, 130.0),
    (28, "Cuisine",                                   3, "dry",     (0.05, 0.15, 0.80), True, 15.0),
]
DEPT = pd.DataFrame(DEPARTMENTS, columns=["dept_no", "name", "n_categories", "kind", "zone_p",
                                          "optional", "area_l"]).set_index("dept_no")
CORE = DEPT.index[~DEPT.optional].to_numpy()          # 23 departments present in every store (assumed)
OPTIONAL = DEPT.index[DEPT.optional].to_numpy()       # 5 departments present in some stores (assumed)

# Relative weekly sales weight of each department type (sums to 1 over the 28 types). Start values
# were typical grocery shares; they were then calibrated (README section 5) so that Equation 2 of the
# paper, estimated on correctly built variables, reproduces the signs of Table 6.
SHARES = {
    1: 0.0067, 2: 0.0471, 3: 0.0341, 4: 0.0364, 5: 0.0043, 6: 0.0168, 7: 0.0164, 8: 0.0199,
    9: 0.0176, 10: 0.0410, 11: 0.0143, 12: 0.0249, 13: 0.0384, 14: 0.0080, 15: 0.0200, 16: 0.0559,
    17: 0.0844, 18: 0.0469, 19: 0.0538, 20: 0.0128, 21: 0.0100, 22: 0.1603, 23: 0.0283, 24: 0.0669,
    25: 0.0473, 26: 0.0080, 27: 0.0735, 28: 0.0062,
}

# Layout-type probabilities (racetrack, grid, free flow) by department kind and store size (assumed)
LAYOUT_P = {
    ("freeflow", 1): (0.15, 0.30, 0.55), ("freeflow", 0): (0.10, 0.55, 0.35),
    ("fresh", 1): (0.50, 0.40, 0.10), ("fresh", 0): (0.25, 0.68, 0.07),
    ("dry", 1): (0.03, 0.93, 0.04), ("dry", 0): (0.02, 0.95, 0.03),
}
LAYOUTS = np.array(["racetrack", "grid", "free flow"])

# Behavioural parameters of the synthetic data-generating process (all assumed)
GEO = dict(Wl=(46, 61), Hl=(30.5, 40), Ws=(34.5, 46), Hs=(24, 31.5), p_corner_l=0.80, p_corner_s=0.45,
           band=6.0, r_entry=(3.0, 12.0), rmin=6.0, dmin=3.0)
SD_POPULARITY = 0.25   # store-specific department popularity (log scale)
PULL = 0.5             # popular departments are placed closer to the entrance (radial pull)
TRAFFIC_DECAY = 0.15   # grid departments' sales fall with distance from the entrance
DESTINATION_RATIO = -2.0  # same effect for racetrack / free-flow departments, relative to grid
CROSS = dict(kappa=0.60, dstar=20.0, floor=2.0, bL=0.5, aL=1.0, aV=0.5)  # cross-department shopping
ETA_SD = 0.12          # idiosyncratic store-department sales level (log scale)
SCALE = dict(larger=(2.29e6, 0.40e6), smaller=(1.168e6, 0.21e6))  # store sales scale, SEK per week


# --------------------------------------------------------------------------- #
# 3. Latent store world (geometry, layouts, sales levels)
# --------------------------------------------------------------------------- #
def lognormal(r: np.random.Generator, mean: float, sd: float, n: int) -> np.ndarray:
    return ms.lognormal_mean_sd(mean, sd, n, r)


def make_stores(r: np.random.Generator) -> pd.DataFrame:
    larger = np.array([1] * N_LARGER + [0] * (N_STORES - N_LARGER))
    r.shuffle(larger)
    g = GEO
    W = np.where(larger == 1, r.uniform(*g["Wl"], N_STORES), r.uniform(*g["Ws"], N_STORES))
    H = np.where(larger == 1, r.uniform(*g["Hl"], N_STORES), r.uniform(*g["Hs"], N_STORES))
    big = np.flatnonzero(larger == 1)[0]          # one unusually long larger store
    W[big], H[big] = 82.0, 45.0
    corner = r.random(N_STORES) < np.where(larger == 1, g["p_corner_l"], g["p_corner_s"])
    left = r.random(N_STORES) < 0.5
    ex = np.where(corner, np.where(left, r.uniform(1.5, 4, N_STORES), W - r.uniform(1.5, 4, N_STORES)),
                  W * r.uniform(0.25, 0.75, N_STORES))
    ey = r.uniform(0.5, 2.0, N_STORES)
    side = np.where(ex < W / 2, 1.0, -1.0)
    exit_x = np.clip(ex + side * r.uniform(4, 10, N_STORES), 1, W - 1)
    skus = np.where(larger == 1, r.integers(SKU_LARGER[0], SKU_LARGER[1] + 1, N_STORES),
                    r.integers(SKU_SMALLER[0], SKU_SMALLER[1] + 1, N_STORES))
    # how many of the 5 optional departments each store has (25-28 departments in total)
    n_dep = np.empty(N_STORES, dtype=int)
    for flag, spec in ((1, N_DEPTS_LARGER), (0, N_DEPTS_SMALLER)):
        idx = np.flatnonzero(larger == flag)
        n_dep[idx] = r.permutation(np.repeat(list(spec), list(spec.values())))
    n_opt = n_dep - len(CORE)
    return pd.DataFrame({"s": np.arange(N_STORES), "larger": larger, "W": W, "H": H, "ex": ex,
                         "ey": ey, "exit_x": exit_x, "skus": skus, "n_opt": n_opt})


def place_departments(r: np.random.Generator, stores: pd.DataFrame) -> pd.DataFrame:
    """Department midpoints (metres, store coordinates), zone, layout type and popularity."""
    g = GEO
    rows = []
    for s in stores.itertuples(index=False):
        present = np.sort(np.concatenate([CORE, r.choice(OPTIONAL, int(s.n_opt), replace=False)]))
        order = r.permutation(present)
        pts, zones = [], []
        for dno in order:
            zp = np.array(DEPT.loc[dno, "zone_p"], float)
            z = r.choice(["entry", "perimeter", "interior"], p=zp / zp.sum())
            for _ in range(4000):
                if z == "entry":
                    ang, rad = r.uniform(0.15, np.pi - 0.15), r.uniform(*g["r_entry"])
                    x, y = s.ex + rad * np.cos(ang), s.ey + rad * np.sin(ang)
                elif z == "perimeter":
                    wall = r.choice(["L", "R", "B"], p=[0.3, 0.3, 0.4])
                    if wall == "L":
                        x, y = r.uniform(1, g["band"]), r.uniform(1, s.H - 1)
                    elif wall == "R":
                        x, y = r.uniform(s.W - g["band"], s.W - 1), r.uniform(1, s.H - 1)
                    else:
                        x, y = r.uniform(1, s.W - 1), r.uniform(s.H - g["band"], s.H - 1)
                else:
                    x, y = r.uniform(g["band"], s.W - g["band"]), r.uniform(g["band"] * 0.6, s.H - g["band"])
                if not (0.5 < x < s.W - 0.5 and 0.5 < y < s.H - 0.5):
                    continue
                if z != "entry" and np.hypot(x - s.ex, y - s.ey) < g["rmin"]:
                    continue
                if all((x - a) ** 2 + (y - b) ** 2 > g["dmin"] ** 2 for a, b in pts):
                    break
            pts.append((x, y))
            zones.append(z)
        pts = np.array(pts)
        # one to three pairs of departments share a gondola (two faces of one fixture)
        for _ in range(int(r.integers(1, 4))):
            a, b = r.choice(len(pts), 2, replace=False)
            pts[b] = pts[a] + r.normal(0, 0.5, 2)
            zones[b] = zones[a]
        for k, dno in enumerate(order):
            p = np.array(LAYOUT_P[(DEPT.loc[dno, "kind"], int(s.larger))], float)
            rows.append((s.s, dno, pts[k, 0], pts[k, 1], zones[k], r.choice(LAYOUTS, p=p / p.sum())))
    d = pd.DataFrame(rows, columns=["s", "dept_no", "x0", "y0", "zone", "layout"])
    d = d.sort_values(["s", "dept_no"]).reset_index(drop=True)
    # store-specific popularity; managers pull popular departments towards the entrance
    d["nu"] = r.normal(0, SD_POPULARITY, len(d))
    st = stores.set_index("s").loc[d.s]
    dx, dy = d.x0.to_numpy() - st.ex.to_numpy(), d.y0.to_numpy() - st.ey.to_numpy()
    rad, ang = np.hypot(dx, dy), np.arctan2(dy, dx)
    rad = rad * np.exp(-PULL * d.nu.to_numpy())
    d["x"] = np.clip(st.ex.to_numpy() + rad * np.cos(ang), 0.5, st.W.to_numpy() - 0.5)
    d["y"] = np.clip(st.ey.to_numpy() + rad * np.sin(ang), 0.3, st.H.to_numpy() - 0.5)
    d["rad"] = np.hypot(d.x.to_numpy() - st.ex.to_numpy(), d.y.to_numpy() - st.ey.to_numpy())
    return d


def pair_table(stores: pd.DataFrame, depts: pd.DataFrame) -> pd.DataFrame:
    """All unordered department pairs within each store (latent truth, in metres)."""
    out = []
    ncat = DEPT.n_categories
    for s, g in depts.groupby("s", sort=True):
        i, j = np.triu_indices(len(g), 1)
        ex, ey = stores.loc[s, "ex"], stores.loc[s, "ey"]
        x, y = g.x.to_numpy(), g.y.to_numpy()
        vi = np.stack([x[i] - ex, y[i] - ey])
        vj = np.stack([x[j] - ex, y[j] - ey])
        cos = (vi * vj).sum(0) / (np.hypot(*vi) * np.hypot(*vj))
        lay = g.layout.to_numpy()
        c = ncat.loc[g.dept_no.to_numpy()].to_numpy()
        out.append(pd.DataFrame({
            "s": s, "i": g.dept_no.to_numpy()[i], "j": g.dept_no.to_numpy()[j],
            "ii": g.index.to_numpy()[i], "jj": g.index.to_numpy()[j],
            "idd": np.hypot(x[i] - x[j], y[i] - y[j]), "theta": np.arccos(np.clip(cos, -1, 1)),
            "layout": (lay[i] != lay[j]).astype(int), "variety": np.abs(c[i] - c[j])}))
    return pd.concat(out, ignore_index=True)


def cross_shopping(depts: pd.DataFrame, pairs: pd.DataFrame) -> np.ndarray:
    """Department sales multiplier from cross-department shopping.

    Each partner department k adds h(d) + bL * different_layout
                                   + d * (aL * different_layout + aV * variety_gap / 10),
    with d = distance / dstar and h an inverted U (0 at 0 m, peak at dstar, negative beyond
    2 * dstar): nearby departments compete as substitutes, distant ones are unrelated, and a
    different layout or a larger variety gap makes distance work more in a department's favour.
    The multiplier is 1 + kappa * (department's mean over partners - store mean).
    """
    c = CROSS
    d = pairs.idd.to_numpy() / c["dstar"]
    h = np.maximum(d * (2 - d), -c["floor"])
    lay, var = pairs.layout.to_numpy(), pairs.variety.to_numpy()
    f = h + c["bL"] * lay + d * (c["aL"] * lay + c["aV"] * var / 10)
    acc = np.zeros(len(depts))
    cnt = np.zeros(len(depts))
    for col in ("ii", "jj"):
        np.add.at(acc, pairs[col].to_numpy(), f)
        np.add.at(cnt, pairs[col].to_numpy(), 1)
    pbar = acc / cnt
    pbar = pbar - pd.Series(pbar).groupby(depts.s.to_numpy()).transform("mean").to_numpy()
    return 1 + c["kappa"] * pbar


def sales_components(r: np.random.Generator, stores: pd.DataFrame, depts: pd.DataFrame,
                     pairs: pd.DataFrame) -> np.ndarray:
    """Mean weekly sales of each store-department divided by its type share (SEK)."""
    sc = np.where(stores.larger == 1, lognormal(r, *SCALE["larger"], len(stores)),
                  lognormal(r, *SCALE["smaller"], len(stores)))
    rad = depts.rad.to_numpy()
    rbar = depts.groupby("s").rad.transform("mean").to_numpy()
    eta = r.normal(0, ETA_SD, len(depts))
    # centre-store grid departments live on passing traffic; racetrack / free-flow departments
    # are destinations and lose less (or gain) when they sit deeper in the store
    decay = np.where(depts.layout.to_numpy() == "grid", TRAFFIC_DECAY, TRAFFIC_DECAY * DESTINATION_RATIO)
    level = np.exp(depts.nu.to_numpy() - decay * (rad - rbar) / rbar + eta)
    return sc[depts.s.to_numpy()] * level * cross_shopping(depts, pairs)


def latent_world(seed: int = SEED):
    """Geometry, pairs and share-free sales components (used by build() and for calibration)."""
    r_geo, r_lvl = (np.random.default_rng([seed, k]) for k in (1, 2))
    stores = make_stores(r_geo)
    depts = place_departments(r_geo, stores)
    pairs = pair_table(stores, depts)
    comp = sales_components(r_lvl, stores, depts, pairs)
    return stores, depts, pairs, comp


# --------------------------------------------------------------------------- #
# 4. Identifiers, calendar and seasonality (all assumed: the paper reports no dates)
# --------------------------------------------------------------------------- #
WEEKS = np.arange(1, N_WEEKS + 1)
NON_DEPT_LINES = [("D900", "Bottle deposit refunds"), ("D910", "Carrier bags"),
                  ("D920", "Gift cards and lottery")]
CATEGORY_WEEKS = (10, 11, 12, 13)        # 4-week category-level sample shipped here (file size)
RESTATED = [(0, 11), (1, 30), (2, 44), (3, 5)]   # (k-th restated store, first week); 3 weeks each

CATEGORY_NAMES = {
    1: "Cut flowers; Plants and flower accessories",
    2: "Frozen vegetables; Frozen berries and fruit; Frozen fish and seafood; Frozen meat and poultry; "
       "Frozen ready meals; Frozen pizza; Frozen potato products; Ice cream; Frozen bakery; Frozen desserts",
    3: "Soft drinks; Mineral and sparkling water; Juice and nectar; Energy and sports drinks; "
       "Low-alcohol beer and cider; Syrups and cordials",
    4: "Chocolate bars; Boxed chocolates; Pick-and-mix; Bagged sweets; Chewing gum; Pastilles; "
       "Seasonal confectionery",
    5: "Gluten-free products",
    6: "Sugar and sweeteners; Long-life milk and cream; Eggs",
    7: "Breakfast cereals; Muesli and granola; Porridge and oats; Jam and spreads",
    8: "Coffee; Tea; Cocoa drinks; Coffee capsules",
    9: "Flour; Baking sugar and decorations; Yeast and baking powder; Baking mixes; Baking nuts and dried fruit",
    10: "Canned vegetables; Canned fish; Canned meat; Soups; Pasta sauces; Ketchup and mustard; "
        "Asian food; Mexican food; Indian and Middle Eastern food",
    11: "Spices and herbs; Stock and bouillon; Salt and pepper",
    12: "Crisps; Popcorn and puffs; Nuts and seeds; Snack crackers; Dips",
    13: "Pasta; Rice; Grains and couscous; Noodles; Dried legumes; Crispbread; Biscuits; Dried fruit; "
        "Cooking oil and vinegar",
    14: "Dog food; Cat food; Pet accessories and litter",
    15: "Laundry detergent; Fabric softener; Dishwashing liquid; Dishwasher tablets; All-purpose cleaners; "
        "Bathroom cleaners; Toilet paper; Kitchen paper; Bin and freezer bags; Foil and cling film; "
        "Batteries and light bulbs",
    16: "Shampoo; Conditioner; Hair styling; Hair colour; Shower gel; Bar soap; Deodorant; Toothpaste; "
        "Toothbrushes; Mouthwash and dental care; Shaving; Facial care; Body lotion; Sun care; Cosmetics; "
        "Nail care; Feminine hygiene; Incontinence; Cotton and wipes; Plasters and first aid; "
        "Pain relief (OTC); Cold and allergy (OTC); Vitamins and supplements; Condoms",
    17: "Soft bread; Rye and wholegrain bread; Baguettes and rolls; Buns and pastries; Tortillas and flatbread",
    18: "Sausages; Bacon; Meatballs; Ready-cooked meat; Liver pate",
    19: "Sliced ham; Sliced salami; Sliced poultry; Sliced roast beef; Meat spreads",
    20: "Deli counter meats; Deli counter salads",
    21: "Fresh fish counter; Shellfish; Smoked and cured fish",
    22: "Beef; Pork; Minced meat; Lamb; Chicken; Other poultry; Marinated and barbecue meat",
    23: "Chilled ready meals; Salads; Chilled sauces and dressings; Chilled pies and quiches",
    24: "Milk; Sour milk and kefir; Yoghurt; Cream; Butter; Margarine and spreads; Sour cream; "
        "Quark and cottage cheese; Plant-based milk; Plant-based yoghurt; Chilled desserts; Chilled juice",
    25: "Hard cheese; Soft and mould cheese; Sliced cheese; Grated and cooking cheese; Cheese platters",
    26: "Baby food; Nappies; Baby care",
    27: "Apples and pears; Citrus; Bananas; Berries; Stone fruit; Exotic fruit; Potatoes; Root vegetables; "
        "Onions and garlic; Tomatoes and cucumbers; Lettuce and salad greens; Cabbage and other vegetables; "
        "Herbs and sprouts",
    28: "Cookware; Cutlery and kitchen utensils; Disposable tableware",
}

LAYOUT_SPELLINGS = {
    "racetrack": ["racetrack", "Racetrack", "race track", "Race-track", "RT", "loop"],
    "grid": ["grid", "Grid", "GRID", "grid "],
    "free flow": ["free flow", "Free-flow", "freeflow", "Free flow", "FF"],
}


def identifiers(r: np.random.Generator):
    store_no = np.sort(r.choice(np.arange(1101, 1990), N_STORES, replace=False))
    codes = r.choice(np.arange(101, 200), len(DEPT), replace=False)   # retailer's internal codes
    dept_code = {int(d): f"D{c}" for d, c in zip(DEPT.index, codes)}
    return store_no, dept_code


def week_index() -> np.ndarray:
    """Common weekly sales index (mean 1); week numbers are relative, the year is not reported."""
    idx = 1 + 0.03 * np.cos(2 * np.pi * (WEEKS - 2) / 52)
    for wk, bump in {14: 0.08, 25: 0.10, 51: 0.16, 52: 0.06}.items():   # Easter, Midsummer, Christmas
        idx[wk - 1] *= 1 + bump
    idx[27:31] *= 0.94                                                # summer holiday weeks
    return idx / idx.mean()


def dept_season() -> pd.DataFrame:
    """Department-specific seasonal multipliers (28 x 52, each row has mean 1)."""
    m = pd.DataFrame(1.0, index=DEPT.index, columns=WEEKS)
    summer = [w for w in WEEKS if 23 <= w <= 33]
    m.loc[3, summer] *= 1.35                                  # cold drinks
    m.loc[2, summer] *= 1.12                                  # frozen (ice cream)
    m.loc[1, [7, 14, 22, 48, 51]] *= [1.8, 1.4, 1.7, 1.3, 1.9]  # flowers
    m.loc[4, [14, 51, 52]] *= [1.5, 1.6, 1.2]                 # confectionery
    m.loc[22, [25, 51]] *= [1.15, 1.12]                       # fresh meat
    m.loc[21, [14, 25, 51]] *= [1.3, 1.4, 1.6]                # fish
    return m.div(m.mean(axis=1), axis=0)


# --------------------------------------------------------------------------- #
# 5. Weekly department sales extract
# --------------------------------------------------------------------------- #
def missing_weeks(r: np.random.Generator, depts: pd.DataFrame, n_dep: np.ndarray):
    """Department-weeks absent from the extract (refits, closed service counters).

    The count is set so that the store x department-pair x week panel has exactly N_PAIR_WEEKS
    rows (Tables 5-6): each missing department-week removes (departments in the store - 1) pairs.
    """
    excess = int((n_dep * (n_dep - 1) // 2).sum()) * N_WEEKS - N_PAIR_WEEKS
    if excess < 0:
        raise ValueError("too few departments for the paper's N")
    by_store = {s: g.dept_no.to_numpy() for s, g in depts.groupby("s")}
    weight = pd.Series(np.where(np.isin(DEPT.index, [1, 20, 21]), 4.0, 1.0), index=DEPT.index)
    used, blocks = set(), []
    while excess > 450:
        s = int(r.integers(N_STORES))
        w = weight.loc[by_store[s]].to_numpy()
        d = int(r.choice(by_store[s], p=w / w.sum()))
        length = int(r.choice([1, 2, 3, 4], p=[0.4, 0.3, 0.2, 0.1]))
        t0 = int(r.integers(1, N_WEEKS - length + 2))
        cost = length * (int(n_dep[s]) - 1)
        if excess - cost < 300 or any((s, t) in used for t in range(t0, t0 + length)):
            continue
        used.update((s, t) for t in range(t0, t0 + length))
        blocks.append((s, d, t0, t0 + length - 1))
        excess -= cost
    # finish exactly with single department-weeks (a small coin problem over store sizes)
    vals = sorted({int(n) - 1 for n in n_dep})
    best = {0: []}
    for total in range(1, excess + 1):
        for v in vals:
            if total - v in best and (total not in best or len(best[total - v]) + 1 < len(best[total])):
                best[total] = best[total - v] + [v]
    if excess not in best:
        raise ValueError("cannot hit the paper's N exactly")
    for v in best[excess]:
        while True:
            s = int(r.choice(np.flatnonzero(n_dep - 1 == v)))
            t = int(r.integers(1, N_WEEKS + 1))
            if (s, t) not in used:
                break
        used.add((s, t))
        blocks.append((s, int(r.choice(by_store[s])), t, t))
    return blocks


def weekly_sales(r: np.random.Generator, stores: pd.DataFrame, depts: pd.DataFrame, T: np.ndarray):
    """True department-week sales (rows of depts x 52 weeks; NaN = not in the extract)."""
    n_dep = depts.groupby("s").size().to_numpy()
    sw = r.normal(0, 0.05, (N_STORES, N_WEEKS))                     # store-week traffic shocks
    eps = r.normal(0, 0.10, (len(depts), N_WEEKS))                  # department-week noise
    mult = (week_index()[None, :] * dept_season().loc[depts.dept_no].to_numpy()
            * np.exp(sw[depts.s.to_numpy()] + eps - (0.05 ** 2 + 0.10 ** 2) / 2))
    sales = T[:, None] * mult
    row = {(int(s), int(d)): k for k, (s, d) in enumerate(zip(depts.s, depts.dept_no))}
    blocks = missing_weeks(r, depts, n_dep)
    for s, d, t0, t1 in blocks:
        k = row[(s, d)]
        sales[k, t0 - 1:t1] = np.nan
    for s, d, t0, t1 in blocks:   # the department often closes or reopens part-way through a week
        k = row[(s, d)]
        for t in (t0 - 1, t1 + 1):
            if 1 <= t <= N_WEEKS and not np.isnan(sales[k, t - 1]) and r.random() < 0.5:
                sales[k, t - 1] *= r.uniform(0.04, 0.6)
    return sales


def sales_extract(r, stores, depts, sales, store_no, dept_code) -> pd.DataFrame:
    k, t = np.nonzero(~np.isnan(sales))
    df = pd.DataFrame({"s": depts.s.to_numpy()[k], "week": WEEKS[t],
                       "dept_code": [dept_code[d] for d in depts.dept_no.to_numpy()[k]],
                       "sales_sek": sales[k, t]})
    # non-merchandise lines that sit in the same extract (not departments on the blueprints)
    tot = df.groupby(["s", "week"]).sales_sek.sum()
    extra = []
    for (code, _), (lo, hi) in zip(NON_DEPT_LINES, [(-0.006, -0.002), (0.001, 0.003), (0.004, 0.012)]):
        x = tot.reset_index()
        x["dept_code"] = code
        x["sales_sek"] = x.sales_sek * r.uniform(lo, hi, len(x))
        extra.append(x)
    df = pd.concat([df] + extra, ignore_index=True)
    df["delivery"] = 1
    # four store x 3-week blocks were re-delivered with corrected figures; the first delivery is wrong
    restore = r.choice(N_STORES, len(RESTATED), replace=False)
    fixes = []
    for (kk, w0) in RESTATED:
        m = (df.s == restore[kk]) & df.week.between(w0, w0 + 2)
        fixes.append(df[m].assign(delivery=2))
        wrong = m & (r.random(len(df)) < 0.25)
        df.loc[wrong, "sales_sek"] *= np.where(r.random(int(wrong.sum())) < 0.5,
                                               r.uniform(0.5, 0.9, int(wrong.sum())),
                                               r.uniform(1.1, 1.6, int(wrong.sum())))
    df["store_no"] = store_no[df.s.to_numpy()]
    df = df.sort_values(["store_no", "week", "dept_code"])
    fix = pd.concat(fixes)
    fix["store_no"] = store_no[fix.s.to_numpy()]
    out = pd.concat([df, fix.sort_values(["store_no", "week", "dept_code"])], ignore_index=True)
    return out[["store_no", "week", "dept_code", "sales_sek", "delivery"]]


# --------------------------------------------------------------------------- #
# 6. Category master and 4-week category sample
# --------------------------------------------------------------------------- #
def category_tables(r, depts, sales, store_no, dept_code):
    names, cat_dept = [], []
    for d in DEPT.index:
        lst = [x.strip() for x in CATEGORY_NAMES[d].split(";")]
        assert len(lst) == DEPT.loc[d, "n_categories"], d
        names += lst
        cat_dept += [d] * len(lst)
    cat_dept = np.array(cat_dept)
    codes = r.choice(np.arange(20000, 99999), len(names), replace=False)
    code_arr = np.array([f"C{c}" for c in codes], dtype=object)
    master = pd.DataFrame({"category_code": code_arr, "category_name": names,
                           "dept_code": [dept_code[d] for d in cat_dept]})
    base = np.exp(r.normal(0, 0.6, len(names)))
    rows = []
    for k, (s, d) in enumerate(zip(depts.s.to_numpy(), depts.dept_no.to_numpy())):
        idx = np.flatnonzero(cat_dept == d)
        sh_store = base[idx] * np.exp(r.normal(0, 0.15, len(idx)))
        for w in CATEGORY_WEEKS:
            v = sales[k, w - 1]
            if np.isnan(v):
                continue
            sh = sh_store * np.exp(r.normal(0, 0.08, len(idx)))
            sh = sh / sh.sum()
            gone = (sh < 0.03) & (r.random(len(idx)) < 0.04)   # no sales that week: no row at all
            if gone.all():
                gone[:] = False
            sh = np.where(gone, 0, sh)
            sh = sh / sh.sum()
            for c, x in zip(idx[~gone], sh[~gone]):
                rows.append((store_no[s], w, code_arr[c], v * x))
    sample = pd.DataFrame(rows, columns=["store_no", "week", "category_code", "sales_sek"])
    return master, sample.sort_values(["store_no", "week", "category_code"]).reset_index(drop=True)


# --------------------------------------------------------------------------- #
# 7. Blueprints, research-assistant coding and the authors' verification
# --------------------------------------------------------------------------- #
def blueprint_tables(r, stores, depts, store_no):
    denom = np.where(stores.larger == 1, r.choice([200, 250], N_STORES, p=[0.6, 0.4]),
                     r.choice([100, 200], N_STORES, p=[0.4, 0.6]))
    spelled = np.array([f"1:{d}" for d in denom], dtype=object)
    odd = r.random(N_STORES)
    spelled[odd < 0.12] = [f"1 : {d}" for d in denom[odd < 0.12]]
    spelled[(odd >= 0.12) & (odd < 0.2)] = [f"1/{d}" for d in denom[(odd >= 0.12) & (odd < 0.2)]]
    mm = 1000.0 / denom                                   # plan millimetres per metre
    coder = np.repeat([f"RA{i}" for i in range(1, N_RA + 1)], N_STORES // N_RA)
    r.shuffle(coder)
    bp = pd.DataFrame({
        "store_no": store_no, "blueprint_ref": [f"BP-{n}-r{int(v)}" for n, v in zip(store_no, r.integers(1, 4, N_STORES))],
        "drawing_scale": spelled, "plan_width_mm": stores.W * mm, "plan_depth_mm": stores.H * mm,
        "entrance_x_mm": stores.ex * mm + r.normal(0, 0.3, N_STORES),
        "entrance_y_mm": stores.ey * mm + r.normal(0, 0.3, N_STORES),
        "exit_x_mm": stores.exit_x * mm, "exit_y_mm": stores.ey * mm, "coded_by": coder})
    # department rows coded by the research assistants
    m = mm[depts.s.to_numpy()]
    tx, ty = depts.x.to_numpy() * m, depts.y.to_numpy() * m
    n = len(depts)
    rx, ry = tx + r.normal(0, 0.8, n), ty + r.normal(0, 0.8, n)
    err = r.random(n)
    swap = err < 0.012
    rx[swap], ry[swap] = ry[swap].copy(), rx[swap].copy()
    slip = (err >= 0.012) & (err < 0.025)
    rx[slip] += np.where(r.random(int(slip.sum())) < 0.5, 100.0, -100.0)
    rx[slip] = np.abs(rx[slip])
    lay = depts.layout.to_numpy()
    raw = [LAYOUT_SPELLINGS[l][0] if r.random() < 0.7 else str(r.choice(LAYOUT_SPELLINGS[l])) for l in lay]
    ncat = DEPT.n_categories.loc[depts.dept_no].to_numpy().astype(float)
    ncat[r.random(n) < 0.08] = np.nan                     # not legible on the plan
    larger = stores.larger.to_numpy()[depts.s.to_numpy()]
    area = DEPT.area_l.loc[depts.dept_no].to_numpy() * np.where(larger == 1, 1.0, 0.62)
    area = area * np.exp(r.normal(0, 0.2, n) - 0.02)
    for d, target in AREA_LARGER.items():                 # p. 14: mean areas in larger stores
        sel = (depts.dept_no.to_numpy() == d) & (larger == 1)
        area[sel] = np.round(area[sel] * target / area[sel].mean(), 2)
        area[np.flatnonzero(sel)[0]] += round(target * sel.sum() - area[sel].sum(), 2)
    bd = pd.DataFrame({"store_no": store_no[depts.s.to_numpy()], "dept_no": depts.dept_no.to_numpy(),
                       "mid_x_mm": rx, "mid_y_mm": ry, "layout_raw": raw,
                       "n_categories_plan": pd.array([None if np.isnan(v) else int(v) for v in ncat], dtype="Int64"),
                       "area_sqm_plan": np.round(area, 2)})
    # both authors re-measured every department; 'corrected' where the RA value is off by > 5 mm
    checks = []
    for who in ("Author A", "Author B"):
        vx, vy = tx + r.normal(0, 0.5, n), ty + r.normal(0, 0.5, n)
        off = np.hypot(vx - rx, vy - ry) > 5
        checks.append(pd.DataFrame({"store_no": bd.store_no, "dept_no": bd.dept_no, "verifier": who,
                                    "mid_x_mm": vx, "mid_y_mm": vy,
                                    "status": np.where(off, "corrected", "confirmed")}))
    checks = pd.concat(checks, ignore_index=True).sort_values(["store_no", "dept_no", "verifier"])
    return bp, bd.sort_values(["store_no", "dept_no"]), checks


# --------------------------------------------------------------------------- #
# 8. Study 2: store map and online experiment
# --------------------------------------------------------------------------- #
S2 = dict(sd_u_person=1.0, sd_u_slope=0.62, sd_u=2.4, sd_b_person=0.75, sd_b_lin=0.55,
          sd_b_quad=0.45, sd_b=1.75,
          coupling=np.array([-0.15, -0.15, -0.15, 0.15, -0.15]))   # assumed; pairs ordered by distance


def store_map(r: np.random.Generator) -> pd.DataFrame:
    """33 numbered departments on an 11 x 3 grid of blocks (pixels). Map numbers are not Study 1 numbers."""
    fixed = {5: (1, 0), 6: (2, 0), 3: (1, 1), 15: (4, 1), 24: (8, 1), 33: (10, 2)}
    label = {5: DEPT.loc[23, "name"], 3: DEPT.loc[11, "name"], 6: DEPT.loc[5, "name"],
             15: DEPT.loc[25, "name"], 24: DEPT.loc[15, "name"], 33: DEPT.loc[26, "name"]}
    others = [n for d, n in DEPT.name.items() if d not in (23, 11, 5, 25, 15, 26)]
    others += ["Promotions", "Seasonal products", "Bottle return", "Customer service", "Checkouts"]
    free_slots = [(c, w) for w in range(3) for c in range(11) if (c, w) not in fixed.values()]
    free_nums = [k for k in range(1, 34) if k not in fixed]
    others = list(r.permutation(others))
    rows = []
    for k in range(1, 34):
        if k in fixed:
            c, w = fixed[k]
            lab = label[k]
        else:
            c, w = free_slots[free_nums.index(k)]
            lab = others[free_nums.index(k)]
        rows.append((k, lab, 60 + 70 * c, 80 + 150 * w))
    m = pd.DataFrame(rows, columns=["map_dept_no", "label", "centre_x_px", "centre_y_px"])
    return pd.concat([m, pd.DataFrame([(0, "Entrance", 30, 540)], columns=m.columns)], ignore_index=True)


def _round_to_mean(r, x: np.ndarray, target: float, lo: int, hi: int, protect=()) -> np.ndarray:
    """Nudge integer answers by +-1 until the sample mean equals target to two decimals."""
    goal = int(round(target * len(x)))
    free = np.ones(len(x), bool)
    free[list(protect)] = False
    while x.sum() != goal:
        step = 1 if x.sum() < goal else -1
        ok = np.flatnonzero((x + step >= lo) & (x + step <= hi) & free)
        x[r.choice(ok)] += step
    return x


def experiment(r: np.random.Generator) -> pd.DataFrame:
    order = [6, 3, 15, 24, 33]                                   # by distance from Department 5
    lin, quad = np.array([-2, -1, 0, 1, 2.0]), np.array([2, -1, -2, -1, 2.0])
    n = S2_N_RECRUITED
    p = S2
    u_res = (r.normal(0, p["sd_u_person"], n)[:, None] + r.normal(0, p["sd_u_slope"], n)[:, None] * lin
             + r.normal(0, p["sd_u"], (n, 5)))
    e_u = u_res - u_res.mean(axis=1, keepdims=True)
    b_res = (r.normal(0, p["sd_b_person"], n)[:, None] + r.normal(0, p["sd_b_lin"], n)[:, None] * lin
             + r.normal(0, p["sd_b_quad"], n)[:, None] * quad + p["coupling"][None, :] * e_u
             + r.normal(0, p["sd_b"], (n, 5)))
    tu = np.array([S2_MEAN_UNREL[k] for k in order])
    tb = np.array([S2_MEAN_BUY[k] for k in order])
    mu, mb = tu.copy(), tb.copy()
    keep = np.arange(n) < n - 1                                   # the last recruit fails the check
    for _ in range(60):
        U = np.clip(np.rint(mu + u_res), 1, 9)
        B = np.clip(np.rint(mb + b_res), 1, 7)
        mu += tu - U[keep].mean(axis=0)
        mb += tb - B[keep].mean(axis=0)
    U, B = U.astype(int), B.astype(int)
    for j in range(5):
        U[keep, j] = _round_to_mean(r, U[keep, j], tu[j], 1, 9)
        B[keep, j] = _round_to_mean(r, B[keep, j], tb[j], 1, 7)
    perm = r.permutation(n)                                       # export order is not the recruit order
    U, B, keep = U[perm], B[perm], keep[perm]
    ok = int(keep.sum())
    gender = np.array(["Woman"] * 97 + ["Man"] * 100 + ["Prefer not to say"] * 2, dtype=object)
    r.shuffle(gender)
    age = np.clip(np.rint(r.normal(43, 14, ok)), 18, 79).astype(int)
    age[:2] = [18, 79]
    age = _round_to_mean(r, age, 43.02, 18, 79, protect=(0, 1))
    spend = np.clip(np.rint(ms.lognormal_mean_sd(107, 55, ok, r)), 15, 400).astype(int)
    spend = _round_to_mean(r, spend, 107.0, 15, 400)
    adults = r.choice([1, 2, 3, 4], ok, p=[0.30, 0.55, 0.10, 0.05])
    kids = r.choice([0, 1, 2, 3], ok, p=[0.62, 0.17, 0.15, 0.06])
    trips = np.clip(r.poisson(5.2, ok), 1, 25)
    demo = pd.DataFrame({"gender": gender, "age": age, "hh_adults": adults, "hh_children": kids,
                         "shop_trips_month": trips, "grocery_spend_week_gbp": spend})
    demo = demo.iloc[r.permutation(ok)].reset_index(drop=True)
    bad = pd.DataFrame({"gender": [r.choice(["Woman", "Man"])], "age": [int(r.integers(20, 70))],
                        "hh_adults": [2], "hh_children": [1], "shop_trips_month": [6],
                        "grocery_spend_week_gbp": [90]})
    demo_all = pd.DataFrame(index=range(n), columns=demo.columns)
    demo_all.loc[np.flatnonzero(keep)] = demo.to_numpy()
    demo_all.loc[np.flatnonzero(~keep)] = bad.to_numpy()
    alnum = np.array(list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"))
    hexd = np.array(list("0123456789abcdef"))
    out = pd.DataFrame({
        "response_id": ["R_" + "".join(r.choice(alnum, 15)) for _ in range(n)],
        "participant_id": ["".join(r.choice(hexd, 24)) for _ in range(n)],
        "duration_sec": np.rint(ms.lognormal_mean_sd(430, 180, n, r)).astype(int),
        "attention_check": np.where(keep, "Strongly disagree", "Somewhat agree"),
    })
    for k in S2_PAIRS:                                            # columns in the order of the text
        j = order.index(k)
        out[f"buy_5_{k}"] = B[:, j]
        out[f"subunrel_5_{k}"] = U[:, j]
    for c in demo.columns:
        out[c] = demo_all[c].astype(object if c == "gender" else int).to_numpy()
    return out


# --------------------------------------------------------------------------- #
# 9. Assemble all files
# --------------------------------------------------------------------------- #
def build() -> dict[str, pd.DataFrame]:
    stores, depts, pairs, comp = latent_world(SEED)
    T = np.array([SHARES[d] for d in depts.dept_no]) * comp      # mean weekly sales, SEK
    r_id, r_wk, r_ex, r_cat, r_bp, r_s2 = (np.random.default_rng([SEED, k]) for k in range(3, 9))
    store_no, dept_code = identifiers(r_id)
    sales = weekly_sales(r_wk, stores, depts, T)
    dept_week = sales_extract(r_ex, stores, depts, sales, store_no, dept_code)
    cat_master, cat_sample = category_tables(r_cat, depts, sales, store_no, dept_code)
    bp, bd, checks = blueprint_tables(r_bp, stores, depts, store_no)
    dept_master = pd.DataFrame({"dept_code": [dept_code[d] for d in DEPT.index], "dept_no": DEPT.index,
                                "dept_name": DEPT.name.to_numpy(), "line_type": "department"})
    dept_master = pd.concat([dept_master, pd.DataFrame({
        "dept_code": [c for c, _ in NON_DEPT_LINES], "dept_no": [np.nan] * len(NON_DEPT_LINES),
        "dept_name": [nm for _, nm in NON_DEPT_LINES], "line_type": "non-merchandise"})], ignore_index=True)
    dept_master["dept_no"] = dept_master.dept_no.astype("Int64")
    store_tab = pd.DataFrame({
        "store_no": store_no,
        "store_format": np.where(stores.larger == 1, "Larger supermarket", "Smaller supermarket"),
        "sku_count": stores.skus.to_numpy(),
        "selling_area_sqm": np.rint(stores.W * stores.H * 0.82).astype(int)})
    return {
        "s1_dept_week_sales.csv": dept_week,
        "s1_category_week_sales_sample.csv": cat_sample,
        "s1_department_master.csv": dept_master.sort_values("dept_code").reset_index(drop=True),
        "s1_category_master.csv": cat_master.sort_values(["dept_code", "category_code"]).reset_index(drop=True),
        "s1_stores.csv": store_tab,
        "s1_blueprints.csv": bp,
        "s1_blueprint_departments.csv": bd,
        "s1_blueprint_checks.csv": checks,
        "s2_store_map.csv": store_map(r_s2),
        "s2_responses.csv": experiment(r_s2),
    }


PAIR_TEXT = {3: "seasoning", 6: "gluten free", 15: "cheese and platter", 24: "household chemicals",
             33: "babies and children"}
S2_COLUMNS = {}
for _k in S2_PAIRS:
    S2_COLUMNS[f"buy_5_{_k}"] = (f"Likelihood of buying products from both Department 5 and Department {_k} "
                                 f"({PAIR_TEXT[_k]}) on the map", "1 = extremely unlikely ... 7 = extremely likely")
    S2_COLUMNS[f"subunrel_5_{_k}"] = (f"Products in Departments 5 and {_k} are best described as substitutes "
                                      "or unrelated", "1 = substitutes ... 9 = unrelated")

CODEBOOK = {
    "s1_dept_week_sales.csv": {
        "description": "One row per store, week and line of the retailer's weekly department sales extract. "
                       "A few store-weeks were re-delivered with corrected figures and appear twice.",
        "mimics": "Retailer's weekly sales extract at department level (Study 1, p. 8)",
        "unit": "store x week x department line x delivery",
        "key": ["store_no", "week", "dept_code", "delivery"],
        "columns": {
            "store_no": "Retailer's store number (synthetic); links all Study 1 files",
            "week": ("Week of the 52-week window (relative; the paper does not report the calendar period)", "1-52"),
            "dept_code": "Retailer's internal line code; merge with s1_department_master.csv (D900-D920 are "
                         "non-merchandise lines)",
            "sales_sek": ("Weekly sales of the line (negative for deposit refunds)", "SEK"),
            "delivery": ("Extract delivery: 1 = original, 2 = corrected re-delivery that supersedes 1", "1, 2"),
        },
    },
    "s1_category_week_sales_sample.csv": {
        "description": "One row per store, week and category with sales that week, for a 4-week sample "
                       "(weeks 10-13) of the category-level extract. Categories without sales have no row.",
        "mimics": "Retailer's weekly sales extract at category level (p. 8); 4 of the 52 weeks are shipped",
        "unit": "store x week x category",
        "key": ["store_no", "week", "category_code"],
        "columns": {
            "store_no": "Retailer's store number (synthetic)",
            "week": ("Week of the observation window", "10-13"),
            "category_code": "Retailer's category code; merge with s1_category_master.csv",
            "sales_sek": ("Weekly category sales", "SEK"),
        },
    },
    "s1_department_master.csv": {
        "description": "One row per line code in the sales extract: 28 departments plus 3 non-merchandise lines.",
        "mimics": "Retailer's department list (the study's list is in the paper's Web Appendix A)",
        "unit": "department line",
        "key": ["dept_code"],
        "columns": {
            "dept_code": "Retailer's internal line code",
            "dept_no": ("Study department number used on the blueprint coding sheets; empty for "
                        "non-merchandise lines. Only 17, 20 and 21 follow the paper (p. 14)", "1-28"),
            "dept_name": "Department name (Figure 5 labels) or non-merchandise line name",
            "line_type": ("Kind of line", "department / non-merchandise"),
        },
    },
    "s1_category_master.csv": {
        "description": "One row per product category and the department it belongs to.",
        "mimics": "Retailer's category hierarchy",
        "unit": "category",
        "key": ["category_code"],
        "columns": {
            "category_code": "Retailer's category code",
            "category_name": "Category name",
            "dept_code": "Department line code the category rolls up to",
        },
    },
    "s1_stores.csv": {
        "description": "One row per store with the retailer's format classification.",
        "mimics": "Retailer's store list (Table 2 definitions of larger and smaller supermarkets)",
        "unit": "store",
        "key": ["store_no"],
        "columns": {
            "store_no": "Retailer's store number (synthetic)",
            "store_format": ("Store format", "Larger supermarket / Smaller supermarket"),
            "sku_count": ("Number of SKUs carried", "SKUs"),
            "selling_area_sqm": ("Selling area", "square metres"),
        },
    },
    "s1_blueprints.csv": {
        "description": "One row per store blueprint as coded by a research assistant: drawing scale, outline, "
                       "entrance and exit (origin = lower-left corner of the store outline on the drawing).",
        "mimics": "Store blueprints (p. 8): store-level coding sheet",
        "unit": "store",
        "key": ["store_no"],
        "columns": {
            "store_no": "Retailer's store number (synthetic)",
            "blueprint_ref": "Blueprint file reference (store number and revision)",
            "drawing_scale": ("Scale printed on the drawing; spelling varies", "e.g. 1:200 means 1 mm = 200 mm"),
            "plan_width_mm": ("Width of the store outline on the drawing", "mm on plan"),
            "plan_depth_mm": ("Depth of the store outline on the drawing", "mm on plan"),
            "entrance_x_mm": ("Entrance midpoint, horizontal coordinate", "mm on plan"),
            "entrance_y_mm": ("Entrance midpoint, vertical coordinate", "mm on plan"),
            "exit_x_mm": ("Exit midpoint, horizontal coordinate", "mm on plan"),
            "exit_y_mm": ("Exit midpoint, vertical coordinate", "mm on plan"),
            "coded_by": ("Research assistant who coded the blueprint", "RA1-RA8"),
        },
    },
    "s1_blueprint_departments.csv": {
        "description": "One row per store and department as coded by the research assistant from the blueprint.",
        "mimics": "Store blueprints (p. 8): department-level coding sheet",
        "unit": "store x department",
        "key": ["store_no", "dept_no"],
        "columns": {
            "store_no": "Retailer's store number (synthetic)",
            "dept_no": ("Study department number (see s1_department_master.csv)", "1-28"),
            "mid_x_mm": ("Department midpoint, horizontal coordinate", "mm on plan"),
            "mid_y_mm": ("Department midpoint, vertical coordinate", "mm on plan"),
            "layout_raw": ("Layout of the department as typed by the coder; spellings vary",
                           "racetrack / grid / free flow"),
            "n_categories_plan": ("Number of categories printed on the plan (missing when not legible)", "count"),
            "area_sqm_plan": ("Department floor area from the plan", "square metres"),
        },
    },
    "s1_blueprint_checks.csv": {
        "description": "One row per store, department and verifying author: the author's own measurement of the "
                       "department midpoint and whether it confirms or corrects the research assistant's value.",
        "mimics": "Verification of the blueprint coding by two authors (p. 8)",
        "unit": "store x department x verifier",
        "key": ["store_no", "dept_no", "verifier"],
        "columns": {
            "store_no": "Retailer's store number (synthetic)",
            "dept_no": ("Study department number", "1-28"),
            "verifier": ("Who re-measured", "Author A (first check) / Author B (second check)"),
            "mid_x_mm": ("Verifier's midpoint, horizontal coordinate", "mm on plan"),
            "mid_y_mm": ("Verifier's midpoint, vertical coordinate", "mm on plan"),
            "status": ("Outcome of the check", "confirmed / corrected (RA value more than 5 mm off)"),
        },
    },
    "s2_store_map.csv": {
        "description": "One row per numbered department block on the store map shown to participants, plus the "
                       "entrance. Map numbers are not the Study 1 department numbers.",
        "mimics": "Study 2 stimulus map (Figure 7; layout and labels other than the six used pairs assumed)",
        "unit": "map department",
        "key": ["map_dept_no"],
        "columns": {
            "map_dept_no": ("Department number on the map (0 = entrance)", "0-33"),
            "label": "Department label shown on the map",
            "centre_x_px": ("Centre of the block, horizontal", "pixels"),
            "centre_y_px": ("Centre of the block, vertical (0 = top of image)", "pixels"),
        },
    },
    "s2_responses.csv": {
        "description": "One row per recruited participant in the online experiment (survey-platform export). "
                       "Each participant rated five department pairs, all involving Department 5.",
        "mimics": "Online panel experiment export (Study 2, pp. 15-17)",
        "unit": "participant",
        "key": ["response_id"],
        "columns": {
            "response_id": "Survey response id (synthetic)",
            "participant_id": "Panel participant id (synthetic, 24 hex characters)",
            "duration_sec": ("Time to complete the survey", "seconds"),
            "attention_check": ("Answer to the instructed-response item (instruction: tick strongly disagree)",
                                "Likert labels"),
            **S2_COLUMNS,
            "gender": ("Gender", "Woman / Man / Prefer not to say"),
            "age": ("Age", "years"),
            "hh_adults": ("Adults in the household", "count"),
            "hh_children": ("Children in the household", "count"),
            "shop_trips_month": ("Grocery shopping trips in a typical month", "count"),
            "grocery_spend_week_gbp": ("Average weekly grocery spending", "GBP"),
        },
    },
}


def main() -> None:
    for name, df in build().items():
        ms.save_csv(df, DATA_DIR, name, decimals=2)
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
