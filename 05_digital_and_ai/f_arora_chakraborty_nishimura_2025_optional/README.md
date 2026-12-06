# Arora, Chakraborty & Nishimura (2025): AI–Human Hybrids for Marketing Research

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Arora, N., Chakraborty, I., & Nishimura, Y. (2025). AI–human hybrids for marketing research: Leveraging large language models (LLMs) as collaborators. *Journal of Marketing, 89*(2), 43–70. https://doi.org/10.1177/00222429241276529 |
| **Course block** | Digital and AI-Enabled Strategies (Sessions 9–10, optional reading) |
| **Paper type** | Empirical: qualitative interviews (Study 1) and a concept-test survey (Study 2), each re-run with LLM-generated respondents |
| **Unit of analysis in the paper** | Study 1: answer (participant × guide question) and rater × answer; Study 2: respondent or synthetic persona × survey item |
| **Raw files here** | 13 CSV files, 32,554 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

Paraphrase only, with page and table pointers so readers have to open the paper:

- **Data sources:**
  - **Study 1** starts from day 1 of a five-day online in-depth interview study about Friendsgiving that a food company ran in 2019 (p. 50).
    - The interviews are re-run four times, with the LLM taking over the respondents, the sample selection and/or the moderation (Table 5, p. 50; Tables 6–8, pp. 51–52).
    - Outputs are scored on text metrics (pp. 51–52) and rated by Prolific participants (pp. 52–53, Tables 9–10).
    - They are also analysed by human analysts and by the LLM, and expert judges compare the results (pp. 54–56, Figure 3, Tables 11–13).
  - **Study 2** takes the partner company's 2019 online concept test of a refrigerated dog food (pp. 57–58).
    - An LLM answers the same questions for personas copied from the respondents' profiles (Table 14, p. 58), through the pipeline of Figure 1 (p. 47).
    - It runs zero-shot, then with two ways of adding context: earlier answers and retrieval from interview transcripts (pp. 62–64; Figure 2, p. 48).
- **Sample frame and period:**
  - Interviews: 2019 (p. 50).
  - Prolific evaluation: November 2024, US adults with at least high school, balanced on gender, approval rate of 90% or more (p. 52).
  - Survey: 2019, US dog owners (pp. 57–58); the persona prompt dates it to August 2019 (Table 14).
- **Sample construction / filters:**
  - Study 1 evaluations use five guide questions (Table 9, p. 53) and the best-performing hybrid against the human data (pp. 52–55).
  - Raters failing the attention check are removed (fn. 3, p. 53).
  - Study 2 screens on dog ownership, responsibility for pet-food shopping and interest in the concept. Respondents then pick a package and evaluate two product versions (p. 58).
  - The comparisons focus on one package × version cell (Figures 5–10, pp. 59–64).
- **Final sample:**
  - Study 1: 23 interviewees (p. 54), 10 LLM-proposed personas (p. 51), and 992 evaluations by 248 raters (Table 10, p. 53).
  - Study 2: 605 completes split across the two packages (pp. 58–59, Table 15). The synthetic personas are built from these respondents' characteristics (p. 59).
- **Key measures:** see Section 3 below.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/s1_discussion_guide.csv` | Discussion-guide metadata (topics paraphrased) | guide question | 15 |
| `data/s1_interview_participants.csv` | Roster of interviewees and LLM personas in the five conditions | participant × condition | 89 |
| `data/s1_interview_turns.csv` | Turn index of the transcripts with the LLM moderator's score log | participant × guide question × turn | 1,600 |
| `data/s1_interview_sentences.csv` | Sentence-split transcripts (text statistics, idea code, stand-in embedding) and analysts' highlight sheets | sentence | 7,821 |
| `data/s1_prolific_raters.csv` | Prolific participant export | rater | 250 |
| `data/s1_prolific_ratings.csv` | Evaluation survey export, long format | rater × answer shown | 1,000 |
| `data/s1_analysis_themes.csv` | Analysts' theme lists after manual matching | analysis question × bin × theme | 86 |
| `data/s1_judge_summaries.csv` | Expert-judge evaluation sheet | analysis question × bin | 20 |
| `data/s2_human_survey.csv` | Online-survey export (wide), incl. screen-outs and break-offs | survey respondent | 794 |
| `data/s2_personas.csv` | Persona table of the synthetic-respondent pipeline | persona | 605 |
| `data/s2_llm_calls.csv` | Request/response log of the LLM pipeline | API call | 20,024 |
| `data/s2_rag_chunks.csv` | Chunk table of the retrieval knowledge base | transcript chunk | 170 |
| `data/s2_answer_codes.csv` | Data map: value labels of the questionnaire and the LLM prompt | instrument × question × code | 80 |

```mermaid
flowchart LR
  P["data/s1_interview_participants.csv"] --> D["answer documents (participant x question)"]
  T["data/s1_interview_turns.csv"] --> D
  S["data/s1_interview_sentences.csv"] --> D
  G["data/s1_discussion_guide.csv"] --> D
  D --> Q["readability, density, similarity (pp. 51-52)"]
  D --> L["answer length"]
  RA["data/s1_prolific_raters.csv"] --> M1[("mixed model (Table 10)")]
  RT["data/s1_prolific_ratings.csv"] --> M1
  L --> M1
  S --> H["highlight counts and cosine (p. 55)"]
  TH["data/s1_analysis_themes.csv"] --> T12["theme recovery (Table 12)"]
  JS["data/s1_judge_summaries.csv"] --> T13["best summary (Table 13)"]
  HS["data/s2_human_survey.csv"] --> HC["human answers, focal cell"]
  LC["data/s2_llm_calls.csv"] --> SA["parsed synthetic answers"]
  AC["data/s2_answer_codes.csv"] --> SA
  PE["data/s2_personas.csv"] --> SA
  RC["data/s2_rag_chunks.csv"] -.-> SA
  HC --> F[("Figures 5-10, Table 16")]
  SA --> F
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Interview condition (who does what) | Use `condition`, `respondent`, `sample_selected_by` and `moderator` in `s1_interview_participants.csv`. Hybrids 1 and 3 copy human profiles via `profile_source_id`. | Table 5, p. 50 |
| Answer document | Join sentences to turns on `turn_id`, then aggregate by `participant_id` × `guide_q`, using all turns (the guide answer plus probes). | pp. 51–52 |
| Readability (SMOG, Fog, Flesch–Kincaid grade) | Per document, sum `n_words`, `n_syllables` and `n_polysyllables` and count sentences, then apply the standard formulas. | pp. 51–52, fn. 2 |
| Information density | Number of distinct `idea_code` per document, excluding `none`. This stands in for unique tokens per document. | p. 52 |
| Similarity to human data | Average `emb_1`–`emb_16` per document and compare each hybrid with the human documents question by question (centroid distance, or project to 2-D). | p. 52 |
| LLM moderator quality index and probe rule | Mean of the four `mod_*` scores for a turn. The next turn is a probe when the mean is below 80. | p. 51, Table 8 |
| LLM-generated (dummy) | `respondent == "llm"` of the participant whose answer was shown. | Table 10, p. 53 |
| Answer length | Total `n_words` of the whole answer (all turns) of `participant_id` × `guide_q`, taken from the sentence file. | Table 10 |
| Evaluation scores | `clarity`, `relevance`, `depth` and `insightfulness` (1–5) after dropping raters with `attention_check == "fail"`. | pp. 52–53 |
| Highlight overlap | Within the ten tasks (5 questions × all-human or hybrid 3 data), count `hl_human_analyst` and `hl_llm_analyst`, then take the cosine similarity of the embeddings of the two sets. | p. 55 |
| Theme recovery and new themes | Per `analysis_q` and bin: themes shared with `HH` ÷ themes in `HH`, and themes not in `HH` ÷ themes in `HH`. | Table 12, p. 56 |
| Best summary | `chosen_best`, `bin` and `display_position` by question. | Table 13, p. 56 |
| Human benchmark | `status == "complete"` in `s2_human_survey.csv`; focal cell `package_pref == "sliceable_roll"`, columns `hg_*`. | pp. 58–59 |
| Synthetic answers | Keep `passed_validation == 1` in `s2_llm_calls.csv`, parse the code from `raw_reply`, map frequency codes from prompt order to questionnaire order, and pivot to persona × item. | Figure 1, p. 47; Table 14, p. 58 |
| Mean, heterogeneity and consistency recovery | Over the seven attitude items: absolute differences in means (or between persona twins), in SDs, and in the 21 inter-item correlations, for each LLM condition. | Table 16, p. 62; Figures 9–10 |

## 4. Raw-data quirks you will have to handle

**Interview files (Study 1)**

- Interview text is not included. Each sentence carries word, syllable and polysyllable counts, a content code and a 16-dimensional stand-in embedding.
- An answer spans several rows (sentences) and, when probed, several turns.
- Some guide questions were asked only to hosts or only to attendees (`asked_to`). Hybrids 2 and 4 have 10 participants each instead of 23.
- `hl_*` columns are empty outside the ten analysis tasks, which is not the same as 0.

**Prolific ratings (Study 1)**

- Answer length is not in the ratings file. Build it from the sentence file.
- Two raters failed the attention check and answered at random, so drop their eight rows.
- Table 10 prints a standard error for the clarity length coefficient that is out of line with the other columns.
- Table 10 also prints a per-word insightfulness effect that would move ratings by more than a scale point for answers a few hundred words long. Here it is set to a smaller value (Section 5).

**Analysis files (Study 1)**

- `analysis_q` 1–5 ("Questions 1–5" in Tables 12–13) is mapped to guide questions 3, 13, 14, 6 and 10. This mapping is assumed.
- With whole numbers of themes, the printed recovery and new-theme percentages for Questions 4 and 5 in Table 12 cannot all hold.

**Survey file (Study 2)**

- `s2_human_survey.csv` contains screen-outs and break-offs. Keep `status == "complete"`.
- Every complete answers both product versions in wide format (`fr_*`, `hg_*`). Break-offs answered only part of their first version.
- Questionnaire codes run 1 = most favourable ("strongly agree", "definitely would buy"). Figures 6, 7 and 9 plot 5 = agree, so recode as 6 − code.

**LLM log and personas (Study 2)**

- `raw_reply` is free text. Valid replies look like `2`, `2.`, `Answer: 2` or `I would choose 2.`. Invalid replies (words, hedges such as `2 or 3`, refusals) were re-asked (`attempt` 2–3).
- Exactly one valid reply exists per persona × condition × version × question.
- The frequency options were shuffled in the prompt (Table 14). A reply code refers to the prompt's order, so map it through `s2_answer_codes.csv` (`llm_prompt` → label → `questionnaire`).
- LLM2 and LLM3 were run for the focal cell only.
- `persona_id` order does not follow `resp_id`. Link twins with `s2_personas.source_resp_id`.

## 5. How the synthetic data were calibrated

- **Matched to the paper:**
  - **Study 1 design:** 23 human interviewees (p. 54); 10 LLM-proposed personas (p. 51); the probe threshold of 80 on the average of four 0–100 scores (p. 51, Table 8).
  - **Prolific sample:** 250 raters with four answers each (two human, two LLM), two of whom fail the attention check, in November 2024 (pp. 52–53, fn. 3).
  - **Table 10:** the intercepts and LLM coefficients (p. 53).
  - **Highlights:** 35 vs. 19 sentences per task, with similarity near .78 (p. 55).
  - **Tables 12–13:** the column means of Table 12 and the judges' picks and positions in Table 13 (p. 56).
  - **Study 2 sample:** 605 completes split 304/301 and every Table 15 percentage (pp. 58–59).
  - **Focal-cell figures:**
    - the means of Figures 5, 6 and 9A, with SDs taken from their ±1 SE bars (pp. 59–63);
    - the bar counts of Figures 7–8, read off the charts (pp. 61–62);
    - the human and LLM2 correlation matrices of Figure 10 (p. 64).
- **Built-in relationships (direction only):**
  - LLM-written answers are longer and harder to read, and hybrid 3 is the densest and the closest to the human data (pp. 51–52).
  - LLM answers are rated higher on depth and insightfulness but not on clarity or relevance (Table 10).
  - The LLM analyst highlights fewer sentences (p. 55).
  - Zero-shot synthetic answers are less dispersed and match the human mean on only some attitudes and frequency bins (pp. 59–62).
  - Context helps heterogeneity and correlations but not bias (Table 16, pp. 62–65).
- **Not matched / simplified:**
  - **Text:** transcripts are reduced to sentence statistics, idea codes and stand-in embeddings (assumed).
  - **Other design details, all assumed:**
    - guide length, host/attendee splits, the human probe rate, hybrid 4 reusing the hybrid-2 personas;
    - rater age and education, answer anchors, income and education schemes;
    - screen-out counts, run dates, and three of the four package × version cells.
  - **LLM2/LLM3 items 4–7:** means and SDs are assumed, chosen so that the seven-item heterogeneity gap equals Table 16.
  - **Table 10 insightfulness length effect:** set to .002 rather than the printed .007 (assumed).
  - **Table 12:** the Question 4/5 recovery rows are treated as transposed (assumed).
  - **LLM3 correlations:** targets sit halfway between Figure 10's LLM3 matrix and the human matrix (assumed), because the printed matrices alone do not reproduce Table 16's correlation ranking.
  - **Table 16 bias:** read as an average absolute difference between persona twins (assumed).
  - **Less noise than real data:** focal-cell answers are allocated exactly to the figure shares, and rating noise is made orthogonal to the Table 10 regressors.

## 6. Exercises

1. **Read first.** Read pp. 49–52 (Tables 5–8) and pp. 57–58 (Table 14).
   - For each interview condition, write down who wrote the guide, chose the sample, answered and moderated, and find the columns that encode each role.
   - For the survey, list the questions, scales and coding direction.
2. **Build the sample.**
   - From `s2_human_survey.csv`, apply the screener logic of p. 58, keep the completes, and reproduce Table 15 (p. 59) and the package split.
   - Then parse `s2_llm_calls.csv`: keep valid replies, check uniqueness, and map the frequency codes (Table 14).
   - How many calls needed a second attempt?
3. **Construct the variables and reproduce Figures 5–8 (pp. 59–62).** Do this for the focal cell.
   - Compare human and LLM1 means and SDs, and recode the attitudes as the figures do.
   - Rebuild Figures 7 and 8 and run the chi-square test on frequency.
   - Can you get p < .05 for the purchase-likelihood gap stated on p. 60? Try a Welch test, a paired test using persona twins, and a variance test. Then explain what the ±1 SE bars of Figure 5 imply.
4. **Estimate the main model (Table 10, p. 53).**
   - Compute answer length from the sentence file and merge it with ratings and rater demographics.
   - Drop failed attention checks and fit one linear mixed model per dimension, with random effects for question and rater.
   - Compare signs and significance with Table 10. What happens to the LLM effect on depth if you drop the length control?
5. **Push further.**
   - (a) Compute Table 16 (p. 62) for LLM1–3, with bias measured two ways: difference of means, and the average absolute difference between persona twins. Which reproduces the printed level?
   - (b) Compare your heterogeneity and correlation metrics with what the error bars of Figure 6 and the printed Figure 10 matrices imply.
   - (c) Rebuild Table 12 from `s1_analysis_themes.csv` and show which printed cells cannot all hold.
   - (d) Compute the highlight cosine on p. 55 three ways (best match, all pairs, centroids).
6. **Boxes and arrows.** Draw the Figure 1 pipeline (p. 47) and the Figure 3 assessment design (p. 54), and label each box with the file and column(s) that record it.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).
