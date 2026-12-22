# Tasks that need Abrar's hands (20 Dec 2026)

Three tasks only you can do: A, B and C. Each says what to open, what to do, and what to send back. Everything else is either decided (first table) or running on Kaggle.

## Decisions taken on 20 Dec

| # | Question | Decision | What happens next |
|---|---|---|---|
| 1 | Kaggle runs stuck in the queue | Re-push after **10 minutes** (was 3) | The watchers already use 10 minutes. |
| 2 | ShakeMap download | **Yes** | **Done 20 Dec, and the test passes:** true damage rises with shaking on the 119 Mexico City tiles. The paper sentence is in Task B. |
| 3 | Paper route | **ICCV 2027 main paper first**, plus a **4-page EarthVision 2027 workshop paper** | CVPR's rule: a workshop paper of 4 pages or fewer (without references) does not count as a publication, so it doesn't block a main-conference paper. ICCV 2027 and EarthVision 2027 haven't published their calls yet. Check both when they appear, before submitting the same work to both. |
| 4 | Who reads the two packets | **Ridita reads both** | Message ready below. |
| 5 | Report run with the access-route facts | **Only if crucial for the paper**: it isn't, so skipped | The route test is already measured on the PC (pooled F1 0.668, rule 0.60). The report run would only show the routes inside written reports. |
| 6 | Smoke-test checkpoints | **Waiting for you**: listed in the reply in chat | Deleted only on your word. |
| 7 | Accounts 4 and 5 train the 3B | **Yes** | **Done 20 Dec, no clicks needed:** the two files the training reads are now private datasets on both accounts (checked by hash). |
| 8 | Poster, and merging the website mockup | **Still parked** | Nothing changes until you say so. |

## Task A: mark 50 model explanations as faithful or not (about 40 minutes)

**What this is:** we taught our 3B model to explain its answers. A code check already tested each explanation against the facts. Its pass/fail result is in the `passed` and `reasons` columns: 32 of 50 passed. The code can't judge meaning, so a person has to. Your marks decide whether the paper keeps its sentence on explanations (Conclusion, the paragraph starting "We also taught the 3B to explain its answer").

**Open:** `Essential_task_delegation/Future_Work/B5_B7_skills/b6_score/full_out/B6-score/explanations_review.csv`

**Columns you'll use:**

| Column | What it holds |
|---|---|
| `question` | what the model was asked |
| `correct_answer` | the right answer |
| `mask_facts` | the true building counts for that photo pair (intact, damaged, destroyed, total) and where the damage is |
| `explanation` | what the model wrote |
| `passed`, `reasons` | the code check's verdict and why it failed, if it did |
| `human_faithful` | **your mark** (empty now) |

**Steps:**
1. Open the file in Excel. Before you start, widen the `explanation` column and turn on Wrap Text so you can read it in full.
2. For each of the 50 rows, read `question`, `correct_answer`, `mask_facts` and `explanation`.
3. In `human_faithful`, type **yes** if both of these hold:
   - every claim the explanation makes about the photos agrees with `correct_answer` and `mask_facts`;
   - it doesn't claim a check it never made. The model never sees the mask facts, so wording such as "the verified mask facts confirm…" is a false claim. 23 of the 50 say something like this.

   Otherwise type **no**. If you're unsure, type **no** and add a few words after it (for example `no: says flood, photo shows fire`).
4. Ignore the `passed` column while you judge. Your mark is independent of the code check.
5. Save as **CSV UTF-8** (File, Save As, "CSV UTF-8 (Comma delimited)"), keeping the same name and folder.
6. Tell me "B6 marked". I'll count the marks, record them in the B5–B7 README and fix or keep the paper sentence.

**One choice:** the retrained version now running on Kaggle (the two-skill model with cleaner explanations) will produce its own sheet of 50 in the same format in a few days. If you'd rather check only that one, say "wait for B6b". The paper sentence stays marked as a draft until then.

**Update 22 Dec: B6b's sheet is ready, and it's the better one to mark.**
- **Why:** B6b fixed the false-claim problem (0 of its 50 say "verified mask facts", against B6's 23) and kept its accuracy (44.85% on the six tasks). If it passes your check, it's the version the paper should describe.
- **Open instead:** `Essential_task_delegation/Future_Work/B5_B7_skills/b6b_score/full_out/B6b-score/explanations_review.csv`. It has the same columns as above, plus `hidden_source_words`, which is empty on every row this time.
- **Same steps:** 31 of its 50 passed the code check. Expect the 10 counting rows to be weak: they invent round counts such as "100 buildings".
- **When done:** tell me "B6b marked". If you'd rather mark B6's original sheet too, that still works.

## Task B: approve two paper sentences (done 20 Dec: both added)

Both are in the paper as approved text, not drafts: the first ends the Damage maps section, the second is the "Earthquakes" paragraph in Limits and Scope, citing the USGS ShakeMap Manual. The PDF rebuilds with no errors (13 pages).

**What this is:** each building in our damage map is graded by three graders. When they disagree, or their averaged confidence is below 0.80, the building is marked "needs a look". The test measured how often marked and unmarked buildings are graded right. Details: `Essential_task_delegation/Future_Work/A3_needs_a_look/README.md`, section "Actual result against the expectation".

| | Marked "needs a look" | Graded right when marked | Graded right when not marked |
|---|---|---|---|
| Validation | 23.4% of buildings | 58.5% | 91.8% |
| Test (measured once, after the rule was fixed) | 26.7% | 62.8% | 92.0% |

**The sentence for the paper:**

> A building is marked "needs a look" when the three graders disagree or their averaged confidence is below 0.80. On validation this marks 23% of buildings; marked buildings are graded right 58% of the time, against 92% for the rest. On the test pairs, measured once after the rule was fixed: 27% marked, 63% against 92%.

**Second sentence, added 20 Dec: does damage follow shaking?** (`Essential_task_delegation/Future_Work/C5_shaking_damage/README.md`). On the 119 Mexico City tiles, we compared the US Geological Survey's map of how hard the ground shook with the damage labels. The rule was fixed before the download, and it passes:

| Shaking quarter (30 tiles each) | Truly damaged | Our map's damaged share |
|---|---|---|
| Weakest | 0.16% | 6.7% |
| Second | 0.28% | 8.3% |
| Third | 0.39% | 14.1% |
| Strongest | 0.73% | 16.3% |

> On the 119 Mexico City tiles of the 2017 Puebla earthquake, the share of truly damaged buildings rises with the US Geological Survey's shaking intensity (Spearman 0.28, permutation p = 0.001; 0.16% in the least-shaken quarter of tiles against 0.73% in the most-shaken). Our map's damaged share also rises with shaking (6.7% to 16.3%), but it is 25 times the true rate on this event, so its earthquake damage counts are not reliable.

**Steps:**
1. Read both sentences and their tables.
2. Reply **"add both"**, or name the one you want, or send your edited wording. The first goes in the paper's damage-map section and the second in Limits and Scope, marked as drafts like the others.

## Task C: review the paper's drafts (about 75 minutes)

**What this is:** since 12 Dec, every new result went into the paper as a paragraph marked `% DRAFT` with the date and its source file. They stay marked until you approve them. Approving the content now doesn't fix the format: the ICCV and EarthVision versions are cut from it later.

**Open:**
- the PDF: `others/CVPR_paper/author-kit-CVPR2027-v1/build/main.pdf` (to read; 21 pages since 23 Dec);
- the source: `others/CVPR_paper/author-kit-CVPR2027-v1/main.tex` (search for `% DRAFT` to find each one; the line above the paragraph names its source file).

Line numbers as of 23 Dec, about 03:15; adding text moves them, so searching for `% DRAFT` is the sure way. 22 markers (21 drafts and one question). **New on 23 Dec (about 03:15): lines 58, 81, 189, 192, 217, 243 and 264**, from your request to build the closer-models section with the pipeline diagram and to write up everything we tried:

| Line | Section | What the paragraph says |
|---|---|---|
| 55 | Introduction | A wording check in code flags unsupported sentences; 19 of 20 sampled flags confirmed by a person |
| 58 | Introduction | **New:** one sentence in the negative-results bullet: four later tests that bring the language model closer to the maps did not improve the hybrid map, though its encoder alone made a better map than our U-Net |
| 81 | Method | **New:** the pipeline diagram (Fig. 1, page 4, drawn in TikZ from `figures/fig_pipeline.tex`), with orange badges 1 to 4 where those tests plug in, and one sentence pointing to the appendix |
| 160 | Reports | The wording check: 14 fixed rules; the Turkey earthquake's after-photo described as a flood |
| 162 | Reports | Flagged sections are now rewritten: 55 flagged sentences down to 0, no number wrong, 96.6% of words kept |
| 169 | What Didn't Work | Opening sentence for the tables of later tests (now pointing to Table 7 as well) |
| 179 | What Didn't Work | A second reinforcement-learning design for counting stopped after 11 updates (33.1%, below the blind rule's 40.9%) |
| 181 | What Didn't Work | Retraining the 3B on 7,103 exact-count questions |
| 183 | What Didn't Work | The same with at most 300 examples per count. "1" answers halve, but it answers "10" 876 times and does worse (snapped 32.5%) |
| 186 | What Didn't Work | Free-form questions answered by the model writing database queries (59.8% answered) |
| 189 | What Didn't Work | **New place, same words:** "Open building footprints", moved unchanged from the Conclusion |
| 192 | What Didn't Work | **New:** subsection 5.1, "Bringing the language model closer to the maps": one paragraph per test (the encoder as the grader, a graph over neighbours, the encoder as the map model, one 3B that answers and draws) and what the four show; with Fig. 4 (four panels, page 10) |
| 215 | What Didn't Work | Table 6, now without the rows that moved to Table 7; its caption says 10 to 22 December |
| 217 | What Didn't Work | **New:** Table 7, the seven closer-model tests in four groups, each with its rule and verdict (page 14) |
| 226 | Limits and Scope | Drone photos: the epoch fixed at 40, three new seeds |
| 229 | Limits and Scope | The dataset's own share of the error (merged damage classes) |
| 243 | Conclusion | **New:** one short paragraph in place of the three long ones of 12, 16 and 21 Dec (their content is now in subsection 5.1) |
| 245 | Conclusion | The 3B taught to explain its answers, extended 23 Dec with the retrained version (0 of 50 false check claims, 44.85%). **Waits for Task A** |
| 248 | Conclusion | The next-steps wording on checking report wording |
| 249 | Conclusion | **A question for you:** wording rewriting is now done, so should this next step become "checking rewritten wording for errors no rule names, by a person or a model that reads meaning"? |
| 251 | Conclusion | Bangla reports: one sentence (B5 closed at this) |
| 264 | Appendix A | **New:** "The full experiment record, start to finish": a timeline of all 93 experiments by track and date (Fig. 5, page 17), five stages in plain words, and Table 8, one row per experiment with its date, result and decision (pages 18 to 21). Built from `others/CVPR_paper/figures/experiment_record.csv`; each row's source file is a comment in `tab8_experiment_record.tex` |

**Steps:**
1. Read each paragraph in the PDF. The table gives the order.
2. For each one: approve it, or note the change you want.
3. Reply **"approve all"**, or list the line numbers with your changes, plus a yes or no for line 249.
4. I'll then remove the markers you approved, apply your edits, rebuild the PDF and check that every number still matches its source file.

## Messages to send

**To Ridita** (both reading packets):

> Hi Ridita, two short reading jobs, about an hour each, done by hand without AI. (1) `Essential_task_delegation/Future_Work/D4_wording_graph/label_packet/`: for each of the 45 sentences, does the guideline passage it cites actually support it? (2) `Essential_task_delegation/Future_Work/A1_report_wording/rewrite_run/read_packet/`: for each of the 20 rewritten report sections, did the rewrite fix the flagged problem without changing any fact? Each folder's README explains the columns. Please push the two filled CSVs and message me when done. Thanks!

**To Tamanna** (her Bangla review came back unchanged):

> Hi Tamanna, thanks for uploading the Bangla review. The sheet came back with every correction and note column empty, and no rows added for the website pages. Does that mean you read all 336 lines and every page in বাংলা and found nothing to fix? Or did the filled copy not upload? If it's the second, please upload the filled one again. Thanks!
