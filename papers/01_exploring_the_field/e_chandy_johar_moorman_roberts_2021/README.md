# Chandy, Johar, Moorman & Roberts (2021): Better Marketing for a Better World

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data behind the editorial's two small analyses (a board survey and a text analysis). They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Chandy, R. K., Johar, G. V., Moorman, C., & Roberts, J. H. (2021). Better marketing for a better world. *Journal of Marketing, 85*(3), 1–9. https://doi.org/10.1177/00222429211003690 |
| **Course block** | Exploring the Field of Marketing Strategy (Sessions 1–2) |
| **Paper type** | Conceptual (operationalisation dataset): an editorial for a special issue. Its only data are a 44-person survey of the journal's Associate Editors and Advisory Board members and a text analysis. Both are reported as a handful of summary numbers. |
| **Source status** | We point to the published article, which is free to read at the DOI. Its web page shows no page numbers, so we give headings, notes and Figure 1 instead. The method and the figures of the text analysis are **not in the article itself**: they are in Web Appendix 2, in the supplement linked near the end of the same page. The authors' accepted manuscript, found in open repositories, has other note numbers, calls Figure 1 "Table 1" and gives some other examples, so use the published article. |
| **Unit of analysis in the paper** | None formally. The survey is analysed per respondent; the text analysis per document (submission, UN report, textbook) and per word. |
| **Raw files here** | 7 CSV files, 199,175 rows in total: 5 files that mimic the editorial's own inputs (198,251 rows), 1 extension file (478 rows) and 1 answer key (446 rows). See [DATA_DICTIONARY.md](DATA_DICTIONARY.md). |

**What this folder is.** The editorial analyses no dataset you could download or reuse. It reports:

- four statistics from a small board survey;
- a count of submissions;
- a short text analysis, with its figures in a web appendix.

The texts behind that analysis cannot be shared: the manuscripts are confidential, and the reports and the textbook are under copyright. This folder is therefore an **operationalisation dataset**. It gives you synthetic raw inputs from which you can rebuild both analyses step by step:

- a survey export;
- a document register;
- document-term counts;
- word vectors standing in for the trained word2vec model;
- a word-class coding sheet.

It also adds one extension the editorial does not carry out: coding the submissions into the editorial's Figure 1 framework. The data are built from a **known** data-generating process. Section 3 below gives one reasonable reading of the pipeline in Web Appendix 2; it comes close to the numbers reported there. Every step the editorial leaves open is listed as an assumption in Section 5.

## 1. What the methodology section says about the data

The editorial has no methodology section. Its data descriptions are scattered across the text, two notes and Web Appendix 2. Where to find them (BMBW stands for "better marketing for a better world"):

| What | Where |
|---|---|
| Board survey; number of submissions | Opening section, before the first heading |
| Text analysis: the corpora and the word comparison | *How can BMBW Topics Be Studied?*, first assumption, with notes 2 and 3 |
| Text analysis: method, misfits and distances | Web Appendix 2 |
| The assumptions behind our comment codes | *How can BMBW Topics Be Studied?*, all five assumptions |
| Quoted survey answers | *How can BMBW Topics Be Studied?*, third assumption (rigor) and fifth (niche journals) |
| The 2×2 framework and the call to study all four cells | Figure 1 and the text around it, in *What Should be the Objectives of Marketing (and Research in Marketing)?*, first assumption |
| Main topics of the special issue | *An Invitation* |
| Web Appendix 1 | Described in *Toward the Center Stage* and *An Invitation* |

Paraphrased:

- **Board survey (opening section):**
  - *Who and when.* The survey was run in February 2021 among the journal's Associate Editors and Advisory Board members. 44 scholars answered.
  - *Questions.* Three questions on a 7-point scale:
    1. the importance of better-world research for the discipline;
    2. how far the discipline has gone in studying such topics;
    3. how well it has studied them.
  - *Results.*
    - Mean importance is 6.34, and more than 60% chose the top score.
    - On the two status questions, more than 80% gave the field 4 or less. The text does not say whether this holds for each question separately or for the two combined.
  - *Caveats.* The authors call the sample select.
  - *Open answers.* Open-ended answers are quoted to illustrate two of the editorial's "assumptions": rigor and niche journals.
- **Submissions (opening section):** the special issue received a record 239 submissions.
- **Text analysis (*How can BMBW Topics Be Studied?*, first assumption; Web Appendix 2):**
  - *Who ran it.* A research assistant ran the analysis for the editors (note 2 and the acknowledgments).
  - *Three corpora:*
    1. the manuscripts submitted to the special issue;
    2. a random sample of 184 reports on the UN Sustainable Development Goals, drawn from the SDG division of the UN Department of Economic and Social Affairs (note 3);
    3. a leading marketing-management textbook, which the editorial abbreviates "K&K" (2011, 14th edition).
  - *Method (Web Appendix 2).*
    - The text was cleaned and pre-processed.
    - A word2vec model represents the 250 most frequent words as 100-dimensional vectors.
    - A principal-components factor analysis of these vectors follows, keeping two factors.
    - k-means clustering is run on the two-factor solution.
  - *Results (Web Appendix 2).* The article itself gives no figures. It only says that the marketing texts and the UN reports hardly overlap.
    - Two clear, non-overlapping clusters. Only four submissions or UN documents fall outside their own cluster.
    - Average intra-cluster distance: .203 for the submissions and .396 for the UN reports.
    - Average inter-cluster distance: .869.
    - Average distance to K&K: .213 from the submissions and .690 from the UN reports.
  - *Qualitative comparison (article; top words in Web Appendix 2).* The three corpora are compared on stakeholders, activities and outcomes:
    - *Stakeholders.* The submissions and K&K centre on consumers, customers and businesses. The UN reports address a wider set, such as governments, women and the environment.
    - *Activities.* The submissions and K&K describe "doing" activities such as branding, designing and pricing. The UN reports favour advocacy and evaluative words such as ensuring, assessing and addressing.
    - *Outcomes.* The submissions and K&K talk of final outcomes such as choice, value and profit. The UN reports talk of intermediate, enabling ones such as publication, education and growth.
- **Figure 1:**
  - *The framework.* A 2×2 that crosses whether marketing is good for the firm with whether it is good for the world, both in the long run. Its cells are Win-Win, Win-Lose, Lose-Win and Lose-Lose, with the firm's side first.
  - *The recommendation.* Research should study all four cells.
  - *Not an analysis.* The editorial codes no documents into Figure 1.
- **Web Appendix 1** lists the articles published in the special issue, not the 239 submissions, by topic, geography and method. The text names the main topics: sustainability and climate, health and well-being, prosocial giving, and economic and social empowerment (*An Invitation*).
- **What the editorial does not say**, in the article or in Web Appendix 2 (all decided by us; see Section 5):
  - *Submissions analysed.* How many of the 239 submissions entered the text analysis. We use all 239.
  - *Vocabulary.* How the 250 words in the factor analysis were drawn from the three corpora, and whether word forms were merged. The note to the table in Web Appendix 2 points to a separate top-250 list for each source, and the table shows only base forms (sale, implement).
  - *Word classes.* How words were sorted into stakeholders, activities and outcomes.
  - *Embedding.* How the word2vec model was trained.
  - *Factors.* Whether factor scores were standardised.
  - *Document positions.* How documents are placed in the two-factor space.
  - *Distances.* Which distance is used, whether an average distance is taken over pairs of documents or to a centroid, and whether "intra-cluster" means within a corpus (our reading) or within a k-means cluster.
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
| `data/term_coding.csv` | Research assistant's coding of words into classes (stakeholder, activity, outcome, …; mostly assumed, see Section 5) | term | 390 |
| `data/submission_coding.csv` | **Extension, not in the editorial:** two coders place each submission in Figure 1 | submission × coder | 478 |
| `data/answer_key_documents.csv` | **Answer key, not raw data:** each document's latent position, planted misfits, the resubmission link, true Figure 1 cell | document | 446 |

```mermaid
flowchart LR
  S[jm_board_survey.csv] -->|complete records| SV[("survey figures")]
  D[documents.csv] -->|drop withdrawn version,<br/>pool chapters| L[document list]
  C[document_term_counts.csv] -->|pool, rank| TOP[top 250 terms]
  V[term_vectors.csv] --> PCA["PCA: 2 factors"]
  TOP --> PCA
  PCA --> POS["document<br/>positions"]
  C --> POS
  L --> POS
  POS --> KM[("clusters, misfits,<br/>distances")]
  T[term_coding.csv] --> WA[("words by class<br/>and corpus")]
  C --> WA
  SC[submission_coding.csv] -->|reconcile| F1[("2 x 2 cell shares<br/>(extension)")]
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

Rows marked *our reading* fill a gap in the editorial; the alternatives are part of Exercise 3.

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Survey sample (n = 44) | Keep `status == "complete"` in `jm_board_survey`. | Opening section |
| Importance of better-world research | Mean of `q1_importance`; share with `q1_importance == 7`. | Opening section |
| Status of the field (Q2, Q3) | Shares with `q2_degree_addressed <= 4` and `q3_effectiveness <= 4`. Also try both and either. | Opening section |
| Number of submissions (239) | Count `corpus == "BMBW submission"` with `submission_status == "submitted"`. | Opening section |
| The 250 most frequent words | Drop the withdrawn version. Sum `count` by `term` over all three corpora and keep the top 250 (*our reading*; Web Appendix 2 points to one list per source, see Section 5). | Web Appendix 2 |
| Two word factors | 1. Pivot `term_vectors` to a terms × 100 matrix and keep the 250 terms.<br>2. Centre each column and run principal components.<br>3. Keep two components and standardise each to unit variance across the 250 words (*our reading*). | Web Appendix 2 |
| Document positions | For each document, take the count-weighted mean of its words' factor scores, using only the 250 words (*our reading*). Pool the 22 textbook chapters into one K&K document first. | Web Appendix 2 |
| Clusters and misfits | 1. Run k-means with k = 2 and many random starts on the 239 submissions (*our reading*: all of them) and 184 UN reports.<br>2. A misfit is a document in the cluster dominated by the other corpus. | Web Appendix 2 |
| Intra-, inter- and K&K distances | Mean pairwise Euclidean distance between documents in factor space (*our reading*):<br>• within submissions;<br>• within UN reports;<br>• between the two corpora;<br>• from each submission, and from each UN report, to the K&K point. | Web Appendix 2 |
| Stakeholders, activities, outcomes | 1. Join `term_coding` to the counts.<br>2. Within each word class, compute each term's share of the class's tokens by corpus.<br>3. List the top terms. | *How can BMBW Topics Be Studied?*, first assumption; Web Appendix 2 |
| Figure 1 cell (extension) | 1. For each dimension (firm, world), compute coder agreement and Cohen's kappa.<br>2. Reconcile the two coders by a rule you state.<br>3. Cross-tabulate the four cells. | Figure 1 |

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
  - Web Appendix 2 only says that the text was cleaned and pre-processed, but the words it lists are base forms, which suggests merging. Whether to merge forms is your call, and it changes which words make the top 250.
- **The textbook arrives as 22 chapters**, but we read the editorial as treating K&K as one document, because it reports one K&K distance per corpus. It does not say so (Section 1).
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
  - Agreement is 85% on the firm dimension and 82% on the world dimension, with kappa .68 and .62.
  - Some codes are `unclear`.
  - The two coders agree on both dimensions for 163 of 239 submissions.

## 5. How the synthetic data were calibrated

The checks below use the files as shipped (seed 20270211) and the canonical pipeline in Section 3.

- **Matched to the editorial, exactly:**
  - *Survey.* n = 44 complete records and mean importance 6.34. For the shares the editorial gives only bounds: more than 60% at 7 (ours: 61.4%) and over 80% at 4 or below (ours: 84.1% on Q2, 81.8% on Q3).
  - *Counts.* 239 submissions and 184 UN reports.
  - *Vectors.* 100-dimensional, with the top 250 words used (Web Appendix 2).
- **Matched to the editorial, approximately (Web Appendix 2):**

  | Statistic | Ours (shipped seed) | 10 generator seeds: mean (range) | Editorial |
  |---|---|---|---|
  | Misfits | 4 | 4 in every seed | 4 |
  | Intra-cluster, submissions | .199 | .193 (.180–.199) | .203 |
  | Intra-cluster, UN reports | .384 | .397 (.374–.466) | .396 |
  | Inter-cluster | .857 | .865 (.829–.891) | .869 |
  | Submissions to K&K | .211 | .225 (.210–.244) | .213 |
  | UN reports to K&K | .703 | .695 (.650–.746) | .690 |

  - *Robustness of the canonical results.* They barely move when you merge word forms, use the top 100, 150 or all 390 words, or keep the withdrawn duplicate. Taking the 250 most frequent words of each source and using their union (333 words) gives .196, .381, .844, .208 and .691, with the same four misfits. Measuring within and between the two k-means clusters instead of the two corpora gives .192, .372 and .866. The results do move when you change the scale or the distance definition: centroid distances are .144, .267 and .792.
  - *Qualitative patterns.* The most frequent words in each class show the contrast the article describes:

    | Word class | Submissions and K&K | UN reports |
    |---|---|---|
    | Stakeholders | consumer, customer, firm, business | environment, country, women, government, people |
    | Activities | marketing, control, product, market, decision, price | support, ensure, guidance, encourage, policy |
    | Outcomes | effect, behavior, sales, value, performance, results | education, growth, engagement, progress, development |

    The article's own example words lean the same way where we have them. Per 1,000 retained words, for instance, *choice* is 2.8 times as frequent in the submissions as in the UN reports, and *education* about half as frequent.
- **Built-in relationships (direction only):**
  - Word frequencies depend on two latent document positions:
    - a marketing-versus-development axis;
    - a people/health-versus-environment/economy axis.

    Submissions and the textbook sit at the marketing end and UN reports at the development end. The textbook sits slightly towards the UN reports.
  - Submissions spread about equally along both factors (SD .11 and .12). UN reports spread mostly along the topic factor (SD .32, against .10 on the first), from health and education goals to ocean, consumption, land and energy goals. The five climate reports happen to sit near the middle.
  - Two submissions written in policy-report language and two UN reports written in plain business language are planted on the other corpus's side. They are the four misfits.
  - Method words are more frequent in submissions, UN boilerplate in UN reports and textbook concepts in the textbook.
- **Assumed (the editorial is silent):**
  - *Survey.*
    - The full answer distributions behind the four statistics.
    - The split of 34 Associate Editors and 10 Advisory Board members.
    - The launch date, the partial and preview records, and the answer anchors.
    - The coding of the open answers. Its codes follow the five assumptions in *How can BMBW Topics Be Studied?*, and the shares are invented.
  - *Documents.*
    - Document lengths, and the methods and regions of submissions (Web Appendix 1 covers only the published articles). The four main submission topics follow *An Invitation*; their shares and the other categories are invented.
    - SDG coverage and publication years of the UN reports, and the textbook's 22 chapters.
  - *Text pipeline.*
    - The vocabulary of 257 lemmas (390 forms) and each word's position.
    - The word classes in `term_coding.csv`. Words that the article or Web Appendix 2 lists have the class given there; all other classes are ours.
    - The most frequent words. They differ from the lists in Web Appendix 2: some of its words (*address*, *publication*) are not in our vocabulary. Our sources also share more words than the real ones. In the appendix, most top UN words are outside the 250 most frequent words of the submissions and of K&K; here all the UN words in the table above are inside.
    - The word vectors. These are a stand-in, not a trained model: two semantic axes plus noise in 100 dimensions. The two factors explain 18% of the variance of the 250 × 100 matrix; the editorial does not report this figure.
    - The steps marked *our reading* in Section 3 (one pooled word list, standardised factor scores, all 239 submissions, document placement, pairwise distances), unmerged word forms, and the textbook as one document.
  - *Extension.* The whole file `submission_coding.csv`, including the true cell shares (about half Win-Win) and the coders' error rates. It is invented to make the framework measurable, not taken from the editorial.

## 6. Exercises

Sections 4 and 5 already print several figures you will reach. Use them to check your code, not as the answer.

1. **Read first.** Read the opening section, the text analysis (*How can BMBW Topics Be Studied?*, first assumption, with notes 2 and 3) and Web Appendix 2.
   - List every number the editorial reports from data.
   - For each, write down the decisions an analyst must make that the text leaves open: which records count, which words, how documents are placed, which distance.
   - Compare your list with Section 1.
2. **Rebuild the survey figures.** Reproduce the four survey statistics of the opening section from `jm_board_survey.csv`.
   - What happens if you keep the partial and preview records?
   - Which reading of the 80% claim did you use, and does the claim survive the others?
   - The authors call the sample select. What can a 44-person, board-only survey tell us about "the field", and what can it not tell us?
3. **Rebuild the text analysis.** Follow Section 3 to get the two factors, the clusters, the misfits and the five distances, then compare them with Web Appendix 2. Change one choice at a time:
   - merging word forms;
   - the size of the vocabulary, and one pooled list versus one list per source (Web Appendix 2);
   - pooling the textbook versus averaging over chapters;
   - standardised versus raw factor scores;
   - pairwise versus centroid distances;
   - counts versus presence weights.

   Tabulate which results survive. Which of the editorial's conclusions depend on choices it does not report?
4. **Interpret the factors.** Which words sit at the extremes of each factor, and what do the factors mean?
   - Reproduce the stakeholder, activity and outcome comparison (*How can BMBW Topics Be Studied?*, first assumption) with `term_coding.csv`. Then look up the article's own example words in their base form: do they lean the same way here? Two of them, *address* and *publication*, are not in our vocabulary.
   - The editorial reads the gap as one of language and of areas of focus. What evidence would separate a difference in language from a difference in topics (the second factor)?
5. **Find the outliers.**
   - Which four documents fall in the other corpus's cluster? Look up their topics and goals in `documents.csv`.
   - Find the withdrawn duplicate by the cosine similarity of word profiles.
   - Check both answers against `answer_key_documents.csv`.
   - Then explain why a count of four misfits says little about overlap when the k-means boundary is drawn from the same data.
6. **Operationalise Figure 1 (extension).** Figure 1 is a framework, not an analysis.
   - Using `submission_coding.csv`, compute agreement and Cohen's kappa for each dimension.
   - Reconcile the two coders and tabulate the four cells.
   - Compare with the true cells in the answer key: how much do coder errors move the Win-Win share?
   - Finally, turn the recommendation to study all four cells into a claim you could test on a sample of published papers, and say what data you would need.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic (seed 20270211, about 1 second); requires `numpy`, `pandas` and a copy of the whole repository, because it imports `common/msdata.py`. It overwrites `data/` and `DATA_DICTIONARY.md`.
