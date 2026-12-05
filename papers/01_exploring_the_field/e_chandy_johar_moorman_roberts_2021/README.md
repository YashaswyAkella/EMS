# Chandy, Johar, Moorman & Roberts (2021): Better Marketing for a Better World

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Chandy, R. K., Johar, G. V., Moorman, C., & Roberts, J. H. (2021). Better marketing for a better world. *Journal of Marketing, 85*(3), 1–9. https://doi.org/10.1177/00222429211003690 |
| **Course block** | Exploring the Field of Marketing Strategy (Sessions 1–2) |
| **Paper type** | Conceptual (operationalisation dataset): an editorial for a special issue. Its only data are a 44-person survey of the journal's editorial board and a text analysis. Both are reported as a handful of summary numbers. |
| **Source status** | Built from the authors' accepted manuscript (full text, open repository copy). We could not open the published version, so page numbers here ("AM p. X") are the manuscript's own and **do not match** the journal's pp. 1–9. We could not open Web Appendices 1 and 2. |
| **Unit of analysis in the paper** | None formally. The survey is analysed per respondent; the text analysis per document (submission, UN report, textbook) and per word. |
| **Raw files here** | 7 CSV files, 199,175 rows in total: 5 files that mimic the editorial's own inputs (198,251 rows), 1 extension file (478 rows) and 1 answer key (446 rows). See [DATA_DICTIONARY.md](DATA_DICTIONARY.md). |

**What this folder is.** The editorial analyses no dataset you could download or reuse. It reports:

- four statistics from a small board survey;
- a count of submissions;
- one footnote of results from a text analysis.

The texts behind that analysis cannot be shared: the manuscripts are confidential, and the reports and the textbook are under copyright. This folder is therefore an **operationalisation dataset**. It gives you synthetic raw inputs from which you can rebuild both analyses step by step:

- a survey export;
- a document register;
- document-term counts;
- word vectors standing in for the trained word2vec model;
- a word-class coding sheet.

It also adds one extension the editorial does not carry out: coding the submissions into the editorial's Table 1 framework. The data are built from a **known** data-generating process. One reasonable reading of the footnote's pipeline (Section 3) reproduces the editorial's reported numbers. Every step the editorial leaves open is listed as an assumption in Section 5.

## 1. What the methodology section says about the data

The editorial has no methodology section. Its data descriptions are scattered across the text and footnotes. Paraphrased, with accepted-manuscript pages:

- **Board survey (AM p. 2):**
  - *Who and when.* The survey was run in February 2021 among the journal's Associate Editors and Advisory Board members. 44 scholars answered.
  - *Questions.* Three questions on a 7-point scale:
    1. the importance of better-world research for the discipline;
    2. how far the discipline has gone in studying such topics;
    3. how well it has studied them.
  - *Results.*
    - Mean importance is 6.34, and more than 60% chose the top score.
    - On the two status questions, more than 80% gave the field 4 or less. The text does not say whether this holds for each question separately or for the two combined.
  - *Caveats.* The authors call the sample select (AM p. 2).
  - *Open answers.* Open-ended answers are quoted to illustrate two of the editorial's "assumptions": rigor (AM p. 13) and mainstream journals (AM p. 15).
- **Submissions (AM p. 3):** the special issue received a record 239 submissions.
- **Text analysis (AM pp. 11–12, fns. 3–5):**
  - *Who ran it.* A research assistant ran the analysis for the editors (fn. 3).
  - *Three corpora:*
    1. the manuscripts submitted to the special issue;
    2. a random sample of 184 reports on the UN Sustainable Development Goals, drawn from the SDG division of the UN Department of Economic and Social Affairs (fn. 4);
    3. a leading marketing-management textbook, which the editorial abbreviates "K&K". The text dates it 2012; the reference list gives 2011, 14th edition.
  - *Method (fn. 5).*
    - The text was cleaned and pre-processed.
    - A word2vec model represents the 250 most frequent words as 100-dimensional vectors.
    - A principal-components factor analysis of these vectors follows, keeping two factors.
    - k-means clustering is run on the two-factor solution.
  - *Results (fn. 5).*
    - Two clear, non-overlapping clusters. Only four submissions or UN documents fall outside their own cluster.
    - Average intra-cluster distance: .203 for the submissions and .396 for the UN reports.
    - Average inter-cluster distance: .869.
    - Average distance to K&K: .213 from the submissions and .690 from the UN reports.
  - *Qualitative comparison (AM pp. 11–12; Web Appendix 2).* The three corpora are compared on stakeholders, activities and outcomes:
    - *Stakeholders.* The submissions and K&K centre on consumers, customers and businesses. The UN reports address a wider set, such as governments, women and the environment.
    - *Activities.* The submissions and K&K describe "doing" activities such as decisions, control and price. The UN reports favour advocacy and evaluative words such as enabling, encouraging and guidance.
    - *Outcomes.* The submissions and K&K talk of final outcomes such as effects, value and results. The UN reports talk of intermediate, enabling ones such as engagement, education and growth.
- **Table 1 (AM pp. 9–10):**
  - *The framework.* A 2×2 that crosses whether marketing is good for the marketer with whether it is good for society, both in the long run. Its cells are Win-Win, Win-Lose, Lose-Win and Lose-Lose.
  - *The recommendation.* Research should study all four cells (AM p. 10).
  - *Not an analysis.* The editorial codes no documents into Table 1.
- **Web Appendix 1** lists the special-issue papers by topic, geography and method (AM pp. 7, 14, 16). We could not open it. The text names the main topics: sustainability and climate, poverty and development, health, and prosocial giving (AM p. 16).
- **What the editorial does not say** (all decided by us; see Section 5):
  - *Vocabulary.* Which corpus defines the 250 most frequent words, and whether word forms were merged.
  - *Embedding.* How the word2vec model was trained.
  - *Factors.* Whether factor scores were standardised.
  - *Document positions.* How documents are placed in the two-factor space.
  - *Distances.* Which distance is used, and whether an average distance is taken over pairs of documents or to a centroid.
  - *Textbook.* Whether K&K is one document.
  - *Misfits.* How the four misfits split between corpora.
  - *Status questions.* How the 80% figure combines the two status questions.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/jm_board_survey.csv` | Survey platform export (wording paraphrased; open answers coded, text not shipped) | response record | 47 |
| `data/documents.csv` | Document register: submission-system export, UN publication list, textbook chapters | document | 446 |
| `data/document_term_counts.csv` | Document-term matrix after cleaning (long format, 390 retained word forms) | document × term | 158,368 |
| `data/term_vectors.csv` | word2vec output, 100 dimensions (long format; a stand-in, see Section 5) | term × dimension | 39,000 |
| `data/term_coding.csv` | Research assistant's coding of words into classes (stakeholder, activity, outcome, …) | term | 390 |
| `data/submission_coding.csv` | **Extension, not in the editorial:** two coders place each submission in Table 1 | submission × coder | 478 |
| `data/answer_key_documents.csv` | **Answer key, not raw data:** each document's latent position, planted misfits, the resubmission link, true Table 1 cell | document | 446 |

```mermaid
flowchart LR
  S[jm_board_survey.csv] -->|keep complete records| SV[("survey figures, AM p. 2")]
  D[documents.csv] -->|drop withdrawn version, pool textbook chapters| L[document list]
  C[document_term_counts.csv] -->|pool counts, rank| TOP[250 most frequent terms]
  V[term_vectors.csv] --> PCA["PCA of 250 x 100 word vectors: 2 factors"]
  TOP --> PCA
  PCA --> POS["document position = count-weighted mean of word factor scores"]
  C --> POS
  L --> POS
  POS --> KM[("k-means k = 2, misfits and distances, fn. 5")]
  T[term_coding.csv] --> WA[("stakeholder, activity, outcome words by corpus, AM pp. 11-12")]
  C --> WA
  SC[submission_coding.csv] -->|agreement, reconcile| T1[("Table 1 cell shares, extension")]
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

Rows marked *our reading* fill a gap in the editorial; the alternatives are part of Exercise 3.

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Survey sample (n = 44) | Keep `status == "complete"` in `jm_board_survey`. | AM p. 2 |
| Importance of better-world research | Mean of `q1_importance`; share with `q1_importance == 7`. | AM p. 2 |
| Status of the field (Q2, Q3) | Shares with `q2_degree_addressed <= 4` and `q3_effectiveness <= 4`. Also try both and either. | AM p. 2 |
| Number of submissions (239) | Count `corpus == "BMBW submission"` with `submission_status == "submitted"`. | AM p. 3 |
| The 250 most frequent words | Drop the withdrawn version. Sum `count` by `term` over all three corpora and keep the top 250 (*our reading*). | fn. 5 |
| Two word factors | 1. Pivot `term_vectors` to a terms × 100 matrix and keep the 250 terms.<br>2. Centre each column and run principal components.<br>3. Keep two components and standardise each to unit variance across the 250 words (*our reading*). | fn. 5 |
| Document positions | For each document, take the count-weighted mean of its words' factor scores, using only the 250 words (*our reading*). Pool the 22 textbook chapters into one K&K document first. | fn. 5 |
| Clusters and misfits | 1. Run k-means with k = 2 and many random starts on the 239 submissions and 184 UN reports.<br>2. A misfit is a document in the cluster dominated by the other corpus. | fn. 5 |
| Intra-, inter- and K&K distances | Mean pairwise Euclidean distance between documents in factor space (*our reading*):<br>• within submissions;<br>• within UN reports;<br>• between the two corpora;<br>• from each submission, and from each UN report, to the K&K point. | fn. 5 |
| Stakeholders, activities, outcomes | 1. Join `term_coding` to the counts.<br>2. Within each word class, compute each term's share of the class's tokens by corpus.<br>3. List the top terms. | AM pp. 11–12; Web Appendix 2 |
| Table 1 cell (extension) | 1. For each dimension (marketer, society), compute coder agreement and Cohen's kappa.<br>2. Reconcile the two coders by a rule you state.<br>3. Cross-tabulate the four cells. | AM pp. 9–10, Table 1 |

## 4. Raw-data quirks you will have to handle

- **The survey export has 47 records, not 44.**
  - 44 are complete.
  - 2 are partial: the respondent stopped after the first question, so Q2 and Q3 are blank.
  - 1 is the administrator's preview run, dated before the launch.

  Keep everything and the mean importance falls to 6.30, with 59.6% at 7. The editorial's 60% claim then fails.
- **The 80% claim has several readings.** In the complete records:

  | Reading | Share at 4 or below |
  |---|---|
  | Q2 alone | 84.1% |
  | Q3 alone | 81.8% |
  | Both questions | 77.3% |
  | Either question | 88.6% |

  Only some readings pass 80%.
- **The submission export lists 240 manuscripts.** One was withdrawn and later resubmitted under a new number. The withdrawn version is still listed (`submission_status = "withdrawn"`), and its word counts are almost identical to its twin's. Drop it to get 239.
- **Terms are word forms, not lemmas.**
  - Singular and plural are separate rows (consumer, consumers), and so are American and British spellings (behavior, behaviour; program, programme; organization, organisation; mobilize, mobilise).
  - UN reports mostly use British spelling. The textbook never does.
  - Footnote 5 only says that the text was cleaned and pre-processed. Whether to merge forms is your call, and it changes which words make the top 250.
- **The textbook arrives as 22 chapters**, but the editorial treats K&K as one document.
  - Pooling the chapters gives the canonical K&K distances.
  - Averaging distances over chapters raises the submission–K&K distance from .211 to .233.
  - The last two chapters lean towards society-oriented language.
- **UN reports differ widely in length**, from 4 to about 200 pages. Short reports have noisy word profiles. Reports that cover several goals have a blank `sdg_goal` and `sdg_scope = "several goals"`.
- **The count file keeps only the 390 most common word forms.**
  - `n_tokens_clean` counts all tokens after cleaning, so shares computed from the count file are shares of the retained vocabulary.
  - Nearly every retained word appears in nearly every document. Presence/absence (binary) weights therefore carry almost no signal: the clusters collapse.
- **Factor signs and scales are arbitrary.**
  - Your factor 1 may point the opposite way from ours; distances do not change.
  - The scale does matter. With raw rather than standardised factor scores, the inter-cluster distance is 1.23 instead of .86.
  - The editorial reports distances without units, so you cannot tell which scale it used.
- **Two coders, imperfect agreement (extension file).**
  - Agreement is 85% on the marketer dimension and 82% on the society dimension, with kappa .68 and .62.
  - Some codes are `unclear`.
  - The two coders agree on both dimensions for 163 of 239 submissions.

## 5. How the synthetic data were calibrated

The checks below use the files as shipped (seed 20270211) and the canonical pipeline in Section 3.

- **Matched to the editorial, exactly:**
  - *Survey.* n = 44 complete records; mean importance 6.34; 61.4% at 7. At 4 or below: 84.1% on Q2 and 81.8% on Q3 (AM p. 2).
  - *Counts.* 239 submissions (AM p. 3) and 184 UN reports (AM p. 11).
  - *Vectors.* 100-dimensional, with the top 250 words used (fn. 5).
- **Matched to the editorial, approximately (fn. 5):**

  | Statistic | Ours (shipped seed) | 10 generator seeds: mean (range) | Editorial |
  |---|---|---|---|
  | Misfits | 4 | 4 in every seed | 4 |
  | Intra-cluster, submissions | .199 | .193 (.180–.199) | .203 |
  | Intra-cluster, UN reports | .384 | .397 (.374–.466) | .396 |
  | Inter-cluster | .857 | .865 (.829–.891) | .869 |
  | Submissions to K&K | .211 | .225 (.210–.244) | .213 |
  | UN reports to K&K | .703 | .695 (.650–.746) | .690 |

  - *Robustness of the canonical results.* They barely move when you merge word forms, use the top 100, 150 or all 390 words, or keep the withdrawn duplicate. They do move when you change the scale or the distance definition: centroid distances are .144, .267 and .792.
  - *Qualitative patterns (AM pp. 11–12).* The top words in each class follow the editorial's examples:

    | Word class | Submissions and K&K | UN reports |
    |---|---|---|
    | Stakeholders | consumer, customer, firm/business | environment, country, women, government |
    | Activities | marketing, control, product, decision, price | support, ensure, guidance, encourage, policy |
    | Outcomes | effect, behavior, sales, results, value | education, access, growth, engagement, progress |
- **Built-in relationships (direction only):**
  - Word frequencies depend on two latent document positions:
    - a marketing-versus-development axis;
    - a people/health-versus-environment/economy axis.

    Submissions and the textbook sit at the marketing end and UN reports at the development end. The textbook sits slightly towards the UN reports.
  - Submissions spread about equally along both factors (SD .11 and .12). UN reports spread mostly along the topic factor (SD .32, against .10 on the first), from health goals to climate and ocean goals.
  - Two submissions written in policy-report language and two UN reports written in plain business language are planted on the other corpus's side. They are the four misfits.
  - Method words are more frequent in submissions, UN boilerplate in UN reports and textbook concepts in the textbook.
- **Assumed (the editorial is silent):**
  - *Survey.*
    - The full answer distributions behind the four statistics.
    - The split of 34 Associate Editors and 10 Advisory Board members.
    - The launch date, the partial and preview records, and the answer anchors.
    - The coding of the open answers. Its codes follow the editorial's "assumptions" (AM pp. 11–15), and the shares are invented.
  - *Documents.*
    - Document lengths, and the methods and regions of submissions (Web Appendix 1 was not available). The four main submission topics follow AM p. 16; their shares and the other categories are invented.
    - SDG coverage and publication years of the UN reports, and the textbook's 22 chapters.
  - *Text pipeline.*
    - The vocabulary of about 280 lemmas (390 forms) and each word's position.
    - The word vectors. These are a stand-in, not a trained model: two semantic axes plus noise in 100 dimensions. The two factors explain 18% of the variance of the 250 × 100 matrix; the editorial does not report this figure.
    - The document placement and distance definitions in Section 3.
  - *Extension.* The whole Table 1 file, including the true cell shares (about half Win-Win) and the coders' error rates. It is invented to make the framework measurable, not taken from the editorial.

## 6. Exercises

1. **Read first.** Read AM pp. 1–3 and pp. 11–12 with footnotes 3–5.
   - List every number the editorial reports from data.
   - For each, write down the decisions an analyst must make that the text leaves open: which records count, which words, how documents are placed, which distance.
   - Compare your list with Section 1.
2. **Rebuild the survey figures.** Reproduce the four survey statistics on AM p. 2 from `jm_board_survey.csv`.
   - What happens if you keep the partial and preview records?
   - Which reading of the 80% claim did you use, and does the claim survive the others?
   - The authors call the sample select (AM p. 2). What can a 44-person, board-only survey tell us about "the field", and what can it not tell us?
3. **Rebuild footnote 5.** Follow Section 3 to get the two factors, the clusters, the misfits and the five distances, then compare them with fn. 5. Change one choice at a time:
   - merging word forms;
   - the size of the vocabulary;
   - pooling the textbook versus averaging over chapters;
   - standardised versus raw factor scores;
   - pairwise versus centroid distances;
   - counts versus presence weights.

   Tabulate which results survive. Which of the editorial's conclusions depend on choices it does not report?
4. **Interpret the factors.** Which words sit at the extremes of each factor, and what do the factors mean?
   - Reproduce the stakeholder, activity and outcome comparison (AM pp. 11–12) with `term_coding.csv`.
   - The editorial reads the gap as a difference in language. What evidence would separate a difference in language from a difference in topics (the second factor)?
5. **Find the outliers.**
   - Which four documents fall in the other corpus's cluster? Look up their topics and goals in `documents.csv`.
   - Find the withdrawn duplicate by the cosine similarity of word profiles.
   - Check both answers against `answer_key_documents.csv`.
   - Then explain why a count of four misfits says little about overlap when the k-means boundary is drawn from the same data.
6. **Operationalise Table 1 (extension).** Table 1 (AM pp. 9–10) is a framework, not an analysis.
   - Using `submission_coding.csv`, compute agreement and Cohen's kappa for each dimension.
   - Reconcile the two coders and tabulate the four cells.
   - Compare with the true cells in the answer key: how much do coder errors move the Win-Win share?
   - Finally, turn the recommendation to study all four cells (AM p. 10) into a claim you could test on a sample of published papers, and say what data you would need.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic (seed 20270211, about 1 second); requires `numpy` and `pandas` (see the repository root).
