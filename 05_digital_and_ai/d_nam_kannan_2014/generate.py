"""
Synthetic raw data for:
    Nam, H. & Kannan, P. K. (2014), "The Informational Value of Social Tagging Networks,"
    Journal of Marketing, 78(4), 21-40.

What the methodology section describes (paraphrased; printed page numbers):
    - Bookmarks and user-generated tags from the social bookmarking site Delicious for
      44 monobrand firms in 14 NAICS markets, January 2006 - May 2010 (pp. 22, 29-30)
                                                              -> data/site_posts.csv
    - Site-wide monthly volumes per tag ("historical monthly trends" for key tags and
      brand names), needed for the cosine measure (eq. 1b) and for socially popular
      tags (pp. 30-31)                                         -> data/site_tag_trends_monthly.csv
    - Three raters classify tags as positive / negative / neutral (p. 31)
                                                              -> data/tag_valence_ratings.csv
    - Manual check of 100 bookmarks per brand; brands with >5% unrelated bookmarks are
      dropped (p. 30)                                          -> data/relevance_check_sample.csv
    - The authors' brand-to-firm matching (monobrand firms, p. 29) -> data/brand_firm_map.csv
    - Compustat header and quarterly fundamentals (Table 4, p. 30) -> data/firm_header.csv,
                                                                   data/compustat_fundq.csv
    - CRSP stock returns, matched to tagging data by calendar quarter (p. 30)
                                                              -> data/crsp_msf.csv, data/ccm_link.csv
    - Fama-French-Carhart factors from Kenneth French's library (eq. 4, p. 32)
                                                              -> data/ff_factors_monthly.csv
    - I/B/E/S analyst EPS forecasts and actuals (p. 32)       -> data/ibes_detail_eps.csv,
                                                                 data/ibes_actuals_eps.csv
    - Dow Jones Factiva article counts per month (p. 32)      -> data/factiva_monthly.csv
    - Google Blog Search post counts per month (p. 32)        -> data/blog_search_monthly.csv
    - Interbrand Best Global Brands 2006-2009 (p. 32)         -> data/brand_ranking.csv
    - Screen for serious M&A, 2006Q1-2010Q1 (p. 29)           -> data/sdc_ma_deals.csv

Scale (assumed): the synthetic site is about 1/25 the size of Delicious, so bookmark
counts are about 25 times smaller than in the paper (log volumes about ln 25 = 3.2
lower). Ratios such as positive tags per bookmark have the paper's scale; set-based
measures (Connectedness) and the sampling noise of every tag metric do not.

How the data are generated (all assumed): every brand has quarterly AR(1) states
(attention, link to trending topics, positive and negative evaluation, use of the
category's core associations, connectedness, media and blog coverage, sales and SG&A
shocks). Each bookmark gets tags type by type (generic, sector, category core, the
brand's own associations, tags borrowed from competitors, trending, positive, negative,
rare) at rates driven by these states. Quarterly abnormal returns load on the state
innovations with the signs of Table 7, col. 4 (p. 36); monthly returns add
Fama-French-Carhart exposures; prices, shares and book equity evolve alongside.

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

TITLE = "Nam & Kannan (2014), The Informational Value of Social Tagging Networks"
SEED = 20270504
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants (paper references in comments; everything else assumed)
# --------------------------------------------------------------------------- #
SCALE = 25                      # assumed: synthetic site ~1/25 of Delicious
MIN_MONTHLY_BOOKMARKS = 100 / SCALE   # p. 29: >100 average monthly bookmarks -> 4 here
TAG_MONTHS = ms.month_ends("2005-10-01", "2010-05-31")  # p. 30: Jan 2006-May 2010; Oct-Dec 2005 kept as a quirk (assumed)
FIN_MONTHS = ms.month_ends("2003-01-01", "2010-06-30")  # assumed: CRSP/factor window incl. a pre-period for eq. 4
NQ = 30                         # calendar quarters 2003Q1 (index 0) ... 2010Q2 (index 29)
QQ_TAG0 = 11                    # 2005Q4 = first quarter with tagging data
N_USERS = 20000                 # assumed size of the bookmarking user base in the crawl
TAGS_PER_POST = 2.8             # assumed: expected number of tags besides the brand tag (at base rates)
DUP_ROWS = 0.004                # assumed share of exact duplicate rows from the crawl

# 15 NAICS codes listed in footnote 6 (p. 30). "33411" is a 5-digit code, so the
# paper's 14 six-digit markets plus one firm with a truncated code (assumed).
# (code, final firms (assumed counts summing to 44), sector used for tag pools)
MARKETS = [
    ("311930", 2, "food"), ("33411", 1, "tech"), ("334112", 3, "tech"),
    ("334119", 3, "tech"), ("334220", 4, "tech"), ("339931", 1, "toys"),
    ("339932", 2, "toys"), ("452910", 3, "retail"), ("452990", 3, "retail"),
    ("453210", 2, "retail"), ("511210", 6, "tech"), ("515120", 2, "media"),
    ("515210", 2, "media"), ("519130", 7, "tech"), ("722211", 3, "food"),
]
SECTOR_OF = {c: s for c, _, s in MARKETS}
# Candidates that the paper's screens should remove (p. 29-30); reasons are not in the data.
FILTERED = [
    ("511210", "low_volume"), ("452990", "low_volume"), ("334220", "non_us"),
    ("519130", "otc"), ("722211", "ipo_2008"), ("515120", "private_2008"),
    ("339932", "major_ma"), ("311930", "ambiguous_name"), ("452910", "ambiguous_name"),
]
N_STRONG, N_INTERBRAND = 18, 15  # p. 32: 15 brands in the top 100 in 2006-2009; 18 strong brands

# Return-generating process: directions from Table 7, col. 4 (p. 36). Sizes are assumed and,
# for the tag states, 2-3x the paper's coefficients: metrics built from 1/25-scale tag
# counts measure the states with error, so the estimated coefficients come out near Table 7.
EFFECT = {"sale": 0.017, "trend": 0.040, "pos": 0.028, "neg": -0.045, "cat": 0.030,
          "conn": 0.010, "vol": -0.003, "media": -0.004, "blog": -0.006, "sga": -0.015}
EFFECT_CAT_ST, EFFECT_CONN_ST, EFFECT_EPS = 0.030, -0.045, 0.017   # H6 (+), H7 (-), UDEPS (+)
KAPPA_BM, KAPPA_MV, ETA_SD = 0.03, -0.05, 0.135   # value reversal (BkMk +), size (MktValue -), idiosyncratic noise

# "eng" = evaluative tagging in general: moves positive and negative tags together (no return
# effect), which gives the positive UDPositive-UDNegative correlation of Table 6 (p. 35).
LATENT = ["vol", "trend", "pos", "neg", "cat", "conn", "media", "blog", "sale", "sga", "eng"]
PHI = {"vol": .6, "trend": .5, "pos": .5, "neg": .5, "cat": .6, "conn": .6, "media": .5, "blog": .6, "eng": .5}
SIG = {"vol": .22, "trend": .60, "pos": .40, "neg": .75, "cat": .55, "conn": .60, "media": .30, "blog": .18,
       "eng": .35}
# Innovation correlations, shaped after Table 6 (p. 35) (signs only; assumed sizes)
CORR_PAIRS = {("vol", "blog"): .25, ("vol", "media"): .12, ("trend", "pos"): -.15,
              ("pos", "neg"): .25, ("pos", "conn"): -.20,
              ("neg", "conn"): -.08, ("cat", "pos"): .10,
              ("cat", "sale"): .08, ("sale", "sga"): .30}

# --------------------------------------------------------------------------- #
# 2. Tag vocabulary (generic English words; no real brand names)
# --------------------------------------------------------------------------- #
GENERIC = """news business article blog reference howto tutorial toread interesting tips resources
marketing advertising design research economy finance stocks investing company corporate branding
strategy management jobs career history culture humor funny lifestyle imported todo work misc review
reviews comparison products pricing service customerservice support commercial ads photos images
ideas trends statistics data infographic analysis report industry market competition press
pressrelease announcement launch events conference interview ceo leadership environment
sustainability ethics law legal patent regulation government politics usa california newyork money
social community hype""".split()
SECTOR_POOL = {
    "tech": "tech technology internet online web hardware computer gadgets geek tools free download networking development opensource electronics digital startup".split(),
    "retail": "shopping deals store sale coupons savings consumer bargain cheap household stores malls checkout prices".split(),
    "media": "video entertainment media celebrity movies music broadcasting episodes actors comedy drama ratings".split(),
    "food": "food drinks health nutrition diet snacks eating taste breakfast dinner sugar caffeine".split(),
    "toys": "kids family parenting children childhood educational crafts outdoor babies birthday".split(),
}
CORE_POOL = {  # primary category associations per NAICS market (assumed words)
    "311930": "soda beverage cola softdrinks bottling refreshment syrup fizzy",
    "33411": "laptop pc desktop notebook workstation monitor chips processor",
    "334112": "storage harddrive backup ssd flash nas datastorage disks",
    "334119": "printer printing ink peripherals keyboard mouse scanner webcam",
    "334220": "phone cellphone smartphone wireless handset mobile ringtones carrier",
    "339931": "dolls plush dollhouse stuffedanimals collectibles girls figurines teddy",
    "339932": "toys games boardgames puzzles play actionfigures videogames blocks",
    "452910": "supercenter bulk wholesale membership groceries warehouse everyday lowprices",
    "452990": "dollarstore discount variety bargains closeout generalstore budget dollar",
    "453210": "officesupplies stationery office paper supplies pens toner school",
    "519130": "search searchengine portal email maps webmail homepage directory",
    "511210": "software productivity antivirus security operatingsystem apps suite upgrade",
    "515120": "television network primetime broadcast tvshows series anchor affiliates",
    "515210": "cable channels documentary sports subscription hd ondemand premium",
    "722211": "fastfood burgers restaurant menu coffee drivethru fries lunch",
}
CORE_POOL = {k: v.split() for k, v in CORE_POOL.items()}
POS_TAGS = """cool awesome great best innovative creative excellent amazing useful favorite love fun
inspiring brilliant clever elegant beautiful smart impressive quality reliable recommended musthave
wow nice good helpful handy neat stylish classic iconic friendly rocks genius""".split()
NEG_TAGS = """fail bad broken sucks evil scam annoying crap worst overpriced buggy fraud hypocrisy dirty
dead ugly boring lame rant complaint ripoff spam poor disappointing problem shame greed angry recall
outage layoffs lawsuit monopoly controversy""".split()
# Words raters disagree on more often: (tag, most common rating, alternative rating)
AMBIGUOUS = {"recall": ("neg", "neu"), "outage": ("neg", "neu"), "layoffs": ("neg", "neu"),
             "lawsuit": ("neg", "neu"), "monopoly": ("neg", "neu"), "controversy": ("neg", "neu"),
             "privacy": ("neu", "neg"), "hype": ("neu", "neg"), "cheap": ("neu", "neg"),
             "lead": ("neu", "neg"), "inflation": ("neu", "neg"), "writersstrike": ("neg", "neu"),
             "green": ("neu", "pos"), "free": ("neu", "pos"), "organic": ("neu", "pos"),
             "frugal": ("neu", "pos"), "classic": ("pos", "neu"), "dead": ("neg", "neu")}
NEG_EVENTS = {"recession", "crisis", "bailout", "subprime", "foreclosure", "swineflu", "pandemic",
              "earthquake", "oilspill", "unemployment", "malware", "obesity", "salmonella", "toyrecall",
              "gasprices"}
# Trending topics: (tag, domain, bursts as (first month, months, multiplier), annual?)
TRENDS = [
    ("election", "general", [("2006-10", 2, 4), ("2008-09", 3, 12)], False),
    ("summergames", "general", [("2008-07", 2, 10)], False),
    ("wintergames", "general", [("2006-02", 1, 8), ("2010-02", 1, 8)], False),
    ("recession", "general", [("2008-09", 8, 8)], False),
    ("crisis", "general", [("2008-09", 6, 10)], False),
    ("bailout", "general", [("2008-09", 4, 12)], False),
    ("stimulus", "general", [("2009-01", 4, 10)], False),
    ("subprime", "general", [("2007-07", 6, 8)], False),
    ("foreclosure", "general", [("2008-03", 8, 5)], False),
    ("swineflu", "general", [("2009-04", 3, 15)], False),
    ("pandemic", "general", [("2009-04", 6, 6)], False),
    ("climate", "general", [("2006-05", 3, 4), ("2009-11", 2, 6)], False),
    ("green", "general", [("2007-01", 12, 3)], False),
    ("earthquake", "general", [("2010-01", 2, 10)], False),
    ("oilspill", "general", [("2010-05", 1, 15)], False),
    ("healthcare", "general", [("2009-07", 9, 5)], False),
    ("unemployment", "general", [("2009-01", 9, 5)], False),
    ("census", "general", [("2010-03", 3, 6)], False),
    ("gasprices", "general", [("2008-05", 3, 8)], False),
    ("inflation", "general", [("2008-03", 5, 4)], False),
    ("privacy", "tech", [("2010-04", 2, 6)], False),
    ("web2.0", "tech", [("2006-01", 18, 3)], False),
    ("mashup", "tech", [("2006-03", 10, 4)], False),
    ("widgets", "tech", [("2007-03", 9, 4)], False),
    ("socialnetworking", "tech", [("2007-06", 12, 4)], False),
    ("microblogging", "tech", [("2008-03", 10, 5)], False),
    ("socialmedia", "tech", [("2009-01", 16, 5)], False),
    ("cloud", "tech", [("2008-06", 24, 4)], False),
    ("cloudcomputing", "tech", [("2008-09", 20, 5)], False),
    ("netbook", "tech", [("2008-04", 14, 6)], False),
    ("smartphone", "tech", [("2009-06", 12, 4)], False),
    ("apps", "tech", [("2008-07", 20, 4)], False),
    ("tablet", "tech", [("2010-01", 5, 8)], False),
    ("ebook", "tech", [("2009-06", 12, 4)], False),
    ("ereader", "tech", [("2009-09", 9, 6)], False),
    ("html5", "tech", [("2010-01", 5, 6)], False),
    ("realtime", "tech", [("2009-05", 8, 5)], False),
    ("geolocation", "tech", [("2009-09", 9, 5)], False),
    ("augmentedreality", "tech", [("2009-07", 8, 6)], False),
    ("crowdsourcing", "tech", [("2008-06", 10, 4)], False),
    ("virtualization", "tech", [("2007-06", 12, 3)], False),
    ("3g", "tech", [("2008-06", 4, 6)], False),
    ("gps", "tech", [("2008-01", 12, 3)], False),
    ("voip", "tech", [("2006-03", 8, 3)], False),
    ("podcast", "tech", [("2006-01", 6, 3)], False),
    ("vlog", "tech", [("2006-06", 6, 3)], False),
    ("malware", "tech", [("2009-03", 4, 5)], False),
    ("blackfriday", "retail", [("11", 1, 20)], True),
    ("cybermonday", "retail", [("11", 2, 12)], True),
    ("christmas", "retail", [("11", 2, 10)], True),
    ("giftideas", "retail", [("11", 2, 8)], True),
    ("backtoschool", "retail", [("08", 2, 8)], True),
    ("valentines", "retail", [("02", 1, 8)], True),
    ("mothersday", "retail", [("05", 1, 6)], True),
    ("coupons", "retail", [("2008-10", 12, 3)], False),
    ("frugal", "retail", [("2008-10", 12, 4)], False),
    ("hdtv", "media", [("2006-01", 24, 2)], False),
    ("digitaltv", "media", [("2008-09", 10, 6)], False),
    ("streaming", "media", [("2008-06", 24, 3)], False),
    ("realitytv", "media", [("2006-06", 12, 3)], False),
    ("awards", "media", [("02", 1, 6)], True),
    ("finale", "media", [("05", 1, 5)], True),
    ("webisodes", "media", [("2007-06", 12, 3)], False),
    ("writersstrike", "media", [("2007-11", 4, 10)], False),
    ("organic", "food", [("2007-01", 18, 3)], False),
    ("obesity", "food", [("2006-09", 12, 3)], False),
    ("calories", "food", [("2008-07", 6, 4)], False),
    ("local", "food", [("2008-01", 12, 3)], False),
    ("salmonella", "food", [("2008-06", 2, 10)], False),
    ("summer", "food", [("06", 3, 3)], True),
    ("halloween", "food", [("10", 1, 8)], True),
    ("thanksgiving", "food", [("11", 1, 8)], True),
    ("toyrecall", "toys", [("2007-08", 4, 15)], False),
    ("lead", "toys", [("2007-08", 4, 8)], False),
    ("holidaygifts", "toys", [("11", 2, 8)], True),
]
COMMUNITY = """programming python javascript css html photography travel art science education
recipes cooking books philosophy math physics fitness diy gardening language writing poetry
religion psychology lifehacks webdesign typography fonts icons database sql api usability ux seo
analytics hosting illustration animation film comics football baseball basketball soccer running
cycling yoga pets dogs cats weather astronomy space biology chemistry medicine economics sociology
linguistics architecture interior furniture fashion beauty wedding teaching learning elearning
university college scholarships nonprofit charity volunteering activism energy solar wind transport
cars bikes aviation trains cities urbanism housing realestate mortgage personalfinance budgeting
saving retirement insurance taxes accounting entrepreneurship freelance hr recruiting sales crm
ecommerce payments banking maps2 inspiration quotes video2 audio podcasts radio journalism media2
opendata visualization statistics2 research2 algorithms security2 crypto2 hacking privacy2 law2
history2 genealogy travel2 food2 vegan vegetarian baking coffee2 tea wine beer cocktails
hiking2 climbing skiing surfing fishing2 hunting boats sailing2 photography2 cameras lenses video3
graphics 3dmodeling gamedev indie startups2 vc funding productivity2 gtd organization email2
calendar notes wiki2 documentation testing devops servers sysadmin shell terminal editors""".split()
COMMUNITY = [w for w in COMMUNITY if not w[-1].isdigit()]   # drop placeholder duplicates
PLACES = """ohio arkansas minnesota oregon denver atlanta austin portland phoenix dallas houston miami
nashville omaha detroit pittsburgh cleveland cincinnati charlotte raleigh richmond baltimore tampa
orlando sandiego sanjose sacramento saltlake boise tucson albuquerque memphis louisville milwaukee
madison kansascity stlouis indianapolis columbus buffalo rochester hartford providence newark
delaware vermont maine idaho montana wyoming nevada utah iowa kansas nebraska dakota alaska hawaii
alabama georgia carolina virginia kentucky tennessee missouri oklahoma louisiana mississippi florida
colorado arizona newmexico michigan wisconsin illinois indiana texas seattle boston chicago
philadelphia minneapolis spokane fresno reno anchorage honolulu savannah charleston knoxville
lexington dayton toledo akron syracuse albany burlington""".split()
NAMES = """anna ben carl diana eric fiona greg helen ivan julia kevin laura mike nina oscar paula quinn
rita sam tina victor wendy adam beth chris dave emma frank grace henry irene jack kate leo mary nick
olga peter rose steve tom una vera will zoe""".split()
DESCRIPTORS = """flagship heritage mascot jingle slogan campus keynote loyaltyclub rewards giftcard catalog
outlet headquarters founder spinoff anniversary sponsorship foundation arena parade festival tour
museum factory labs academy redlogo bluelogo greenlogo yellowlogo orangelogo tagline spokesperson
flagshipstore popupstore limitededition collector vintage retro superstore megastore dealer franchise
kiosk vending mailorder clubcard loyalty jingles billboard roadshow showroom pilotstore bluebox redbox
greenbox gold silver platinum sunrise sunset harbor summit canyon prairie lakeside riverside meadow
orchid falcon eagle tiger panda dolphin comet rocket anchor compass lantern beacon pioneer frontier
voyager atlas aurora horizon zenith keystone cornerstone hometown mainstreet uptown""".split()
SUFFIXES = "pro lite max mini plus one go home studio express select prime".split()
N_SUB, N_PLACE, N_NAME, N_DESC = 4, 3, 2, 9   # assumed size of each brand's own (distinctive) associations
N_TOP_UNIQ = 3                                 # assumed: own associations that are always active (and borrowable)
UNRELATED = """gardening garden plants fruit orchard hiking camping outdoors nature birds wildlife
mythology astronomy sailing fishing horses painting""".split()

TYPES = ["generic", "sector", "core", "unique", "borrow", "trend", "pos", "neg", "rare"]
BASE_W = np.array([.20, .12, .20, .20, .04, .11, .070, .019, .04])   # assumed tags per bookmark by type (x TAGS_PER_POST)
ZIPF_GENERIC, ZIPF_SECTOR = 1.4, 1.2   # assumed: a few generic/sector words dominate (shared by most brands)
CONN_SLOPE = 2.2                       # assumed: how strongly the 'conn' state shrinks the set of own associations


def zipf_w(n: int, s: float = 1.0) -> np.ndarray:
    w = 1.0 / np.arange(1, n + 1) ** s
    return w / w.sum()


def month_key(dt: pd.DatetimeIndex) -> np.ndarray:
    return np.asarray(dt.year * 12 + dt.month - 1)


def qq_of(year, month):
    """Calendar-quarter index with 2003Q1 = 0."""
    return (np.asarray(year) - 2003) * 4 + (np.asarray(month) - 1) // 3


# --------------------------------------------------------------------------- #
# 3. Firms / brands
# --------------------------------------------------------------------------- #
def make_brands(r: np.random.Generator) -> pd.DataFrame:
    rows = [(c, s, "final") for c, n, s in MARKETS for _ in range(n)]
    rows += [(c, SECTOR_OF[c], why) for c, why in FILTERED]
    br = pd.DataFrame(rows, columns=["naics", "sector", "status"])
    nb = len(br)
    br["brand_no"] = r.permutation(np.arange(1, nb + 1))
    br["brand_tag"] = ["brand_%03d" % k for k in br["brand_no"]]
    br["brand_label"] = ["Brand %03d" % k for k in br["brand_no"]]
    br["gvkey"] = r.permutation(ms.gvkeys(nb))
    br["conm"] = ["Firm %04d" % k for k in r.choice(np.arange(100, 9999), nb, replace=False)]
    final = (br["status"] == "final").to_numpy()

    # Brand equity -> strong/weak (p. 32): 15 Interbrand brands + 3 others = 18 strong
    equity = r.normal(size=nb)
    fin_idx = np.flatnonzero(final)
    order = fin_idx[np.argsort(-equity[fin_idx])]
    interbrand = np.zeros(nb, bool); interbrand[order[:N_INTERBRAND]] = True
    strong = np.zeros(nb, bool); strong[order[:N_STRONG]] = True
    br["interbrand_all_years"] = interbrand
    br["strong"] = strong
    br["st"] = np.where(strong, 1, -1)

    # Above-median blog / media volume (median split among the 44, p. 32). Built so
    # that "at least two of three criteria" gives exactly 18 strong brands.
    blog_hi = np.zeros(nb, bool); media_hi = np.zeros(nb, bool)
    ib = order[:N_INTERBRAND]; other_strong = order[N_INTERBRAND:N_STRONG]; weak = order[N_STRONG:]
    ib = r.permutation(ib); weak = r.permutation(weak)
    blog_hi[ib[:13]] = True; media_hi[ib[:10]] = True; media_hi[ib[13:]] = True
    blog_hi[other_strong] = True; media_hi[other_strong] = True
    blog_hi[weak[:6]] = True; media_hi[weak[6:13]] = True
    br["blog_hi"], br["media_hi"] = blog_hi, media_hi
    br["partial_ranking"] = False
    br.loc[weak[[13, 14]], "partial_ranking"] = True   # in the ranking only some years, no other criterion
    br.loc[weak[0], "partial_ranking"] = True          # partial ranking + high blogs -> "any year" reading gives 19

    def trunc(mean, sd, lo, hi, n):
        out = r.normal(mean, sd, n)
        bad = (out < lo) | (out > hi)
        while bad.any():
            out[bad] = r.normal(mean, sd, bad.sum())
            bad = (out < lo) | (out > hi)
        return out

    mu_blog = np.where(blog_hi, trunc(12.4, 1.3, 11.35, 15.5, nb), trunc(9.9, 1.3, 7.0, 10.85, nb))
    mu_media = np.where(media_hi, trunc(4.9, 0.8, 4.3, 7.2, nb), trunc(3.35, 0.8, 1.4, 3.9, nb))
    br["mu_blog"] = mu_blog                        # log quarterly blog posts (Table 5: 11.11, sd 1.93)
    br["mu_media"] = mu_media                      # log quarterly articles (Table 5: 4.13, sd 1.28)
    # Bookmark volume: log quarterly bookmarks. Paper (Table 5): mean 7.26, sd 1.78; here
    # shifted by -ln(25) and with a smaller spread to keep files small (assumed).
    mu_vol = np.where(final, np.clip(3.85 + 0.40 * equity + r.normal(0, 0.62, nb), 2.95, 5.7),
                      r.normal(3.5, 0.3, nb))
    low = (br["status"] == "low_volume").to_numpy()
    mu_vol[low] = np.log(2.4 * 3) + r.normal(0, 0.08, low.sum())   # ~2.4 bookmarks a month
    br["mu_vol"] = mu_vol
    br["slope"] = r.normal(0, 0.08, nb)            # brand-specific trend in tagging per year
    br["log_mv"] = 9.94 + 0.45 * equity + r.normal(0, 1.0, nb)     # Table 5: 9.94 (1.26)
    br["log_sale"] = (8.30 + 0.70 * (br["log_mv"] - 9.94) + r.normal(0, 0.85, nb)   # Table 5: 8.04 (1.28)
                      + np.where(br["sector"].isin(["retail", "food"]), 0.60, -0.15))
    br["log_bm"] = -0.80 + r.normal(0, 0.50, nb)   # Table 5: -0.50 (0.75) after price drift (assumed offset)
    br["core_f"] = np.exp(r.normal(0, 0.45, nb))
    br["uniq_f"] = np.exp(r.normal(0, 0.25, nb))
    br["trend_f"] = np.exp(r.normal(0, 0.25, nb))
    br["pos_f"] = np.exp(r.normal(0, 0.22, nb))
    br["neg_f"] = np.exp(r.normal(-0.20, 0.50, nb))   # Table 5: Negative 0.104 (0.100), long right tail
    fyr = np.full(nb, 12)
    fyr[br["naics"].isin(["452910", "452990", "453210"]).to_numpy()] = 1   # retailers: FY ends January
    sw = np.flatnonzero((br["naics"] == "511210").to_numpy() & final)[:2]; fyr[sw] = 6
    pe = np.flatnonzero((br["naics"] == "334119").to_numpy() & final)[:1]; fyr[pe] = 9
    br["fyr"] = fyr
    return br


def competitor_sets(br: pd.DataFrame) -> list[np.ndarray]:
    """p. 31: competitors share the NAICS code; else first four, else first two digits (among the 44)."""
    final = np.flatnonzero((br["status"] == "final").to_numpy())
    codes = br["naics"].to_numpy()
    out = []
    for i in range(len(br)):
        comp = np.array([], int)
        for k in (6, 4, 2):
            comp = np.array([j for j in final if j != i and len(codes[j]) >= k and len(codes[i]) >= k
                             and codes[j][:k] == codes[i][:k] and (k < 6 or codes[j] == codes[i])], int)
            if len(comp):
                break
        out.append(comp)
    return out


# --------------------------------------------------------------------------- #
# 4. Latent quarterly states, shocks and abnormal returns
# --------------------------------------------------------------------------- #
def simulate_latent(r: np.random.Generator, br: pd.DataFrame, ff: pd.DataFrame) -> dict:
    """Quarterly latent states and shocks, monthly returns, prices, shares and book equity."""
    nb = len(br)
    K = len(LATENT)
    R = np.eye(K)
    for (a, b), v in CORR_PAIRS.items():
        i, j = LATENT.index(a), LATENT.index(b)
        R[i, j] = R[j, i] = v
    e = np.stack([ms.corr_normal(nb, R, r) for _ in range(NQ)])        # (NQ, nb, K)
    x = np.zeros((NQ, nb, K))
    t5 = r.standard_t(5, size=(NQ, nb)) / np.sqrt(5.0 / 3.0)
    s_z = 0.15 * e[:, :, LATENT.index("sale")] + np.sqrt(1 - 0.15**2) * t5
    surprise = np.clip(0.042 + 0.16 * s_z, -1.10, 1.60)               # Table 5: EPS surprise .042 (.161)
    st = br["st"].to_numpy(float)
    alpha = r.normal(-0.02, 0.010, nb)
    # factor exposures, prices, shares, book equity
    F = ff[["mktrf", "smb", "hml", "mom"]].to_numpy() / 100.0
    rf = ff["rf"].to_numpy() / 100.0
    load = np.column_stack([r.normal(1.0, 0.25, nb), r.normal(-0.1, 0.3, nb),
                            r.normal(0.0, 0.35, nb), r.normal(-0.05, 0.2, nb)])
    nmo = len(rf)
    p0 = r.uniform(15, 70, nb)
    log_mv0 = br["log_mv"].to_numpy() + 0.40                          # assumed offset to hit Table 5 MktValue
    shares = np.exp(log_mv0)[:, None] / p0[:, None] * np.exp(-np.outer(r.uniform(0, 0.004, nb), np.arange(nmo)))
    log_bm = br["log_bm"].to_numpy()
    book = np.zeros((NQ, nb))
    lb = log_bm + log_mv0 + np.cumsum(r.normal(0, 0.10, (NQ, nb)), axis=0) + 0.012 * (np.arange(NQ)[:, None] - 16)
    book[:] = np.exp(lb)
    ret = np.zeros((nb, nmo)); price = np.zeros((nb, nmo))
    L = np.log(p0)
    tar = np.zeros((NQ, nb))
    ztar_prev = np.zeros(nb)
    for q in range(NQ):
        for k, name in enumerate(LATENT):
            if name in PHI:
                prev = x[q - 1, :, k] if q else r.normal(0, SIG[name] / np.sqrt(1 - PHI[name]**2), nb)
                x[q, :, k] = PHI[name] * prev + SIG[name] * e[q, :, k]
        # small feedback from past abnormal returns to attention (why eq. 6 conditions on FFRET_t-1)
        x[q, :, LATENT.index("vol")] += 0.04 * ztar_prev
        x[q, :, LATENT.index("trend")] += 0.04 * ztar_prev
        sz = (surprise[q] - 0.042) / 0.16
        a = alpha.copy()
        for name, b in EFFECT.items():
            a += b * e[q, :, LATENT.index(name)]
        a += EFFECT_CAT_ST * st * e[q, :, LATENT.index("cat")]
        a += EFFECT_CONN_ST * st * e[q, :, LATENT.index("conn")]
        # value reversal: high start-of-quarter book-to-market -> higher abnormal return (BkMk +, Table 7)
        mv_prev = L + np.log(shares[:, max(3 * q - 1, 0)])
        bm_prev = (lb[q - 1] if q else lb[0]) - mv_prev
        a += EFFECT_EPS * sz + KAPPA_BM * (bm_prev - log_bm) + KAPPA_MV * (mv_prev - log_mv0)
        a += r.normal(0, ETA_SD, nb)
        tar[q] = a
        w = r.normal(0, 0.035, (nb, 3)); w -= w.mean(1, keepdims=True)   # monthly noise sums to zero
        for k in range(3):
            t = 3 * q + k
            rr = rf[t] + load @ F[t] + a / 3.0 + w[:, k]
            rr = np.maximum(rr, -0.85)
            ret[:, t] = rr
            L = L + np.log1p(rr)
            price[:, t] = np.exp(L)
        ztar_prev = (a - alpha) / 0.15
    return {"e": e, "x": x, "surprise": surprise, "tar": tar, "alpha": alpha, "ret": ret,
            "price": price, "shares": shares, "book": book}


# --------------------------------------------------------------------------- #
# 5. Bookmarks (posts) and tags
# --------------------------------------------------------------------------- #
def trend_excess(months: pd.DatetimeIndex) -> tuple[list[str], list[str], np.ndarray, np.ndarray]:
    """Excess site activity of each trending tag by month, and the same restricted to the rising phase."""
    mk = month_key(months)
    tags, doms, ex = [], [], np.zeros((len(TRENDS), len(months)))
    rise = np.zeros_like(ex)
    for j, (tag, dom, bursts, annual) in enumerate(TRENDS):
        tags.append(tag); doms.append(dom)
        for start, length, mult in bursts:
            starts = ([y * 12 + int(start) - 1 for y in range(2005, 2011)] if annual
                      else [int(start[:4]) * 12 + int(start[5:]) - 1])
            for s0 in starts:
                for d in range(length + 2):   # rises over the burst, fades over two months
                    hit = mk == s0 + d
                    lev = (mult - 1) * ((d + 1) / length if d < length else (0.4 if d == length else 0.15))
                    ex[j, hit] = np.maximum(ex[j, hit], lev)
                    if d < length:
                        rise[j, hit] = np.maximum(rise[j, hit], lev)
    return tags, doms, ex, rise


def build_unique_pools(r, br, comps):
    """Brand-specific associations: 3 sub-brand tags, 2 places, 1 name, 2 descriptors."""
    nb = len(br)
    places = list(r.permutation(PLACES)); names = list(r.permutation(NAMES))
    pools = []
    used_by_market: dict[str, set] = {}
    desc_cycle = list(r.permutation(DESCRIPTORS))
    for i in range(nb):
        tag = br["brand_tag"].iat[i]; mkt = br["naics"].iat[i]
        taken = used_by_market.setdefault(mkt, set())
        sub = [f"{tag}_{s}" for s in r.choice(SUFFIXES, N_SUB, replace=False)]
        pl = []
        while len(pl) < N_PLACE:   # places/names may repeat across markets, never within one
            if not places:
                places = list(r.permutation(PLACES))
            w = places.pop()
            if w not in taken and w not in pl:
                pl.append(w)
        nm = []
        while len(nm) < N_NAME:
            if not names:
                names = list(r.permutation(NAMES))
            w = names.pop()
            if w not in taken and w not in nm:
                nm.append(w)
        taken.update(pl + nm)
        ds = []
        while len(ds) < N_DESC:
            if not desc_cycle:
                desc_cycle = list(r.permutation(DESCRIPTORS))
            w = desc_cycle.pop()
            if w not in taken and w not in ds:
                ds.append(w)
        taken.update(ds)
        pools.append(list(r.permutation(sub + pl + nm + ds)))
    return pools


def simulate_posts(r, br, lat, comps, uniq):
    nb = len(br)
    months = TAG_MONTHS
    nm = len(months)
    mq = qq_of(months.year, months.month)                     # calendar quarter index of each month
    tyears = np.asarray(months.year + (months.month - 1) / 12 - 2008.0, dtype=float)
    mk = month_key(months)
    # common bookmarking trend (shape after Figure 4, p. 27: growth to 2008, then flat, dip at the end)
    knots_x = np.array([2005 * 12 + 9, 2008 * 12, 2009 * 12 + 8, 2010 * 12 + 4])
    common = np.interp(mk, knots_x, [-0.35, 0.15, 0.15, 0.0])
    x = lat["x"]
    xv = x[:, :, LATENT.index("vol")]                         # (NQ, nb)
    loglam = (br["mu_vol"].to_numpy()[:, None] - np.log(3) + common[None, :]
              + br["slope"].to_numpy()[:, None] * tyears[None, :] + xv[mq, :].T
              + r.normal(0, 0.10, (nb, nm)))
    n = r.poisson(np.exp(loglam))
    P = int(n.sum())
    cell = np.repeat(np.arange(nb * nm), n.ravel())
    pb, pm = cell // nm, cell % nm
    pq = mq[pm] - QQ_TAG0                                     # 0..18 tag quarter index
    # posts of 'ambiguous' brand names that are about something else (p. 30, p. 39)
    amb_share = np.zeros(nb)
    amb = np.flatnonzero((br["status"] == "ambiguous_name").to_numpy())
    amb_share[amb] = [0.13, 0.09]
    other_sense = r.random(P) < amb_share[pb]

    # tags per bookmark of each type, per brand x tag-quarter (each type has its own rate)
    nqt = NQ - QQ_TAG0
    W = np.zeros((nb, nqt, len(TYPES)))
    for q in range(nqt):
        xs = x[q + QQ_TAG0]
        w = np.tile(BASE_W, (nb, 1))
        w[:, 2] *= br["core_f"].to_numpy() * np.exp(xs[:, LATENT.index("cat")])
        w[:, 3] *= br["uniq_f"].to_numpy() * np.exp(-1.2 * xs[:, LATENT.index("conn")])
        w[:, 5] *= br["trend_f"].to_numpy() * np.exp(xs[:, LATENT.index("trend")])
        eng = xs[:, LATENT.index("eng")]                     # evaluative tagging in general (no return effect)
        w[:, 6] *= br["pos_f"].to_numpy() * np.exp(xs[:, LATENT.index("pos")] + eng)
        w[:, 7] *= br["neg_f"].to_numpy() * np.exp(xs[:, LATENT.index("neg")] + eng)
        W[:, q, :] = TAGS_PER_POST * w
    cnt = np.minimum(r.poisson(W[pb, pq]), 4)                 # (P, types): tags of each type on each bookmark
    tpost = np.repeat(np.arange(P), cnt.sum(1))
    ttype = np.repeat(np.tile(np.arange(len(TYPES)), P), cnt.ravel())
    T = len(tpost)
    tb, tm, tq = pb[tpost], pm[tpost], pq[tpost]
    ttype[other_sense[tpost]] = 99
    tag = np.empty(T, dtype=object)

    def fill(mask, pool, p=None):
        idx = np.flatnonzero(mask)
        if len(idx):
            tag[idx] = np.asarray(pool, dtype=object)[r.choice(len(pool), len(idx), p=p)]

    fill(ttype == 0, GENERIC, zipf_w(len(GENERIC), ZIPF_GENERIC))
    sector = br["sector"].to_numpy()
    for s, pool in SECTOR_POOL.items():
        fill((ttype == 1) & (sector[tb] == s), pool, zipf_w(len(pool), ZIPF_SECTOR))
    # number of active distinctive (brand-own) associations per brand x quarter
    zc = x[QQ_TAG0:, :, LATENT.index("conn")].T / (SIG["conn"] / np.sqrt(1 - PHI["conn"] ** 2))
    n_u = N_SUB + N_PLACE + N_NAME + N_DESC
    n_act = np.clip(np.rint(n_u / (1 + np.exp(-(0.2 - CONN_SLOPE * zc)))), N_TOP_UNIQ, n_u).astype(int)
    core_w = {}
    for i in range(nb):
        pool = CORE_POOL[br["naics"].iat[i]]
        w = zipf_w(len(pool), 1.2) * np.exp(r.normal(0, 0.3, len(pool)))
        core_w[i] = w / w.sum()
        fill((ttype == 2) & (tb == i), pool, core_w[i])
        sel_u = np.flatnonzero((ttype == 3) & (tb == i))
        for q in np.unique(tq[sel_u]):
            idx = sel_u[tq[sel_u] == q]
            pool_q = uniq[i][:n_act[i, q]]
            tag[idx] = np.asarray(pool_q, dtype=object)[r.choice(len(pool_q), len(idx), p=zipf_w(len(pool_q), 0.5))]
    mu_vol = br["mu_vol"].to_numpy()
    for i in range(nb):
        c = comps[i]
        sel_i = (ttype == 4) & (tb == i)
        if not sel_i.any():
            continue
        if len(c) == 0:
            fill(sel_i, GENERIC, zipf_w(len(GENERIC), 0.9)); continue
        for q in np.unique(tq[sel_i]):
            sel = sel_i & (tq == q)
            # a few tags borrowed from competitors (their best-known own associations or their brand tag)
            cw = np.exp(0.3 * mu_vol[c])
            pool, pw = [], []
            for jj, cj in enumerate(c):
                ups = list(uniq[cj][:N_TOP_UNIQ]) + [br["brand_tag"].iat[cj]]
                uw = np.r_[0.85 * zipf_w(N_TOP_UNIQ, 0.5), 0.15]
                pool += ups; pw += list(cw[jj] * uw)
            pw = np.asarray(pw); fill(sel, pool, pw / pw.sum())
    ttags, tdoms, tex, trise = trend_excess(months)
    neg_ev_w = np.where(np.isin(ttags, sorted(NEG_EVENTS)), 0.3, 1.0)   # bad-news topics stick less to brands
    aff = {"tech": {"tech": 3}, "retail": {"retail": 3}, "media": {"media": 3}, "food": {"food": 3},
           "toys": {"toys": 3, "retail": 1.5}}
    for s in SECTOR_POOL:
        dom_w = np.array([aff[s].get(d, 1.0 if d == "general" else 0.25) for d in tdoms])
        for m in range(nm):
            sel = (ttype == 5) & (sector[tb] == s) & (tm == m)
            if not sel.any():
                continue
            w = trise[:, m] * dom_w * neg_ev_w   # brands get linked to tags that are on the rise now
            if w.sum() <= 0:
                fill(sel, GENERIC, zipf_w(len(GENERIC), 0.9))
            else:
                fill(sel, ttags, w / w.sum())
    fill(ttype == 6, POS_TAGS, zipf_w(len(POS_TAGS), 0.9))
    fill(ttype == 7, NEG_TAGS, zipf_w(len(NEG_TAGS), 0.8))
    # long tail of idiosyncratic compound tags (cf. 60,377 tags vs 7,019 key tags, p. 30)
    words = GENERIC + sum(SECTOR_POOL.values(), []) + COMMUNITY
    n_rare = 14000
    a1 = r.choice(len(words), n_rare); a2 = r.choice(len(words), n_rare)
    joins = r.choice(["", "_", "-"], n_rare, p=[.6, .25, .15])
    known = set(words) | set(POS_TAGS) | set(NEG_TAGS) | set(PLACES) | set(NAMES) | set(DESCRIPTORS) \
        | set(UNRELATED) | {t[0] for t in TRENDS} | {w for p in CORE_POOL.values() for w in p}
    rare = pd.unique(np.array([words[i] + j + words[k] for i, j, k in zip(a1, joins, a2)
                               if i != k and words[i] + j + words[k] not in known], dtype=object))
    fill(ttype == 8, rare)
    fill(ttype == 99, UNRELATED, zipf_w(len(UNRELATED), 0.8))

    # assemble: brand tag + other tags, one row per (post, tag)
    tok = pd.DataFrame({"post": np.r_[np.arange(P), tpost],
                        "tag": np.r_[br["brand_tag"].to_numpy()[pb], tag].astype(object)})
    tok = tok.drop_duplicates(["post", "tag"]).reset_index(drop=True)
    tok["month"] = pm[tok["post"].to_numpy()]
    return {"P": P, "pb": pb, "pm": pm, "other_sense": other_sense, "tok": tok,
            "trend_tags": ttags, "trend_excess": tex, "rare": rare, "core_w": core_w}


def make_posts_table(r, br, sim) -> tuple[pd.DataFrame, pd.DataFrame]:
    P, pb, pm, tok = sim["P"], sim["pb"], sim["pm"], sim["tok"].copy()
    months = TAG_MONTHS
    # users: heavy-tailed activity
    uprob = zipf_w(N_USERS, 0.95)
    users = r.choice(N_USERS, P, p=uprob)
    # URLs: per brand-quarter pool with Zipf popularity
    nb = len(br)
    pq = qq_of(months.year[pm], months.month[pm])
    grp = pb * 100 + pq
    order = np.argsort(grp, kind="stable")
    url = np.empty(P, dtype=np.int64)
    gs = grp[order]
    bounds = np.flatnonzero(np.r_[True, gs[1:] != gs[:-1], True])
    next_id = 1
    for a, b in zip(bounds[:-1], bounds[1:]):
        n = b - a
        nu = max(1, int(round(0.6 * n)))
        pick = r.choice(nu, n, p=zipf_w(nu, 1.1))
        url[order[a:b]] = next_id + pick
        next_id += nu
    # a user bookmarks a URL at most once: move collisions to other users
    for _ in range(20):
        key = pd.Series(users.astype(np.int64) * 10_000_000 + url)
        dup = key.duplicated().to_numpy()
        if not dup.any():
            break
        users[dup] = r.choice(N_USERS, dup.sum(), p=uprob)
    days = np.asarray(months.days_in_month)[pm]
    day = 1 + (r.random(P) * days).astype(int)
    date = pd.to_datetime(pd.DataFrame({"year": months.year[pm], "month": months.month[pm], "day": day}))
    # case variants (the site's search is case-insensitive; the export keeps what users typed)
    disp = tok["tag"].to_numpy().copy()
    u = r.random(len(disp))
    cap = u < 0.025
    disp[cap] = [t.capitalize() for t in disp[cap]]
    upp = (u >= 0.025) & (u < 0.029)
    disp[upp] = [t.upper() for t in disp[upp]]
    tok["disp"] = disp
    tok["rk"] = r.random(len(tok))
    tok = tok.sort_values(["post", "rk"])
    tagstr = tok.groupby("post", sort=True)["disp"].agg(" ".join)
    posts = pd.DataFrame({
        "user_id": ["u%05d" % (k + 1) for k in users],
        "url_id": ["r%06d" % k for k in url],
        "saved_date": date.dt.strftime("%Y-%m-%d").to_numpy(),
        "tags": tagstr.reindex(np.arange(P)).to_numpy(),
    })
    posts["_post"] = np.arange(P)
    dups = posts.iloc[np.flatnonzero(r.random(P) < DUP_ROWS)]
    out = pd.concat([posts, dups], ignore_index=True)
    out["_rk"] = r.random(len(out))
    out = out.sort_values(["saved_date", "_rk"]).reset_index(drop=True)
    return out.drop(columns=["_rk"]), tok


def build_trends(r, br, sim, uniq) -> tuple[pd.DataFrame, dict]:
    """Site-wide monthly bookmark counts per tag (brand posts + all other posts)."""
    months = TAG_MONTHS
    nm = len(months)
    tok = sim["tok"]
    bc = tok.groupby(["tag", "month"]).size().unstack(fill_value=0).reindex(columns=range(nm), fill_value=0)
    brand_tags = set(br["brand_tag"])
    base: dict[str, float] = {}

    def setb(words, hi, lo, s=1.0):
        w = np.asarray(words)
        vals = lo + (hi - lo) * zipf_w(len(w), s) / zipf_w(len(w), s)[0]
        for t, v in zip(w, vals):
            base[t] = max(base.get(t, 0.0), float(v))

    setb(list(r.permutation(GENERIC)), 1600, 120)
    setb(list(r.permutation(COMMUNITY)), 2600, 40)
    for pool in SECTOR_POOL.values():
        setb(list(r.permutation(pool)), 140, 25)
    for pool in CORE_POOL.values():
        setb(pool, 8, 2)
    setb(POS_TAGS, 160, 12); setb(NEG_TAGS, 60, 4)
    setb(PLACES, 50, 8); setb(NAMES, 30, 5); setb(DESCRIPTORS, 14, 2); setb(UNRELATED, 220, 30)
    for tg in sim["trend_tags"]:
        base[tg] = max(base.get(tg, 0.0), float(r.uniform(25, 70)))
    for pool in uniq:
        for t in pool:
            if t.startswith("brand_"):
                base[t] = max(base.get(t, 0.0), float(r.uniform(0.3, 1.5)))
    vocab = sorted(set(base) | (set(bc.index) - set(sim["rare"])) | brand_tags)
    # rare compound tags enter the site's tag list only if used at least 6 times
    rare_used = bc.loc[bc.index.isin(sim["rare"])]
    rare_keep = list(rare_used.index[rare_used.sum(1) >= 6])
    vocab = sorted(set(vocab) | set(rare_keep))
    mk = month_key(months)
    act = np.exp(np.interp(mk, [2005 * 12 + 9, 2008 * 12, 2009 * 12 + 8, 2010 * 12 + 4], [-0.30, 0.12, 0.12, 0.0]))
    tex = dict(zip(sim["trend_tags"], sim["trend_excess"]))
    V = len(vocab)
    noise = ms.ar1(V, nm, 0.7, 0.04, r)
    out = np.zeros((V, nm), dtype=np.int64)
    bcv = bc.reindex(vocab, fill_value=0).to_numpy()
    for j, t in enumerate(vocab):
        if t in brand_tags:
            continue
        b = base.get(t, 0.2)
        ex = tex.get(t, np.zeros(nm))
        out[j] = r.poisson(b * act * (1 + ex) * np.exp(noise[j]))
    total = bcv + out
    cols = ["n_%d_%02d" % (d.year, d.month) for d in months]
    df = pd.DataFrame(total, columns=cols)
    df.insert(0, "tag", vocab)
    return df, {"brand_counts": bc}


def build_ratings(r, sim) -> pd.DataFrame:
    """Three raters code every tag used on more than five brand bookmarks (p. 31)."""
    bc = sim["tok"].groupby("tag")["post"].nunique()
    tags = sorted(bc.index[bc >= 6])
    pos, neg = set(POS_TAGS), set(NEG_TAGS) | NEG_EVENTS
    cats = np.array(["positive", "neutral", "negative"])
    code = {"pos": 0, "neu": 1, "neg": 2}
    rows = []
    for t in tags:
        if t in AMBIGUOUS:
            main, alt = AMBIGUOUS[t]
            draws = np.where(r.random(3) < 0.78, code[main], code[alt])
        else:
            truth = 0 if t in pos else 2 if t in neg else 1
            draws = np.full(3, truth)
            err = r.random(3) < 0.005
            draws[err] = [(truth + int(r.integers(1, 3))) % 3 for _ in range(err.sum())]
        for k in range(3):
            rows.append((t, "R%d" % (k + 1), cats[draws[k]]))
    return pd.DataFrame(rows, columns=["tag", "rater_id", "rating"])


def build_relevance(r, br, sim, posts_unique: pd.DataFrame) -> pd.DataFrame:
    """100 sampled bookmarks per brand, coded related (1) or unrelated (0) (p. 30)."""
    pb, pm, os_ = sim["pb"], sim["pm"], sim["other_sense"]
    in_window = TAG_MONTHS[pm] >= pd.Timestamp("2006-01-01")
    rows = []
    exact5 = int(np.flatnonzero((br["status"] == "final").to_numpy())[int(r.integers(0, 44))])
    for i in range(len(br)):
        cand = np.flatnonzero((pb == i) & in_window)
        if br["status"].iat[i] == "ambiguous_name":
            bad, good = cand[os_[cand]], cand[~os_[cand]]
            k_bad = int(np.clip(r.binomial(100, os_[cand].mean()), 7, len(bad)))
            pick = r.permutation(np.r_[r.choice(bad, k_bad, replace=False), r.choice(good, 100 - k_bad, replace=False)])
        else:
            pick = r.choice(cand, min(100, len(cand)), replace=False)
        rel = (~os_[pick]).astype(int)
        if br["status"].iat[i] != "ambiguous_name":
            flips = r.random(len(pick)) < 0.012
            rel[flips] = 0
            if rel.size - rel.sum() > 4:          # keep coder noise below the 5% rule
                rel[np.flatnonzero(rel == 0)[4:]] = 1
            if i == exact5:                      # one brand exactly at the 5% boundary (kept: rule is "more than 5%")
                rel[:] = 1; rel[:5] = 0
        for k, p in enumerate(pick):
            rows.append((br["brand_tag"].iat[i], k + 1, posts_unique["url_id"].iat[p], int(rel[k])))
    return pd.DataFrame(rows, columns=["brand_tag", "sample_no", "url_id", "related"])


# --------------------------------------------------------------------------- #
# 6. Financial data: factors, CRSP, Compustat, I/B/E/S, Factiva, blogs, ranking, M&A
# --------------------------------------------------------------------------- #
def build_factors(r) -> pd.DataFrame:
    m = FIN_MONTHS
    nm = len(m)
    yr = np.asarray(m.year)
    mk = month_key(m)
    crisis = (mk >= 2008 * 12 + 8) & (mk <= 2009 * 12 + 1)
    rebound = (mk >= 2009 * 12 + 2) & (mk <= 2009 * 12 + 4)
    vol = np.where((yr >= 2008) & (yr <= 2009), 1.6, 1.0)
    mkt = 0.6 + 3.8 * vol * r.standard_normal(nm) - 6.0 * crisis + 6.0 * rebound
    smb = 0.15 + 2.3 * vol * r.standard_normal(nm)
    hml = 0.20 + 2.4 * vol * r.standard_normal(nm)
    mom = 0.70 + 3.8 * vol * r.standard_normal(nm) - 9.0 * rebound
    rf_year = {2003: 1.0, 2004: 1.4, 2005: 3.1, 2006: 4.7, 2007: 4.4, 2008: 1.5, 2009: 0.15, 2010: 0.12}
    rf = np.array([rf_year[y] / 12 for y in yr])
    return pd.DataFrame({"yyyymm": m.year * 100 + m.month, "mktrf": mkt, "smb": smb, "hml": hml,
                         "mom": mom, "rf": rf})


def fiscal_label(year: int, month: int, fyr: int) -> tuple[str, int, int]:
    """Compustat-style datadate, fyearq, fqtr for a fiscal quarter ending year-month."""
    fye_year = year if month <= fyr else year + 1
    fyear = fye_year if fyr >= 6 else fye_year - 1
    fqtr = 4 - ((fye_year * 12 + fyr) - (year * 12 + month)) // 3
    dd = pd.Timestamp(year=year, month=month, day=1) + pd.offsets.MonthEnd(0)
    return dd.strftime("%Y-%m-%d"), int(fyear), int(fqtr)


def build_financials(r, br, lat, ff):
    nb = len(br)
    m = FIN_MONTHS
    nmo = len(m)
    mq = qq_of(m.year, m.month)
    tar = lat["tar"]; e = lat["e"]
    ret, price = lat["ret"], lat["price"]
    shrout = np.round(lat["shares"] * 1000).astype(np.int64)          # thousands
    status = br["status"].to_numpy()

    # ---------------- CRSP monthly file + link table ----------------
    permno = ms.permnos(nb + 1, rng_=r)
    switch_firm = int(np.flatnonzero(status == "final")[int(r.integers(0, 44))])
    crsp_rows, link_rows = [], []
    mdates = m - pd.to_timedelta(np.maximum(m.weekday - 4, 0), unit="D")     # last weekday of the month
    for i in range(nb):
        if status[i] == "otc":
            continue                                          # OTC stock: not on CRSP, no link
        lo, hi = 0, nmo
        if status[i] == "ipo_2008":
            lo = int(np.flatnonzero((m.year == 2008) & (m.month == 7))[0])
        if status[i] == "private_2008":
            hi = int(np.flatnonzero((m.year == 2008) & (m.month == 5))[0]) + 1
        for t in range(lo, hi):
            pn = permno[i]
            if i == switch_firm and m[t] >= pd.Timestamp("2007-07-01"):
                pn = permno[nb]
            prc = price[i, t] * (-1 if r.random() < 0.012 else 1)   # negative = bid/ask midpoint
            crsp_rows.append((pn, mdates[t].strftime("%Y-%m-%d"), np.nan if t == lo and lo > 0 else ret[i, t],
                              prc, shrout[i, t]))
        start = m[lo].strftime("%Y-%m-01") if lo > 0 else "1990-01-01"
        if i == switch_firm:
            link_rows.append((br["gvkey"].iat[i], permno[i], "LC", "P", start, "2007-06-30"))
            link_rows.append((br["gvkey"].iat[i], permno[nb], "LC", "P", "2007-07-01", None))
        else:
            end = (m[hi - 1] + pd.offsets.MonthEnd(0)).strftime("%Y-%m-%d") if hi < nmo else None
            link_rows.append((br["gvkey"].iat[i], permno[i], "LU" if r.random() < 0.2 else "LC", "P", start, end))
    crsp = pd.DataFrame(crsp_rows, columns=["permno", "date", "ret", "prc", "shrout"])
    link = pd.DataFrame(link_rows, columns=["gvkey", "permno", "linktype", "linkprim", "linkdt", "linkenddt"])

    # ---------------- Compustat quarterly ----------------
    sector = br["sector"].to_numpy()
    season = {"retail": [-.08, -.06, -.08, .22], "toys": [-.15, -.12, -.08, .35],
              "food": [-.05, .02, .05, -.02], "tech": [-.06, -.02, 0., .08], "media": [-.02, -.03, -.01, .06]}
    burn = 8
    ls = np.zeros((nb, NQ + burn))
    sig_sale = r.uniform(0.035, 0.06, nb)
    ie = LATENT.index("sale"); isg = LATENT.index("sga")
    for i in range(nb):
        seas = np.array(season[sector[i]])
        for k in range(NQ + burn):
            qq = k - burn
            if k < 5:
                ls[i, k] = br["log_sale"].iat[i] - 0.10 + seas[qq % 4] + r.normal(0, 0.02)
                continue
            u = sig_sale[i] * (e[qq, i, ie] if qq >= 0 else r.normal())
            if 23 <= qq <= 25:                          # 2008Q4-2009Q2 recession shock (assumed)
                u -= 0.05
            ls[i, k] = ls[i, k - 4] + 0.015 + 0.45 * (ls[i, k - 1] - ls[i, k - 5]) + u
    ls = ls[:, burn:]
    sale = np.exp(ls)
    # total assets follow book equity (equity/assets lower for retailers and restaurants; assumed)
    eq_ratio = np.where(np.isin(sector, ["retail", "food"]), r.uniform(0.35, 0.55, nb), r.uniform(0.50, 0.80, nb))
    sga_ratio = np.clip(r.normal(0.077, 0.040, nb), 0.015, 0.22)     # Table 5: SGA/assets .075 (.036)
    roa_base = np.clip(r.normal(0.174, 0.055, nb), -0.05, 0.36)     # Table 5: ROA .174 (.069), annualised (assumed)
    xs = np.zeros(nb); xr = np.zeros(nb)
    comp_rows = []
    fyr = br["fyr"].to_numpy()
    month_index = {(d.year, d.month): t for t, d in enumerate(m)}
    for qq in range(NQ):
        cy, cm = 2003 + qq // 4, 3 * (qq % 4 + 1)
        xs = 0.7 * xs + 0.08 * e[qq, :, isg]
        e_roa = 0.35 * e[qq, :, ie] + 0.5 * e[qq, :, isg] + np.sqrt(1 - .35**2 - .5**2) * r.standard_normal(nb)
        xr = 0.6 * xr + 0.5 * e_roa
        lo4 = max(0, qq - 3)
        at = lat["book"][lo4:qq + 1].mean(0) / eq_ratio * np.exp(r.normal(0, 0.02, nb))
        for i in range(nb):
            y, mo = (cy, cm) if fyr[i] != 1 else ((cy + 1, 1) if cm == 12 else (cy, cm + 1))
            if (y, mo) < (2004, 1) or (y, mo) > (2010, 6):
                continue
            if status[i] == "ipo_2008" and qq < 22:
                continue
            if status[i] == "private_2008" and qq > 20:
                continue
            dd, fyear, fqtr = fiscal_label(y, mo, fyr[i])
            t = month_index[(y, mo)]
            ceq = lat["book"][qq, i]
            atq = max(at[i], ceq / 0.95)
            oibdp = roa_base[i] / 4 * atq * np.exp(0.15 * xr[i])
            ni = 0.55 * oibdp - atq * 0.002 * abs(r.normal())
            if r.random() < 0.03:
                ni -= atq * r.uniform(0.01, 0.05)          # special charge
            csho = shrout[i, t] / 1000.0
            comp_rows.append(dict(gvkey=br["gvkey"].iat[i], datadate=dd, fyearq=fyear, fqtr=fqtr,
                                  saleq=sale[i, qq], atq=atq, ceqq=ceq, niq=ni, oibdpq=oibdp,
                                  xsgaq=sga_ratio[i] * atq * np.exp(xs[i]), epspxq=ni / csho,
                                  cshoq=csho, prccq=price[i, t], qq_=qq, i_=i))
    comp = pd.DataFrame(comp_rows)
    # quirks: operating income not reported for some quarters; SG&A missing for one non-US filer
    miss = r.random(len(comp)) < 0.02
    comp.loc[miss, "oibdpq"] = np.nan
    comp.loc[comp["i_"].isin(np.flatnonzero(status == "non_us")), "xsgaq"] = np.nan

    # ---------------- I/B/E/S detail and actuals ----------------
    ibtic = ["T%04d" % k for k in r.choice(np.arange(1000, 9999), nb, replace=False)]
    surprise = lat["surprise"]
    det_rows, act_rows = [], []
    sub = comp[comp["datadate"] >= "2005-07-01"]
    analysts = {i: ["A%05d" % k for k in r.choice(np.arange(10000, 99999), 25, replace=False)] for i in range(nb)}
    for row in sub.itertuples(index=False):
        i, qq = row.i_, row.qq_
        if status[i] == "otc":
            continue
        dd = pd.Timestamp(row.datadate)
        ann = dd + pd.Timedelta(days=int(r.integers(18, 46)))
        street = row.epspxq + (r.uniform(0.01, 0.15) if r.random() < 0.25 else 0.0)
        actual = round(street, 2)
        target = actual - surprise[qq, i]
        act_rows.append((ibtic[i], row.datadate, ann.strftime("%Y-%m-%d"), actual))
        na = int(np.clip(round(3 + 2.5 * (br["log_mv"].iat[i] - 8)), 3, 18))
        for a in r.choice(analysts[i], na, replace=False):
            bias = r.normal(0, 0.012)
            if r.random() < 0.05:                       # stale estimate only (>90 days old)
                d = ann - pd.Timedelta(days=int(r.integers(130, 200)))
                det_rows.append((ibtic[i], a, row.datadate, d.strftime("%Y-%m-%d"),
                                 round(target + bias + r.normal(0, 0.08), 2)))
                continue
            ne = int(r.choice([1, 2, 3], p=[.5, .35, .15]))
            offs = np.sort(r.choice(np.arange(2, 100), ne, replace=False))[::-1]
            for k, off in enumerate(offs):
                d = ann - pd.Timedelta(days=int(off))
                noise = r.normal(0, 0.012) if k == ne - 1 else r.normal(0, 0.05) * off / 60
                det_rows.append((ibtic[i], a, row.datadate, d.strftime("%Y-%m-%d"), round(target + bias + noise, 2)))
    ibes_det = pd.DataFrame(det_rows, columns=["ticker", "analys", "fpedats", "anndats", "value"])
    ibes_act = pd.DataFrame(act_rows, columns=["ticker", "pends", "anndats", "value"])
    header = pd.DataFrame({
        "gvkey": br["gvkey"], "conm": br["conm"], "naics": br["naics"],
        "loc": np.where(status == "non_us", "CAN", "USA"),
        "exchg": np.where(status == "otc", 19, r.choice([11, 14], nb, p=[.55, .45])),
        "fyr": fyr, "ibtic": np.where(status == "otc", None, ibtic),
    })
    return {"crsp": crsp, "link": link, "comp": comp, "ibes_det": ibes_det, "ibes_act": ibes_act,
            "header": header, "permno": permno}


def build_media_blogs(r, br, lat):
    months = ms.month_ends("2006-01-01", "2010-05-31")      # p. 32: Jan 2006 - May 2010
    nm = len(months)
    mq = qq_of(months.year, months.month)
    x = lat["x"]
    xm = x[:, :, LATENT.index("media")][mq].T
    xb = x[:, :, LATENT.index("blog")][mq].T
    nb = len(br)
    mk = month_key(months)
    blog_trend = np.interp(mk, [2006 * 12, 2008 * 12 + 6, 2010 * 12 + 4], [-0.25, 0.15, 0.10])
    lam_m = np.exp(br["mu_media"].to_numpy()[:, None] - np.log(3) + xm + r.normal(0, 0.15, (nb, nm)))
    lam_b = np.exp(br["mu_blog"].to_numpy()[:, None] - np.log(3) + blog_trend[None, :] + xb
                   + r.normal(0, 0.10, (nb, nm)))
    art = r.poisson(lam_m)
    blogs = r.poisson(lam_b).astype(float)
    # search engines report rounded hit counts (3 significant digits)
    big = blogs >= 1000
    mag = 10 ** (np.floor(np.log10(np.where(big, blogs, 1))) - 2)
    blogs = np.where(big, np.round(blogs / mag) * mag, blogs)
    lab = [d.strftime("%Y-%m") for d in months]
    bt = br["brand_tag"].to_numpy()
    fac = pd.DataFrame({"brand_tag": np.repeat(bt, nm), "month": np.tile(lab, nb), "n_articles": art.ravel()})
    blg = pd.DataFrame({"brand_tag": np.repeat(bt, nm), "month": np.tile(lab, nb),
                        "n_blog_posts": blogs.ravel().astype(np.int64)})
    return fac, blg


def build_ranking(r, br) -> pd.DataFrame:
    ib = np.flatnonzero(br["interbrand_all_years"].to_numpy())
    part = np.flatnonzero(br["partial_ranking"].to_numpy())
    rows = []
    for y in range(2006, 2010):
        members = list(ib[np.argsort(-(br["log_mv"].to_numpy()[ib] + r.normal(0, 0.4, len(ib))))])
        present_part = [p for k, p in enumerate(part) if (y + k) % 3 == 0]   # 1-2 of the four years
        members += present_part
        ranks = np.sort(r.choice(np.arange(1, 101), len(members), replace=False))
        for rk, i in zip(ranks, members):
            rows.append((y, int(rk), br["brand_label"].iat[i]))
    return pd.DataFrame(rows, columns=["year", "rank", "brand_label"]).sort_values(["year", "rank"])


def build_ma(r, br, comp) -> pd.DataFrame:
    rows = []
    at_mean = comp.groupby("i_")["atq"].mean()
    status = br["status"].to_numpy()
    k = 1
    ma_firm = int(np.flatnonzero(status == "major_ma")[0])
    rows.append((k, br["gvkey"].iat[ma_firm], "2007-06-18", "2007-10-01", "Target %04d" % k,
                 round(0.55 * at_mean[ma_firm], 1), "completed")); k += 1
    finals = np.flatnonzero(status == "final")
    wd = int(r.choice(finals))
    rows.append((k, br["gvkey"].iat[wd], "2008-02-11", None, "Target %04d" % k,
                 round(0.70 * at_mean[wd], 1), "withdrawn")); k += 1
    for j, i in enumerate(r.choice(finals, 14, replace=False)):
        ann = pd.Timestamp("2004-03-01") + pd.Timedelta(days=int(r.integers(0, 6 * 365)))
        eff = ann + pd.Timedelta(days=int(r.integers(30, 150)))
        size = r.uniform(0.003, 0.06)
        if j == 0:   # one mid-sized deal inside the window: is it "serious" (p. 29)? (assumed size)
            ann = pd.Timestamp("2008-05-19"); eff = pd.Timestamp("2008-09-30"); size = 0.15
        rows.append((k, br["gvkey"].iat[i], ann.strftime("%Y-%m-%d"), eff.strftime("%Y-%m-%d"),
                     "Target %04d" % k, round(at_mean[i] * size, 1), "completed")); k += 1
    return pd.DataFrame(rows, columns=["deal_id", "acquirer_gvkey", "announce_date", "effective_date",
                                       "target_name", "deal_value_musd", "status"])


# --------------------------------------------------------------------------- #
# 7. Build everything
# --------------------------------------------------------------------------- #
def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    br = make_brands(r)
    comps = competitor_sets(br)
    ff = build_factors(r)
    lat = simulate_latent(r, br, ff)
    uniq = build_unique_pools(r, br, comps)
    sim = simulate_posts(r, br, lat, comps, uniq)
    posts, _ = make_posts_table(r, br, sim)
    posts_unique = posts.drop_duplicates("_post").sort_values("_post").reset_index(drop=True)
    trends, _ = build_trends(r, br, sim, uniq)
    ratings = build_ratings(r, sim)
    relevance = build_relevance(r, br, sim, posts_unique)
    fin = build_financials(r, br, lat, ff)
    fac, blg = build_media_blogs(r, br, lat)
    ranking = build_ranking(r, br)
    ma = build_ma(r, br, fin["comp"])
    bmap = br[["brand_tag", "brand_label", "gvkey"]].sort_values("brand_tag").reset_index(drop=True)
    comp = fin["comp"].drop(columns=["qq_", "i_"]).sort_values(["gvkey", "datadate"]).reset_index(drop=True)
    return {
        "site_posts.csv": posts.drop(columns=["_post"]),
        "site_tag_trends_monthly.csv": trends,
        "tag_valence_ratings.csv": ratings,
        "relevance_check_sample.csv": relevance,
        "brand_firm_map.csv": bmap,
        "firm_header.csv": fin["header"].sort_values("gvkey").reset_index(drop=True),
        "compustat_fundq.csv": comp,
        "ccm_link.csv": fin["link"].sort_values(["gvkey", "linkdt"]).reset_index(drop=True),
        "crsp_msf.csv": fin["crsp"].sort_values(["permno", "date"]).reset_index(drop=True),
        "ff_factors_monthly.csv": ff,
        "ibes_detail_eps.csv": fin["ibes_det"].sort_values(["ticker", "fpedats", "analys", "anndats"]).reset_index(drop=True),
        "ibes_actuals_eps.csv": fin["ibes_act"].sort_values(["ticker", "pends"]).reset_index(drop=True),
        "factiva_monthly.csv": fac,
        "blog_search_monthly.csv": blg,
        "brand_ranking.csv": ranking.reset_index(drop=True),
        "sdc_ma_deals.csv": ma,
    }


TREND_COLS = ["n_%d_%02d" % (d.year, d.month) for d in TAG_MONTHS]

CODEBOOK = {
    "site_posts.csv": {
        "description": ("One row per public bookmark (a user saving a URL) on the synthetic bookmarking site that "
                        "carries at least one candidate brand-name tag, October 2005 - May 2010, as the site's export "
                        "delivers it: the user's tags are in one space-separated string. About 0.4% of rows are exact "
                        "duplicates created by the crawl."),
        "mimics": "Delicious bookmarks crawled by brand-name tag (pp. 29-30)",
        "unit": "bookmark (user x URL x date, with its tags)",
        "key": [],
        "columns": {
            "user_id": "Synthetic user identifier",
            "url_id": "Synthetic identifier of the bookmarked web page (resource); many users can bookmark the same page",
            "saved_date": ("Date the user saved the bookmark", "YYYY-MM-DD"),
            "tags": ("Tags the user attached, separated by spaces, in the user's order and capitalisation; "
                     "brand-name tags look like brand_017, sub-brand tags like brand_017_pro", "text"),
        },
    },
    "site_tag_trends_monthly.csv": {
        "description": ("One row per tag in the site's tag list: number of bookmarks on the whole site (all users, "
                        "all pages, not only brand bookmarks) that carry the tag in each month. Brand-name tags are "
                        "included. Counts are case-insensitive and exclude crawl duplicates."),
        "mimics": "Delicious tag search: historical monthly trend per tag (p. 30)",
        "unit": "tag",
        "key": ["tag"],
        "columns": {"tag": "Tag (lower case)",
                    **{c: ("Site-wide bookmarks with this tag in %s-%s" % (c[2:6], c[7:9]), "count")
                       for c in TREND_COLS}},
    },
    "tag_valence_ratings.csv": {
        "description": ("One row per tag and rater: three independent raters coded every tag used on more than five "
                        "brand bookmarks as positive, neutral or negative."),
        "mimics": "Authors' manual valence coding by three raters (p. 31)",
        "unit": "tag x rater",
        "key": ["tag", "rater_id"],
        "columns": {"tag": "Tag (lower case)", "rater_id": "Rater (R1-R3)",
                    "rating": ("Rater's code", "positive / neutral / negative")},
    },
    "relevance_check_sample.csv": {
        "description": ("One row per sampled bookmark: for every candidate brand, 100 bookmarks (2006-2010) were "
                        "read and coded as related or unrelated to the firm's brand."),
        "mimics": "Authors' manual relevance check of 100 bookmarks per brand (p. 30)",
        "unit": "brand x sampled bookmark",
        "key": ["brand_tag", "sample_no"],
        "columns": {"brand_tag": "Brand-name tag searched", "sample_no": "Position in the sample (1-100)",
                    "url_id": "Bookmarked page (links to site_posts.url_id)",
                    "related": ("Coder judged the bookmark to be about the firm's brand", "1 = related, 0 = unrelated")},
    },
    "brand_firm_map.csv": {
        "description": "One row per candidate corporate brand: the brand's tag, its display label and its firm.",
        "mimics": "Authors' hand-built list of monobrand firms and their corporate brands (p. 29)",
        "unit": "brand",
        "key": ["brand_tag"],
        "columns": {"brand_tag": "Tag used for the brand on the bookmarking site",
                    "brand_label": "Brand name as written in rankings and news (synthetic)",
                    "gvkey": "Synthetic Compustat-style firm key"},
    },
    "firm_header.csv": {
        "description": "One row per candidate firm: identifiers, industry, location, exchange and fiscal year end.",
        "mimics": "Compustat company header (names replaced by synthetic labels)",
        "unit": "firm",
        "key": ["gvkey"],
        "columns": {"gvkey": "Synthetic Compustat-style firm key", "conm": "Synthetic company name",
                    "naics": ("NAICS industry code as reported (usually 6 digits)", "NAICS code"),
                    "loc": ("Country of headquarters", "ISO 3-letter code"),
                    "exchg": ("Stock exchange code", "11 = NYSE, 14 = NASDAQ, 19 = other OTC"),
                    "fyr": ("Fiscal year-end month", "1-12"),
                    "ibtic": "I/B/E/S ticker (missing if not covered by analysts)"},
    },
    "compustat_fundq.csv": {
        "description": ("One row per firm and fiscal quarter, 2004-2010. Fiscal quarters of firms whose fiscal year "
                        "ends in January end one month after calendar quarters."),
        "mimics": "Compustat North America Fundamentals Quarterly",
        "unit": "firm-fiscal quarter",
        "key": ["gvkey", "datadate"],
        "columns": {"gvkey": "Synthetic Compustat-style firm key",
                    "datadate": ("Fiscal quarter end date", "YYYY-MM-DD"),
                    "fyearq": "Fiscal year (Compustat convention)", "fqtr": ("Fiscal quarter", "1-4"),
                    "saleq": ("Net sales", "USD millions"), "atq": ("Total assets", "USD millions"),
                    "ceqq": ("Common (book) equity", "USD millions"),
                    "niq": ("Net income", "USD millions"),
                    "oibdpq": ("Operating income before depreciation (missing when not reported)", "USD millions"),
                    "xsgaq": ("Selling, general and administrative expense", "USD millions"),
                    "epspxq": ("EPS, basic, excluding extraordinary items", "USD per share"),
                    "cshoq": ("Common shares outstanding", "millions"),
                    "prccq": ("Share price at quarter end", "USD")},
    },
    "ccm_link.csv": {
        "description": ("One row per link between a Compustat firm and a CRSP security, valid from linkdt to "
                        "linkenddt (empty = still valid)."),
        "mimics": "CRSP/Compustat Merged link table",
        "unit": "firm-security link period",
        "key": ["gvkey", "permno", "linkdt"],
        "columns": {"gvkey": "Synthetic Compustat-style firm key", "permno": "Synthetic CRSP security key",
                    "linktype": ("Link type", "LC = confirmed, LU = unconfirmed"),
                    "linkprim": ("Primary link marker", "P = primary"),
                    "linkdt": ("First date the link is valid", "YYYY-MM-DD"),
                    "linkenddt": ("Last date the link is valid (empty = ongoing)", "YYYY-MM-DD")},
    },
    "crsp_msf.csv": {
        "description": "One row per security and month, January 2003 - June 2010.",
        "mimics": "CRSP Monthly Stock File",
        "unit": "security-month",
        "key": ["permno", "date"],
        "columns": {"permno": "Synthetic CRSP security key", "date": ("Last trading day of the month", "YYYY-MM-DD"),
                    "ret": ("Holding-period return (missing in a listing month)", "decimal"),
                    "prc": ("Closing price; negative = bid/ask average when no trade", "USD"),
                    "shrout": ("Shares outstanding", "thousands")},
    },
    "ff_factors_monthly.csv": {
        "description": "One row per month: market, size, value and momentum factors and the risk-free rate.",
        "mimics": "Fama-French 3 factors + momentum, Kenneth French's data library (synthetic values)",
        "unit": "month",
        "key": ["yyyymm"],
        "columns": {"yyyymm": ("Month", "YYYYMM"), "mktrf": ("Market return minus risk-free rate", "percent"),
                    "smb": ("Small minus big", "percent"), "hml": ("High minus low book-to-market", "percent"),
                    "mom": ("Momentum (winners minus losers)", "percent"), "rf": ("One-month T-bill rate", "percent")},
    },
    "ibes_detail_eps.csv": {
        "description": "One row per analyst EPS estimate for a fiscal quarter (all revisions kept).",
        "mimics": "I/B/E/S Detail History, quarterly EPS estimates",
        "unit": "analyst estimate",
        "key": ["ticker", "analys", "fpedats", "anndats"],
        "columns": {"ticker": "I/B/E/S ticker (links to firm_header.ibtic)", "analys": "Synthetic analyst code",
                    "fpedats": ("Fiscal period end date being forecast", "YYYY-MM-DD"),
                    "anndats": ("Date the estimate was issued", "YYYY-MM-DD"),
                    "value": ("Forecast EPS", "USD per share")},
    },
    "ibes_actuals_eps.csv": {
        "description": "One row per firm and fiscal quarter: actual EPS on the I/B/E/S basis and its announcement date.",
        "mimics": "I/B/E/S Actuals, quarterly EPS",
        "unit": "firm-fiscal quarter",
        "key": ["ticker", "pends"],
        "columns": {"ticker": "I/B/E/S ticker", "pends": ("Fiscal period end date", "YYYY-MM-DD"),
                    "anndats": ("Earnings announcement date", "YYYY-MM-DD"),
                    "value": ("Actual EPS (I/B/E/S 'street' basis, can differ from Compustat)", "USD per share")},
    },
    "factiva_monthly.csv": {
        "description": "One row per brand and month: articles in major newspapers and journals tagged with the company.",
        "mimics": "Dow Jones Factiva article counts (p. 32)",
        "unit": "brand-month",
        "key": ["brand_tag", "month"],
        "columns": {"brand_tag": "Brand (search target)", "month": ("Calendar month", "YYYY-MM"),
                    "n_articles": ("Number of articles", "count")},
    },
    "blog_search_monthly.csv": {
        "description": "One row per brand and month: blog posts mentioning the brand name, as reported by the search engine.",
        "mimics": "Google Blog Search hit counts (p. 32)",
        "unit": "brand-month",
        "key": ["brand_tag", "month"],
        "columns": {"brand_tag": "Brand (search target)", "month": ("Calendar month", "YYYY-MM"),
                    "n_blog_posts": ("Reported number of blog posts (rounded to 3 significant digits above 1,000)", "count")},
    },
    "brand_ranking.csv": {
        "description": "One row per year and listed brand: the brand's rank in an annual top-100 global brand ranking (only sample candidates shown).",
        "mimics": "Interbrand Best Global Brands, 2006-2009 (p. 32)",
        "unit": "year x ranked brand",
        "key": ["year", "rank"],
        "columns": {"year": "Ranking year", "rank": ("Rank", "1-100"), "brand_label": "Brand name as printed in the ranking"},
    },
    "sdc_ma_deals.csv": {
        "description": "One row per announced acquisition by a candidate firm, 2004-2010.",
        "mimics": "SDC Platinum M&A deals (screen implied by p. 29)",
        "unit": "deal",
        "key": ["deal_id"],
        "columns": {"deal_id": "Synthetic deal identifier", "acquirer_gvkey": "Acquirer's Compustat-style key",
                    "announce_date": ("Announcement date", "YYYY-MM-DD"),
                    "effective_date": ("Completion date (empty if not completed)", "YYYY-MM-DD"),
                    "target_name": "Synthetic target name", "deal_value_musd": ("Transaction value", "USD millions"),
                    "status": ("Deal status", "completed / withdrawn")},
    },
}

DECIMALS = {"ret": 5, "prc": 3, "saleq": 3, "atq": 3, "ceqq": 3, "niq": 3, "oibdpq": 3, "xsgaq": 3,
            "epspxq": 2, "cshoq": 3, "prccq": 2, "mktrf": 2, "smb": 2, "hml": 2, "mom": 2, "rf": 3,
            "value": 2, "deal_value_musd": 1}


def main() -> None:
    r = ms.rng(SEED)
    for name, df in build(r).items():
        dec = {c: d for c, d in DECIMALS.items() if c in df.columns}
        ms.save_csv(df, DATA_DIR, name, decimals=dec or None)
    ms.write_documentation(PAPER_DIR, DATA_DIR, CODEBOOK, TITLE)


if __name__ == "__main__":
    main()
