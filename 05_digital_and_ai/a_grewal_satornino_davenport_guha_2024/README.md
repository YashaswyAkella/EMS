# Grewal, Satornino, Davenport & Guha (2024): How generative AI is shaping the future of marketing

> ⚠️ **Synthetic teaching data.** These files mimic the *structure* of the raw data described in the paper's methodology section. They are not the authors' data, contain no real firms, people or brands, and results from them are not a replication. Do not cite them as evidence.

| | |
|---|---|
| **Reference** | Grewal, D., Satornino, C. B., Davenport, T., & Guha, A. (2025). How generative AI is shaping the future of marketing. *Journal of the Academy of Marketing Science, 53*, 702–722 (published online 14 December 2024). https://doi.org/10.1007/s11747-024-01064-3 |
| **Course block** | Digital and AI-Enabled Strategies (Sessions 9–10) |
| **Paper type** | Conceptual (operationalisation dataset) |
| **Unit of analysis in the paper** | None: the paper analyses no data. Its framework classifies a Gen AI *solution*, meaning a tool applied to a marketing task, by its input and by the level of human augmentation of its output. The units in this folder are the firm, the Gen AI use case, the individual output and the A/B-test arm. |
| **Raw files here** | 6 CSV files, 33,898 rows in total (see [DATA_DICTIONARY.md](DATA_DICTIONARY.md)) |

## 1. What the methodology section says about the data

**This paper contains no dataset.** It has no methodology section in the usual sense, even though the first page carries an "Original Empirical Research" label (p. 702). The files here are therefore an **operationalisation dataset**: the raw records a researcher would need to *test* the paper's framework and propositions. Everything in them that is not tied to a page below is an assumption (see Section 5).

What the paper's argument rests on (paraphrased; read the pages):

- **Data sources:** three inputs, none analysed statistically.
  - A survey of more than 300 chief data officers about Gen AI adoption, conducted by researchers the authors partnered with for an industry report (p. 703). The paper quotes a few shares from it (p. 703).
  - Qualitative interviews: those from the survey plus 10 more senior executives (p. 706, footnote 2). Table 2 (pp. 708–709) condenses them into profiles with the benefits, concerns and implementation choices each executive raised.
  - A targeted literature review, summarised in Table 3 (p. 712).
- **Sample frame and period:** not applicable. Table 2 marks each executive as coming from a large or a small firm (note to Table 2, p. 709).
- **Sample construction / filters:** none.
- **Final sample:** none. Table 2 lists 14 executive profiles, 4 of them from the survey interviews.
- **What the framework says should be measured:**
  - Two strategic choices, each a continuum: how customised the input is (general → custom) and how much human augmentation sits between the model and the end user (pp. 705, 710, 713–714).
  - Four trade-off outcomes per quadrant: privacy risk, speed, accuracy, cost (Fig. 2, p. 714; pp. 714–715).
  - The antecedents named in propositions P1–P5 (p. 713).
  - The consequences of choosing a misaligned tool (p. 703).
  - The limitations discussed on pp. 715–716 and the research questions in Table 4 (p. 717).
- **Key measures:** see Section 3 below.

## 2. The raw data in this folder

| File | Mimics | One row is | Rows |
|---|---|---|---|
| `data/firm_survey.csv` | Executive survey of chief data officers on Gen AI adoption | survey response (8 firms answered twice) | 328 |
| `data/task_catalogue.csv` | Task taxonomy of an AI governance office | Gen AI marketing task | 19 |
| `data/use_case_register.csv` | AI use-case inventory, merged with a 12-month follow-up survey | Gen AI use case | 1,128 |
| `data/task_assessment_items.csv` | Key-informant survey of use-case owners (item-level export) | use case (owner's ratings) | 1,036 |
| `data/output_audit_log.csv` | Governance audit sample joined to platform logs | individual Gen AI output | 30,898 |
| `data/creative_ab_tests.csv` | Advertising-platform experiment report | arm of an A/B/C test | 489 |

**Which part of the paper each file lets you test**

| File(s) | Lets you test |
|---|---|
| `firm_survey.csv` | The descriptive claims on p. 703 (expectations, investment plans, where experimentation happens) and p. 718 (few production deployments). It also supplies firm-level capability controls (size, data readiness) for P3. |
| `use_case_register.csv` + `task_assessment_items.csv` | P1–P3 (choice of general vs custom input) and P4–P5 (choice of human augmentation), p. 713. With `followup_status`, the claim that misaligned tool choices have negative consequences (p. 703; pp. 713–715). |
| `output_audit_log.csv` (+ register, catalogue) | The quadrant trade-offs in Fig. 2 (speed, accuracy, cost, privacy risk), the limitations on pp. 715–716 (fabricated content, intellectual property, bias), and what happens when editing is left to end users (p. 713). |
| `creative_ab_tests.csv` | Efficiency vs effectiveness of Gen AI content, with and without human editing (p. 713). Also the return-on-investment questions in Table 4 (p. 717). |
| `task_catalogue.csv` | The mapping of Gen AI tasks to marketing functions (Table 1, p. 704). Also the question whether the mechanical / thinking / feeling classification is useful for Gen AI (p. 718; Table 4, p. 717). |

```mermaid
flowchart LR
  FS["data/firm_survey.csv"] --> CTRL["firm controls: size, data readiness, reviewer wage"]
  TC["data/task_catalogue.csv"] --> TASK["task: marketing area, modality, task type, manual benchmark"]
  REG["data/use_case_register.csv"] --> CONF["input customisation and human augmentation"]
  IT["data/task_assessment_items.csv"] --> SC["scales: BRD, FSI, ERR, PRV, VPL"]
  AUD["data/output_audit_log.csv"] --> OUT["speed, accuracy, cost, privacy, IP, bias, quality"]
  AB["data/creative_ab_tests.csv"] --> EFF["CTR, leads per impression, hours per arm"]
  SC --> M1[("choice models for P1-P5")]
  CTRL --> M1
  CONF --> M1
  CONF --> M2[("quadrant trade-offs, Fig. 2")]
  OUT --> M2
  TASK --> M2
  SC --> MIS["misalignment: implied vs chosen configuration"]
  CONF --> MIS
  MIS --> M3[("follow-up status models")]
  REG --> M3
  EFF --> M4[("human vs Gen AI creatives, p. 713")]
```

Full variable definitions and summary statistics: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 3. From raw data to the paper's variables

| Construct in the paper | How to build it from these files | Where in the paper |
|---|---|---|
| Input customisation (general ↔ custom) | `input_type` in the register, ordered `general` < `general_rag` < `fine_tuned` < `custom_trained`. For the 2 × 2 you must decide where the in-between solutions go. | p. 705; p. 714 (continuum); pp. 711, 716 (ways to customise) |
| Human augmentation (low ↔ high) | `augmentation`, ordered `none` < `programmed_filter` < `user_discretion` < `mandatory_review`. Decide which levels count as "high" and justify it with the paper's definition. | p. 705; p. 710 (definition); pp. 713–714 |
| Quadrant Q1–Q4 | Cross the two dichotomies. | Fig. 2, p. 714 |
| Need for a wide range of information (P1a) | Mean of `BRD1`–`BRD3` after recoding 99 to missing. | p. 713 |
| Need for firm-specific / proprietary information (P1b, P3a) | `FSI1`, `FSI2` and reverse-coded `FSI3` (8 − x). | p. 713 |
| Risk from erroneous output (P2a, P3b, P4a, P5a) | `ERR1`, reverse-coded `ERR2`, `ERR3`. | p. 713 |
| Privacy concerns (P2b, P3c) | `PRV1`–`PRV3`. | p. 713 |
| Link between value proposition and mitigating errors (P4b, P5b) | `VPL1`, `VPL2`, reverse-coded `VPL3`. | p. 713 |
| Speed | `turnaround_minutes` (use logs or medians: the distribution is very skewed). | Fig. 2; pp. 714–715 |
| Accuracy | 1 − `audit_error`. | Fig. 2; pp. 704, 711 |
| Cost | Per output: `compute_cost_usd` + `review_minutes`/60 × `reviewer_cost_usd_hour` + (`setup_cost_kusd` × 1,000 / amortisation months + `platform_cost_kusd_month` × 1,000) / `outputs_per_month`. The amortisation period is your call; state it. | Fig. 2; p. 715 |
| Privacy risk | `privacy_flag`. `hosting` is a candidate mechanism. | Fig. 2; pp. 707, 716 |
| Effectiveness | `quality_rating` in the audit log. In the A/B tests: leads per impression and cost per lead. | pp. 711, 713, 715 |
| Fabricated content, IP infringement, bias | `audit_error`, `ipr_flag`, `bias_flag`. | pp. 715–716; Table 4 |
| Strategic misalignment | Gap between the configuration that P1–P5 imply for the task (from the scales) and the configuration chosen (from the register). | p. 703 (aim 3); pp. 713–715 |
| Success of a use case | `followup_status` (discontinued / still piloting / in production). Missing means the firm did not answer the follow-up. | p. 718 (production vs experiments) |
| Adoption facts | `genai_transformative`, `genai_invest_plan`, `experimentation_locus`; production share from `stage_at_survey`. | p. 703; p. 718 |
| Mechanical / thinking / feeling tasks | `ai_task_type` in the catalogue (an assumed coding). | p. 704; p. 718 |

## 4. Raw-data quirks you will have to handle

- **Duplicate submissions.** `firm_survey.csv` is keyed by `response_id`, not `firm_id`. Eight firms submitted an earlier partial questionnaire and a later complete one; keep one row per firm.
- **"Don't know" is coded 99** in `task_assessment_items.csv`. It is more frequent for the privacy items. Recode it to missing before averaging.
- **Reverse-worded items:** `FSI3`, `ERR2` and `VPL3` (recode as 8 − x).
- **Unit non-response.** About 8% of use cases have no owner assessment (no row in the item file). About 9% of firms report no Gen AI use case at all, so they have no rows in the register. Decide how to handle both, and report your N at each step.
- **Follow-up attrition.** `followup_status` is blank for firms that did not answer the follow-up (~13% of use cases). Blank is not the same as "discontinued".
- **Missing by design vs zero.**
  - `held_for_review` exists only for `programmed_filter` use cases.
  - `edited_by_human` is blank when no human saw the output before release.
  - `review_minutes` is 0, not blank, when nobody reviewed.
  - `quality_rating` is missing when the requester did not rate the output (~12%).
- **Mixed units.**
  - `setup_cost_kusd`: USD thousands, one-off.
  - `platform_cost_kusd_month`: USD thousands per month.
  - `compute_cost_usd`: USD per output.
  - `review_minutes`: minutes; `reviewer_cost_usd_hour`: USD per hour.
  - Convert everything before you add it up.
- **Capped audit sample.** At most 30 outputs per use case were audited, whatever the volume. Pooled rates are therefore use-case-weighted; weight by `outputs_per_month` if you want volume-weighted rates.
- **Continua, not dichotomies.** Four input levels and four augmentation levels must be collapsed to reproduce the 2 × 2, and the paper itself places some solutions in between (p. 714).
- **Size is coarse or missing.** `employees` is missing for ~3% of responses, and revenue is reported only in bands. `start_month` is the first day of the month.
- **Imperfect randomisation.** Impressions differ slightly across the arms of each A/B test. For e-mail tests, `impressions` counts delivered e-mails.

## 5. How the synthetic data were calibrated

- **Matched to the paper:**
  - **Sample size:** 320 responding firms; the paper speaks of a survey of more than 300 chief data officers (p. 703).
  - **Expectations:** 77% agree (5–7 on the 7-point item) that Gen AI will transform their business; the paper says more than three-quarters (p. 703).
  - **Investment plans:** 54% plan to increase investment; the paper says over half (p. 703).
  - **Where experimentation happens:** individual employees 50%, whole organisation 20% (p. 703). The remaining 30% ("departments") is an assumed label.
  - **Production deployments:** 6.6% of firms have at least one use case in production at the time of the survey; the paper cites a survey putting deployments at about 6% (p. 718).
  - **Adoption by industry:** more use cases per firm in marketing services, media and consumer technology than in legal services, insurance and data analytics (p. 703).
  - **Editing under user discretion:** about 67% of outputs go out unedited, and editing is only weakly related to rated quality. The paper reports 68% unedited, and no link between editing and quality, from a study it cites (p. 713).
  - **Configuration menus:** both choices are continua with in-between positions, such as a general model fed internal documents, or programmed restrictions (pp. 705, 714).
  - **Tasks:** paraphrased from Table 1 (p. 704), Table 2 and the quadrant examples (pp. 714–715).
- **Built-in relationships (direction only):**
  - **Input choice (P1–P3):** customisation rises with the need for firm-specific information, the risk from errors and privacy sensitivity, and falls with the need for broad information (p. 713). Larger firms and firms with better-curated internal content customise more (pp. 705, 710, 711).
  - **Augmentation choice (P4–P5):** augmentation rises with the risk from errors and with a value proposition built on error-free output (p. 713).
  - **Fig. 2 trade-offs, holding the task constant:**
    - Custom input: somewhat slower, much costlier, more accurate, and much lower privacy risk.
    - High augmentation: much slower, costlier, much more accurate, and slightly lower privacy risk.
    - The raw quadrant orderings also follow Fig. 2 when "custom" means any non-general input and "high" means mandatory review. Other codings shift some of them.
  - **Effectiveness:** human augmentation raises quality ratings. General inputs work better for tasks that need broad information and custom inputs for tasks that need firm-specific information (pp. 711, 713, 715).
  - **Limitations:** IP flags are more frequent for general inputs and for images; bias flags are more frequent for general inputs; mandatory review lowers both (pp. 715–716).
  - **Misalignment:** use cases whose configuration departs from the one P1–P5 imply are discontinued more often by the follow-up. This holds for under- and over-customisation and for under- and over-augmentation (p. 703; pp. 713–715).
  - **A/B tests:**
    - Gen AI creatives draw more clicks.
    - Unedited Gen AI creatives produce fewer leads per impression than human-made ones.
    - Human-edited Gen AI creatives roughly close that gap at a fraction of the hours (direction from the test cited on p. 713).
  - **Task types:** draft error rates are lower for mechanical than for thinking or feeling tasks (an assumed reading of the classification discussed on p. 718).
- **Not matched / simplified:**
  - **No effect sizes:** the paper reports none, so every magnitude is assumed. This includes industry mix, task popularity, latent task means, the four-level codings, all costs and volumes, error and flag rates, the quality scale, the follow-up rule and timing, and the A/B multipliers. The click and lead ratios quoted on p. 713 are *not* reproduced.
  - **Instrument:** the item wordings are invented, because the paper has no survey instrument. There is one key informant per use case.
  - **Dates:** fieldwork (Feb–Apr 2024), the audit window (May–Oct 2024) and the follow-up (April 2025) are assumed.
  - **Non-random assignment:** tools are not randomly assigned to tasks, by design (that is what P1–P5 say). Raw comparisons across quadrants therefore mix tool effects with task characteristics.

## 6. Exercises

1. **Read first.** Read the framework sections (pp. 711–713) and the implementation framework with Fig. 2 (pp. 713–715).
   - Rewrite each of P1–P5 as a testable hypothesis: name the dependent variable, the predictor and the sign.
   - Notice that P1/P2 and P3, and P4 and P5, come in mirror-image pairs. Is "more appropriate" a prediction about what firms *do* or a prescription about what *works*? Which file tests each reading?
   - Finally, list the evidence the article rests on (p. 703, p. 706 footnote 2, Tables 2 and 3). In what sense is it empirical?
2. **Build the sample.**
   - Deduplicate `firm_survey.csv`, merge it with the register and the item file, and record how many firms and use cases you lose at each step and why.
   - Reproduce the descriptive statements on p. 703 and the deployment figure on p. 718. Which denominators did you choose (all firms or adopters; use cases or firms)?
3. **Construct the variables.**
   - Recode the 99s and the reverse-worded items, build the five scales, and check their reliability.
   - Collapse `input_type` and `augmentation` into the quadrants of Fig. 2. Use the continuum discussion on p. 714 to decide where in-between solutions go.
   - Build cost per output (state your amortisation period).
   - Tabulate tasks by quadrant: do they land where the paper's examples on pp. 714–715 would put them?
4. **Estimate the main models.**
   - Estimate an ordered logit of input customisation on the BRD, FSI, ERR and PRV scales (with firm size and data readiness), and an ordered logit of augmentation on ERR and VPL. Compare the signs with P1–P5 (p. 713).
   - Test Fig. 2 in two ways. First compare raw quadrant means of speed, accuracy, cost and privacy flags. Then estimate within task (task fixed effects, scales as controls, standard errors clustered by use case). Why can the two answers differ, given what P1–P5 say about how tools are chosen?
5. **Push further.**
   - Use `followup_status` to test the misalignment argument (aim 3, p. 703). Build the configuration the propositions imply for each use case, measure the gap from the chosen one, and relate it to discontinuation. Do under- and over-customisation (or under- and over-augmentation) matter equally?
   - Then pick one question from Table 4 (p. 717) and answer it with these files. For example:
     - Is human editing of Gen AI creatives worth it? Compute CTR, leads per 1,000 impressions and cost per lead including `creative_hours`, and set the result against the test cited on p. 713.
     - Does `hosting` explain the privacy advantage of custom inputs (p. 716)?
     - Do mechanical, thinking and feeling tasks differ (p. 718)?
   - Say what data you would still need.
6. **Boxes and arrows.** Draw the paper's framework as a diagram: the two choices, their antecedents in P1–P5, and the four trade-off outcomes of Fig. 2. Label each box with the column(s) that measure it. Mark which arrows are claims about how firms choose and which are claims about consequences, and say which arrows these files cannot identify causally.

## 7. Reproduce the files

```bash
python generate.py
```

Seeded and deterministic; requires `numpy` and `pandas` (see the repository root).

## 8. Real public data to try

> 🔗 **Real data, kept on the publisher's site.** The links in this section lead to the publisher's own pages. EMS holds no copy of these data: you get them from the publisher, under the publisher's terms. They are not the authors' data, and results from them are not a replication of the paper.

| | |
|---|---|
| **Publisher** | Eurostat, the statistical office of the European Union |
| **Where** | [Artificial intelligence by size class of enterprise](https://ec.europa.eu/eurostat/databrowser/view/isoc_eb_ai/default/table?lang=en) (online data code `isoc_eb_ai`) |
| **Terms** | Eurostat authorises the reuse of its statistical data, for commercial or non-commercial purposes, provided the source is acknowledged; changes to the data must be stated ([Copyright notice and free re-use of data](https://ec.europa.eu/eurostat/help/copyright-notice)). |
| **What it holds** | The percentage of enterprises that use AI technologies, from Eurostat's statistics on ICT usage in enterprises: 34 countries and two EU aggregates, eight size classes, the years 2021, 2023, 2024 and 2025, and 63 indicators. The indicators separate the technology used (for example, generating written or spoken language) from the purpose (for example, marketing or sales). |
| **Matches in this folder** | `firm_survey.csv` |
| **How it differs** | The paper analyses no data. Compared with `firm_survey.csv`, these are published percentages by country and size class, not firm-level answers, so nothing can be related to a firm's own characteristics. The survey asks about AI technologies in general; the paper's two choices, the input of a Gen AI solution and the human augmentation of its output, are not measured. |
| **Checked** | 4 December 2026 |

**Try this.** Chart the share of enterprises that use AI for marketing or sales in your country, by size class, for every available year. Which of the paper's descriptive claims about adoption (p. 703) can such numbers support, and which need firm-level data such as `use_case_register.csv`?
