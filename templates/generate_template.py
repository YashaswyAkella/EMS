"""
Synthetic raw data for:
    <Authors> (<Year>), "<Title>," <Journal>, <Volume>(<Issue>), <pages>.

What the methodology section describes (paraphrased; page/table references to the paper):
    - <Source 1, e.g. Compustat annual fundamentals, 1995-2010>  -> data/fundamentals_annual.csv
    - <Source 2, e.g. a survey of senior marketing managers>     -> data/<file>.csv

Run from anywhere:
    python generate.py
It writes data/*.csv, data/codebook.csv and DATA_DICTIONARY.md next to this file.

HOW TO USE THIS TEMPLATE
    Copy it into papers/<topic>/<paper_folder>/generate.py and replace the example
    below (a small Compustat-style firm-year panel) with the paper's raw sources.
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

TITLE = "Author & Author (Year), Short Title"
SEED = 20270001  # any fixed integer; keeps the data identical on every run
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants taken from the paper (always cite where they come from)
# --------------------------------------------------------------------------- #
N_FIRMS = 120                 # e.g. p. 8: "the final sample contains 120 firms"
YEARS = np.arange(2001, 2011)  # e.g. p. 8: "2001-2010"


def build(r: np.random.Generator) -> dict[str, pd.DataFrame]:
    """Return one DataFrame per raw source file."""
    gvkey = ms.gvkeys(N_FIRMS)
    sic = r.choice([2834, 3571, 3674, 5311, 7372], size=N_FIRMS)

    # Latent firm trait that drives several observed variables. Shared drivers like
    # this create realistic correlations (and endogeneity worth discussing in class).
    capability = r.normal(size=N_FIRMS)

    header = pd.DataFrame({"gvkey": gvkey, "conm": ms.ids("Firm ", N_FIRMS), "sic": sic})

    rows = []
    log_assets = ms.ar1(N_FIRMS, len(YEARS), phi=0.9, sigma=0.15, rng_=r, mu=r.normal(7, 1.2, N_FIRMS))
    for i in range(N_FIRMS):
        for t, fy in enumerate(YEARS):
            at = float(np.exp(log_assets[i, t]))
            sale = at * np.exp(r.normal(-0.1, 0.3))
            xad = sale * ms.logistic(-3.2 + 0.6 * capability[i] + r.normal(0, 0.3))
            rows.append(
                {
                    "gvkey": gvkey[i],
                    "fyear": int(fy),
                    "datadate": f"{fy}-12-31",
                    "at": at,
                    "sale": sale,
                    "xad": xad,
                    "ni": sale * r.normal(0.05 + 0.02 * capability[i], 0.06),
                }
            )
    funda = pd.DataFrame(rows)
    # Raw-data quirk: advertising is often not reported in Compustat (missing, not zero)
    funda = ms.inject_missing(funda, ["xad"], rate=0.25, rng_=r)
    return {"firm_header.csv": header, "fundamentals_annual.csv": funda}


CODEBOOK = {
    "firm_header.csv": {
        "description": "One row per firm: identifiers and industry.",
        "mimics": "Compustat company header (names replaced by synthetic labels)",
        "unit": "firm",
        "key": ["gvkey"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key (links all files)",
            "conm": "Synthetic company label",
            "sic": ("Primary four-digit SIC code", "SIC code"),
        },
    },
    "fundamentals_annual.csv": {
        "description": "One row per firm and fiscal year with accounting items.",
        "mimics": "Compustat North America Fundamentals Annual",
        "unit": "firm-fiscal year",
        "key": ["gvkey", "fyear"],
        "columns": {
            "gvkey": "Synthetic Compustat-style firm key",
            "fyear": "Fiscal year",
            "datadate": ("Fiscal year-end date", "YYYY-MM-DD"),
            "at": ("Total assets", "USD millions"),
            "sale": ("Net sales", "USD millions"),
            "xad": ("Advertising expense (missing when not reported)", "USD millions"),
            "ni": ("Net income", "USD millions"),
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
