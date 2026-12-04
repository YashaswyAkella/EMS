# <Authors> (<Year>): <Short title>

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | <Authors (year). Title of the paper. *Journal, volume*(issue), pages.> https://doi.org/<doi> |
| **Course block** | <Topic, e.g. Marketing Meets Wall Street (Sessions 3–4)> |
| **Paper type** | <Empirical: secondary panel data / Survey / Field experiment / Meta-analysis / Content analysis / Conceptual (operationalisation dataset)> |
| **Unit of analysis in the paper** | <e.g. firm-quarter> |
| **Raw files here** | <n> CSV files, <rows> rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

Paraphrase only, with page and table pointers so readers have to open the paper:

- **Data sources:** … (p. X)
- **Sample frame and period:** … (p. X)
- **Sample construction / filters:** … (p. X)
- **Final sample:** … observations, … units (Table X)
- **Key measures:** see Section 3 below.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/<file>.csv` | <source> | <unit> | <n> |

```mermaid
flowchart LR
  A[raw file 1] --> C[constructed variable]
  B[raw file 2] --> C
  C --> M[(model in the paper)]
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| <construct> | <steps, e.g. "estimate a Fama–French 3-factor model by firm-quarter on daily returns; beta on MKT_RF"> | <p. X, eq. Y> |

## 4. Raw-data quirks you will have to handle

- <e.g. advertising is missing (not zero) when not reported>
- <e.g. fiscal years end in different months; align to calendar quarters>

## 5. How the synthetic data were calibrated

- **Matched to the paper:** <sample size, period, means/SDs from Table X, …>
- **Built-in relationships (direction only):** <e.g. higher satisfaction lowers idiosyncratic risk (H2)>
- **Not matched / simplified:** <what was assumed where the paper is silent>

## 6. Exercises

1. **Read first.** <Which section of the paper to read before touching the data, and what to look for.>
2. **Build the sample.** <Apply the paper's filters; compare your N with the paper's.>
3. **Construct the variables** in Section 3 and reproduce the paper's descriptive table (Table X). Where do you differ, and why might that be?
4. **Estimate the main model** (<equation>) and compare signs with the paper's Table X.
5. **Push further.** <A robustness check, an alternative identification strategy, or an extension>.
6. **Boxes and arrows.** Draw the paper's model and label each box with the column(s) that measure it.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).
