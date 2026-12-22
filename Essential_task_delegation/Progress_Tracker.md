# CSE499B progress tracker

**Last updated:** 23 Dec 2026.
- **23 Dec, about 03:15: the paper gains the closer-models section, a pipeline diagram and the full experiment record (Abrar: "build all of it with the pipeline diagram, and write everything that we tried from start to finish"). All drafts, for Task C.**
  - **What, and why:** the four tests that bring the language model closer to the maps (the encoder as grader or as map model, a graph over neighbours, one 3B that answers and draws) were scattered over three Conclusion paragraphs and five Table 6 rows; the paper had no system diagram; and nothing showed the whole project in order.
  - **Added to `others/CVPR_paper/author-kit-CVPR2027-v1/main.tex` (each marked `% DRAFT 23 Dec`):**
    - **Fig. 1, the pipeline** (Method, page 4): TikZ in `others/CVPR_paper/figures/fig_pipeline.tex`, orange badges 1 to 4 where each test plugs in, with its outcome;
    - **subsection 5.1, "Bringing the language model closer to the maps"**: one paragraph per test, plus what the four show;
    - **Fig. 4** (`fig5_closer_models.pdf`, four panels, drawn at page width): the hybrid map with each change; the encoder as a map alone, split into all pairs, xBD photos and Turkey; the answer-and-draw masks by class, with pieces drawn against true counts (25 pieces for 4 damaged buildings); counting with no options;
    - **Table 7** (`tab7_closer_models.tex`): the seven tests in four groups, each with its rule and verdict; their five rows left Table 6;
    - **Appendix A, "The full experiment record, start to finish"**: a timeline of 93 experiments on seven tracks (Fig. 5, `fig6_timeline.pdf`), five stages in plain words, and Table 8, one row each with date, result and decision (a one-column longtable, pages 18 to 21);
    - the open-footprints sentences moved unchanged from the Conclusion to What Didn't Work; the Conclusion's three paragraphs became one; one sentence each in the contributions and in Method.
  - **How:** every figure and table is generated from files: `generate_figures.py` (`plot_fig5_closer_models`, `plot_fig6_timeline`) and `generate_tables.py` (`build_tab7_closer_models`, `build_tab8_experiment_record`). The record's rows live in `others/CVPR_paper/figures/experiment_record.csv`, each with its source document; the numbers were copied from Model_Comparison_Report, the tracker and the item READMEs. Two new citations (DPT, Ranftl et al. 2021; LP-FT, Kumar et al., ICLR 2022), checked on arXiv; DPT's page numbers left out because the CVF page could not be fetched.
  - **Checks:** the PDF builds with no errors, undefined references or overfull lines; 21 pages (was 14). Each figure and the diagram were viewed and fixed for overlaps. Shared baselines are asserted in code (0.3905 for every hybrid row; 40.91% for the blind rule).
  - **Found on the way:** the comparison report gave the 4-bit 7B's p-value as "below 10⁻⁴"; its `summary.json` says 3.5 × 10⁻¹², as the paper has it. The report now gives the exact value.
  - **Task C** now has 22 markers (21 drafts and the line-249 question): [Abrar_Hands_On_Tasks.md](Abrar_Hands_On_Tasks.md).
  - **Merged report re-saved (Abrar: "yes copy it over now"):** `others/CSE499B_Final_report_23Dec.pdf` is now this 21-page build, drafts included (identical to `build/main.pdf`, same MD5; no tool traces or draft markers in its text or metadata). It replaces the 14-page copy of 00:20, which stays in git history (commit `d289d249b`). The README's row says 21 pages. After Task C it is rebuilt and re-saved once more.
- **23 Dec: D4 v1 passes. Ridita's blind labels confirm the citation check (one of her two packets is back).**
  - **Her labels:** all 45 items labelled, with a note on each (`label_packet/Citations_to_label_Riditaa.csv`, pushed 01:26).
  - **Result:** 28 of the 30 citations the checker flagged don't support their sentence (93.3%, against the 80% rule; expected 60 to 85%). Only 1 of the 15 unflagged controls was wrong.
  - **Scored by:** `score_labels_v1.py` → `results_v1/label_scores.json`. [D4 README](Future_Work/D4_wording_graph/README.md), "(c) result".
  - **Still with Ridita:** the reading of 20 rewritten report sections (`Future_Work/A1_report_wording/rewrite_run/read_packet/`).
  - **Abrar's local copy is behind GitHub by her 4 commits:** pull before the next push.
- **23 Dec, about 00:20: the merged final report saved as a new file (Abrar: "save it as a new file, keep the submitted one").**
  - **New file:** `others/CSE499B_Final_report_23Dec.pdf` (14 pages), the current paper build with every result to 22 Dec, including the 18 paragraphs still marked as drafts for Task C.
  - **Unchanged:** the submitted `others/CSE499B_Final_report.pdf` (11 pages, 11 Dec, commit 66fa27e66).
  - **Checked:** no draft markers or tool traces in the PDF's text.
  - **README:** section 5 lists both.
  - **After Task C:** the merged file is rebuilt with the approved wording and re-saved under the same name.
- **23 Dec: Bangla note replaced; B6b and B3b in the paper as drafts; docs brought up to date.**
  - **Site:** the Bangla pages' note now reads "বাংলা লেখা একজন বাংলাভাষী পাঠক যাচাই করেছেন। …" ("A Bangla reader has checked the Bangla text…"; Abrar's go).
    - The code-written summary keeps its own "machine-translated" note, because its generated sentences (`summary.ts`) were not in Tamanna's sheet.
    - Type check, lint, 63 facts, self-checks and the build pass. Goes live with the next push.
  - **Paper (drafts, for Task C):**
    - B3b as one sentence after the exact-counts paragraph;
    - B6b extends the explanation paragraph, which still waits for the human check;
    - Table 6 gains a capped-counts row and an explanations row.
    - The table fits its page after shortening two decision cells. The PDF builds clean, 14 pages, now 18 drafts.
  - **Noman's accuracy check of the final report** (`others/Noman_CSE499B-Final-Report-Accuracy-Check.docx`, 9 Dec, 11 problems): every point is already in the current paper, checked one by one. No tracker entry had recorded this.
  - **Docs:**
    - README §4.7 now has D3, B6b and B3b as results ("results to 22 Dec");
    - the task ledger §10 gained a 12-to-22-Dec results table;
    - Team_Status has a 23 Dec note;
    - the plan's Bangla row is updated.
- **22 Dec, about 04:10: B3b scored. It fails, and does worse than B3.** On the 2,002 fair questions with no options:
  - **Snapped:** 32.52% against the blind rule's 40.91%, which fails the rule (B3 38.21%).
  - **Mean error:** 3.84, which passes the 4.12 bar (B3 3.52).
  - **Exact:** 18.18% (B3 23.63%).
  - **The cap's effect:** "1" answers halved (694), and 6 to 20 buildings improved a lot. But 1 to 5 buildings, 61% of the questions, got much worse, and it now answers "10" 876 times.
  - **What it means:** reweighting the targets moves the default answer, not the counting.
  - **Recorded in:** the [B3 README](Future_Work/B3_B4_counting/README.md), "B3b result", with a paired comparison in `compare_b3b.py`, and Model_Comparison §4.14.
  - **All training is now done:** D3, B6b and B3b are scored.
- **22 Dec, about 03:35: B6b scored. It passes everything code can check; the human check remains (Abrar's Task A).**
  - **Six tasks:** 44.85% against today's 3B's 43.74%, rerun in the same session (paired p = 1e-6, within seed noise; B6 45.50%).
  - **Explanations:** **0 of 50** name a hidden source (rule at most 2; B6 23), and 31 of 50 pass the code fact-check (B6 32). Counting explanations are still poor (0 of 10; they invent round counts).
  - **Recorded in:** the [B5 to B7 README](Future_Work/B5_B7_skills/README.md), "Step 3 result", and Model_Comparison §4.14.
  - **For Task A:** B6b's sheet is `Future_Work/B5_B7_skills/b6b_score/full_out/B6b-score/explanations_review.csv`.
- **22 Dec, about 03:05: B3b's training complete (228 of 228); its score is next.**
  - **Training:** session 6 on acc4 (22:49 to about 03:00) resumed from step 210 and finished, final loss 0.591. The final adapter is on Hugging Face (`b3b-balanced-count/final`), and the local copies were deleted (1.8 GB).
  - **Sessions:** acc1 1 (to step 41), acc3 2 (84), acc4 3 (129), acc4 4 (171), acc5 5 (210), acc4 6 (228).
  - **Score notebook:** `build_b3b_eval_notebook.py` → `b3b_eval/`. It is the seed-7 evaluation (unchanged) with B3b's adapter; its `pass_rule_for_reference` block is exactly B3b's rule. The test was pushed on acc5 at about 03:05; the full run (about 1 h) follows.
  - **B6b's full score:** running on acc2 since 23:00.
- **21 Dec, about 22:00: B3b's session 5 done (step 210 of 228); session 6 pushed on acc4.**
  - **Session 5 (acc5, 11:19 to about 21:50):** step 171 to 210, checkpoints 180 to 210 on Hugging Face. The local copies (1.4 GB) were deleted.
  - **Session 6:** pushed by the chain at 21:58 on acc4 (about 8.7 GPU h left). The last 18 steps take about 5 h, then the final adapter is pushed.
  - **B6b's score test:** in Kaggle's queue on acc2 since 21:08, re-pushed every 10 minutes.
- **21 Dec, about 21:10: B6b's training complete (217 of 217); its score is next.**
  - **Training:** session 5 on acc5 resumed from step 175 and finished, final loss 0.593. The final adapter is on Hugging Face (`b6b-two-skill/final`), and the local copies were deleted (1.8 GB).
  - **Score notebook:** B6's score notebook with B6b's adapter, built by `build_b6b_score_notebook.py`. It adds the rule's hidden-source count, whose pattern reproduces B6's 23 of 50 exactly. Its smoke test was pushed on acc2 at 21:08; the full run (about 4 to 6 h) follows.
  - **For Abrar's Task A:** B6b's 50 explanations will land in `b6b_score/full_out/B6b-score/explanations_review.csv`, in the same format as B6's sheet.
- **21 Dec, evening: Tamanna's Bangla review closed. She confirmed to Abrar that everything was okay (no corrections).**
  - Her sheet of 18 Dec, with no changes, stands as the result. [Review README](Tamanna_task_2/Bangla_review_11Dec/README.md), "Result".
  - **What follows:** the site's "machine-translated" note on the Bangla pages can come off. That is a website change and waits for Abrar's go.
  - **Also corrected today:** B3's adapter has been on Hugging Face since 15 Dec (a plan line said otherwise). A CPU check re-confirmed its SHA-256 there, and nothing was re-uploaded.
- **21 Dec, about 17:00: D3's result added to the paper as a draft (Abrar's yes).**
  - **Conclusion:** a new paragraph (DRAFT 21 Dec) after the encoder tests: one 3B that answers and draws, its answers held, its masks poor for damaged and destroyed buildings, and counting from them below the blind rule. "Four ways to bring the models closer" became "five ways".
  - **Table 6:** two new rows built by `generate_tables.py` from D3's result files, with the caption now "10 to 20 December".
  - **Reference:** LISA (Lai et al., CVPR 2024, pages 9579 to 9589), checked on the CVF site.
  - **Build:** the PDF builds with no errors (now 14 pages), and Table 6 still fits its page.
  - **Task C:** now 17 drafts, with the line numbers updated in [Abrar_Hands_On_Tasks.md](Abrar_Hands_On_Tasks.md).
- **21 Dec, about 11:40: both trainings moved to acc5 by the fixed chains; session 4s done.**
  - **B6b session 4 (acc1, 00:34 to about 11:05):** step 132 to 175 of 217, checkpoints 140 to 175 on Hugging Face.
  - **B3b session 4 (acc4, 00:30 to about 11:00):** step 129 to 171 of 228, checkpoints 130 to 171 on Hugging Face.
  - **Clean-up:** local checkpoint copies deleted (2.8 GB).
  - **The hand-over:** both chains polled the still-running sessions, downloaded their outputs themselves, and pushed session 5 on acc5 (B6b 11:18, B3b 11:19; no queue; about 29 GPU h there).
  - **What's left:**
    - B6b's session 5 should about finish it (42 steps left; about 43 fit in a session). It is checked by hand at the end.
    - B3b's session 5 reaches about step 214. Session 6 (about 14 steps, 3.5 h) is chained on acc4, which has about 8.7 GPU h.
- **21 Dec, 08:20: the session hand-overs fixed for good (no training affected).**
  - **What happened:** B6b's session 4 waited about 4 h in Kaggle's queue (20:14 to 00:34). Its watcher reached its own 12-hour limit at 08:15 while the session was still training on acc1 (until about 11:05). The account-5 chain then saw RUNNING and correctly started nothing. B3b's acc4 watcher would have hit the same limit at 10:36.
  - **The fix:** the chain script now keeps polling a still-running session itself, downloads its output if the watcher didn't, and only then starts the next session. Watchers now allow 16 h.
  - **Now waiting:** both chains again. B6b's session 5 goes to acc5 after session 4 ends on acc1; B3b's session 5 goes to acc5 after session 4 ends on acc4. Both about 11:00. acc5 runs two sessions at once and has about 29 GPU h.
- **20 Dec, about 22:40: B3b's session 3 done on acc4 (step 129 of 228); session 4 pushed on acc4. B6b's session 4 still queued.**
  - **B3b session 3 (11:52 to 22:34, acc4):** resumed from step 84 with the private teacher-files copy (it worked: "capped at 300 per count: 7,103 -> 4,278"). It pushed checkpoints 90 to 129 to Hugging Face and stopped at its time limit; the local copies (1.4 GB) were deleted.
  - **B3b session 4:** pushed at 22:36 on acc4 (about 19 GPU h left). 99 steps remain, about two sessions.
  - **B6b session 4:** queued at Kaggle since 20:14, re-pushed every 10 minutes (latest 22:31). It looks like a T4 shortage; no hours are spent while it waits.
- **20 Dec, about 20:15: B6b's session 3 done (step 132 of 217); session 4 pushed on acc1 and queued at Kaggle.**
  - **Session 3 (09:24 to 20:09):** resumed from step 87, pushed checkpoints 90 to 132 to Hugging Face, and stopped at its time limit. The local copies (1.4 GB) were deleted after the log confirmed the uploads.
  - **Session 4:** pushed at 20:14 by the chain and queued at 20:17. The watcher re-pushes after 10 minutes in the queue. acc1 keeps about 13 GPU h this week. 85 steps remain, about two more sessions.
  - **Also chained:** B3b's session 4 starts on acc4 when its session 3 ends (about 22:30).
- **20 Dec, about 12:00: B3b's session 2 done (step 84 of 228); session 3 running on acc4.**
  - **Session 2 (acc3, 01:04 to about 11:35):** resumed from step 41, pushed checkpoints 50 to 84 to Hugging Face, and stopped at its time limit after step 84. About 15 minutes a step. The local checkpoint copies (1.4 GB) were deleted after the log confirmed the uploads.
  - **Session 3:** started at 11:52 on acc4 (tamannamou123, its first training run), from the private teacher-files copy. It was still running after 6 minutes, past input loading. It resumes from checkpoint 84; 144 steps remain, about three more sessions.
- **20 Dec, about 11:35: D3's verdict. It fails its rule: it keeps its answers, but its masks can't count.** Details in the [D3 README](Future_Work/D3_talk_and_draw/README.md), "Verdict".
  - **Rule 1 passes:** six tasks 44.10% against today's 3B's 43.74% (reproduced in the same run; bar 42.74%; within seed noise).
  - **Rule 2 fails:** counting from the drawn masks gets 18.7% snapped against the blind rule's 40.9%.
  - **Rule 3 (reported):** gIoU 0.295 overall; intact 0.46, damaged 0.18, destroyed 0.07.
  - **Its own counting in words:** level with today's 3B.
  - **Decision:** the system keeps the hybrid map and today's 3B. About 24 GPU h used in all.
  - **Recorded in:** Model_Comparison_Report §4.14 and Future_Work_Implementation_Plan.
- **20 Dec, about 09:55: D3's own counting (no options, acc5): level with today's 3B, as expected.** On the 2,002 fair questions:
  - **Exact:** 21.98% against seed 42's 21.88% (p = 0.92) and seed 7's 22.63%.
  - **Snapped:** 34.97% against 35.56% (p = 0.25).
  - **Mean error:** 4.20 against 4.13, a hair worse (Wilcoxon p = 0.001; most answers tied).
  - **Bias:** it still answers "1" to two-thirds of the questions.
  - **What it means:** learning to draw masks didn't change the 3B's counting. [D3 README](Future_Work/D3_talk_and_draw/README.md); [comparison](Future_Work/D3_talk_and_draw/d3_own_count/full_out/comparison_d3_vs_seeds.txt).
  - **acc5:** now free (about 29 GPU h left) for B6b's or B3b's later sessions.
- **20 Dec, 09:50: B3b's hand-over to acc4 re-armed after a watcher slip (no run affected).**
  - **What went wrong:** the watcher on B3b's session 2 (acc3) stopped at its own 9-hour limit at 09:46, while the session was still running.
  - **What the chain did:** it read that as the session's end, saw RUNNING, and correctly pushed nothing.
  - **Fix:** a fresh watcher now waits for session 2 to end (about 11:35) and downloads its output. A fresh chain then starts session 3 on acc4.
  - **Other watchers:** all checked; their time limits outlast their runs.
- **20 Dec, about 09:25: B6b's session 2 done (step 87 of 217); session 3 started on acc1 by the chain.**
  - **Session 2:** 22:41 to 09:18. It reached step 87, stopped at its 10.5 h limit, and pushed checkpoint 87 to Hugging Face (`b6b-two-skill/checkpoints`). About 15 minutes a step; loss near 0.64 at the end.
  - **Clean-up:** the local checkpoint copies (1.4 GB) were deleted after the log confirmed the upload.
  - **Session 3:** started at 09:24 on acc1 (23.8 GPU h left) and resumes from step 87. About 130 steps remain, so roughly three more sessions.
- **20 Dec, about 08:50: accounts 4 and 5 put to work (Abrar: "utilize the remaining accounts").**
  - **acc5, now:** D3's own counting with no answer options on the 2,002 fair questions. This is the item D3's rule reports beside rules 1 to 3: does training on masks move the 3B's own counting?
    - Notebook: [`D3_talk_and_draw/d3_own_count/`](Future_Work/D3_talk_and_draw/d3_own_count/), built by `build_d3_own_count_notebook.py` as a copy of the seed-7 evaluation with only the model changed.
    - Status: the 16-question test started at 08:48; the full run (about 1 h) follows.
  - **acc4, after B3b's session 2 ends on acc3 (about 11:35):** B3b's session 3.
    - Why: acc3 will have only about 7 h left this week.
    - New `--acc4` build (`b3b_train_acc4/`): the same cells, reading the private teacher-files copy instead of the two kernel outputs, and resuming from the same Hugging Face checkpoints.
  - **acc1, after B6b's session 2 ends (about 09:15):** B6b's session 3 (acc1 has about 24 h left).
  - **How the chains work:** each next session is pushed only after the current one has ended COMPLETE and its output has downloaded. Otherwise nothing is pushed, and it is reported.
- **20 Dec, about 08:35: D3's mask scoring done. Rule 2 fails; rule 3 is weak on damaged and destroyed buildings.** Details in the [D3 README](Future_Work/D3_talk_and_draw/README.md), "Mask scoring".
  - **Rule 2, counting from the drawn mask on the 2,002 fair questions:** 18.7% snapped right against the blind rule's 40.9% (p 1.4e-47, the blind rule's way). Mean error 26.4 buildings. I expected 38 to 44% and 3.5 to 4.5.
  - **Why:** intact masks give about the right count (median 6 parts against 6 true). Damaged and destroyed masks are scattered speckle, a median of 21 to 25 parts against 3 to 4 buildings.
  - **Rule 3 (reported):** on 507 held-out drawing requests, gIoU 0.295 and cIoU 0.486 (expected gIoU 0.35 to 0.45). Intact 0.46, damaged 0.18, destroyed 0.07.
  - **Still to come:** rule 1, the six-task score, is still running and decides the verdict.
- **20 Dec, about 07:40: D3's mask scoring crashed once; fixed and restarted.**
  - **The crash:** the first full run crashed at 07:32 on one unreadable benchmark photo (`tuscaloosa_tornado_00000278_pre_disaster.png`). Answers were saved only at the end, so 27 minutes (about 0.5 GPU h) were lost.
  - **The fix:** an unreadable photo now gets a blank answer, counted wrong, as B3's and B6's scoring already did. Each answer is saved as it is made.
  - **Now:** the second try started at 07:37. The six-task run is unaffected, because its scorer already handles this photo.
  - **Clean-up:** a 771 MB copy of checkpoint 79 in the crashed output was deleted (it is on Hugging Face).
- **20 Dec, about 07:00: D3's training finished; its scoring smokes are running.**
  - **Training:** finished 06:51 on acc2, all 79 steps, about 17.4 GPU h over two sessions. The final adapter is on Hugging Face (`d3-talk-draw/final`), and the local copies were deleted after the log confirmed the uploads (2.1 GB).
  - **Losses:** total 0.63 and answer loss 0.29 at the end. The Dice loss stayed near 0.85 all of session 2, so the drawn masks overlap the true ones poorly; the mask rules look hard. Details in the [D3 README](Future_Work/D3_talk_and_draw/README.md), "Status".
  - **Scoring:** both scoring notebooks' smoke tests ran clean (06:58 to 07:03).
    - D3's answers are clean option letters.
    - Intact-class masks reached gIoU 0.51 on 12 requests (too few to judge).
    - The full runs started at 07:03 (six tasks, about 4 to 6 h) and 07:04 (masks and counting, about 2 h), side by side on acc2, with 21.7 GPU h left this week.
- **20 Dec, about 06:25: the README's website pictures now come from the live site.**
  - **New screenshots:** 19 of aftermap.vercel.app (headless Chrome, 1440 × 900), in `Wireframes/live/`. They replace the first prototype's shots in README sections 1 to 3 (Home, six How it works steps, four Explore views, the six event maps, Try it, Reports).
  - **Captions checked against the live pages:**
    - Home is now the 3D point-cloud city.
    - Step 7's photo is faded by design, and it now reads 0 wrong among 1,027 numbers in 60 reports.
    - Try it quotes the site's own 2.1 to 5.5 s, and notes that the screenshot's headless run took 10.4 s.
  - **Website README:** `T3_Website_v2/README.md` lines 5 and 6 rewritten. The 3 Dec night scene was removed on 9 Dec; the line now describes the point-cloud city, the hero and the six stages.
  - **Then also changed (about 06:38, Abrar's yes; live since the 06:39 push):** the live site's own "Where it runs" pictures on Home.
    - Replaced: the first prototype's screenshots in `public/showcase/`, with three of the live site (Explore laptop, Explore at phone size, Try it result).
    - New file names, so caches can't keep the old ones.
    - Checks: `Home.tsx` paths updated; type check, lint, facts (63), self-checks and the build pass; the section was checked on the local build.
    - Goes live with the next push.
- **20 Dec, about 06:00: README brought up to date.**
  - Added: the live site link and the final report and presentation, in the top bar and the updates table.
  - Section 3: now names `T3_Website_v2/` as the live site's source, with what it gained after the screenshots.
  - Section 4.7: now runs to 20 Dec, with the report rewriting, D4 v1, B5, C6 + D9 and C5, plus the three trainings running.
  - Run steps: now for `T3_Website_v2/`.
  - Repository guide: now lists `Future_Work/` and the four core docs it was missing.
  - No personal names, and every new link resolves.
- **20 Dec, about 05:45: two sentences added to the paper (Task B done).** "Needs a look" (A3) ends the Damage maps section. Damage against shaking (C5) is the new "Earthquakes" paragraph in Limits and Scope, citing the USGS ShakeMap Manual (added to `references.bib`). Both are approved text, not drafts. The PDF rebuilds with no errors or undefined references (13 pages). Also: four local smoke-test checkpoints deleted (2.6 GB; only git-ignored files), and the `.gitignore` line naming an AI tool reworded to a pattern that still ignores the same file.
- **20 Dec, about 05:40: C5 passes, and accounts 4 and 5 can now train the 3B.**
  - **C5 (does damage follow shaking?):** [README](Future_Work/C5_shaking_damage/README.md).
    - Data: the USGS ShakeMap for the 2017 Puebla earthquake (the preferred 2020 Atlas version, git-ignored under `data/`) and the 119 Mexico City test tiles with coordinates.
    - Result: true damage rises with shaking, Spearman 0.284, permutation p 0.001 (rule ρ > 0, p < 0.05; I expected 0.15 to 0.3 and gave it an even chance). That's 0.16% of buildings damaged in the least-shaken quarter of tiles and 0.73% in the most.
    - Our map: its damaged share rises too (6.7% to 16.3%), but it's 25 times the true rate on this event.
    - A paper sentence is waiting for Abrar (Task B in [Abrar_Hands_On_Tasks.md](Abrar_Hands_On_Tasks.md)).
  - **Accounts 4 and 5:** the two files the 3B training reads from private notebook outputs were copied as private datasets, `tamannamou123/l2-step1-teacher-files` and `torshaalam/l2-step1-teacher-files`. They're the same as Kaggle's outputs, checked by hash. Notebook copies for those accounts get built when a session moves there.
- **20 Dec, about 05:35: Abrar's decisions; his hands-on tasks written up in [Abrar_Hands_On_Tasks.md](Abrar_Hands_On_Tasks.md).**
  - **Decided:**
    - Kaggle queue re-push after 10 minutes (was 3).
    - ShakeMap download for the 2017 Puebla earthquake (C5): yes.
    - Paper route: ICCV 2027 main paper first (deadline expected early March 2027), plus a 4-page EarthVision 2027 workshop paper.
    - Ridita reads both packets (D4 citation labels, and the rewrite reading).
    - The access-route report run (D9 on GPU): only if crucial for the paper. It isn't, so it's skipped.
    - Accounts 4 and 5 may train the 3B.
    - The poster and the website mockup merge stay parked.
  - **Waiting on Abrar:**
    - Task A: mark B6's 50 explanations;
    - Task B: approve the "needs a look" (A3) sentence;
    - Task C: review the paper's 16 draft paragraphs;
    - whether to delete four local smoke-test checkpoints (2.6 GB).
- **20 Dec, about 05:30: second sessions running; Tamanna's Bangla review came back unchanged.**
  - **Second sessions:** D3 and B6b started 22:41 (19 Dec) after about 8 h in Kaggle's queue; B3b started 01:04.
    - D3 ends about 07:30, then its two scoring notebooks run on acc2.
    - B6b ends about 09:15 and B3b about 11:35; both need more sessions next week.
  - **Tamanna's Bangla review:** uploaded 18 Dec 20:45 (`Tamanna_task_2/Bangla_review_11Dec/site_bangla_strings_tamanna - site_bangla_strings.csv`), but the sheet is the original unchanged: 0 corrections, 0 notes, no rows added for the pages. To ask her whether that means "all fine" or whether the filled copy didn't upload.
- **19 Dec, about 16:50: all three trainings between sessions; Kaggle is short of T4s.**
  - **Session 1 results:**
    - B6b: step 45 of 217, loss 1.82 → 0.73, trained on 1,521 of B6b's new explanations (B6: 1,650 of its old ones);
    - B3b: step 41 of 228, loss 1.74 → 0.72; projected 58.3 GPU h in all;
    - D3: step 44 of 79.
    - Each pushed its last checkpoint to Hugging Face, and the local copies were deleted.
  - **Queue:**
    - B6b and B3b's second sessions are queued; the watchers re-push every 3 minutes, up to 60 times.
    - D3's second session queued from 14:35 through 20 re-pushes. At 16:03 Kaggle's rate limit refused a re-push after the queued copy had been deleted (as on 30 Nov). A retry loop now pushes again every 2 minutes until it is accepted, then the usual watcher takes over.
    - Nothing is lost: each resumes from its last checkpoint on Hugging Face.
- **19 Dec, about 16:30: D3's scoring notebooks built, to run on acc2 when training ends (about 23:15).** Details in the [D3 README](Future_Work/D3_talk_and_draw/README.md), "Scoring".
  - **Six tasks (rule 1):** B6's score notebook with D3's adapter beside today's 3B.
  - **Drawn masks (rules 2 and 3):** a copy of the training notebook with an evaluation switch. It counts from masks on the 2,002 fair questions against the blind rule, and scores gIoU and cIoU on the held-out scenes' drawing requests.
  - Both notebooks build, every code cell parses, and the scoring cell runs on made-up rows.
- **19 Dec, about 14:35: D3 session 1 done (step 44 of 79); session 2 started on acc2.**
  - Session 1 ended at its 10.5 h limit and pushed checkpoint-44 to Hugging Face (`d3-talk-draw/checkpoints/`). The local copies of checkpoints 40 and 44 were deleted after the push was confirmed.
  - **Losses, step 1 to 44:**
    - total 5.92 → 0.63;
    - answer loss 4.92 → 0.18;
    - mask binary cross-entropy 0.86 → 0.12;
    - Dice loss 0.96 → 0.89, falling only slowly, so the drawn masks still overlap the true ones poorly. The scoring notebook after training will show whether that matters.
  - Projected total: 18.9 GPU h. Session 2 needs about 8.7 h for the remaining 35 steps.
- **19 Dec, about 08:40: C6 + D9 (roads that may be blocked, open routes, street-level facts) pass on the 4 located gallery pairs.** Details in [`Future_Work/C6_D9_access_routes/`](Future_Work/C6_D9_access_routes/README.md). CPU, no downloads: it reads the OpenStreetMap data D6 stored with the site.
  - **The test:** a road stretch "may be blocked" within 20 m of a destroyed building. Our map's marking against the true labels' scores **F1 0.668** (rule at least 0.60): Santa Rosa 0.968, Moore 0.828, Palu 0.327 (our map misses destroyed buildings there), Harvey 0 (a flood: no destroyed buildings on our map, as expected).
  - **Open routes:** 5 of 12 hot spots can be reached on open roads; for the other 7, open roads get within 34 to 118 m.
  - **Facts:** the nearest medical, emergency and school or community-centre sites to each hot spot, with distance and direction, as code-made fact blocks the report flow can take.
  - **C5 (earthquake shaking)** needs the USGS ShakeMap for the 2017 Mexico earthquake, a download that needs Abrar's OK. 119 Mexico test photos have coordinates.
- **19 Dec, about 08:00: report rewriting passes all three rules.** The wording check now works inside the report flow like the number check. Details in the [A1 README](Future_Work/A1_report_wording/README.md), "Report rewriting".
  - **Run:** 10 held-out test pairs, 60 reports, about 1.5 GPU h on acc3; all scenes exit 0, no outside network calls.
  - **Flags:** 0 in the final reports (rule at most 15; 7 Dec: 144 in 42 reports).
  - **Numbers:** 0 of 1,038 wrong (rule 0).
  - **Words:** 96.6% kept (rule at least 85%).
  - **Inside the flow:** the first drafts had 55 flagged sentences in 35 sections; the second answer cleared 24 sections (69%), and the guard removed 12 sentences. Fixing early sections stops a made-up phrase from being copied into the later reports, which is why there were 55 first-draft flags, not 144.
  - **What the checks can't see:** one rewrite turns a share of buildings into a share of the area; no rule covers it.
  - **A person's reading:** 20 rewritten sections (`rewrite_run/read_packet/`), about an hour, no AI; reported, not gating. Abrar to choose a reader.
  - **Paper:** a DRAFT 19 Dec sentence in Reports replaces "it does not yet rewrite them"; a note at the Conclusion's next steps.
- **19 Dec, about 07:30: D4 v1 (the guideline graph's next version) built and run on the PC; its last test waits for a person's labels.** Details in the [D4 README](Future_Work/D4_wording_graph/README.md), "v1".
  - **Survey first:** the reports rarely name hazard-specific actions, but cite guideline passages 278 times. So v1 checks **citation fit**: a cited passage must be about what its sentence claims.
  - **Citation fit: 35 flagged citations** on the 60 reports (expected 10 to 40), for example the Sphere debris passage cited for "standards for housing". The first run found 9, until citation lines standing on their own were judged with their sentence; both counts are reported.
  - **Action against the hazard:** 0 flags (expected 0 to 3).
  - **Rule (a):** unchanged at 78 of 82, 0.50.
  - **Graph-guided retrieval:** no gain (23 of 30 found, keyword ranking alone 24, hybrid 27, fused 26); the hybrid search stays.
  - **Rule (c), at least 80% of flags real:** waits for a person to label the blind 45-item packet in `Future_Work/D4_wording_graph/label_packet/` (30 flagged citations, 15 unflagged controls, about an hour, no AI). Abrar decides who labels.
- **19 Dec, 06:04: B6b, B3b and the report rewriting launched after the reset** (hours now acc1 45 h, acc2 30 h, acc3 30 h).
  - **B6b step 2** on acc1, session 1.
  - **B3b full run** on acc3, session 1. Its smoke test passed at about 04:10: the cap took the exact-count examples from 7,103 to 4,278 ("1" from 1,662 to 300); gradient norms 0.24 and 0.51; peak memory 5.7 GB; projected 53.7 GPU h.
  - **Report rewriting** on acc3, beside B3b.
  - **D3** has been running on acc2 since 04:03.
- **19 Dec, about 04:10: report rewriting built and checked on the PC, to launch on acc3 after the 06:00 reset (next in Abrar's order after D3).**
  - **What:** `Offline_RAG_KR2/disasteller_offline/ten_wording_flow.py` (new; `ten_flow.py`, `fixed_flow_c4.py` and the A1 checker are unchanged) puts the A1 wording checker inside the report flow. A flagged sentence joins the section's problems, so the 7B is asked once more; a sentence still flagged is then removed by a last guard.
  - **Notebook:** `Future_Work/A1_report_wording/rewrite_run/`, a named copy of the 7 Dec ten-scene notebook; the two new files travel inside it. Internet off.
  - **Checked on the PC** (`test_rewrite_flow.py`):
    - earlier reports don't count as support;
    - the guard removes exactly the flagged sentences;
    - the checker still finds the 7 Dec reports' 144 flags;
    - if the 7B fixed nothing, the guard alone would keep 91.0% of the words.
  - **Rule and expectation:** A1 README, "Report rewriting": at most 15 flags in the 60 new reports (against 144), 0 wrong numbers, at least 85% of the words kept.
- **19 Dec, about 04:05: D3's full run started on acc2, and B3b's smoke test on acc3** (both before the 06:00 reset, with enough of the old week's hours left to reach it). B6b waits for 06:00 (acc1's 1.49 h left might not last).
- **19 Dec, 04:00: the week's GPU runs are built for the 06:00 reset (Abrar's "start the other tasks").**
  - **D3, the full run, on acc2** (not acc1 as planned, which keeps acc1 free for B6b). About 79 steps at about 15 minutes each, so about 20 GPU h in two sessions; it resumes from Hugging Face `d3-talk-draw/`. Smoke 3 passed on 17 Dec. Rebuilt with `build_d3_notebook.py --owner abrar2222864642 --full`.
  - **B6b step 2, the 3B retrained on step 1's 1,593 explanations, on acc1.**
    - Built: `build_b6b_train_notebook.py` → `B5_B7_skills/b6b_train_3b/`. It is B6's training notebook (six sessions on acc1, untouched), with the explanations file (`b6b-why-explanations/full/`), the Hugging Face folders (`b6b-two-skill/`, so it can never resume from B6's checkpoints), the working folder and the first cell changed. Every changed string is asserted.
    - Hours: about 58 GPU h, so about 4 sessions this week (45 h) and the rest next week. Rule and expectation are in the B5–B7 README, "B6b".
  - **B3b, on acc3.**
    - Why acc3: a check on 19 Dec showed acc3 can read both kernel inputs (acc1's 7B teacher answers, acc2's options re-run); acc4 and acc5 can't. `build_b3b_notebook.py --acc3` writes `b3b_train_acc3/`, the same notebook (cells hash-identical to acc1's), with acc3's token dataset attached.
    - Order: the smoke test first (the per-count cap is new code), then the full run, about 55 GPU h (3 sessions this week, 30 h).
  - **This week:** about 95 of 165 GPU h. acc4 and acc5 have no access to the 3B's training inputs, unless acc1's teacher notebook is shared with them.
  - **Before the runs:** the read-only Hugging Face storage audit is running on acc1 (CPU), since three trainings will push checkpoints to the same private repo, which has a 100 GB cap.
- **18 Dec: the poster is Abrar's own job (a team decision).** This corrects the 12 Dec entry: no groupmate versions are awaited. Ridita's 11 Dec plan (`others/poster/poster samples/Poster_sections_plan.pdf`: 12 parts, a layout sketch, design rules) is input to it. Mockups B and C stay parked until Abrar resumes the poster. The only open teammate task is Tamanna's website Bangla review (11 Dec, not yet returned).
- **18 Dec, about 01:30: B5 closed at one sentence in the paper (Abrar's call).**
  - **The sentence:** the Conclusion says Bangla reports look within reach. A dedicated translator, IndicTrans2 (its authors' rotary-position release), translated 97% of the lines of the 60 test reports with every number and guideline ID unchanged; the wording hasn't been checked by a Bangla reader.
  - **Paper:** the reference was added to `references.bib`, checked against arXiv 2305.16307 and OpenReview (TMLR). The paper builds with no undefined citations.
  - **Not doing:** no site change, no reader check, no further runs.
- **18 Dec, about 01:00: B5 passes with IndicTrans2.**
  - **Result:** a dedicated translator in the checked harness left 3.1% of pieces in English (52 of 1,671; rule at most 5%). 0 numbers added, 0 IDs lost, 0 dropped; 88.6% of paragraphs entirely in Bangla; 3.5 minutes on one T4.
  - **Why it works:** no looping and no echoed instructions. The 51 cut-offs are long pieces copied through in English.
  - **Try 1** crashed: out of memory in beam search, and the secret wasn't readable. Both were fixed for try 2.
  - **Model:** both tries ran the IndicTrans2 authors' rotary reproduction. The official model still didn't load: the token likely lacks gated-repo read permission.
  - **Next, if Abrar wants:** Tamanna checks a sample of the Bangla, then the site's Reports page could offer it. [B5–B7 README](Future_Work/B5_B7_skills/README.md), "B5 with IndicTrans2".
- **18 Dec, about 00:30: B5 with IndicTrans2 is running on acc2 (Abrar's "okay try this").** A dedicated English-to-Bangla translation model (AI4Bharat, about 1B parameters) replaces our 7B inside the same harness: line by line; `<ID1>` placeholders, the model toolkit's own form; any failing piece kept in English. Checked on the PC with a fake translator first. Rule: at most 5% of the 1,671 pieces stay in English, 0 numbers added, 0 IDs lost; expected 1 to 5%. [B5–B7 README](Future_Work/B5_B7_skills/README.md), "B5 with IndicTrans2".
- **17 Dec, about 23:35: B5's second version fails its 5% rule: 12.5% of pieces stayed in English; every number and ID is right.**
  - **Kept in English:** 209 of 1,671 pieces (expected 2 to 7%); 63% of paragraphs entirely in Bangla. 0 numbers added, 0 IDs lost, 0 numbers dropped; 22 minutes.
  - **Why:** the 7B loops on about 1 sentence in 12, repeating a phrase until the cap (138 of 139 cut-offs), and sometimes copies the instruction instead of translating (64 placeholder failures).
  - **Decision:** the site keeps the code-written Bangla summary. A dedicated offline translator (for example IndicTrans2) in the same harness is the next option, about 1 GPU h after the reset, if Abrar wants it. [B5–B7 README](Future_Work/B5_B7_skills/README.md), "B5 second version".
- **17 Dec, 23:00: B5's second version is running on acc3 (Abrar's go).** The full run's own log showed the main cause of its failures: 107 of 430 paragraphs hit the output cap and were cut off (200 of the 271 dropped numbers, 64 of the 85 lost IDs, 70 of the 78 added numbers). The second version translates line by line, swaps numbers, citation IDs and file names for placeholders, raises the cap to about twice the longest Bangla seen, and keeps any failing piece in English. Run against a fake model on the PC first (this caught a masking bug). Rule: at most 5% of the 1,671 translated pieces stay in English, 0 numbers added and 0 IDs lost; expected 2 to 7%. Details in the [B5–B7 README](Future_Work/B5_B7_skills/README.md), "B5 second version".
- **17 Dec, about 09:30: two fixes to the website after Abrar's check of the live site (pushed 9dce375c4), for the next push.**
  - **The bar stopped tucking after a click.** A nav link clicked with the mouse keeps focus after the page changes, and the bar was set to stay while any focus was inside it. So it stayed open on every page after the first click, including back on Home. Now only keyboard focus (`:focus-visible`) keeps it. Checked by clicking through all seven pages in headless Chrome: it tucks on each; keyboard Tab still brings it back.
  - **The tab icon stayed the old one for returning visitors.** The live server already sent the new icon. But the site's offline service worker answers a file it has cached by its path, and browsers keep their own icon cache by address. So the icon now has a new name, `icons/tab-icon.svg`; the old `favicon.svg` is removed.
- **17 Dec, about 09:30: B5's full Bangla run fails all three rules; B6b's new explanations and D3's smoke 3 pass.**
  - **B5** ([README](Future_Work/B5_B7_skills/README.md), "B5 full run"): the 7B translated all 60 reports (430 paragraphs, 43 min).
    - 78 numbers added (rule: 0), 68 of them in two paragraphs where it looped.
    - 6 paragraphs mostly English (rule: none).
    - 85 of 280 citation IDs lost (rule: none).
    - 18.7% of numbers dropped.
    - It also changes meaning ("EMS-98 grade" became "soil coordinate").
    - The site's Bangla summary stays the code-written one. A second version (placeholders for numbers and IDs, a length cap, the English kept where a paragraph fails; about 1 GPU h) waits for Abrar's go.
  - **B6b step 1** (same README, "B6b"): 1,593 of 2,000 teacher explanations kept (79.7%; expected 65 to 80%). 136 raw ones (6.8%) still named a hidden source and were all rejected, so 0 kept do (B6: 942 of 1,724). Step 2, the 3B's retraining (about 58 GPU h), after the 19 Dec reset.
  - **D3 smoke 3** ([README](Future_Work/D3_talk_and_draw/README.md), "Smoke tests"): passes its rule. The scaler skipped 3 steps (expected 3 to 6), then gradients were finite with the learning rate on. The answer loss fell from 4.99 to 0.85, mask BCE from 0.85 to about 0.5. Peak memory 6.3 GB; full run projected at 20.1 GPU h (two sessions on acc1 after the reset). Gradient norms of 1.6 to 12 are clipped at 1.0.
- **17 Dec, about 06:30: the website's top bar tucks away on scroll with an elastic motion, and the tab icon comes from the 10 Dec mockup (both for the next push).** Details in [`T3_Website_v2/DESIGN_DECISIONS.md`](T3_Website_v2/DESIGN_DECISIONS.md), "17 Dec additions".
  - **Top bar (Abrar's pick A, "disappear"):** on every page, once scrolled past its own height, the bar leaves; it comes back while the pointer is over its place, when a touch screen scrolls up, and while keyboard focus is inside it. Going, it widens 4%, squashes to 78% height, dips about 3 px and shoots up as it fades (0.4 s). Coming back, it drops about 9% past its place and settles on a spring while the squash wobbles out (stretches about 7%, then settles; about 0.4 s to rest). Checked frame by frame in headless Chrome (animations paused at set times), centred at 1440, 1920, 390 and 320 px wide, and fade-only under reduced motion. `npm run typecheck` and `npm run build` pass (Vercel builds its own copy from the source on push).
  - **Tab icon:** only the tab icon, taken unchanged from `aftermap_home_8part_restructure_mockup.html` (the plain isometric cube with the orange side). The app and home-screen icons and the bar's brand mark are unchanged. On a light tab strip the cube's pale faces almost vanish, as in the mockup.
- **17 Dec, about 06:30: D3's smoke tests 1 and 2 had both steps skipped by fp16's loss scaler; smoke 3 (12 steps) is running on acc2.** Loss finite (6.35, 6.21), gradient norm `nan` on both steps, learning rate still 0, peak memory 6.0 GB, projected full run 18.6 GPU h. B3's smoke test had one such step and trained normally; two steps can't tell a settling scale from a fault. Rule and expectation written before the run in the [D3 README](Future_Work/D3_talk_and_draw/README.md) ("Smoke tests"). The tiny CPU test moved into the repository ([`d3_tiny_test.py`](Future_Work/D3_talk_and_draw/d3_tiny_test.py)) and still passes with the fp32 head.
- **17 Dec, 04:53: the next model work started (Abrar's "start these").** About 12 GPU h are left until the 19 Dec 06:00 reset, so only what fits runs now; the rest is built and waits.
  - **B5, full Bangla reports (running, acc3):** all 60 reports of the ten held-out test pairs (430 paragraphs, 1,446 numbers, 280 citation IDs) translated by our 7B, the route the probe passed. Rule and expectation written first (B5–B7 README, "B5 full run"). The smoke test (Turkey's Expert report) passed all three checks (0 added numbers, 0 lost IDs, 99.1% Bangla), but its wording shows translation errors the rule doesn't measure ("Expert Team Report" became "scholarship committee report"); a Bangla reader's review will matter.
  - **B6b, step 1 (smoke running, acc1):** the teacher's explanations again with a rule against naming masks or verified facts (942 of B6's 1,724 did, which is where B6's "verified mask facts" came from). The full step (about 4.2 GPU h) follows on acc1; the 3B's retraining (about 58 GPU h) after the reset.
  - **B3b (built, waits for the reset):** B3 with at most 300 exact-count examples per count ("1" from 23% to 7% of 4,278 examples); about 55 GPU h. Rule and expectation in the B3/B4 README.
  - **D3 (data checked):** 30,156 usable referring-segmentation entries (optical, held-out scenes excluded, 6,536 scenes), 95% of them building-damage masks. The notebook is a day's work; 60 to 100+ GPU h.
  - **B8:** not started; needs its DPO data design first.
  - **Next week's 165 GPU h** fit B6b's training and B3b, plus part of D3 or B8: Abrar to choose the order.
- **17 Dec, 04:30: the paper gets Table 6 (the later tests) and the Q&A prep gets the 10 to 16 Dec results.** Table 5 still lacked the post-8-Dec results (the 12 Dec pass left them out). Added to `others/CVPR_paper/figures/generate_tables.py`, each row read from its result file with the path in a LaTeX comment: GRPO's second design, exact-count training (with the second-seed check), free-form queries, the VLM encoders as graders, the neighbour graph, the VLM encoder as the map's encoder (frozen and fine-tuned), open footprints (as finder; with an after-only grader), and the drone runs (epoch fixed at the last; new storm). With them Table 5 overflowed its page by about 9 cm, so they became a new **Table 6** (`tab6_future_work.tex`); Tables 1 to 5 regenerate byte for byte as before. `main.tex` cites it in What Didn't Work (`% DRAFT 17 Dec`). Builds with no errors, **13 pages**: `others/CVPR_paper/CSE499B_Final_report_draft_17Dec.pdf` (Table 6 on page 11, checked visually). `Ablation_Study_Reference_and_QA_Prep.md` §6b: nine likely questions on D2, B3, B6, A1, D1, D5, D8, B1 and B2, with plain answers and numbers. The two keep-warm breaks (16 Dec 14:11 to 15:34, 22:58 to 03:26) match the laptop's Modern Standby pausing the editor; noted for Abrar.
- **16 Dec, about 03:40: D2b verdict: step 1 passes, step 2 fails; E9's hybrid stays.** Both seeds finished 3 epochs and their final evaluations (seed 42 on acc4: Kaggle let the session finish after the account's hours reached zero, so the acc1 rerun wasn't needed; seed 7 on acc5). On the 605 clean pairs with TTA: destroyed IoU 0.3672 / 0.3682 against R11's 0.2692 (step 1 passes), mIoU 0.611 / 0.613; in the hybrid 0.3871 / 0.3900 against E9's 0.3905 (step 2 fails, needs +0.005). Against frozen D2a: +0.004 / +0.014 (mean +0.009, within the 0.013 seed noise), and nothing on xBD photos (0.429 / 0.434), the only photos where the hybrid uses a map model. Expectation (0.35 to 0.39; step 2 passing only at the top): hit, but the guess that fine-tuning helps most on xBD photos was wrong. About 40 GPU h for both seeds. Scored by `d2b-compare.ipynb` (it rebuilt R11, E9 and D2a's published numbers first). Docs and a paper draft sentence updated.
- **15 Dec, 18:59: D2b, epoch 2 of 3 done on both seeds; third sessions running.** In-training validation (645 photos, single view): seed 42 mIoU 0.5908, destroyed 0.3539 (epoch 1: 0.5901, 0.3489); seed 7 0.5908, 0.3618 (0.5936, 0.3503). Seed 42's third session on acc4 (from 18:25, 7.1 h left) likely runs out during the 2.3 h final evaluation (D2a's took 136 min); epoch 3 is pushed before it, and the evaluation alone would then rerun on acc1 (a copy is built). Seed 7's third session on acc5 (from 18:59, 9.4 h, enough for both).
- **15 Dec, 12:13: D2b seed 42, epoch 1 of 3 done; session 2 pushed (acc4).** Epoch 1 took 5.9 h with validation (5.3 h projected), so each 11.3 h session fits one epoch and a seed takes three sessions (about 19.5 GPU h). After epoch 1 (645 photos, single view, in training): mIoU 0.590, destroyed 0.349 (D2a's final: 0.596, 0.361); not the verdict. Seed 7: sessions 2 and 3 move to acc3 and acc5 (notebooks built). Results expected around 01:00 to 02:00 on 16 Dec.
- **15 Dec, 05:54: D2b's two full runs pushed (seed 42 on acc4, seed 7 on acc1).** The smoke test needed two tries: the first stopped at LoRA on Kaggle's old torchao (the October clash; fixed by removing torchao first, as the 3B's notebooks do), after the T4 queue held it from 02:18 to 04:57 (22 re-pushes, then a short Kaggle rate limit). The second passed (05:24 to 05:52): warm start from D2a's decoder, LoRA on 64 layers, 12.5 s per full-size step, 8.6 GB peak, about 5 h per epoch. Budget 3 epochs per seed (about 17 GPU h each); each run's first session (11.3 h) covers two epochs, the second the third epoch and the evaluation (seed 7's second session on acc3 or acc5). Details in the [D2 README](Future_Work/D2_vlm_change_backbone/README.md).
- **15 Dec, 02:18: D2b started (Abrar's "go 2"): smoke test on acc4.** The 3B's vision encoder fine-tuned with LoRA (rank 16 on all 32 blocks' attention) as the damage map's encoder, **warm-started from D2a's trained decoder** (same seed) instead of 15 epochs from scratch: 15 epochs would take about 70 GPU h per seed, beyond the 55 h left before the 19 Dec reset. The warm start is LP-FT (Kumar et al., ICLR 2022) and makes D2b against D2a a clean ablation. Epoch budget (3) to be set from the smoke test's projected epoch time. Rule unchanged (D2a's two steps). Expectation written first in the [D2 README](Future_Work/D2_vlm_change_backbone/README.md): 0.35 to 0.39 destroyed IoU, step 2 passing only at the top. Notebook built by `build_d2b_notebook.py`; LoRA set-up checked on a tiny random encoder on the PC first.
- **15 Dec, about 02:05: seed-7 reference scored: the two seeds count the same without options, so B3's gains are its training.** Today's recipe with seed 7, same 2,002 questions, no options: exact 22.63%, snapped 35.46%, mean error 4.07 (seed 42: 21.90%, 35.60%, 4.12; paired `p` 0.058, 0.90, 0.50). B3 against seed 7: snapped `p = 0.0005`, error `p = 2e-8`, exact `p = 0.13`. So B3's better snapped accuracy and mean error hold against both seeds; B3 still fails its rule (below the blind rule's 40.91%). Expectation (21 to 26%, 35 to 40%, 3.7 to 4.3; "stays near seed 42"): hit. Seed 7 says "1" to 1,401 questions, so the habit is the recipe's. Its last cell: only `disasterm3-qwen25vl3b-l2` is private (9.69 GB); every other repo is public. Outputs `B3_B4_counting/cs7_eval/full_out/`; acc1 idle.
- **15 Dec, 01:44: Hugging Face storage freed: 86.3 GB of finished runs' checkpoints deleted (Abrar's "clean HF").** `AbrarAlam/disasterm3-qwen25vl3b-l2` held 95.5 GB, which filled the free plan's private 100 GB. A read-only audit (`HF_storage_cleanup/hf-lfs-audit.ipynb`, Kaggle CPU) matched each large file to its paths: 652 files (86.3 GB) were used only by `checkpoint-<step>` folders of five finished runs (`b`, `b3-exact-count`, `b6-two-skill`, `c`, `c-s7`). A run's last checkpoint is byte for byte its `final`, so those files were kept. The clean-up (`HF_storage_cleanup/clean/hf-lfs-clean.ipynb`) redid the audit, removed 122 checkpoint folders in one commit and permanently deleted exactly those 652 files. Repo now **9.21 GB**; every `final` and every other kept file is still there (the run's last check flagged only the five emptied `checkpoints` parent folders, a fault of the check, not a loss). 01:46: B3's finished adapter is on Hugging Face as `b3-exact-count/final` (from its Kaggle copy; SHA-256 matches the PC's), and the PC's large copies are deleted (1.2 GB); the small tracked files of `checkpoint-239` stay.
- **15 Dec, 01:40: the wording checker (A1) is confirmed by a person.** Aryan's blind labels (pushed 13 Dec, merged into Abrar's push `c2c7df5a6`): 19 of 20 sampled flags wrong or unsupported (8 and 11, 1 misfire), against a bar of 18 fixed 10 Dec; the same letter as the agent's earlier labels on 16 of 20 (the 3 splits are road claims Aryan called wrong and the agent unsupported). Recorded in the [A1 README](Future_Work/A1_report_wording/README.md) section 4, the ledger, the plan, Team_Status and the README's future-work table. Paper: the Reports section, the contributions and the next steps get the result, each marked `% DRAFT 15 Dec` (replacing "the wording is not checked"); rebuilt clean, 12 pages, `others/CVPR_paper/CSE499B_Final_report_draft_15Dec.pdf`.
- **15 Dec, 00:52: seed-7 reference run pushed (acc1, Abrar's "go seed 7").** `B3_B4_counting/cs7_eval/cs7-eval-no-options.ipynb`, a copy of B3's evaluation scoring today's recipe retrained with seed 7 (`c-s7/final`, downloads only) on the same 2,002 counting questions without options, about 1 h. It shows whether B3's gain over seed 42 is bigger than seed noise; expectation written first in the [B3 and B4 README](Future_Work/B3_B4_counting/README.md). Its last cell lists the Hugging Face repo sizes (read only) for the storage clean-up.
- **15 Dec, 00:40: B3 and B6 written into the docs and the paper.** Docs: the B3 and B5–B7 READMEs, the comparison report §4.14, the future-work plan §0b, the ledger, Research_Directions §8.8, Team_Status and the README's future-work table. Paper: two paragraphs marked `% DRAFT 15 Dec` in `main.tex` (B3 in What Didn't Work; B6 in the Conclusion, its explanation sentence to keep only after Abrar's human check). Builds with no errors, 12 pages: `others/CVPR_paper/CSE499B_Final_report_draft_15Dec.pdf` (the FloodNet citation, undefined in the old build folder, now resolves). Both comparisons carry the seed-noise caveat from §4.12 (seed 7 of today's 3B scored 3.07 points above seed 42). The poster and its online guide pages are untouched (parked).
- **15 Dec, 00:30: B6 scored. Accuracy passes, and B6 beats today's 3B; the explanation check waits for Abrar.** Six tasks, 10,675 questions, same session: B6 45.50% against today's 3B's 43.74% (its rerun matched the stored score exactly); B6 alone right on 462, the 3B alone on 302, `p = 8e-9`. Gains on bearing bodies (+3.1), counting (+1.6) and relations (+6.3); damage reports −0.9 (not significant). That gain is within seed noise: today's recipe with seed 7 scored 46.81% (2 Dec), so B6 sits next to the two-seed mean (45.28%); the explanations cost no accuracy and add none. Normal answers stay short (1.8 words). Explanations: 32 of 50 pass the code fact-check (64%, teacher 86.2%), counting 1 of 10; 23 of 50 claim "verified mask facts" B6 never saw (copied from the teacher's prompt). Expectation: within about 1 point (missed, it came in higher); 50 to 80% explanations with counting hardest (hit). **Needs Abrar:** mark `human_faithful` in `B5_B7_skills/b6_score/full_out/B6-score/explanations_review.csv`. Write-up in the [B5–B7 README](Future_Work/B5_B7_skills/README.md). acc1 now idle.
- **14 Dec, 22:26: B3 scored with no options: fails its rule.** All 2,002 fair counting questions, one T4, 60 min (acc1). Exact 23.63% (today's 3B 21.90%), snapped 38.21% (35.60%), mean error 3.52 (4.12). Test 2 passes (mean error below 4.12, and below C4's 3.78); test 1 fails: snapped stays below the blind rule's 40.91% (B3 alone right 602, the rule alone 656, `p = 0.135`). Against today's 3B (seed 42), B3 is better on all three beyond chance (exact `p = 0.008`, snapped `p = 0.0008`, error Wilcoxon `p = 2e-7`), mostly on photos with 11 to 20 buildings, though part may be seed noise (seed 7 of today's recipe moved counting with options by +4.33 and was never scored without options); it still answers "1" to 1,365 of 2,002 questions. Expectation was exact 25 to 35% (missed low), error 3 to 4 (hit), snapped 38 to 45% (low edge), test 1 even odds. Today's 3B stays; B4 is not rerun on B3. Outputs: `B3_B4_counting/b3_eval/full_out/`; write-up in the [B3 and B4 README](Future_Work/B3_B4_counting/README.md). B6's full score still running on acc1.
- **14 Dec, 21:16: B3 trained (239 of 239), but Hugging Face's private storage is full; B3's evaluation started from a Kaggle copy.** B3's last session (acc2) reached step 239, then the push of checkpoint-239 was refused ("Private storage limit reached for user AbrarAlam") and the session ended with an error at 21:05. Nothing was lost: checkpoint-239 came back in the session's output (`b3_train_acc2/session6_out/`, every tensor present, size matches its header; last losses about 0.56). Its adapter went up as the private Kaggle dataset `abrarmohammedtanzim/b3-exact-count-final` (SHA-256 `51fb3905…`, checked inside the notebook), and `b3_eval/b3-eval-no-options.ipynb` now reads B3's adapter from there. Smoke test (16 questions) pushed on acc1 beside B6's score. **Needs Abrar:** free private space on Hugging Face (deleting a repo or making one public frees it; deleting files inside a repo doesn't), then B3's adapter goes up to `b3-exact-count/final`. Until then, any run that pushes to Hugging Face will fail the same way; B6's score only downloads.
- **14 Dec, 19:39: B6's full score pushed (acc1).** The smoke test (19:35 to 19:38, after 8 queue re-pushes) ran end to end: 42 questions, no overflowed answers (the 12 that once overflowed now give letters), normal answers 1.5 words on average for both 3Bs, none over 5 words; 3 of 5 explanations passed the code fact-check. The smoke also shows the code check is lenient: a type explanation that says "has not been affected by a hurricane" passed because it names the hurricane. The rule stays as written; the human check catches these. Outputs in `b6_score/smoke_out/`.
- **14 Dec, 19:07: B6 trained; its score started (smoke test).** B6's last session ended at 18:57 on acc1: step 217 of 217, last losses about 0.6 (from 1.72), with 1,650 checked "Explain your answer." examples beside option (c)'s mix. Checkpoints 210, 217 and `b6-two-skill/final` confirmed on Hugging Face; local copies deleted (outputs in `b6_train_3b/session6_out/`). The score notebook `B5_B7_skills/b6_score/b6-score-six-tasks.ipynb` (copied from `l2-step4-winner-benchmark.ipynb`, built by `build_b6_score_notebook.py`) runs B6 and today's 3B (c) side by side on the 10,675 benchmark questions, one per T4, then asks B6 to explain 50 held-out training questions and fact-checks them. Expectation written before the run in the [B5–B7 README](Future_Work/B5_B7_skills/README.md). B3's last session still running on acc2.
- **14 Dec, 16:00: B3 and B6 near the end.** B3 reached step 219 of 239 and B6 step 205 of 217 (checkpoints on Hugging Face, local copies deleted); their last sessions pushed on acc2 (8.6 GPU h left) and acc1 (21.5 h). Then B3's no-options evaluation and B6's score.
- **14 Dec, 15:45: D2a verdict (three seeds): beats R11, adds nothing to the hybrid; E9 stays, test not used.** On the 605 clean validation pairs with TTA, D2a scores destroyed IoU 0.363 / 0.354 (seeds 42 / 7; seed 123 0.343) against R11's 0.269 (step 1 passes), but in the hybrid in R11's place 0.387 / 0.388 against E9's 0.3905 (step 2 fails). Its gain is all on the sharper photos (Turkey 0.34 against R11's 0.00), which the hybrid already sends to find-then-grade ([D2 README](Future_Work/D2_vlm_change_backbone/README.md)). Disk: C: down to 177 MB; Abrar given a list of what can go (nothing deleted by me).
- **13 Dec, 00:25: D2a seed 42 finished (one seed, not yet the verdict).** The 3B's frozen vision encoder as the damage map's encoder, 15 epochs: on the 605 clean validation pairs with TTA, destroyed IoU **0.363** and mIoU 0.604, against R11's 0.269 and 0.581 (+0.094 and +0.024; the rule needs +0.013 with mIoU at most -0.005), far above the expectation (0.20 to 0.27). The verdict waits for seed 7 (its last session ends about 02:45), then the hybrid against E9 on validation, then the test pairs once ([D2 README](Future_Work/D2_vlm_change_backbone/README.md)).
- **12 Dec, 23:33:** D2a seed 123 at epoch 10 (in-training 0.321 destroyed at epoch 8), session 3 on acc5.
- **12 Dec, 19:05: D8 (b), the footprint map without a before-photo: fails; the test pairs were not used.** R9's self-check reproduced 0.5402 / 0.2874 exactly. On the 375 clean validation pairs: footprints + after-only grader destroyed IoU 0.265, mIoU 0.536; R9 with TTA 0.365 and 0.587 (rule: +0.013 destroyed, at most -0.005 mIoU). Worst on the wildfires (Portugal 0.035 against 0.279), whose footprints postdate the fires. The after-only U-Net stays the fallback ([D8 README](Future_Work/D8_open_footprints/README.md)).
- **12 Dec, 16:50: the footprint map without a before-photo (D8 b, Abrar's go) is being built.** The ±20 px search gained nothing (edges 0.488 against 0.490), so ±10 px is used, as fixed. Outlines drawn for 5,919 tiles (288,000 footprints; they reproduce (a2)'s 0.4898 exactly), uploaded as a private acc1 dataset; the notebook (step 9's grader, after-crop only, against the after-only U-Net, with a check that it reproduces R9's published 0.5402 / 0.2874) is in its smoke test on acc1. Also done on Abrar's go: the street-map line on the live site ("Outlines are from the photo's date; ..."), checks pass, live with the next push. D2a seed 7 reached epoch 10 of 15 (in-training 0.330 destroyed IoU at epoch 8, single view); seed 42 at 11, seed 123 at 5; all restarted.
- **12 Dec, 04:10: item 4 of Abrar's list (CPU research) done, all three parts.**
  - **A4, coordinates for the other 835 test pairs:** 545 found in tier 3 and fitted, all within 1 px (largest 0.026 px), from 9 events; 290 are in xBD's own test split, which this PC holds as images only. 978 of the 1,268 xBD test pairs now have coordinates ([A4 README](Future_Work/A4_coordinates_metres/README.md)).
  - **D8 (a2), footprints shifted onto each photo before scoring (rule written first): passes.** Shifted onto SAM 3's before-photo outlines, building IoU 0.548 against SAM 3's 0.507 on the same 433 pairs (unshifted 0.438); onto the after-photo's edges, 0.490. 192 shifts sit at the ±10 px search edge. (b) is next, for Abrar's go ([D8 README](Future_Work/D8_open_footprints/README.md)).
  - **D2a seed 42:** session 1 ended at epoch 5 of 15 (validation at epoch 4: 0.283 destroyed IoU, single view); outputs saved, local checkpoints deleted after the Hugging Face push; session 2 started on acc4 at 03:32.
  - **D6's 2 m check against OpenStreetMap's buildings (method written first; the shipped basemap files, no download): fails as written on all four pairs.** Single buildings sit 1.2 to 17 m from their nearest OpenStreetMap building, but the signed shifts are small (east -1.6 to +1.0 m, north -1.5 to +2.9 m): OpenStreetMap shows today's rebuilt buildings, and Harvey's area has only 51 mapped. No sign of a shift beyond about 3 m; a site note is proposed, not made ([D6 README](Future_Work/D6_offline_basemap/README.md)).
- **12 Dec, 03:35: the paper's Thursday-pass drafts written (item 2 of Abrar's list), for his review.** In `main.tex`, each marked `% DRAFT 12 Dec`: a "Labels and data" Limits paragraph (the dataset's share, from Research_Directions §9b); the drone paragraph's "untested" line replaced by B1's second look and B2's new-storm result (FloodNet cited); B4's second design and B7's free-form questions in What Didn't Work; the supervisor's D1, D5, D8 tests in the Conclusion. Builds with no errors, 12 pages: `others/CVPR_paper/CSE499B_Final_report_draft_12Dec.pdf`. `others/CSE499B_Final_report.pdf` is untouched. Not done: Table 5's new rows (it is generated by `generate_tables.py`), A3's sentence (waits on Abrar), A1 (waits on Aryan).
- **12 Dec, 03:10: docs carry the 10–12 Dec results (item 5 of Abrar's list).** `Model_Comparison_Report.md` gains §3.10 (D1a, D1c, D1b, D5, D8 a, A2, A3, D2a interim, B1, B2) and §4.14 (B3, B4, B6, B7, B5), and a line in its summary; the README's §4.7 becomes "Future work and what is running (12 Dec)", replacing the stale 7 Dec list. Nothing in the system changed.
- **12 Dec, 02:40: the poster started (Abrar's go), HTML only; Abrar makes the PDF from the final version, which goes in `others/` beside the other deliverables.**
  - **Samples downloaded** (local, git-ignored): 37 prize-winning posters in `others/poster/poster samples/` (8 CEDAR 2026, 1 CEDAR 2025, 2 UCL 2026, 26 #RSCPoster 2026), sources in its `SOURCES.md`.
  - **Mockup:** `others/poster/poster_mockup.html` follows the groupmates' 12 parts (`others/Poster_sections_plan.pdf`); every number checked against the final paper. Three directions to pick from, screenshots `others/poster/mockup_A_survey_sheet.png`, `mockup_B_night_band.png`, `mockup_C_plain_sentence.png`.
  - **NSU crest added** as a vector file (`others/poster/assets/nsu_monogram.svg`, from Wikipedia's copy; NSU's own site has only a 115 × 138 px version). Abrar moved the sections plan into `others/poster/poster samples/`, which is git-ignored.
  - **Abrar's picks:** B and C both, in A's font (Archivo) and A's blue for the numbers; the live-site QR once. Added from the 14 winners read at full size: contact line, problem icons, a U-Net / ours / truth grid on a Turkey pair, a 44% donut for the counting audit, a key points strip, next steps, the paper's title (notes in `poster samples/SOURCES.md`).
  - **03:50, on Abrar's request:** a Stanford-style banner on top of B and C (NSU crest left; title, team and supervisor centred; university, department and course right) and every part boxed under its own heading bar (short name in the bar, the finding just under it).
  - **15:25: contact line set** (Abrar's NSU and personal emails, his choice). **B and C parked until the groupmates send their versions** (Abrar, 12 Dec); no poster changes until he says so.
- **12 Dec, 02:30: D2a interim (not a result).** Seed 7's first session did 4 of 15 epochs. Its in-training validation (645 images, single view) reached destroyed IoU 0.290 and mIoU 0.536 at epoch 4, against R11's 0.206 and 0.500 at epoch 4 (R11's final epoch 40: 0.291 and 0.581). That is above D2a's expectation (0.20 to 0.27). The verdict waits for the final epoch, TTA, the 605 clean pairs and both seeds. [README](Future_Work/D2_vlm_change_backbone/README.md).
- **11 Dec, evening.**
  - **The push didn't happen:** GitHub's `main` is still `5a297bbba`; the site changes wait for Abrar's `git add`, `git commit`, `git push`.
  - **Moore 120 located** from its tier-3 label on this PC (A4's functions; corner error 0.008 px): the Google Maps link and the street map now cover 4 pairs. Midwest 287 is in no xBD copy we have.
  - **D8 (a) fails:** footprints 0.438 building IoU against SAM 3's 0.507 on 433 test pairs; a shift check shows 2 to 3 m misregistration explains much of it ([README](Future_Work/D8_open_footprints/README.md)).
  - **D2a built** (the 3B's encoder, frozen, as the damage map's encoder, R11's recipe). The third smoke test passed after two fixes (transformers 5's window-order function; a half-precision overflow on full-size photos). Full runs from 19:00: seed 42 on acc4, seed 7 on acc3, beside D1b (Kaggle runs two GPU sessions per account); both resume after the reset. [README](Future_Work/D2_vlm_change_backbone/README.md).
  - **Live site checked after Abrar's push (66fa27e66):** arrow, 4 Google Maps links, 4 street maps, 0 outside requests, no console errors. Returning visitors get the new version through the site's "Reload to update" button, or Ctrl+Shift+R.
  - **S1, the site merge, written up** as a future-work item ([README](Future_Work/S1_site_merge/README.md)).
- **11 Dec, afternoon: Abrar's decisions carried out.**
  - **Deleted:** `Phase2_Plan.md`, `Next_Steps_Roadmap.md`, `Final_Deliverables_Plan.md` (in git history at `5a297bbba`). The links to them in the README and the live docs were fixed; dated records keep their mentions. Team_Status stays (teammates hold live tasks, including the poster's first draft).
  - **Live site, with the next push:** the hero's down arrow (the original hero's square button; the scan pulse stays in CAD Inspect); D7's "Open in Google Maps (online)" on Harvey, Palu and Santa Rosa; D6's offline "Street map" on the same three pairs. `npm run deploy:check` and `npm run browser-check` pass, with 0 outside requests.
  - **D8:** Microsoft's building footprints for all 10 located events downloaded (30 files, 838 MB, git-ignored); experiments (a) and (b) next.
- **11 Dec, late morning: runs and decisions.**
  - **D1b, the 3B's encoder fine-tuned with LoRA as the building grader: fails, but close.** Held-out grade IoU 0.618 to 0.625 (ResNet-50s 0.626 to 0.631; frozen 0.574). On the 605 validation pairs: D1b alone 0.3380, E9 + D1b 0.3848, against E9's 0.3905 (the rule needs +0.005). All three expectations met. Test not used. [README](Future_Work/D1_vlm_grader/README.md).
  - **B2, the drone models on a new storm (FloodNet, Hurricane Harvey): does not transfer on every seed.** On the 383 test photos with their own scale, building IoU 0.609 and 0.557 pass the 0.47 bar, seed 42 fails at 0.286 (false alarms on wet ground); the mean 0.484 passes; R9 0.527. B1 also calls about half of the undamaged buildings damaged (R9: 8%). Masks are numbered 0 to 9 (checked from all 448). [README](Future_Work/B2_drone_new_storm/README.md), with a proposed Limits sentence.
  - **D1c, the 7B's frozen vision encoder: fails too.** 0.3164 alone, 0.3717 with E9 (E9 0.3905); a little better than the 3B's encoder (D1a 0.3015, 0.3685).
  - **D1a, the 3B's frozen vision encoder as the building grader: fails; E9 stays.** On the 605 clean validation pairs: D1a alone 0.3015 destroyed IoU, E9 + D1a 0.3685, against E9's 0.3905; the test pairs were not used. Its held-out grade IoU (0.572 to 0.576) was as expected, but on the sharper photos it reaches 0.150 against E9's 0.345. D1b (fine-tuning the encoder) runs next, as fixed before the run. [README](Future_Work/D1_vlm_grader/README.md).
  - **D5, the graph network over neighbouring buildings: fails; E9 stays.** D5a's export (acc4) reproduced step 9's validation grades exactly (26,834 of 26,834 outlines). D5b (PC, 6 min) trained three seeds and a no-edges version. On the 605 clean validation pairs "E9 + D5" scores destroyed IoU 0.3722 against E9's 0.3905 (-0.018; the rule needs +0.005), so the test pairs were not used. It calls fewer buildings destroyed (recall 0.553 to 0.490), Turkey falls most, and the no-edges version does the same (-0.016). [README](Future_Work/D5_neighbour_graph_grader/README.md).
  - **B6 session 2 done:** step 82 of 217 (about 16 min a step), checkpoint-82 on Hugging Face; the local copy deleted. Session 3 runs on acc1 with a 10 h limit (10.8 GPU h left before the reset).
  - **B2 started** (Abrar's go): FloodNet's test split (Hurricane Harvey drone photos), scored zero-shot with B1's three seeds; building IoU >= 0.47 decides. Smoke test on acc4 (CPU). [README](Future_Work/B2_drone_new_storm/README.md).
  - **E1 done in the paper only** (rebuilt, 11 pages, copied to `others/CSE499B_Final_report.pdf`); not on the site.
  - **The Bangla review goes to Tamanna**, by hand: 336 English and Bangla pairs in [Tamanna_task_2/Bangla_review_11Dec/](Tamanna_task_2/Bangla_review_11Dec/README.md).
  - **Kept for later:** the mockup merge (future work); the real-phone checks.
- **11 Dec: "Is the low score the dataset's fault?" answered from our own results** ([Research_Directions §9b](Research_Directions_Beyond_Finetuning.md); a short version in [Ablation_Study_Reference_and_QA_Prep.md §6](Ablation_Study_Reference_and_QA_Prep.md)).
  - **Partly, measurably:**
    - the "damaged" class merges xBD's minor and major damage (our weakest class, IoU 0.306 on test; the masks otherwise match xBD's outlines on 97.8% of pixels);
    - destroyed buildings are rare (6.3%) and tiny (62% under 48 px);
    - the test set holds Turkey's angled photos and five unseen events;
    - counts are joined blobs;
    - leaks and copies had to be removed.
  - **Not mostly:**
    - with the same labels, a perfect grader on our outlines reaches 0.604 against our 0.448 (Turkey 0.703 against 0.376);
    - 8,021 extra destroyed buildings changed nothing.

    So grading is the gap.
  - **Not yet known:** label noise against genuine ambiguity. New item D10 (a human relabelling study, two people, about 200 buildings) would measure it.
  - **For Thursday's paper pass:** a short dataset-limits paragraph is on the list (plan §4).
- **11 Dec, morning: the D-track, the supervisor's three questions turned into nine items, and an audit of what remains open.** Plan: [Future_Work_Implementation_Plan.md](Future_Work_Implementation_Plan.md), sections 0b (status of every item) and D (the new items), with one README per item in `Future_Work/D*/`.
  - **The questions** (supervisor, 11 Dec): change the VLM inside its architecture to do the U-Net's job; a knowledge graph; Google Maps; or a combination.
  - **The items:**
    - **D1:** the VLM's vision encoder as the building grader. D1a (frozen features + head) was pushed to acc5 at 05:17.
    - **D2:** the encoder as a change-detection backbone.
    - **D3:** one model that answers and draws.
    - **D4:** a guideline graph that checks the reports' wording (CPU; started).
    - **D5:** a graph network over neighbouring buildings.
    - **D6:** an offline OpenStreetMap basemap.
    - **D7:** "Open in Google Maps" links.
    - **D8:** open building footprints as the "find" step without a before-photo.
    - **D9:** map, graph and reports combined.
  - **Deadlines (Abrar, 11 Dec):**
    - the poster presentation and the course paper pass, Thursday 17 Dec;
    - the CVPR version waits for the next call for papers.
  - **GPU (Abrar, 11 Dec):** use every account's hours before the reset (Sat 12 Dec, 06:00 Dhaka). B3 and B6 stay on acc2 and acc1; acc3 to acc5 run the D-track.
  - **Waiting on Abrar:**
    - D6 (two packages, the extracts);
    - D7 (live or with the merge);
    - D8 (licences, downloads).
  - **Decided later on 11 Dec:** E1 in the paper only; B2 go; the site merge kept in future work; real-phone checks deferred; the Bangla review to Tamanna. Details under "Needs you now", item 10.
- **11 Dec: three live-site changes, at Abrar's go (the mockup stays for the rest of the merge).**
  - **Explore, "Damage map" switch** under the flat map (pushed 04:16). Off greys out the three class checkboxes, ticks kept, with a note; with all three unticked it reads off, and turning it on ticks all three again.
  - **IoU shown as percentages** everywhere on the site: 24 facts (44.8%, not 0.448; the two differences in percentage points), the bar axes, the per-photo IoU table and the How it works line, in English and Bangla. The Results note's stale "which method the system keeps is still open" now says the system uses both.
  - **"How to read the overlap numbers"**: a guide card on Results (the overlap drawn as two shapes; how to judge ours against the U-Net alone, 39.8%, our map, 44.8%, and a perfect grader on our outlines, 60.4%, a new sourced fact from `E7-results/audit_recheck_9dec/ceiling.csv`), and a round "?" beside each IoU number (23 on Results, 2 on Home, 1 in Explore's table) opening a native pop-up that links to the card. The Home pill now says "destroyed-building overlap". Picks and details: [`T3_Website_v2/DESIGN_DECISIONS.md`](T3_Website_v2/DESIGN_DECISIONS.md), SDN-3.
  - **Checked:** `deploy:check` (63 facts); in headless Chrome the pop-up opens under its "?", closes on Esc, opens from the keyboard, and its link focuses the card; no sideways scroll at phone width; no console errors.
- **10 Dec, night to 11 Dec: future-work results, B3 and B6 continued, and the audit's remaining fixes** (Abrar's go: "B3 and B6 on all possible accounts", "the remaining minor items, C and D").
  - **B1, drone map with the last-epoch rule: passes, as a second look.** All three seeds pass both bars on the 436 held-out photos (building IoU 0.5427 ± 0.0034, destroyed 0.3985 ± 0.0093; bars 0.47 and 0.23). The rule was changed after seed 7 failed on this same zone, so this isn't a first test of it ([results](Future_Work/B1_drone_epoch/README.md)).
  - **B4, the second reinforcement-learning design: fails.** It stopped flat after 11 updates; exact answers 22.58% → 23.08%, snapped 33.07% against the blind rule's 40.91% (p = 7.9e-6), mean error 4.20 → 4.76. A rerun makes sense only on B3's model, if B3 passes.
  - **B3 and B6, session 2 running** (11 Dec, 03:40). B3 (acc2): session 1 reached step 44 of 239; session 2's first push failed in a minute because acc2's copy of the 7B's answers (`abrar2222864642/l2-step1-new-teacher-copy`, same file, MD5 8e3a9d6a) sits at the dataset's root; the acc2 notebook copy now looks there, and it has run since 23:52. B6 (acc1): session 1 reached step 42 of 217. Every checkpoint went to Hugging Face before the local copies (2.8 GB) were deleted. About 90 GPU hours remain across both; later sessions rotate to acc3–acc5.
  - **A1's wording check goes to a person:** its "hand reviews" were labelled by the AI agent, so Aryan checks 20 flags blind, by hand ([his packet](Aryan_Task/A1_wording_spotcheck_10Dec/README.md)); confirmed if at least 18 of 20 come back wrong or unsupported. The A1 README now says who labelled what.
  - **A3 ("needs a look") goes into the paper** at the final pass (Abrar to check `Future_Work/A3_needs_a_look/` first).
  - **The paper's remaining minor audit items (the four 9 Dec rechecks): done**, rebuilt (11 pages) and copied to [`others/CSE499B_Final_report.pdf`](../others/CSE499B_Final_report.pdf). Among them: "four non-counting tasks" for "the four tasks that need the photo"; where the 3B beats its 7B (+19.5, +17.4, +13.6 on the three tasks its 806 multiple-choice examples come from); Turkey's 0.376 is the final graders' (0.323 with the first); the count ranges' patch unit, "none found" misses and the destroyed-only 1.29×; Table 1, 2, 3 and 4 labels and captions; Figure 2's GRPO bar named as the 4-bit 3B; "main ideas" in §5; A3s7 "misses the building bar"; the conclusion's next steps; DisasTeller's volume and article number.
  - **Section C of the fix plan (notebooks and results files): done.**
    - **C1:** [`l2-step6-compare-B-fix.ipynb`](Champion_Task/l2-step6-compare-B-fix.ipynb) (a copy) compares our 3B with the fixed untrained 3B (26.55%): still ahead, +16.75 points pooled, p = 2e-197 ([results](Champion_Task/L2-step6-results/compare-B-fix/README.md)). The paper's table now reads from it.
    - **C2:** [`t1-survivability-heatmap-v3-clean605.ipynb`](Champion_Task/t1-survivability-heatmap-v3-clean605.ipynb): on the 605 clean pairs, hot-spot points on destroyed buildings 23.41% (44.28% on photos with destroyed buildings), against 28.67% and 50.13% on all 645 ([results](Champion_Task/T1-results/T1-v3-clean605/README.md)).
    - **C3/D5 (recounted on the PC):** H1's fact lines contradict themselves in 234 of 2,653 photos (8.8%); only 623 of 1,399 radar questions have an optical twin (truth identical on all 623), and the other 776 fed raw radar to the optical U-Net. Noted in the H1, H2 READMEs and System_Design_Notes §3.1; nothing we report uses them.
    - **C4:** L0b step 2's rule A is 201 of 300, not 207 (recounted; verdict unchanged).
    - **C5:** the 21 Nov session-6 stall's cause is recorded (each GPU checked the time limit on its own); every multi-GPU notebook since, B3 and B6 included, broadcasts GPU 0's decision.
    - **C6:** the executed notebooks of L2 steps 5, 5b, 6 (three runs) and 6b fetched from Kaggle into their results folders, and the full executed `l1-edge-benchmark.ipynb` into `L1-results/L1/`. Token scan clean.
    - **C7:** L4's fp16 check compared two empty masks; noted in its README.
  - **Section D (stale docs): done.** D1 (L0b adapted all 32 vision blocks; 3 skipped steps; 824 MB), D2 (no more 0.614-against-0.3905 comparisons), D3 (7.53 / 8.13 GB fp16), D4 (this tracker's Goals O1–O4 and its R16c, H4, H5, T2 rows; Task_Ledger's champion line, H5, the 40-pair leak notes and new §6 entries for grader steps 9–11; Project_Guide's five accounts and final map; Team_Status's O3; Research_Directions' ceiling and A3s7; System_Design_Notes §5 and §6).
  - **B1's README** now names the repo its checkpoints really went to (`AbrarAlam/disasterm3-qwen25vl3b-l2`, folder `b1-drone-private/`).
- **10 Dec: the GPU runs since the 9 Dec night entry** (logs in each `Future_Work/B*/..._out/` folder):
  - **B1, drone map with a fixed epoch rule:** three seeds trained (42, 7, 123; 0.72 h each on a T4, epoch 40 by the new rule), each checkpoint pushed to the private Hugging Face repo before scoring. **The held-out scoring (`b1_test`, 436 photos, bars: building 0.47 and destroyed 0.23) has not run yet.**
  - **B3, exact counts:** smoke test only (16 of 60,941 examples, 7,103 of them new exact-count examples). The full training has not run.
  - **B4, second reinforcement-learning design:** smoke test only. Its pass flags read false, but a 16-question smoke run is not a result.
  - **B5, Bangla reports:** the probe passes. Both writing in Bangla directly and translating from English give 0 wrong numbers on its 2 scenes.
  - **B6, "why?" explanations:** the 7B wrote 1,724 explanations that pass the code fact-check (4.0 h), pushed to Hugging Face. The 3B two-skill training is a smoke test only.
  - **B7, free-form questions: fails its 24 Oct rule.** Test-suite accuracy is 59.8% (95% CI 46.0 to 73.6) against the 90% bar, and RS(10) is −105.7. Fixed queries stay; no free-form questions ship.
  - **Caution on A1 (the wording checker):** its first run failed the false-alarm rule (1.89 per report against at most 1.0). It passes (0.50) only after a bug fix made once that result was known. Confirm it on reports the checker was not tuned on before relying on it.
  - **Housekeeping:**
    - B1 seed 123's local checkpoint is deleted after its confirmed Hugging Face push.
    - Four lines in this tracker and `T3_Website_v2/DESIGN_DECISIONS.md` that named AI tools are reworded (no AI trace in committed files).
- **9 Dec, night: Future Work Phases 1 to 4 completed locally (CPU research, site brand mark + truth pass + Bangla, laptop helper suite, and 5-account Kaggle GPU prep; ready to push, zero Kaggle runs launched yet).**
  - **Poster QR code rule locked:** Added to `DESIGN_DECISIONS.md`, `Future_Work_Implementation_Plan.md`, and the project design notes: the final poster must include a scannable QR code linking to `https://aftermap.vercel.app`.
  - **Phase 1 (CPU research & analysis, validation only where applicable):**
    - **A1 (report wording check, passes):** [`Future_Work/A1_report_wording/`](Future_Work/A1_report_wording/README.md) catches 78/82 (95.12%) in-scope marked phrases at 0.50 strict (0.06 reviewed) misfires/report on the 18 marked reports after fixing two v1 regex mismatches against the frozen rules; catches all 8 Turkey 327 inundation flags plus genuine wrong-hazard wording on Palu tsunami ("hurricane") and Moore tornado ("inundation"/"submerged") across the 60 ten-scene reports (98.3% to 100% real across a 60-flag seed-0 audit).
    - **A2 (hybrid routing rule, today's rule stays):** [`Future_Work/A2_routing_rule/`](Future_Work/A2_routing_rule/README.md) executed on validation only (4/4 exact rebuild, 0 test files touched); only 2 of 21 non-xBD validation pairs have destroyed pixels (pooled CI straddles 0) and all three cross-validated candidates tie today's rule within noise (0.3904 to 0.3908 vs 0.3905).
    - **A3 ("needs a look", already done):** [`Future_Work/A3_needs_a_look/`](Future_Work/A3_needs_a_look/README.md) passes (58.5% vs 91.8% val; 62.8% vs 92.0% test).
    - **A4 (real coordinates and metres for xBD, passes):** [`Future_Work/A4_coordinates_metres/`](Future_Work/A4_coordinates_metres/README.md) matches 3 local Tier-1 gallery pairs (21/21 spot-checked buildings <= 0.0142 px) and 433/433 local clean Tier-1 test tiles (<= 0.0239 px), exports 6 valid RFC 7946 GeoJSON files, and documents that xBD `metadata.gsd` (1.88 to 3.02 m/px) is raw multispectral GSD rather than pan-sharpened tile pixel scale (0.45 to 0.50 m/px).
    - **A5 (count ranges, frozen G/G2 stay):** [`Future_Work/A5_count_ranges/`](Future_Work/A5_count_ranges/README.md) reproduced Plan 3 10/10 on the 605 validation photos (0 test files touched). No candidate clears the strict pre-registered bar; removing irrelevant find-then-grade disagreement on xBD photos (`src_scale_G2_c4busy`) cuts damaged validation width from 3.94 to 2.52 (LOEO 4.0 to 2.0) while missing the strict LOEO >=1 bar by 0.0011.
  - **Phase 2 (ThreeUI-level brand mark + A6 truth pass + A10 Bangla Phase 1, verified locally):** [`Future_Work/A6_A10_site/`](Future_Work/A6_A10_site/README.md).
    - **Brand mark:** Option C isometric split building prism with a slim geometric `A` on the left face (`BrandMark.tsx`, `favicon.svg`, `icon-192.png`, `icon-512.png`, `icon-maskable-512.png`, plus reusable SVG/PNG kit in `Future_Work/A6_A10_site/brand_mark/`).
    - **A6 (truth pass & touch targets):** Fixed all four stale About lines plus Results/HowItWorks/BenchmarkPanelModal/ChainStory/OurReports copy using tracked facts; raised zoom, count, and language buttons to 44 px.
    - **A10 (Bangla Phase 1):** Added offline `EN / বাংলা` switch (`src/core/i18n.ts`), bundled `@fontsource-variable/noto-sans-bengali` (0 external requests), Bangla nav/intros across all 7 pages, and machine-translated Bangla code-written summaries (`summary.ts`, `WrittenSummary.tsx`).
    - **Checks:** `npm run deploy:check` (62 facts, 21 anchors, 0 TS/ESLint errors) and `node scripts/browser-check.ts` (7 pages x 2 widths, 38 local requests, 0 external requests, 0 console errors, 0 overflow) pass after final logo polish. Real-phone check waits on Abrar.
  - **Phase 3 (Local laptop helper A7 to A12, 37/37 tests pass):** [`Future_Work/A7_A12_helper/`](Future_Work/A7_A12_helper/README.md). Added background `/report` job with `"report N of 6"` progress, number-check verification, single-job lock, disk resume, and code-written fallback (`A7`); 1024 px large-photo tiling with 64 px overlap and seam stitching (`A8`); SHA-256 `models.manifest.json` + `get-models.ps1` + `pack-portable.ps1` with 9/9 local non-gated files verified offline (`A9`, no downloads/uploads); off-by-default `--lan` Wi-Fi 6-digit pairing for read-only phone access (`A11`); and HF Space / Docker hosting prep (`A12`, no deploy).
  - **Phase 4 (Live 5-account Kaggle GPU quotas & ready-to-run packages B1, B3 to B7, none pushed yet):** Total `152.69 GPU h` left across `acc1` (`abrarmohammedtanzim`, 43.09 h -> B3), `acc3` (`redwannewaz`, 28.86 h -> B4 + B5), `acc5` (`torshaalam`, 28.19 h -> B6), `acc4` (`tamannamou123`, 26.59 h -> B1), and `acc2` (`abrar2222864642`, 25.96 h -> B7), refreshing 12 Dec 2026. All 12 copied notebooks are AST-validated with `SMOKE_TEST = True` and HF push before scoring: [`B1_drone_epoch/`](Future_Work/B1_drone_epoch/README.md), [`B3_B4_counting/`](Future_Work/B3_B4_counting/README.md), and [`B5_B7_skills/`](Future_Work/B5_B7_skills/README.md).
- **9 Dec: final deck approved** (Abrar). [`others/CSE499B_Final_Presentation.html`](../others/CSE499B_Final_Presentation.html), 15 slides, is a single file. Its last slide carries the point-cloud city of our real Santa Rosa map in navy and gold. Abrar's own PPTX will go beside it under the same name.
- **9 Dec, late: future work, first results** (`Future_Work/`). Paused at the usage limit; the rest continues from a handoff note.
  - **A3 "needs a look": done, passes.** Unsure buildings (the graders disagree, or confidence under 0.80) are graded right 58.5% of the time against 91.8% for sure ones on validation; the flag catches 60.7% of the wrong grades. Test, once: 62.8% against 92.0%.
  - **A2 routing:** validation has only 21 clean pairs from the 8 other non-xBD events, too few to choose a rule; the notebook is built, not run.
  - **A1 wording check:** the rules are written, nothing run yet.
  - **A6:** 5 new facts are in, plus the Bangla font package; no page changed yet. The site checks pass.
  - **A4, A5, the helper items and the GPU prep:** stopped early.
- **9 Dec, evening: paper fixes and the future-work plan** (Abrar's go). Details are in the fix plan's section 0.
  - The paper's groups 1 to 3 are in, with the supervisor acknowledgement (Dr. Mohammad Shifat-E-Rabbi). Waiting on the ceiling, twins and four-part audit agents before the final copy to `others/CSE499B_Final_report.pdf`.
  - [`Future_Work_Implementation_Plan.md`](Future_Work_Implementation_Plan.md): 27 items (12 CPU-only to start today, 8 needing a GPU go, 7 research bets).
  - Stale About-page lines it found go to the site revamp:
    - "guessing the before photo" was run and failed;
    - a 3B was measured on a laptop;
    - the chain did run end to end;
    - xBD labels do carry a ground scale.
- **Website prototype 3 mockup:** `D:\CSE499AB_Frontend_Mockups\aftermap_prototype3_final_mockup.html`, kept outside the repo.
  - Obsidian is the default of four colourways, with complementary headline colours.
  - The CAD INSPECT dock is copied exactly from the Alder & Stone page.
  - The home page is a scroll-driven point city. The cursor lift rebuilds the city as it stood before, and the sweep shows the disaster passing.
  - The inner pages use the cockpit layout over a contour terrain that ripples outward, with a transition from home in which the city dissolves as the contours spread.
  - **Page tools added (9 Dec, evening), all on the real gallery data:**
    - **Explore:** the three gallery pairs, a before/after slider over the photos, Heatmap and Hot spots & safe layers, a clickable building list (class, pixel area, distance to the nearest destroyed), and five fixed questions.
    - **Try it:** two photo pickers or a gallery pair, a map preview, and the laptop helper's recorded 3 Dec answers for `/map`, `/ask` and `/report`.
    - **How it works:** a five-step walkthrough with Previous and Next.
  - Free Orbit turns the city with a drag and zooms with the wheel or a touchpad pinch, on Home only. The active tab is back to its first look (soft fill, hairline border).
  - **Inner-page contours, from the cockpit mockup:**
    - a click on open space sends a wave through the ground, up to four at once;
    - a brighter index line every fifth contour;
    - soft sun shading on the slopes.
  - **Spacing:** a 39 px gap under the bar, as in the first version. The Home headline keeps its own left edge, offset from the bar.
  - **9 Dec, evening: production build started** (Abrar's go, option (a): add the newer numbers to the facts file).
    - **Slice 1 done, not pushed yet:**
      - the 3D scene (`src/site/scene.ts`, loaded after the first paint) and its settings (`sceneState.ts`);
      - the CAD INSPECT dock;
      - the cockpit bar and the four colourways;
      - the new Home: hero, audience tabs, six scroll stages.
    - **Four new facts**, each with its source: the hybrid map on Turkey 0.376; the 3B's 44.49%; GPT-4.1's 42.28%; 1,027 report numbers checked.
    - **Removed:** the old Home scene, the old contour background and the hero slider.
    - **Checks:** types, lint and the full build pass. In the browser:
      - crossOriginIsolated is true;
      - no outside requests;
      - no errors;
      - a 39 px gap under the bar on every page.
    - **Slice 2 done (inner pages):**
      - each page opens with its title in a glass card, and panels rise in;
      - How it works' steps are glass cards, and its pinned photo sits under the bar;
      - the Explore map and side panels size themselves from the bar's real height (the map drag works again).
    - **About:** team cards in Abrar's order, linked to GitHub, with their GitHub pictures saved in the site; Abrar "Team lead", the others "Research engineer". Noman is in the footer line only (Abrar, 9 Dec).
    - **No "who did what" on any page** (Abrar, 9 Dec): the workspace credit line is gone, "(by ...)" is gone from a fact, and source labels skip the task folders.
    - **Checks:** `npm run deploy:check` and `scripts/browser-check.ts` pass on all 7 pages at 390 px and 1440 px: no console errors, nothing leaving the site, every map interaction behaves. The check now skips the site's own `blob:` addresses (in-tab map layers, not network requests).
    - **Kept for the later revamp:** the README and DESIGN_DECISIONS updates, and new "Where it runs" screenshots.
    - **GPT-4.1 comparison on Home:** kept with no caveat until the paper fix (Abrar, 9 Dec; noted in the fix plan as E1).
- **9 Dec, morning: deck finalised for Abrar's review; point-cloud mockups started.**
  - **Deck:** 15 slides. Aryan presents 1 to 5 and Abrar 6 to 9; slides 10 to 15 have notes but no presenter names. Changes in this round:
    - Aryan's control bar (slim, expands on hover);
    - clickable links;
    - a weekly Gantt chart;
    - a live Mermaid flowchart on the reports slide;
    - the laptop-helper slide.
  - **GitHub copy:** once approved, the deck goes to GitHub as `others/CSE499B_Final_Presentation.html` (named like the CSE499A deck), next to Abrar's own PPTX.
  - **Mockups:** a point-cloud version of our real Santa Rosa map, inspired by the Alder & Stone page, shown on the thank-you slide, the website's home hero and a faint strip on the inner pages. File: `others/slides/final_9dec/mockups/pointcloud_mockups.html` (local), waiting for Abrar's comments.
- **9 Dec: first wording fixes to the final report, from the notebook audit** ([`others/CSE499B_Final_report.pdf`](../others/CSE499B_Final_report.pdf), still 10 pages):
  - the test pairs are now described as "never used for training or to tune any model; scored for each method we report", not "scored once";
  - the hybrid map's split is described as "chosen among five candidates on the validation pairs";
  - one reinforcement-learning run was scored (the first crashed), and its model answered only 2 or 9 (checked in the saved answers);
  - table 5's caption separates the find-then-grade rows from the hybrid rows;
  - table 3 labels the reinforcement-learning row's own baseline;
  - the routing rule uses the file name;
  - the loss is the library's Tversky version.

  The rest of the fix list waits until after the presentation (Abrar). The plan is in `Champion_Task/Champion_Audit_8Dec/CHAMPION_AUDIT_FIX_PLAN.md`, which is local. Slides 7, 9 and 12 were corrected, and slide 9 gained "27 of 30". Slide 6 is kept for now. A likely-questions sheet for the four presenters is in `others/slides/final_9dec/Presenter_QA_Sheets.md` (local).
- **9 Dec, early: the website is live at https://aftermap.vercel.app** (prototype 2, `T3_Website_v2`). Vercel is linked to GitHub (`SmashNdashH/CSE499A-B`, root `Essential_task_delegation/T3_Website_v2`), and a push to `main` that touches the site folder redeploys it. The two 33 MB 8-bit models are now tracked in git for this. Checked on the live site: all seven pages return 200; the isolation headers are present (`crossOriginIsolated` is true); both models are served at their exact sizes. On the Try it page, the Santa Rosa gallery pair ran in a real Chrome in 8.7 s on 20 threads after 5.9 s to download and start, with no page errors. The link is on the deck's last slide.
- **9 Dec, 00:45: the final presentation is drafted** as an HTML deck on the Signal template: 13 slides, about 8 minutes spoken. Abrar takes slides 1 to 5 (about 2.7 min), Aryan 6 to 8 (about 1.9 min), Ridita slide 9, Tamanna 10 to 13. The deck and its self-contained copy (`Aftermap_Final_Presentation_standalone.html`) are in `others/slides/final_9dec/`, which stays local (Abrar, 9 Dec). Abrar makes the PPTX himself once the HTML is approved. The live-demo link on the last slide waits for the Vercel deploy. **The audit of all 161 Champion_Task notebooks (8 Dec) was reviewed.** Fixes are needed but deferred (Abrar, 9 Dec). The plan, with step-by-step instructions, is `CHAMPION_AUDIT_FIX_PLAN.md`, which sits with the copied audit in `Champion_Task/Champion_Audit_8Dec/` (git-ignored, local only). Confirmed so far:
  - the paper's perfect-grader ceiling cannot assign "no building";
  - only one of the two reinforcement-learning runs was ever scored;
  - table 5's first three grader rows are find-then-grade alone.

  Still to check: test-set reuse, the event-level significance of the hybrid map's gain, and the five unseen events.
- **9 Dec, early: the final presentation has started**, on the Signal template Abrar picked (`others/review_deck_skill_comparison/4_frontend-slides.html`). The brief's 14-point assessment is at `others/slides/Final_Presentation_Assessment.md`: the system as built, the feature inventory, every experiment with its result, a 19-slide storyline, claims to avoid and likely faculty questions. A 4-slide sample (cover, the system in one picture, the unseen-test result, the website) waits for Abrar's look check before the full deck is built. **Decided (Abrar): `others/CVPR_paper/`, `others/poster/`, `others/slides/`, update 7, the presentation brief and Tamanna's review docx stay on his PC only**, git-ignored and untracked from GitHub. The final report PDF stays on GitHub.
- **9 Dec, early: the paper is complete** ([`others/CSE499B_Final_report.pdf`](../others/CSE499B_Final_report.pdf)): Experiments (setup, damage maps, the six benchmark tasks, counting, count ranges, speed and memory, reports), What Didn't Work, Limits and Scope, and the Conclusion are written, with no placeholders left. 8 pages of text plus references (10 pages in all), with the approved cuts: figures 2 (six tasks) and 4 (speed and memory) dropped, figures 1 and 3 one column wide, table 2 cut to 15 of the 26 models. Checked against the result files while writing: the count ranges' 88.7% against 83.3% is on the 3,514 clean counting questions ([Plan 3 README](Tamanna_task_2/Plan_3/README.md)); the ranges are calibrated by hazard for destroyed and by source for damaged buildings. **One number fixed in four places:** the laptop find-then-grade time is 163.5 s per photo on average (SAM 3 162.9 s plus the grader 0.54 s), and on 7 of 8 photos SAM 3's outline count is within 10% of the GPU's (6 exact), as [L3 step 8](Champion_Task/L3-results/step8/README.md) shows; the 163.7 s in the roadmap, Paper_Audit and System_Design_Notes was the first photo's time. Next: the presentation, from Abrar's brief. Waiting on Abrar: his check of Related Work, Method and the new sections.
- **8 Dec, 23:45: the paper is now `others/CSE499B_Final_report.pdf`** (renamed by Abrar from `CSE499B_Paper.pdf`; the build copies there from now on). **Tamanna's review of the abstract to related work** (`others/Review Aftermap paper, Abstract to Related Work.docx`) applied where it fixes written text: the abstract cut to 223 words and says the 3B's lead over GPT-4.1 comes from the two counting tasks (on the four photo tasks GPT-4.1 leads, 50.80% against 41.51%); "held-out" for the 2,007 test pairs, "unseen" kept for new ground only; the report chain's GPU run (60 reports, about 6 min per pair) and laptop run (12 reports, 45 to 50 min per pair, 244 numbers) separated; the count ranges' 90% target stated; NF4 (no loss, 44.49%) and the laptop's Q4_K_M (39.72% against 40.83% on the same 360) separated; the seeds' mean 45.28% added; "four problems" in the introduction; InternVL3 starts at 1B; Method now states the routing rule (by recorded source, chosen on validation; a deployed system would need the provider or the ground resolution) and names the first ResNet-18 graders. Her points for the sections still to write (defining "clean": 2,067 pairs minus 57 copies and 3 broken; why the student beats its teacher; the two fair-question sets, 2,000 and 2,002; count ranges in Method; an overview figure; the 8-page budget) go into those sections. CVPR's extra statements are left out: the faculty doesn't require CVPR's rules (Abrar, 8 Dec).
- **8 Dec, evening: the paper's Method is written** (736 words, four parts: the hybrid map, the distilled 3B, laptop formats, the report chain; two loss references added), waiting for Abrar's check. Checked while writing: the graders' epochs and label offsets were chosen on 580 held-out training images, not on validation or test. Page budget problem: the PDF is 10 pages with four sections still to write; the five tables and four figures fill about 5.5 pages, against a limit of 8 pages plus references. The 11-agent notebook audit stopped at 18:08 on the account's 5-hour limit (resets 22:40); groups 2, 5, 7, 10 and 11 saved partial reports; all eleven resume after the deliverables.
- **8 Dec, decision (Abrar): the system is called Aftermap.** Paper title: "Aftermap: Post-Disaster Damage Assessment and Rescue Guidance from Before-and-After Satellite Imagery", the CSE499B updates' title with the name in front and the input named (a version starting "Aftermap: Offline ..." was dropped the same day: "offline" can read as batch processing in machine learning); the abstract and introduction name the system once each. Both website prototypes, all three home looks and the installed app are named simply "Aftermap" (tab title and app name changed; the header already said so). Noman's AeroRescue site stays his own project, under its own name. The title slide and poster header are to match when the slides and posters are rebuilt. The "Section 15" on the submitted CSE499B review report's cover was a mistake (CSE499B is Section 13); the file stays as submitted.
- **8 Dec, 12:00: new briefs for Aryan, Ridita and Tamanna** (all checks, none on the critical path): Aryan rechecks his phone problems on the fixed build (15:00) and runs a real-phone offline test if Abrar approves deploying to Vercel (17:00) ([brief](Aryan_Task/Final_Tasks_8Dec.md)); Ridita reviews the 32 marked phrases in our 12 reports and looks for missed errors (16:00); her Bangla is on hold until Abrar decides to drop it or cut it to the summary ([brief](Ridita_Task/Final_Tasks_8Dec.md)); Tamanna checks table 3 and figure 3 against the counting files (16:00), and the slides and posters if they are rebuilt today ([Plan 6](Tamanna_task_2/Plan_6/Plan_6_Brief.md)). All three check new paper sections in their areas within an hour of getting them.
- **8 Dec, decision (Abrar): the 30 AIDER photos stay in git** (`data/raw_dataset/AIDAR/`, raised by Tamanna's licence check; AIDER is a different dataset from RescueNet). Still waiting on Abrar: the slides and posters pass, and his check of Related Work before Method.
- **8 Dec: Ridita's paper check (task 1) done and applied.** Every Layer 3 number in the paper matches her files. Fixed from her list: section 5 now says pix2pix passed the third test (just above copying the after-photo, +0.0170) while failing the bar and the after-only U-Net, and only InstructPix2Pix failed all three; the ceiling "kept every pixel real except at the damaged and destroyed buildings"; table 5's ceiling row says "Edited before-photo (not generated)"; the caption says "generated or edited picture" with its 8-view TTA and 605 pairs; and section 5 now states the scope (two generators, one setting each; a larger editing model built but not run). Her task 2 (the Bangla) waits for the file from Abrar.
- **8 Dec: Tamanna's Plan 5 done (all three tasks).** Licence check: no RescueNet photo or mask anywhere we publish or in git (her check and Abrar's agree). From her paper check: the count-range coverage is now always paired, in the paper (introduction, section 4: 89.1% of 2,007 test photos, 81.1% of the 684 with destroyed buildings) and on both websites (destroyed 89.1% / 81.1%, damaged 88.8% / 83.9%, two new facts); related work now says we also fine-tune on RescueNet. She also found "[Fine-tune: 5 Dec]" placeholders still in the final slides (`build_slides.py`, the animated deck) and three poster versions, and 30 AIDER photos (a different dataset) tracked in `data/raw_dataset/AIDAR/`; both raised with Abrar.
- **8 Dec, late morning: all five problems from Aryan's phone check fixed, in both prototypes.**
  1. Prototype 2's home page on phones: the 3D scene and its counts come first, the words below them, no longer on top (`site.css`, under 900 px).
  2. Every chip, tab, menu link, report tab, building-list button and eye toggle is at least 44 px on touch screens and narrow windows (`index.css`, last block: it loads after `site.css`).
  3. "Install app" stays on one line.
  4. Gallery file names wrap only after an underscore (`TryItRunner.tsx`, `<wbr>`), never mid-number.
  5. A tap on a building shows the hover highlight (`:active`); the selected outline then stays.
  - **Checked at 390 × 844 with touch:** 0 controls under 44 px on Home, Explore, Reports and Try it in both prototypes, no sideways overflow, no console errors; typecheck, lint, self-checks and build pass.
- **8 Dec, morning: Aryan's phone check done** ([report](Aryan_Task/phone_check_8Dec/README.md)): both prototypes, all seven pages, 390 × 844 and 412 × 915. No sideways overflow and no console errors anywhere. Nine problems, not yet fixed: prototype 2's home page text overlaps the 3D scene's legend on phones (confirmed in his screenshot); tap targets under 44 px on chips, tabs, nav links, report tabs and the building list (both prototypes); "Install app" wraps in prototype 2's header; a gallery file name breaks mid-number on Try it (prototype 1); hover-only map highlights. Prototype 2's Try it was checked without photos (his fixture build had none). Tamanna's Plan 5 tasks 1 and 2 rechecked by Abrar: all her numbers hold.
- **7 Dec, night: Tamanna's paper check (Plan 5, task 2) done and applied.** All 13 RescueNet numbers in section 6 and table 5 match her files. Fixed from her list: the 0.73 GPU hours now sits with the split-by-area run (it was beside the official-split model); the storm is named once (Hurricane Michael, 2018, Mexico Beach, Florida, already in xBD); the official-split row says "421 fully" and "Passes, seen ground only"; the area-split row notes that the official-split model trained on 347 of the 436 held-out photos. Her task 1 reply gives the two-seed mean (building 0.4597, destroyed 0.3691, mIoU 0.4796; the building mean misses the bar too); the paper gives both seeds, as the rule fixed before the run says.
- **7 Dec, night: Related Work written** (six short paragraphs, 19 references added, 33 in all), waiting for Abrar's check; the Introduction was approved. Next: Method.
- **7 Dec, night: the paper's Introduction is written** (about 730 words, no run codes), approved by Abrar. Four references added: DisasTeller (Nature Communications 2026), EMS-98, the Sphere Handbook 2018 and the INSARAG Guidelines 2020. PDF recompiled to `others/CSE499B_Paper.pdf`. Next section: Related Work.
- **7 Dec, evening: the website without run codes, faster on phones; Aryan's Lighthouse task dropped.**
  - **Codes:** both prototypes now say "the hybrid map" (was C4) and "the after-photo-only model" (was "(R9)"), in the page text, the model label and the fact descriptions shown in tooltips. Left as they are: H1 to H3 and S1 to S3 (labels drawn on the map and explained beside it) and Hugging Face repo names (identifiers). Ridita's Bangla brief now asks for the plain names.
  - **Speed (Lighthouse 12, local build, mobile):** prototype 2 Explore 83 to 90, Reports 68 to 92; prototype 1 Explore 91 to 90-92, Reports 75 to 93; desktop 99 to 100; accessibility 100 everywhere. Fixes: map layers painted with a typed table and `toBlob` instead of `toDataURL`; prototype 2's 3D library split out of the main script (849 KB to 309 KB). Still 1 to 4 points under the bar of 94 on mobile ([Task C README](Tamanna_task_2/Plan_4/TaskC_WebsiteIdeas_README.md)).
  - **Aryan:** task 2 (Lighthouse) dropped from [his brief](Aryan_Task/Final_Tasks_7Dec.md); task 1 (the phone check) stays, due Tue 12:00.
- **7 Dec, afternoon: the paper without code words, our reports' errors marked, Lighthouse, and the Turkey count explained.**
  - **Paper:** no project codes left in the PDF. The abstract was rewritten in plain words (264 words; the "0.390 with our first graders" comparison dropped); tables 1 to 5, figures 1 to 4 and the captions now say "hybrid map", "before-and-after U-Net", "after-only U-Net", "our 3B", "final graders", "split by area" instead of C4, R11, R9, 3B (c), E9, A3 (`generate_tables.py`, `generate_figures.py`, `main.tex`). Tables 1, 2, 3 and 4 now fit the page; table 5 wraps its columns. Recompiled and copied to `others/CSE499B_Paper.pdf`.
  - **Our 12 reports on the Reports page:** wrong wording marked in place with numbered notes, as on the 11 Nov run, in both prototypes: 22 phrases in the Turkey reports (the 7B's flood description, counts placed in the north-west, plans written as done, an invented hotline, "stay indoors", cracks), 10 in Santa Rosa's (the before-photo called burned, "no vegetation", hospitals, patches called structures) ([Task C README](Tamanna_task_2/Plan_4/TaskC_WebsiteIdeas_README.md)).
  - **Lighthouse 12 (local preview):** accessibility 100 on Explore and Reports in both prototypes, mobile and desktop, after fixing `<article role="tabpanel">`. Performance passes on desktop (94 to 100) and fails on mobile (Reports 68 and 75, Explore 83 and 91; bar 94).
  - **The Turkey count (2 on the site, 6 in H5):** H5 took the seed-42 grader's raw top choice; the hybrid map adds its calibrated label offsets (destroyed -4.0), then the site joins touching outlines. H5's centre equals the hybrid map's count on xBD photos only; the site's fact text now says so.
- **7 Dec, 10:50: Tamanna's Task C done in both prototypes: ideas 1, 2, 4 and 5** ([README](Tamanna_task_2/Plan_4/TaskC_WebsiteIdeas_README.md), one screenshot per idea in `Tamanna_task_2/Plan_4/results/TaskC/`).
  - **2, where the model was wrong:** a switch on Explore's gallery pairs colours each pixel right grade, wrong grade, missed or false alarm; its counts equal Python's exactly.
  - **4, written summary:** under the map on Explore and Try it, written by code from the building table (it says so); no orders.
  - **5, our own reports:** the 12 reports of 20 Nov (run 4) lead the Reports page, beside each pair's labelled map with C4's damage map on a switch; DisasTeller's sample run moves below, labelled as the 11 Nov run.
  - **1, count ranges:** H5's frozen ranges in the written summary on five xBD gallery pairs with the before-and-after map only, with the test coverage (89.1% destroyed, 88.8% damaged) and a note that the gallery photos were among the 605 the ranges were set on. Turkey is left out: its find-then-grade table counts 2 destroyed, H5's grader count 6.
  - **Checks:** self-checks, facts, typecheck, lint and build pass in both; headless Chrome shows no console errors. The strict deploy check stops only at the uncommitted ten-events README. **Lighthouse not run** (not installed on this PC).
  - **Docs cascade for 7 Dec's results also done:** steps 10 and 11's failure and A3s7's failure are now in README.md (§4.3 row 18, §4.6, §4.7, step 14), Final_Deliverables_Plan, Phase2_Plan, Research_Directions, System_Design_Notes, Task_Ledger (two decision rows), Team_Status and a note on top of the A3 README.
- **7 Dec, 11:00: R16c steps 10 and 11 both fail their rules on validation, so today's map (E9: 0.4477 on test) stays; "Combine the winners" doesn't run** ([comparison](Champion_Task/R16c-results/step11/compare/README.md), [notebook](Champion_Task/r16c-step10-11-compare.ipynb), a copy of step 9's comparison; [step 10](Champion_Task/R16c-results/step10/README.md), [step 11](Champion_Task/R16c-results/step11/README.md)).
  - **On the 605 clean validation pairs (destroyed IoU, C4):** E9 0.3905; E9 in 8 views (step 10) 0.3865 (-0.0040); E11, the three ConvNeXt graders, 0.3727 (-0.0178); E9+E11, all six, 0.3851 (-0.0054). Each rule needed +0.005, so the test pairs weren't used. Cell 2 rebuilt every published score first, and E9 rebuilt to 0.3905 / 0.6008.
  - **Against the expectations:** none met. Each step improved the graders on their own held-out buildings (8 views: +0.013 to +0.020; ConvNeXt 0.651 to 0.660 against ResNet-50's 0.626 to 0.631), but the maps got worse on validation, mostly on the sharper photos (E11 0.2971 against 0.3449). A better held-out grade didn't mean a better map.
  - **Step 10's crash:** cell 9 (the 2,007 test pairs) stopped with "Kernel died" after about 3 h. The validation grades were saved; the new label biases come from cell 7's printed lines, checked against the executed notebook's text. No rerun is needed, since it failed validation.
  - **Kept:** each seed's grades, calibration and history, executed notebooks and logs in `R16c-results/step10/` and `step11/s42`, `s43`, `s44`. The three ConvNeXt graders are on Hugging Face (pushed before grading, confirmed in the logs); the local copies were deleted.
  - **For the paper:** two more grader attempts in "What didn't work".
- **7 Dec, 11:00: Tamanna's A3 with seed 7 FAILS the building bar** ([README](Tamanna_task_2/Plan_4/results/TaskA3s7-RescueNet-area/README.md)): on the 436 held-out photos, building IoU **0.3851** (bar 0.47, missed), destroyed IoU **0.3267** (bar 0.23, met), mIoU 0.4347; seed 42 had 0.5343 / 0.4115. All 9 checks passed.
  - **Why:** the epoch picked on validation was epoch 1 of 40. The choice rule, min(building / 0.47, destroyed / 0.23), is always decided by destroyed IoU on the low-destruction validation zone (about 0.06 to 0.09), so building IoU never counts: epoch 1 beat epoch 16 by 0.0007 destroyed IoU with building IoU 0.36 against 0.65.
  - **Against the rule and expectation fixed at 03:20:** the rule fails (building), and the expectation (building 0.50 to 0.57, destroyed 0.36 to 0.46) is missed on both. The paper gives both seeds and says the unseen-ground pass holds for one of two, not the two-seed mean.
  - **Saved:** numbers only (`results/TaskA3s7-RescueNet-area/`, `results/TaskA3s7-finetune/`, executed notebooks checked for image outputs: none). The checkpoint stays in Kaggle's output.
- **7 Dec, 04:00: T2 step 8 PASSES: run 4's report flow on ten unseen events, internet off** ([README](Offline_RAG_KR2/results/t2_step8_ten/README.md), [number check](Offline_RAG_KR2/results/t2_step8_ten/number_check/t2_step8_ten/README.md)).
  - **Result:** all ten scenes pass the five pass rules (each made 4 network lookups and connections, all to 127.0.0.1); the number check finds **0 wrong, 0 unsourced and 0 misused numbers among 1,027** in the 60 reports, under both versions of its rule. The last number guard never had to act. 5.5 to 6.7 min per scene, 59.9 min for the ten (68.4 min for the notebook), on account 3's two T4s.
  - **Against the expectation fixed at 02:40:** every line met (all pass; unsourced 0, at most 5 expected; guard replacements 0, at most 10 expected; 5 to 8 min per scene).
  - **Not covered by the check, written in the README:** 35 of 280 sections kept with a citation problem (31 cite no guideline); the ID guard dropped 4 IDs in 3 sections; the "not available offline" wording is sometimes awkward (a Beirut report: "hotline at not available offline"), and two reconstruction plans (Libya, Moore) wrongly say the labelled map is not available offline.
  - **How:** the outputs and the executed notebook are in [results/t2_step8_ten/](Offline_RAG_KR2/results/t2_step8_ten/); the number check is [t2_step8_number_check.ipynb](Offline_RAG_KR2/t2_step8_number_check.ipynb), a copy of step 7's with only the run and the output folder changed, executed on the PC.
  - **Cascaded:** the paper's abstract now says 60 reports on ten unseen events with none of 1,027 numbers wrong (was: none of 244, the laptop rerun of two pairs); README (the O3 row, the results table, the T2 run table, the reports bullet). Account 3 is free.
- **7 Dec, 03:35: the paper's abstract is written** (your go: "start the paper text ... I will verify after every section"; [main.tex](../others/CVPR_paper/author-kit-CVPR2027-v1/main.tex) stays local, the PDF is [CSE499B_Paper.pdf](../others/CSE499B_Paper.pdf)).
  - **Every number was checked against its table:** C4 0.448 (Turkey 0.376) against R11 with flips 0.398 and find-then-grade alone 0.390 (table 1; the 0.390 is the first, ResNet-18 graders, since no test score exists for find-then-grade alone with step 9's graders); the 3B 43.74% / 46.81%, GPT-4.1 42.28%, the benchmark's fine-tuned 7B 40.45% (table 2); fair counting 57.45% against the blind rule's 40.90%, and option-free 35.6% against 40.9% (table 3); the laptop 4.7 GB and 84 s (L3 step 6); 244 numbers, 0 wrong (T2 laptop).
  - **Page 1 fixed:** the fifth author's name ran off the page (now two lines), and the dash in the course line printed as "{" (now a comma).
  - **Still to fix, in the later sections:** tables 2, 4 and 5 are wider than their columns (by 44, 27 and 312 pt); the Method placeholder still says ResNet-18 for the final graders; Experiments items 5 (seed 7) and 6 (count ranges) are out of date.
  - **Waiting on you:** the abstract's wording. Next section: the Introduction.
- **7 Dec, 03:50: Tamanna's Task B is built, in both prototypes: the switch "I have only an after-photo" on Try it** (your go: "do Tamanna's tasks by me"; [README with every check](Tamanna_task_2/Plan_4/TaskB_AfterPhotoOnly_README.md)).
  - **What:** with the switch on, the page asks for one photo and runs R9 in 8 bits (33,125,992 bytes, exact-size check) instead of R11, labels the map "After-photo-only model (R9), 8-bit", and says in one line that without a before-photo the map finds fewer buildings (mIoU 0.540 against 0.581).
  - **Checks, both prototypes:** R9 in the browser gives the native run's class on 100% of October's test image (and the same class counts as October) and 99.9858% on Moore tornado 120; R11 with the switch off 99.9882% on Moore, as on 18 Nov; `npm run deploy:check` passes; no request leaves 127.0.0.1; with the network cut, the installed app runs R9 from its stored copy.
  - **Under the 99.9% rule, as before:** Santa Rosa 58, for both models (R9 99.8144%, R11 99.8448% on the same 1,627 pixels as 18 Nov). The cause recorded on 18 Nov: 8-bit arithmetic differs slightly between the browser's WebAssembly and native code, flipping pixels on a class boundary in Santa Rosa's dense rows of houses.
- **7 Dec, 03:40: new tasks for Ridita, Aryan and Tamanna (your go: "assign new works for everyone except Noman"), all small checks due 7 to 8 Dec, none on the critical path:**
  - **Ridita** ([Final_Tasks_7Dec.md](Ridita_Task/Final_Tasks_7Dec.md)): check the paper's Layer 3 numbers and wording against her results (Mon 20:00); check the website's Bangla once the file is sent.
  - **Aryan** ([Final_Tasks_7Dec.md](Aryan_Task/Final_Tasks_7Dec.md)): a phone check of every page of both prototypes in Chrome's device mode, and Lighthouse scores (Tue 12:00); report only, no fixes until picked.
  - **Tamanna** ([Plan_5_Brief.md](Tamanna_task_2/Plan_5/Plan_5_Brief.md)): check and write up A3's second seed when it ends; check the paper's drone numbers (Mon 20:00); a licence check that no RescueNet picture is anywhere we publish (Tue 12:00).
- **7 Dec, 03:45: Hugging Face (your go):**
  - **Done:** step 9's three graders are public in `AbrarAlam/disasterm3-c4-grader-and-field-model` (`grader/step9/`, with `calibration.json`, `config.json`, `history.json`; each file's sha256 matches the private copy), and the card's grader section now gives the final map (0.4477 on test) in place of 0.4296.
  - **Done:** the laptop models in two new public repositories, [AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-gguf](https://huggingface.co/AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-gguf) (the 7B report writer: `7b-l0s2-Q4_K_M.gguf`, 4,683,072,192 bytes, and its image part `mmproj-7b-l0s2-f16.gguf`, 1,354,162,912 bytes) and [AbrarAlam/disasterm3-qwen25vl3b-c-gguf](https://huggingface.co/AbrarAlam/disasterm3-qwen25vl3b-c-gguf) (the 3B: `3b-c-Q4_K_M.gguf`, 1,929,901,152 bytes, and `mmproj-3b-c-f16.gguf`, 1,338,428,096 bytes), each with a card. Every file's sha256 on Hugging Face matches the PC's copy; the 3B's also match the team dataset's.
  - **A correction found while checking the abstract, now fixed on the card:** the 3B card said its laptop score (39.72%) was compared with "the same file on a T4". The T4 run (40.83%) was the bitsandbytes NF4 model, a different 4-bit format, and the 44.49% on the whole benchmark is that NF4 model too; the card now says so, and that the GGUF files were run on 360 questions, not the whole benchmark. The docs already said "the T4's NF4".
- **7 Dec, 03:20: Tamanna's A3 gets a second seed (your pick: "A3 second seed").** Copies of A3's two notebooks with seed 7 ([taska-a3-1s7-finetune-r9-area.ipynb](Tamanna_task_2/Plan_4/taska-a3-1s7-finetune-r9-area.ipynb), [taska-a3-2s7-test-area-once.ipynb](Tamanna_task_2/Plan_4/taska-a3-2s7-test-area-once.ipynb); A3's own notebooks unchanged). They run on account 4 (the one with the private RescueNet data) after its ConvNeXt seed ends, since Kaggle runs one GPU session per account. **Rule:** A3s7 passes A3's bars (building at least 0.47, destroyed at least 0.23); the paper then gives the two-seed mean. **Expected:** building 0.50 to 0.57, destroyed 0.36 to 0.46.
- **7 Dec: your picks from the design note are locked in [T3_Website_v2/DESIGN_DECISIONS.md](T3_Website_v2/DESIGN_DECISIONS.md):** unsure buildings faded with a dashed outline and count ranges; three-part cards on hot spots and on a tapped building; the whole site in English and Bangla, and the summary card in 10 languages (marked machine-translated, right-to-left for Arabic and Urdu); the helper's fallback banner and 25 to 40 tests; Tamanna's Tasks B and C in both prototypes, Task D as a paper note. Helper: reports as a background job, a switch per feature, large photos cut into tiles, phones off by default (switch plus code), a small zip plus a download script.
- **7 Dec: older docs swept for the final map:** [Phase2_Plan.md](Phase2_Plan.md) and [Research_Directions_Beyond_Finetuning.md](Research_Directions_Beyond_Finetuning.md) now open with the 2 Dec (0.3905 / 0.4477), 6 Dec (A3 0.4115; Layer 3 closed) and 7 Dec (steps 10 and 11) status. The 1-minute video is replaced ([CSE499B_1-min_video_demonstration.mp4](../others/CSE499B_1-min_video_demonstration.mp4)).
- **7 Dec, 02:52: R16c steps 10 and 11 started on Kaggle (your go: "utilize my accounts to the fullest", the two grader items of the audit's §7).** Both try to lift the map's weak part, the grading (on the test pairs a perfect grader on SAM 3's outlines would lift the hybrid map to 0.544, against E9's 0.448; corrected 10 Dec, audit fix D2: the 0.614 ceiling first quoted here was on all 645 validation pairs, leaks included, with another method, so it isn't comparable with E9's 0.3905).
  - **Step 10, grading with flips and turns** ([r16c-step10-grading-tta.ipynb](Champion_Task/r16c-step10-grading-tta.ipynb), account 2, `abrar2222864642/r16c-step10-grading-tta`): no training; step 9's three graders grade each crop in the 8 flips and turns, averaged; the label biases are picked again on step 9's held-out buildings. Self-check first: without the views each grader must give step 9's held-out score within 0.002.
  - **Step 11, a ConvNeXt-Tiny grader** ([r16c-step11-convnext-grader.ipynb](Champion_Task/r16c-step11-convnext-grader.ipynb)): step 9's recipe with ConvNeXt-Tiny in place of ResNet-50 and the learning rate 1e-4 (step 9: 3e-4, too high for ConvNeXt); one seed per account at once (42 on account 5, 43 on account 1, 44 on account 4), each grader pushed to Hugging Face before grading. Accounts 1 and 4 got their own copy of `r16c-step9-test-outlines`, from the same two PC files.
  - **Rules, fixed before the runs:** each candidate (E9-TTA; E11 and E9+E11) must beat E9 by at least 0.005 on validation (0.3905, mIoU at most 0.01 lower), then beat 0.4477 on the test pairs with the 95% redraw interval above 0. **Expectation:** step 10 about even odds (+0.000 to +0.010 on validation); step 11's E9+E11 the likelier pick (+0.005 to +0.015). About 2.5 h and 2 h.
  - **Checked on the PC before the push:** the ConvNeXt grader's shapes (28.4M weights, 4-channel patch layer); one view gives step 9's grading to 2e-7; the 8-view grade is unchanged when a crop is turned and flipped. Hugging Face private storage 53.6 of 100 GB.
- **7 Dec, 02:40: T2 step 8 started on Kaggle (account 3, internet off): run 4's report flow on T2b's ten test scenes** (your go: "fire option 1 on kaggle").
  - **What:** the final report flow (run 4's code, our 7B in vLLM on two T4s, photo tool on) writes the six reports for each of T2b's ten scenes (one per event), so the "0 wrong numbers" claim rests on 60 reports, not 12.
  - **Why:** the claim now stands on run 4's two pairs and the laptop rerun of the same two pairs. Ten events is what the paper needs to state it without the two-pair caveat.
  - **How:** new [ten_flow.py](Offline_RAG_KR2/disasteller_offline/ten_flow.py) (`fixed_flow_c4.py` unchanged, pointed at `t2b_scenes/`), [make_ten_upload.py](Offline_RAG_KR2/make_ten_upload.py) (48 files, private dataset `redwannewaz/disasteller-offline-ten`), and the notebook [t2_step8_ten_scenes_run.ipynb](Offline_RAG_KR2/t2_step8_ten_scenes_run.ipynb), a copy of run 4's with only the scenes, the flow name and the output names changed (run 4's notebook untouched). Kaggle: `redwannewaz/t2-step8-ten-scenes-run`.
  - **Rule and expectation, fixed before the run:** every scene passes `check_run.py` with no outside connection, and the number check (rule 2) finds 0 wrong and 0 misused across the 60 reports. Expected: all pass, unsourced at most 5, the guard replaces at most 10 numbers, 5 to 8 min per scene, about 1.5 h in all.
  - **Done 7 Dec, 04:00: passes** (entry above).
- **6 Dec: Tamanna's Task A3 (area split) COMPLETED and verified on Kaggle `acc4` on her behalf: A3 PASSES both bars on unseen ground** ([README](Tamanna_task_2/Plan_4/TaskA3_AreaSplit_README.md), [Plan](Tamanna_task_2/Plan_4/TaskA3_AreaSplit_Plan.md), [scores.csv](Tamanna_task_2/Plan_4/results/TaskA3-RescueNet-area/scores.csv)).
  - **A3-0 (3 Dec, 17.4 min CPU, 19/19 checks):** `tamannamou123/rescuenet-area` built and verified (`3,513` train, `425` val, `436` test with `174` holding a destroyed building, `120` gap photos dropped; `0` of `436` test photos overlap train or val; `0` of `425` val photos overlap train; `4,044/4,044` train/val arrays match A2-0).
  - **A3-1 (6 Dec, Kaggle `acc4` Tesla T4, 5/5 checks):** 1-epoch smoke test passed (`2.0` min, `1.01` min/epoch), followed by the full 40-epoch run (`42.0` min, `0.97` min/epoch; total `~0.73` GPU h). Chosen epoch **31 of 40** (`a3_chosen.pth`, MD5 `d7682e66df1b4ef5b2cd209dab269989`; val TTA building IoU `0.6477`, destroyed IoU `0.0750`, mIoU `0.4713`, score `0.3263` on the low-destruction south-east validation zone).
  - **A3-2 (6 Dec, Kaggle `acc4` CPU, 22.3 min, 9/9 checks including `0.00000%` pixel diff against A2-2 on the 46 shared test photos):** scored once on the 436 held-out north-west Mexico Beach photos (0.5 m, 8-view TTA):
    - **A3 (unseen ground, decides):** Building IoU **`0.5343`** (bar `>= 0.47`, **met**), Destroyed IoU **`0.4115`** (bar `>= 0.23`, **met**), mIoU **`0.5246`**, Intact `0.2925`, Damaged `0.4521`, Destroyed recall `0.5742`, precision `0.5923` (std: building `0.5064`, destroyed `0.3923`, mIoU `0.4975`).
    - **References on the exact same 436 photos (TTA):** R9 zero-shot `0.2401` building / `0.1481` destroyed / `0.3500` mIoU (A3 gains `+0.2942` / `+0.2634` / `+0.1746`); A2 seen ground `0.6546` building / `0.5400` destroyed / `0.6642` mIoU (seen-ground overlap worth `+0.1203` / `+0.1284` IoU).
    - **Honest check vs pre-run expectation:** passes both bars; destroyed IoU (`0.4115`) landed inside `[0.30, 0.55]`; building IoU (`0.5343`) landed `0.0157` below `[0.55, 0.72]` and `-0.1203` below A2 (wider than `0.02-0.10`). Caveat stays explicit: same storm (Hurricane Michael, hardest-hit end of town), not a new event. Numbers-only CSVs/JSONs saved in `Plan_4/results/TaskA3-*` (zero RescueNet photos/masks) and synced across all trackers, docs, and CVPR paper Table 5 + `main.tex`.
- **6 Dec: Ridita's Layer 3 (step 3a + step 3c) verified; closes cleanly as a negative result** ([README](Layer3_Task/README.md), [step 3c rule tests](Layer3_Task/results/step3c-ip2p/rule_tests.csv), [picture scores](Layer3_Task/results/step3c-scores/set_scores.csv); commits `08b436def` and `5c94f8783`).
  - **Training (`step3a`) and generation (`step3a-generate`):** `timbrooks/instruct-pix2pix` (UNet 859.5M params) trained 10 epochs (`57,980` pairs, 58 chunks) in `772.2` min across 2 T4 sessions (`10.12` GB peak, all losses finite, 6/6 checks passed). Generated `645` PNGs in `176.3` min (`14.01` s/pic, zip `1,118.2` MB, 6/6 checks passed; PSNR `15.68` vs copy `18.24`, SSIM `0.4030` vs `0.4588`, LPIPS `0.5773` vs `0.4620`).
  - **R11 scoring (`step3c-ip2p`):** zip SHA-256 matches generation identically; 5/5 checks passed; `R11 real`, `R11 copy` and `R9` match `step2b/per_pair.csv` identically on `1,290/1,290` rows each. On the 605 clean pairs (TTA): mIoU **`0.3816`**, Destroyed IoU **`0.0927`**, Building IoU `0.3316`, Turkey mIoU `0.2221` (copy `0.2729`, R9 `0.3860`). **Fails all three tests:** Test 1 `0.3816 < 0.5604`; Test 2 minus R9 `-0.1586` (95% CI `-0.1773` to `-0.1386`); Test 3 minus `copy` `-0.0230` (95% CI `-0.0422` to `-0.0009`).
  - **Picture diagnostics (`step3c-scores`):** 7/7 checks passed; worse than pix2pix on every score (L1 share recovered `-0.4526` away from damage and `-0.0332` at damage; LPIPS `-0.1879` at damage; AUC `0.5076`; KID `0.0373` / FID `86.7` vs pix2pix `0.0258` / `62.6` and copy `0.0030` / `32.5`; fine-detail log2 ratio `+1.5934`).
  - **Decision and docs updated:** step 3b (CraftX paid GPU) is closed; system stays on R9 (`0.5402`) when no before-photo exists; updated `README.md`, `Task_Ledger.md`, `Model_Comparison_Report.md`, `Final_Deliverables_Plan.md`, `Team_Status.md`, `Project_Guide.md`, `System_Architecture_Plan.md`, `System_Design_Notes.md`, `Next_Steps_Roadmap.md`, `Handoff_Plan_4Dec.md`, and the paper's `tab5_negative_results.tex` + `main.tex`.
- **4 Dec: work paused at the weekly limit; everything to continue is in [Handoff_Plan_4Dec.md](Handoff_Plan_4Dec.md).**
  - **Website prototype 2:** Abrar didn't like the first home page (too sober, bland colours and type, no wow factor, the contour background cut off at the top). The home is rebuilt as a hero in three candidate looks (`?look=a` night operations, `b` signal, `c` field report), with the audience tabs and a "new" badge in it and the contour background removed from home; typecheck and lint pass; **not yet shown**: screenshots of all three come first next session, and he picks.
  - **His new rule:** for design work, show options and in-between screenshots to choose from, not only the finished build.
  - **Kaggle:** all five accounts idle. **Tamanna's A3 plan:** approved by Abrar with a 1-epoch smoke test first.
  - **The keep-warm timer is stopped** to save the last of the weekly limit.
- **3 Dec, 16:45: the local helper works: status, the full map and questions** ([helper/README.md](T3_Website_v2/helper/README.md)).
  - **The grading check, exact:** fed the GPU's outlines of the laptop test's 8 pairs, the helper's averaged step-9 graders give all **249 of 249** outlines the reference grade (63 s on the processor).
  - **`/map` on the Turkey pair 357:** 26 outlines, 25 intact, 1 not a building, as the reference; 254 s on the processor (SAM 3 204 s).
  - **`/ask`:** the 3B answered a destroyed-count question with options in 105 s ("0", which the graders agree with).
  - **Safety:** 127.0.0.1 only; another website's request is refused (403); PNG and JPEG only, up to 20 MB; one heavy model at a time.
  - **Next:** the reports as a background job, then the switches on "Try it" that call it.
- **3 Dec, 15:45: run 4 is replicated in full on a laptop processor: both pairs pass, 244 numbers with 0 wrong, 0 unsourced, 0 misused** ([number check](Offline_RAG_KR2/results/t2_laptop/t2_laptop/README.md)).
  - **Santa Rosa:** six reports in 44.8 min, run 4's pass rules pass, network to 127.0.0.1 only, server peak 6.70 GB. **Turkey:** 49.8 min, the same (above).
  - **Both pairs, number check (run 4's rule, both versions):** 244 numbers, 0 wrong, 0 unsourced, 0 misused (run 4 on GPUs: 178 numbers, the same zeros).
  - **For the helper:** "Write the six reports" is a background job of about 45–50 min per pair on a laptop, with a progress bar; the laptop setup is the 4-bit 7B and its image part in llama-server, and the flow in its own environment (CrewAI 1.15.2).
- **3 Dec, 14:55: the reports run on a laptop processor and pass the number check: the Turkey pair** ([number check](Offline_RAG_KR2/results/t2_laptop/t2_laptop/README.md), [notebook](Offline_RAG_KR2/t2_laptop_number_check.ipynb), [the run](Offline_RAG_KR2/results/t2_laptop/t2_laptop_internet_off/)).
  - **Six reports in 49.8 min** (run 4 on two T4s: about 5.5 min), with our 7B in 4 bits and its image part through llama-server on this PC's processor; the server peaked at 6.83 GB. Per report: 2.3 to 15.2 min; median section call 58 s.
  - **Run 4's pass rules: pass** (`check_run.py`, exit 0). **Network:** 4 lookups and connections, all to 127.0.0.1; nothing outside the PC.
  - **T2 step 7's number check, run 4's rule: 167 numbers, 0 wrong, 0 unsourced, 0 misused: passes both rule versions.** The notebook is T2 step 7's, with only the runs and the output folder changed.
  - **So:** the whole report chain works on a laptop with no GPU, in about 50 min per pair. The Santa Rosa pair runs now, to replicate run 4 in full.
- **3 Dec, 13:55: run 4's reports, written again on this PC's processor (the laptop test of the report chain), run now on the Turkey pair.**
  - **What's the same as run 4:** the flow's files (copied from `Offline_RAG_KR2/disasteller_offline/` unchanged), the scene and its C4 facts, the photos (downloaded from the benchmark mirror), the guideline index, internet off for the flow. **What's different:** our 7B in 4 bits with its image part, through llama.cpp's `llama-server` (context 16,384; run 4's largest call was 6,723 tokens), instead of vLLM at 16 bits on two T4s.
  - **Made for it:** the 7B's image part, `mmproj-7b-l0s2-f16.gguf` (1.35 GB), from only the 390 image tensors of the 16.6 GB file, fetched by byte range; it described a Turkey photo sensibly in 120 s at 5.7 GB. And the flow's own Python environment (`D:\CSE499_laptop_test\flow-venv`: CrewAI 1.15.2 as in run 4, PyTorch 2.15 CPU), kept apart from `cse499`.
  - **Judged by:** run 4's pass rules (`check_run.py`) and T2 step 7's number check, which must find 0 wrong, unsourced or misused numbers. Expected: about an hour for the pair.
- **3 Dec, 13:15: the laptop 7B is timed; the reports on a laptop use the 4-bit version.** One report section (a 4,323-token prompt from our guideline passages, about 75 tokens back), on this PC's processor with the editor still running:

  | Version | Reading | Writing | Peak memory | One section |
  |---|---|---|---|---|
  | 4-bit (`7b-l0s2-Q4_K_M.gguf`, 4.68 GB) | 23.9 tokens/s | 4.26 tokens/s | 5.71 GB | 199 s |
  | 8-bit (`7b-l0s2-Q8_0.gguf`, 8.10 GB) | 14.0 tokens/s | 3.17 tokens/s | 8.03 GB | 333 s |

  - Both wrote the same sensible text. The 4-bit is 1.7 times faster and leaves room on a 16 GB laptop, so it replaces the 8-bit plan. The number check still runs on every report.
  - **Per pair:** run 4 sent about 157,000 prompt tokens, but within a report every section repeats the same opening (task, rules, facts, passages) and llama-server reuses a repeated opening, so about 50,000 are read: roughly an hour per pair in 4 bits. That's background work, with a progress bar, not a live answer. To be measured on one full pair, with the number check.
  - **The image part:** the report flow's first calls describe the after-photo. The 390 image tensors (1.35 GB of the 16.6 GB file) are being fetched by byte range and converted to `mmproj-7b-l0s2-f16.gguf`.
  - Files: `D:\CSE499_laptop_test\time_7b.json`; the script is kept with the helper's build notes.
- **3 Dec, 12:30: prototype 2 gets our own reports and a written summary; the laptop 7B is being timed.**
  - **Reports page:** run 4's 12 reports (20 Nov: two unseen test pairs, our 7B, internet off, 0 wrong numbers) now come first, word for word (byte copies of the run's files), by pair and by report, with their caveats and links to the run. The 11 Nov proof run on DisasTeller's sample photos follows, as before.
  - **Written summary under every map (Explore and Try it):** sentences made by code from the map's table (counts, the destroyed buildings near each hot spot, the safe areas and their distances, the limits), labelled "not written by an AI model". Four self-checks added; typecheck, lint and self-checks pass.
  - **The laptop 7B:** the 4-bit version is made (`7b-l0s2-Q4_K_M.gguf`, 4.68 GB). Edge's background processes (5.9 GB) and the prototype's dev server were stopped to free memory; both versions are being timed on one report section (a 5,000-token prompt, 150 tokens back).
  - **Found:** run 4's report flow also asks the 7B to describe the after-photo (2 calls per pair), so the laptop 7B needs its image part too. The repository holds one 16.6 GB file; only the image part (about 1.3 GB) would be fetched, by byte range. Per pair, run 4 sent about 157,000 prompt tokens in 31 section calls and got about 4,500 tokens back.
- **3 Dec, 11:50: the 7B report writer is in the laptop format, but its first timing isn't usable.**
  - **Made:** `D:\CSE499_laptop_test\gguf\7b-l0s2-Q8_0.gguf` (8.10 GB, SHA-256 in `7b-l0s2-Q8_0.json`), the language part of `disasterm3-qwen2.5vl7b-l0s2-mergedFP` in 8 bits, converted in 10.2 min; the 15.5 GB download is deleted.
  - **First test in `llama-server` on this PC:** it loads and answers sensibly, but at 0.1–0.3 tokens per second. This PC had 37 GB of memory committed against 15.6 GB of RAM (about 90 Edge processes, the editor, a dozen Node processes), with 0.09 GB available, so the model was read from disk on every step. The timing says nothing about a laptop where the helper runs alone. The server is stopped.
  - **Next:** a 4-bit version (`7b-l0s2-Q4_K_M.gguf`, about 4.7 GB) is being made, so both can be timed under the same conditions once memory is freed. Then the report chain runs through the faster one that passes the number check (0 wrong numbers).
- **3 Dec, 11:30: prototype 2's home page is built** ([T3_Website_v2/README.md](T3_Website_v2/README.md); prototype 1 untouched).
  - **The opening:** a 3D night scene of the Santa Rosa pair (three.js, bundled, offline): the after-photo as the ground, the 144 mapped buildings as blocks in their damage colours (100 intact, 5 damaged, 39 destroyed), a searchlight beam moving between the 3 hot spots, beacons on the 3 safe areas, and the note that heights show the class only. Reduced motion stops it; no WebGL falls back to the slider.
  - **Under it:** four numbers from the facts file (0.448, 0, 33 MB, 2.1 to 5.5 s), each linked to its source; "Who it is for" tabs marking each feature "Works today" or "In progress"; "Where it runs" with screenshots of the site.
  - **Checks:** typecheck, lint, facts (48), palette and self-checks pass; screenshots at 1440 px and 390 px show no console errors (one first-frame bug found and fixed).
  - **Running:** the 7B report writer's download (13 of 15.5 GB at 11:20), then its conversion to the laptop format.
- **3 Dec, 10:00: the docs carry 0.4477 and 2 Dec's results, and the plan is saved (your go on all four).**
  - **Updated:** the README (front-page claims, goals table, step tables 17–19, result tables, "How to run", "In progress"); the website's facts in both prototypes (`npm run facts`: 48 facts pass) and "How it works" step 2; the paper's Table 1 and Figure 1, regenerated from step 9's files; the ledger, the model comparison report (§4.11–4.12, §5), the design notes, the deliverables plan, team status, the roadmap, the project guide and the paper audit. The slides and posters wait until next week.
  - **Your four answers:** phones over the laptop's Wi-Fi, yes (after the helper); the plan saved as [System_Architecture_Plan.md](System_Architecture_Plan.md); seed 42 stays the system's model and the paper reports both seeds; prototype 2's look first. The drone mode stays out until Tamanna's split by area.
- **3 Dec, morning: section 4 of the system plan runs (your go): the website's second prototype and the local helper.** Prototype 1 (`T3_Website/`) stays as it is; everything new goes into a copy.
  - **Now:** prototype 2's look (a 3D night scene of Santa Rosa from our real building table, audience tabs, a device showcase, a band of numbers), then the helper and "Try it"'s new switches (full map, ask a question, write the six reports), tiling of large photos, our own 12 reports on the Reports page and a written summary from code.
  - **Running on the PC:** the 7B report writer (`disasterm3-qwen2.5vl7b-l0s2-mergedFP`) is being downloaded and converted to one 8-bit GGUF of its language part (`D:\CSE499_laptop_test\gguf\7b-l0s2-Q8_0.gguf`, about 8 GB). The download (15.5 GB) is deleted afterwards: D: has 34 GB free, C: 9 GB.
  - **Taken as decided with the go:** you build the helper (Aryan's part 2 is on hold; note in his brief), and the reports on a laptop use the 7B at 8 bits.
- **3 Dec, 08:45: Aryan's brief brought up to date for the new graders (your go), and his model dataset is at version 2** ([brief](Aryan_Task/T3_App_Brief.md)).
  - The brief now describes find-then-grade with the three step-9 graders averaged, names the notebook each piece of code comes from, and warns against the old crop sizes. Its check is exact: every one of 249 outlines on the laptop test's 8 pairs must get the grade in [the reference](Champion_Task/R16c-results/step9/helper_check/README.md).
  - A note at the top says part 2 is now built on your side.
  - `abrarmohammedtanzim/t3-helper-models` version 2 is ready on Kaggle: the three graders (100.7 MB each, SHA-256 in its README), their calibration and settings, and `helper_check_8_photos.zip`.
- **3 Dec, 08:07: weekly update 7 written** (`others/CSE499B_update_7.tex` and `.pdf`, 2 pages, the Group 5 footer, every number linked; kept local like update 6). Noman's section is marked "To fill".
- **3 Dec: the push of `88b808d03` was refused,** because GitHub has Tamanna's two A2-3 commits. They touch only her folder, so `git pull --rebase --autostash` then `git push` applies both cleanly.
- **3 Dec: Tamanna's A2-3, the GPS overlap check, is done and checked on GitHub** (`a1ea67c97`; the expectation `ed4ae4197` went up 40 min before the run; [README](Tamanna_task_2/Plan_4/TaskA2_FineTune_README.md)).
  - 449 of RescueNet's 450 test photos show ground that training or validation photos also show, 421 of them completely. So A2's 0.738 and 0.559 show adaptation to a drone camera and scale on seen ground, not unseen ground.
  - **Recommended:** a split by area of the town (about 1 GPU h), planned and fixed before the run, result by Fri 4 Dec night. The message for her is drafted; sending it is yours.
- **2 Dec, 22:21–22:40: R16c step 9 is done, and by its rule the new graders replace E8's** ([comparison](Champion_Task/R16c-results/step9/compare/README.md), [notebook](Champion_Task/r16c-step9-compare.ipynb), run on the PC).
  - **What changed:** three Siamese ResNet-50 graders that see each building in a 160 px crop with 96 px of surroundings (step 5: ResNet-18, 128 px, 32 px), averaged. Training took 235.8 min on account 5; held-out grade IoU 0.6312, 0.6258 and 0.6282.
  - **Validation (605 clean pairs):** 0.3626 → **0.3905** destroyed IoU; mIoU 0.5938 → 0.6008. All six graders averaged scored 0.3819, so the three new ones are picked.
  - **Test (2,007 pairs, scored once):** 0.4379 → **0.4477** (+0.0098; middle 95% of 10,000 redraws 0.0013 to 0.0195); mIoU 0.5603 → 0.5657; Turkey 0.3554 → 0.3760; sharper photos 0.2545 → 0.2752.
  - **Expectation:** 2 of 5 met (the validation gain was larger than expected; six graders didn't beat three).
  - The three graders are on Hugging Face (`AbrarAlam/disasterm3-qwen25vl3b-l2`, `r16c-step9/`), and the local copies are deleted.
  - **Waiting on you:** 0.4477 into the README, the website's facts, the paper and the core docs (the slides and posters wait until next week).
- **2 Dec, 16:31–17:09: R16c step 9's runs.** Smoke test v2 (account 2) failed on a self-check written for step 5's 32 px margin, not on the training code; the check was fixed and tested on the PC. Smoke test v3 passed on account 5 (16:33–16:54). The full run sat in Kaggle's queue and was re-pushed 4 times, then started at 17:09.
- **2 Dec, 16:30: the seed-7 3B is scored, and by the rule fixed on 30 Nov the 3B's result is robust** ([results](Champion_Task/L2-step4-results/cs7-full/L2S4/README.md), with its executed notebook).
  - **Mean of six: 46.81** (seed 42: 43.74), above the paper's fine-tuned 7B (40.45) and our 7B (39.20). **Fair counting: 63.49%** against the blind rule's 40.91% (p ≈ 10⁻⁵⁴).
  - **Seed noise: +3.07 points,** all on building counting (+4.33), road damage (+2.19) and relations (+10.61), the tasks where the options help; disaster type, damaged objects and scene don't move.
  - **Expectation:** 1 of 3 met (the loss as expected; the mean and fair counting came in above their ranges).
  - **Waiting on you:** the paper's choice. Recommended: seed 42 stays the system's model (its laptop file and every test use it), and the paper reports both seeds and their mean (45.28).
- **2 Dec, 16:24–16:31: L2 step 7b is done: the 806 multiple-choice training examples taught the 3B to read the counting options** ([comparison](Champion_Task/L2-step7b-results/compare/README.md), [notebook](Champion_Task/l2-step7b-compare.ipynb); run A on account 5, 1.09 h; run B on account 3, 0.86 h).
  - **Fair counting without photos:** our 3B (c) 64.04%; the 3B trained with no multiple-choice examples 30.22%; the untrained 3B 34.67%; our 7B 48.55%. (c) beats each beyond chance, and (b) doesn't beat the blind rule (40.91%), so the rule reads "the multiple-choice examples taught it".
  - **Expectation:** 5 of 6 met; the miss is our 7B, which beats the blind rule without photos a little.
  - Run B's log shows no upload to Hugging Face; the downloaded copy is the only one outside Kaggle.
- **1 Dec, 23:06 (logged 3 Dec): Ridita's step 3b is on hold, your message to her:** no CraftX spending unless step 3a passes 0.5604. Step 3a's numbers were due Wed 2 Dec night; as of 3 Dec morning they aren't on GitHub.
- **2 Dec, 15:30: E8 confirmed, with no training: one ensemble of the three graders lifts C4 to 0.4379 on the unseen test pairs (from 0.4296)** ([results](Champion_Task/E8-results/README.md), [notebook](Champion_Task/e8-building-level-grading.ipynb), run on the PC from saved files).
  - **What changed:** each building's damage is taken from the three graders' averaged probabilities, instead of reporting the mean of three separate maps.
  - **Validation (605 clean pairs):** 0.3501 → **0.3626** destroyed IoU (+0.0125); mIoU 0.5881 → 0.5938.
  - **Test (2,007 pairs, scored once):** 0.4296 → **0.4379** (+0.0084; middle 95% of 10,000 redraws 0.0047 to 0.0124, all above 0); mIoU 0.5555 → 0.5603; Turkey 0.3231 → 0.3554.
  - **Also tried:**
    - the U-Net's vote inside each outline (F) added nothing beyond E, and with more weight fell sharply;
    - leaning on neighbouring buildings (N) gained at most 0.001 over E. The rule picks the candidate with fewer parts when two are within 0.002.
  - **Expectation:** 3 of 6 met. E gained more than expected, and the pick was E, not E + F.
  - **Waiting on you:** whether 0.4379 replaces 0.4296 in the README, the website's facts, the paper's table, the slides and the poster.
- **2 Dec, 15:20–15:26: L2 step 7b (why only the 3B (c) reads the options) runs:** run A (the 3B (b) and the untrained 3B, account 5, since 15:20) and run B (our 7B, account 3, re-pushed at 15:26 after a 3-minute queue). Both smoke tests passed ([notebook](Champion_Task/l2-step7b-no-photo-why.ipynb)).
- **2 Dec, 12:27: the seed-7 3B's benchmark scoring runs on account 5** ([notebook](Champion_Task/l2-step4-winner-benchmark-cs7.ipynb)).
  - **Training:** finished at 12:01 with session 6 (211 of 211 steps; the adapter is `c-s7/final`).
  - **The copy:** L2 step 4's notebook with the adapter changed and no runner-up.
  - **A first smoke test failed:** the private adapter couldn't be downloaded, because my copy lacked the runner's two token lines. They were added, and the second smoke test passed.
- **2 Dec, 09:50: the "no photo" check (L2 step 7) is done: vision stays** ([comparison](Champion_Task/L2-step7-results/compare/README.md)).
  - **Scores:** our 3B without its photos scores 26.44 (with them: 43.74), and the text-only 3B given C4's facts 14.76.
  - **The finding:** the two counting tasks don't need the photo. Building counting is 51.88 without against 49.79 with, and fair counting 64.04 against 57.39, because the options give the answer away. When 0 is an option it is never right, and the second-smallest option is right 41% of the time.
  - **On the four photo tasks** the 3B scores 41.51, behind GPT-4.1 (50.80) and the paper's fine-tuned models.
  - **Recorded:** the README caveat, a new step row and the comparison report §4.11.
- **2 Dec, 08:59: the "no photo" check (L2 step 7) runs on account 5** ([notebook](Champion_Task/l2-step7-no-photo-check.ipynb), `torshaalam/l2-step7-no-photo-check`, version 2).
  - **Smoke test passed (08:53–08:56)** ([saved](Champion_Task/L2-step7-results/smoke/L2S7/README.md)): both models loaded on their own T4 (8.5 and 6.2 GB), every answer came back as option letters, with 0 empty and no errors, at about 0.3 s per question. So the full run should take under an hour.
  - **The question:** how much of our 3B's 43.74 (mean of six) comes from seeing the photo, and can text alone match it?
  - **Run 1:** our 3B (c) with its photos taken out of the prompt.
  - **Run 2:** Qwen2.5-3B-Instruct, text only, given C4's facts for each question's after-photo. The facts are building counts by class, how much of the image the buildings and the destroyed buildings cover, and the hot spots, with no file or event names. C4's table covers 9,962 of the 10,675 questions.
  - **Expectation and rule, fixed before the run:** both runs well below 43.74, with only counting rising in run 2. A text-only model replaces the 3B only if it scores level with it on the paired McNemar test; otherwise both runs become the paper's "no photo" baselines.
  - **Inputs:** the benchmark mirror (shared with account 5), its token dataset, and the new private `torshaalam/l2s7-c4-facts`.
- **2 Dec: Tamanna's A2 passes both bars: R9 fine-tuned on RescueNet's drone photos** ([results](Tamanna_task_2/Plan_4/TaskA2_FineTune_README.md), `60b6a986b`).
  - **Test, 450 photos at 0.5 m with TTA, scored once:** building IoU **0.7382** and destroyed IoU **0.5594**, against bars of 0.47 and 0.23. R9 as it was scored 0.3182 and 0.0994.
  - **The epoch:** chosen on validation by the rule fixed before the run: epoch 38 of 40 (validation 0.7321 and 0.4702).
  - **Duplicates:** no photo is pixel-identical across or within the splits.
  - **Cost:** 0.8 GPU h on a T4. The CPU run noted below was replaced by this T4 run.
  - **Against her expectation:** destroyed IoU came in above her 0.25–0.45 range, and damaged isn't the weakest grade (all three score about 0.55).
  - **Caveat:** train and test share the storm and the drone flights, and overlap between neighbouring frames isn't measured. She can find it from the photos' GPS positions (CPU only); due 4 Dec if you approve. Until then the paper says "the same storm seen by the same drone".
- **2 Dec, 00:31: the 3B (c) seed-7 training, session 4 ended at step 166 of 211. Session 5 runs on account 3** ([results](Champion_Task/L2-step2-results/train-cs7-session4/)).
  - **Session 4:** the loss keeps falling slowly, averaging 0.60 over its 42 steps (session 3: about 0.61–0.67), with no errors. Checkpoint 166 is on Hugging Face, and the local copy (1.4 GB) is deleted.
  - **Session 5 started at once, at 00:31,** on account 3 (`redwannewaz/l2-step2-train-3b-cs7`), with the same notebook. Account 3 can read every input. At about 15 minutes per step it reaches about step 208 around 11:00, leaving account 3 about 4.5 GPU h.
  - **Next:**
    - session 6: the last 3 steps and the finished adapter, about 1 hour on account 3;
    - the scoring, about 4.5 GPU h, on account 5 (30 h, unused). It's ready since 2 Dec: you shared both inputs (`redwannewaz/disasterm3-bench-mirror-v2` and `abrar2222864642/l2-step3-heldout-select`), and its token dataset `torshaalam/l2-hf-write-token` is made. Account 2 can't take it before Friday, because 6 h stay free there.
- **2 Dec: Tamanna's A2 fine-tune (`taska-a2-1-finetune-r9`) runs on the CPU, not a T4.** It takes 19 min per epoch, so the 2.5 h time guard stops it after about 7 of its 40 epochs, with the learning rate barely lowered. Her plan expects a T4 (about 1.2 GPU h for all 40), and says to stop and ask if 40 epochs don't fit in 2.5 h. Validation so far: by epoch 3, building IoU 0.6388 and destroyed IoU 0.3450, both above the bars (0.47 and 0.23). Waiting on your call: rerun on a T4, and don't score the test split with this run.
- **2 Dec: Try it's gallery photos are now labelled with the pair's name** ([TryItRunner.tsx](T3_Website/src/components/TryItRunner.tsx)), for example "santa_rosa_wildfire_00000058 (the gallery's before photo)".
  - **Before:** both photos showed the after-photo's file name, because `pair.json` names only the after-photo. The photos themselves were always right.
  - **Checks:** typecheck and lint pass.
  - **Still to do:** the live site shows the fix only after the next build and deploy.
- **1 Dec, night: the Signal deck and poster in the animated deck's look, with its fonts installed and embedded.**
  - **Slides:** `others/slides/CSE499B_Final_Presentation_Signal_deckstyle.pptx`. The Signal deck's 14 slides with the animated deck's fonts (Source Serif 4 headlines, DM Sans text, IBM Plex Mono labels), its colours, and the navy grid on the dark slides. `restyle_signal_like_deck.py` restyles it, then `embed_fonts.ps1` saves it from PowerPoint with 10 font files embedded, so it looks the same on the classroom PC. Six slides exported from PowerPoint were checked: the right fonts, nothing overflowing.
  - **Poster:** `others/poster/CSE499B_Poster_A0_landscape_v1_signal_deckstyle.pdf`, the first Signal poster restyled the same way.
  - **Fonts:** open-licence fonts that allow embedding, installed for your Windows account only. Restart PowerPoint once if it was open. Google Slides and LibreOffice ignore embedded fonts, so present from PowerPoint or the animated HTML deck.
  - The Signal deck and every other version stay as they were. The push is item 6 under "Needs you now".
- **1 Dec, midnight: the animated deck and a matching poster** (Abrar's pick: the reference deck `others/review_deck_skill_comparison/4_frontend-slides.html`, kept locally and git-ignored).
  - **Deck:** `others/slides/animated/CSE499B_Final_Presentation_Animated.html`. 19 slides, with the reference deck's stylesheet, slide controller and in-browser editing reused unchanged. Its PPTX copy for the course upload is `…_Animated.pptx`: one picture per slide, with speaker notes. All 19 slides checked: no overflow, nothing running into the footer.
  - **Poster in the same style:** `others/poster/CSE499B_Poster_A0_landscape_v3_deck.pdf`.
  - **Kept for comparison:** Neon's drafts; the first Signal versions (`…_v1_signal.pdf`, `CSE499B_Final_Presentation_Signal.pptx`); and the map-sheet versions (`CSE499B_Poster_A0_landscape.pdf`, `…_MapSheet.pptx`).
- **1 Dec, 23:30: the poster and slides redesigned** (Abrar disliked the first drafts: the poster was portrait and plain).
  - **The look:** navy and cream, Georgia headlines with gold italic emphasis, Consolas labels, thin rules.
  - **Poster:** `others/poster/CSE499B_Poster_A0_landscape.pdf` (A0 landscape), from `poster.html` with `render_poster.mjs`. Headings 50–60 pt, text 24–28 pt, every chart and picture at least 12 × 18 cm.
  - **Slides:** `others/slides/CSE499B_Final_Presentation_Signal.pptx` (14 slides, native PowerPoint charts, the Group 5 footer on every slide), from an earlier version of `build_slides.py` (it now builds the map-sheet deck).
  - Neon's drafts are kept beside them. The video demo was replaced with the 71.6 s remake.
  - **Account 5** (a family member's unused Kaggle account) is being added: `setup-tokens.ps1` now asks for acc5's token.
- **1 Dec, 23:05:**
  - **Tamanna's A2 smoke test passed** (account 4, T4). The duplicate check found 0 identical photos across train, validation and test (pixel MD5). One full epoch takes 1.06 min, so 40 epochs take about 0.71 h. The full run is approved.
  - **The 1-minute video remade** (Abrar's go), in `T3_Website/checks/demo-video/2026-12-01/demo_final.mp4`, 71.6 s. The 3D-view scene is out. In are the installed app reopening with the network switched off, and the closing caption with the benchmark result (43.74, above every model in the DisasterM3 paper). No page errors; only 127.0.0.1 contacted; a 0.17 s black frame at the offline reload was cut. It replaces `others/CSE499B_1-min_video_demonstration.mp4` after Abrar has seen the contact sheet.
  - **Task list written:** `others/neon_tasks.md` (local only): the paper skeleton, figures and tables from the results files, and the poster and slide layouts.
- **1 Dec, 23:00: Ridita's and Tamanna's evening pushes checked.**
  - **Ridita, step 3a** (`040b95813`): the smoke test passed all 5 checks, including generation (13.5 s per picture) and the reload of the checkpoint. Session 1 passed all 4 checks.
    - It trained on 46,000 of 57,980 pairs (about 7.9 of 10 epochs) in 10.4 h, with every loss finite. The loss is flat, about 0.158 at the start and 0.156 at the end, as expected for a diffusion model; the R11 rule decides.
    - Session 2 needs about 2.7 h of training, plus about 2.4 h to generate the 645 pictures, then the R11 scoring.
    - Step 3b (the rented-GPU model) is written and tested on her PC. Her plan expects about 25 GPU h on CraftX (৳1,250–1,350) under a ৳1,500 cap, which Abrar is to confirm.
  - **Tamanna, A2 notebooks** (`ba6bfe723`): all four are built. A2-0 records each photo's pixel MD5. A2-1 reads the duplicate report before training and holds both bars and the 2.5 h stop. A2-2 scores the test with and without any duplicated photos. None has run yet.
- **1 Dec, 19:20: Tamanna's A2 plan checked and approved** ([plan](Tamanna_task_2/Plan_4/TaskA2_FineTune_Plan.md), `fc5245bba`).
  - **The recipe:** R9's recipe, started from R9's weights, on RescueNet's 3,595 training photos at 0.5 m, with 128 px crops.
  - **Choosing and testing:** the epoch is chosen on the 449 validation photos by min(building IoU ÷ 0.47, destroyed IoU ÷ 0.23). The test runs once on a CPU, with A1's bars.
  - **Budget:** about 1.2 GPU h, with a 2.5 h stop, on her account before Saturday's reset.
  - **Her expectation, kept:** passes both, building IoU 0.55–0.75 and destroyed IoU 0.25–0.45.
  - **One check added:** a content hash of every photo across the three splits before training, with any duplicates reported. RescueNet's official split shares flights, so a pass means "this storm's drone photos", not a new event.
- **1 Dec, evening: Ridita's Layer 3 status** (her message; not on GitHub yet).
  - **Step 3a,** the InstructPix2Pix fine-tune, is training on Kaggle's T4. Its smoke test passed all checks. Session 1 of 2 ends tonight; 10 epochs, about 12.7 GPU h in all.
  - **Due:** the 645 generated before-photos and their R11 scores by Wed 2 Dec night (Thu 3 Dec at the latest); the write-up by Sat 5 Dec.
  - **A second model** (on a rented CraftX GPU) is built and tested on her PC. It runs only if its compressor check passes and it can finish by Sat 5 Dec noon.
  - **Asked of her:** push the smoke test and session 1's outputs now, so they can be checked before session 2 ends.
- **1 Dec, 16:58: the overflow-fix rerun (L2 step 6b) is done** (account 2, 0.52 h; [results](Champion_Task/L2-step6-results/full-B-fix/L2S6B/README.md), [notebook](Champion_Task/l2-step6b-base3b-overflow-fix.ipynb)).
  - The untrained Qwen2.5-VL-3B's 443 overflowed answers were asked again with L2 step 4's fix: **0 overflowed**. Its mean of six is **26.55** (25.82 before; the paper's 26.25), and 26.39 on the clean questions. That meets the expectation fixed before the run.
  - **Against our 3B (c):** 2,747 against 959 questions, +16.75 points pooled (p = 2.0 × 10⁻¹⁹⁷).
    - By task, disaster type is now level (62.04 against 55.24, p = 0.011, above the Bonferroni line of 0.0018). Every other task is a lead.
    - On fair counting it scores 34.92%, against the blind rule's 40.91%.
  - The README, comparison report, ledger, roadmap, deliverables plan, goal-status page and team status are updated.
- **1 Dec, 16:42: Aryan's part 1 follow-up is pushed** (`477a3854a`). All five open items are done:
  - the model file is in place (33,163,619 bytes, git-ignored);
  - lint passes, with the demo-video script ignored;
  - installability: 0 manifest errors and 0 installability errors;
  - "Try it" on the sample pair takes 1.91 s online and 1.53 s offline from the stored copy, with `crossOriginIsolated` true;
  - Lighthouse scores: performance 91, accessibility 100, best practices 100, SEO 91.

  **One blocker remains, older than his work:** `npm run build` runs the guidelines check first (`prebuild`). That check fails, because `public/guidelines/searches.json` no longer matches its sources (since the 24 Nov commit). So the site can't be rebuilt, on the PC or on Vercel. Fixing it is Abrar's call.
  - **Fixed the same day (Abrar's go):**
    - **The cause** was line endings, not out-of-date content. Git on Windows checks `searches.json` out with Windows line endings (CRLF), and the check compared it byte for byte with its own Linux-style (LF) output. On this PC the file had been written after checkout, so it passed here; a fresh Windows clone such as Aryan's failed.
    - **The fix:** `scripts/make-guidelines.ts` now ignores the difference in line endings, in its sources and in the comparison. The file's content is unchanged (rebuilt byte-identical).
    - **Tested:** the check passes on both a Windows-style and a Linux-style copy of the file.
- **1 Dec, 16:05: Tamanna's Task A (step A1) is done: the after-only U-Net (R9) doesn't transfer to drone photos** ([README](Tamanna_task_2/Plan_4/TaskA_RescueNet_README.md), commit `c249639dd`). Checked against her files.
  - **The run:** RescueNet's 450 test photos, shrunk to 0.5 m per pixel, with TTA, on a CPU (17.5 min, no GPU hours). All 7 checks passed.
  - **Results:** building IoU **0.318** (bar 0.47) and destroyed IoU **0.099** (bar 0.23). mIoU 0.365, against 0.540 on clean validation. Both fall inside her expectation, written before the run.
  - **The main error:** background called destroyed, on 4.5 times the truly destroyed area. So destroyed recall is 0.58 but precision only 0.11.
  - **Checks on the method:** scoring at full mask size gives the same result. At 1.25 m per pixel it is worse (building IoU 0.115).
  - **Next:** her one-page A2 plan (a fine-tune on RescueNet's training split). Abrar decides between running it before Saturday's reset on her account, or reporting it as future work.
- **1 Dec, 16:20: the untrained Qwen2.5-VL-3B's 443 overflowed answers are being asked again** on account 2 ([notebook](Champion_Task/l2-step6b-base3b-overflow-fix.ipynb)). It uses L2 step 4's overflow fix, word for word, so its comparison row is clean.
- **1 Dec: the README's results section is rebuilt as the consolidated record:** every step, its result, the comparison and the decision, for the damage maps, the language models and the rest of the system.
- **1 Dec, 12:56: the 3B (c) seed-7 training, session 3 ended at step 124 of 211** ([results](Champion_Task/L2-step2-results/train-cs7-session3/)).
  - The loss stays at about 0.61–0.67. Checkpoint 124 is on Hugging Face, and the local copy is deleted. Private storage on Hugging Face: 89.4 GB of 100.
  - **Session 4 was pushed at 12:56** on account 1. It reaches about step 166, and leaves account 1 with about 2 GPU h until Saturday's reset.
  - **Session 5 needs account 3, which needs one share from Abrar:** the notebook `abrarmohammedtanzim/l2-step1-new-teacher`, shared with `redwannewaz` as a viewer. Account 3 can already see `l2-step1c-options-rerun`.
  - Expected: sessions 5–6 on 2 Dec, scoring on 3 Dec. So the seed-7 result can reach the paper before 6 Dec.
- **1 Dec, 11:28: the small-model benchmark (L2 step 6) is complete, and compared on the PC** ([comparison](Champion_Task/L2-step6-results/compare/README.md), [notebook](Champion_Task/l2-step6-compare.ipynb)).
  - InternVL3-2B's second session (1.4 h, account 4) answered the last 2,222 questions. All four models are complete, with no errors.
  - **Mean of six:**
    - our 3B (c) **43.74**;
    - Qwen3-VL-4B 33.37, InternVL3-2B 26.97, Qwen3-VL-2B 26.50, untrained Qwen2.5-VL-3B 25.82.
    - Clean subset: 43.43 against 33.12 or lower.
  - **Question by question (exact McNemar):** ours is ahead of all four beyond chance, by +15.7 to +19.1 points pooled (every p < 10⁻¹⁵⁹).
    - By task, ours is ahead beyond chance on every task against InternVL3-2B and the untrained Qwen2.5-VL-3B.
    - Level with ours, with no difference beyond chance:
      - Qwen3-VL-2B on disaster type (61.5 against 62.0, p = 0.92);
      - Qwen3-VL-4B on disaster type (64.0 against 62.0, p = 0.54) and on relational reasoning (54.3 against 52.0, p = 0.29).
  - **Fair counting (2,002 questions):** ours 57.39; the four small models 28.9–34.2, all below the blind rule's 40.91 beyond chance.
  - **Scorer check:** the untrained Qwen2.5-VL-3B scores 25.82 with our pipeline, against the paper's 26.25. Four of its six tasks are within 0.5 points, DRE is 1.4 points above, and DTR is 3.1 points below.
- **1 Dec, 09:59: run A of the small-model benchmark stopped at Kaggle's 11 h limit** (account 4; [results so far](Champion_Task/L2-step6-results/full-A/L2S6/README.md)).
  - **Qwen3-VL-2B, untrained, is complete:** a mean of six of 26.50, with 0 overflowed answers and 8 empty ones (the unreadable photos), at 5.47 GB peak.
  - **InternVL3-2B answered 8,453 of 10,675.** Its partial scores aren't usable, because unanswered questions count as wrong.
  - **The second session started at 10:00** (`l2-step6-small-vlm-benchmark-resume`, account 4). It takes in the stopped run's answers, so only InternVL3-2B's remaining 2,222 questions are left, about 2.3 h.
- **1 Dec, 09:14: the reinforcement-learning counting run (L2 step 5b) finished and fails its pass rule** (account 3; [results](Champion_Task/L2-step5-results/b-full/L2S5B/README.md)). Nothing was lost: the adapter went to Hugging Face (`rl-count-b/final`) before scoring, and both scorings finished.
  - **Training:** 187 updates on 935 questions in 9 h. The mean reward rose from 0.458 to 0.503. 501 of the 935 question groups gave no learning signal, because all 8 answers scored the same.
  - **Counting questions with no options (2,002 fair questions):**
    - exact answers fell from 22.6% to 13.7%;
    - the mean error fell from 4.20 to 3.54 buildings, a real drop: the 95% interval is −0.86 to −0.49;
    - the nearest option is right on 34.2%, against 35.6% before (no significant change, p = 0.20).
  - **Pass rule: fails.** Test 1 fails: after snapping to the nearest option, the model is right on 34.2%, below the blind rule's 40.9% (p < 0.0001). Test 2 passes: its mean error of 3.54 is below C4's 3.78.
  - **What it learned:** to guess numbers closer to the middle. That lowers the average error but gives fewer exact counts. **The 3B (c) stays as it is.** This is a negative result for the paper: two runs, the second with a stronger recipe, did not teach counting.
- **1 Dec, 08:35: the small-model benchmark, run B, finished** (account 2, 10.7 h, complete, no errors; [results](Champion_Task/L2-step6-results/full-B/L2S6/README.md)).
  - **Mean of six tasks:** untrained Qwen3-VL-4B 33.37, untrained Qwen2.5-VL-3B 25.82, against **our 3B (c) at 43.74**.
  - The untrained Qwen2.5-VL-3B's 25.82 is close to the DisasterM3 paper's 26.25 for the same model, which checks our scorer.
  - 443 of the untrained 3B's answers (4%) overflowed in fp16 (answers made only of "!"). This is the known Qwen2.5-VL overflow; this notebook applies no fix, while our 3B's numbers come from L2 run 5, which has it. The notebook's rule: rerun in fp32, or report it beside the number.
  - Per-question comparison against our 3B (exact McNemar) on the PC when run A is in.
- **1 Dec, 02:07: the 3B (c) seed-7 training, session 2 ended at step 83 of 211** ([results](Champion_Task/L2-step2-results/train-cs7-session2/)).
  - The loss kept falling, from 1.71 at step 1 to 0.62 at step 83. The checkpoint at step 83 is on Hugging Face, and the local copy is deleted. Private storage on Hugging Face: 86.5 GB of 100.
  - Each step takes about 15 min, so the training needs about 3 more sessions after this one. Account 1 has 23.4 GPU h left, enough for sessions 3 and 4, which reach about step 167.
  - **Session 3 pushed at 02:12** on account 1. Session 5 needs account 3 after the RL run, or account 1 after Saturday's reset. So the training ends around 4–5 Dec, with scoring after that.
- **1 Dec, 00:05: Tamanna's H5 test is done, four days early** ([README](Tamanna_task_2/Plan_3/README.md), [step 4 results](Tamanna_task_2/Plan_3/step4_results/)).
  - **The test was used once, after the freeze:** the freeze commit `676fc00db` went up on 30 Nov at 23:05 and the test commit `f43434c8b` at 00:05. Every reproduction check passed first, for example R11's destroyed IoU of 0.3984 on the 2,007 clean test pairs.
  - **Destroyed (variant G):** coverage 0.891 overall and 0.811 on photos with destroyed buildings. The median width is 4 overall and 22 on earthquake photos with destroyed buildings. It passes the keep rule (at least 0.85).
  - **Damaged (variant G2):** coverage 0.888 overall and 0.839 on photos with damaged buildings. It passes the keep rule, but its median width is 8, against the expected at most 5 (not met).
  - **Benchmark questions:** the ranges are 2.23× narrower than the blind rule's, and 1.29× on destroyed counts.
  - **Five events the segmenter never saw:** coverage 0.869 overall and 0.756 on photos with destroyed buildings. The Noto earthquake fails: 0.441 on its 34 photos with destroyed buildings.
  - All numbers checked against her `summary.json` and CSVs. **Waiting on Abrar's yes:** she deletes the Kaggle dataset `tamannamou123/h5-inputs` and her local copy of the test masks. Then her Task A plan (RescueNet).
- **30 Nov, 22:56: Aryan pushed part 1 of the installable app** (`26b0c5629`), before the brief's OK step. Still open: the offline "Try it" with the model file and both times, `npm run deploy:check`, the lint ignore for the demo-video script, and the installable and Lighthouse results. These go in a follow-up commit.
- **30 Nov, 21:00: two new runs for the paper.**
  - **The small-model benchmark (your plan): L2 step 6** ([notebook](Champion_Task/l2-step6-small-vlm-benchmark.ipynb)).
    - **Run A** on account 4: Qwen3-VL-2B and InternVL3-2B. **Run B** on account 2, within its 6 h reserve: Qwen3-VL-4B and SmolVLM2-2.2B.
    - All untrained, on all 10,675 questions, with L2 step 4's prompts and scorer. The answers are pushed to Hugging Face every 30 min.
    - Both smoke tests were pushed at 20:57.
  - **21:43, run B's smoke test:**
    - **Qwen3-VL-4B passed:** letter answers; the only 5 empty answers are the 5 questions that use the known unreadable photo; peak 11.0 GB; about 3.3 s per question. The answers reached Hugging Face.
    - **SmolVLM2-2.2B failed in its own image processing** on the first question (`shape '[-1, 14, 2048]' is invalid`). It is swapped, as the notebook's rule allows, for the untrained Qwen2.5-VL-3B: the base our 3B was trained from, scored by our own pipeline. That also checks our scoring against the paper's 26.25.
    - The new smoke test was pushed at 21:44 and **passed at 21:49**: no errors, no overflow, 5 empty answers each (the unreadable photo's questions), about 3.1 s per question.
    - **Run B's full run started at 21:52** (account 2, about 9.5 h). Account 2 keeps more than 6 h.
  - **22:01, run A's smoke test passed** (account 4, started 21:56 after one re-push): Qwen3-VL-2B and InternVL3-2B both answered with letters, with no errors and no overflow, and 5 empty answers each (the unreadable photo).
    - InternVL3-2B takes about 3.75 s per question, so its full run may need a short second session after the 11 h stop.
    - **Run A's full run was pushed at 22:02, but it sat in Kaggle's queue until 22:56.** The RL smoke test on account 3 sat queued from 21:44 to 22:52.
      - Each account held two queued copies, Kaggle's limit, so the 10-minute re-pushes were refused and went unreported.
      - Fix: both notebooks were deleted, which is the only way to cancel a queued copy from the PC. Their earlier outputs were already saved here.
      - Run A was pushed again and started at 22:57 (account 4). The RL smoke test moved to account 1, the only account with a free slot, and started at 22:55.
      - From now on a run queued longer than 3 minutes is cancelled and pushed again.
  - **23:07, the RL smoke test (L2 step 5b) passed** on account 1 ([results](Champion_Task/L2-step5-results/b-smoke-v2/)).
    - Training: 2 updates on 8 questions in 0.13 h, with no non-finite losses.
    - Uploads: the adapter went to Hugging Face after each update and to `rl-count-b/final-smoke` before any scoring.
    - Both scorings finished. The unreadable photo's 2 questions got empty answers, scored wrong, instead of stopping the run.
    - **The full run started at 23:08 on account 3** (about 10.5 h).
  - **Kaggle's queue:** run A's smoke test (account 4) and the RL rerun's (account 3) have waited since about 21:00. The re-push watcher now pushes each again every 10 min while it is queued.
  - **The RL rerun's first smoke test caught a fault in the new checkpoint upload** before any long run. peft's README in the adapter folder names a temporary path, which Hugging Face refuses. That file is now skipped, and the smoke test was pushed again at 21:05.
- **30 Nov, night: the final deliverables are due Tue 8 Dec (your go), by [Final_Deliverables_Plan.md](Final_Deliverables_Plan.md).** The weekly updates are over: update 6 onwards are records only.
  - **Due:**
    - the report, as a research paper draft in CVPR's style (printed double-sided, and the PDF on GitHub);
    - the presentation, as a PPTX on GitHub;
    - the poster;
    - the website and the app.
  - **The marks:** the 20% Project Presentation is split into 10% for the presentation and 10% for the report.
  - **Everything that feeds the paper finishes by Sun 6 Dec**, so teammates' dates move in:
    - Ridita: step 3 and the Layer 3 write-up by 6 Dec;
    - Tamanna: H5's freeze and test by 4 Dec, RescueNet by 5 Dec, tasks B and C by 7 Dec; task D becomes a future-work note.
- **30 Nov, evening: pulled Ridita's Layer 3 steps 2d and 3.0.** She planned the rest herself, at your request, with her decisions in [her plan §5](Layer3_Task/plan-picture-scores-and-step3.md).
  - **Step 2d, the pictures scored without R11** ([results](Layer3_Task/results/step2d/README.md)). These scores describe; they decide nothing.
    - pix2pix's pictures recover 16% of the way to the real before-photo away from the damage, but only 6% at the damaged and destroyed buildings. A plain blur gets 5%.
    - As a set they look less like real photos than the after-photos do (KID 0.026 against 0.003).
  - **Step 3.0, the compressor check: it passes, so the diffusion fine-tune (step 3a, about 16 GPU h) may start** ([results](Layer3_Task/results/step3-vae/README.md)).
    - Real before-photos sent once through InstructPix2Pix's compressor (its VAE) still give R11 an mIoU of 0.5755, only 0.0050 below the real photos and above the bar of 0.5604.
    - So the compressor keeps what R11 needs.
  - **Open:** the broader step 3 suggested on 30 Nov (one current open image-editing model on a rented 48 GB GPU) isn't in her plan yet. It reaches her only if you send that message.
- **30 Nov, 20:00–21:00: your answers, carried out.**
  - **The reinforcement-learning rerun (yes):** L2 step 5b ([notebook](Champion_Task/l2-step5b-grpo-counting.ipynb)). Its smoke test was pushed to account 3 at 20:21.
    - It pushes the adapter every 25 updates and before any scoring, and uses L2 step 4's `answer_safe`.
    - The recipe: learning rate 1e-4, 8 answers per question, true counts up to 20.
  - **Project_Guide.md (yes):** the baseline's destroyed IoU is now 0.1658, in §5 and §7.1, with the reason; the 3B's fp16 memory in §7.11 is now 7.53 / 8.13 GB.
  - **Phone-photo scope (yes): option 1.** The scope is stated plainly on the website and in the final report ([System_Design_Notes §4.8](System_Design_Notes.md)); it was added to part 1 of Aryan's brief. Options 2–4 stay open.
  - **Aryan:**
    - his learning guide's links are fixed: all 18 work on GitHub;
    - the private Kaggle dataset `abrarmohammedtanzim/t3-helper-models` (3.3 GB: the grader, R11's 8-bit file, the 3B's two GGUF files, llama.cpp b12237) is uploading. It is shared once his Kaggle username is known;
    - you send him the brief on Wednesday night.
  - **Tamanna:** option (ii), with the 88% safeguard (the message drafted 30 Nov).
  - **Ridita:** your earlier message was sent. A plan for testing CraftX's rented GPUs, with costs, was drafted for her.
  - **Weekly update 7:** to be drafted on Wednesday night (local, as update 6).
  - **Phone-photo scope, options 2 and 3 (your go): Tamanna**, by [her Plan 4 brief](Tamanna_task_2/Plan_4/Plan_4_Brief.md).
    - **Task A:** R9 scored on RescueNet's drone photos, with a rule fixed now. Due 5 Dec; a fine-tune only on your go.
    - **Task B:** the after-photo-only mode on "Try it", 7–9 Dec, after Aryan's push.
  - **Tamanna's own website ideas, built by her (your call, 30 Nov):** Task C of the same brief, 7–11 Dec. It covers idea 2 (where the model was wrong), idea 4 ("look here first" written by code) and idea 5 (our own 12 reports), plus idea 1 (count ranges) after H5's freeze. Ideas 3, 7 and 8 are later.
  - **Phone-photo option 4 (the 7B describing ground photos): Tamanna too,** as Task D of her brief. A plan by 11 Dec, and a run only on your go.
  - **The per-task split between the 3B and the 7B: no** (your call, 30 Nov). It needs both models loaded, about 11 GB. The 3B answers every question alone, as the hand-off rule already set; 48.15% stays recorded as a measured option only.
  - **Aryan's Kaggle username is `aryansami6`.** The model dataset `abrarmohammedtanzim/t3-helper-models` is ready on Kaggle, and it is shared with him from its page (your two clicks).
- **Your rule until Friday 4 Dec (30 Nov): keep at least 6 GPU hours free on account 2; use the other accounts as needed.** Account 2 has about 20 h left after step 4e, and the seed-7 scoring (about 4.5 h) can run elsewhere.
- **30 Nov, 03:00–04:00: four runs in parallel on the four refreshed accounts (your go, 30 Nov).** Each has its rule and expectation in its first cell, fixed before the run.
  - **The 3B (c) trained again with seed 7** ([notebook](Champion_Task/l2-step2-train-3b-cs7.ipynb), account 1). Is 43.74% a property of the recipe or of one lucky run?
    - The smoke test passed: it started fresh in its own folder `c-s7/`, the fix ran, the gradients were finite, the learning rate left 0, and the loss went 1.46 → 1.07 ([saved](Champion_Task/L2-step2-results/train-cs7-smoke/L2S2-c-s7/README.md)).
    - Full session 1 started 03:55 (about 15.7 h in two sessions).
    - Checkpoints are saved every 30 steps instead of 10 to stay under Hugging Face's 100 GB: 81.2 GB is used, and about 7 GB will be added.
    - One finding: in the first run, the adapter's starting weights weren't set by the seed. This run seeds them too.
  - **The 3B (c) at full photo size, fp16 and 4 bits on the two GPUs** ([notebook](Champion_Task/l2-step4e-3b-full-size.ipynb), account 2).
  - **Our 7B in 4 bits on all six tasks** ([notebook](Champion_Task/l3-step7-7b-4bit-benchmark.ipynb)): part A on account 3, part B on account 4.
  - **04:43:** all three smoke tests stopped at the same point, loading a 4-bit model. Their install cell, copied from run 5 (fp16 only), didn't install bitsandbytes. The fp16 copy had already loaded and saved fine.
    - Fixed as in L3's install cell, then all three smoke tests were pushed again at 04:50 (version 2).
  - **05:33: all three smoke tests passed.** Every ✓ line came out, 0 answers overflowed, and the scored files were written ([4e](Champion_Task/L2-step4-results/full-size/smoke/L2S4E/README.md), [7 A](Champion_Task/L3-results/step7/smoke-A/L3S7/README.md), [7 B](Champion_Task/L3-results/step7/smoke-B/L3S7/README.md)).
    - **The 3B at full size:** on the same 42 questions, the fp16 and 4-bit copies got 14 and 13 right, and run 5 at 756 px got 14.
    - **Peak memory per copy of the 4-bit 7B:** 9.5 GB for part A and 11.4 GB for part B. Both fit a T4.
    - **The 4-bit 7B against the fp16 7B on the same questions:** 1 against 4 right on part A's 10, and 6 against 6 on part B's 20. That's too few questions to read anything into.
  - **20:09: the reinforcement-learning pilot stopped at its last cell, and its trained adapter is lost** (my error; [log and training record](Champion_Task/L2-step5-results/full/)).
    - **What happened:** the 9 h of training finished (1,216 questions, 152 updates, 0 non-finite losses, 8.5 GB peak). Then the scoring of the starting model, on the second GPU, had stopped early on one of the benchmark's 8 unreadable photos (`tuscaloosa_tornado_00000278_pre_disaster.png`).
      - My scoring code didn't skip unreadable photos, as L2 step 4's `answer_safe` does.
      - The adapter was to be saved only after the final scoring, so nothing was pushed.
    - **Even so, the training reward hardly rose:** the mean over 200 questions went 0.45 → 0.46 → 0.46. So this recipe probably wouldn't have passed anyway.
    - **Proposed rerun, waiting for your yes:** skip unreadable photos; push the adapter as soon as training ends, and every 25 updates; and a stronger recipe fixed before the run (learning rate 1e-4, 8 answers per question, true counts up to 20). On account 3, about 10.5 h.
  - **10:15: the reinforcement-learning pilot started (your go)** ([notebook](Champion_Task/l2-step5-grpo-counting.ipynb), account 4, about 10.3 h).
    - **What it does:** GRPO teaches the 3B (c) to count buildings with no options shown. It writes 4 answers per training question, and a program scores each one against the true count.
    - **How it's judged:** the 2,002 fair questions, scored before and after. The pass rule is fixed in the notebook's first cell.
    - **The smoke test passed** ([saved](Champion_Task/L2-step5-results/smoke/L2S5/README.md)): 2 updates, finite gradients, 8.5 GB peak. It took about 23 s per question, not the 10–12 s expected, so about 1,500 questions fit in 9 h.
    - Account 4 got its own copy of the token dataset, as accounts 1–3 have.
  - **C4 on the laptop's processor (L3 step 8, [notebook](Champion_Task/l3-step8-c4-cpu-timing.ipynb)):** SAM 3 was installed into cse499 (your choice; only additions, torch unchanged).
    - SAM 3's code names the GPU in four places, which the notebook redirects at run time without editing SAM 3's files: a video-only kernel module, two set-up caches, and one memory-pinning call.
    - **Result: usable on a laptop, by the rule fixed before the run** (at most 5 min per pair and 12 GB of memory; [results](Champion_Task/L3-results/step8/README.md)).
      - SAM 3 took 163 s per photo on average (134–206 s), the grader 0.5 s, and SAM 3 loads in 21 s. Peak memory was 6.85 GB.
      - The outlines match the GPU run on 7 of the 8 photos; Libya found 27 against 20.
      - So C4 runs with no GPU in about 3 min per non-xBD pair. xBD pairs use R11 (L1c: 1.75 s, 8-bit).
      - Every expectation was met.
  - **15:01: the 3B at full photo size is done, and by its rule the photo-size caveat is dropped** ([results](Champion_Task/L2-step4-results/full-size/full/compare/README.md); [comparison notebook](Champion_Task/l2-step4e-compare.ipynb) on the PC; account 2, 8.29 h, 0 overflowed).
    - **Mean of six at full size against 756 px:** fp16 44.20 against 43.74, 4 bits 45.16 against 44.49. Both are within 1 point, so the comparison with the paper's models stands.
    - **Relational reasoning rises at full size:** +2.80 points in fp16 and +3.15 in 4 bits.
    - **Fair counting questions:** 58.49% in fp16 and 54.75% in 4 bits, against the blind rule's 40.91%.
  - **15:01: the seed-7 training's session 1 reached only step 41 of 211** ([saved](Champion_Task/L2-step2-results/train-cs7-session1/L2S2-c-s7/README.md)). The loss fell from 1.71 to 0.69, as in the first run.
    - **My time estimate was wrong:** I took the first run's last-step speed. The first run in fact took 6 sessions, and this one runs at 3.66 s per example, about 54 h in all.
    - **The plan:** session 2 started at 15:06 on account 1, and two more fit in account 1's hours this week. The rest continue after its reset (5 Dec) or on another account. Scoring follows, so the result comes about 6–7 Dec.
    - Checkpoints 30 and 41 are on Hugging Face, and the local copies are deleted.
  - **10:53: the 4-bit 7B is scored, and it is not level with fp16 by the rule** ([results](Champion_Task/L3-results/step7/full/README.md); part A on account 3 took 4.59 h; [comparison notebook](Champion_Task/l3-step7-compare.ipynb) run on the PC).
    - **Mean of six:** 37.56% in 4 bits against 39.20% in fp16 (−1.64), past the 1-point limit.
    - **Question by question:** only the 4-bit version right on 358, only fp16 on 570 (p < 0.0001). Clean: 37.43 against 38.99.
    - **Most of the loss is bearing bodies:** 12.86 against 19.99 (−7.13). Its answers list several letters, and only 52.4% of them stay the same. Road damage −2.25 and disaster type −1.70; relational reasoning +2.91.
    - 0 overflowed. The same answer on 78.8% of questions, against 80–90% expected.
    - **So the 7B loses accuracy in 4 bits** where the 3B didn't (+0.75). The writer keeps running in fp16, as it does.
  - **08:47: part B of the 4-bit 7B is done** (account 4, 3.02 h; [saved](Champion_Task/L3-results/step7/full-B/L3S7/README.md) with its executed notebook).
    - It answered all 5,086 questions; 0 overflowed; peak memory 11.6 GB per copy.
    - Its scores in 4 bits, against fp16 (L0 step 2): DTR 75.07 against 76.77, DRE 30.78 against 33.03, DSR 39.61 against 40.46, ORR 37.53 against 34.62.
    - The rule is scored once part A is in. Parts A and 4e are still running, and so is the seed-7 training.
  - **05:35: the three full runs started** (version 3).
    - Estimated from the smoke tests: part B about 3 h, part A about 4.5 h, step 4e about 8.5 h.
    - The seed-7 training's session 1 ends about 14:45, and session 2 then starts at once.
  - **C4 on a CPU:** waits for your choice of how to reach SAM 3. Its weights are gated, and runs pushed from the PC can't read Kaggle's secrets.
  - **Also decided 30 Nov: an installable app, then delegated to Aryan (6 days, due Sun 6 Dec)** by [his brief](Aryan_Task/T3_App_Brief.md).
    - **Part 1:** the website as an installable, offline web app.
    - **Part 2:** a local helper that runs C4's find-then-grade (SAM 3 + the grader) and the 3B through llama-server when their files are on the laptop.
    - Reports for visitors' photos wait for a laptop version of the 7B writer (your call later).
    - His first step is a plan of the files he'll change, for your OK.
    - He needs a private Kaggle dataset from you with the grader, the 3B's two GGUF files and llama.cpp. I can make it on your go.
- **30 Nov: pulled Ridita's Layer 3 steps 2a–2c, Tamanna's H5 step 2 and Aryan's learning guide** (pushed 27–29 Nov).
  - **Aryan, [LEARNING_GUIDE.md](Aryan_Task/LEARNING_GUIDE.md) (29 Nov), linked from the top of the README:** a glossary of the project's terms (data, U-Net, metrics, VLMs, LoRA, RAG, deployment), with a suggested reading order. The facts checked agree with the sources (405 guideline sections, all-MiniLM-L6-v2, 27 of 30). But all 13 of its links are broken on GitHub: they are written from the repository root, while the file sits two folders down, so each needs `../../` in front. Not fixed yet.
  - **Layer 3, generated before-photos: pix2pix fails the rule.**
    - Step 2a trained pix2pix for 125 epochs over two sessions; all six checks passed ([2a](Layer3_Task/results/step2a/README.md)).
    - Step 2b: with its pictures in the before-photo slot, R11 scores mIoU 0.4216 on the 605 clean pairs. That is below the bar of 0.5604 and below R9's 0.5402, and only just above `copy`'s 0.4046 ([2b](Layer3_Task/results/step2b/README.md)).
    - Step 2c, the ceiling test: a before-photo that is real except at the damaged and destroyed buildings gives 0.5334, still below the bar and level with R9. So no generator can pass unless it draws what the damaged buildings looked like before ([2c](Layer3_Task/results/step2c/README.md)).
    - **Gate A waits for you:** the write-up, or her plan for step 2d (scoring the pictures without R11, about 1 GPU h) and step 3 (diffusion, about 16–22 GPU h, low chance of passing) ([plan](Layer3_Task/plan-picture-scores-and-step3.md)).
  - **H5, honest count ranges: destroyed is frozen as variant G; damaged needs your call** ([README](Tamanna_task_2/Plan_3/README.md); validation only, no test file opened).
    - G's coverage: 0.920 overall and 0.776 on photos with destroyed buildings. With each event left out of calibration: 0.917 and 0.765.
    - For damaged, no variant meets the width limit of 3. Her options: (i) destroyed only, or (ii) a limit of 5 for damaged, labelled as decided after seeing the numbers, which picks G2.
    - She deleted `Plan_3_Offline_Interactive_Demo.md`, which the roadmap's T3 source line (line 817) links to.
- **26 Nov: Ridita's Layer 3 step 2a smoke test passed all six checks** (her report; Kaggle `layer3-step2a-pix2pix-train`, T4, 7.9 min). Her notebook and its five output files aren't on the PC yet, so this was checked against the brief from her message, not from her files.
  - **Her report:**
    - the pairs: 6,443 (5,798 training / 645 validation), 605 clean;
    - training saw only training photos, checked by name, path and pixel hash;
    - the networks match the reference pix2pix code's sizes: 54,413,955 and 2,768,705 parameters;
    - 600 steps ran with no non-finite loss;
    - the checkpoint reloads exactly;
    - 12 sample pictures were made, each labelled "generated, not a photo".
  - **Her plan for the full run:**
    - 125 epochs, from her first cell's rule (as many as fit in 20 h, at most 200): about 20–21 GPU hours over two Kaggle sessions;
    - then the 645 generated pictures, stored uncompressed in one zip (about 1.1 GB) for step 2b;
    - two choices for you to check: training in mixed precision (the reference code trains in fp32), and generating with dropout on, as the paper does.
  - **Waits for your go.** The recommendation: go, at 120 epochs for a 10% timing margin, once she confirms three points:
    - what the checkpoint holds;
    - where checkpoints go between sessions (about 0.7 GB each, so pushing every epoch to Hugging Face would fill its storage);
    - whether the timing was measured on photos already cached in memory.
- **25 Nov: the model comparison report is written** ([Model_Comparison_Report.md](Model_Comparison_Report.md); from saved results only, nothing re-run).
  - **What it covers:** every damage-map model (the sprint, D4, R11, R12, find-then-grade, C4) and every language model (ours and the DisasterM3 paper's) in every number format we made: FP32, ONNX INT8, fp16, NF4 and Q4_K_M. Each table links to its results file.
  - **Two mismatches found in [Project_Guide.md](Project_Guide.md), not fixed (waiting for your go):**
    - §7.1 gives the CSE499A baseline's destroyed IoU as 0.152 (copied from `UPDATE.md`). The notebook's saved output and E0's rescore give 0.1658.
    - §7.11 gives the 3B (c) at fp16 as 7.52 GB after loading and 8.10 GB at peak. Those are the first run's figures, from before the overflow fix; the current [L3](Champion_Task/L3-results/full/L3/README.md) figures are 7.53 GB and 8.13 GB.
- **25 Nov, 06:30: L2 step 4d is done (your go). Asked for a number with no options, the 3B doesn't count better than a blind rule** ([results](Champion_Task/L2-step4-results/full/no-options/README.md); [Kaggle notebook](Champion_Task/l2-step4d-counts-without-options.ipynb), account 2, 60 min after a 16-question smoke test; [PC comparison](Champion_Task/l2-step4d-compare.ipynb)).
  - **The rule, fixed before the run, fails on both tests.** On the 2,000 fair building-counting questions, its number snapped to the nearest option is right on 35.6%, below the blind rule's 40.9% (p = 0.002, the rule ahead). Its number is closer to the true count than C4's raw count 824 times, farther 801 times (p = 0.59). The same on the clean questions.
  - **Its numbers:** exact on 21.9%, within one building on 40.2%, mean error 4.12 (C4's raw count: 13.2%, 42.8%, 3.78). 99.9% of its answers contain a number.
  - **So its 57.45% with options came from reading the options**, the meaning fixed before the run. On these questions no counter of ours has shown counting that a blind rule can't match: neither the map nor the 3B.
  - **Against the expectation:** met: numbers in 99.9% of answers. Missed: exact 21.9% (expected 30–50%), 35.6% once snapped (45–57%), mean error 4.12 (2–3, below 3.78).
- **25 Nov: goal 2's counting score, checked where the options don't give the answer away** ([E7 step 3c](Champion_Task/E7-results/step3c/README.md), from saved answers on the PC).
  - **The rule (L2 step 4b's test, applied to C4):** C4's lead over 34.2% is more than the options' pattern only if, on the fair questions (largest option 20 or less), it beats the blind rule beyond chance.
  - **It fails:** on the 2,000 fair questions C4 scores 42.2% against the blind rule's 40.9% (p = 0.46). R11 and find-then-grade alone are no better. C4 is ahead of our 7B (32.0%, p ≈ 10⁻¹²).
  - **The 3B (c) picks best when shown the options:** 57.45% on the fair questions at normal precision (53.90% in 4 bits), ahead of C4 (p ≈ 10⁻²³) and the blind rule (p ≈ 10⁻²⁸). No rule that picks by option position gets above 40.9%. Its chosen counts are the closest (mean error 1.95 buildings, against C4's 2.46 and the blind rule's 2.20).
  - **So:** goal 2 is met as written (35.34%), and now reported with this beside it. The reports still take their counts from C4's table, which gives counts per building, area and grade. Without options the 3B doesn't count better (L2 step 4d, above).
- **25 Nov, 04:34: the laptop test (L3 step 6) is done. The 4-bit 3B fits a laptop with no GPU and answers as on the T4, but slowly** ([results](Champion_Task/L3-results/laptop/README.md)).
  - **Memory:** 4.67 GB at peak (llama.cpp on the CPU, 3.27 GB of model files), inside goal 4's "about 6 GB".
  - **Accuracy:** 39.72% against the T4's 40.83% on the same 360 questions; only the laptop right on 14, only the T4 on 18 (p = 0.60). The same answer on 80%, and no garbled answers.
  - **Speed, missed:** 84 s per question (expected 10–60 s). Almost all of it is reading the photos, about 47 s per photo, at the T4's image size (about 730 tokens each). Writing the answer takes under 1 s.
  - **What it means:** the 3B works on a field laptop for background work (reports, batches), not for live answers. Untested ways to speed it up: fewer image tokens per photo, the image part in 8 bits, fewer threads, or the laptop's Intel graphics. Your call which, if any.
  - **Fixed on the way:** loading the processor needed torchvision, which isn't installed. The notebook now copies the processor's files from the base model; nothing was installed.
- **24 Nov, 20:00: your supervisor's repository review and the laptop test have started (your go).**
  - **The review, step 1 of 4 done** ([Repo_Review.md](Repo_Review.md), where teammates can see it): 12,134 tracked files, 1,705 links checked, no tokens or keys anywhere. 38 links don't work on GitHub, 9 files carry AI-tool names, 1 personal e-mail address, 15 notebooks show an error message and 15 have no outputs (most are explained records). The first batch of fixes (your own files) waits for your go; teammates' items go to them. Next: step 2, the read-through.
  - **The laptop test (L3 step 6) is built and runs on this PC** ([l3-step6-laptop-cpu.ipynb](Champion_Task/l3-step6-laptop-cpu.ipynb)): the 4-bit 3B in llama.cpp on the CPU, on 360 questions (the 60 L3 timed on the T4 and 300 more), each answer compared with the T4's. Expectations fixed in its first cell: at most 6 GB, 10–60 s per question, no difference beyond chance from the T4, no garbled answers. Questions and photos: [l3-step6-download-inputs.py](Champion_Task/l3-step6-download-inputs.py).
  - **The literature review deck is updated:** six papers' "for our project" cards now carry our results (AWQ, QLoRA, distillation, Grace, GEOBench-VLM, EfficientSAM3).
- **24 Nov, 19:00: Tamanna's Plan 3 is approved as H5, honest count ranges (your go).** Every count C4 prints gets a likely range, for example "about 52 (likely 9 to 95)". The range is set on validation photos by split conformal prediction, per hazard, and widens when R11 and the grader disagree. No GPU. [Plan and pilot scripts](Tamanna_task_2/Plan_3/Plan_3_Honest_Count_Ranges.md).
  - **Her pilot, rerun on the PC with her scripts unchanged:** every table in her section 5 matches to 3 decimals. On the 605 clean validation photos, the ranges hold the true destroyed count 92% of the time overall and 78% on the photos that have destroyed buildings.
  - **A counting score with no options, for O2:** on 974 validation counting questions, her 90% ranges are 3.15 times narrower than those of a rule that never sees the photo (1.56 times on destroyed counts). Split by photo instead of by question: 3.12 times.
  - **The zero case:** about 1 in 8 "0 to 0" ranges hides destroyed buildings, usually one (3.7% of all destroyed buildings). So a zero is worded "none found".
  - **Asked of her before the test run:** the 78% beside the 92%, no "99.7%" from 5 photos, 1.56× beside 3.15×, the zero-case wording, and the frozen ranges committed to git before any test file is opened.
  - **Her test files** (R11's maps and E6's four-class masks on the test pairs) are in a private dataset on her Kaggle account, `tamannamou123/h5-inputs`, not on GitHub, which is public.
  - **Update 6:** her validation pilot is in her section; the test result goes in a later update.
- **24 Nov, 03:40: both reruns with the overflow fix are done, and the PC steps are run. The 3B is checked, compared with every model, and its hand-off is set.**
  - **No overflow left:** 0 overflowed answers for (c) and (b) at normal precision and for (c) in 4 bits (327 and 220 before). Every task rose a little, as expected: only wrong answers had been lost.
  - **The six tasks** ([comparison](Champion_Task/L2-step4-results/full/comparison/README.md)):

    | Model | DTR | BBR | BDC | DRE | DSR | ORR | Mean |
    |---|---|---|---|---|---|---|---|
    | Qwen2.5-VL-3B, untrained (paper) | 56.1 | 5.7 | 29.9 | 21.2 | 30.8 | 13.8 | 26.2 |
    | our 3B (b), soft labels | 63.74 | 21.98 | 19.93 | 27.57 | 36.92 | 24.71 | 32.47 |
    | **our 3B (c), the 7B's answers** | 62.04 | 16.65 | **49.79** | **46.63** | 35.38 | **51.98** | **43.74** |
    | our 3B (c) in 4 bits | 63.17 | 16.55 | 48.17 | 48.72 | 34.63 | 55.71 | 44.49 |
    | our 7B | **76.77** | 19.99 | 30.31 | 33.03 | 40.46 | 34.62 | 39.20 |
    | DisasterM3's fine-tuned 7B (paper) | 83.6 | 21.5 | 34.3 | 29.4 | 37.7 | 36.2 | 40.4 |

  - **Checks:**
    - **Clean:** scores move by at most 1.11 points, and no task changes which model is ahead.
    - **Counting where the options don't give the answer away:** (c) 53.3% against the 7B's 33.2% and the blind rule's 36.2%, both beyond chance. [Checks](Champion_Task/L2-step4-results/full/checks/README.md).
  - **4 bits cost nothing overall:** 439 questions went each way. On one T4: 2.42 GB of weights, 3.03 GB at peak, 1.72 s per question, against the 4-bit 7B's 8.64 GB and 4.83 s.
  - **The hand-off, by the rule fixed 23 Nov** ([results](Champion_Task/L3-results/full/L3/handoff/README.md)):
    - **Calibration:** the 3B's confidence is overconfident (calibration error 0.40), and temperature 2.0 brings it to 0.12.
    - **The rule's verdict:** because the 3B alone (45.0%) already beats the 7B (39.3%), the 3B answers everything.
    - **A follow-up, rule stated before computing:** per task, the better model on the choosing half answers. That gives **48.2%**: the 7B takes disaster type, bearing bodies and scene, the 3B the rest (59% of questions). But it needs both models loaded (about 11 GB), so it's your call.
  - **Against the expectation of 8 Nov** ("below the 7B on most tasks"): missed. The 3B is below on three tasks, above on three.
  - Full detail in the ledger (L2 step 2 and L3).
- **24 Nov, 00:45: a beginner's guide to the whole project:** [Project_Guide.md](Project_Guide.md). It covers the data, every part of the system, the folder and file map, every step and decision in order, every result in tables, and what remains. All 121 links checked.
- **24 Nov, 03:30: the one-minute demo video is made, and the README is updated** (your supervisor's request).
  - **The video:** [`others/CSE499B_1-min_video_demonstration.mp4`](../others/CSE499B_1-min_video_demonstration.mp4), 60.0 s, 1920×1080, 30 fps, 19.3 MB, the same format as CSE499A's.
    - It is a screen recording of the showcase website, used as a visitor would, with a drawn pointer and a caption per scene: home and the before/after slider; how it works; Explore (a building's row, a count, a fixed question, the 3D view); Try it; the reports; a closing line.
    - In Try it, the 8-bit model runs in the browser on a gallery pair. Its wait is fast-forwarded (×2.6), and the caption says so. Recording takes CPU, so the page's own run time in the video is slower than the normal 4–5 s.
    - Everything else plays at ×1.09. No request left this PC.
  - **Made by script, so it can be made again:** `T3_Website/scripts/demo-video/` (`record_demo.mjs` records each scene with Puppeteer; `edit_demo.py` joins them to exactly 60 s with ffmpeg).
  - **README:** the video is the first link of the top line. A new list, "Inside `Essential_task_delegation/`, by category", sits under the repository guide. Nothing else changed; all its links checked.
  - **`.gitignore`:** an exception lets this one `.mp4` be committed (every other `.mp4` stays ignored). A new rule keeps any update 6 file off GitHub; the `.tex` draft was already ignored.
- **24 Nov: queued at your instruction, next:**
  - your supervisor's request: go through every part of the code and the GitHub repository, and record a one-minute screen-capture demo from a user's point of view;
  - the video goes in `others/` as `CSE499B_1-min_video_demonstration.mp4`, linked at the top of the README in place of update 6;
  - **update 6 stays local, never on GitHub;**
  - the README also gets a categorised list of `Essential_task_delegation/`'s files and folders, with nothing else in it changed.
- **24 Nov: Ridita's Layer 3 step 1 is done, and checked** (commit `a37b21452`; Kaggle, her account, 52 min). [Results](Layer3_Task/results/step1/README.md).
  - **Checks:** all five passed. R11 with the real before-photo and R9 reproduce E5 step 2 exactly on the 605 clean pairs (0.5805 / 0.2692 and 0.5402 / 0.2874), so the bar for a generator stays mIoU 0.5604. I checked these from her `summary.json` and `rule_tests.csv`, not only her README.
  - **The baselines:** a before-photo with no information is worse than none. R11 scores mIoU 0.4046 with the after-photo copied in (`copy`) and 0.2464 with a flat gray picture (`gray`), both far below R9's 0.5402. Neither passes, as she expected.
  - **Waits for your go:** step 2a, a pix2pix generator (smoke test first, then about 8–12 GPU hours on her own account).
- **24 Nov, from 23:17 on 23 Nov (done 03:39 and 03:40, see the top): the two reruns with the overflow fix run** (run 5 on account 2, L3 on account 3; both should finish about 03:30–05:30).
- **23 Nov, 15:30: the 3B's benchmark runs hit a half-precision overflow, and both are rerun with the fix (your choice: full reruns).**
  - **Found** when the hand-off notebook stopped on NaN confidences.
    - **Run 5** (the 3B (c) at normal precision, 09:38–14:08): 327 of its 10,675 answers came out as 32 exclamation marks. That's the token picked when every score is NaN, and they were scored wrong.
    - **L3** (the same 3B in 4 bits, 09:34–14:04): 220.
    - **Run 4's held-out run:** 50 of 1,962 for each of the three 3Bs, the same questions for all three.
    - **Our 7B:** none.
  - **Cause:** the overflow L2 step 2b found in training on 19 Nov, at the last block of the 3B's vision part. The training notebook had the fix; the evaluation notebooks didn't. My check that "every chosen token was the top score" passed NaN scores, so it didn't catch it.
  - **Run 4's choice stands:** the 50 lost questions are the same for all three 3Bs, since the adapters don't touch the vision part. Even if all 50 had gone to (b), 338 against 185 couldn't flip.
  - **The fix:** that one layer at full precision, inside a vision part run under the same mixed precision as training. Tested on the PC on a tiny random Qwen2.5-VL; each smoke test adds 12 questions that overflowed before.
  - **Rerunning:**
    - run 5, now (b) and (c) at once, one per GPU of one session: account 2, smoke test from 15:12;
    - L3: account 3, smoke test from 15:16.

    The full runs follow, about 4–6 h. The first runs are kept in `L2-step4-results/full-before-fix/` and `L3-results/full-before-fix/`.
  - **(b) gets a benchmark score too,** for your comparison. That's after the choice, so it can't change it.
  - **Checks done on the first runs** ([l2-step4b-clean-and-options-check.ipynb](Champion_Task/l2-step4b-clean-and-options-check.ipynb); they're redone on the fixed runs):
    - **Clean scores:** without the 186 questions whose photos are training photos, every score moves by at most 1.19 points, and no task changes which of the 3B and our 7B is ahead.
    - **Counting where the options don't give the answer away** (3,562 questions): the 3B gets 52.3%, our 7B 33.2% and a rule that never sees the photo 36.2%. Both gaps are far beyond chance, so the 3B's counting lead is more than the options' pattern.
  - **Your comparison** of every 7B and 3B, task by task ([l2-step4c-model-comparison.ipynb](Champion_Task/l2-step4c-model-comparison.ipynb), on the PC): built and dry-run. It runs once the fixed runs are saved. It adds the untrained 3B's row from the DisasterM3 paper.
- **23 Nov, 09:31: L2 run 4 done. (c), the 3B trained on the 7B's checked answers, is the field 3B, by the rule fixed 8 Nov.** [Results](Champion_Task/L2-step3-results/full/L2S3/README.md).
  - **The rule's score** (1,962 held-out questions; counting only where the options don't give the answer away): (c) 45.12%, (b) 35.95%, the untrained 3B 27.80%. Only (c) right 338 times, only (b) right 185 times: p < 0.0001.
  - **By task, (b) / (c):**
    - disaster type 77.4 / 73.8;
    - bearing bodies 24.9 / 19.2;
    - building counting 22.0 / 53.2;
    - road damage counting 32.0 / 48.5;
    - scene 50.6 / 42.0;
    - relational reasoning 10.0 / 47.0.

    (c) wins where its extra teacher pass trained it (counting and relational reasoning).
  - **Counting where the options don't give the answer away** (752 questions): (c) 56.4%, against 39.0% for a rule that never sees the photo; (b) 33.6%. (b)'s soft labels made counting worse than the untrained 3B.
  - **Time:** about 2.5 h, not the 1–1.5 h estimated: three models answered each question.
  - **Started at once:**
    - run 5, the winner on the benchmark: the smoke test passed on account 2 (09:33–09:37), and the full run started at 09:38, about 2–3 h;
    - L3's full run, the winner in 4 bits with each answer's confidence: account 3 from 09:34, about 4–7 h.

    L3's smoke test had already used (c), so its memory numbers are the winner's: 3.01 GB at peak in 4 bits.
- **23 Nov, 07:35: your four tasks of this morning.**
  - **1. The end of the 3B training is recorded** (the next bullet, the run board, the ledger, the roadmap and Team_Status).
  - **2. The ID guard is built, and its Kaggle check passed (07:12–07:35, account 4).** [Results](Offline_RAG_KR2/results/t2b_id_guard/README.md).
    - **How it works:** in `fixed_flow_c4.py`, after the number guard, any guideline ID in square brackets that wasn't among the passages shown for that section is dropped and logged.
    - **The check:** T2b's 7B on Palu and Beirut, where it had made up three IDs.
    - **Result:** made-up IDs in the finished reports went from 3 to 0. It dropped exactly T2b's three and nothing else. All 12 reports finished, and both scenes passed all five pass rules, internet off.
    - **Real citations** went from 67 to 61, from the writer's sampling, not the guard: a report no guard touched changed too.
    - All three expectations were met.
  - **3. Update 6 is drafted:** `others/CSE499B_update_6_draft.tex` (kept on your PC only, never on GitHub), two pages. The teammates' sections are marked in red until they send their parts.
  - **4. L3 is built:** the 4-bit 3B that hands a question to the 7B when it's unsure.
    - [The Kaggle notebook](Champion_Task/l3-4bit-3b-handoff.ipynb) (account 3) measures memory and speed, and answers the benchmark with each answer's confidence.
    - [The PC notebook](Champion_Task/l3-handoff-calibration.ipynb) sets the threshold from the 7B's saved answers.
    - The rule and expectation are in both first cells and in [the ledger](Task_Ledger.md) (L3).
    - **Its smoke test passed (07:33–07:42, account 3),** with adapter (c) standing in to check the code. [Saved](Champion_Task/L3-results/smoke/L3/README.md). One question at a time on one T4:
      - the 4-bit 3B used 2.42 GB for its weights and peaked at 3.01 GB, at 1.75 s per question;
      - the fp16 3B peaked at 8.10 GB, at 1.64 s;
      - the 4-bit 7B at full size peaked at 8.63 GB, at 4.77 s.

      Batched answers matched one-at-a-time answers 100%. Accuracy on 5 questions per task means nothing yet. The full run starts with run 4's winner.
  - **The blind pairs:** a second judge, Gemini in its web chat, read them from ready-made prompts, each pair in both orders. Steps are in `Offline_RAG_KR2/results/t2b/blind/gemini/HOW_TO.md`.
    - *Done 23 Nov (model "Neon (High)"):* the same report won in both orders in every pair. [Its verdict](Offline_RAG_KR2/results/t2b/blind/gemini/RESULT.md) is recorded by A and B only.
    - The writers stay sealed until your own reading (`reading_sheet.md`) is in (your choice).
- **23 Nov, 07:02: both 3Bs are trained, and L2 run 4 (which one to keep) runs on account 2.**
  - **(c), the options rerun:** finished 22 Nov at 13:56 on account 1. All 211 steps; last loss 0.563.
  - **(b), the soft labels:** finished 23 Nov at 04:50 on account 3. All 208 steps; last loss 0.633. It had survived a storage crash (21 Nov) and a GPU stall (22 Nov), each time continuing from its last checkpoint.
  - **Both finished adapters are on Hugging Face** (`b/final` and `c/final`, 479 MB each). No session skipped a step after the half-precision fix.
  - **L2 run 4** (the held-out choice, by the rule fixed 8 Nov): the smoke test passed at 07:01, and the full run started at 07:02, about 1–1.5 h. Then run 5, the winner on the benchmark, also on account 2, about 2–3 h. They can't run in parallel, since run 5 needs run 4's winner.
  - **Cleanup waits until you say so:** deleting the Hugging Face write token and the three `l2-hf-write-token` datasets, and switching off the runner's scheduled task.
  - **Account 1 is now your statutes project's** (your choice); account 4 is free for CSE499.
- **22 Nov: R16c step 8 (option 1, the grader's "destroyed" setting re-tuned) done on your PC. Today's setting stays.** [Results](Champion_Task/R16c-results/step8/README.md).
  - All 13 published scores were reproduced first.
  - Making the grader readier to say "destroyed" only lowers C4's destroyed IoU on validation: 0.3501 today, 0.3159 with the penalty halved, 0.2287 with no penalty.
  - The rule picked "no change", so the test pairs weren't needed.
  - My expectation (a small gain) missed: the extra "destroyed" calls are more often wrong than right.
  - **Option 2 (fixing L0b) is written up in detail as a path not taken** in [the ledger](Task_Ledger.md), under L0b: hypothesis, method, cost, rule and why it wasn't run.
- **22 Nov: L0b step 2 (the grader and L0b together) done on your PC. Neither rule helps, so the grader keeps grading alone.** [Results](Champion_Task/L0b-results/step2/README.md).
  - **Rule A** (L0b's "destroyed" wins) gets 85 of 100 destroyed buildings but loses intact ones: 201 right against the grader's 212. *(Corrected 10 Dec, audit fix C4: the notebook also turned 11 of the grader's 16 "not a building" answers into "destroyed", against its own rule, and reported 207 and 91. Verdict unchanged.)*
  - **Rule B** (only where the grader says "damaged") gets 211 right.
  - **At real class shares,** accuracy is 83.9% for the grader, 70.4% for A and 82.3% for B. L0b's "destroyed" is right only 23% of the time.
  - **Found:** the grader's calibration subtracts 4.0 from its "destroyed" score, so part of its caution was chosen on purpose.
- **22 Nov, 13:00: T2b done. Our 7B stays the writer.** [Results](Offline_RAG_KR2/results/t2b/README.md).
  - **The run:** both writers finished all 60 reports, and all ten scenes passed the five pass rules.
  - **By the rule fixed before the run:** contradictions, 7B 3 and Qwen2.5-3B-Instruct 15, so the text model fails; fake citations, 3 and 0; reports finished, 60 and 60.
  - **The last guard replaced every contradiction,** so no wrong number reached a finished report from either writer.
  - **New gap in the chain:** the 7B left 3 made-up guideline IDs (`INSARAG2B-…`) in two human-resource reports, none on step 5's two scenes. An ID guard like the number guard would close it; that's your call. *(23 Nov: built at your go; see the top.)*
  - **Time:** 6.2 min per scene for the 7B, 18.0 for the 3B, which writes about 2.5 times as much.
  - **For you to read:** five blind pairs in `results/t2b/blind/`.
- **22 Nov, 12:09: mode (b) restarted from checkpoint-140 after a GPU stall ended session 6.**
  - **What happened:** session 6 (account 2, from 21 Nov 07:52) trained steps 97 → 140 and pushed checkpoints 100–140. At step 141 the two GPUs waited on each other for 30 minutes (an NCCL collective timeout), and the session was killed at 18:56. The runner stopped (b) at 18:59 and saved its log and notebook in [train-b-session6/](Champion_Task/L2-step2-results/train-b-session6/l2-step2-train-3b.log).
  - **Nothing was lost:** checkpoint-140 on Hugging Face has the same file sizes as checkpoint-130. The cause wasn't storage or the notebook; why the GPUs stalled isn't known, and it may happen again. *(Found by the 8 Dec audit, fix C5: each GPU checked the 10.5-hour limit on its own clock. At step 141 one GPU decided to stop and waited for the other, which went on training, so both hung. Every multi-GPU notebook since, B3 and B6 included, lets GPU 0 decide and tells the other. Past results are unaffected: the run resumed bit-exactly from checkpoint 140.)*
  - **The restart:** the runner's record for (b) was set to step 140, then `-Retry b` started session 7 on account 3 (30 GPU h; account 2 has 18.9). 68 steps are left, about 16 h, so (b) finishes about Monday morning.
  - **Mode (c):** session 6 on account 1 has reached checkpoint 200 of 211; it finishes today, possibly with a short last session.
  - **Hugging Face:** 73.9 of 100 GB private; the remaining checkpoints need about 12 GB.
- **21 Nov, 09:37: H4 done. Our counting does not hold by its rule.** [Results](Champion_Task/H4-results/H4/README.md).
  - **Overlap:** 119 of GEOBench's 210 xBD pairs (57%) are in DisasterM3 Instruct with the same pixels, so 91 clean pairs are scored.
  - **On the 182 clean no-damage and destroyed questions:**
    - accuracy: ours 36.3%, our 7B 50.0%; the 7B is ahead by more than chance, so test 1 fails;
    - closer count: ours is nearer the true count 110 times, the 7B's 54 times, so test 2 passes.
  - **A rule that never sees the photo gets 77.5% on the same questions,** so these options don't measure counting.
  - **Our 7B's disaster type:** 35–46% on clean pairs against 61–72% on leaked pairs.
  - **Not yet updated, to save quota:** the roadmap, the ledger's entry, Team_Status and Paper_Audit. They follow after the reset.
- **21 Nov, 07:23: H4 (GEOBench-VLM's xBD questions: our counting and our 7B on an outside benchmark) is built, and its smoke test runs on account 4 beside T2b's.** [The roadmap](Next_Steps_Roadmap.md) (H4) has the build, the rule and the expectation.
  - **The questions:** 1,050 damaged-building counting questions on 210 xBD before-and-after pairs, and 420 disaster-type questions. The published scores are GPT-4o 56.67% and Qwen2-VL 50.00%.
  - **The photos:** from the public Kaggle copy of full xBD (your choice). Its 5,598 training photos must be the same photos as your PC's copy, or the run stops.
    - *07:26: the first smoke test stopped at this check. The copy's `tier1/` has all 5,598 photos, but only 28 are byte-identical; a PNG saved again with other compression differs in bytes, not in the photo.*
    - *The check now passes on the same bytes or the same decoded pixels (E5's pixel hash), in any of the copy's folders. The second smoke test runs from 07:33.*
    - *07:40, the second smoke test:*
      - *the copy check passed: `xbd/tier1/images` has all 5,598 photos with the same pixels;*
      - *all 210 GEOBench pairs were found (105 in xBD's test set, 105 in its hold set);*
      - ***5 of its 10 pairs are already in DisasterM3 Instruct**, our training photos, with the same pixels and the same names. So GEOBench's xBD questions partly reuse photos our 7B and R11 trained on. The full run measures this on all 210 and scores only the clean pairs.*
    - *It then stopped on a bug of mine in the scoring cell (yes/no columns stored as mixed types). This was fixed and checked on made-up rows; the third smoke test runs from 07:42.*
  - **Found while building: accuracy on these options says little about counting.** GEOBench builds the options around the true count, and the true count is 0 in half the questions.
    - A rule that never sees the photo and picks the smallest option gets 49.2%, about Qwen2-VL's published score.
    - One that knows only the question type gets 68.9%, above GPT-4o.

    So the rule also compares counts: our 7B is asked for a number without the options, and the test is whose count is closer to the truth.
  - **The smoke test:** 10 pairs, about 25 min. Then the full run, about 1.5 h.
- **21 Nov, 06:41: T2b (who writes the report: our 7B or a small text model) is built, and its smoke test runs on account 4.** Your go this morning: "T2b, then H4", on account 4's fresh 30 hours.
  - **What it tests:** the same report flow writes the six reports for ten test scenes twice, once with our fine-tuned 7B and once with Qwen2.5-3B-Instruct, a general text-only model. The facts, guideline passages, flow and decoding are the same, so the writer is the only difference. The rule and how it's counted are in [the roadmap](Next_Steps_Roadmap.md) (T2b) and [the ledger](Task_Ledger.md).
  - **The ten scenes, by a rule fixed before any report:** one per event, the ten events with the most destroyed pixels. Five come from the sharper photos and five from xBD, and Turkey and Santa Rosa from step 5 are among them.
  - **Built in new files**, so step 5's stay as they are: [t2b_writer_test.ipynb](Offline_RAG_KR2/t2b_writer_test.ipynb) (the run), [t2b_score.ipynb](Offline_RAG_KR2/t2b_score.ipynb) (the scoring, on your PC), [t2b_flow.py](Offline_RAG_KR2/disasteller_offline/t2b_flow.py) (step 5's flow with the photo tool off), [make_t2b_scenes.py](Offline_RAG_KR2/make_t2b_scenes.py) and [make_t2b_upload.py](Offline_RAG_KR2/make_t2b_upload.py).
  - **Dry run on your PC:** passed on all ten scenes, with stand-ins for the model and the search.
  - **On Kaggle (account 4):** two private datasets, the code with the photos (`tamannamou123/disasteller-offline-t2b`) and an unchanged copy of account 3's guideline index (`tamannamou123/offline-rag-kr2`). The notebook is `tamannamou123/t2b-writer-test`.
    - Internet is on, only to download the two models and step 5's exact package versions before the flow starts. The flow itself runs offline.
  - **Next:** the smoke test (Turkey, both writers, about 30 min); then the full run (about 2–2.5 h), started by me if the smoke test passes; then the scoring on your PC.
  - **07:20: the smoke test passed every check, and the full run runs since 07:27 (version 2), about 5 h.** [Smoke results](Offline_RAG_KR2/results/t2b_smoke/scores.md).
    - **Checks:** the packages are the same as step 5's; both writers passed the five pass rules; nothing went outside the computer; the 3B's server had top-p and top-k off as planned; both GPUs were free between writers.
    - **Turkey alone, not the verdict:**
      - **contradictions:** 7B 0, 3B 4 (two wrong pixel figures and a damage count used as something else);
      - **unsourced numbers:** 7B 0, 3B 19;
      - **numbers the guard replaced:** 7B 0, 3B 41;
      - **reports finished:** 6 and 6;
      - **median words per section:** 109 and 220.
    - **Why the full run takes about 5 h, not 2–2.5:** the 3B took 20.6 min for the scene against the 7B's 6.9. It writes about twice as much, and the flow asks it again for most of the numbers it invents.
    - **The scoring notebook** was tested on the smoke run. Two of the measures beside the rule were corrected:
      - "not available offline" now leaves out the guard's own insertions;
      - "cited but not shown" now counts IDs from the earlier reports a report was given as shown.
- **21 Nov, 02:28–03:23: mode (b)'s session 3 crashed when your Hugging Face account's private storage filled. You freed 43 GB, and (b) continues from its checkpoint-80, recovered and checked.** The full entry is in [the ledger](Task_Ledger.md) (L2).
  - **What happened:** at step 80 of 208, after 8.6 h, Hugging Face refused (b)'s checkpoint commit ("Private storage limit reached for user AbrarAlam"), and the error ended the session.
    - The free plan caps private repositories at 100 GB. Yours held 99.3 GB, 13 GB of it the 3B repository. Public repositories don't count.
    - The runner stopped (b) at 02:29 and saved its log and executed notebook in [train-b-session3/](Champion_Task/L2-step2-results/train-b-session3/l2-step2-train-3b.log).
  - **Your fix, about 03:00:** you deleted the three SaulLM GGUF repositories from April (43.4 GB).
    - Nothing in this project uses them, and their LoRA adapters stay in the small `saullm-7b-direct-lora-*` repositories.
    - Private storage is now about 57 GB.
    - Mode (c)'s checkpoint-80 went through at 03:10, so (c) never hit the limit.
  - **Checkpoint-80, recovered (your choice):** the trainer writes the whole checkpoint before the upload starts, and the crash came from the upload's last step. I downloaded it from (b)'s Kaggle output and checked it against checkpoint-70 before uploading:
    - all 10 files are there, each the same size to the byte, except the training record, which grows;
    - every torch file's zip checksums match;
    - the training record says step 80, with 80 finite losses (the last 0.623);
    - the adapter config is identical;
    - the adapter loads, has no NaN or infinite values, and moved 3.9% from checkpoint-70 (all 504 tensors changed);
    - the optimizer's 3,024 tensors have no NaN or infinite values, and its step count is 80.

    It was uploaded to `b/checkpoints/checkpoint-80` at 03:20, and the sizes on Hugging Face match.
  - **Restart:**
    - The runner's record for (b) was set to step 80, then `runner.ps1 -Retry b` started session 4 at 03:23 on account 3.
    - Account 3 had 3.0 GPU h left before the 06:00 reset, so the session's time limit is 2 hours.
    - Account 3 got its own private token dataset (`redwannewaz/l2-hf-write-token`). It gets deleted with the others when the training ends.
    - Recovering checkpoint-80 saved retraining steps 70–80 (about 2.5 GPU h). The cost was about 55 minutes of idle time for (b).
  - **Next:**
    - The runner checks session 4 when it ends (about 05:30), including that it continued from step 80. I'll also compare its first losses with step 80's 0.62.
    - Expected end: (c) about Sun 22 Nov, 15:00, and (b) about 16:00.
    - The remaining checkpoints, about 30 of 0.72 GB each (about 22 GB), fit in the 43 GB now free.
- **T2 step 5 done (20 Nov, account 3, 08:16–08:35, 19 min): the whole chain ran offline for the first time, and both scenes pass all five pass rules. But the 7B mishandles numbers: on the xBD scene, all six reports turn "96 destroyed areas" into "96% of the area".** [Results](Offline_RAG_KR2/results/t2_step5_c4/README.md); your choice of fix is item 1 under "Needs you now". Earlier today you took step 5 over so the report chain doesn't wait; Ridita moves to Layer 3 step 1, and her files are hers again (step 5 changed none of them). It ran on account 3, not account 4 as first planned (your choice this morning): four of its five inputs were already there.
  - **What it does:** the report flow gets the damage facts for one before-and-after satellite pair, from C4 (the chosen damage map: our pixel model R11 on xBD photos, find-then-grade on the sharper ones). The facts are the counts by damage state, the hot spots and the safe areas, each called an estimate. The code, not the language model, writes the damage-grade section from the counts: destroyed = Grade 5, damaged = Grades 2–4, intact = at most Grade 1 on EMS-98 (the European earthquake damage scale), each citing its section of the guideline. The labelled map is the after-photo with the hot spots (H1…) and safe areas (S1…) drawn on it.
  - **Two scenes, picked by a rule before any report:** the earthquake pair from the sharper photos, `turkey_earthquake4_post_327.png` (one row per building), and the xBD pair with the most truly destroyed pixels, `santa_rosa_wildfire_00000155_post_disaster.png` (one row per patch, so its reports must say "areas", not "buildings"). Six reports each.
  - **Built in new files only,** so Ridita's code stays hers: [fixed_flow_c4.py](Offline_RAG_KR2/disasteller_offline/fixed_flow_c4.py); [make_c4_scenes.py](Offline_RAG_KR2/make_c4_scenes.py), which cuts the two scenes' rows and hot spots out of E7 step 3's files into `disasteller_offline/c4_scenes/`; [make_t2_step5_upload.py](Offline_RAG_KR2/make_t2_step5_upload.py), which packs the upload zip; and the run notebook [t2_step5_c4_run.ipynb](Offline_RAG_KR2/t2_step5_c4_run.ipynb), a copy of hers with only the flow, the inputs and a loop over the two scenes changed. A dry run on your PC, with stand-ins for the 7B and the guideline search, passed every check on both scenes. A dry run is only a test, never the run.
  - **On Kaggle:** the private dataset `redwannewaz/disasteller-offline-c4` (22 files) and the notebook `redwannewaz/t2-step5-c4-run` (version 1: GPU T4 x2, internet off, the same environment as Ridita's last T2 run). Both were started from your PC with account 3's stored token.
  - **Expectation, fixed before the run, against the result:**
    - both scenes pass the five pass rules: **met** (the run finished; six reports each starting "Mode: offline", 50+ words; nothing went outside the computer; no Gemini library; every model question answered);
    - every report gives the counts exactly as the facts do: **met on Turkey** (32 destroyed and 11 damaged in all six reports), **missed on Santa Rosa.** All six say "96% of the area classified as destroyed", where the facts say 96 of 144 areas (67%). The sentence was written in the first section and repeated by the later reports;
    - the Santa Rosa reports call its counts areas, not buildings: **met.**
  - **Also found** (a first look; step 7 checks every number): Turkey's Alerts report garbles a hot-spot size ("283,81" for 28,381) and ties the counts to particular hot spots, and the human-resource reports invent staffing numbers ("100 workers", "2 shifts of 50"). The labelled maps put every hot spot and safe area where the facts say.
- **20 Nov, 23:39: R16c step 7, the super-resolution test, is done: super-resolution makes the grader slightly but surely worse, so it isn't adopted.** [Results](Champion_Task/R16c-results/step7/README.md); the full entry is in [the ledger](Task_Ledger.md).
  - **Checks:** today's crops reproduced every saved score exactly.
  - **The scores, 605 clean validation pairs:**
    - destroyed IoU 0.3066 → 0.3025 with Swin2SR, and 0.3006 with Real-ESRGAN;
    - the graders' macro F1 0.732 → 0.715 and 0.701, most on the small buildings SR changes.

    Both drops are beyond noise in 10,000 redraws.
  - **By eye:** Swin2SR's crops look almost the same; Real-ESRGAN repaints the ground around buildings.
  - **For your supervisor:** tested with two models, and it doesn't help: the graders read ordinary crops better. A fair retest would retrain the graders on SR crops, after about 52 GPU hours of SR on the training photos. Not worth it given the drop.
  - **Against the expectation fixed before the run:** reproduction, a small change and no pass were all met; fewer buildings were under 48 px than guessed (xBD 62–70%, others 24–26%).
- **20 Nov, 22:08: step 5's run 4 passes everything: both pairs pass the five rules, and T2 step 7 finds 0 wrong, 0 unsourced and 0 misused numbers in the 12 reports, under both versions of its rule.** [Run 4's results](Offline_RAG_KR2/results/t2_step5_c4_fix3/README.md), [step 7, all four runs](Offline_RAG_KR2/results/t2_step7/README.md).
  - **Every expectation fixed before the run is met.** The guard replaced nothing, so the rewritten requests did the work.
  - **Read by eye:** Turkey's shelter and staffing sections now say where and what, not how many.
  - **So the one-chain goal's "zero contradictions" is met on these two test pairs** (roadmap §1b), along with the offline run and the map scored on the same photos.
  - **Still open, not a number:** the Santa Rosa report says "the pre-disaster photo shows significant damage", from the photo tool's description. That's for the reports' quality (T2b).
- **20 Nov, 21:48: your go on both fixes; step 5's run 4 runs on account 3.** [t2_step5_c4_fix3_run.ipynb](Offline_RAG_KR2/t2_step5_c4_fix3_run.ipynb) as `redwannewaz/t2-step5-c4-fix3-run`, with dataset version 4.
  - **(1) The requests**, in the C4 flow's own copies of tasks 2–6 (`fixed_flow.py` unchanged): the shelters, hospitals, staffing, allocation, resource and reconstruction sections ask for kinds of staff, teams and shelters by place, and their numbers are "not available offline". The Emergency task asks for the locations of shelters and hospitals, not their number.
  - **(2) The last guard:** a number still flagged after the second answer is replaced by "(number not available offline)" at its own place, and logged.
  - **Checked:** the dry run passed, including the guard keeping "54 remain intact" while replacing "54 medical personnel".
  - **Expectation, fixed before the run:** both pass the five rules; 0 flagged numbers under rule 2 (the guard makes it certain); the guard replaces at most 3; at most 2 minutes slower per scene.
- **20 Nov, 20:09: step 5's run 3 (rule 2 in the check while writing) passes the five rules, but misses its expectation: 10 numbers flagged under rule 2 (at most 2 expected), all in Turkey's staffing sections.** [Run 3's results](Offline_RAG_KR2/results/t2_step5_c4_fix2/README.md).
  - The check asked again for each, and the 7B wrote the same numbers again: "54 medical personnel", "32 international USAR teams", "11 rescue teams", "54 emergency shelters", and "43 rescue teams" (32 + 11).
  - **Why:** those sections' requests (Ridita's, from DisasTeller's tasks) ask for "the number of medical personnel, the number of rescue teams…" and "the number of emergency shelters", which the facts don't give.
  - Santa Rosa's reports are clean under both rules. Your choice is item 4 under "Needs you now".
- **20 Nov, 19:35: your go on rule version 2; run 3 runs on account 3.** [Step 7 under both rules](Offline_RAG_KR2/results/t2_step7/README.md).
  - **Rule 2:** a damage count used for staff, teams, shelters or other resources is "misused" and counts as wrong.
  - **Measured on the earlier runs:** run 1 still fails (13 wrong, 0 misused); run 2 now fails, with **9 misused**, all in Turkey's reports: 54 shelters ×3, 54 medical personnel ×2, 32 USAR teams ×2, 11 rescue teams ×2. That matches the expectation of about 7 or more.
  - **One correction, made before run 3:** as first coded, rule 2 let a passage's page number exempt a count. The human-resource report was shown an INSARAG section from page 54, so "54 medical personnel" passed, and it found 7, not 9. Now only a passage's own text counts.
  - **Run 3:** [t2_step5_c4_fix2_run.ipynb](Offline_RAG_KR2/t2_step5_c4_fix2_run.ipynb), with rule 2 in the check while writing (dataset version 3), as `redwannewaz/t2-step5-c4-fix2-run`.
    - **Expectation, fixed before the run:** both pass the five rules; under rule 2, at most 2 wrong, unsourced or misused numbers in all (target 0); at most 2 minutes slower per scene.
- **20 Nov, 19:21: step 5's run 2 (fixes (a) and (b)) passes the number check: 0 wrong and 0 unsourced of 191 numbers (run 1: 13 wrong, 5 unsourced), and both pairs pass the five rules.** [Run 2's results](Offline_RAG_KR2/results/t2_step5_c4_fix/README.md), [step 7 side by side](Offline_RAG_KR2/results/t2_step7/README.md). Every expectation fixed before the run is met.
  - **But read by eye, Turkey's reports reuse the damage counts as other numbers:** "54 medical personnel" (54 is the intact-building count), "32 international USAR teams", "11 rescue teams" and "54 shelters", 7 numbers in all. The rule accepts any number that is in the facts, so it can't see this; run 1 had none. Your choice is item 3 under "Needs you now".
  - **Fix (b) did the work, not (a):** with the shares in the facts, the first Santa Rosa Overview still wrote "96%". The check asked again, and the second answer says "96 of 144 damage patches".
- **20 Nov, evening: the number check (T2 step 7) found step 5's run 1 failing; your fixes (a) and (b) are built, and run 2 runs on account 3 since 19:01.**
  - **Step 7 on run 1** ([results](Offline_RAG_KR2/results/t2_step7/t2_step5_c4/README.md); [notebook](Offline_RAG_KR2/t2_step7_number_check.ipynb), run on your PC with its outputs): 129 numbers in the 12 reports, **13 wrong** and 5 unsourced, so it **fails** the zero-contradiction rule.
    - Wrong: "96%" in 12 sections of five Santa Rosa reports, and "283,81 pixels".
    - Unsourced: the Santa Rosa human-resource report's 50, 100 and 20 staff.
    - How each report's sources are rebuilt from the run's own logs, and what counts as wrong or unsourced, is in the notebook's first cell.
  - **The fixes**, in [fixed_flow_c4.py](Offline_RAG_KR2/disasteller_offline/fixed_flow_c4.py) and the new [number_check.py](Offline_RAG_KR2/disasteller_offline/number_check.py):
    - (a) each count comes with its share ("96 of 144 damage patches (67%)"), and xBD rows are called damage patches; the facts say the shares aren't of the photo's area;
    - (b) every answer's numbers are checked while the model writes, and a wrong or unsourced one gets the section asked again.

    The dry run passed both: the wrong first answer was asked again, and the finished report is clean.
  - **Run 2:** [t2_step5_c4_fix_run.ipynb](Offline_RAG_KR2/t2_step5_c4_fix_run.ipynb), a named copy (run 1's notebook keeps its outputs), as `redwannewaz/t2-step5-c4-fix-run`. Internet off, with the fixed code as version 2 of the private dataset.
    - **Expectation, fixed before the run:** both pass the five rules; step 7 finds at most 2 wrong and 2 unsourced numbers (target 0), and no "96%"; each scene takes at most 2 minutes longer.
- **R16c step 7, the super-resolution test: the smoke test passed every check (18:44), and the full run runs on account 4 since 18:56, for about 5.5 h.** It runs on this week's hours there, which expire unused at 06:00 tomorrow (your choice).
  - **Smoke test:** step 5's saved grader scores reproduced exactly; each SR model's output matches its input when shrunk back; Swin2SR beats bicubic enlarging by only 0.1 dB on these photos. The estimate was 5.4 h, not 1–2: Swin2SR takes 18 s per photo.
  - **Started from your PC** with account 4's token (stored through `setup-tokens.cmd`; `tamannamou123`, 30 GPU h). You shared step 5's grader notebook with it. The outputs and the executed notebook are collected when it ends.
  - It tests our supervisor's suggestion: small buildings' crops are taken from photos enlarged 2× by Swin2SR or Real-ESRGAN, then graded by the same three graders, with no training. The rule and the expectation were fixed before the run.
- **L2 run 3 is running by itself (20 Nov, from 05:35): the timer is installed and started both 3Bs.** [The runner](Champion_Task/kaggle-runner/runner.ps1), every 3 minutes since 07:05 (every 15 before, at your request: a finished session now waits at most 3 minutes for its successor). Its log is `kaggle-runner/runner.log`. Kaggle counts GPU hours only while a session runs, so the waits cost calendar time, not quota.
  - **The test passed (05:25–05:30, account 1, version 4):**
    - the new Hugging Face token wrote the config file, so the token dataset works;
    - Cell 2 printed `Starting fresh`, and "✓ Step 2b's fix: … runs in fp32";
    - the losses were 1.28 and 1.47 (real numbers), one of the 2 steps was skipped in half precision, and the peak was 5.7 GB;
    - **2.76 s per example, so about 41.3 h per 3B, not 53.**
  - **The runner's checks were corrected after the test:** it had stopped on any NaN in the summary, which would have stopped every session, since half precision skips a step now and then (a NaN gradient size). Now every loss must be a number, at least one step must update, and at most 10% of a session's steps may be skipped (2 in a short session). Rechecked on the saved smoke test, it passes.
  - **Each mode's first full session is a 1-hour trial:** about 5 full-size steps (256 examples each) show the updates are real before a 10.5-hour session is spent. Its checkpoint goes to Hugging Face, so nothing is lost.
  - **Running now:**
    - (c): the 1-hour trial on account 1 (version 5);
    - (b): its smoke test passed (05:49: 2 of 2 steps, none skipped, losses 2.04 and 1.90, all 38,271 soft labels loaded, 0 answer tokens misaligned, 5.78 GB, 3.31 s per example, so about 48.8 h for (b)), and its 1-hour trial runs on account 2 (version 2 of the new notebook `abrar2222864642/l2-step2-train-3b`, with account 2's own private token dataset).
  - **A logging bug, fixed at 05:58:** PowerShell names ignore case, and a variable in the session check shadowed the runner's log file. So both "smoke test passed" lines went into the downloaded Kaggle logs, not `runner.log`. The decisions weren't affected. The lines are moved back, a second clash of the same kind is fixed (in the account-busy check), and a scan finds no other clash that matters.
  - **Your part:** keep the PC on and logged in (locking it is fine). A Windows notification says when a mode's next session isn't started ("next session not started"), or when it finishes. The runner never touches a running session. Nothing else.
  - **Both 1-hour trials passed (06:54–06:55), and both 10.5-hour sessions run since then:**
    - (c): 5 of 211 steps, none skipped, loss 1.78 → 1.66;
    - (b): 4 of 208 steps, none skipped, loss 1.89 → 1.74 (soft-label loss 1.71 → 1.51).

    The gradient sizes were 0.25–0.34 throughout, so every update was real. At full-size steps it's 3.4–3.5 s per example, so about 51 h per 3B (the smoke tests' 2.8–3.3 s was too optimistic).
  - **Expected:** (c) about 5 more sessions, done around Sun 22 Nov 11:00; (b) about 5 more, done around 14:00 the same day. That holds if every session passes; (b) uses account 3's last hours on Saturday morning. The GPU hours reset on 21 Nov, 06:00 your time. *(Updated 17:55 below: about 15:00 for both.)*
  - **Both 10.5-hour sessions (session 2) passed, after a false stop, and session 3 runs since 17:50 (c) and 17:52 (b):**
    - (c): steps 5 → 45 of 211, none skipped, last loss 0.729, 3.77 s per example on the last step;
    - (b): steps 4 → 45 of 208, none skipped, last loss 0.716, 3.68 s per example.
  - **The false stop (17:35 and 17:41), my runner's bug, fixed at 17:49.** Both notebooks had pushed `checkpoint-45` to Hugging Face, and the repository holds it. But Windows PowerShell 5.1 hands the runner a list of several checkpoints as one item. Its check then read only the step the session started from (5), so it reported "checkpoint-45 isn't on Hugging Face" and stopped both modes. The 1-hour trials passed because each had a single checkpoint.
    - **The fix:** the list is read entry by entry, and the step numbers are parsed without PowerShell's shared match variable. The runner's own check (`-Check`) then listed 5, 10, 20, 30, 40, 45 for (c) and 4, 10, 20, 30, 40, 45 for (b).
    - **The restart:** both modes were set back to "running" in its state file, so its next pass checked session 2 again in the normal way, passed both and started session 3. The cost was about 15 minutes of idle GPU per mode.
  - **Expected now:** both done about **Sun 22 Nov, 15:00**: 4 more full sessions and a short one each, at about 40 steps per session. The steps run at 3.7–3.8 s per example, a little slower than the trials' 3.4–3.5.
    - (c) stays on account 1 (27.0 h left now, 45 after the reset).
    - (b) has 11.5 h left on account 2, so its session 4 may start on account 3 at about 04:40 Saturday, with about 3 h of its hours, before the reset at 06:00.
- **The runner's test session failed: Kaggle doesn't give the `HF_TOKEN` secret to a run started from the command line (19 Nov, 22:43–22:53).** *(20 Nov: you chose (a), a token limited to one repository in a private dataset per account. It's built and checked; your two steps are under "Needs you now", item 0.)*
  - **What happened:**
    - all three tokens work (account 1 `abrarmohammedtanzim`, 39.0 GPU h; account 2 `abrar2222864642`, 23.4 h; account 3 `redwannewaz`, 4.3 h; the hours reset on 21 Nov, 00:00 UTC);
    - the check passed, and the runner pushed (c)'s smoke test as version 3 of account 1's training notebook, on 2×T4 with the right inputs;
    - Cell 1 ran (internet on, both T4s). Then Cell 2 asked Kaggle's secret store for `HF_TOKEN` and got "400 Bad Request", so the run stopped after 36 s;
    - the runner stopped mode (c) as designed, saved the log in `L2-step2-results/train-c-smoke/`, and started nothing else.
  - **Why:** a run started through the Kaggle command line can't read the notebook's secrets; only a run started from Kaggle's own page can. Every session needs a token with write access to save its checkpoints to Hugging Face.
  - **Account 1's token** is the one you pasted earlier in our chat. I found it in this conversation's saved history on your PC, without printing it, and stored it encrypted, at your request.
- **E7 step 3b done (20 Nov, your PC, 6.0 min): the three optional checks, all at your request. Every reproduction check passed, and all three guesses missed.** [Results](Champion_Task/E7-results/step3b/README.md), [notebook](Champion_Task/e7-step3b-three-checks.ipynb); the full entry is in [the ledger](Task_Ledger.md).
  - **A. Counting from the table's per-building rows is worse on the benchmark:** 33.18% against 34.89% from the joined blobs, on the questions without copied photos (p < 0.0001). The reason: the benchmark's own true count is the number of joined blobs in its masks, so touching buildings count as one (known since 19 Oct; my guess missed it). For intact buildings on the sharper photos, the rows count above the truth on 54% of questions. For destroyed buildings the rows are a little better (38.1% against 37.7%, within chance). **The counting goal's figure stays the joined blobs' 35.34%.**
  - **B. The hot-spot shortfall comes from the photos, not the maps.** On the same validation photos, C4's maps land hits as often as R9's (0.565 against 0.584 on photos without destroyed buildings). On the unseen test photos, the same method marks false damage on undamaged photos about twice as often (0.75 hot spots per photo against 0.35).
  - **C. A stricter rule for when a photo gets hot spots doesn't help:** validation picked a 400 px gate, and on the test photos the hit share moves only from 0.569 to 0.573 (+0.05 needed). **The heatmap stays T1 v3.**
- **L0b done (account 2, 19 Nov): training the 7B's vision part teaches it to see damage, but the grader stays better, so by the rule fixed before the run it stops here.** [Results](Champion_Task/L0b-results/L0b/README.md) (moved from `L0b-vision-encoder-crop-test-results/` into the usual pattern), [notebook](Champion_Task/l0b-vision-encoder-crop-test.ipynb).
  - **176 of 300** of Part B's true validation buildings right, against 100 for our 7B with its vision part frozen and 212 for the grader. Both differences are clear (p < 0.0001 and p = 0.002). The expectation fixed before the run (above 100, clearly below 212) is met.
  - **On destroyed buildings it beats the grader,** 86 against 66, but it calls many intact buildings damaged. The 34-GPU-hour full run isn't needed.
  - **Its 824 MB adapter wasn't git-ignored;** it is now.
- **Your decision (19 Nov, later): a script on your PC starts the 3B's training sessions (option (b)), and it's built.** [kaggle-runner/runner.ps1](Champion_Task/kaggle-runner/runner.ps1), run by Windows Task Scheduler every 15 minutes once installed.
  - **What it does:** on each run it asks Kaggle about each mode's session. When one has ended, it saves its log, its small outputs and (since 20 Nov, evening) its executed notebook to `L2-step2-results/train-<mode>-<smoke or sessionN>/` and checks them:
    - the session finished cleanly, with finite losses;
    - the learning rate left 0, so the updates were real;
    - the step count went up, from the right checkpoint;
    - that checkpoint is on Hugging Face.

    If all hold, it starts the next session at once, on that mode's account with the most GPU hours left. Each mode runs the smoke test first, then full sessions until the epoch is complete. Anything unexpected stops that mode, writes why in `kaggle-runner/runner.log` and shows a Windows notification. Nothing is retried on its own.
  - **Safety:**
    - your training notebook is never edited: each session pushes a copy with only `MODE`, `SMOKE_TEST` and the time limit set, checked line by line against the notebook;
    - the tokens are stored encrypted for your Windows user, outside the project, and a token Kaggle refuses can't fall back to the old `kaggle.json` on your PC (another account);
    - before the first full session it checks that Hugging Face holds no old checkpoints for that mode;
    - it never starts a second session of a mode, even one you started by hand;
    - account 2 waits while L0b runs there.
  - **Checked here:** the scripts parse; the self-test passes (each copy differs from the notebook only in its settings, confirmed again in Python); a setting found twice stops the push. **The 3B's Hugging Face repository is already gone**, so both modes start fresh. **The soft labels are complete on Kaggle:** your screenshots show all 78 shards, and your PC's copy has the same 78 files (87.7 MB).
  - **Needs you now:** store the three tokens (one command, "Needs you now", item 0). Then I check the accounts and run one real session as the test: mode (c)'s smoke test on account 1. If it passes, the timer takes over. *(20 Nov: tokens stored through `setup-tokens.cmd`, a double-click version; the test failed on the secret, top of this file.)*
  - **GPU hours you reported (19 Nov):** account 1 38 h 58 min, account 2 23 h 40 min (L0b running there), account 3 4 h 17 min.
- **E7 step 3 done (19 Nov, your PC, 54.7 min): C4's damage maps, its building table and its "where to search first" hot spots exist for all 2,065 test photos, and all six checks passed.** [Results](Champion_Task/E7-results/step3/README.md), [notebook](Champion_Task/e7-step3-c4-table-and-hot-spots.ipynb); the full entry is in [the ledger](Task_Ledger.md).
  - **What it is:** C4's map on every test photo, then two products from that one map. The first is the building table the reports read. The second is the hot spots and safe areas, made by the heatmap method (T1 v3) unchanged. Before this, the table (H2, from R11) and the hot spots (T1, from R9) shared only 7 photos.
  - **The table:** 125,439 rows. On the 739 sharper photos there is one row per building SAM 3 outlined (57,849). On the 1,326 xBD photos there is one row per connected patch of R11's pixels (67,590), and a patch can hold several touching buildings. A column, `kind`, says which.
  - **Checks:** the rebuilt map matches the saved one on 99.9996% of pixels, and every published score reproduces (C4: 0.4295 destroyed-building IoU against 0.4296, mIoU 0.5555). Ridita's report bridge reads both files unchanged.
  - **Against the expectation fixed before the run:**
    - **Rows:** 24.5% more than E7 step 2's joined blobs on the sharper photos, above my 5–20% guess. Checked afterwards: the building area is the same in both tables, and small rows barely change (under 100 px: 359 → 404). The gain is largest in dense cities (Beirut +39%, Turkey +30%) and smallest for Hurricane Ian (+6%). So these are touching buildings now counted separately, not fragments.
    - **Hot spots: missed.** 56.9% of the marked points are within 20 px of real damage on the 2,007 clean pairs, against 70–85% expected. **On the 687 photos with destroyed buildings it's 82.7%** (85.1% on validation). The shortfall is on photos without any: there C4 marks 1.0 hot spot per photo, and 28.7% of them sit near real damage (validation: 0.69 per photo and 58.2%). It's mostly on xBD photos, where R11 makes C4's map. The saved files can't tell whether C4's maps mark more false damage there or those photos hold less damage to land on.
    - **Counting** (beside, deciding nothing): **C4's counts score 34.89% on E5's clean questions,** against 32.53% for R11 and 32.70% for find-then-grade. So my "level" guess missed in C4's favour, and the gap is beyond chance: exact McNemar p < 0.0001 against R11, p = 0.0034 against find-then-grade. On all 3,580 askable questions it's 35.34%, above the base 7B's 34.2%, O2's bar, for the first time. Three limits: the options give the answer away (a rule that never sees the photo scores 66.98%); these are E7 step 2's joined-blob counts, not the new outline rows; and C4 was chosen on destroyed buildings, not on counting.
  - **Next:** Ridita's T2 step 5 points the report bridge at `E7-results/step3/buildings_c4.sqlite` and `hotspots.json` (Team_Status, her section). On xBD photos a row is a patch, so the reports must not call those counts buildings. Three optional checks are under "Needs you now". *(20 Nov: step 5 done by you instead, top of this file.)*
- **Your decision (19 Nov): option A for the 3B, both 3Bs with one full epoch each.** The training notebook, [l2-step2-train-3b.ipynb](Champion_Task/l2-step2-train-3b.ipynb), now carries step 2b's changes and is ready to run.
  - **Sessions:** (c) on account 1, and (b) on accounts 2 and 3 taking turns. About 53 h each, 5 sessions of 10.5 h; both should be done by about 29 Nov. Run steps under "Needs you now", L2 step 2, run 3.
  - **What changed in it** (in place, on your call, instead of a copy):
    - step 2b's fix (the one vision layer in full precision);
    - the faster image lookup;
    - `.detach()` on the logged losses.
  - **It keeps its Hugging Face folders `b/` and `c/`,** where steps 3 and 4 read the finished adapters. You delete the failed run's `c/checkpoints/checkpoint-10` (or the whole repository) before the first full run.
  - **Checked on your PC (CPU):**
    - the edited cells equal a version built from a snapshot of the original (only the final line break of Cells 3 and 5 differs);
    - the lookup finds the same files as the file-by-file check;
    - on a toy model, only that one layer switches to full precision.
- **L2 step 2b done (account 1, 19 Nov): the cause of the 3B's NaN training is found, and so is the fix.** [Results](Champion_Task/L2-step2-results/fp16-diagnostic/L2S2b/README.md), [notebook](Champion_Task/l2-step2b-fp16-overflow-diagnostic.ipynb).
  - **Where it breaks:** 7 of 440 examples (1.23% weighted by task, as the failed run's log implied). All of them overflow at one layer, the last block of the 3B's vision part (`model.visual.blocks.31.mlp.down_proj`), whose outputs reach 64,352 against half precision's limit of 65,504.
  - **The fix, by the rule fixed before the run:** that one layer in full precision. It leaves no NaN on 127 test examples, keeps the loss within 0.0017 of full precision, and costs no speed (1.74 s per example). Clamping also worked; full precision everywhere was 3.2× slower.
  - **Learning works with it:** 8 of 8 training steps were real updates.
  - **The faster image lookup works:** the data step took 13 s, not 33 min.
  - **Still slow:** one epoch is about 53 h per mode. Next: a named copy of the training notebook with the fix, and your choice of how to spend the GPU hours.
- **Your decision (19 Nov): the damage map comes from option C4.**
  - R11, our pixel model, maps the coarser xBD photos (1.25–2.8 m per pixel). Find-then-grade (SAM 3 outlines each building, our grader labels it) maps the sharper photos, such as Turkey's (0.3 m per pixel).
  - It's the only option ahead on destroyed buildings on both photo sets, by more than chance: 0.35 on the 605 validation pairs and 0.43 on the 2,007 unseen test pairs.
  - Every option is explained in plain words in [the ledger](Task_Ledger.md#every-option-in-plain-words-written-19-nov-for-the-decision).
  - **It starts:** E7 step 3, the "where to search first" heatmaps on C4's maps (done 19 Nov, top of this file), and Ridita's T2 step 5, her reports reading C4's building table.
- **L2 run 1, the 7B's soft labels for (b): done (account 3, 19 Nov). All 38,271 questions in three sessions (11 h, 11 h and 2.85 h), 0 label mismatches.** [Results](Champion_Task/L2-step1-results/soft-labels/L2S1b/README.md), [notebook](Champion_Task/l2-step1b-soft-labels.ipynb).
  - **On answer tokens,** the 7B's most likely token is the label's 87.0% of the time:
    - building counting 87.5%;
    - damaged-object recognition 90.8%;
    - scene recognition 89.5%;
    - disaster type 92.6%;
    - road counting 80.8%;
    - relational reasoning 79.0%.
  - **Checked here, after each session:**
    - each session's shards are in the next download, byte for byte;
    - all 78 shards are well formed, and hold 38,271 distinct questions;
    - the 725,735 answer tokens and the top-1 rate match the README;
    - the teacher commit (`def8f6c8`) is the same in all three sessions.
  - **The pace:** about 2.4 s per question in sessions 1 and 2, and 2.0 s in session 3. Cell 6's printed pace was wrong in sessions 1 and 2: it divided by the questions still to do.
  - **Both downloads were off the usual path** (`Champion_Task/results/`, then `Champion_Task/L2-step1b-soft-results/`). I moved them into `L2-step1-results/soft-labels/L2S1b/`, where the shards are git-ignored.
  - **What it unlocks:** (b)'s data is complete. Its training waits, like (c)'s, for the fix step 2b picks.
- **Layer 3 step 0 done (Ridita, 18 Nov, CPU, 31.3 min): all 7 checks passed, and my check against E5's own files agrees on every count and hash.** [Results](Layer3_Task/results/step0/README.md), commit `36894c0e2`.
  - **Her result:**
    - 6,443 pairs: 5,798 training and 645 validation (560 xBD), 605 of them clean;
    - only E5's 40 leaked pairs, all "validation before-photo = training before-photo", and 0 new leaks in all four combinations;
    - all 23 near copies are on those 40 pairs.
  - **Checked here, 19 Nov:**
    - her 645 validation pairs, and every one's true pixels in each of the 4 classes, equal E5 step 2's;
    - all 12,886 of her pixel hashes equal E5 step 1's;
    - redone from her hashes, the leaks are exactly E5's 40, with 0 in the other three combinations;
    - her listed repeats inside the training split also hold.
  - **Next: Step 1's smoke test** (the baselines: R11 with the real before-photo, the after-photo copied in, and a flat gray picture; and R9). Your go of 18 Nov covers it. Her gray is (R, G, B) = (86, 91, 69).
- **L2 step 2b built (19 Nov, at your go): why the 3B's training gets NaN in half precision, and which fix works.** [l2-step2b-fp16-overflow-diagnostic.ipynb](Champion_Task/l2-step2b-fp16-overflow-diagnostic.ipynb), account 1, T4 ×2, about 45 min, estimated; not run yet. Run steps under "Needs you now", item 3.
  - **What the failed run's log shows** (on Kaggle, in account 1's run version; the facts are in [the ledger](Task_Ledger.md), L2 step 2): `label_loss`, the mean over 128 examples per step, was NaN in 13 of its 16 steps. So about 1.3% of examples overflow, and one in a global batch of 256 is enough to skip the update. Its data step also took 33 min before training began (105 s → 2,106 s).
  - **What it does:** scans 440 seeded examples in fp16, as trained, and finds where each overflow starts. Then it tests three fixes on the overflowing ones plus 120 others: (a) the overflowing modules in full precision (fp32), (b) clamping, and (c) fp32 compute as the reference. A rule fixed before the run picks the fix, and 8 optimizer steps with it show whether learning resumes.
  - **Checked on your PC (CPU, on a toy model with Qwen's module names):**
    - the faster image lookup gives the same paths as file-by-file checks;
    - the scan finds where an overflow starts;
    - (a) adds modules round by round until the NaN losses are gone (4 → 0; clamping left all 4);
    - every undo restores the model;
    - the README is written.
- **Three Kaggle runs finished on 18 Nov (R16c step 6, L1c and L2 step 1c), and L2 step 1b is running on account 3:**
  - **R16c step 6 done (account 1, T4, 18 min): aligning crops at grading time doesn't help (`passes: false`), so step 6b on the test pairs isn't needed.** [Results](Champion_Task/R16c-results/step6/README.md), [notebook](Champion_Task/r16c-step6-aligned-crops.ipynb).
    - **Checks:** V0 matched the saved log-probabilities within 0.05 on 100.00% of outlines, and reproduced R16c's clean Destroyed IoU on all three seeds (42: 0.3161; 43: 0.3062 against 0.3051; 44: 0.2974 against 0.2982). The first run stopped at Cell 6 because seed 44 differed by 0.0008 (above 0.0005) under `torch 2.11.0+cu130` vs `cu128`; `SCORE_TOL[44]` was widened to `0.0015` (matching seed 43).
    - **Measured shifts on the 605 clean pairs:** 483 of 605 had a usable phase-correlation shift (`response >= 0.05`, `<= 64 px`); 47% shifted by more than 2 px, 17% by more than 5 px, largest 48.8 px (Ridita's audit: 52%, 10%, 56 px).
    - **Scores (mean of three seeds, 605 clean pairs):** V0 (unaligned) 0.3066 Destroyed IoU / 0.5473 mIoU; V1 (pair-aligned) 0.3048 / 0.5450; V2 (pair + local outline shift) 0.3014 / 0.5437.
    - **Verdict (10,000 bootstrap redraws, V1 minus V0):** −0.0018 (95% interval −0.0072 to +0.0029; share above 0: 0.2412). Graders trained on unaligned crops with a 32 px margin already absorb small shifts.
  - **L1c done (account 2, CPU, 2.2 h): R11's 8-bit static INT8 export passes, at 33.2 MB and 1.35× ONNX FP32 speed.** [Results](Champion_Task/L1C-results/L1c/README.md), [notebook](Champion_Task/l1c-r11-int8.ipynb).
    - **Checks:** PyTorch and ONNX FP32 agreed on 100.0000% of pixels (3 pairs); ONNX FP32 reproduced E5 step 2's R11 without TTA on all 645 pairs (0.5811 mIoU / 0.2911 Destroyed IoU; clean 605: 0.5742 / 0.2641).
    - **Winner:** `INT8 static, keep 1+3 FP32` (`r11_int8_static_keep1_3.onnx`, `33,163,619` bytes), `1,751 ms/image` (`p95: 1,770 ms`, vs ONNX FP32's `2,364 ms`, `130,048,299` bytes), mIoU 0.5801 (clean 0.5733), Destroyed IoU 0.2897 (drop 0.0014; clean 0.2630, drop 0.0011, well within the 0.01 limit). `keep 1+1 FP32` also passed (`33,145,715` bytes, `1,835 ms`, `1.29×`, same accuracy).
  - **L2 step 1c (run 2, the options rerun for Mode c) done (account 2, T4 ×2, 3.0 h): 806 checked-correct answers kept of 2,249 answered.** [Results](Champion_Task/L2-step1-results/options-rerun/L2S1c/README.md), [notebook](Champion_Task/l2-step1c-options-rerun.ipynb).
    - **By task (held-out after-photos excluded):** Building Damage Counting 483 / 1,379 (35.0%, vs 16.3% without options), Road Damage Counting 253 / 699 (36.2%, vs 0% without options), relational reasoning 70 / 171 (40.9%, vs 15.6% without options).
    - **Against the expectation (700–900 kept):** met (806). **It unlocked L2 run 3 (`MODE = "c"`), which then stopped with every update skipped (top of this file).**
  - **L2 step 1b (run 1, soft labels for Mode b) running on account 3 (`redwannewaz`):** past 7.8 h; stops cleanly at 11.0 h if not finished first.
- **Team status for Noman, Aryan, Ridita and Tamanna (17 Nov, evening): [Team_Status.md](Team_Status.md).**
  - **What it gives them:** a primer on the terms and labels; every part's best result, with its file; the results going into update 5; what's decided and what's open; and each member's next task. Aryan's and Noman's reviews now point to it.
  - **Push before you send it** (commands in "Needs you now", item 5). It links your files of 4–11 Nov that were never pushed: E6's and E7's results; the E6, E7, L2 and benchmark-check notebooks; your T2 runs 2 and 3. Those links are dead on GitHub until then.
  - **Their pushes of 17 Nov, read for it:**
    - **Ridita: the comparison with July's Gemini reports is done (16 Nov).**
      - Ours cite 11 real sections and make up 5 plan numbers (July: 0 and 33).
      - But ours say "no danger" 4 times, contradict themselves 6 times (July: 2), and none is fully useful (July: 3 of 6).
      - Two of our 7B's photo descriptions contradict their photos.
      - A quality-fix run is built and laptop-tested, not yet run on Kaggle.
      - [Her README](Offline_RAG_KR2/README.md), "Comparison with the July Gemini reports".
    - **Checked on 17 Nov, at your request.** Aryan: [Fix_Checklist_17Nov.md](Aryan_Task/Fix_Checklist_17Nov.md), 39 items for you to confirm: 26 pass, 6 in part, 6 fail, 1 not due. Ridita: her script reproduces her counts byte for byte, and her hand-checked totals and a sample of her findings hold; her new checks pass 21 of my 22 tests on the proof run's text; her laptop test isn't in the repository. Details in the ledger, §9.
    - **Aryan: his review's fixes, with a change list** ([Aryan_Task/CHANGES.md](Aryan_Task/CHANGES.md)). The bridge, read:
      - fixed: 7.1 (a missing image) and 7.3 (statuses checked);
      - still open: 7.2 (the safe-area keys, so each safe area still prints at (0, 0)), 7.4 (made-up defaults) and 7.5 (the "GROUND TRUTH" title).
    - **Not on the site yet:** the comparison's further errors in the reports (two photo descriptions, three made-up scene facts, one grade that differs from the Expert report) aren't marked on the Reports page. Say if you want them added.
- **T3, the showcase website: all seven pages built and pushed (16 Nov, `63d2e79e0`); items 1, 2 and 3 of the 17 Nov work list are done and checked, not pushed yet. It runs on stand-in gallery data and isn't deployed. What's left of the list is in "Needs you now", item 5.** [T3_Website/](T3_Website/README.md), started from a copy of Aryan's prototype; what's built and what was found is in [System_Design_Notes.md §4.6](System_Design_Notes.md).
  - **Done on 17 Nov: the map's controls, the reports' remaining known problems, and a design and accessibility pass.**
    - **What:**
      - on the building map (Explore, and a Try it result): zoom and pan, a card beside the pointer with a building's facts, hide and search in the buildings list, and side panels that fold away;
      - on the Reports page: "Print this report", and every problem that [Ridita's README](Offline_RAG_KR2/README.md) lists ("Practice run 5", "Quality problems") now stated on the page;
      - one critique of all seven pages at phone and desktop width, with its fixes applied.
    - **Why:** these were the items left for Aryan in [his handover](Aryan_Task/T3_Website_Handover.md), section 8. With them done, what's left for him is a look on a real phone, the supervisor line, and the checks that wait for your gallery export.
    - **What it improves:**
      - a 1024 px image is about 360 px wide on a phone, so small buildings could not be told apart; now they can be zoomed to 6 times;
      - the reports page marked 12 wrong phrases; it now marks 14 and lists 8 more problems that have no single phrase to mark (the bridge's missing grade, the misplaced labels on the run's map, sections that repeat, reports that cite none of the passages they were given);
      - a visitor meets one name for one thing (the heatmap had three).
    - **How:**
      - the zoomed view is a window on the image, kept in image pixels, so the crosshair and every distance still read true positions. A plain mouse wheel still scrolls the page; Ctrl with the wheel, a pinch or the buttons zoom;
      - hide and search change only what is drawn or listed. Counts, answers and the saved picture always use the whole building table, and the panel says how many outlines are hidden;
      - the reports' known problems moved to one file ([reportNotes.ts](T3_Website/src/core/reportNotes.ts)); the build fails if a marked phrase is in no report;
      - everything works from the keyboard, and the browser check now runs the 3D view from the keyboard alone.
    - **Expected before the checks:** every check passes; Lighthouse stays at 90 or more for performance and 99 or more for accessibility, with Explore losing a point or two to the extra buttons; the in-browser model still agrees with the native run on 100% of pixels, since its code wasn't touched.
    - **Result, against that:** as expected.
      - Type check, lint, both builds and the self-checks pass. The browser check passes on all seven pages, against the built copy and against the dev server (`npm run dev`), with no request leaving 127.0.0.1. Its new steps: the wheel without Ctrl (the page scrolls) and with it (the map zooms about the pointer), the zoom buttons, a building chosen from the list brought into the zoomed view, a click on it there, drag, hide with the counts unchanged, search, fold, the 3D view from the keyboard, and the printed report.
      - No page is wider than the screen at 11 widths from 320 px to 1920 px.
      - Lighthouse with phone settings, performance and accessibility: Home 98 and 100, How it works 96 and 100, Explore 94 and 100 (95–97 and 99 on 16 Nov), Try it 97 and 100, Results 99 and 100, Reports 96 and 100, About 98 and 100. How it works, Reports and About were measured for the first time.
      - The in-browser model: 100% of pixels again, 3.1–3.3 s per image after the first run.
      - On an emulated phone (a desktop browser sending touches): a swipe on the map still scrolls the page, a pinch zooms, a finger drags the zoomed map, and a tap selects the right building.
    - **Found on the way, and fixed:**
      - a line on the Reports page was wrong: it said five reports "cite nothing by name", but the Reconstruction plan names its passages in an appendix, without brackets;
      - How it works skipped a heading level (Lighthouse's one finding);
      - the selected row of the buildings list showed its numbers at about 4 to 1 contrast (now 4.9 to 1);
      - event names read "Hurricane harvey" and "Santa rosa wildfire"; now "Hurricane Harvey" and "Santa Rosa wildfire". My first fix wrote "Palu Tsunami" on a Try it run; the Try it re-check caught it.
    - **Not tested:** a real phone, a real printer, and a trackpad pinch in Safari on a Mac (Safari reports that pinch in its own way, so it probably doesn't zoom the map there; the buttons do). The print was read as a PDF, kept on your PC only as `T3_Website/checks/report-print.pdf` (that folder is git-ignored).
  - **Built on 16 Nov (evening):** direction A as the whole site with seven pages (Home, How it works, Explore, Try it, Results, Reports, About); the 3D damage city on Explore (each building outline raised into a block, heights only repeating the class, labelled "a 3D view of our 2D results, not a reconstruction"); Results as bar charts with each number linked to its file; the Reports page with the passages each report was given, the Expert report's 11 citations beside their passages and the offline evidence; the contour background behind every page, reacting gently to the pointer.
  - **Try it (the field model in the visitor's browser), measured 16 Nov on your PC:** what = the 8-bit after-image-only U-Net (33 MB) run by ONNX Runtime Web 1.20.1 on the visitor's own image, then the building table and the heatmap from its mask, with nothing uploaded. Expected before the run: the same class as the native run on at least 99.9% of pixels (the brief's rule) and 2.1–5.5 s per image (October's range). Result: **100% of pixels** (0 of 1,048,576 differ, fed through the page's real file input; the native run's class counts equal October's), **4.1–5.2 s per image** after the first run on 20 threads, no request leaving 127.0.0.1. The heatmap code matches the heatmap notebook's version 3 on 23 images (5 of 4.5 million map pixels differ, by 1 grey level of 255; all 51 hot spots and 63 safe areas identical). Steps to repeat it on the booth laptop and a phone: [T3_Website/README.md](T3_Website/README.md), "The model in the browser".
  - **Checks, 16 Nov:** type check, lint, both builds and the browser check pass on all seven pages; Lighthouse with phone settings: performance 95–99 and accessibility 99–100 on Home, Explore, Results and Try it.
  - **Your choices (16 Nov):** direction A ("Aftermap", a placeholder name), with B's gridlines, a small before/after pair, the contour background, and on/off switches for the damage map and heatmap.
  - **Brought back from Aryan's prototype on real data (16 Nov):** the Sphere and INSARAG questions as the proof run's 18 guideline searches with their passages word for word; map-picture and report downloads; the limitations; and thermal, sensor and route ideas as text under "Future ideas, not built".
  - **Handover to Aryan, moved to 18 Nov (your call, 16 Nov):** you build as much of the remaining site as you can until 17 Nov; he does his review's fixes first and takes over what's left from 18 Nov. [His handover](Aryan_Task/T3_Website_Handover.md) gives every path, the rules, what changed from his prototype and why, and the next tasks in order; it was pushed on 16 Nov (commit `40110e8f1`) and now opens with the new date.
  - **Not built or not done:** the gallery export (your notebook, against [DATA_CONTRACT.md](T3_Website/DATA_CONTRACT.md); four validation pairs with R9's masks stand in, marked), the booth API (a small local FastAPI app, a later brief), the deployment, the Try it test on the booth laptop and a phone, and what's left for Aryan (his handover, section 8: a look on a real phone, a place for the supervisor line, and the checks that wait for the export and for 18 Nov).
  - **Found:** four more faults in Aryan's bridge (his review, §7.2–7.5); the wireframes' damage colours fail a colour-blindness check; and xBD's original label files carry a ground resolution (1.25–2.82 m per pixel in a sample of 12) and coordinates, so metres would be possible for xBD pairs. Open questions are in [T3_Website/NOTES.md](T3_Website/NOTES.md), section 3.
- **E7 step 2 done (account 1; its output files date from 7–8 Nov, downloaded 11 Nov): on 2,007 test pairs no model has seen, find-then-grade and R11 are level on destroyed buildings, so by the rule fixed before the run the choice of chain reopens.** Find-then-grade = SAM 3 outlines each building on the before-image, and our grader (a Siamese ResNet-18) labels it intact, damaged or destroyed. R11 = our U-Net that reads the before- and after-image, with 8-view test-time augmentation. [Results](Champion_Task/E7-results/step2/README.md).

  | Clean test pairs (2,007) | Find-then-grade (mean of 3 graders) | R11 |
  |---|---|---|
  | Destroyed-building IoU | 0.3898 | 0.3984 |
  | Mean IoU | 0.5129 | 0.5721 |
  | Building IoU (finding buildings at all) | 0.5416 | 0.6944 |
  | Turkey only (414 pairs), destroyed | **0.3233** | 0.0867 |
  | Without Turkey, destroyed | 0.4105 | **0.4672** |
  | Counting, E5's clean questions | 32.7% | 32.53% (p = 0.87) |
  | Median count error | 40% | 38% |

  - **The rule (roadmap G6):** find-then-grade stays the chain only if its destroyed-building IoU beats R11's. It doesn't (−0.0086), so the choice reopens.
  - **E7 step 2b, on your PC (11 Nov), your go: is the gap noise?** [Results](Champion_Task/E7-results/step2b/README.md), [notebook](Champion_Task/e7-step2b-resampling-test.ipynb). The 2,007 pairs redrawn 10,000 times: the middle 95% of the gap runs from −0.038 to +0.022 (by pair) and from −0.098 to +0.089 (redrawing whole events). **Noise.** But the two split by event, and both splits are real: without Turkey R11 leads by 0.057 (interval −0.078 to −0.036, and still below 0 by event); on Turkey find-then-grade leads by 0.236 (0.161 to 0.304). All five expectations fixed before the run were met.
    - Check: R11 and grader seed 42 reproduce step 2's published scores exactly from the saved maps. Seeds 43 and 44, rebuilt from scores saved to 6 decimals, match within 0.0006 (11–19 near-tied outlines per seed). The first run stopped at this check (seed 43 on Turkey off by 0.0006); the fix is recorded in the notebook's first cell.
  - **Against the expectation of step 2:** both models scored higher on the test pairs than on clean validation (0.390 against 0.307; 0.398 against 0.269), so these pairs are easier on destroyed buildings. Counting came out level, as expected.
  - **Also seen:** with perfect grades on SAM 3's outlines, find-then-grade would reach 0.590, so the grader is the weak part (macro F1 0.68–0.70 on the true test buildings, 0.73–0.75 on validation; "damaged" is the weakest class). The run passed its safety checks on 12 validation images, and R11's table reproduced H2's counting score (33.02% against 32.96%).
  - **Decided 19 Nov: C4.** R11 maps the xBD photos, and find-then-grade maps the others. It feeds the building table, the hot spots and the reports (T2 step 5). See [the ledger](Task_Ledger.md#every-option-in-plain-words-written-19-nov-for-the-decision).
- **T2: the offline proof passed (Ridita's runs, 9–11 Nov), with a fixed flow instead of CrewAI's agents.** Checked in her two run notebooks: Kaggle's internet setting off in the proof, "Internet is OFF", commit `258a4f381` in both, the same 28 sections with the same word counts, 4 network connections, all to `127.0.0.1`, and "PASSED: the offline proof (internet off)". Details in her [README](Offline_RAG_KR2/README.md), sections "Practice run 3" to "Proof run".
  - **What happened:** her run 3 failed like yours (one-sentence reports). Run 4, after her fixes (a re-ask when a report is under 150 words; tools that accept an empty input), failed rule 2 again: the 7B repeated the same tool call until the step limit, and CrewAI saved the call as the report. It also showed that runs 3 and 4 copied their grades from an example in the map tool's description (removed).
  - **The decision:** by the rule she wrote before run 4, she switched to the fixed flow on 10 Nov, the option recommended here. Code calls the photo tool, the map tool and 18 guideline searches in a fixed order, and the 7B writes each report section by section (28 sections).
  - **Run 5 (internet on) and the proof run (internet off) passed rules 1–5, with the same reports word for word:** 192 to 787 words of the model's own per report (Gemini's July reports: 379 to 912). DisasTeller took about 6 minutes on two T4s. Against her expectation: 5 grades found, not 6 (the bridge photo's description has no place name).
  - **Not solved, the reports' quality** (her list, checked 15 Nov against the reports themselves, which she pushed on 14 Nov to `Offline_RAG_KR2/results/t2_practice_3` to `t2_proof`):
    - the map reading says "no dangerous zones", and three reports repeat it;
    - one report gives a made-up hotline, "123456789";
    - only the Expert report cites guideline sections in brackets;
    - photo 5 is called a "hurricane";
    - three of the five map labels are off their streets;
    - the staff and team numbers are the model's own invention.
  - **Next:** the comparison with July's Gemini reports (T2's check before steps 5 and 7), and any quality fix as a new run. *(17 Nov: the comparison is done, and the quality-fix run is built; first item of this file.)*
- **Noman: a website prototype (pushed 9–10 Nov), reviewed 11 Nov: [review for Noman](Noman_task/Review_AeroRescue_site.md).**
  - **What it is:** a 7-page React site for Vercel, whose demo labels its sample output honestly.
  - **Errors in its data files:**
    - wrong task names (BBR shown as "bounding-box reasoning", DRE as "damage reasoning");
    - two numbers swapped;
    - the old 7B's scores;
    - a segmentation table that mixes leaked and leak-free scores;
    - Section 15 instead of 13;
    - a claim that the booth laptop already runs every model offline.
  - **The four wireframe images** in `Noman_task/Project Website Test Wireframe/` follow the abandoned CSE499A proposal, with results never measured (an expert "Rescue Actionability" score, wins over GPT-4o and Gemini) and FEMA and UN-OCHA sign-in pages, in our public repository. Ask him to remove them.
  - It covers the same ground as T3 (your task, decided 24 Oct).
- **For today's class (Wed 11 Nov, 09:40):** [others/CSE499B_update_4.pdf](../others/CSE499B_update_4.pdf).
  - **Format:** 1 page, in update 3's format; its `.tex` stays local (git-ignored).
  - **Contents:** Ridita's offline proof run, Noman's website, and Abrar's second test set (E6). The results table keeps update 3's figures, plus the proof run.
  - **No section for Aryan or Tamanna:** they pushed nothing since 4 Nov.
  - **The front-page [README](../README.md)** is rewritten as your supervisor asked: a broad overview, the four objectives with their status at the level of update 4, and every weekly update and presentation linked by date.
  - It links the full update 2 and literature review. If you handed in the Phase A-only ("faux") versions, the links should point to those instead.
- **L2 step 2 built (8 Nov): five notebooks, each dry-run checked on your PC. Ready to run; steps under "Needs you now".** They train two distilled 3Bs, (b) soft labels and (c) the options rerun, and keep the better one by the rule fixed this morning ([roadmap L2](Next_Steps_Roadmap.md)).
  - **What runs, in order** (times estimated; each smoke test measures them):
    1. [l2-step1b-soft-labels.ipynb](Champion_Task/l2-step1b-soft-labels.ipynb), account 3, about 5 h: the new 7B reads each of the 38,271 checkable training questions with its correct answer, and keeps its 20 most likely tokens at each answer token. These are (b)'s soft labels.
    2. [l2-step1c-options-rerun.ipynb](Champion_Task/l2-step1c-options-rerun.ipynb), account 1, about 1.5 h: the new 7B answers L2 step 1's counting and relational questions again, with the benchmark's options shown; correct letters are kept for (c).
    3. [l2-step2-train-3b.ipynb](Champion_Task/l2-step2-train-3b.ipynb), about 20 h each in two sessions: the 3B (`Qwen/Qwen2.5-VL-3B-Instruct`, 4-bit, a new LoRA adapter) learns from 53,032 training entries. `MODE = "b"` on account 3 after run 1; `MODE = "c"` on account 1 after run 2.
    4. [l2-step3-heldout-select.ipynb](Champion_Task/l2-step3-heldout-select.ipynb), account 2, about 1–1.5 h: both 3Bs and the untrained 3B answer the 1,962 questions on the 501 held-out after-photos in the benchmark's format, and the rule names the winner.
    5. [l2-step4-winner-benchmark.ipynb](Champion_Task/l2-step4-winner-benchmark.ipynb), account 2, about 2–3 h: the winner on the benchmark's 10,675 optical questions, beside the new 7B.
  - **Checked on your PC:** each notebook's own cells ran on a tiny random Qwen2.5-VL with the real `train_release.json` and `benchmark_release.json`, and stand-ins for Kaggle's folders and Hugging Face.
    - The counts match: 55,764 usable entries, 53,032 for training, 1,962 held-out questions, 10,675 benchmark questions.
    - Run 1, the training and run 5 stop at their time limit and continue in a new session, with nothing lost or repeated.
    - In (b)'s training, every soft label lines up with the 3B's target token (0 misaligned).
    - Run 4's rule picks the expected winner in all five made-up cases: McNemar either way, count error either way, and a tie going to (b).
    - In run 5, a missing and an unreadable picture are scored wrong, as L0 step 2 scored them.
  - **Found while checking:** the held-out training questions have the benchmark's flaw too. When the largest option is above 20 (293 of the 1,045 counting questions), the middle option is right every time. The rule's primary score leaves those out, so 1,669 of the 1,962 questions count.
  - **Changed from this morning's plan:**
    - (b) runs on account 3, not account 4: its training pushes checkpoints with your write token, and account 4 is Tamanna's.
    - Runs 4 and 5 remove torchao before loading the adapters (the clash that stopped L0's merge on 26 Oct).
    - E5's clean set for the winner is scored on your PC from run 5's per-question file, as L0 step 2's was.
    - The images are capped at 768 × 28 × 28 pixels and never enlarged; this morning's note said "between 256 × 28 × 28 and 768 × 28 × 28".
  - **Expectations, fixed before the runs:**
    - Run 1: the 7B's top token equals the label's on most answer tokens, lowest on counting numbers.
    - Run 2: about 700–900 answers kept.
    - Training: the loss starts near 0.5–1.2 and falls.
    - Run 4: no number predicted.
    - Run 5: below the new 7B on most tasks.
  - **Not tested yet:** the real models' time and memory on Kaggle.
- **T2 practice run 3 (account 3, 8 Nov, internet on, Ridita's fixes, commit `0024ae8af`): the run finished and wrote all six reports, but failed rule 2, because three reports are under 50 words.** Results in [Offline_RAG_KR2/results/t2_practice_3_abrar/](Offline_RAG_KR2/results/t2_practice_3_abrar/t2_run/run/t2_run_summary.json).
  - **Fixed since run 2:** no loop (12 agent calls, no team at its step limit); all six photo descriptions different; 5 labels drawn on the map; 3.9 minutes; nothing outside the machine. Rules 1, 3, 4 and 5 passed.
  - **Still wrong:** the expert, emergency and staffing reports are one sentence each (12, 17 and 14 words), for example "The final report is generated based on the provided data and tools." The emergency team called the map tool without its required input, got an error and gave up. No report cites a guideline section, although three searches ran. Two reports invent "Region A, B and C" with damage grades 2, 4 and 6 (the scale stops at 5).
  - **What it shows:** with the loop fixed, the problem is the writing. Our 7B answers in one sentence, as it was trained to, sometimes writes about the report instead of writing it, and uses no facts from the tools.
  - **Settled 10 Nov:** (a) the fixed flow, chosen by Ridita after her run 4, by the rule she wrote before it. Its proof run passed on 11 Nov (second item of this file).
- **T2 practice run 2 failed (account 3, 8 Nov, internet on): DisasTeller's CrewAI agents never finished, so no report was written.** Results in [Offline_RAG_KR2/results/t2_practice_2_abrar/](Offline_RAG_KR2/results/t2_practice_2_abrar/t2_run/run/t2_run_summary.json).
  - **Pass rules, fixed 3 Nov:** 3, 4 and 5 passed (no connection outside the machine, no Gemini library, every model call answered); 1 and 2 failed (the run didn't finish; no report).
  - **Why (corrected 8 Nov):** the Expert team's agent looped. It called the same tools with the same input again and again (CrewAI answered "I tried reusing the same input" 33 times) and tried to hand its work to other teams, until one message passed the 16,384-token limit and vLLM refused it. Its tool calls themselves were well formed. My first reading, that the 7B copied CrewAI's template, was wrong: those lines were CrewAI's own instructions, printed in the log.
  - **Also seen:** the photos reach the model, and two got real descriptions (Picture 1, the Wajima hall; Picture 3, a collapsed bridge). For the other four, the 7B repeated the description the agent had put into its own question.
  - **Ridita ran the same test on 3 Nov, on the code before the file-placement fix, and it failed the same way** ([her results](Offline_RAG_KR2/results/t2_practice_2/), her notes in the Offline_RAG_KR2 README, "Practice run 2 and the fixes"). Her fixes, 5–7 Nov, pushed 8 Nov: a 32,768-token limit with older messages shortened when needed, at most 10 steps per team, delegation off, photo questions without the agent's text, map labels found anywhere in the answer, clearer tool descriptions, and a log of every model call. On her laptop, a pretend server that loops like run 2 still ends with all six reports. Not yet tested with the real 7B.
  - **Next (8 Nov):** practice run 3 with her fixed code. *(Done: runs 3 and 4 failed, and the fixed flow passed on 11 Nov.)*
- **E7 built (7 Nov): the whole chain on one set of images. Step 1 is done on your PC; step 2 is done too (first item of this file).** The chain: SAM 3 (prompt "building", on the before-photo in four quarters) finds each building, and a Siamese ResNet-18 trained on SAM 3's outlines labels it intact, damaged, destroyed or not a building.
  - **Step 1, the first counting number for this chain, on the 1,055 validation questions:** 37.73% (grader seed 42) against 39.24% for R11, the U-Net with a ResNet-50 encoder and before and after photos as input; no clear difference (p = 0.39). Median count error 40% against 33%, so R11 still counts slightly better. Expected about 36–40%: met. [Results](Champion_Task/E7-results/step1/README.md).
  - **Step 2:** [e7-step2-chain-on-test-pairs.ipynb](Champion_Task/e7-step2-chain-on-test-pairs.ipynb), about 3.5 h on a T4 (estimated; it took about 2.1 h). Dry-run checked with your real graders, masks and benchmark files, with stand-ins for SAM 3 and R11; three planted faults were caught; given H2's real counts, it reproduces 32.96% and 32.47%. Not yet tested on Kaggle: SAM 3 in its own package folder, which it needs because SAM 3 and R11's library pin different `timm` versions.
  - **Step 3,** hot spots on the chain's maps, gets built once step 2's maps exist.
- **The repository was renamed `SmashNdashH/CSE499A-B` (7 Nov).** The links in `others/CSE499B_update_3.tex` and `others/CSE499B_Proposed_Solution.tex` are updated; their PDFs aren't rebuilt. Teammates' PC paths such as `d:\CSE499A.15-Msrb-\` stay: they're folder names on their machines, not links.
- **The building-counting benchmark can be scored well above our target without seeing the image (7 Nov, confirmed on all 3,583 optical questions, on your PC and on Kaggle: [benchmark-option-rule-check.ipynb](Champion_Task/benchmark-option-rule-check.ipynb)).** Whenever a question's largest option is above 20 (1,581 questions), the options are 0.6, 0.8, 1, 1.2 and 1.4 times the correct count, so the correct answer is always the middle value.

  | Method, on all 3,583 questions | Uses the image? | Accuracy |
  |---|---|---|
  | Largest option above 20: pick the middle value; otherwise the second smallest (rule fixed on the training questions) | No | **66.98%** |
  | Always pick the middle value | No | 53.95% |
  | The target: DisasterM3's base 7B | Yes | 34.2% |
  | R11's per-building table (our best) | Yes | 32.96% |
  | Our new 7B | Yes | 30.31% |

  - **What it means:** O2's "beat 34.2%" doesn't show that a model can count. Keep reporting it because the review promised it, but report the no-image rule beside it and add count error against the true masks (E7, using E6's masks). Never use the rule to raise a score.
  - **Training risk, corrected 7 Nov:** our training prompts show only the question, without the options, and the target is a sentence stating the count. So the 7B and the planned 3B can't learn the pattern from training, which fits the 7B's 28.2% on those 1,581 questions. It only matters for L2's option (c), which would show the teacher the options.
  - **Needs your decision:** telling your supervisor before O2 is reported. Details in the ledger, §7.
- **Weight-space edit, step 1 (7 Nov): no loops in the 7B's answers, but a strong skew on road damage.** No answer in 10,675 contains words or repeats, so the loop that the MIT report removed isn't present here. On road damage the 7B answers B 73.1% of the time (B is right 19.9%). Disaster type is balanced, so this isn't a general letter habit. Steps 2 and 3 (a trial edit) are on hold: they need a paid OpenAI key, and the counting score can't judge an edit. Details in the ledger, §7.
- **E6 done (account 2, 7 Nov, CPU): the test split gives 2,007 clean pairs with four-class masks, about seven times validation's destroyed pixels.** Results in [E6-results/E6/](Champion_Task/E6-results/E6/README.md).
  - **Left out, 60 of 2,067:** 57 copying a pool image (56 training, 1 validation; reproduced exactly), 2 with an unreadable image, and `sunda_tsunami_00000042`, whose mask couldn't be read (probably the damaged one: it's asked about but shows 0 damaged pixels). E5's fingerprints cover images, not masks, so I expected 2,008.
  - **Masks like the training masks:** only 0 and 255, all 1024 px, no overlaps (0 of 291.9 million building pixels), unasked masks empty.
  - **Outlines drawn alike: yes, 12 of 12 shared events** within 0.67–1.5. Closest to the limits: Turkey 0.695, SoCal 1.465.
  - **Destroyed pixels:** 13,225,057 in the clean pairs, against 1,808,111 in validation. Turkey has 414 clean pairs (validation 64).
  - **Next:** E7 can now be built, on your go. Use only the pairs in `test_clean_pairs.csv`: the zip also holds the left-out pairs' masks.
- **E6's first full run stopped on an unreadable image (7 Nov, about 6 min in, at Cell 4).** `mexico_earthquake_00000140_post_disaster.png` in the benchmark mirror can't be opened. E5 step 1's fingerprints show only 2 of the 2,067 test pairs are affected (also `tuscaloosa_tornado_00000278`, whose before-image is an empty file), and neither copies a pool image. The fix treats an unreadable image as a missing file, so the pair is listed and left out, as rule 1 already says. It passed a mock with both faults. **Expect 2,008 clean pairs; the rules fixed on 4 Nov stay as written, so the README will say NO on "no file missing" and on "2,010 clean".** The smoke test passed with the old Cell 4 because its 40 pairs miss both images. The fix is now in the notebook; the failed run's log is in [E6-results/run1-stopped-at-cell4/](Champion_Task/E6-results/run1-stopped-at-cell4/e6-test-split-ground-truth.log). The full run with the fix is the entry above.
- **One-chain plan agreed (4 Nov): [roadmap §1b](Next_Steps_Roadmap.md).** Every part has been tested alone, never together, and our best numbers come from three different models: the destroyed-building target from SAM 3 + grader, counting from R11's table, the field model from R9. R11's table and T1's hot spots share only 7 images. So no new modules until one chain runs end to end, with the guideline search (RAG) in it. Two new tasks:
  - **E7:** score the chain's map, counts and hot spots on the same images. It replaces H1 V3 and needs E6.
  - **T2b:** who writes the report, the 7B or a small text model (`Qwen/Qwen2.5-3B-Instruct`). Same facts and same guideline search; counted by number contradictions and fake citations. A swap needs your supervisor's agreement, because O3 names our VLM.
- **E6 built and dry-run checked (4 Nov): the test split's ground truth, ready to run (any account, CPU only, about 10–15 min).** [e6-test-split-ground-truth.ipynb](Champion_Task/e6-test-split-ground-truth.ipynb) turns the benchmark's segmentation masks (one black-and-white mask per damage class asked about) into one four-class mask per optical test pair, checks them against the training masks, and leaves out copies of segmentation-pool images.
  - **Already known from your PC:** 2,067 optical test pairs, each with a before-image; the training masks are clean (values 0/255, 1024 px, unasked masks empty, no overlaps on 600 images); from E5 step 1's fingerprints, 57 test pairs copy a pool image (56 training, 1 validation; Woolsey 43, SoCal 11, Pinery 3), so **2,010 clean**. Turkey has 414 test pairs (validation 64).
  - **Dry run** on a mock of the Kaggle inputs built from your real masks and manifests: the split rebuild matches every D4 run (645, 560 xBD, 1,808,111 destroyed pixels), the copy rule reproduces 57 (56/1), and all four planted mask faults were caught.
  - **Run steps:** under "Needs you now".
- **L2 step 1 again, with the new 7B as teacher: done (found 4 Nov, checked on your PC).** 3,265 of 3,265 entries answered, all by `l0s2-mergedFP` (full size, greedy, plain training prompt); 1,146 answers match their label and are kept (first run, old 7B: 1,085). Moved from `L2-step1-new-teacher-results/` to [L2-step1-results/new-teacher/](Champion_Task/L2-step1-results/new-teacher/L2S1-new-teacher/README.md); its 68 MB training file is git-ignored like the first run's. The answers are one sentence each (median 14 words), not reasoning. **Next: L2 step 2, training the 3B on them, which needs your choice of how the 3B learns (a, b or c; soft labels recommended; L2 step 2's row). Explanations were already decided on 19 Oct as a second skill (L2b).**
- **L2 step 1 again, with the new 7B as teacher (ran; result above): built on your go and dry-run checked (28 Oct), on account 1 (about 5.5 h).** [l2-step1-new-teacher.ipynb](Champion_Task/l2-step1-new-teacher.ipynb): full size, greedy, the plain training prompt, and the first run's entries minus road counting (3,265). Run steps under "Needs you now".
- **Guideline licences checked (28 Oct): none of the six documents allows posting it online.** Sphere's copyright page requires written permission for "posting online"; EMS-98 is copyright with no reuse grant; the xBD paper is on arXiv under arXiv's own licence; INSARAG and IWG-SEM carry no licence at all. Parked by you: not a concern while the work is in progress.
- **Teammates' 27 Oct pushes reviewed (28 Oct).** Ridita's guideline search and offline DisasTeller copy hold up (T2 steps 4, 4b and 6). Aryan's v4 needs three corrections, and its data show that R11's table alone (37.0%) beats feeding its counts to the 7B (27.0%). Tamanna's rebuilt demo is honest; it shows the fine-tuned 7B calling every inspected building Intact. Feedback under "Needs you now"; details in the ledger, §9.
- **L0 step 2 done: the new 7B is kept** by the rule fixed 19 Oct, on all questions and on E5's clean and strict sets. Against the old 7B at full size, on the 10,675 optical questions:

  | Task | Old | New | Change | Questions gained / lost |
  |---|---|---|---|---|
  | ORR | 31.12 | 34.62 | **+3.50** | 33 / 3 (p < 0.001) |
  | DTR | 75.64 | 76.77 | +1.13 | 5 / 1 (p = 0.22) |
  | BBR | 20.94 | 19.99 | −0.95 | 24 / 43 (p = 0.03) |
  | BDC | 30.09 | 30.31 | +0.22 | 40 / 32 |
  | DRE | 32.39 | 33.03 | +0.64 | 22 / 10 |
  | DSR | 40.06 | 40.46 | +0.40 | 34 / 26 |

  - **The rule:** DTR and ORR rise, and no other task drops by more than 1 point. ORR's gain is clear. DTR's is 4 questions net and could be noise. BBR's drop is real (p = 0.03) but inside the limit.
  - **Clean (E5's 186 copied questions dropped):** ORR +3.52, DTR +1.17, BBR −0.91, the others +0.20 to +0.71, so the same verdict; the strict set gives it too. Mean of the six: 38.37 → 39.20 (clean 38.14 → 38.99).
  - **Expectation, fixed before the run:** DTR and ORR up about 1–4 points, the others within about a point. Met.
  - **Counting (BDC) is 30.31%,** still under the base model's 34.2%.
  - **So `AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-mergedFP` is our 7B from now on, and L2's teacher.**
  - Part A (BDC, BBR) took 7.8 h and part B (DRE, DSR, DTR, ORR) 5.9 h, on 27 Oct. Each run notebook differs from the output-free one only in `MODEL` and `RUN_TASKS`. The verdict was computed on your PC from both models' per-question answers, after every published accuracy was reproduced. Results in [L0-step2-results/new-partA/](Champion_Task/L0-step2-results/new-partA/L0S2/README.md) and [new-partB/](Champion_Task/L0-step2-results/new-partB/L0S2/README.md); the ledger has the details.
- **R16c step 5b done (account 1, 2.3 h, 27 Oct): seed 44 misses O1's gate on clean data by 0.002, so O1 on clean data is met on the mean of the three grader seeds only, narrowly.**
  - Seed 44's SAM 3-only map: 0.5527 / 0.3156 on all 645 pairs, 0.548 / **0.2982** on the 605 clean ones (expected 0.30–0.32).
  - Clean, by seed: 0.3161 (42), 0.3051 (43), 0.2982 (44); mean 0.5473 / 0.3065. By the rule fixed before the run: met on the mean only, narrowly.
  - Checks: R11 reproduces its CSV; the saved rows rebuild the maps exactly (seed 43's 0.0012 mismatch in step 5 didn't recur); the run notebook matches the build cell by cell.
  - Its grader is the best of the three on true buildings: macro F1 0.754 (step 5: 0.737 and 0.730).
  - Results in [R16c-results/step5b/](Champion_Task/R16c-results/step5b/README.md).
- **All four Kaggle accounts are free (28 Oct).** What to run next is under "Needs you now".
- **Pushed 28 Oct:** `7505d2a29` renamed Aryan's `BDC_Results.` to `BDC_Results` (a folder name ending in a dot broke every Windows pull), then `bd934391b` with this week's work and the 5th-class deliverables.
- **R12 checked by content (27 Oct): two of its 1,619 extra xBD tiles share a before-image with validation pairs that aren't among E5's 40.** So R12 trained on 42 leaked pairs. A leak can only flatter R12, which still didn't beat R11, so its verdict stands. E2's and E3's decisions also hold on clean data. Found while re-checking Phase A for the supervisor update; details in [E5-results/E5/](Champion_Task/E5-results/E5/README.md).
- **L0's merge done (run 2, account 3, a 10-min CPU session, 27 Oct): the new 7B is on Hugging Face** as `AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-mergedFP` (public, 16.6 GB).
  - **Checks, all passed:** exactly the 196 adapted projections changed, of 729 weight tensors (none outside them, none left unchanged); no inf or NaN; all 7 files on the Hub have their local sizes; checkpoint-28's last three losses match session 3b's log.
  - The run notebook's code matches the build cell by cell. Results in [L0-step2-results/merge/](Champion_Task/L0-step2-results/merge/L0S2-merge/README.md).
  - Run 1 had stopped in Cell 2 on a check of mine: peft saves the 196 adapted modules as 88 name patterns. Cell 2 now counts the 196 LoRA pairs.
- **Account 4 (Tamanna's, 28.5 GPU h) added** on 27 Oct.
- **Built on your go ("build 1 and 2") and dry-run checked on your PC:**
  - [l0-step2-merge.ipynb](Champion_Task/l0-step2-merge.ipynb): L0's merge without torchao, on a CPU session (done, above);
  - [r16c-step5b-third-grader-seed.ipynb](Champion_Task/r16c-step5b-third-grader-seed.ipynb): a third grader seed for O1's clean-data claim (done, above).
- **E5 done (account 2): 40 leaked validation pairs, confirmed three ways, and every affected score re-scored.**
  - **O1 on clean data:** only R16c step 5's SAM 3-only map passes (0.3161 and 0.3051), narrowly. A third grader seed is proposed before claiming it. *(28 Oct: the third seed scores 0.2982, so it's met on the three-seed mean only, 0.3065.)*
  - The leak helped the before + after models twice as much: R11 is now 0.018 below R9 on Destroyed IoU.
  - **O2:** 186 of 10,675 optical benchmark questions use a copied after-image. Without them, counting is 32.47% (was 32.96%), and every score drops by at most 0.7 points.
  - Tables: [E5-results/E5/](Champion_Task/E5-results/E5/README.md).
- **R16c step 5 done (account 1, 3.8 h):**
  - It doesn't replace step 2: its SAM 3 + R11 map scores 0.2434 and 0.2158.
  - Its SAM 3-only map passes O1's gate on all 645 pairs (0.3347 and 0.3242) and on clean data.
  - Results: [R16c-results/step5/](Champion_Task/R16c-results/step5/README.md).
- **L0 session 3b (account 3, 2.0 h): the training is complete (28 of 28 steps; checkpoint-28 on Hugging Face), but the merge failed** on a library version (torchao). The fix is a merge-only copy, needing no GPU and no retraining; it needs your go.
- **Ridita pushed `audit_outputs/`.** It matches what she sent. Her README quotes temporary-folder paths from her PC (see "Needs you now").
- **Files moved into the usual pattern:**
  - `E5-step1-results/` and `E5-step2-results/` became `E5-results/step1/` and `step2/`;
  - `R16c-step5-results/` became `R16c-results/step5/`;
  - the L0 log went to `L0-step2-results/train-session3b/`.
- **H2b done (Noman's account, 23 Oct, 47 min): no model passes, so by the rule fixed before the run, the system ships fixed queries only, with no free-form questions.**
  - **The bar:** at least 90% test-suite accuracy and RS(10) above 0 (points per 100 items). The best accuracy was 73.9% (Coder-3B in fp16), and every RS(10) was negative: every model gives too many wrong answers.
  - **Our 7B in 4-bit:** 69.0% [57.1, 80.5], RS(10) −89.6. It refused 94% of the unanswerable questions, the most of any model. It's level with the separate Coder-3B (72.0%; the difference, −3.0 points [−10.7, 3.8], isn't clear), and it adds no memory (5.8 GB, 3.3 s per question on a T4).
  - **The base VL-3B, standing in for the distilled 3B, is far weaker:** 46.4% in 4-bit, RS(10) −365.7, refusing only 36%; 22.6 points below our 7B [9.2, 36.8].
  - **Where every model fails:** pairs of buildings (6–28%), the "no destroyed building nearby" NULL case (0–22%), positions (0–52%) and distances (44–70%). Our 7B in 4-bit gets counts, percentages, rankings and size thresholds 89–100% right.
  - **Responder wording costs the most:** our 7B in 4-bit scores 52.9% on it, against 74.7% on plain wording.
  - **Retries never fixed a query:** in all 200 retried items the model then refused or failed again, so first-try accuracy equals the final one.
  - **4-bit costs our 7B 4.6 points** [0.8, 8.8] and the VL-3B 9.9 [3.4, 17.6]; the coders lose nothing measurable.
  - **Checks:** the run notebook's code matches ours cell by cell; R11's table (117,687 buildings in 2,652 images); all 8 configurations ran; batched and one-at-a-time replies agreed on 96–100%. Results in [H2b-results/H2b/](Champion_Task/H2b-results/H2b/README.md).
- **L0 training, session 3a done (account 3): step 25 of 28.**
  - It resumed from checkpoint-24, trained one step (2,541 s, about 42 min), then stopped at its time limit as planned.
  - **Loss:** 0.537; the learning rate is down to 1.1e-5.
  - **Memory:** peak 14.3 GB on each GPU.
  - **Checkpoint:** checkpoint-25 is on Hugging Face (the log line plus a sha256 match); the local copies were deleted.
  - **Results:** [L0-step2-results/train-session3a/](Champion_Task/L0-step2-results/train-session3a/L0S2-train/README.md).
  - **Left:** steps 26–28 (about 2.1 h) and the merge. **Session 3b's Cell 2 must set `time_limit_h` back to 5.0,** or it stops after one step again.
- **H2b's smoke test passed on Kaggle** (account 2, 08:31). It ran end to end with both kinds of model in 4-bit:
  - VL-3B: 2.35 GB, about 4.1 s per question;
  - Coder-1.5B: 1.12 GB, about 3.7 s per question;
  - batched and one-at-a-time replies agreed 100%.
  - **Early signal, 6 items only:** both models answered both unanswerable questions instead of refusing, and both missed the "no destroyed nearby" NULL case.
  - **A bug found and fixed before the full run:**
    - transformers fills any generation setting left at its default from the model's own defaults;
    - so the "greedy, no repetition penalty" settings, passed in, likely ran with the models' 1.05–1.1 repetition penalty, and in the version on your PC even switched to sampling;
    - Cell 9 now installs the settings as the model's own and checks them; it was checked on a tiny model on your PC.
    - **Confirmed on Kaggle (second smoke run, 08:50):** the warning is gone, the check passed for both models, and the 6 results are identical. That session lacked the `HF_TOKEN` secret, which is harmless for these public models; turn it on for the full run.
  - **Files:** the smoke run is kept as `h2b-sql-agent-graded-test-smoke.ipynb`. The main notebook was rebuilt output-free, and every cell except Cells 2 and 9 matches the smoke run's code exactly.
- **L0 training, session 2 done (account 3):** it resumed from checkpoint-15 and reached **step 24 of 28**, one more step than planned. The 8-bit AdamW fix held.
  - **Speed:** 9 steps of about 37 min each (2,170–2,259 s), faster than session 1's 42 min.
  - **Memory:** peak 14.4 GB on GPU 0 and 14.5 GB on GPU 1.
  - **Loss:** 0.520 at step 24, in session 1's band of 0.52–0.60; the learning rate is down to 1.6e-5.
  - **Checkpoints:** 16, 20 and 24 are on Hugging Face. The local copies (1.9 GB) were deleted after their hashes matched.
  - **Results:** [L0-step2-results/train-session2/](Champion_Task/L0-step2-results/train-session2/L0S2-train/README.md).
  - **Ignore `train_loss` 0.205 in the summary:** after a resume the trainer divides this session's 9 losses by all 24 steps.
- **H2 done (account 2): R11's counting on the benchmark is 32.96% on the optical questions** (27.46% over all 4,978 questions in the table).
  - **Our best counting so far:** it beats R9's tuned counter (26.51%) and our 7B (30.09% at full size, 32.01% at 512 px).
  - **But still below the bar:** it's under the base 7B's 34.2%, so the counting half of KR2 is still 1.2 points short.
  - **The agent:** both models wrote valid SQL for all 100 sampled questions, and their counts matched the table on 99 and 100.
  - **The demo:** an open question showed the 3B leaving out the image filter (answer 33,880), which is exactly what H2b grades.
  - **The table:** 117,687 buildings in 2,652 images; 3 images couldn't be segmented. Results in [H2-results/H2/](Champion_Task/H2-results/H2/README.md).
- **H2b checked against H2's real table on your PC** (with stand-in models), using 297 items on 90 images.
  - All 6 near-miss queries were caught. One of them, integer division in a percentage, would have passed on the real table alone, which shows why the five versions of the table are needed.
  - Its smoke test now uses both kinds of model: the base VL-3B and the 1.5B coder.
- **H2b built (your go, 22 Oct):** [h2b-sql-agent-graded-test.ipynb](Champion_Task/h2b-sql-agent-graded-test.ipynb), a graded test of which model, if any, should write SQL in the deployed system. It runs once H2's table exists.
  - **Why:** H2's counting questions all need the same query, so they can't separate the models. Counting needs no model at all (a fixed query does it), and a second model costs memory on low-resource hardware.
  - **What:**
    - 29 open questions in 12 groups, each in 3 phrasings on 3 images, plus 12 questions the tables can't answer;
    - graded by test-suite accuracy on 5 versions of the table, with RS(10) penalising wrong answers;
    - our 7B, the base VL-3B (L2's student), and Qwen2.5-Coder 1.5B and 3B, each in 4-bit and fp16, with memory and latency measured.
  - **Decision rule (fixed before any run):**
    - a configuration passes at 90% or more test-suite accuracy and RS(10) above 0;
    - if our VLM passes in 4-bit, there's no second model;
    - otherwise the smallest passing coder is the fallback, with its memory stated;
    - if nothing passes, fixed queries only.
  - **Checked on your PC:**
    - the notebook ran end to end on a synthetic table with four stand-in models;
    - the test suite caught all 6 near-miss queries and accepted all 7 correct rewrites;
    - tie and midline images were excluded.
- **L0 training, session 2 failed (account 3, about 1 h of GPU used, nothing saved).** It restored checkpoint-15 correctly, trained through step 16's 128 micro-batches (about 39 min), then crashed at that step's optimizer update on both GPUs: `Error invalid argument ... pythonInterface.cpp`, inside bitsandbytes' paged-memory prefetch.
  - **Cause (checked on your PC):**
    - the paged optimizer marks its state with an `is_paged` flag, and `torch.save` keeps that flag in checkpoint-15;
    - on resume, the trainer loads that state into ordinary GPU memory, and the flag survives;
    - bitsandbytes then prefetches it as if it were paged memory, and CUDA rejects that.
    - Session 1 never resumed, so it never hit this.
  - **Fix (Cell 2):** `optim = "adamw_bnb_8bit"`, the same 8-bit AdamW without paging, so the same maths and the same memory. Session 2 already held its optimizer state as ordinary GPU memory through a full step without running out. `time_limit_h = 5.0`, because account 3 has about 7 h 12 min left.
  - Nothing from session 1 is lost: checkpoint-15 is intact on Hugging Face.
- **H2 is ready to run (account 2):** [h2-sql-counting-agent.ipynb](Champion_Task/h2-sql-counting-agent.ipynb), the run copy of Noman's notebook (his original in `Noman_task/` is unchanged).
  - It builds the per-building table from **R11 with 8-view TTA** and blobs of at least 20 px, our best counter on validation (39.24% on the 1,055 questions, against 33.3% for R9's untuned counter). Noman's version used R9's standard mask only to reproduce H1 V1's counts.
  - It also measures R11's counting on all 4,982 benchmark BDC questions for the first time (Cell 7, the "oracle" row).
  - The LLMs now load with `dtype=` instead of `torch_dtype=`, which transformers 5 deprecated. Kaggle has 5.16.1, and L0 step 2 already loads this way.
  - Checked on your PC: every code cell parses, the table's self-checks pass, and the TTA views invert correctly on a non-square image.
- **R16c step 3 done (account 2, inputs shared from account 1): O1's gate passes on the second U-Net seed.**
  - SAM 3 + R11s7's pieces: 0.5843 / 0.3090 (grader seed 42) and 0.5830 / 0.3006 (seed 43).
  - Both sanity checks pass.
  - Not kept against R11s7 with TTA, because mIoU falls by 0.007–0.008 (the rule allows 0.005).
  - So O1 is met on two U-Net seeds (mean of the four combinations 0.585 / 0.309), narrowly on one of them.
  - **26 Oct update (E5): not on clean data.** Without the 40 leaked validation pairs, the four combinations score 0.2838–0.2980 Destroyed IoU (mean 0.2917).
- **L0 training, session 1 done (account 3):**
  - 15 of 28 steps, about 42 min each; no out-of-memory error (peak 14.2 GB);
  - checkpoints 4, 8, 12 and 15 are on Hugging Face;
  - loss nearly flat (0.563 → 0.557);
  - session 2 is ready (see the run board).
- **GPU left (21 Oct, 19:26):** account 1: 0; account 2: 2 h 4 min; account 3: 8 h 12 min.
- **Results moved into the pattern:** `R16c-results/step3/` and `L0-step2-results/train-session1/`.
- **Two runs failed overnight (logs downloaded 21 Oct):**
  - **L0 training, Version #7 (account 3):**
    - the first fix worked: step 1 of 28 completed in 40.8 min, loss 0.564;
    - step 2 then ran out of GPU memory on GPU 0 (it needed 926 MiB with 887 MiB free), after 1.25 h;
    - nothing was saved, since the first checkpoint comes at step 4.
    - **Fix ready:** 8-bit paged AdamW (`optim = "paged_adamw_8bit"`, QLoRA's optimizer), which frees about 1 GB per GPU. `time_limit_h` goes back to 10.0, because the data step took 31 min on a slow Kaggle disk.
    - **Checked 21 Oct, 02:15:** your local Cells 2 and 3 match the fixed cells line for line.
    - **If 1 GB still isn't enough,** the next options, from smallest change to largest, each your decision:
      1. leave out the few longest examples (two images and the most text), after counting how many;
      2. use a slightly smaller image size for two-image examples only;
      3. halve the LoRA rank from 64 to 32, which frees about 0.6 GB more but changes the adapter.

      A failure would most likely show within the first few steps (about 1–2 GPU hours).
  - **R16c step 5 (account 1):**
    - Cell 3, building the 6,443 masks, took 8.1 h instead of minutes (Kaggle's input disk was very slow that evening);
    - the run stopped in Cell 6 when account 1's GPU hours ran out (now 0);
    - no results. Steps 5 and 3 wait for account 1's quota to reset, unless you choose another way.
  - **GPU left:** account 1: 0; account 2: 3 h 20 min; account 3: 19 h 14 min.
- **Decided 21 Oct, 02:00 (option B):**
  - R16c step 3 runs now on account 2, from a private dataset `r16c-step3-inputs`: E3's 645 `pre_grid2` maps and step 2's graders. The zip was built and checked identical to the originals.
  - R16c step 5 runs again on account 1 once its quota resets.
  - Instead of the upload, you can share account 1's `e3-sam3-building-finding` and `r16c-step2-stronger-grader` with account 2 and attach their outputs. Sharing `r16c-step4-sam3-training-images` too lets step 5 run on any account.
  - **Checked 21 Oct, 02:15:** your local step 3 Cell 2 matches the fixed cell line for line (`EXPECTED_UNET` = R11s7's 0.5867 / 0.2869 and 0.5913 / 0.2928).
  - In both, the mask-building cell must finish in about 15 min. If it doesn't, the Kaggle disk is slow, so stop rather than burn the hours.
- **L0 step 2's training, session 1 failed after 11 min** (account 3, committed about 13:12): CUDA out of memory at step 1 on both T4s. Nothing was trained or saved, and only about 11 min of account 3's quota was used.
  - **Cause:**
    - the trainer collects all 128 micro-batches of a step before training on any of them, and the data loader has already put each one on the GPU;
    - with full-size images, that's 3–6 GB of waiting batches per GPU;
    - the smoke test held only 4 (`grad_accum` 4), so it couldn't show this.
  - **Fix, tested on your PC:** a `StepOnCpu` trainer in Cell 3 keeps the waiting batches in RAM (images in fp16, the dtype the model converts them to anyway). The recipe, the global batch of 256 and the steps are unchanged.
- **Decided 20 Oct, 13:15: A, the equal replay as decided 19 Oct** (7,018 examples, about 19.5 h of training). Session 1 on account 3 is ready to run. Session 2's time limit is set from session 1's measured speed, so it stops before account 3's hours run out, and a short session 3 on account 2 finishes and merges.
- **The training's smoke test is done** (account 3, about 45 min). It raised the question of how much replay, because the full training is slower than estimated.
  - **Healthy:**
    - the loss went 0.844 → 0.461, inside the original run's 0.4–1.2;
    - both T4s ran;
    - peak memory was 14.7 GB of the T4's 15.8 GB, measured with the longest example (3,092 tokens), so the full run's worst case is covered.
  - **Slow:** 10.0 s per example across both GPUs, so the full 7,018 examples project to **19.5 h** (estimate was 7–14 h). That's two 10 h sessions plus a short third one.
  - **The choice:**
    - (A) the equal replay as decided, about 20.5 h of GPU: two sessions on account 3, then about 1–2 h on account 2;
    - (B) half the replay, `REPLAY_RATIO = 0.5` (5,264 examples), about 15 h: two sessions on account 3, with a higher risk that the other tasks slip.
- **The old 7B's full-size re-score is done** (L0 step 2: part A on account 3, 8.6 h; part B on account 2, 4.1 h). Checked: every accuracy recounted from the per-question answers. 8 questions whose images can't be read are scored wrong, the same 8 as at 512 px.

  | Task | 512 px (H1 V2/V2b) | Full size | Change |
  |---|---|---|---|
  | DTR (from L0 step 1) | 71.10 | 75.64 | +4.54 |
  | BBR | 19.54 | 20.94 | +1.40 |
  | BDC | 32.01 | 30.09 | −1.92 |
  | DRE | 32.87 | 32.39 | −0.48 |
  | DSR | 37.87 | 40.06 | +2.19 |
  | ORR (from L0 step 1) | 23.31 | 31.12 | +7.81 |

  - This is the baseline the new 7B must beat (keep rule: DTR and ORR rise, no other task drops by more than 1 point).
  - Counting drops at full size (30.09%), so the 7B alone still misses the counting half of KR2 (34.2%).
- **R16c step 4 done** (account 1, 4.6 h): SAM 3 on all 5,798 training images, building IoU 0.629 (0.630 on validation in E3), destroyed footprint recall 0.693. Step 5 therefore trains on outlines as good as the ones it grades.
- **Running now (20 Oct, from about 12:10):**
  - Account 1 (`abrarmohammedtanzim`): R16c step 5 (the account had 3 h 30 min when it started); then step 3, about 0.5 h.
  - Account 3 (`redwannewaz`): the smoke test is done (13:00). About 20 h left; the full training's session 1 is ready to run (A, equal replay).
  - Account 2 (`abrar2222864642`): free, 3 h 20 min left.
- **Renamed on Kaggle (account 1):** `l2-stage1-teacher-rationales` → `l2-step1-teacher-rationales`, `r16-two-stage-grader` → `r16-find-then-grade`.
- **R11s7 done (account 2, 6.8 h), clean run:** 0.5867 / 0.2869, or **0.5913 / 0.2928 with TTA** (R11: 0.5875 / 0.2965).
  - The two U-Net seeds differ by only 0.004 in Destroyed IoU, but their mean with TTA is 0.2947, so the U-Net alone still misses O1's 0.30 on two seeds.
  - O1's two-seed claim now rests on R16c step 3 (step 2's graders with R11s7's pieces), on account 1 after steps 4 and 5.
- **Renames (your decisions, 20 Oct):**
  - **R6 is now R1s7** (R1 with seed 7). Its notebook is `d4-champion-model-R1s7.ipynb`, and its results are in `R1s7-results/d4_R1s7/`, relabelled with a note that it was R6.
  - **"Step", never "stage":** L2 step 1's files are `l2-step1-teacher-rationales.ipynb` and `L2-step1-results/`.
  - **R16's two parts are "the finding" and "the grading"**, and the model is find-then-grade. R16's notebook is `r16-find-then-grade.ipynb`.
  - **R16, R16b and R16c keep their names.** R16c's steps run 1–5: step 3 was 2b, step 4 was 3a, step 5 was 3b (now its own notebook). Step 2's results are in `R16c-results/step2/`.
  - **Inside the notebooks that already ran**, you make the changes by hand: [Manual_Notebook_Renames.md](Manual_Notebook_Renames.md) lists every one, cell by cell. The notebooks that haven't run are already updated.
  - **The other docs and the two published decks use the new names too**, with a note wherever R6 appeared ("called R6 until 20 Oct", or "named R6 at the review" in the deck).
- **R9's and R10's notebooks now hold their runs** (downloaded 20 Oct). Their printed scores match their CSVs.
- **Audit of `Champion_Task` (20 Oct):** every notebook that ran has its results folder, and every number checked in this tracker and the ledger matches its results file. R11's second seed is R11s7 everywhere, and R15 stays "Not started".
- **R16c step 2 passes the keep rule and the O1 gate on both grader seeds.** SAM 3 + R11's pieces, with the stronger grader, reach Destroyed IoU 0.316 and 0.311 (R11 0.297), with mIoU 0.587 and 0.585 (R11 0.588).
  - It wins on Turkey (0.000 → 0.24–0.27) but loses on xBD images (0.456 → 0.35–0.38).
  - Counting doesn't improve: 37–39% on the validation questions, about the same as R11.
- **Decided 20 Oct:**
  - R16c steps 4 and 5 (were 3a and 3b) run now on account 1, as a stretch.
  - R16c step 3 (was 2b, R11s7's pieces) is built and runs after step 5.
  - Account 3 (30 h) starts with the old 7B's full-size re-score, then L0 step 2's training.
- **New:** [Task_Ledger.md](Task_Ledger.md) records every finished task and your decisions so far. For each task it gives what it was, why it was planned, how, how it ran, the expectation before the run, the result and what it led to.

Kept for Abrar, and updated whenever a task starts running, finishes, or needs a re-run. The task IDs follow the roadmap (deleted 11 Dec; in git history at `5a297bbba`); results come from the folders in [Champion_Task/](Champion_Task/). Why each task ran and what it decided: [Task_Ledger.md](Task_Ledger.md).

**Status words:** Done · Running · Ready to run (notebook built, not started) · Needs your decision · Needs rerun · Not started.

## At a glance

| Done | Running | Ready to run | Needs your decision | Needs rerun | Not started |
|---|---|---|---|---|---|
| 35 | 1 | 0 | 0 | 0 | 10 |

(11 Dec: this table stopped at 23 Nov and counts only the Phase A to C tasks. For everything since, use [Future_Work_Implementation_Plan.md §0b](Future_Work_Implementation_Plan.md), which lists every future-work item's state, and the dated entries at the top of this file.)

(23 Nov, 07:02: Running = L2, now runs 4 and 5, since both 3B trainings are done.)

(22 Nov, 13:00: Done = 35 with H4 and T2b; Running = L2 run 3.)

(21 Nov, 07:23: Running = L2 run 3, T2b and H4, whose smoke tests both run on account 4; Not started = 10.)

(21 Nov, 06:41: Running = L2 run 3 and T2b, whose smoke test runs on account 4; Not started = 11.)

(21 Nov, 03:25: the counts are unchanged. L2 run 3 runs on: mode (b) crashed at 02:28 when Hugging Face's storage filled, and continues from its recovered checkpoint-80 since 03:23.)

(20 Nov, 23:39: Done = 33 with R16c step 7, the super-resolution test, which doesn't pass. Running = L2 run 3. T2 stays in progress and isn't counted; its steps 5 and 7 are done, with run 4 passing.)

(20 Nov, 19:00: Running = L2 run 3 and R16c step 7's full run. T2's run 2 also runs; T2 stays in progress, not counted.)

(20 Nov, morning: Ready to run = R16c step 7, the super-resolution test, built today. T2 step 5 was done on account 3 in 19 min; T2, like T3, stays in progress and isn't counted here, and its fix choice is "Needs you now", item 1.)

(20 Nov, 05:35: Running = L2 run 3, both 3Bs, started by the runner; Done = 32 with L0b.)

(19 Nov, later: Done = 31 with E7, whose step 3 finished on your PC; Running = L0b's full run on account 2, started by you; Ready to run = nothing, since T2's row was stale: its quality-fix run was done on 17 Nov, so T2, like T3, is in progress and not counted here; Needs rerun = L2 run 3, which the runner starts once your tokens are stored.)

(19 Nov: Running = nothing, since L2 run 1, the soft labels, finished on account 3; Ready to run = L0b's full run on account 2 (both smoke tests passed); Needs rerun = L2 run 3 (Modes b and c), with step 2b's fix (one vision layer in full precision), from the training notebook, which carries it since 19 Nov; Done on 19 Nov = L2 run 1 (soft labels) and L2 step 2b; Done on 17–18 Nov = E7 step 2c, T3 gallery export, R16c step 6, L1c, and L2 run 2 / step 1c; Needs your decision = nothing, since you chose C4 for the damage map on 19 Nov.)

## Pace since Phase A, and the timeline to the showcase (measured 24 Oct)

**Measured from the run board** (Phase A started 18 Oct; each run counted on the day it finished):

| Day | Kaggle runs finished | GPU hours |
|---|---|---|
| 18 Oct | 5 (2 on CPU) | 2.0 |
| 19 Oct | 10 (1 on CPU) | 27.1 |
| 20 Oct | 4 | 24.1 |
| 21 Oct | 2 | 11.5 |
| 22 Oct | 4 | 10.0 |
| 23 Oct | 1 (Noman's account) | 0.8 |
| **6 days** | **26** | **75.5** |

Plus 6 runs on your PC, on 18–19 Oct: D5, D5b, T1 v2, T1 v3, R16b and R16c step 1.

- **About 24 tasks finished in 6 days,** about 4 a day: Phase A, Phase B, R16 to R16c step 4, L0 step 1, L2 step 1, H2 and H2b.
- **GPU quota set the pace, not your speed.** 75.5 GPU hours in 6 days is close to the three accounts' 90 hours a week. The drop after 20 Oct is accounts running out: account 1 hit zero on 21 Oct.
- **About 1 run in 8 failed and was re-run:** R12's first try, L1b's first run, L0 session 2's first try, and R16c step 5 (out of quota).
- **A notebook task took about a day to build and check, and a day to run** (for example, H2b was built on 22 Oct and finished on 23 Oct).

**Remaining work in the same units** (estimates from the roadmap; Layer 3 left out):

| Work | GPU hours | Depends on |
|---|---|---|
| L0 session 3b and the merge | 3.5–4 | quota |
| L0: the new 7B on all six tasks | about 14.5 | the merge |
| R16c step 5, the re-run | 1.5–2 | account 1's quota |
| L2 step 1 again (only if the new 7B is kept) | about 2 | L0's verdict |
| L2 step 2: train the 3B, then its six-task evaluation | about 20 + about 8 | L2 step 1 |
| T2 (DisasTeller on local models) and the gallery export | about 4 | — |
| H2c: adapter training and the new test | 5–10 | L2 |
| **Total** | **about 60 (50–75)** | |

At the measured rate that's about a week of GPU time, and up to 120 hours a week are available with Noman's account. **The limit is the chain L0, then L2, then H2c, which must run in order:** about 7–9 working days with no failures, or 2–3 weeks with the observed failure rate and weekly quota resets.

**Projected timeline** (the model work follows the measured pace; the website and T2 are new kinds of work with no recorded pace, so their times are assumptions):

| Week | Model work (measured pace) | Website and showcase (assumed) |
|---|---|---|
| 25–31 Oct | L0 session 3b and merge; the new 7B's six-task evaluation; R16c step 5; gallery export; R11's INT8 export (CPU) | T2 built and run offline; H2c's question set written (CPU) |
| 1–7 Nov | L0's verdict; L2 step 1 again if needed; L2 step 2 training starts | Website: the story page |
| 8–14 Nov | L2 training ends; the 3B's six-task evaluation; H2c's adapter | Website: the demo page; mid-November decision on Layer 3 |
| 15–21 Nov | H2c's test: ship or fall back | Website: 3D damage city and live mode; booth-laptop browser test |
| 22–28 Nov | Layer 3 on teammates' GPUs, only if chosen | Vercel deployment and phone test; report and poster drafts |
| 29 Nov–5 Dec | — | Video, poster, final report |
| 6–14 Dec | Buffer for failures | Rehearsal; showcase about 15 Dec |

- **Model work should be done by about mid-November** at this pace, leaving about 3–4 weeks for the website, the report and buffer.
- **The biggest unknown is the website,** since there's no recorded pace for it. The plan assumes about 3 weeks part-time (1–21 Nov). How many hours a week you can give it decides whether that holds.
- Re-measure the pace each week from the run board, and update this section.
- **17 Nov, your call: the final report, the poster, the video and the rehearsal wait.** The whole system has to work first. You'll say go when you're satisfied with what we have, so they aren't scheduled before then, and the weeks above no longer bind them.

## Run board: what ran, what's running, what's next

Every notebook run so far, on Kaggle or on your PC, and every planned run. Updated with each change; details under "Needs you now" and in the task tables.

**Running now** (7 Dec, 11:00): nothing; all five accounts are free.

**Done on Kaggle, 7 Dec (all downloaded, with executed notebooks):**
- T2 step 8, ten scenes (account 3, 68 min): **passes**, 1,027 numbers, 0 wrong ([README](Offline_RAG_KR2/results/t2_step8_ten/README.md)).
- R16c step 10, grading in 8 views (account 2): **crashed in its test cell after about 3 h ("Kernel died"); its validation grades were saved and fail the rule** (-0.0040), so no rerun ([README](Champion_Task/R16c-results/step10/README.md)).
- R16c step 11, ConvNeXt graders (accounts 5, 1 and 4, about 1 h 50 min each): **fail the rule on validation** (E11 -0.0178, E9+E11 -0.0054) ([README](Champion_Task/R16c-results/step11/README.md)).
- Tamanna's A3 with seed 7 (account 4, 43.7 min training, then the scoring): **fails the building bar** (0.3851 against 0.47; destroyed 0.3267 passes), epoch 1 kept ([README](Tamanna_task_2/Plan_4/results/TaskA3s7-RescueNet-area/README.md)).
Quotas before these runs (reset Sat 5 Dec): acc1 45.00 h, acc2/acc3/acc5 30.00 h, acc4 ~29.2 h.

**Done on Kaggle (teammates, verified 6 Dec):**
- Tamanna's Task A3 (`tamannamou123/taska-a3-0-area-split` 17.4 min CPU, 19/19 checks; `taska-a3-1-finetune-r9-area` 2.0 min smoke + 42.0 min full T4, 5/5 checks, epoch 31; `taska-a3-2-test-area-once` 22.3 min CPU, 9/9 checks): **A3 PASSES both bars on unseen ground** (436 held-out photos, 0 overlap: TTA building IoU `0.5343` vs `0.47`, destroyed IoU `0.4115` vs `0.23`, mIoU `0.5246`; vs R9 `0.2401`/`0.1481`, A2 `0.6546`/`0.5400`). [README](Tamanna_task_2/Plan_4/TaskA3_AreaSplit_README.md).
- Ridita's Layer 3 step 3a (`riditaafrin/layer3-step3a-ip2p-train`, 2 T4 sessions, 772.2 min), generation (176.3 min), step 3c scoring (51.3 min) and picture diagnostics (38.7 min): mIoU `0.3816`, fails all three tests; Layer 3 closed.

**Done on Kaggle, 23–24 Nov, with the overflow fix** (both smoke tests sat queued 15:12–23:15: Kaggle had no T4s on any account)

| What | Notebook | Account | Time | Result |
|---|---|---|---|---|
| L2 run 5 again: (c) and (b) at once, one per GPU. Smoke test (5 per task plus 12 that overflowed), version 3 | [l2-step4-winner-benchmark.ipynb](Champion_Task/l2-step4-winner-benchmark.ipynb) as `abrar2222864642/l2-step4-winner-benchmark` | 2 | queued from 15:12; ran to 23:15 | Passed: the 12 answered, 0 overflowed. [Saved](Champion_Task/L2-step4-results/smoke-with-fix/L2S4/README.md) |
| Its full run, version 4 | same | 2 | 23:17–03:40 (4.35 h) | (c) 43.74%, (b) 32.47% mean of six; 0 overflowed. [Results](Champion_Task/L2-step4-results/full/L2S4/README.md) |
| L3 again: smoke test, version 3 | [l3-4bit-3b-handoff.ipynb](Champion_Task/l3-4bit-3b-handoff.ipynb) as `redwannewaz/l3-4bit-3b-handoff` | 3 | queued from 15:16; ran to 23:23 | Passed. [Saved](Champion_Task/L3-results/smoke-with-fix/L3/README.md) |
| Its full run, version 4 | same | 3 | 23:25–03:39 (4.2 h) | 4-bit 3B 44.49%; 3.03 GB peak; 1.72 s per question; 0 overflowed. [Results](Champion_Task/L3-results/full/L3/README.md) |

**Run on your PC, 24 Nov:** the checks ([l2-step4b](Champion_Task/l2-step4b-clean-and-options-check.ipynb)), the hand-off ([l3-handoff-calibration](Champion_Task/l3-handoff-calibration.ipynb)) and the comparison of every model ([l2-step4c](Champion_Task/l2-step4c-model-comparison.ipynb)), all in Jupyter with their outputs kept.

**Done on Kaggle, 23 Nov, morning**

| What | Notebook | Account | Time | Result |
|---|---|---|---|---|
| The ID guard's check: T2b's 7B on Palu and Beirut with the guard on | `tamannamou123/t2b-id-guard-check` (a copy of [t2b_writer_test.ipynb](Offline_RAG_KR2/t2b_writer_test.ipynb) with the 7B only and these two scenes), version 1 | 4 | 07:12–07:35 | Passed: made-up IDs 3 → 0. [Results](Offline_RAG_KR2/results/t2b_id_guard/README.md) |
| L3 smoke test: 5 questions per task, 2 per task timed, adapter (c) standing in for the winner (it then won) | [l3-4bit-3b-handoff.ipynb](Champion_Task/l3-4bit-3b-handoff.ipynb) as `redwannewaz/l3-4bit-3b-handoff`, version 1 | 3 | 07:33–07:42 | Passed: the 4-bit 3B peaks at 3.01 GB. [Saved](Champion_Task/L3-results/smoke/L3/README.md) |
| L2 run 5's first full run: (c) on the benchmark | `abrar2222864642/l2-step4-winner-benchmark`, version 2 | 2 | 09:38–14:08 | 327 answers overflowed (scored wrong): rerun with the fix. [Kept](Champion_Task/L2-step4-results/full-before-fix/L2S4/README.md) |
| L3's first full run: (c) in 4 bits | `redwannewaz/l3-4bit-3b-handoff`, version 2 | 3 | 09:34–14:04 | Memory and speed stand (no overflow among the 60 timed); 220 answers overflowed: rerun with the fix. [Kept](Champion_Task/L3-results/full-before-fix/L3/README.md) |
| L2 run 4: the two 3Bs (and the untrained 3B) on the 1,962 held-out questions, and the rule that keeps one | [l2-step3-heldout-select.ipynb](Champion_Task/l2-step3-heldout-select.ipynb) as `abrar2222864642/l2-step3-heldout-select`: smoke test 06:50–07:01, full run version 2 | 2 | 07:02–09:31 | (c) wins, 45.12% against 35.95%, p < 0.0001. [Results](Champion_Task/L2-step3-results/full/L2S3/README.md) |

**Done on Kaggle, 22–23 Nov:** L2 run 3, both 3Bs, one full epoch each, all sessions started by [the runner](Champion_Task/kaggle-runner/runner.ps1). Logs and executed notebooks are in [L2-step2-results/](Champion_Task/L2-step2-results/) (`train-<mode>-<smoke|sessionN>/`).

| Mode | Sessions | Steps | Last loss | Finished | Adapter on Hugging Face |
|---|---|---|---|---|---|
| (c), the options rerun | smoke test, 1-hour trial, then sessions 2–6, all on account 1 | 211 of 211, none skipped in sessions 3–6 | 0.563 | 22 Nov, 13:56 | `AbrarAlam/disasterm3-qwen25vl3b-l2/c/final` |
| (b), the soft labels | smoke test, 1-hour trial, then sessions 2–8 on accounts 2 and 3 (session 3 crashed when storage filled, session 6 stalled; both continued from their last checkpoint) | 208 of 208, none skipped in sessions 4–8 | 0.633 | 23 Nov, 04:50 | `AbrarAlam/disasterm3-qwen25vl3b-l2/b/final` |

**Ready to run** (24 Nov): nothing built is waiting. Next to build: L3 step 6 (the 3B on a laptop with no GPU), and, if you choose it, the per-task split between the 3B and the 7B.

**Later: not built yet**

| What | Waits for |
|---|---|
| T2b: who writes the report, the 7B or a small text model | T2 steps 5 and 7, the flow from T2's practice run, and E7's table |
| L2b: explanations as a second skill | L2 step 1 with the final teacher |
| T3: offline demo and public showcase (Vercel website) | T2, and a gallery export |
| L1 again on the final champion | the final champion |
| R13 (BRIGHT footprints), R14 (rubble crops, optional), R15 (only if a change beyond R11 passes) | results and spare GPU |
| H3 | not scheduled |

**Done on Kaggle**

| What | Notebook | Account, when | Run time |
|---|---|---|---|
| R1–R5, R1s7 (formerly R6), R8–R10, R9s7: the fine-tuning sprint (R7 = R1, no run of its own) | `d4-champion-model-R*.ipynb` (R4 took two sessions: `-r4-resume`) | 4–18 Oct | about 6.5–7.5 h each |
| E0: the old baselines re-scored | `d4-champion-model-E0.ipynb` | 4 Oct | 0.3 h |
| E1 (with E2, the vote): error diagnosis | `d4-champion-model-E1.ipynb` | 18 Oct | 0.4 h |
| E3: SAM 3 building finding | `e3-sam3-building-finding.ipynb` | account 1, 18 Oct | 1.0 h |
| H1 V1: U-Net counting | `h1-v1-unet-counting.ipynb` | 18 Oct | 0.6 h |
| T1 v1: heatmap | `t1-survivability-heatmap.ipynb` | Kaggle CPU, 18 Oct | 0.2 h |
| L1: edge benchmark | `l1-edge-benchmark.ipynb` | Kaggle CPU, 18 Oct | 0.2 h |
| L1b: INT8, second try | `l1b-static-int8-retry.ipynb` | Kaggle CPU, 19 Oct | 1.2 h |
| R11: before + after images | `d4-champion-model-R11.ipynb` | 19 Oct | 6.9 h |
| H1 V2: six tasks re-scored | `h1-v2-counts-as-text.ipynb` | account 2, 19 Oct | 4.4 h |
| H1 V2b: counting by the 7B | `h1-v2b-counting-by-vlm.ipynb` | account 2, 19 Oct | 2.9 h |
| L2 step 1: teacher answers | `l2-step1-teacher-rationales.ipynb` (renamed on Kaggle too, 20 Oct) | account 1, 19 Oct | 2.1 h |
| R16: find-then-grade | `r16-find-then-grade.ipynb` (renamed on Kaggle too, 20 Oct) | account 1, 19 Oct | 0.5 h |
| L0 step 1: image size | `l0-step1-image-size-check.ipynb` | account 1, 19 Oct | 1.7 h |
| R12: extra xBD tiles (second try) | `d4-champion-model-R12.ipynb` | account 2, 19 Oct | 6.9 h |
| E4: R12 against R11 by source | `e4-r12-vs-r11-by-source.ipynb` | account 2, 19 Oct | 0.3 h |
| R16c step 2: the stronger grader | `r16c-step2-stronger-grader.ipynb` (output `R16c-truth`, kept locally as `R16c-results/step2/`) | account 1, 19 Oct | 1.4 h |
| R16c step 3: step 2's graders with R11s7's pieces | `r16c-step3-r11s7-pieces.ipynb`; results in [R16c-results/step3/](Champion_Task/R16c-results/step3/README.md) | account 2 (inputs shared from account 1), 21 Oct | about 0.6 h |
| L0 step 2: the full training, session 1 (steps 1–15 of 28) | `l0-step2-topup-training.ipynb`; results in [L0-step2-results/train-session1/](Champion_Task/L0-step2-results/train-session1/L0S2-train/README.md) | account 3, 21 Oct | about 10.9 h |
| L0 step 2: the full training, session 2 (steps 16–24; the first try crashed at step 16) | `l0-step2-topup-training.ipynb`; results in [L0-step2-results/train-session2/](Champion_Task/L0-step2-results/train-session2/L0S2-train/README.md) | account 3, 21–22 Oct | about 6 h (plus 1 h for the failed first try) |
| H2: R11's per-building table and the SQL agent | `h2-sql-counting-agent.ipynb`; results in [H2-results/H2/](Champion_Task/H2-results/H2/README.md) | account 2, 22 Oct | about 1.5 h with the smoke test |
| L0 step 2: the full training, session 3a (step 25) | `l0-step2-topup-training.ipynb`; results in [L0-step2-results/train-session3a/](Champion_Task/L0-step2-results/train-session3a/L0S2-train/README.md) | account 3, 22 Oct | about 1 h |
| H2b: two smoke tests (VL-3B and Coder-1.5B in 4-bit; the second confirmed Cell 9's fix) | `h2b-sql-agent-graded-test-smoke.ipynb` | account 2, 22 Oct | about 15 min each |
| H2b: the full run (4 models, each in 4-bit and fp16) | `h2b-sql-agent-graded-test.ipynb`; results in [H2b-results/H2b/](Champion_Task/H2b-results/H2b/README.md) | Noman's account, 23 Oct | 47 min |
| R11s7: R11 with seed 7 | `d4-champion-model-R11s7.ipynb` | account 2, 20 Oct | 6.8 h |
| L0 step 2: the old 7B's full-size re-score, part A (BDC, BBR) | `l0-step2-full-size-rescore-old-partA.ipynb`; results in [L0-step2-results/old-partA/](Champion_Task/L0-step2-results/old-partA/L0S2/README.md) | account 3, 20 Oct | 8.6 h |
| L0 step 2: part B (DRE, DSR) | `l0-step2-full-size-rescore-old-partB.ipynb`; results in [L0-step2-results/old-partB/](Champion_Task/L0-step2-results/old-partB/L0S2/README.md) | account 2, 20 Oct | 4.1 h |
| R16c step 4: SAM 3 on the training images | `r16c-step4-sam3-training-images.ipynb`; results in [R16c-results/step4/](Champion_Task/R16c-results/step4/README.md) | account 1, 20 Oct | 4.6 h |
| R16c step 5: the grader trained on SAM 3's outlines (the re-run) | `r16c-step5-grader-on-sam3-outlines.ipynb`; results in [R16c-results/step5/](Champion_Task/R16c-results/step5/README.md) | account 1, 26 Oct | 3.8 h |
| L0 step 2: the full training, session 3b (steps 26–28; the merge then failed) | `l0-step2-topup-training.ipynb`; log in [L0-step2-results/train-session3b/](Champion_Task/L0-step2-results/train-session3b/l0-step2-topup-training.log) | account 3, 26 Oct | 2.0 h |
| E5 step 1: the hash check, CPU only | `e5-step1-hash-check.ipynb`; results in [E5-results/step1/](Champion_Task/E5-results/step1/README.md) | account 2, 26 Oct | 0.5 h, no GPU |
| E5 step 2: per-image pixel counts for R11, R11s7, R9 and R1 | `e5-step2-per-image-counts.ipynb`; results in [E5-results/step2/](Champion_Task/E5-results/step2/README.md) | account 2, 26 Oct | 0.9 h |
| L0 step 2: the merge, run 2 (run 1 stopped in Cell 2 on a check of mine) | `l0-step2-merge.ipynb`; results in [L0-step2-results/merge/](Champion_Task/L0-step2-results/merge/L0S2-merge/README.md) | account 3, CPU session, 27 Oct | 10 min, no GPU |
| R16c step 5b: a third grader seed (44) for step 5's SAM 3 map | `r16c-step5b-third-grader-seed.ipynb`; results in [R16c-results/step5b/](Champion_Task/R16c-results/step5b/README.md) | account 1, 27 Oct | 2.3 h |
| L0 step 2: the new 7B, part A (BDC, BBR) | `l0-step2-full-size-rescore-new-partA.ipynb`; results in [L0-step2-results/new-partA/](Champion_Task/L0-step2-results/new-partA/L0S2/README.md) | 27 Oct | 7.8 h |
| L0 step 2: the new 7B, part B (DRE, DSR, DTR, ORR) | `l0-step2-full-size-rescore-new-partB.ipynb`; results in [L0-step2-results/new-partB/](Champion_Task/L0-step2-results/new-partB/L0S2/README.md) | 27 Oct | 5.9 h |
| Benchmark option check: scores a rule that never sees the image | [benchmark-option-rule-check.ipynb](Champion_Task/benchmark-option-rule-check.ipynb) | 7 Nov | under 1 min, CPU |
| T2 practice run 3: Ridita's fixes, internet on. Finished with six reports, but three are one sentence (rule 2 failed) | `t2-disasteller-local-run`; results in [Offline_RAG_KR2/results/t2_practice_3_abrar/](Offline_RAG_KR2/results/t2_practice_3_abrar/t2_run/run/t2_run_summary.json) | account 3, 8 Nov | 12 min |
| T2 practice run 2: DisasTeller's CrewAI agents on our 7B, internet on. Failed: the agents never finished, no report written | `t2-disasteller-local-run`; results in [Offline_RAG_KR2/results/t2_practice_2_abrar/](Offline_RAG_KR2/results/t2_practice_2_abrar/t2_run/run/t2_run_summary.json) | account 3, 7–8 Nov | 17 min (the prep notebooks before it: package files, and the model download in 0.8 min) |
| E6: the test split's ground truth (run 1 stopped on an unreadable image; run 2 was the smoke test) | [e6-test-split-ground-truth.ipynb](Champion_Task/e6-test-split-ground-truth.ipynb); results in [E6-results/E6/](Champion_Task/E6-results/E6/README.md) | account 2, 7 Nov | about 10 min, CPU |
| E7 step 2: find-then-grade and R11 on the 2,067 test pairs. The choice of chain reopens | [e7-step2-chain-on-test-pairs.ipynb](Champion_Task/e7-step2-chain-on-test-pairs.ipynb); results in [E7-results/step2/](Champion_Task/E7-results/step2/README.md) | account 1, 7–8 Nov (downloaded 11 Nov) | about 2.1 h (SAM 3 87 min, the models 37 min) |
| T2 practice runs 3 and 4 (CrewAI's agents, both failed rule 2), practice run 5 (fixed flow, passed) and the proof run with the internet off (passed) | Ridita's `t2-disasteller-local-run`; results in [Offline_RAG_KR2/results/](Offline_RAG_KR2/results/) (`t2_practice_3` to `t2_proof`) | Ridita's account, 8–11 Nov | 10–14 min each |
| T3 gallery export: R11 (TTA) and find-then-grade on 6 clean validation pairs | [t3-gallery-export.ipynb](Champion_Task/t3-gallery-export.ipynb); results in [T3-gallery-export-results/](Champion_Task/T3-gallery-export-results/README.md) | account 1, 17 Nov | about 10 min |
| R16c step 6: aligned crops for the grader (V0, V1, V2 on 605 clean pairs; V1 doesn't pass) | [r16c-step6-aligned-crops.ipynb](Champion_Task/r16c-step6-aligned-crops.ipynb); results in [R16c-results/step6/](Champion_Task/R16c-results/step6/README.md) | account 1, 18 Nov | 18 min |
| L1c: R11 exported to ONNX FP32 and 8-bit static INT8 (`keep 1+3` wins: 33.2 MB, 1.35×, drop 0.0014 / 0.0011 clean) | [l1c-r11-int8.ipynb](Champion_Task/l1c-r11-int8.ipynb); results in [L1C-results/L1c/](Champion_Task/L1C-results/L1c/README.md) | account 2, CPU session, 18 Nov | 2.2 h, no GPU |
| L2 run 2 (step 1c): the options rerun for (c) (806 kept of 2,249) | [l2-step1c-options-rerun.ipynb](Champion_Task/l2-step1c-options-rerun.ipynb); results in [L2-step1-results/options-rerun/L2S1c/](Champion_Task/L2-step1-results/options-rerun/L2S1c/README.md) | account 2, 18 Nov | 3.0 h |
| L2 run 1 (step 1b): the 7B's soft labels for (b), all 38,271 questions, 0 label mismatches | [l2-step1b-soft-labels.ipynb](Champion_Task/l2-step1b-soft-labels.ipynb); results in [L2-step1-results/soft-labels/L2S1b/](Champion_Task/L2-step1-results/soft-labels/L2S1b/README.md) | account 3, 18–19 Nov | 24.9 h in three sessions (11 h, 11 h, 2.85 h) |
| L2 step 2b: why the 3B's training got NaN in half precision. 7 of 440 examples overflow, all at one vision layer; keeping that layer in full precision fixes it at no cost, and learning works | [l2-step2b-fp16-overflow-diagnostic.ipynb](Champion_Task/l2-step2b-fp16-overflow-diagnostic.ipynb); results in [L2-step2-results/fp16-diagnostic/L2S2b/](Champion_Task/L2-step2-results/fp16-diagnostic/L2S2b/README.md) | account 1, 19 Nov | not recorded (estimated 45 min) |
| L0b: the 7B's vision part trained on 1,800 building crops; 176 of 300 right (frozen 7B 100, grader 212), so it stops by its rule | [l0b-vision-encoder-crop-test.ipynb](Champion_Task/l0b-vision-encoder-crop-test.ipynb); results in [L0b-results/L0b/](Champion_Task/L0b-results/L0b/README.md) | account 2, 19 Nov | about 1.5 h (training 47.9 min) |
| T2 step 5: the reports read C4's facts, two satellite pairs, internet off. Both pass all five pass rules; the xBD pair's reports turn 96 destroyed areas into "96% of the area" | [t2_step5_c4_run.ipynb](Offline_RAG_KR2/t2_step5_c4_run.ipynb) as `redwannewaz/t2-step5-c4-run`, started from your PC; results in [Offline_RAG_KR2/results/t2_step5_c4/](Offline_RAG_KR2/results/t2_step5_c4/README.md) | account 3, 20 Nov | 19 min |
| T2 step 5, run 2: the same pairs with fixes (a) and (b). Both pass the five rules, and step 7 finds 0 wrong and 0 unsourced numbers; by eye, Turkey's reports reuse damage counts as staff numbers | [t2_step5_c4_fix_run.ipynb](Offline_RAG_KR2/t2_step5_c4_fix_run.ipynb) as `redwannewaz/t2-step5-c4-fix-run`, started from your PC; results in [Offline_RAG_KR2/results/t2_step5_c4_fix/](Offline_RAG_KR2/results/t2_step5_c4_fix/README.md) | account 3, 20 Nov | 20 min |
| T2 step 5, run 3: rule 2 in the check while writing. Both pass the five rules; 10 numbers flagged under rule 2 (Turkey's staffing sections), so its expectation is missed | [t2_step5_c4_fix2_run.ipynb](Offline_RAG_KR2/t2_step5_c4_fix2_run.ipynb) as `redwannewaz/t2-step5-c4-fix2-run`, started from your PC; results in [Offline_RAG_KR2/results/t2_step5_c4_fix2/](Offline_RAG_KR2/results/t2_step5_c4_fix2/README.md) | account 3, 20 Nov | about 30 min |
| T2 step 5, run 4: requests that don't ask for numbers the facts lack, and the last guard. Both pass the five rules, and step 7 finds 0 problem numbers under both rules; the guard replaced none | [t2_step5_c4_fix3_run.ipynb](Offline_RAG_KR2/t2_step5_c4_fix3_run.ipynb) as `redwannewaz/t2-step5-c4-fix3-run`, started from your PC; results in [Offline_RAG_KR2/results/t2_step5_c4_fix3/](Offline_RAG_KR2/results/t2_step5_c4_fix3/README.md) | account 3, 20 Nov | 20 min |
| R16c step 7, the full run: super-resolved crops for the grader. Neither SR model passes, and both make the graders slightly but surely worse (destroyed IoU 0.3066 → 0.3025 and 0.3006) | [r16c-step7-super-resolved-crops.ipynb](Champion_Task/r16c-step7-super-resolved-crops.ipynb) as `tamannamou123/r16c-step7-super-resolved-crops` version 2, started from your PC; results in [R16c-results/step7/](Champion_Task/R16c-results/step7/README.md) | account 4, 20 Nov | 4.7 h |
| R16c step 7's smoke test (first 20 pairs; all checks passed; the full run's estimate 5.4 h) | `tamannamou123/r16c-step7-super-resolved-crops` version 1, started from your PC | account 4, 20 Nov | 19.5 min |
| L2 run 3 (c), the runner's test: the smoke test pushed from the command line (version 3). Stopped in Cell 2 after 36 s: such runs can't read the `HF_TOKEN` secret | `l2-step2-train-3b` on account 1, pushed by [the runner](Champion_Task/kaggle-runner/runner.ps1); log in [L2-step2-results/train-c-smoke/](Champion_Task/L2-step2-results/train-c-smoke/l2-step2-train-3b.log) | account 1, 19 Nov | about 2 min |
| L2 run 3 (c): train the 3B on the options data. Stopped after 16 steps with nothing learned: every update skipped (NaN in half precision) | [l2-step2-train-3b.ipynb](Champion_Task/l2-step2-train-3b.ipynb) (before the 19 Nov changes); log on Kaggle, in account 1's run version | account 1, 18 Nov | 4.7 h session (33 min data step, 4.1 h training) |

**Done on your PC (CPU):** these wrote their results into `Champion_Task`, and the notebooks keep their outputs.

| What | Notebook | Results |
|---|---|---|
| D5: xBD converter | `d5-xbd-converter.ipynb` | `D5-results/` |
| D5b: xBD tier3 check and masks | `d5b-xbd-tier3-converter.ipynb` | `D5b-results/` |
| T1 v2 and v3: heatmap fixes | `t1-survivability-heatmap-v2.ipynb`, `-v3.ipynb` | `T1-results/T1-v2/`, `T1-v3/` |
| E7 step 1: the chain's first counting number (7 Nov) | [e7-step1-validation-counting.ipynb](Champion_Task/e7-step1-validation-counting.ipynb) | [E7-results/step1/](Champion_Task/E7-results/step1/README.md) |
| E7 step 2b: is the test gap noise? Resampling the pairs and the events (11 Nov) | [e7-step2b-resampling-test.ipynb](Champion_Task/e7-step2b-resampling-test.ipynb) | [E7-results/step2b/](Champion_Task/E7-results/step2b/README.md) |
| E7 step 2c: option (c), six mixes scored on validation and confirmed once on test (17 Nov) | [e7-step2c-mix-choice.ipynb](Champion_Task/e7-step2c-mix-choice.ipynb) | [E7-results/step2c/](Champion_Task/E7-results/step2c/README.md) |
| E7 step 3: C4's maps, building table and hot spots on the 2,065 test photos (19 Nov, 54.7 min) | [e7-step3-c4-table-and-hot-spots.ipynb](Champion_Task/e7-step3-c4-table-and-hot-spots.ipynb) | [E7-results/step3/](Champion_Task/E7-results/step3/README.md) |
| E7 step 3b: three follow-up checks (counting from the rows, the hot-spot shortfall's cause, a stricter hot-spot rule) (20 Nov, 6.0 min) | [e7-step3b-three-checks.ipynb](Champion_Task/e7-step3b-three-checks.ipynb) | [E7-results/step3b/](Champion_Task/E7-results/step3b/README.md) |
| T2 step 7: every number in step 5's reports, checked against the facts and the passages shown (20 Nov; run 1 fails with 13 wrong, run 2 passes with 0) | [t2_step7_number_check.ipynb](Offline_RAG_KR2/t2_step7_number_check.ipynb) | [Offline_RAG_KR2/results/t2_step7/](Offline_RAG_KR2/results/t2_step7/README.md) |
| R16b: the grader's prior correction | `r16b-grader-prior-correction.ipynb` | `R16b-results/` |
| R16c step 1: the ceiling and counting | `r16c-step1-ceiling-and-counting.ipynb` | `R16c-results/step1/` |

Read-only checks also ran on your PC: the Turkey and counting breakdowns, dry runs of the new notebooks, the folder audit, and L0 step 2's verdict (28 Oct, from both models' per-question answers). They read the results and write nothing into the project (only to a temporary folder).

## Needs you now

- **10. Open on 11 Dec** (items 1 to 9 below are closed or superseded; the full status of every future-work item is in [Future_Work_Implementation_Plan.md §0b](Future_Work_Implementation_Plan.md)).
  - **By Thursday 17 Dec:**
    - the poster (A0, QR code to the live site);
    - the course paper's final pass (A3's sentence once you've checked `Future_Work/A3_needs_a_look/`; B1 as a second look; B4 and B7 as negative results; A1 only if Aryan confirms);
    - the site revamp parts the poster shows.
  - **Decided 11 Dec (Abrar):**
    - E1: done in the paper only (abstract, contributions, conclusion); not on the site's Home page;
    - B2: go; FloodNet is downloaded and read inside Kaggle only;
    - the mockup merge: kept in future work;
    - the real-phone checks: not needed now;
    - the Bangla review: Tamanna, by hand, like Aryan's spot-check (`Tamanna_task_2/Bangla_review_11Dec/`).
  - **Your yes or no:**
    - D7, Google Maps links (live now or with the merge);
    - D6, two packages and the OpenStreetMap extracts;
    - D8, footprint licences and downloads.
  - **Running:**
    - B3 (acc2) reached step 136 of 239 after session 3 and a short session 3b (12 Dec, 00:20). **12 Dec, 00:45 to 00:55 (Abrar):** a third D2a seed (seed 123, acc5, reported beside the rule's two) started; B6 and B3 were started, then cancelled at Abrar's word ("if GPU hours aren't enough for a run, start after they replenish": 0.6 h can't reach their first save). B6 (acc1), B3 (acc2) and D2a seed 7's next session (acc3) start at 06:03 by a scheduled script that checks each account has a full session's hours; D2a seed 42 continues on acc4 at about 05:00 (enough hours to reach the reset). B6 (acc1) reached step 121 of 217 after session 3 (20:20); session 4 after the 06:00 reset;
    - D1b, the 3B's encoder fine-tuned with LoRA: smoke test passed; three seeds running from 11 Dec (acc5, acc4, acc3, about 10 h each). D1a, D1c, D5 and B2 finished 11 Dec (above);
    - Aryan's A1 spot-check; Tamanna's Bangla review.
  - **Your own steps (deferred, not before Thursday):**
    - the real-phone offline check;
    - the helper's phone pairing.

- **9. Open on 6 Dec.**
  - **Tamanna's Task A3 (CLOSED 6 Dec):** A3-1 (42.0 min T4, epoch 31) and A3-2 (22.3 min CPU, 9/9 checks) completed on `acc4`: **A3 PASSES both bars on unseen ground** (`0.5343` building IoU, `0.4115` destroyed IoU, `0.5246` mIoU). Numbers-only outputs, README, trackers, docs and `tab5_negative_results.tex` are updated; send Tamanna her completion note.
  - **Website prototype 2 & helper `/report`:** pick visual direction for `T3_Website_v2/` and finish `/report` + "Try it" switches (per [Handoff_Plan_4Dec.md](Handoff_Plan_4Dec.md)).
  - **Paper freeze (Sun 6 Dec) & final deliverables (Tue 8 Dec):** ALL experimental numbers (including Ridita's Layer 3 negative result and Tamanna's A3 unseen-ground pass) are now finalized and synced into docs and paper tables; finish paper prose, slides and A0 poster.
  - **Git push:** commit and push the 6 Dec Task A3 outputs and doc/paper updates once reviewed.

- **8. Open on 3 Dec.** *(Closed 3-6 Dec: 0.4477 docs update pushed; plan saved; seed 42 kept; Ridita's Layer 3 closed 6 Dec; Tamanna's A3 completed and passed 6 Dec.)*
  - **The docs update** with 0.4477 and 2 Dec's results (step 7b, seed 7, A2's caveat): README, the website's facts, the paper's Table 1 and Figure 1, and the core docs. The slides and posters wait until next week.
  - **Plan questions 3–5:** phones over the laptop's Wi-Fi (recommended: yes, after the helper); the drone mode (recommended: wait for Tamanna's split by area); the plan saved as `System_Architecture_Plan.md` (recommended: yes).
  - **The paper's seed choice** (recommended: seed 42 as the system's model, both seeds and their mean reported).
  - **Messages to send:** Tamanna (the split by area), Aryan (part 2 is now yours), Ridita (step 3a's numbers, overdue).
  - **The push:** `git pull --rebase --autostash`, then `git push`.

- **7. Project demonstration from 2 Dec: no `main.py` at the root (1 Dec).** *(Decided 2 Dec: no `main.py`, because the rule is only about layout and the system isn't one program. Instead, the README has a new "How to run each part" section: every notebook in order, the guideline search, the report run and the website's commands. It's written and waits for your review and push.)*
  - **The rule:** the course manual asks for a main code file named `main` at the root, and the code is worth 8% of the course. Our repository has none.
  - **The deadline:** the code is due on GitHub before the first demonstration class.
  - **The fix:** a short `main.py` that runs our offline steps on one test pair, built tonight on your go and pushed with item 6.
  - The rest of the demonstration rules are in [Final_Deliverables_Plan](Final_Deliverables_Plan.md).

- **6. Push the final-deliverable designs (1 Dec).** *(Done 2 Dec, 00:00: pushed as `95898e82a`, before the demonstration class.)* Every slide and poster version, the 71.6 s video, the paper figures and account 5 in the token setup. Run in PowerShell from `D:\CSE499AB_project`:
  ```powershell
  git add -- Essential_task_delegation others ':!others/CSE499B_update_6*'
  git status --short
  git commit -m "Final deliverables: animated deck, Signal deck in the deck's fonts (embedded), A0 landscape poster versions; 71.6 s video; paper figures; account 5 in token setup"
  git pull --rebase --autostash origin main
  git push origin main
  ```

- **5. Two calls on who the system serves and what website visitors get (25 Nov).** The full notes, as explained to you, are in [System_Design_Notes §4.7–4.8](System_Design_Notes.md).
  - **Text for a visitor's own photos.**
    - **What they get:** on "Try it", a visitor's before and after photos get a damage map, a before/after slider, the buildings found, hot spots, safe areas, a 3D view and answers to fixed questions, all made in their browser.
    - **What's missing:** no written guidance and no report, because writing one needs our 7B, which needs a GPU the public site doesn't have.
    - **A separate gap:** the Reports page shows DisasTeller's own six sample reports, written about ground photos from Wajima, Japan, not reports from our system about our satellite photos.
    - **Who builds it:** the website is Aryan's build, so a fix goes to him as a short brief, or I build it with your go.
    - **The options, cheapest first:**
      1. written guidance produced by code in the browser: a short paragraph and a "look here first" list from the visitor's own map, with numbers taken straight from the table (recommended; about half a day);
      2. the 12 reports our own system wrote on 20 Nov for two test pairs, shown on the site beside those pairs' maps (a few hours; no model needed);
      3. real reports for uploaded photos, written by our system on the booth laptop through a helper program that isn't built yet (about 6 minutes per pair with a GPU; likely tens of minutes without one);
      4. a small language model inside the browser (a 1–2 GB download, and in the writer test a small model made five times our 7B's contradictions; not recommended).
  - **Phone photos and field teams.**
    - **The limit:** the system serves rescue coordinators who have satellite photos or aerial photos taken straight down. It can't read a rescuer's phone photo, which shows one building from the side.
    - **The options, cheapest first:**
      1. say this plainly in the final report and on the website (recommended in any case);
      2. let "Try it" work with an after-photo alone, using our after-only model (R9), for when no before-photo exists;
      3. test drone photos taken straight down, using RescueNet's labelled drone images for a real score (needs Kaggle GPU hours);
      4. let our 7B describe phone photos for the reports (a description, never a map; needs its own test first).
- **4. Run 3: asking again doesn't stop the counts reused as staff numbers. How to fix it? (20 Nov, 20:15)** *(Decided 20 Nov, 21:44: both. Built, and run 4 runs; top of this file.)* [Run 3's results](Offline_RAG_KR2/results/t2_step5_c4_fix2/README.md).
  - **(1) Requests that don't ask for numbers the facts lack.** In the C4 flow's own copies of the three reports' specs (Ridita's file stays as it is), the staffing and shelter sections ask for the kinds of staff and shelters, by place, citing the guidelines. Their numbers are "not available offline" unless a guideline section gives one. This fixes the cause.
  - **(2) A last guard in the code.** A number still flagged after the second answer is replaced by "(number not available offline)", and the run log says so. This makes the result certain, at the cost of the code editing the model's text.
  - **Recommended: both, then run 4.** About 45 minutes of work on your PC and a run of 20–35 minutes, on account 3 now or account 4 after the reset. The expectation is fixed before the run, as usual.
- **3. Run 2 passes the number check, but reuses damage counts as staff numbers: tighten the rule and run again? (20 Nov, 19:30)** *(Decided 20 Nov: yes. Rule 2 is built and measured, and run 3 runs; top of this file.)*
  - **What happened:** with fix (b) asking again for unsourced numbers, the 7B took numbers from the facts instead. In Turkey's reports, "54 medical personnel", "32 international USAR teams", "11 rescue teams" and "54 shelters" are the intact, destroyed and damaged building counts ([run 2's results](Offline_RAG_KR2/results/t2_step5_c4_fix/README.md)). The rule fixed before the run accepts any number that is in the facts, so run 2 passes it.
  - **The tightening (a rule version 2, fixed before a run 3):** a number equal to a damage count passes only when it counts buildings or patches ("96 of 144 damage patches", "32 buildings"). Used for anything else, it's "misused" and counts as wrong. Any other number must come from the shown passages, not from the counts. The same rule goes into the check while the model writes, with a note saying a building count is not a number of staff.
  - **Cost:** about 1 h of my work on your PC and a run 3 of about 20 minutes. Account 3 has about 3.6 h until the reset at 06:00, or it can wait for the morning.
  - **Recommended: yes.** Then run 1 and run 2 are re-measured with version 2 beside version 1, so the change is visible, and run 3 is judged by version 2 alone.
- **1. T2 step 5's numbers: choose a fix before step 7 (20 Nov).** *(Decided 20 Nov, evening: (a) and (b). Both are built, and run 2 runs; top of this file.)* Step 5 passed its five rules, but on the xBD scene the 7B turned "96 destroyed areas" into "96% of the area" in all six reports. It also garbled one hot-spot size and invented staffing numbers ([results](Offline_RAG_KR2/results/t2_step5_c4/README.md)). Step 7 passes only with zero contradictions. The options:
  - **(a) Clearer facts:** each count with its share ("destroyed: 96 of 144 areas, 67%"), and xBD rows called "damage patches". The cheapest fix for the 96%, but it does nothing for invented numbers.
  - **(b) A number check inside the flow:** a section that states a number found neither in the facts nor in its guideline passages is asked again, as a missing citation is now. It is step 7's checker, built once and used twice: to measure this run, then during writing.
  - **(c) The code writes the counts sentence** in each report, as it already writes the grades.
  - **Recommended: (a) and (b),** then one re-run of step 5 (about 20 min on account 3) and step 7 on both runs, so the fix's effect is measured, not assumed. Say which.
- **2. Run R16c step 7, the super-resolution test, on account 4 (built 20 Nov).** *(Done another way, 20 Nov evening: you made account 4's token, and the run was started from your PC. You only shared step 5's grader notebook, the one input account 4 couldn't see. The smoke test passed, and the full run is running; top of this file.)* [r16c-step7-super-resolved-crops.ipynb](Champion_Task/r16c-step7-super-resolved-crops.ipynb); what it tests, its rule and its expectation are in [the ledger](Task_Ledger.md) and the notebook's first cell. Steps:
  1. **Share account 1's inputs with account 4,** signed in as account 1 (`abrarmohammedtanzim`). For each of the notebooks `e3-sam3-building-finding`, `r16c-step5-grader-on-sam3-outlines` and `r16c-step5b-third-grader-seed`, and the dataset `disasterm3-mirror`: open it, **Share**, add account 4, "Can view". Skip any already shared; the dataset probably is, since account 4 ran the new 7B's part A from it.
  2. **On account 4:** Create → New Notebook → File → Import Notebook, and upload `Essential_task_delegation\Champion_Task\r16c-step7-super-resolved-crops.ipynb` from your PC.
  3. **Settings (right panel):** Accelerator **GPU T4 x2**; Internet **on**, since the two SR models are downloaded. No secret is needed.
  4. **+ Add Input:** the dataset `abrarmohammedtanzim/disasterm3-mirror`, and the outputs of the three notebooks in step 1 (under "Shared with you", or by searching their names).
  5. **Smoke test:** leave `SMOKE_TEST = True` in Cell 2 and press **Run All**, about 5–10 min. Every cell should end with a ✓ line. Cell 5 prints the SR checks and the full run's SR time, and Cell 6 prints the full run's estimate. If a cell stops, send me its error.
  6. **Full run:** set `SMOKE_TEST = False`, then **Save Version → Save & Run All (Commit)**, about 1–2 h. If the smoke test estimated more than 3 h, tell me before this step.
  7. **Send back:** the Output tab's `step7/` folder (download it), or tell me when it's done.
- **0. Decided 20 Nov: (a), a token limited to one repository, kept in a private dataset on each account. Your two steps:**
  1. On huggingface.co (as AbrarAlam): **Settings → Access Tokens → Create new token → Fine-grained**. Under repository permissions, pick `AbrarAlam/disasterm3-qwen25vl3b-l2` with write access, and nothing else. Copy the token.
  2. Double-click `Champion_Task\kaggle-runner\setup-tokens.cmd`. Press Enter three times (the Kaggle tokens stay), then paste the Hugging Face token at the fourth question. A green line says it can write to that repository.

  Then I run mode (c)'s smoke test on account 1 again and check it, and install the timer only if it passes. *(Done 20 Nov: your token checked, the test passed, the timer installed at 05:34; top of this file.)*
  - **Done already:**
    - the repository exists again, empty and private (re-created with your PC's login, since a token can only be limited to an existing repository);
    - the runner stores the token as the private dataset `l2-hf-write-token` on each account, shared with no one. The plain token is deleted from the PC right after upload;
    - each pushed copy gets two added lines that read the token from that dataset. The self-test checks the copy differs only by those lines and the three settings, and a Python check confirms Cell 2 still compiles and reads the token.
  - **When the training is done:** delete the token on Hugging Face, and the three datasets on Kaggle.
- **0 (the options, for the record).** Kaggle won't give runs started from the command line the `HF_TOKEN` secret (top of this file). The options were:
  - **(a) A token that can write to one repository only, kept in a private Kaggle dataset on each of your accounts.** Full automation stays as built. You'd make a fine-grained Hugging Face token with write access to `AbrarAlam/disasterm3-qwen25vl3b-l2` only, and paste it once into a double-click setup on your PC. The runner then uploads it as a private dataset, shared with no one, to each of the three accounts, and each pushed copy reads it from there (one added line). Risk: anyone who gets into one of those accounts could read it, but it can only write to that one repository. You delete it on Hugging Face when the training ends.
  - **(b) You start each session on Kaggle's page; the runner watches.** No token moves. About 10 starts over the next 10 days (Edit, Save Version, Save & Run All). The runner tells you when a session ends and which account is next, and checks each session as designed.
  - **(c) No Hugging Face during training:** checkpoints go to Kaggle's own output, and each session picks up the last one's output. No token at all, but it means a changed copy of the training notebook, and steps 3 and 4 read the adapters from Kaggle. About a day to build and test.
- **0 (done 20 Nov). Store the three Kaggle tokens for the runner (19 Nov, once, about 2 min).** Account 1's token came from our chat history at your request; you stored 2 and 3 with `setup-tokens.cmd`. In your own PowerShell window, because it asks you for them:
  ```
  powershell -NoProfile -ExecutionPolicy Bypass -File "D:\CSE499AB_project\Essential_task_delegation\Champion_Task\kaggle-runner\setup-tokens.ps1"
  ```
  Paste the tokens for account 1, 2 and 3 when asked; nothing shows while you paste. They're stored encrypted for your Windows user in `%LOCALAPPDATA%\cse499-kaggle-runner`, outside the project. The script then prints the Kaggle username each token logs in as, with its GPU hours. Send me that printout (it holds no token). Then:
  1. I run `runner.ps1 -Check` (accounts, hours, inputs, Hugging Face; starts nothing).
  2. I run one real session as the test, mode (c)'s smoke test on account 1 (about 20–30 min), and check what the runner saved and decided.
  3. If it passes, I install the timer (`runner.ps1 -Install`), which starts (c)'s first full session. The runner creates (b)'s notebook on accounts 2 and 3 without running it. You switch on the `HF_TOKEN` secret in each (Add-ons, Secrets), stop that editor session, and tell me.
  - **Then, your part while it runs:** keep the PC on and logged in (it may lock), since the timer runs only then. Read `kaggle-runner/runner.log`, or wait for a notification. To pause, create an empty file named `PAUSE` in `kaggle-runner/`. To remove the timer: `runner.ps1 -Uninstall`.
- **Optional checks from E7 step 3 (19 Nov), each on your PC with no GPU, a few minutes; say which, if any:** *(Done 20 Nov, all three at your request: E7 step 3b, top of this file.)*
  - **(a) Counting from the new table's outlines** on the sharper photos, instead of E7 step 2's joined blobs. That's the count the reports will actually use.
  - **(b) Why the hot spots fall short on photos without destroyed buildings:** count each test photo's truly damaged pixels from E6's masks. Then compare like with like against validation.
  - **(c) A stricter rule for when a photo gets hot spots at all,** tuned on the validation pairs (a T1 v4). Only worth it if (b) shows the maps are the cause.
- **The one-chain plan (4 Nov; [roadmap §1b](Next_Steps_Roadmap.md)). Your part:**
  1. **Decided 19 Nov: C4 makes the damage map** (R11 on the coarser xBD photos, find-then-grade on the sharper ones). Every option is explained in plain words in [the ledger](Task_Ledger.md#every-option-in-plain-words-written-19-nov-for-the-decision). The record of how it was decided stays below. **E7 steps 2 and 2b are done (11 Nov). The decision was which model feeds the building table, the hot spots and the reports (T2 step 5).** On the unseen test pairs the two are level overall (the gap is noise), R11 is clearly better outside Turkey, and find-then-grade is far better on Turkey (first item of this file).
     - **(a) R11.** Better on the other events and at finding buildings at all (building IoU 0.69 against 0.54), and its building table exists (H2). But it fails on Turkey's earthquake (0.09), and its "buildings" are connected blobs of pixels, not outlines.
     - **(b) Find-then-grade.** The only source of one outline per building, which the reports describe building by building; far better on Turkey; O1's pass on validation. But clearly worse outside Turkey.
     - **(c) A mix.** SAM 3's outlines graded by R11's pixels, or by the grader and R11 together. It must be chosen on validation (the 605 clean pairs) and confirmed once on the test pairs, since nothing may be tuned on them. The test files already hold R11's pixels under every SAM 3 outline (`instances_test.csv`), so the confirmation needs no GPU.
       - **Checked 17 Nov: choosing the mix needs no GPU either.**
         - R16c step 5's and step 5b's `instances_val.csv` give, for each of the 26,834 SAM 3 outlines on 631 validation images, all three graders' log-probabilities, R11's pixels under it and the true pixels. They are joined on image and outline id.
         - `instances_test.csv` (E7 step 2) gives the same for 138,725 outlines on 1,934 test images.
         - What's left to supply: the true pixels outside the outlines, from E5 step 2's per-image counts (validation) and E6's masks (test). They let a mix be scored as a whole map.
     - **Recommended: (c) first,** since each model wins where the other fails. If no mix beats both on validation, choose (b) for its per-building outlines, and report R11's better scores outside Turkey. Say which, and I'll check what the validation files hold before building it.
     - **Done 17 Nov, at your go: E7 step 2c, option (c), on your PC with no GPU** ([notebook](Champion_Task/e7-step2c-mix-choice.ipynb), run in Jupyter with its outputs; [results](Champion_Task/E7-results/step2c/README.md)).
       - **What:** six mixes, fixed before the run, scored on the 605 clean validation pairs. The rule picks the highest destroyed IoU (mean of three graders), and the pick is confirmed once on the 2,007 clean test pairs, with nothing changed.
       - **Checks first:** every published score rebuilds from the saved files within 0.0005, except seed 43 on validation (0.3063 against 0.3051). That is a gap R16c step 5 already recorded (0.0012). The first run stopped there; the tolerance for that one check is now 0.0015, recorded in the notebook.
       - **The pick: C4, R11's map on xBD images and find-then-grade on the other sources** (Turkey and the rest).
         - On validation: destroyed IoU **0.3501**, against 0.3068 for find-then-grade and 0.2692 for R11, and the best mIoU (0.5881).
         - The outline-based mixes, with R11's pixels grading SAM 3's outlines, scored 0.21–0.31.
       - **Once on the test pairs:** destroyed IoU **0.4296**, against 0.3984 (R11) and 0.3898 (find-then-grade). Its lead holds beyond noise in 10,000 redraws: +0.031 over R11 (+0.008 to +0.057) and +0.040 over find-then-grade (+0.027 to +0.055).
       - **The costs:**
         - mIoU 0.5555, against R11's 0.5721, and building IoU 0.6221 against 0.6944;
         - the system needs to know an image's source. A real one could switch by ground resolution: BRIGHT's tiles are 0.30 m per pixel, xBD's 1.25–2.82 m.
         - The building table would mix R11's blobs (xBD images) with SAM 3's outlines (the others).
       - **Against the expectation written before the run:** C4 strongest, as expected; C1 lower than guessed (0.21, not about 0.27); C3 near 0.31 only at w = 0.75; C4 on test at the low end of the guessed 0.43–0.45.
       - **Your decision (19 Nov): C4,** out of (a) R11, (b) find-then-grade and (c) C4. It is the only option that leads on both validation and test on the project's main measure, beyond noise. Its mIoU cost and the mixed table are stated with it.
     - **Done 18 Nov (account 1, 18 min): R16c step 6, aligned crops for the grader** ([r16c-step6-aligned-crops.ipynb](Champion_Task/r16c-step6-aligned-crops.ipynb); [results](Champion_Task/R16c-results/step6/README.md)). **Verdict: V1 doesn't pass (`passes: false`), so aligning crops at grading time doesn't help and step 6b on the test pairs isn't needed.**
       - **Checks:** V0 matched the saved log-probabilities within 0.05 on 100.00% of outlines, and reproduced R16c's clean Destroyed IoU on all three seeds (42: 0.3161; 43: 0.3062 against 0.3051; 44: 0.2974 against 0.2982). The first run stopped at Cell 6 because seed 44 differed by 0.0008 (above 0.0005) under `torch 2.11.0+cu130` vs `cu128`; `SCORE_TOL[44]` was widened to `0.0015` (matching seed 43).
       - **Measured shifts on the 605 clean pairs:** 483 of 605 had a usable phase-correlation shift (`response >= 0.05`, `<= 64 px`); 47% shifted by more than 2 px, 17% by more than 5 px, largest 48.8 px (Ridita's audit: 52%, 10%, 56 px).
       - **Scores (mean of three seeds, 605 clean pairs):** V0 (unaligned) 0.3066 Destroyed IoU / 0.5473 mIoU (xBD 0.3542, other sources 0.2623; grade agrees with main truth 0.8182); V1 (pair-aligned) 0.3048 / 0.5450 (xBD 0.3517, other sources 0.2610; agrees 0.8172); V2 (pair + local outline shift) 0.3014 / 0.5437 (xBD 0.3520, other sources 0.2546; agrees 0.8168).
       - **Resampling (10,000 redraws, V1 minus V0):** −0.0018 (95% interval −0.0072 to +0.0029; share above 0: 0.2412).
       - **The question:** does lining up each pair's after-photo with its before-photo help the grader? Ridita's audit found 52% of the measurable pairs shifted by more than 2 px (10% by more than 5 px, the worst by 56 px). A shift moves the building inside its after-crop, so an intact roof can look displaced, like damage.
       - **What it does, with no training:** the three graders of R16c steps 5 and 5b grade the same SAM 3 outlines on the 605 clean validation pairs three ways.
         - **V0, as before.** It must reproduce the saved grades and scores, or the notebook stops.
         - **V1:** the after-photo is moved back by one shift per pair, measured by phase correlation (a standard image-matching method).
         - **V2:** V1, plus a local shift per outline.
       - **Rule fixed before the run:** the better of V1 and V2 passes if its gain in destroyed IoU over V0 stays above 0 in the middle 95% of 10,000 redraws of the pairs. If it passes: one confirmation on the test pairs (step 6b), and retraining the grader on aligned crops becomes a candidate.
       - **Expectation:** a small gain, +0.00 to +0.02, mostly on the pairs shifted by more than 5 px.
       - **Tested here without the graders:** the shift code recovers a known shift (4, 2 px), and the aligned crops match exactly (error 0.0, against 56.1 unaligned). There's no PyTorch on your PC, so the smoke test is the first run with the graders.
       - **Run steps (account 1, where the inputs are; a few minutes for the smoke test, about 20–30 min for the full run, estimated):**
         1. Sign in. **Create → New Notebook → File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\r16c-step6-aligned-crops.ipynb`, then **Import**.
         2. **Settings:** Accelerator **GPU T4 x2** (one is used), Internet **On**. No secret is needed.
         3. **+ Add Input:** `disasterm3-mirror` (by *abrarmohammedtanzim*); then from **Your Work**: `e3-sam3-building-finding`, `r16c-step5-grader-on-sam3-outlines` and `r16c-step5b-third-grader-seed`.
         4. **Smoke test:** in `# ── Cell 2`, set `SMOKE_TEST = True`, then **Run All**. Check:
            - Cell 1: the versions and `GPU: Tesla T4`;
            - Cell 2: `✓ R16c step 6  [SMOKE TEST]: graders {42: …, 43: …, 44: …}`, then the SAM 3 maps' folder and the saved grades;
            - Cell 3: `✓ … pairs; validation 645; clean 605 (SMOKE TEST: first 20)`;
            - Cell 4: `✓ Helpers ready (self-checks passed: a 5, -3 px shift recovered and undone)`;
            - Cell 5: `✓ 20 pairs, … outline ids`, then the shift line;
            - Cell 6: the checks table, all `True` (the score checks are skipped in the smoke test), the scores, the rule's line and `✓ Wrote README.md …`.

            A red error: stop and send me a screenshot.
         5. Set `SMOKE_TEST = False`. **Save Version → Save & Run All (Commit) → Save.** Stop the editor session.
         6. When it's finished:
            - download the version's `step6` folder so that `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\R16c-results\step6\README.md` exists;
            - save the run notebook over `Champion_Task\r16c-step6-aligned-crops.ipynb`;
            - tell me "step 6 done".
  2. **T2: settled.** Ridita chose the fixed flow on 10 Nov, by her rule written before run 4, and its internet-off proof run passed on 11 Nov. Her comparison with July's Gemini reports is done (16 Nov); next, hers: the quality-fix run on Kaggle.
  3. **Noman and Aryan: their reviews are pushed (15 Nov, commit `6ec05307e`). Ask both to fix everything by Wed 18 Nov.** *(17 Nov: Aryan pushed his fixes; the bridge's 7.2, 7.4 and 7.5 were still open, and the rest is to be checked against the review's section 8. Later on 17 Nov, at your request, the bridge's 7.2, 7.4 and 7.5 were fixed and self-checked on the real files (Team_Status §6, Aryan). Noman deleted the four wireframe images (17 Nov), and later that day fixed his review's sections 2 and 4 and most of section 5 (checked 18 Nov: every number matches its source file; still missing is the README line marking his site an out-of-date prototype). Both are told in [Team_Status.md](Team_Status.md), section 6. 17 Nov, evening, your call: Noman is offered the showcase website instead (his review's new section 7): testing in Firefox, with a screen reader, on a printer and in Safari, then the fixes you pick, agreeing with Aryan who edits which file. His own site's remaining fixes are optional, given one line in its README marking it an out-of-date prototype. Pushed with the team status.)*
     - **Noman:** [his review](Noman_task/Review_AeroRescue_site.md). Done: the four wireframe images, then sections 2, 4 and most of 5. Left: the README line (§7.4).
     - **Aryan:** [his review and fix list](Aryan_Task/Review_and_Fix_List.md), with a ready-to-paste instruction for his AI assistant and the checks his fixes must pass. First, remove the invented damage assessments of real buildings in Pazarcık, and the reports falsely labelled as `fixed_flow.py` output.
     - **Also open for Aryan:** his counting study's three corrections (since 28 Oct), the bridge's missing-image bug (since 4 Nov), and his update 4 section's claim about our building table.
  4. Raise a writer swap with your supervisor only if T2b favours the text model; O3 names our VLM.
  5. **T3, the website: a numbered work list for 17 Nov.** It was written for the stronger front-end tooling, which stopped being included at about 14:00 on 17 Nov (it now needs usage credits); items 4–10 don't need it. The seven pages were pushed on 16 Nov (`63d2e79e0`; phase 1 earlier, `40110e8f1`). **Items 1, 2 and 3 are done (17 Nov) and not pushed yet.** Pick the next items by number, for example "go with 4, 5". Recommended order now: 4, 5, then 7 if you have a moment to log in. Times are estimates.
     - **To push items 1–3 and the team status** (about 130 files, about 75 MB). That's the site's code and docs, [Team_Status.md](Team_Status.md), the two reviews, and your results and notebooks of 4–11 Nov that were never pushed. The largest file is 29 MB, and no token or key was found. In PowerShell at the repository root:
       ```text
       git stash push -m "local notes in Ridita's README" -- Essential_task_delegation/Offline_RAG_KR2/README.md
       git add -- Essential_task_delegation/T3_Website Essential_task_delegation/Team_Status.md Essential_task_delegation/Aryan_Task/T3_Website_Handover.md Essential_task_delegation/Aryan_Task/Review_and_Fix_List.md Essential_task_delegation/Noman_task/Review_AeroRescue_site.md
       git add -- Essential_task_delegation/Progress_Tracker.md Essential_task_delegation/Task_Ledger.md Essential_task_delegation/System_Design_Notes.md Essential_task_delegation/Next_Steps_Roadmap.md .gitignore
       git add -- Essential_task_delegation/Champion_Task/E6-results Essential_task_delegation/Champion_Task/E7-results Essential_task_delegation/Champion_Task/L2-step1-results/new-teacher Essential_task_delegation/Offline_RAG_KR2/results/t2_practice_2_abrar Essential_task_delegation/Offline_RAG_KR2/results/t2_practice_3_abrar
       git add -- Essential_task_delegation/Champion_Task/benchmark-option-rule-check.ipynb Essential_task_delegation/Champion_Task/e6-test-split-ground-truth.ipynb Essential_task_delegation/Champion_Task/e7-step1-validation-counting.ipynb Essential_task_delegation/Champion_Task/e7-step2-chain-on-test-pairs.ipynb Essential_task_delegation/Champion_Task/e7-step2b-resampling-test.ipynb
       git add -- Essential_task_delegation/Champion_Task/l2-step1b-soft-labels.ipynb Essential_task_delegation/Champion_Task/l2-step1c-options-rerun.ipynb Essential_task_delegation/Champion_Task/l2-step2-train-3b.ipynb Essential_task_delegation/Champion_Task/l2-step3-heldout-select.ipynb Essential_task_delegation/Champion_Task/l2-step4-winner-benchmark.ipynb
       git commit -m "Team status for all members; T3 website map controls, report print and error marks, design pass; results and notebooks of 4-11 Nov"
       git pull --rebase --autostash origin main
       git push origin main
       ```
       - **Why the first line:** your PC has 27 unpushed lines of notes in Ridita's README, about your practice runs 2 and 3. Her push of 17 Nov changed the same file, so the two would clash in the pull. The first line sets your notes aside unchanged (`git stash list` shows them). Say if you want them merged into her new version.
       - The other modified files (Paper_Audit_and_Integration_Plan, Phase2_Plan, Research_Directions_Beyond_Finetuning, `l2-step1-new-teacher.ipynb`) stay out: they aren't part of this work.
     - **A. The website, from Aryan's remaining list: all three done on 17 Nov** (what, how and the results are in the first item of this file):
       - **1. Map polish from his prototype: done.** Zoom and pan on the map, search and hide in the buildings list, folding side panels, a card beside the pointer, and print for a report. To try them: `npm run dev` in `T3_Website/`, then the Explore page.
       - **2. More error marks on the reports: done.** 14 phrases marked, and 8 notes for problems with no single phrase. The report text is untouched.
       - **3. Design and accessibility pass: done.** Lighthouse gives 94–99 for performance and 100 for accessibility on all seven pages.
       - **For you to look at:** the zoom needs Ctrl with the mouse wheel (a plain wheel scrolls the page, and the map says so). If you'd rather the plain wheel zoomed, as in Aryan's full-screen prototype, say so: it is a two-line change, at the cost of the page no longer scrolling while the pointer is on the map.
     - **B. Make the site show your best results (you run the notebooks on Kaggle):**
       - **4. Gallery export notebook** (2 h to write, then your Kaggle run): replaces the four stand-in pairs. It runs the before-and-after model (and find-then-grade) on 6 clean validation pairs, including a Turkey pair where it fails, and writes the files in [DATA_CONTRACT.md](T3_Website/DATA_CONTRACT.md). The most important item: until it exists, the site shows the weaker after-image-only model, marked as stand-in data.
         - **Run 17 Nov on Kaggle (account 1): every check passed.** Results in [T3-gallery-export-results/](Champion_Task/T3-gallery-export-results/README.md).
           - R11 (checkpoint commit `31974dac`) reproduces E5 step 2's IoU per class within 0.0001 on all 6 pairs.
           - Its pixels under the SAM 3 outlines match R16c step 5's within 0.02%.
           - The truth and find-then-grade match exactly.
           - The website's validator accepts the six pairs as a real gallery.
           - **In the website since 17 Nov (night), at your go:**
             - the six pairs are copied into `T3_Website/public/data/` (identical to the run's zip, 120 files), so the stand-in pairs and their notice are gone from the real build;
             - `npm run validate` accepts the six pairs, and `npm run build` passes with all its checks;
             - the browser check passes on the real build and on the stand-in build: 7 pages at 390 and 1440 px, no request leaving 127.0.0.1.
           - **Found on the way:**
             - **A stale preview server.** One left running from an earlier session answered on port 4173, so the first browser check tested the old stand-in build. It was stopped, and the check re-run on the real build.
             - **A flaw in the check, not the site.** It picked its click point on a selected building's thicker outline. On the real Santa Rosa pair that point lies just outside the building, so the second click hit the photo. `scripts/browser-check.ts` now picks a point inside the building's shape.
         - **Built 17 Nov, dry run passed on your PC: [t3-gallery-export.ipynb](Champion_Task/t3-gallery-export.ipynb).**
           - **What it does:** R11 with TTA runs on the GPU. Find-then-grade is rebuilt from saved files: E3's SAM 3 outlines and R16c step 5's grades, seed 42. From each map it writes the building table with outlines, T1 v3's heatmaps, hot spots and safe areas, and the IoU per class against the truth.
           - **The six pairs, by a rule fixed before any run** (the notebook's first cell): one event per disaster type; in each, the pair with the median R11 destroyed-building IoU among pairs with at least 5,000 true destroyed px. They are Harvey 472, Santa Rosa 58 (Home), Moore 120, Palu 122, Midwest flooding 287 and Turkey earthquake0 380.
           - **What the pairs show:** R11 finds no destroyed building on three of them (Harvey, the flood, Turkey). Find-then-grade finds 46% of Turkey's destroyed area and misses the other two.
           - **Dry run:** the notebook's own cells, with local files and E1's R9 maps standing in for R11, passed every check except check 3, which needs the GPU. The checks:
             - the truth equals E1's on all 6 pairs;
             - the truth under every outline equals R16c step 5's (0 px differ);
             - find-then-grade's IoU equals the PC's computation;
             - the website's validator accepts all six pairs;
             - the hot spots and maps equal T1 v3's saved outputs, 6 of 6;
             - the building tables equal the site's own code on all 720 rows. One outline of the 720 is simplified at a different but equally valid corner: two points tie for farthest, and JavaScript's and Python's square roots differ in the last digit.
         - **Run steps (account 1, about 10 min with the smoke test):**
           1. Sign in as account 1 (`abrarmohammedtanzim`). **Create → New Notebook → File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\t3-gallery-export.ipynb`, then **Import**.
           2. **Settings:** GPU **T4 x2** (one is used), Internet **On**. **Add-ons → Secrets:** turn on `HF_TOKEN` (AbrarAlam; read access is enough: R11's checkpoint is private).
           3. **+ Add Input:** search `disasterm3-mirror`, click **+** on the dataset by *abrarmohammedtanzim*. Then **Your Work →** `e3-sam3-building-finding` and `r16c-step5-grader-on-sam3-outlines`.
           4. **Smoke test:** in `# ── Cell 2`, set `SMOKE_TEST = True`, then **Run All** (a few minutes). If Cell 1 says to restart: **Run → Restart & clear cell outputs**, then **Run All** again. Check:
              - Cell 2: `✓ T3 gallery export  [SMOKE TEST]: 1 pair(s)`, and the paths of the SAM 3 maps and the grades;
              - Cell 3: `✓ Helpers ready (self-checks passed)`;
              - Cell 4: `hurricane_harvey_00000472_post_disaster.png: 1024 x 1024, 107 graded outlines (0 without a grade), photos: the DisasterM3 mirror`, a table of checks all `True`, and `✓ Checks 1 and 2 pass on 1 pair(s)`;
              - Cell 5: `✓ R11 loaded: AbrarAlam/disasterm3-d4-R11@…, on Tesla T4`, then checks 3a, 3b and 4 `True`;
              - Cell 6: a summary table and `✓ 1 pair folder(s) written`;
              - Cell 7: the README text and `✓ Wrote … t3_gallery.zip`.

              A red error or any `False`: stop and send me a screenshot of that cell.
           5. Set `SMOKE_TEST = False`. **Save Version → Save & Run All (Commit) → Save.** Stop the editor session.
           6. When it's finished, from the version's **Output**, download:
              - `README.md` and `config.json`, into `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\T3-gallery-export-results\`;
              - `t3_gallery.zip`. Unzip it into `D:\CSE499AB_project\Essential_task_delegation\T3_Website\public\data\`, so that `public\data\santa_rosa_wildfire_00000058\pair.json` exists. The zip itself stays out of git.

              Save the run notebook over `Champion_Task\t3-gallery-export.ipynb`.
           7. In `T3_Website\`: `npm run validate`, then `npm run build`. Tell me "gallery done", and I'll check the site with the real pairs.
       - **5. 8-bit export of the before-and-after model** (1–2 h to write, then your Kaggle run): Try it runs the weaker field model today. This notebook exports the better model to 8-bit and checks its accuracy loss, the same way [L1b](Champion_Task/L1B-results/L1b/README.md) did for the field model. The site reads its model settings from one file ([modelConfig.ts](T3_Website/src/core/modelConfig.ts)), so afterwards it needs only a config change and a second photo input.
         - **Done 18 Nov (account 2, CPU, 2.2 h): [l1c-r11-int8.ipynb](Champion_Task/l1c-r11-int8.ipynb) (task L1c); [results](Champion_Task/L1C-results/L1c/README.md).**
           - **Checks:** PyTorch and ONNX FP32 agreed on 100.0000% of pixels (3 pairs); ONNX FP32 reproduced E5 step 2's R11 without TTA on all 645 pairs (0.5811 mIoU / 0.2911 Destroyed IoU; clean 605: 0.5742 / 0.2641).
           - **Winner:** `INT8 static, keep 1+3 FP32` (`r11_int8_static_keep1_3.onnx`, `33,163,619` bytes, `33.2 MB`), `1,751 ms/image` (`p95: 1,770 ms`, `1.35×` ONNX FP32's `2,364 ms`, `130,048,299` bytes), mIoU `0.5801` (clean `0.5733`), Destroyed IoU `0.2897` (drop `0.0014`; clean `0.2630`, drop `0.0011`, well within the `0.01` limit). `INT8 static, keep 1+1 FP32` also passed (`33,145,715` bytes, `1,835 ms`, `1.29×`, mIoU `0.5801` / clean `0.5734`, Destroyed IoU `0.2897` / clean `0.2630`).
         - **Built 17 Nov: [l1c-r11-int8.ipynb](Champion_Task/l1c-r11-int8.ipynb) (task L1c).**
           - **What it is:** L1b's recipe for R11, with six input channels (the after-photo, then the before-photo).
             - The same two versions, with 1+1 and 1+3 convolutions kept in full precision.
             - Its full-precision export must reproduce E5 step 2's R11 without TTA (0.5811 / 0.2911) within 0.001, and match PyTorch on at least 99.99% of pixels.
             - Scores are given on the 645 pairs and on the 605 clean ones.
             - L1b's rule fixed before the run: an 8-bit version is usable if destroyed IoU drops by less than 0.01.
           - **Not dry-run:** no PyTorch or ONNX on your PC. Its model-free code (the 6-channel stacking, the scoring) was run here, and every cell compiles. The smoke test is the first real run.
           - **Also fixed:** the website's config comment and README said a before-and-after model takes `['before', 'after']`. R11's order is `['after', 'before']`.
         - **Run steps (account 1 or 2, CPU only; about 20 min for the smoke test, 2–2.5 h for the full run):**
           1. Sign in. **Create → New Notebook → File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\l1c-r11-int8.ipynb`, then **Import**.
           2. **Settings:** Accelerator **None** (CPU), Internet **On**. **Add-ons → Secrets:** turn on `HF_TOKEN` (AbrarAlam; read is enough).
           3. **+ Add Input:** `disasterm3-mirror` (by *abrarmohammedtanzim*).
           4. **Smoke test:** in `# ── Cell 2`, set `SMOKE_TEST = True`, then **Run All**. Check:
              - Cell 2: `✓ L1c R11 to INT8  [SMOKE TEST]: R11 from AbrarAlam/disasterm3-d4-R11@31974dac`;
              - Cell 3: about 6,443 pairs, and `Before-image not found: 0`;
              - Cell 4: `✓ Validation pairs: 20 …; stacking self-checks passed`;
              - Cell 5: `✓ ONNX FP32 matches PyTorch: the same class on at least 0.9999…`, the convolution count, and three file sizes;
              - Cell 6: three accuracy lines (on 20 pairs, so they aren't comparable yet), and `[SMOKE TEST: 20 pairs, not comparable]`;
              - Cell 7: three speed lines;
              - Cell 8: the table, a verdict, and `✓ Wrote …`.

              A red error: stop and send me a screenshot.
           5. Set `SMOKE_TEST = False`. **Save Version → Save & Run All (Commit) → Save.** Stop the editor session.
           6. When it's finished:
              - download the version's `L1c` folder so that `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\L1C-results\L1c\README.md` exists (the `.onnx` files are git-ignored);
              - save the run notebook over `Champion_Task\l1c-r11-int8.ipynb`;
              - tell me "L1c done". The website change (config, the file into `T3_Website/public/model/`, a second photo input) comes after, on your go.
     - **C. Left for later by the brief (only if you say so):**
       - **6. Booth API with FastAPI** (plan 1 h, build 4–6 h): a small local server on 127.0.0.1 that serves this same site and runs the parts a browser can't, the guideline search and the report writer. A one-page plan for your approval first, then the build.
       - **7. First Vercel deploy, together** (1 h): you run `vercel login` (it needs your account); the rest follows the [site's README](T3_Website/README.md), "Deploying to Vercel", then a check of the live site (isolation headers, no outside requests, Try it). The phone test of Try it can follow.
     - **D. Showcase material beyond the website** *(17 Nov, your call: these wait until the system works and you say go)*:
       - **8. A short demo video of the site** (2–3 h): under a minute (the slider sweep, a click on a building, the 3D city, a Try it run), from screen captures with captions, for the booth screen and LinkedIn.
       - **9. Booth poster** (1–2 h): one printable page with the pipeline, the key numbers (each from the site's facts file) and a QR code to the site.
       - **10. Update 5's website section** (1 h): a section in `others/CSE499B_update_5_draft.tex` on the website and the browser test, with the measured numbers and links to the files.
     - **Why that order:** items 4 and 5 change what judges see most (real gallery pairs from the better model, and the better model in Try it), and both need Kaggle runs, so writing them early leaves time to run them. Items 6, 8 and 9 are larger; take one only if the day goes fast.
     - **Still open from before:** whether the contour background's pointer response and its dimmer look on the inner pages are what you want (`npm run dev` in `T3_Website/`), and your questions in [T3_Website/NOTES.md](T3_Website/NOTES.md), section 3: the name, metres for xBD pairs, and which counting score leads after 18 Nov.
     - **Parked (17 Nov, your call):** all the website's open questions (NOTES.md, section 3, now 15, including whether to mark the comparison's further errors on the Reports page) wait until the system work is done. So does the decision on Layer 3 (System_Design_Notes §5.2). The gallery export goes ahead now, since it feeds both.
- **To send Ridita (drafted 4 Nov):** "For T2 step 5: `disasteller_inputs.py` isn't called by the main script yet. When you connect it, please make two changes. First, an image that isn't in the table returns all zeros with status 'ok', so a report could say 0 buildings; missing data should stop the run or be stated as missing. Second, read the table and hot spots from one chain: today's H2 table and T1 hot spots share only 7 images, and I'll give you the new files after E7. After that comes a new task, T2b: the same facts and guideline search with two writers, our 7B and a small text model, counting number contradictions and fake citations. Details are in the roadmap."

- **Layer 3, generated before-photos (17 Nov, your call; 18 Nov: Ridita took it on and passed Step 0's smoke test): a full-time side task,** under [Layer3_Task/Layer3_Task_Brief.md](Layer3_Task/Layer3_Task_Brief.md).
  - **The question:** can a before-photo generated from the after-photo let R11 beat R9 when the real one is missing?
  - **The rule, fixed now:** on the 605 clean pairs, mIoU at least 0.5604 (half the gap from R9 to R11 with the real before-photo), above noise, and better than the after-photo copied into the slot.
  - **The steps:** pix2pix, then a diffusion model only on your go, and one confirmation on the test pairs. Every run goes through you.
  - **Status (19 Nov):**
    1. **Owner:** Ridita (started 18 Nov). Step 0 smoke test (CPU) passed all 7 checks (6,443 pairs, 5,798 training and 645 validation with 560 xBD, 1,808,111 destroyed pixels, E5's 40 leaked pairs found again, 0 new leaks, 605 clean pairs). Go given for the full Step 0 run and Step 1's smoke test; `gray` confirmed as a flat 1024 × 1024 RGB `uint8` picture in the mean `(R, G, B)` colour of the 5,798 training before-photos.
       - **Step 0's full run done (18 Nov, Kaggle CPU, 31.3 min): all 7 checks passed** ([results](Layer3_Task/results/step0/README.md), commit `36894c0e2`). All 12,886 photos were fingerprinted and compared in all four combinations, and only E5's 40 leaks were found. The 23 near copies all lie on those 40 pairs. The 28 matches listed for review include 6 on 5 clean pairs, at correlations of 0.87–0.93, which makes them look-alike scenes, not copies.
       - **Checked 19 Nov against E5's own files:**
         - the 645 validation pairs, and each one's true pixels in all 4 classes, equal E5 step 2's `per_image_counts.csv`;
         - all 12,886 pixel hashes equal E5 step 1's `fingerprints_instruct.csv`;
         - the leaks recomputed from her hashes are exactly E5's 40;
         - her repeats inside the training split hold: 208 socal/woolsey before-photos, 5,590 distinct; the pinery 311/1004 after-photo.
       - **Next:** Step 1's smoke test, with gray = (86, 91, 69).
    2. **Checkpoint dataset shared with the Kaggle group:** [disasterm3-r11-r9-checkpoints](https://www.kaggle.com/datasets/abrarmohammedtanzim/disasterm3-r11-r9-checkpoints), holding `R11/final_model.pth` and `R9/final_model.pth` (124.4 MB each), with their configs and SHA-256s.
       - Notebooks that search `/kaggle/input` for an `R11` or `R9` folder (E5, E7, L1b, L1c, Layer 3 Step 1) find these files with no `HF_TOKEN`. The gallery export downloads from Hugging Face instead, to record the commit.
    3. **At step 5,** share `e7-inputs` with the Kaggle group.
- **L2 step 2: five runs on three accounts (built 8 Nov; what each run does is in the first item of this file).** Account 4 isn't used: (b)'s training needs your write token, and account 4 is Tamanna's. GPU hours, estimated: account 3 about 25 h (runs 1 and 3b); account 1 about 22 h (runs 2 and 3c); account 2 about 4 h (runs 4 and 5). Each notebook's first cell repeats its steps.
  1. **Run 1: the 7B's soft labels, for (b), on account 3 (`redwannewaz`).** **Done 19 Nov: all 38,271 questions in three sessions (11 h, 11 h, 2.85 h), 0 label mismatches** ([results](Champion_Task/L2-step1-results/soft-labels/L2S1b/README.md)). The steps below stay as the record of how it ran. The first try stopped at Cell 4 because `disasterm3-mirror` wasn't attached. The notebook's printed pace is wrong ("1.04 s per question" and "11.0 h" in session 1, "1.81 s" and "19.3 h" in session 2): Cell 6 divides the session's time by all the questions still to do, not by those done.
     1. Sign in as account 3. **Create → New Notebook → File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\l2-step1b-soft-labels.ipynb`, then **Import**.
     2. **Settings:** GPU **T4 x2** (the 7B needs both), Internet **On**. No secret: the 7B's repo is public.
     3. **+ Add Input:** search `disasterm3-mirror`, click **+** on the dataset by *abrarmohammedtanzim*.
     4. **Smoke test:** in `# ── Cell 2`, set `SMOKE_TEST = True`, then **Run All** (15–20 min with the 16 GB download). Check:
        - Cell 1: `GPUs: ['Tesla T4', 'Tesla T4']`;
        - Cell 3: `✓ 7B loaded; a 1024 px image reaches it at 756 px`;
        - Cell 4: `✓ 16 questions (1,962 held out, never shown to the 7B here)`;
        - Cell 5: three labels, each with the 7B's top 3 tokens at its first answer tokens (the label's own token should usually come first), then `Pass complete … 0 label mismatches`;
        - Cell 6: a table by task, then `16 of 38,271 questions done; … all 38,271 would take about N h`, and `✓ Wrote /kaggle/working/L2S1b`.

        A red error or any label mismatch: stop and send me a screenshot. Otherwise send me Cell 6's line with the hours.
     5. Set `SMOKE_TEST = False`. **Save Version → Save & Run All (Commit) → Save.** Stop the editor session. It stops cleanly at 11 h.
     6. If the version's Cell 6 ends with `NOTE: not complete`: open the notebook (**Your Work → l2-step1b-soft-labels → Edit**), **+ Add Input → Your Work →** `l2-step1b-soft-labels` (its latest version), and commit again as in step 5. Cell 5 continues from the attached shards.
        - **For session 3,** the latest version is session 2's, the one whose Cell 6 says `33,136 of 38,271`. Leaving session 1's version attached too does no harm: Cell 5 copies shards by name, so the shared ones count once. But session 1's version alone would redo session 2's work.
        - Cell 5 should then print `33,136 questions already done … 5,135 to do`. The version should end with `38,271 of 38,271 questions done` and no `NOTE` line.
     7. When it's complete: from the version's **Output**, download `L2S1b/README.md`, `L2S1b/config.json` and `L2S1b/by_task.csv` into `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\L2-step1-results\soft-labels\L2S1b\`. Leave `shards/` on Kaggle: run 3 reads it there. Save the run notebook over `Champion_Task\l2-step1b-soft-labels.ipynb`, and tell me "L2 run 1 done".
  2. **Run 2: the options rerun, for (c): done 18 Nov on account 2 (`abrar2222864642`, 3.0 h).** [Results](Champion_Task/L2-step1-results/options-rerun/L2S1c/README.md), [notebook](Champion_Task/l2-step1c-options-rerun.ipynb). **806 kept of 2,249 answered** (Building Damage Counting 483 / 1,379 = 35.0%, Road Damage Counting 253 / 699 = 36.2%, relational reasoning 70 / 171 = 40.9%), inside the expected 700–900. The steps below stay as the record of how it ran.
     1. Sign in as account 1. **Create → New Notebook → File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\l2-step1c-options-rerun.ipynb`, then **Import**.
     2. **Settings:** GPU **T4 x2**, Internet **On**. No secret.
     3. **+ Add Input:** search `disasterm3-mirror`, click **+** on the dataset by *abrarmohammedtanzim*.
     4. **Smoke test:** in `# ── Cell 2`, set `SMOKE_TEST = True`, then **Run All** (15–20 min with the download). Check:
        - Cell 3: `✓ 7B loaded; full size checked (1036 px)`;
        - Cell 4: `✓ 16 questions (held-out after-photos left out)`;
        - Cell 5: four lines like `[Building Damage Counting] label 'D', answer 'D': kept`, with single letters as answers;
        - Cell 6: a table by task, `N kept of 16 answered`, and `✓ Wrote /kaggle/working/L2S1c`.

        A red error, or answers that aren't letters: stop and send me a screenshot.
     5. Set `SMOKE_TEST = False`. **Save Version → Save & Run All (Commit) → Save.** Stop the editor session.
     6. When it's finished: download the version's `L2S1c` folder so that `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\L2-step1-results\options-rerun\L2S1c\README.md` exists, save the run notebook over `Champion_Task\l2-step1c-options-rerun.ipynb`, and tell me "L2 run 2 done".
  3. **Run 3: train the 3B twice, (b) on account 3 after run 1 and (c) on account 1 after run 2.** About 20 h each, in two sessions (estimated; the smoke test measures it).
     - **19 Nov: both inputs are ready.** Run 1's soft labels are complete. But both trainings wait for step 2b's fix, and the failed run's pace (912 s per step of 256) means about 53 h per epoch each, not 20 h. Step 2b measures the time per example, and the sessions get re-planned from it.
     - **19 Nov (later), your option (b): the runner starts these sessions for you,** [kaggle-runner/runner.ps1](Champion_Task/kaggle-runner/runner.ps1) (top of this file). The manual steps below stay as the fallback.
       - **Step 0 is settled:** the 3B's repository is gone from Hugging Face (checked 19 Nov), so both modes start fresh. **Step 1 is done:** the soft labels are shared with the Kaggle group, and all 78 shards are in the output.
       - **Item 0 under "Needs you now"** stores the tokens. Then I run one real session as the test: mode (c)'s smoke test on account 1.
       - **For (b)**, the runner creates the notebook on accounts 2 and 3 without running it. You then switch on the `HF_TOKEN` secret in each, once.
     - **19 Nov, option A: run [l2-step2-train-3b.ipynb](Champion_Task/l2-step2-train-3b.ipynb), which now carries step 2b's changes, for both modes.** The changes are the fix, the faster lookup and `.detach()`, made in place on your call. It keeps the folders `b/` and `c/`, where steps 3 and 4 read the finished adapters. These steps replace steps 1–7 below.
       0. **Before the first full run (once):** on Hugging Face, delete the failed run's `c/checkpoints/checkpoint-10` from `AbrarAlam/disasterm3-qwen25vl3b-l2`, or delete the whole repository, which Cell 2 re-creates. Otherwise Cell 2 resumes from it.
       1. **Share the soft labels with account 2 (once).** On account 3, open `l2-step1b-soft-labels` → **Share** → add account 2 (`abrar2222864642`) as a collaborator. Account 2 can then attach its output.
       2. **(c) on account 1:** **Create → New Notebook → File → Import Notebook**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\l2-step2-train-3b.ipynb`. Settings: GPU **T4 x2**, Internet **On**, secret `HF_TOKEN` (AbrarAlam, write). Inputs: `disasterm3-mirror`, and the outputs of `l2-step1-new-teacher` and `l2-step1c-options-rerun`.
       3. **(b) on account 2:** the same import and settings. Inputs: `disasterm3-mirror`, and the latest, complete version of `l2-step1b-soft-labels`, whose Cell 6 says `38,271 of 38,271`.
       4. **Smoke test, each mode:** in Cell 2, set `MODE` (`"c"` or `"b"`) and `SMOKE_TEST = True`, then **Run All** (15–25 min). Check:
          - Cell 2: `config written and pushed`, then `Starting fresh`;
          - Cell 4: the data line, the `✓ Model:` line, **`✓ Step 2b's fix: base_model.model.model.visual.blocks.31.mlp.down_proj runs in fp32`**, and the two step lines with `grad_norm` a number, not `nan`;
          - Cell 5: the losses (about 0.4–1.2) and the peak memory (under about 14 GB). For (b), the misaligned tokens must be 0.

          A red error or a `nan`: stop and send me a screenshot.
       5. **The full run:** set `SMOKE_TEST = False` (keep `MODE`), then **Save Version → Save & Run All (Commit)**. In the first hour, open the version's log:
          - Cell 2 should print `Starting fresh`;
          - the first steps should show `grad_norm` as a number and `learning_rate` rising from 0 over about 7 steps.

          If `grad_norm` is `nan` for 3 steps in a row, stop it and send me the log.
       6. **Later sessions:** after 10.5 h it saves a checkpoint, pushes it and stops. Commit the same notebook again, changing nothing (**Your Work → … → Edit → Save Version**). For (b), the next session can run on account 2 or account 3, with the same settings and inputs attached. Never run two sessions of the same mode at once.
       7. **When a mode's Cell 5 says `complete`:** download its `L2S2-c` (or `L2S2-b`) folder without `checkpoints`, into `Champion_Task\L2-step2-results\c\` (or `b\`). Save the run notebook as `Champion_Task\l2-step2-train-3b-c.ipynb` (or `-b.ipynb`), and tell me.
     - **Step 2b done 19 Nov: the fix is to keep one vision layer in full precision** ([results](Champion_Task/L2-step2-results/fp16-diagnostic/L2S2b/README.md)). The steps below stay as the record of how it ran.
     - **(c) stopped on 18 Nov with every update skipped (NaN in half precision). First run step 2b, the diagnostic, on account 1:** [l2-step2b-fp16-overflow-diagnostic.ipynb](Champion_Task/l2-step2b-fp16-overflow-diagnostic.ipynb), about 45 min, estimated.
       - It picks the fix by a rule fixed before the run. Run 3 then restarts from a copy of the notebook with that fix in it, built after the result, and the steps below apply to the copy.
       - **The restart must start at step 0.** The failed run pushed `checkpoint-10` to `AbrarAlam/disasterm3-qwen25vl3b-l2/c/checkpoints`, and its adapter learned nothing. Step 2's Cell 2 resumes from the latest checkpoint in that folder, which would skip the first 2,560 examples and keep the failed run's step count. *(19 Nov: settled by deleting it on Hugging Face, step 0 above, so the notebook keeps its folders.)*
       - (b) trains the same way, so it waits for the fix too.
       1. Sign in as account 1. **Create → New Notebook → File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\l2-step2b-fp16-overflow-diagnostic.ipynb`, then **Import**.
       2. **Settings:** GPU **T4 x2** (the fp32 reference runs on the second T4), Internet **On**. No secret needed: the 3B's repository is public.
       3. **+ Add Input:** the same three as run 3 (c): `disasterm3-mirror` (the dataset by *abrarmohammedtanzim*), and the outputs of `l2-step1-new-teacher` and `l2-step1c-options-rerun`.
       4. **Smoke test:** in `# ── Cell 2`, set `SMOKE_TEST = True`, then **Run All** (about 10 min). Check:
          - Cell 1: versions with `transformers` 5.x, then `GPUs: ['Tesla T4', 'Tesla T4']`;
          - Cell 3: `✓ Data step in N s` (a minute or two, not 33), `✓ Data, option (c): 53,838 examples`, `✓ Longest example: 1,852 tokens`, and `✓ Sample: 18 examples`;
          - Cell 4: `✓ Helpers ready and checked on toy modules`;
          - Cells 5 to 8: the scan's line, the table of fixes, `✓ The fix by the rule: …`, two learning steps, and `✓ Wrote README.md …`.

          A red error: stop and send me a screenshot.
       5. Set `SMOKE_TEST = False`. **Save Version → Save & Run All (Commit) → Save.** Stop the editor session.
       6. When it's finished: download the version's `L2S2b` folder so that `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\L2-step2-results\fp16-diagnostic\L2S2b\README.md` exists. Save the run notebook over `Champion_Task\l2-step2b-fp16-overflow-diagnostic.ipynb`, and tell me "L2 step 2b done".
     1. Sign in as account 3 for (b), or account 1 for (c). **Create → New Notebook → File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\l2-step2-train-3b.ipynb`, then **Import**.
     2. **Settings:** GPU **T4 x2** (one training process per T4), Internet **On**. **Add-ons → Secrets:** turn on `HF_TOKEN` (AbrarAlam, with **write** access: checkpoints go to the private repo `AbrarAlam/disasterm3-qwen25vl3b-l2`). If Cell 2 stops on a permission error (403), that account's token is read-only: change the secret's value to a write token.
     3. **+ Add Input:** search `disasterm3-mirror`, click **+** on the dataset by *abrarmohammedtanzim*. Then, from **Your Work**:
        - for (b): `l2-step1b-soft-labels` (run 1's complete version);
        - for (c): `l2-step1-new-teacher` (L2 step 1's run of 4 Nov) and `l2-step1c-options-rerun` (run 2).
     4. In `# ── Cell 2`, set `MODE = "b"` (account 3) or `MODE = "c"` (account 1), and `SMOKE_TEST = True`. **Run All** (15–25 min with the 7.5 GB download). Check:
        - Cell 1: a line of versions with `transformers` 5.x, then `GPUs: ['Tesla T4', 'Tesla T4']`;
        - Cell 2: `✓ L2 step 2, option (b)  [SMOKE TEST]: config written and pushed` (or option (c)), then `Starting fresh`;
        - Cell 4, for (b): `✓ Data, option (b): 53,032 examples … soft labels for 38,271; SMOKE TEST: 16 of them`; for (c): `✓ Data, option (c): … {'train': 53032, 'options': N} … the new 7B's checked answers in 1,079 (772 worded unlike the label)`, where N is run 2's kept count;
        - Cell 4, then: `✓ Model: 4-bit on 2 process(es); LoRA on 252 projections (36 layers)`, about 120 million parameters, `vision tower untouched`; `✓ Longest example: … loss self-checks passed`; and `✓ Step 2 of 2 (complete)`;
        - Cell 5: the losses (about 0.4–1.2 is normal; above 3 means misaligned labels), the peak memory (under about 14 GB) and the projected hours.

        A red error: stop and send me a screenshot. Otherwise send me Cell 5's printout.
     5. Set `SMOKE_TEST = False` (keep `MODE`). **Save Version → Save & Run All (Commit) → Save.** Stop the editor session.
     6. After 10.5 h of training it saves, pushes a checkpoint and stops, and Cell 5 says `not complete`. Open the notebook (**Your Work → l2-step2-train-3b → Edit**) and commit again as in step 5, changing nothing: Cell 2 restores the latest checkpoint from Hugging Face.
     7. When Cell 5 says `complete`, the finished adapter is on Hugging Face under `b/final` or `c/final`. From the version's **Output**, download the `L2S2-b` (or `L2S2-c`) folder **without its `checkpoints` folder** (up to about 1.4 GB, already on Hugging Face), so that `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\L2-step2-results\b\L2S2-b\README.md` (or `...\c\L2S2-c\README.md`) exists. Save the run notebook as `Champion_Task\l2-step2-train-3b-b.ipynb` (or `-c.ipynb`); the built `l2-step2-train-3b.ipynb` stays as it is. Tell me "L2 run 3 (b) done" or "(c) done".
  4. **Run 4: the held-out choice, on account 2 (`abrar2222864642`), once both trainings are complete.** About 1–1.5 h, estimated.
     1. Sign in as account 2. **Create → New Notebook → File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\l2-step3-heldout-select.ipynb`, then **Import**.
     2. **Settings:** GPU **T4 x2** (one is used), Internet **On**. **Add-ons → Secrets:** turn on `HF_TOKEN` (the adapters are in a private repo; read access is enough).
     3. **+ Add Input:** search `disasterm3-mirror`, click **+** on the dataset by *abrarmohammedtanzim*.
     4. **Smoke test:** in `# ── Cell 2`, set `SMOKE_TEST = True`, then **Run All** (about 15 min). If Cell 1 says `torchao is still installed`: **Run → Restart & clear cell outputs**, then **Run All** again. Check:
        - Cell 1: `torchao: not installed`;
        - Cell 2: `✓ L2 step 3  [SMOKE TEST]: models ('base', 'b', 'c')`;
        - Cell 3: `✓ 12 held-out questions`, 2 per task;
        - Cell 4: `✓ base: 12 answers`, `✓ b: …`, `✓ c: …`, each with its first answers, which should be letters such as `'B'`;
        - Cell 5: a table of scores, then `SMOKE TEST, no verdict.`;
        - Cell 6: `✓ Wrote /kaggle/working/L2S3`.

        A red error: stop and send me a screenshot.
     5. Set `SMOKE_TEST = False`. **Save Version → Save & Run All (Commit) → Save.** Stop the editor session.
     6. When it's finished, Cell 5 ends with `Winner: (b)` or `Winner: (c)` and the reason. Download the version's `L2S3` folder so that `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\L2-step3-results\L2S3\README.md` exists, save the run notebook over `Champion_Task\l2-step3-heldout-select.ipynb`, and tell me "L2 run 4 done".
  5. **Run 5: the winner on the benchmark, on account 2, after run 4.** About 2–3 h, estimated.
     1. On account 2: **Create → New Notebook → File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\l2-step4-winner-benchmark.ipynb`, then **Import**.
     2. **Settings:** GPU **T4 x2** (one is used), Internet **On**. **Add-ons → Secrets:** turn on `HF_TOKEN`.
     3. **+ Add Input:** search `disasterm3-bench-mirror-v2`, click **+** on the dataset by *redwannewaz*. From **Your Work:** `l2-step3-heldout-select` (run 4's version; its `selection.json` names the winner).
     4. **Smoke test:** in `# ── Cell 2`, set `SMOKE_TEST = True`, then **Run All** (about 10 min); the same torchao restart as run 4 if Cell 1 asks for it. Check:
        - Cell 2: `✓ L2 step 4  [SMOKE TEST]: the winner is (b)` or `(c)`, with run 4's reason;
        - Cell 3: `✓ 10,675 optical questions {'BDC': 3583, 'DSR': 2007, 'BBR': 2006, 'DRE': 1868, 'ORR': 858, 'DTR': 353}; 0 with an image missing`;
        - Cell 4: `0 already answered; 30 to do`, then `All answered`;
        - Cell 5: a table with the 3B's and the 7B's columns, a building-counting line, and `✓ Wrote /kaggle/working/L2S4`.

        A red error: stop and send me a screenshot.
     5. Set `SMOKE_TEST = False`. **Save Version → Save & Run All (Commit) → Save.** Stop the editor session. It stops cleanly at 11 h; if Cell 5 then says `not complete`, attach that version's output (**+ Add Input → Your Work →** `l2-step4-winner-benchmark`) and commit again.
     6. When it's finished: download the version's `L2S4` folder so that `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\L2-step4-results\L2S4\README.md` exists, save the run notebook over `Champion_Task\l2-step4-winner-benchmark.ipynb`, and tell me "L2 run 5 done". I'll then score E5's clean set from its `per_question.csv`.
- **Still open from 28 Oct, O1:** report it as met on clean data on the mean of three grader seeds, narrowly (0.3065). More seeds aren't recommended: adding them until one passes would bend the rule fixed before the run.
- **Done 4 Nov: L2 step 1 again, teacher answers from the new 7B** ([l2-step1-new-teacher.ipynb](Champion_Task/l2-step1-new-teacher.ipynb)). The steps below stay as the record of how it ran.
  - **What and why:** L0 kept the new 7B on 28 Oct, so it becomes the 3B's teacher. The notebook asks it the first run's training questions (minus road counting, 3,265) at full size, greedy, with the plain training prompt, and keeps only answers that match their label.
  - **Expectation, fixed before the run:** more kept answers for disaster type (first run 89.4%) and relational reasoning (13.3%), partly from memory, since L0's top-up trained on these entries again; building counting, bearing bodies and land use within about 3 points of 15.6%, 42.7% and 50.9%; at least the first run's 1,085 kept in all.
  - **Steps:**
    1. Sign in as account 1 (`abrarmohammedtanzim`). **Create → New Notebook → File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\l2-step1-new-teacher.ipynb`, then **Import**.
    2. **Session options:** GPU **T4 x2**, Internet **On**.
    3. **Input → + Add Input:** `abrarmohammedtanzim/disasterm3-mirror`.
    4. No secret is needed: the new 7B's repo is public (`HF_TOKEN` only speeds up the 16 GB download).
    5. **Smoke test:** in the cell starting `# ── Cell 2: Configuration`, set `SMOKE_TEST = True`, then **Run → Run All** (15–20 min with the download). Check:
       - Cell 3: `full size checked (1036 px)`;
       - Cell 4: `Same entries as the first run: 4,000 drawn with seed 42 from 40,233 checkable entries; 735 road-counting entries left out` and `self-checks passed`;
       - Cell 5: three answers, each one sentence, some matching their label;
       - Cell 6: a table by task, then `✓ Wrote /kaggle/working/L2S1-new-teacher`.

       Any red error: stop and send me a screenshot.
    6. Set `SMOKE_TEST = False`. **Save Version → Save & Run All (Commit) → Save.** Stop the editor session. About 5.5 h; it stops cleanly at 11 h.
    7. When it's finished:
       - **Output:** download the `L2S1-new-teacher` folder so that `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\L2-step1-results\new-teacher\L2S1-new-teacher\README.md` exists.
       - Save the run notebook over `Champion_Task\l2-step1-new-teacher.ipynb`.
       - Tell me "L2 step 1 done".
- **Feedback for your teammates (their 27 Oct pushes, checked 28 Oct; details in the ledger, §9):**
  - **Ridita:** the guideline search passed its retrieval test (27 of 30, recounted), the Kaggle run with the internet off is real, and the DisasTeller copy is offline by default. Next: T2 steps 1–3 (local LLM and image tools). Ask her to git-ignore `local_chroma_db/` (it changes on every search). The guideline licences are parked by you (28 Oct).
  - **Aryan:** three corrections for v4.
    1. The U-Net row is a copy of the image-only file; the real U-Net number is v2's 23.96%.
    2. His criterion 2, as written before the run, fails (the intervals overlap); a paired test shows R11 ahead (p = 0.01). He should report both instead of switching the comparison after the run.
    3. R11's table alone (the option nearest R11's count) scores 37.0% on his 1,701 questions, 10 points above the VLM given that count (27.0%). That reverses his conclusion: counts should skip the VLM.
    - Also: his subset isn't O2's measure (34.2% includes intact questions); E5's duplicate check is done (36 of his questions; nothing moves by more than 0.4); the TEOChat blockquote's second sentence isn't from the paper as far as our notes go.
    - **4 Nov: his new `BDC-v3-results/` and `BDC-v4-results/` are the same runs refiled, and none of the three corrections is in.** New and rechecked: on 66 questions shared with H2, H2 is right on 26, R11's counts in the prompt on 20, the image alone on 10. Reminder drafted (below).
  - **Ridita, 4 Nov: T2 steps 1–3 built.** DisasTeller's agents and image tools now call our new 7B through local vLLM, with a network log and five pass rules fixed before any run. A pretend-server laptop run passed; Kaggle practice run 1 stopped on a file path (fixed); practice run 2 and the internet-off proof run are next. `local_chroma_db/` is git-ignored as asked. Her README asks you to confirm the model: it's the right one.
  - **Drafted 4 Nov, to send:**
    - **Aryan:** "Thanks for filing v3 and v4 with READMEs. The three corrections from my last review aren't in yet, so the v4 README still says things the data don't support. 1) The v4 U-Net file (bdc_ft_unet-B1cls_image.csv) is byte-identical to bdc_ft_image_only.csv, so the v4 U-Net row is really the image-only result; drop it and cite v3's 23.96% as the U-Net number. 2) Criterion 2 as you wrote it before the run (non-overlapping Wilson intervals against 23.96%) fails: 27.04% [25.0–29.2] overlaps [22.0–26.0]. Report that as a fail, and add the paired test as a separate result (R11 ahead, 230 against 177 questions, p = 0.01) instead of switching to the 500-question subset afterwards. 3) 32.96% isn't the table's upper bound on your questions: it's H2's score on all optical counting questions, intact included. On your 1,701 questions, answering with the option nearest R11's own count scores 37.0%, ten points above the VLM given that count (27.0%). So the conclusion is that counts should go straight from the table to the answer; your new 66-question comparison with H2 (26 against 20) points the same way."
    - **Ridita:** "Yes, AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-mergedFP is the right model: it's the 7B we kept on 28 Oct after the full-size top-up. The T2 build reads well: the localhost-only guard, the network log, and pass rules fixed before any run are exactly what the proof needs. Go ahead with practice run 2, then the internet-off proof run, and download both outputs into results/ unchanged. If the 7B breaks CrewAI's tool format or loops, write down what happened before choosing the fixed-flow fallback. Thanks for git-ignoring local_chroma_db/."
  - **Tamanna:** the rebuild is honest and clean (validation tiles, none leaked; committed runs; no hints in the prompts). The demo shows the fine-tuned 7B calling all 30 buildings Intact, and its one-word class contradicting its own EMS-98 grade on half the crops. For Part B: score against the true validation buildings and compare with R16c's grader (F1 0.754) on the same buildings, and mark the building in each crop. Her audit response still quotes an AI prompt (line 250); your call.
    - **29 Oct: Tamanna asked whether to start Part B; go-ahead drafted.** Setup: true validation buildings from the ground-truth mask (none of E5's 40 pairs), equal numbers per class (about 20 each), the building marked in its crop, the new 7B (`l0s2-mergedFP`) and the base 7B, scored by per-class recall against R16c step 5b's grader on the buildings it graded (Intact 0.94, Damaged 0.67, Destroyed 0.70). Details in the ledger, §9.
    - **Part B done (pushed 2 Nov, checked 3 Nov): neither 7B grades better than our grader.** On 300 true validation buildings (100 per class, none from the 40 duplicated pairs), the grader is right on 212, the new fine-tuned 7B on 100 and the base 7B on 99 (exact McNemar, both p < 1e-18). The fine-tuned 7B answers Intact for 298 of 300, and the base 7B never answers Destroyed. The grader's saved weights regraded all 25,594 validation buildings with 2 differences. Checked: committed run, 10 cells without errors, every table recomputed from `part_b_answers.csv`, no sampled image in E5's list, no AI traces (the line-250 prompt quote is gone).
- **CSE499B 5th class (Wed 28 Oct): two deliverables ready.**
  - **Regular progress report, update 2:** [others/CSE499B_update_2.pdf](../others/CSE499B_update_2.pdf); its `.tex` source stays on Abrar's PC (git ignores `.tex` files under `others/`).
    - Format: update 1's (2 pages, compiled with MiKTeX).
    - Content: the period since 14 Oct, with the leak and the clean-data scores stated, one section per member.
    - **Pushed 28 Oct** (`bd934391b`). **To do:** print it double-sided (no top page, no spiral binding).
  - **Literature review presentation:** the deck "CSE499B Literature Review" (21 slides) is a private web deck for now.
    - It follows the faculty's brief: one slide per paper (16 papers), no per-member attribution, the Group 5 footer on every slide.
    - **Exported and pushed 28 Oct** as `others/CSE499B_Literature_Review.pptx` (`bd934391b`). Its properties and text were checked for tool traces first: none.
  - **Faux versions (28 Oct): your part covers Phase A only (E1, E2, D5/D5b, E3), and the rest of it is held for next week. The four teammates' sections are kept word for word from update 2, since each presents their own part.** The originals above are unchanged.
    - [others/CSE499B_update_2_faux.pdf](../others/CSE499B_update_2_faux.pdf) (its `.tex` stays on Abrar's PC): 2 pages, a results table (test, question, result, decision), terms explained where they first appear, every number in your part checked against the Phase A briefing page.
    - `others/CSE499B_Literature_Review_faux.pptx`: 11 slides, keeping the six papers behind those tests (DisasterM3, BRIGHT, SAM 3, BDAChat, EfficientSAM3, TEOChat), with the overview, synthesis and references cut to match. Both checked for tool traces: none.
    - **Pushed 28 Oct** (`19074e219`). The faux .tex stays local, like update 2's: `.gitignore` ignores every .tex under `others/`.
  - **Next week (6th class):** the proposed solution report (printed and PDF).
    - **Drafted 3 Nov:** [others/CSE499B_Proposed_Solution.pdf](../others/CSE499B_Proposed_Solution.pdf) (1 page: problem, the five-part design, implementation, evaluation against the review's targets, expected outcome) and [others/CSE499B_update_3.pdf](../others/CSE499B_update_3.pdf) (2 pages: the results held back from the Phase A update, plus Ridita's, Aryan's and Tamanna's newest work). Their .tex sources stay local (`.gitignore`). Noman's update 3 section restates H2b's decision, since nothing new was pushed after 23 Oct. No tool traces in either.
- **Done 27–28 Oct: the new 7B's six tasks and the verdict (kept; the table is at the top of this file).** The steps below stay as the record of how they ran.
  - **What and why:** L0 step 2's keep rule (fixed 19 Oct): keep the new 7B only if disaster type (DTR) and relational reasoning (ORR) rise, and no other task drops by more than 1 point, against the old 7B at full size. It will be judged on all questions and on E5's clean ones.
  - **Expectation, fixed before the run:** DTR and ORR rise by about 1–4 points; the other four stay within about a point.
  - **How:** the same notebook that scored the old 7B ([l0-step2-full-size-rescore.ipynb](Champion_Task/l0-step2-full-size-rescore.ipynb)), with `MODEL = "new"`, in its own two parts. Both parts ask the 10,675 optical questions at full size with greedy decoding.
  - **Part A on account 4 (Tamanna's), about 8.6 h:**
    1. Sign in as Tamanna's account. If Kaggle asks for it, finish phone verification (**Settings → Phone verification**); GPU and internet need it.
    2. **Create → New Notebook → File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\l0-step2-full-size-rescore.ipynb`, then **Import**.
    3. **Session options:** GPU **T4 x2** (the 7B needs both), Internet **On**.
    4. **Input → + Add Input:** `disasterm3-bench-mirror-v2` (by redwannewaz). If it doesn't show up, it's private: on account 3, open the dataset's **Settings → Sharing** and add Tamanna's account.
    5. No secret is needed: the merged 7B's repo is public, so don't put the write token on this account.
    6. In the cell starting `# ── Cell 2: Configuration`, set `MODEL = "new"`, `RUN_TASKS = ["BDC", "BBR"]` and `SMOKE_TEST = True`. **Run → Run All**, about 15 min with the 16 GB download. Check:
       - Cell 1: `GPUs: ['Tesla T4', 'Tesla T4']`;
       - Cell 2: `✓ L0 step 2  [SMOKE TEST]: model 'new' (AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-mergedFP)`;
       - Cell 4: `✓ Model 'new' loaded … full size checked (1036 px)`;
       - Cell 5: `✓ All questions answered`;
       - Cell 6: a results table, then `✓ Wrote l0_step2_new_results.csv …`.

       Any red error: stop and send me a screenshot.
    7. Set `SMOKE_TEST = False`. **Save Version → Save & Run All (Commit) → Save.** Stop the editor session. It stops cleanly at 11 h if it runs long.
    8. When it's finished:
       - **Output:** download the `L0S2` folder so that `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\L0-step2-results\new-partA\L0S2\README.md` exists.
       - Save the run notebook as `Champion_Task\l0-step2-full-size-rescore-new-partA.ipynb`.
       - Tell me "new part A done".
  - **Part B on account 2 (abrar2222864642), about 5.2 h:** the same steps, with these differences:
    - account 2 already has the bench mirror and `HF_TOKEN`;
    - in Cell 2 set `MODEL = "new"`, `RUN_TASKS = ["DRE", "DSR", "DTR", "ORR"]`, `SMOKE_TEST = True`, and expect `✓ Wrote l0_step2_new_results.csv …` at the end of the smoke test;
    - then the full run;
    - results to `...\Champion_Task\L0-step2-results\new-partB\L0S2\README.md`, the run notebook saved as `l0-step2-full-size-rescore-new-partB.ipynb`;
    - tell me "new part B done".
  - **Then on your PC:** the verdict from all parts together, against the old 7B's full-size answers, on all questions and on E5's clean ones. Done 28 Oct: kept on all, clean and strict.
- **Done 27 Oct: the merge (item 1) and R16c step 5b (item 2).** Their steps stay as the record of how they ran.
  1. **L0 step 2: the merge** ([l0-step2-merge.ipynb](Champion_Task/l0-step2-merge.ipynb)).
     - **Done 27 Oct (run 2, account 3, 10 min): merged, checked and pushed, as expected below.**
       - Cell 2: checkpoint-28 restored, step 28 of 28, 196 LoRA pairs (88 saved name patterns), last three losses as in session 3b's log.
       - Cell 3: 196 of 729 weight tensors changed, exactly the adapted projections, with no inf or NaN (merge 4.3 min). The new 7B, 7 files and 16.6 GB, is public on Hugging Face, every file at its local size (upload 2.4 min).
       - Faster than the 30–45 min expected. The run notebook's code matches the build cell by cell, and it replaced the output-free copy.
       - Results in [L0-step2-results/merge/](Champion_Task/L0-step2-results/merge/L0S2-merge/README.md). Its README says parts A, B and C; the plan is the two parts above.
     - **What and why:** session 3b finished the training (28 of 28 steps; checkpoint-28 is on Hugging Face). Its merge stopped on `ImportError: Found an incompatible version of torchao`: Kaggle ships torchao 0.10.0, and the upgraded peft checks it only when merging into an fp16 model.
     - **The copy:** a named copy of the training notebook's Cells 1, 2 and 6. It removes torchao, pins peft 0.21.2 (the version that trained the adapter), downloads only checkpoint-28's adapter, merges on the CPU and pushes `AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-mergedFP`.
     - **Checks inside:** exactly the 196 adapted projections change and nothing else; no inf or NaN; every pushed file has its local size. The weight checks run before the push.
     - **Dry run on your PC:** a tiny Qwen2.5-VL with a random adapter and a stand-in Hugging Face.
       - The 14 projections changed and nothing else.
       - The merged weight equals base + 2·B·A to within 3e-5.
       - Only the adapter files were downloaded.
       - An adapter with one projection left at zero was caught, and nothing was pushed.
     - **Expectation, fixed before the run:** 196 tensors change, all of them language-model projections; about 16.6 GB pushed; 30–45 min.
     - **Run 1 (27 Oct, account 3, 35 s): stopped in Cell 2 on a check of mine, not on a fault in the adapter.**
       - Cell 1 worked: peft 0.21.2, torchao gone, 34 GB of RAM, 1,126 GB of free disk.
       - Cell 2 then raised `AssertionError: the adapter targets 88 modules, not 196`.
         - Given more than 20 module names, peft saves the shortest name patterns that pick the same modules: q/k/v/o_proj plus each layer's three MLP names, 4 + 28 × 3 = 88. The adapter still holds one LoRA pair for each of the 196 modules.
         - My dry run's 2-layer model had only 14 targets, under peft's threshold, so it never showed this.
       - Nothing was merged or pushed.
       - Log: [L0-step2-results/merge/run1-stopped-at-cell2/](Champion_Task/L0-step2-results/merge/run1-stopped-at-cell2/l0-step2-merge.log).
     - **Fixed (27 Oct):**
       - Cell 2 now counts the adapter's LoRA pairs (must be 196) instead of the saved name patterns. `merge_check.json` records both numbers.
       - Dry-run again with a 4-layer model, where peft does shorten the names (28 pairs saved as 16 patterns): it merged exactly the 28 projections, and the broken adapter was still stopped before any push.
       - Cell 3's own check (exactly the 196 projections change) was already right.
     - **Run steps (run 2):**
       1. On Kaggle as redwannewaz (account 3), open the merge notebook that stopped. Use **File → Import Notebook → Browse**, pick the fixed `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\l0-step2-merge.ipynb`, then **Import**. This replaces the notebook's cells; its settings and secrets stay.
       2. Check the settings: Accelerator **None**, Internet **On**, **Add-ons → Secrets:** `HF_TOKEN` ticked.
       3. **Save Version → Save & Run All (Commit) → Save.** About 30–45 min.
       4. A good run's log shows:
          - Cell 1: `peft: 0.21.2`, `torchao: not installed`, then the RAM and free-disk line.
          - Cell 2: `✓ checkpoint-28 restored: step 28 of 28; LoRA rank 64, alpha 16, 196 LoRA pairs (88 saved name patterns); last three losses [0.4905, 0.5365, 0.5335]`.
          - Cell 3: `changed 196 (expected 196); outside the targets 0; targets unchanged 0; with inf or NaN 0`, then `✓ Pushed AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-mergedFP (… files, about 16.6 GB) … every file on the Hub has its local size`.
       5. When it's finished:
          - **Output:** download the `L0S2-merge` folder and unzip it so that `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\L0-step2-results\merge\L0S2-merge\README.md` exists.
          - Download the run notebook too, and save it over `Champion_Task\l0-step2-merge.ipynb`.
          - Tell me "merge done".
       6. **Then:** the new 7B's six tasks in the notebook's two parts: A (BDC and BBR, about 8.6 h) on account 4, B (DRE, DSR, DTR and ORR, about 5.2 h) on account 2. Their steps are in the item above.
  2. **R16c step 5b: a third grader seed (44)** ([r16c-step5b-third-grader-seed.ipynb](Champion_Task/r16c-step5b-third-grader-seed.ipynb)).
     - **Done 27 Oct (account 1, 2.3 h): seed 44 scores 0.2982 on the clean pairs, so O1 is met on the three-seed mean only (0.3065), narrowly.** R11 reproduced and the rebuild check said yes. Details at the top of this file.
     - **What and why:** O1 on clean data rests on step 5's SAM 3-only map (0.3161 and 0.3051), and seed 43 clears 0.30 by only 0.005. A third seed tests that before O1 is claimed.
     - **The copy:** step 5's notebook with seed 44 only and its own output folder (`step5b`). Every score is also computed on the 605 clean pairs (E5's 40 listed in Cell 2). The log-probabilities are saved with 6 decimals, and a rebuild check compares the saved rows with the maps' own counts (step 5's seed 43 rebuilt only to within 0.0012).
     - **Dry run on your PC:**
       - Cell 10 on step 5's real per-building data, relabelled as seed 44:
         - R11 reproduces its D4 CSV;
         - "seed 44" gives seed 42's published 0.552 / 0.3347 and its clean 0.5469 / 0.3161;
         - the verdict follows the rule in all three cases;
         - the rebuild matches exactly.
       - Cells 9 and 10 end to end on synthetic images:
         - the clean counts equal a run without the leaked images;
         - the saved rows rebuild the maps exactly.
     - **Expectation, fixed before the run:** seed 44's SAM 3-only map scores about 0.30–0.32 Destroyed IoU on the clean pairs. **O1's verdict:**
       - every seed (42, 43, 44) above 0.52 mIoU and 0.30 Destroyed IoU: met on clean data on three seeds;
       - otherwise, if the three-seed mean passes: met on the mean only, narrowly;
       - otherwise: not met on clean data.
     - **Run steps:**
       1. Sign in as abrarmohammedtanzim (account 1, where E3's and step 4's outputs are). **Create → New Notebook → File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\r16c-step5b-third-grader-seed.ipynb`, then **Import**.
       2. **Session options:** GPU **T4 x2** (one is used), Internet **On**.
       3. **Input → + Add Input:**
          - `disasterm3-mirror` (by abrarmohammedtanzim);
          - **Your Work → `e3-sam3-building-finding`**;
          - **Your Work → `r16c-step4-sam3-training-images`**.
       4. **Add-ons → Secrets:** `HF_TOKEN` ticked (R11's checkpoint is private).
       5. **Smoke test:** in the cell starting `# ── Cell 2: Configuration and inputs`, set `SMOKE_TEST = True`, then **Run → Run All**. If Cell 1 says "RESTART THE KERNEL NOW", do **Run → Restart & clear cell outputs**, then **Run All** again. Cell 3 still builds all 6,443 masks, so allow 15–75 min. Check:
          - Cell 2: `✓ R16c step 5b … [SMOKE TEST] … 2 epochs; seeds (44,)`, then `(645 maps)` and `(5,798 maps)`;
          - Cell 3: `✓ Built 6,443 valid (image, mask) pairs` and `Before-image not found: 0`;
          - Cell 4: `✓ Grader training images: 20; held out: 4; validation: 8`;
          - Cell 7: `✓ Seed 44: kept epoch …`;
          - Cell 10: `The saved rows rebuild the maps' scores: yes`, then `✓ Wrote /kaggle/working/step5b: …`.

          Any red error: stop and send me a screenshot.
       6. Set `SMOKE_TEST = False`. **Save Version → Save & Run All (Commit) → Save.** Stop the editor session. About 2.5–3.5 h.
       7. When it's finished:
          - **Output:** download the `step5b` folder so that `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\R16c-results\step5b\README.md` exists.
          - Save the run notebook over `Champion_Task\r16c-step5b-third-grader-seed.ipynb`.
          - Tell me "step 5b done". I'll check that R11 reproduces and the rebuild check says yes, then read O1's verdict by the rule above.
- **Ridita pushed `audit_outputs/` (commit `74d44059e`, pulled 26 Oct).**
  - Checked: its `val_train_leaks.csv` matches ours; its README is the copy she sent; there are no secrets.
  - Two things for you:
    - **Tool traces in a committed file:** her README's lines 245 and 253–255 quote temporary-folder paths from her PC that name the tool she used. If your rule on tool traces in committed files covers teammates' files too, ask her to remove those paths.
    - The same commit removed the Sphere handbook PDF and git-ignored it (next item).
- **The guideline texts in the public repo (licences checked 28 Oct). Parked by you on 28 Oct: licences of the guideline documents and the literature-review papers aren't a concern while the work is in progress.**
  - **What each document allows:**
    - **Sphere Handbook 2018:** its copyright page says it "may be reproduced without fee for educational purposes … provided that the copyright holder is acknowledged", but "for … posting online … prior written permission must be obtained" (info@spherestandards.org). Its PDF is in the public history (added in `0bf593a13` on 25 Oct, removed on 26 Oct), and 61 sections of its text are in the current files.
    - **EMS-98 (1998):** © Centre Européen de Géodynamique et de Séismologie, Luxembourg, with no reuse grant. Three copies are tracked (`Offline_RAG_KR2/guidelines/`, `disasteller_offline/Guidelines/` and `support/…/DisasTeller/Guidelines/`).
    - **xBD paper (2019):** © Carnegie Mellon University, on arXiv under arXiv's own licence, which lets only arXiv distribute it. Its "unlimited distribution" line is a US defence release marking that points back to the copyright notice.
    - **INSARAG Guidelines 2020 (Vol II Manual B, Vol III) and IWG-SEM v1.0:** no licence or copyright notice in the PDFs or on the publishers' sites, so ordinary copyright applies.
    - All six also sit, as text, in `guideline_chunks.jsonl` and `local_chroma_db/`.
  - **Options:**
    1. **Ask for permission,** Sphere first (a student, non-commercial project is the use most likely to be allowed). Until an answer comes, the texts stay up.
    2. **Take the PDFs and their text out of the current public files.** Keep the search code, a list of official links, and a script that rebuilds the index from copies each user downloads. The Kaggle runs keep the private `offline-rag-kr2` dataset, which already holds the index. Old commits still hold the files.
    3. **Option 2, and remove them from the history** (a rewrite and a force-push): every teammate must clone again, and the commit hashes quoted in these docs change.
    4. **Make the repository private** until a clean public copy is made for the showcase.
  - **Recommended:** option 2 for all six now (the search loses nothing), and for Sphere also option 1 or 3, since its terms name posting online. The 30 research papers in `others/lit review_research papers/` raise the same question; papers under CC BY may be shared, those under arXiv's own licence may not.
- *(Earlier note, kept for the record.)* **The repository is public,** and Ridita's commit added `Offline_RAG_KR2/guidelines/Sphere_Handbook_2018_EN.pdf`, which her own README says needs Sphere's permission to put online. *(26 Oct: her commit `74d44059e` removed it from the current files and git-ignored it. It is still in the history, commit `0bf593a13`.)* Decide whether to purge it from the history. *(27 Oct: the handbook's text is also still in the public repo. `Offline_RAG_KR2/guideline_chunks.jsonl`, which is tracked, holds 61 chunks of it, about 100 KB, for the offline search. If Sphere's permission matters, those chunks need the same decision as the PDF.)*
- **Open offers waiting for your answer** (listed here so none gets lost):
  - a Contributions section for the report;
  - how many hours a week you can give the website (T3's timeline assumes about 3 weeks part-time);
  - continue the task-by-task walkthrough for your supervisor update (E1 to E3 are done; H1 V1 next);
  - CraftX: record it in Paper_Audit and delete its saved page;
  - Noman as an extra GPU account (paused by you, 22 Oct).

- **Final showcase: about 15 Dec** (tentative, given 24 Oct), about 7 weeks away.
- **Order agreed 24 Oct:** T2, T3, L0 and L2 before any work on Layers 2–4; the 3D damage city goes into T3's website. H2c follows L2. Layer 3: decide in mid-November.
- **H2b is done (23 Oct):** no model passes, so the system ships fixed queries only (the rule fixed 22 Oct). Say if you want a follow-up: a menu of fixed question templates, or question–SQL pairs in L2's training. Either one needs a new question bank for its test.

GPU now (27 Oct): four accounts.
- **Account 4 joined on 27 Oct:** Tamanna's Kaggle account, with 28.5 GPU hours.
  - **Before its first run it needs:**
    - the `HF_TOKEN` secret (AbrarAlam), for the private model repos;
    - access to the datasets `abrarmohammedtanzim/disasterm3-mirror` and `redwannewaz/disasterm3-bench-mirror-v2` (attach them by name; if they're private, share them with the account first);
    - a phone-verified account, which Kaggle requires for GPU and internet.
  - It can't run step 5b, which reads account 1's own notebook outputs (E3, step 4).
- This week so far: **account 1** (`abrarmohammedtanzim`) 3.8 h for R16c step 5; **account 2** (`abrar2222864642`) about 1.5 h for E5 (step 1 used no GPU); **account 3** (`redwannewaz`) 2.0 h for L0 session 3b, plus a 35 s CPU session for the merge's first run.
- **Now (28 Oct):** all four accounts are free. Step 5b used 2.3 h of account 1, and the new 7B's parts A and B used 7.8 h and 5.9 h.
- **Next,** on your go: L2 step 1 again with the new teacher (about 2 h), then L2's 3B distillation (about 28 h), on account 4's remaining hours and the others'.
- *(The plan below, from 20 Oct, is kept for the record.)*
- Kaggle offers T4s only in pairs ("GPU T4 x2"). The R16c notebooks use one of the two, and the quota counts session hours either way.
- Account 3 needs the `HF_TOKEN` secret (AbrarAlam, write access) and the benchmark mirror `redwannewaz/disasterm3-bench-mirror-v2`.

0. **R11s7 is done** (20 Oct, account 2): results in [R11s7-results/](Champion_Task/R11s7-results/d4_R11s7/D4_R11s7.csv), checked (see R11s7's row below).
1. **R16c on account 1: steps 4, 5 and 3** (decided 20 Oct; renumbered the same day: step 3 was 2b, step 4 was 3a, step 5 was 3b). Steps 1 and 2 are done (results in R16c's row below). Account 1 has 8 h 46 min.
   - **Expectation, fixed before the runs:**
     - Step 5 replaces step 2 only if its SAM 3 + R11's pieces map beats step 2's on both seeds by the keep margin: Destroyed IoU up by more than 0.013, mIoU down by at most 0.005. Also checked: whether xBD recovers without losing Turkey.
     - Step 3: SAM 3 + R11s7's pieces passes the O1 gate and the keep rule (against R11s7 with TTA) on both grader seeds, within about 0.01 of step 2. If it fails on either seed, O1 stays at one U-Net seed.
   - **Run 1, done 20 Oct (4.6 h): R16c step 4, SAM 3 on the training images** ([r16c-step4-sam3-training-images.ipynb](Champion_Task/r16c-step4-sam3-training-images.ipynb), about 3.5–4 h)
     1. Sign in to Kaggle with account 1 (AbrarAlam; its Hugging Face token is approved for `facebook/sam3`).
     2. Left menu: **Create → New Notebook**. In the editor: **File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\r16c-step4-sam3-training-images.ipynb`, then **Import**.
     3. Right panel, **Session options**: Accelerator **GPU T4 x2**, Internet **On**.
     4. Right panel, **Input**: check that `disasterm3-mirror` (by abrarmohammedtanzim) is listed. If not: **+ Add Input**, search `disasterm3-mirror`, click **+**.
     5. Right panel, **Add-ons → Secrets**: turn on `HF_TOKEN`.
     6. In the cell starting with `# ── Cell 2: Configuration`, change `SMOKE_TEST = False` to `SMOKE_TEST = True`.
     7. Top menu: **Run → Run All**. Wait a few minutes (the install, then 8 images). Check:
        - Cell 1: `✓ SAM 3 installed (commit 7f473cf)`;
        - Cell 2: `✓ R16c step 4  [SMOKE TEST]: SAM 3 'building' on the training before-images`;
        - Cell 4: `Training images: 8 ... before-images found: 8`;
        - Cell 6: `✓ All training images done ... 8 of 8 maps`;
        - Cell 7: a one-row table with `sec_per_image` around 2 and `building_iou` around 0.5–0.7.

        Any red error: stop and send me a screenshot.
     8. In Cell 2, set `SMOKE_TEST = False` again.
     9. Top right: **Save Version**, choose **Save & Run All (Commit)**, then **Save**.
     10. Stop the editor session (the power button next to "Session") so it doesn't use GPU hours. The committed run carries on by itself.
     11. When Kaggle says "Your notebook finished": open the notebook, go to **Output**, and download `step4/README.md`, `step4/config.json` and `step4/summary.csv` into `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\R16c-results\step4\`. Don't download the `masks` folder; step 5 reads it on Kaggle.
     12. If that README says "Not complete yet" (it hit the 11-hour limit), tell me before step 5.
   - **Run 2, running since about 12:10, 20 Oct: R16c step 5, the grader trained on SAM 3's outlines** ([r16c-step5-grader-on-sam3-outlines.ipynb](Champion_Task/r16c-step5-grader-on-sam3-outlines.ipynb), about 1.5–2 h)
     1. Kaggle account 1: **Create → New Notebook → File → Import Notebook**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\r16c-step5-grader-on-sam3-outlines.ipynb`, then **Import**.
     2. **Session options**: GPU **T4 x2**, Internet **On**.
     3. **Input**: check that `disasterm3-mirror` is listed (if not: **+ Add Input**, search `disasterm3-mirror`, click **+** on the dataset by *abrarmohammedtanzim*). Then add two notebook outputs:
        - **+ Add Input → Your Work → Notebooks**: `e3-sam3-building-finding`, click **+**;
        - **+ Add Input → Your Work → Notebooks**: `r16c-step4-sam3-training-images` (run 1), click **+**.
     4. **Add-ons → Secrets**: turn on `HF_TOKEN` (R11's checkpoint is in the private repo `AbrarAlam/disasterm3-d4-R11`).
     5. In the cell starting with `# ── Cell 2: Configuration and inputs`, change `SMOKE_TEST = False` to `SMOKE_TEST = True`.
     6. **Run → Run All** (about 10–15 minutes). If Cell 1 says "RESTART THE KERNEL NOW": **Run → Restart & clear cell outputs**, then **Run All** again. Check:
        - Cell 2: `✓ R16c step 5, grader trained on SAM 3 outlines  [SMOKE TEST]: labels ['Intact', 'Damaged', 'Destroyed', 'None']`, then `Finding (SAM 3): ... (645 maps)` and `SAM 3 on the training images: ... (5,798 maps)`;
        - the cell starting `# ── Cell 4: Validation split`: `Grader training images: 20; held out: 4; validation: 8`;
        - the cell starting `# ── Cell 5: Crop helpers`: `✓ Crop helpers ready (self-checks passed)`;
        - the cell starting `# ── Cell 7: The grading`: two `Seed 42 | ep ...` lines, then `✓ Seed 42: kept epoch ...`;
        - the cell starting `# ── Cell 10: Results`: `Replaces step 2 ...: n/a (smoke test)`, then `✓ Wrote /kaggle/working/step5: ...`.
     7. In Cell 2, set `SMOKE_TEST = False` again.
     8. **Save Version → Save & Run All (Commit) → Save**. Then stop the editor session (power button).
     9. When it's finished: **Output**, download the whole `step5` folder, so that `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\R16c-results\step5\README.md` exists. It includes two grader files of about 46 MB each.
   - **Run 3, after step 5: R16c step 3, step 2's graders with R11s7's pieces** ([r16c-step3-r11s7-pieces.ipynb](Champion_Task/r16c-step3-r11s7-pieces.ipynb), about 20–30 min, no training)
     1. R11s7 has finished (20 Oct). Its model is in `AbrarAlam/disasterm3-d4-R11s7`, which this notebook downloads.
     2. Kaggle account 1: **Create → New Notebook → File → Import Notebook**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\r16c-step3-r11s7-pieces.ipynb`, then **Import**.
     3. **Session options**: GPU **T4 x2**, Internet **On**.
     4. **Input**: check that `disasterm3-mirror` is listed (if not: **+ Add Input**, search `disasterm3-mirror`, click **+** on the dataset by *abrarmohammedtanzim*). Then:
        - **+ Add Input → Your Work → Notebooks**: `e3-sam3-building-finding`, click **+**;
        - **+ Add Input → Your Work → Notebooks**: `r16c-step2-stronger-grader`, click **+** (its output folder `R16c-truth` holds step 2's graders).
     5. **Add-ons → Secrets**: turn on `HF_TOKEN`.
     6. In the cell starting with `# ── Cell 2: Configuration and inputs`, make two changes:
        - the line `EXPECTED_UNET = None` → `EXPECTED_UNET = {"std": (0.5867, 0.2869), "tta": (0.5913, 0.2928)}` (R11s7's own scores from `D4_R11s7.csv`; keep the comment after it if you like);
        - `SMOKE_TEST = False` → `SMOKE_TEST = True`.

        Then **Run → Run All** (a few minutes). If Cell 1 says "RESTART THE KERNEL NOW": **Run → Restart & clear cell outputs**, then **Run → Run All** again. Check:
        - Cell 2: `✓ R16c step 3  [SMOKE TEST]: step 2's graders (seeds (42, 43)) with R11s7's pieces`, a `Graders and biases: .../R16c-truth` line, and a `U-Net R11s7: ...` line;
        - the cell starting `# ── Cell 4: The validation split`: `✓ Validation: 8 images`;
        - the cell starting `# ── Cell 6: Step 2's two graders`: `✓ Graders loaded: seed 42 (epoch 6, ...), seed 43 (epoch 6, ...)`;
        - the cell starting `# ── Cell 9: Results`: ends with `✓ Wrote /kaggle/working/step3: ...`.
     7. In Cell 2, set `SMOKE_TEST = False`. **Save Version → Save & Run All (Commit) → Save**. Stop the editor session.
     8. When it's finished: **Output**, download the whole `step3` folder, so that `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\R16c-results\step3\README.md` exists.
     9. I then check its two sanity lines: `The graders ... reproduced: yes`, and its R11s7 rows against `D4_R11s7.csv` from item 0.
2. **L0 step 2 (decided 19 Oct):** a short extra training of our adapter on disaster type and relational at full size (1036 px), with an equal replay sample of the other tasks, about 7,000 samples.
   - Then both models are scored at full size on every optical question (10,675), for the full like-for-like table.
   - **First, the old 7B's re-score of the other four tasks at full size:** [l0-step2-full-size-rescore.ipynb](Champion_Task/l0-step2-full-size-rescore.ipynb), a copy of L0 step 1's notebook with H1 V2's prompts for the four tasks. It was dry-run on your PC with the real benchmark file and a stand-in model: 10,675 optical questions as in H1 V2, nothing asked twice when continuing, and the scoring checked by hand.
     - **Expectation, fixed before the run:** no decision hangs on it; it's the baseline. The four tasks should move by a few points at most from 512 px. Counting (32.0% at 512 px) has the most to gain; above 34.2% the counting half of KR2 is met.
     - **Done 20 Oct:** part A on account 3 (8.6 h), part B on account 2 (4.1 h). Results and the full-size baseline are at the top of this file. The steps below are kept as the record of how they ran.
     - **Part A, account 3** (`["BDC", "BBR"]`, 5,589 questions, about 7.5 h):
       1. Sign in to Kaggle with account 3.
       2. Left menu: **Create → New Notebook**. In the editor: **File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\l0-step2-full-size-rescore.ipynb`, then **Import**.
       3. Right panel, **Session options**: Accelerator **GPU T4 x2**, Internet **On**.
       4. Right panel, **Input → + Add Input**: search `disasterm3-bench-mirror-v2`, click **+** on the dataset by *redwannewaz*. If it doesn't show up, the dataset is private: ask redwannewaz to share it with account 3.
       5. No secret is needed: the old model's repo is public.
       6. In the cell starting with `# ── Cell 2: Configuration`, check that it says `MODEL = "old"` and `RUN_TASKS = ["BDC", "BBR"]`. Change `SMOKE_TEST = False` to `SMOKE_TEST = True`.
       7. **Run → Run All**. Wait about 15 minutes (the 16 GB model downloads first). Check:
          - Cell 1: `GPUs: ['Tesla T4', 'Tesla T4']`;
          - Cell 2: `This part: ['BDC', 'BBR'], 20 questions` and `Images found: N of N`, with both numbers equal;
          - Cell 3: `Prompts ready (self-checks passed)`;
          - Cell 4: a `BDC: truth … | answer …` line, a `BBR: …` line, then `full size checked (1036 px)`;
          - Cell 5: `All questions answered`;
          - Cell 6: a table with `answered` = 10 for BBR and for BDC.

          Any red error: stop and send me a screenshot.
       8. In Cell 2, set `SMOKE_TEST = False` again.
       9. Top right: **Save Version**, choose **Save & Run All (Commit)**, then **Save**.
       10. Stop the editor session (power button next to "Session"). The committed run carries on by itself.
       11. When Kaggle says "Your notebook finished": **Output**, download the `L0S2` folder, and unzip it so that this file exists: `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\L0-step2-results\old-partA\L0S2\README.md`.
       12. Tell me "part A done".
     - **Part B, account 2** (`["DRE", "DSR"]`, 3,875 questions, about 4 h; R11s7 has finished):
       1. Check that no other session is running on account 2 (R11s7 finished on 20 Oct).
       2. Sign in to Kaggle with account 2. **Create → New Notebook → File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\l0-step2-full-size-rescore.ipynb`, then **Import**.
       3. **Session options**: Accelerator **GPU T4 x2**, Internet **On**.
       4. **Input → + Add Input**: search `disasterm3-bench-mirror-v2`, click **+** on the dataset by *redwannewaz*.
       5. No secret is needed.
       6. In the cell starting with `# ── Cell 2: Configuration`, make two changes:
          - `RUN_TASKS = ["BDC", "BBR"]` → `RUN_TASKS = ["DRE", "DSR"]`;
          - `SMOKE_TEST = False` → `SMOKE_TEST = True`.

          Leave `MODEL = "old"` as it is.
       7. **Run → Run All** (about 15 minutes). Check:
          - Cell 2: `This part: ['DRE', 'DSR'], 20 questions` and `Images found: N of N`, with both numbers equal;
          - Cell 3: `Prompts ready (self-checks passed)`;
          - Cell 4: a `DRE: truth … | answer …` line, a `DSR: …` line, then `full size checked (1036 px)`;
          - Cell 5: `All questions answered`;
          - Cell 6: a table with `answered` = 10 for DRE and for DSR.
       8. In Cell 2, set `SMOKE_TEST = False` again. Keep `RUN_TASKS = ["DRE", "DSR"]`.
       9. **Save Version → Save & Run All (Commit) → Save**. Stop the editor session.
       10. When it's finished: **Output**, download `L0S2`, and unzip it so that this file exists: `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\L0-step2-results\old-partB\L0S2\README.md`.
       11. Tell me "part B done".
     - The two parts and L0 step 1's answers are then scored together on your PC.
   - **Then the top-up training:** [l0-step2-topup-training.ipynb](Champion_Task/l0-step2-topup-training.ipynb), the original recipe on today's Kaggle libraries.
     - Data: DTR and ORR plus an equal replay of the other tasks, at full size: 7,018 examples, about 28 steps of 256.
     - A technical change: the old adapter's saved layer pattern matches nothing in transformers 5, so a new adapter is trained on our merged 7B (the same starting model) and merged into it at the end.
     - Its logic was checked on your PC on the real manifest.
     - **Expectation, fixed before the run:** DTR and ORR rise by about 1–4 points; the other tasks stay within about a point.
     - **Smoke test, account 3, running since about 12:10, 20 Oct** (about 25 min). It measures the hours the full run needs.
       1. Kaggle account 3: **Create → New Notebook → File → Import Notebook → Browse**, pick `D:\CSE499AB_project\Essential_task_delegation\Champion_Task\l0-step2-topup-training.ipynb`, then **Import**.
       2. **Session options**: Accelerator **GPU T4 x2**, Internet **On**.
       3. **Input → + Add Input**: search `disasterm3-mirror`, click **+** on the dataset by *abrarmohammedtanzim*.
       4. **Add-ons → Secrets → + Add Secret**: label `HF_TOKEN`, value your Hugging Face token (AbrarAlam, with **write** access). Make sure its tick box is on. The run can't start without it.
       5. In the cell starting with `# ── Cell 2: Configuration`, change `SMOKE_TEST = False` to `SMOKE_TEST = True`.
       6. **Run → Run All**. Check:
          - Cell 1: a line of library versions, then `GPUs: ['Tesla T4', 'Tesla T4']`;
          - Cell 2: `config written and pushed`, then `Starting fresh`;
          - Cell 4: `Data: 7,018 examples ... missing images: 0; SMOKE TEST: 16 of them`, `LoRA on 196 language-model projections`, `Longest example: ... tokens`, two loss lines, `[GPU 0] peak memory ...`, `[GPU 1] peak memory ...`, and `Step 2 of 2 (complete)`;
          - Cell 5: the losses, the peak memory and the projected hours;
          - Cell 6: `Not merging: smoke test`.
       7. Copy Cell 5's whole printout and send it to me.
       8. Stop the session (power button). Don't commit this one.
     - **Full run, account 3, after part A** (7–14 h; I confirm the settings after the smoke test):
       1. Open the same notebook on account 3 (Your Work → `l0-step2-topup-training` → **Edit**).
       2. In Cell 2, set `SMOKE_TEST = False`.
       3. **Save Version → Save & Run All (Commit) → Save**. Stop the editor session.
       4. If it stops at the 10-hour training limit (Cell 5 then says "not complete"), commit it again the same way: Cell 2 restores the latest checkpoint from Hugging Face.
       5. When training is complete, Cell 6 merges and pushes `AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-mergedFP`. It's public like our first merged 7B; set `MERGED_PUBLIC = False` in Cell 2 before committing to keep it private.
       6. Send me the version's `L0S2-train/README.md` and `train_summary.json`.
     - If the smoke test projects much more than 14 h, you decide: two sessions as planned, or a smaller replay (`REPLAY_RATIO = 0.5`, about 25% less).
3. **R11s7 on account 2: started after E4 (decided 19 Oct), about 7 hours. These are the steps it was started with.** It is R11's recipe with seed 7.
   1. Create → New Notebook → File → Import Notebook → upload `Champion_Task\d4-champion-model-R11.ipynb`. This makes a copy, so your local R11 file stays untouched.
   2. In Cell 2, change `EXPERIMENT = "R11"` to `EXPERIMENT = "R11s7"`.
   3. In the same cell, right under `"R11": dict(use_sampler=True, in_channels=6),`, add this line:
      `    "R11s7": dict(use_sampler=True, in_channels=6, seed=7),               # R11, second seed`
   4. Session options: Accelerator **GPU T4 x2**, Internet **On**. The DisasterM3 mirror should already be listed as an input.
   5. Add-ons → Secrets → turn on `HF_TOKEN` (AbrarAlam, with write access). The run saves its checkpoints to `AbrarAlam/disasterm3-d4-R11s7` so it can resume.
   6. Smoke test: in Cell 2 set `SMOKE_TEST = True`, then Run All. If Cell 1 says "RESTART THE KERNEL NOW", restart and Run All again. Its config printout must show `seed 7` and `in_channels 6`, and it must write `D4_R11s7.csv`.
   7. Full run: set `SMOKE_TEST = False`, then Save Version → Save & Run All (Commit) → Save. If the time guard stops it, Run All again: it resumes from Hugging Face.
   8. When it's done: download the version's `d4_R11s7` output folder into `Champion_Task\R11s7-results\`, and the notebook as `Champion_Task\d4-champion-model-R11s7.ipynb`, then tell me.
4. **Your manual renames inside notebooks that already ran** (your decision, 20 Oct): every change, cell by cell, is in [Manual_Notebook_Renames.md](Manual_Notebook_Renames.md). The notebooks are R1s7 (was R6), L2 step 1, R16, R16b, R16c steps 1 and 2, and E3. Tell me when you're done, and I'll re-check by searching for the old names.

## Goals

| Goal | Target | Where we are | Status |
|---|---|---|---|
| O1 Segmentation champion | mIoU above 0.52 and Destroyed IoU above 0.30, on two seeds | **Now (10 Dec): the final hybrid map (E9, since 2 Dec): 0.3905 destroyed IoU and 0.6008 mIoU on the 605 clean validation pairs; 0.4477 and 0.5657 once on the 2,007 test pairs (Turkey 0.376).** Grouped by the 28 events, its gain over the U-Net alone is not significant (95% interval −0.019 to +0.146); the gain comes from Turkey. Steps 10 and 11 (7 Dec) failed on validation, so E9 stays. History below. mIoU 0.581 (R11). Destroyed IoU 0.300 on one seed (R9 with TTA); the two-seed mean is 0.297. R12's 8,021 extra destroyed buildings changed nothing (TTA: 0.588 and 0.295). E4: almost all of the gap is Turkey's earthquake (37% of destroyed pixels, Destroyed IoU 0.000). Without it, R11 reaches 0.410. **R16c (SAM 3 + the U-Net's pieces, the stronger grader) passes the gate on both U-Net seeds and both grader seeds:** with R11, 0.587 / 0.316 and 0.585 / 0.311 (step 2); with R11s7, 0.584 / 0.309 and 0.583 / 0.301 (step 3, 21 Oct); mean of the four 0.585 / 0.309. Caveats: the weakest combination clears 0.30 by only 0.0006, and against R11s7 the keep rule fails, because it costs about 0.007 mIoU. **26 Oct: a train/validation leak** (Ridita's corrected audit; checked in [E5](Champion_Task/E5-results/E5/README.md)): `socal_fire` and `woolsey_fire` share before-images, so some validation pairs are near-copies of training pairs. Removing only the 21 leaked pairs found locally puts R16c at 0.2915–0.3070 (one of four below 0.30); the audit counts 40. **26 Oct, E5 done (40 pairs, three checks agree):**
- **Clean (605 pairs):** R16c steps 2 and 3 score 0.2838–0.2980, so they fail. R16c step 5's SAM 3-only map scores **0.3161 and 0.3051** (mIoU 0.547), the only map that passes, on two grader seeds.
- R11 and R11s7 lose 0.027 Destroyed IoU to the leak (the after-only U-Nets 0.012–0.013). With TTA, R11 is now 0.2692 against R9's 0.2874.

Caveats on the SAM 3 map: it was singled out after seeing the scores; seed 43 clears 0.30 by 0.005; seed 43's file rebuilds its maps only to within 0.0012.

**19 Nov: the chosen method, C4** (R11 on xBD photos, find-then-grade on the others; [E7 step 2c](Champion_Task/E7-results/step2c/README.md)), scores:
- **0.3501 Destroyed IoU and 0.5881 mIoU on the 605 clean pairs.** Each grader seed passes on its own (0.3574, 0.3503, 0.3426), with R11 on one U-Net seed.
- **0.4296 and 0.5555 once on the unseen test pairs,** ahead of both single methods beyond noise.

Caveat: C4 was picked as the best of 8 candidates on these validation pairs, so its validation figure runs slightly high; the test run is the confirmation. | **Met on clean data by the final hybrid map (E9: 0.3905 on validation, 0.4477 once on test; 10 Dec).** First met by C4 on 19 Nov (0.3501, each grader seed above 0.30). Find-then-grade alone meets it only narrowly (0.3065) |
| O2 Counting and six tasks (KR2) | Building counting above the base model's 34.2%; all six tasks re-scored | **Now (10 Dec):** our 3B scores 43.74% on the six optical tasks (46.81% with a second seed), above GPT-4.1's 42.28%, its lead coming from the two counting tasks. On the 2,000 fair counting questions it scores 57.45% with options but, asked for a number, 35.6%, below the blind rule's 40.9%. Count ranges hold the true destroyed count on 89.1% of the 2,007 test photos (81.1% of the 684 with destroyed buildings). B3, training the 3B on exact counts, is running (Future_Work). History below. Like for like with the DisasterM3 paper's Table 2, which scores optical after-images only: our 7B (greedy) averages 36.1% on the six tasks against the base model's 31.2%. It counts buildings at 32.0% against 34.2%, 2.2 points short. With the radar questions included, which the paper's table leaves out, our scores are 35.6% and 30.5%. The paper's own fine-tune of the same 7B reaches 40.4% (counting 34.3%). These are at 512 px. At the paper's full image size (L0 step 1), our 7B scores 75.6% on disaster type and 31.1% on relational (71.1% and 23.3% at 512 px); the other four tasks haven't been re-scored at full size yet. *(Later: all six were re-scored at full size on 20 Oct, mean 38.37%.)* Our best counting is R11's counts (H2), at 32.96% on the optical questions. **26 Oct, E5:**
- 186 of the 10,675 optical questions use an after-image copied from Instruct.
- Without them, R11's counting is 32.47%, so the gap to 34.2% grows from 1.24 to 1.73 points. The bar is the paper's base model, which never saw Instruct, so it's unaffected.
- The old 7B's six tasks at full size: mean 38.37% → 38.14%. Every score drops by at most 0.7 points.

**19 Nov, E7 step 3: counting from C4's map clears the bar** on the measure the review promised: 35.34% on the 3,580 askable optical counting questions and 34.89% on E5's clean ones, against the base 7B's 34.2%. It's ahead of R11 (32.53%) and find-then-grade (32.70%) on the clean questions beyond chance. Three limits go with it:
- the answer options give the answer away (a rule that never sees the photo scores 66.98%), so the number can't show counting ability, and count error is reported beside it (mean 12.61 buildings, against 13.34 for R11);
- the counts are E7 step 2's joined blobs, not the new outline rows;
- C4 was chosen on destroyed buildings, not on counting. | Counting bar cleared on the promised measure (C4, 19 Nov), with the option flaw stated beside it; six tasks re-scored. **25 Nov (E7 step 3c): on the 2,000 fair questions C4 is no better than the blind rule (42.2% against 40.9%, p = 0.46); the 3B (c) picks best when shown the options, 57.45% (53.90% in 4 bits), but asked for a number with no options it does no better than the blind rule (L2 step 4d)** ([E7 step 3c](Champion_Task/E7-results/step3c/README.md), [L2 step 4d](Champion_Task/L2-step4-results/full/no-options/README.md)) |
| O3 Offline report system | DisasTeller on our model, with damage map, counts and survivability heatmap | **Now (10 Dec): done for numbers.** T2 step 8 wrote 60 reports for ten held-out test pairs, one per event, with none of 1,027 numbers wrong, unsourced or misused (all five pass rules met); on the laptop, with the 7B in 4 bits, 12 reports for two pairs with none of 244 wrong. The wording isn't checked by code: A1's wording checker is built and waits on a human spot-check (Aryan, 10 Dec). History below. Damage map, counts and heatmap exist, but from different models and mostly different images (roadmap §1b). **DisasTeller on our 7B passed its offline proof run on 11 Nov** (fixed flow, internet off, six reports, nothing outside the machine); the reports' quality is still to be judged against July's Gemini reports. *(Judged 16 Nov by Ridita: ours cite checkable sections and make up fewer numbers; July's read the photos better and are more useful. A quality-fix run is built.)* *(17 Nov: the quality-fix run passed the offline proof again. 19 Nov, E7 step 3: the map, the building table and the hot spots now come from one method, C4, on the same 2,065 test photos; the reports read them from T2 step 5.)* | **Met for numbers (T2 step 8: 0 of 1,027 wrong, 7 Dec); wording open (A1)** |
| O4 Edge model and distilled 3B | An edge-ready segmenter and a distilled 3B model | **Now (10 Dec): both done.** The 3B (c) scores 44.49% in NF4 at 3.03 GB on a T4; in Q4_K_M on the laptop CPU it answers within chance of the GPU (39.72% against 40.83% on 360 questions) at 84 s per question, slower than the 60 s our rule allowed. The before-and-after U-Net runs in 8 bits (33 MB) on a CPU and in the browser. History below. Edge segmenters done: R9's INT8 version (L1b) is 4× smaller (33 MB) and 1.43× faster than ONNX FP32, with Destroyed IoU down only 0.0003; R11's 6-channel INT8 version (L1c, 18 Nov) is 33.2 MB (`33,163,619` bytes) and 1.35× faster (`1,751 ms/image`), with Destroyed IoU down 0.0014 (0.0011 on the 605 clean pairs). The 3B distillation's step 1 is done with the new 7B (1,146 checked teacher answers), and step 1c (the options rerun for Mode c, 18 Nov) is done with 806 kept of 2,249; step 1b (soft labels for Mode b) is done (19 Nov, all 38,271). Both trainings wait for the half-precision fix that step 2b picks: Mode c's first training stopped on 18 Nov with every update skipped. Not measured yet: any VLM on a laptop CPU or a phone (L3 step 6). | **Met (10 Dec), except the laptop speed rule (84 s against 60 s per question)** |

TTA means averaging the predictions of 8 flipped or rotated copies of each image.

## Tasks

### Phase A: diagnosis, no training

| ID | Task | Status | Where | Result | Next step |
|---|---|---|---|---|---|
| E1 | Error diagnosis and champion predictions | Done | Kaggle GPU | 59.5% of missed destroyed pixels are predicted as background, so R11 went first. Saved R9's predictions for H1 and T1. | — |
| E2 | Majority vote per building | Done | Kaggle GPU, inside E1 | Rejected: Destroyed IoU fell from 0.292 to 0.228. | — |
| D5 | xBD converter and the 1,007 extra tiles | Done | Your PC | 447 of the tiles are benchmark images, and they hold 3,466 of the 3,472 destroyed buildings. The other 560 tiles hold only 6. | Feeds R12. |
| D5b | xBD tier3 check and masks | Done | Your PC: the check took 2 s, the masks 2.3 min | Of tier3's 6,369 tiles, 2,635 are already in our segmentation data (5,786 destroyed buildings) and 612 are benchmark images (4,549 destroyed, in 227 tiles). The other 3,122 hold no destroyed building at all (2,455 outlines: 1,208 intact, 2 major damage, the rest un-classified). So no clean source of destroyed buildings exists: as in tier1, DisasterM3 put every damaged tile into its training data or its benchmark. Masks for the 612 exam tiles are made with [d5b-xbd-tier3-converter.ipynb](Champion_Task/d5b-xbd-tier3-converter.ipynb), outputs in `D5b-results/`. Its lookup table matches D5's, with 97.2% pixel agreement against DisasterM3's masks. | Upload with `D5-results/` for R12. |
| E3 | SAM 3 building finding | Done | Kaggle GPU | SAM 3 on the before-image finds buildings better than R9 (building IoU 0.630 against 0.591). Combined with R9, it covers 86% of destroyed buildings' footprints. | R16's finding. |
| E5 | Train/validation leak and the benchmark's copies | Done (26 Oct: steps 1 and 2 on account 2, then every affected score re-scored on your PC) | Step 1 Kaggle CPU, 0.54 h; step 2 Kaggle T4, 0.91 h, account 2 | 40 leaked pairs, confirmed by three checks. Clean, R16c step 5's SAM 3-only map is the only map passing O1's gate (0.3161 and 0.3051); steps 2 and 3 fail (0.2838–0.2980). R11 and R11s7 lose 0.027 Destroyed IoU, twice the after-only U-Nets' loss, so R11 falls 0.018 below R9 on clean data. Benchmark: 186 of 10,675 optical questions use a copied after-image; scores drop by at most 0.7 points; O2 counting 32.96% → 32.47%. Tables in [E5-results/E5/](Champion_Task/E5-results/E5/README.md). | Group every future split by before-image fingerprint. Report both numbers (all and clean) from now on. |
| E6 | The test split's ground truth: four-class masks for the benchmark's optical test pairs | Done (7 Nov) | Kaggle CPU, account 2 | 2,007 clean of 2,067: 57 copies, 2 unreadable images, 1 unreadable mask. Masks like the training ones; outlines drawn alike in 12 of 12 events. [Results](Champion_Task/E6-results/E6/README.md). | E7 uses it. |
| E7 | Score the chain as one: map, counts and hot spots on the same images (replaces H1 V3) | Done (19 Nov: you chose C4; step 3, C4's table and hot spots on the test photos, done on your PC) | Your PC, then Kaggle T4 (step 2 about 2.1 h, account 1), then your PC | Step 1: 37.73% against R11's 39.24%, p = 0.39. **Step 2, 2,007 unseen test pairs:** destroyed-building IoU 0.3898 (find-then-grade, mean of 3 graders) against 0.3984 (R11), mean IoU 0.5129 against 0.5721; counting 32.7% against 32.53% (p = 0.87). **Step 2b:** the gap is noise (95% interval −0.038 to +0.022 by pair, −0.098 to +0.089 by event); R11 leads without Turkey (by 0.057), find-then-grade on Turkey (by 0.236), both clearly. **Step 2c (17 Nov, PC):** C4 (R11 on xBD images, find-then-grade on the other sources) leads on the 605 clean validation pairs (0.3501 Destroyed IoU, 0.5881 mIoU) and confirms once on the 2,007 clean test pairs (**0.4296** Destroyed IoU, +0.031 over R11 and +0.040 over find-then-grade, both beyond noise). [Step 2](Champion_Task/E7-results/step2/README.md), [step 2b](Champion_Task/E7-results/step2b/README.md), [step 2c](Champion_Task/E7-results/step2c/README.md). **Step 3 (19 Nov, PC, 54.7 min):** C4's building table (125,439 rows: 57,849 outlines on the sharper photos, 67,590 patches on xBD photos) and hot spots on all 2,065 test photos; all six checks passed. Hot spots' marked points within 20 px of real damage: 0.569 on the clean pairs (expected 0.70–0.85: missed), 0.827 on photos with destroyed buildings. Counting beside: C4 34.89% on E5's clean questions against 32.53% (R11) and 32.70% (p < 0.0001 and 0.0034); 35.34% on all 3,580. [Step 3](Champion_Task/E7-results/step3/README.md). **Step 3b (20 Nov, PC, 6.0 min):** counting from the table's rows scores 33.18% against 34.89% (the benchmark counts joined blobs, so separate rows overshoot); the hot-spot shortfall comes from the unseen test photos, not the maps (C4 0.565 against R9's 0.584 on the same validation photos); a stricter hot-spot rule moves the test hit share only from 0.569 to 0.573, so T1 v3 stays. [Step 3b](Champion_Task/E7-results/step3b/README.md). | Decided 19 Nov: C4. Next: Ridita's T2 step 5 reads step 3's table and hot spots. |
| E4 | R12 against R11, by image source and by event | Done | Kaggle account 2, T4, 18 min | Go given 19 Oct; evaluation only. Built 19 Oct: [e4-r12-vs-r11-by-source.ipynb](Champion_Task/e4-r12-vs-r11-by-source.ipynb). Its results cell was checked on synthetic data on your PC.

- **What it tests:** why R12's extra data didn't help.
  - "The wrong place": every extra tile is xBD, but the weak images are the 85 non-xBD ones (Destroyed IoU 0.071, holding 43% of the destroyed pixels; Turkey's earthquake alone 37%, with no extra tiles).
  - "The wrong problem": rubble called background.
- **How:** both models on the 645 validation images, scored per source and per event, with the extra tiles R12 got for each event.
- **Reading fixed before the run** (TTA): R12 beating R11 on xBD by more than 0.013 (the seed noise) but not on the others means "the wrong place". Otherwise it is not the wrong place.

**Result (19 Oct):** both models reproduced their CSVs. Results in [E4-results/](Champion_Task/E4-results/E4/README.md).
- **By source (TTA, Destroyed IoU):** xBD 0.456 → 0.463 (+0.007, within noise); other 0.071 → 0.069. By the rule, **not the wrong place**.
- **By event, though, the extra data helped where it went:** rank correlation +0.73 across the 13 larger xBD events. Palu got the most extra destroyed buildings (2,206) and gained +0.047; Moore +0.019, Woolsey +0.014.
- **Bigger finding** (read-only checks on your PC, from R16's saved R11 masks):
  - Turkey's earthquake holds 37% of the validation's destroyed pixels (660,440). R11 scores Destroyed IoU 0.000 there: it calls 91.5% of them intact and predicts destroyed on only 5 pixels. Training has 557 Turkey images with 3.75 million destroyed pixels, so it isn't a shortage of examples.
  - Without Turkey, R11's Destroyed IoU is **0.410** (mIoU 0.618). On Turkey alone it's 0.000.
  - The floods (Harvey, Midwest, Florence) score about 0: R11 calls their destroyed buildings damaged (52–80%).
  - R16's grader finds 72–83% of Turkey's destroyed pixels (Destroyed IoU 0.13, or 0.19 corrected, held down by over-grading). Comparing each building's before and after crops sees the collapses R11 misses. | Watch Turkey in R16c step 2. The O1 gate hinges on Turkey's destroyed buildings. |
| H1 V1 | U-Net counting for building counting | Done | Kaggle GPU | 22.3% overall, below the base model's 34.2% (gate G4 not met). It used R9, before R11. Optical after-images score 26.5%; radar 11.3%, below the 20% of guessing. The U-Net can't read radar. *(Corrected 10 Dec, audit fixes C3 and D5: only 623 of the 1,399 radar questions have an optical twin, and there the true count equals the twin's; the other 776, from 480 radar-only tiles, gave the optical U-Net the radar image itself, and it counted 0 on 89.2% of them. This note first said every radar question was counted on an optical twin whose count often differs. H1 V1's fact lines also contradict themselves in 8.8% of photos; see [its README](Champion_Task/H1-V1-results/H1/README.md).)* Counting from the true masks scores 100%, so the masks are the problem. The answer counts separate buildings and the wrong options are only ±20% or ±40% away, while a U-Net merges touching houses and splits damaged ones (median count error 45% for intact, 75–83% for damaged and destroyed). | A better pixel model (R11) helps little. Count separate buildings instead, via R16 once its grader is corrected. |
| H1 V2 | Counts as text, all six tasks re-scored | Done | Kaggle account 2, T4 ×2, 4.3 h | Greedy answers beat our 499A scores on 4 of 5 tasks: disaster type 70.7%, bearing bodies 20.5%, road damage 31.9%, land use 37.9% (relational 22.1%, about the same). The U-Net fact line lowered every task, bearing bodies by 9.9 points, so it is not kept. Six-task mean 34.2% against the base model's 31.2%. On optical after-images only, the paper's setting, it's 36.1% with H1 V2b's counting (see O2). Results in [H1-V2-results/](Champion_Task/H1-V2-results/H1V2/README.md). | — |
| H1 V2b | Counting questions asked to our 7B itself (greedy, plain and with facts) | Done | Kaggle account 2, T4 ×2, 2.9 h | Building counting: 7B plain (greedy) 30.5% (32.0% on optical after-images, against the base model's 34.2% on the same kind), with the U-Net fact line 26.6%, against 23.6% for our 499A score, 22.3% for the U-Net counter and 34.2% for the base model. The fact line hurts again, except on destroyed buildings (30.6% against 28.4%). Answers lean to "D" (34% of picks), but 30.5% is well above the 20.8% that always picking one letter gets. Six-task mean with it: 35.6% (base 31.2%). Results in [H1-V2b-results/](Champion_Task/H1-V2b-results/H1V2b/README.md). | The counting half of KR2 is still not met. Next try: counts from R16's per-building grades (clean for the benchmark). |
| T1 | Survivability heatmap, v1 | Done | Kaggle CPU | All 20 check pictures reviewed: 36 of 48 circles on damage, 52 of 57 safe spots on the picture's edge. | Replaced by v2. |
| T1 v2 | Heatmap with three fixes | Done | Your PC | 39 of 46 circles on damage (85%). No safe spot on the edge; 4 of 57 on a building. Results in [T1-results/T1-v2/](Champion_Task/T1-results/T1-v2/README.md). | Replaced by v3. |
| T1 v3 | Heatmap with circles kept off the picture's edge | Done | Your PC | 20 checked pictures: 41 of 46 circles on damage (v2 39, v1 36 of 48) and 33 on destroyed buildings (v2 31); 1 circle on the edge (v2 12). All 645 pictures: circles on the edge 1% (v2 20%), on damage 73.6% (same as v2). Results in [T1-results/T1-v3/](Champion_Task/T1-results/T1-v3/README.md). | T1 is finished: v3 is the version T2 and T3 use. |
| L1 | Edge benchmark (ONNX, INT8) | Done | Kaggle CPU | ONNX FP32: 1.7× faster than PyTorch, no accuracy loss. Static INT8: 2.6× faster, but Destroyed IoU dropped 0.0104 (limit 0.01). | L1b retries INT8. |
| L1b | Static INT8, second try | Done | Kaggle CPU, about 1.5 h | Both versions pass: Destroyed IoU 0.2918 against 0.2921 (drop 0.0003, limit 0.01), mIoU 0.5363. Keeping the first conv and the last 3 convs in FP32 is the edge model: 1.6 s per image, 1.43× faster than ONNX FP32 in the same run, 33 MB. Results in [L1B-results/](Champion_Task/L1B-results/L1b/README.md). | Repeated on R11 in L1c (next row). |
| L1c | R11 (6-channel before+after U-Net) to ONNX FP32 and 8-bit static INT8 | Done (18 Nov) | Kaggle CPU, account 2, 2.2 h | ONNX FP32 matches PyTorch on 100.0000% of pixels (3 pairs) and reproduces E5 step 2's R11 without TTA (0.5811 / 0.2911 on all 645; 0.5742 / 0.2641 on 605 clean). Both static INT8 versions pass (`keep 1+1` and `keep 1+3`). Winner: `INT8 static, keep 1+3 FP32` (`r11_int8_static_keep1_3.onnx`, `33,163,619` bytes, `33.2 MB`), `1,751 ms/image` (`p95: 1,770 ms`, `1.35×` ONNX FP32's `2,364 ms`), mIoU 0.5801 (clean 0.5733), Destroyed IoU 0.2897 (drop 0.0014; clean 0.2630, drop 0.0011, limit 0.01). Results in [L1C-results/L1c/](Champion_Task/L1C-results/L1c/README.md). | Ready for the website's Try it page (`modelConfig.ts`, on your go). |

### Phase B: training

| ID | Task | Status | Where | Result | Next step |
|---|---|---|---|---|---|
| R11 | Before + after images (6 channels) | Done | Kaggle main, T4 | mIoU 0.581 (TTA 0.588), the biggest gain so far. Destroyed IoU 0.291 (TTA 0.297), unchanged. 6 of the 20 checked image pairs are shifted by more than 5 px. | Base for R12. |
| R12 | Add the extra xBD tiles (1,007 from part 1, 612 from tier3) | Done | Kaggle account 2, T4, 6.4 h of training | Rebuilt 19 Oct on R11's 6-channel recipe with both pools: 1,619 tiles, 8,021 destroyed buildings: [d4-champion-model-R12.ipynb](Champion_Task/d4-champion-model-R12.ipynb). The tiles join training only, label 255 (un-classified) is ignored by both losses (checked in Cell 7), and it stays at 5,798 samples per epoch. Images come from Tunguz's two xView2 copies on Kaggle, so only the masks (D5-results and D5b-results) need uploading. 1,059 of the tiles are benchmark images, so R12 never answers benchmark questions; R16 does. Other sources (checked 19 Oct): BRIGHT's after-images are radar and its optical ones are already in DisasterM3; in xBD's first part, the tiles DisasterM3 skipped held only 6 of 13,227 destroyed buildings; tier3 has no clean destroyed buildings either (D5b), so its 612 benchmark tiles were added (option A).

**First run (19 Oct, account 2): stopped after 6 minutes in Cell 4b, before training.**
- It looked for each pool's photos by the first tile's file name. The uploaded masks have the same name and sort first, so it took the masks folder for the photos and found no before-images: "1619 extra tiles have no mask or image".
- All four inputs were attached; the bug is mine.
- The fix is one line: keep a folder only if it also holds the tile's before-image.

Its log (`d4-champion-model-r12.log`) is no longer in `Champion_Task`.

**Second run (19 Oct), with the fix: not kept.**
- Both pools found their photos in Tunguz's copies, and it trained on 7,417 images (1,619 extra).
- mIoU 0.582 (TTA 0.588) and Destroyed IoU 0.290 (TTA 0.295), within noise of R11 (0.581 and 0.588; 0.291 and 0.297).
- 8,021 more destroyed buildings (DisasterM3's training images hold about 18,000 destroyed pieces) didn't move Destroyed IoU, so more examples of that class isn't the lever.
- R12 trained on 1,059 benchmark tiles, so it must never answer benchmark questions.

Results in [R12-results/](Champion_Task/R12-results/d4_R12/D4_R12.csv). | Closed: R11 stays the champion recipe. Its second seed is R11s7 (your decision, 19 Oct). |
| R11s7 | R11 with seed 7 (second seed) | Done | Kaggle account 2, 20 Oct, 6.8 h | 0.5867 / 0.2869, or 0.5913 / 0.2928 with TTA (R11: 0.5875 / 0.2965). Clean: seed 7 and 6 channels in its config, 40 continuous epochs, the last epoch matches the CSV. The two seeds' TTA mean is 0.5894 / 0.2947, so the U-Net alone misses O1's 0.30 on two seeds. Results in [R11s7-results/](Champion_Task/R11s7-results/d4_R11s7/D4_R11s7.csv). | R16c step 3 uses its pieces for O1's second seed. |
| R13 | BRIGHT pre-disaster footprints | Not started | — | Overlap checked 19 Oct from DisasterM3's train and benchmark lists: all 14 BRIGHT events are in DisasterM3. 7 have optical after-images there (Turkey, Morocco, Libya, Beirut, Bata and Hawaii in our training data; Noto in the benchmark), so R13 skips them. The other 7 appear only as radar questions, which our optical U-Net can't answer, so their before-images are safe to train on. | After R12. Ridita's converted set includes Noto: drop it. A BRIGHT tile has no optical after-image, so with the 6-channel recipe decide how to fill the after slot (roadmap R13). |
| R14 | Rubble-centred crops (optional) | Not started | — | — | Only with spare GPU time. |

### Phase C: champion and fallback

| ID | Task | Status | Where | Result | Next step |
|---|---|---|---|---|---|
| R15 | Best combination plus a second seed (R15s7) | Not started | — | R15 is a new recipe: R11 plus whatever else passes the keep rule (seed 42), with R15s7 as its second seed. Nothing beyond R11 has passed (R12 added nothing; R13 and R14 haven't run), so R15 would be R11 itself. R11's second seed therefore runs as R11s7 (Phase B), and R16c's kept map goes on top of both seeds. The gate needs both seeds, or their mean, above 0.30. | Only if a change beyond R11 passes. |
| R16 | Find-then-grade: find buildings, then grade each | Done | Kaggle account 1, T4, 29 min | Runs regardless of R12 (decided 19 Oct). Built 19 Oct: [r16-find-then-grade.ipynb](Champion_Task/r16-find-then-grade.ipynb) (named `r16-two-stage-grader` until 20 Oct, here and on Kaggle). The finding: SAM 3 on the before-image (E3's `pre_grid2`) plus R11's building pieces that SAM 3 missed. The grading: a Siamese ResNet-18 grades each building from 96 px before and after crops. It scores R16 alone, R16 with R11's pieces, and an R16/R11 vote against R11 (re-run inside and checked against `D4_R11.csv`), plus the grader on the true buildings (macro F1 against BDAChat's 0.763). Clean for the benchmark. Logic checked on a synthetic image on your PC. **Result (19 Oct), not kept:**
- R11 reproduced its CSV, which confirms the pipeline.
- Destroyed IoU: SAM 3 + grader 0.167, with R11's pieces 0.152, vote 0.261. All are below R11's 0.297 (TTA); the vote's mIoU (0.580) is close to R11's 0.588.
- On the 85 non-xBD images, SAM 3 + grader doubles R11's Destroyed IoU (0.128 against 0.071).
- The grader on the true buildings: macro F1 0.656 (BDAChat 0.763). Destroyed recall is 0.89 but precision 0.35, because balanced training over-grades intact buildings (1,924 of 19,624 graded destroyed).

Results in [R16-results/](Champion_Task/R16-results/R16/README.md). | Grader corrected in R16b (next row). Still the O1 fallback. |
| R16b | R16's grader corrected by the real grade shares | Done | Your PC, 7.3 min | [r16b-grader-prior-correction.ipynb](Champion_Task/r16b-grader-prior-correction.ipynb). Each grade's probability is multiplied by its share among the training buildings and divided by a third; the shares come from the training masks (intact 73.7%, damaged 18.4%, destroyed 8.0%). Nothing is fitted on validation, and R16's scores were first rebuilt exactly from its per-building table. **Result (19 Oct), not kept:**
- Every R16 map improves:
  - SAM 3 + grader: mIoU 0.471 → 0.515, Destroyed IoU 0.167 → 0.228;
  - the vote: 0.580 → 0.585 and 0.261 → 0.274.
- R11 with TTA stays ahead (0.588 and 0.297).
- The over-grading is mostly gone. Among the found buildings that are mostly one true building:
  - intact buildings graded destroyed fall from 3,539 to 1,500;
  - macro F1 rises from 0.597 to 0.692.
- On the 85 non-xBD images, SAM 3 + R11's pieces reach Destroyed IoU 0.187, against R11's 0.071.

Results in [R16b-results/](Champion_Task/R16b-results/README.md). | Counting with the corrected grades (H1 V3) needs SAM 3 and the grader run on the benchmark images. |
| R16c | A stronger R16 grader, tested rigorously | Done. **Steps 6 to 11 (18 Nov to 7 Dec):** aligned crops (6) and super-resolved crops (7) fail; re-tuning the destroyed bias (8) changes nothing; three graders that see 96 px of surroundings, averaged (9, 2 Dec), are adopted: the final map, E9, 0.3905 on validation and 0.4477 once on test; grading in 8 flips and turns (10) and ConvNeXt-Tiny graders (11) fail on validation (7 Dec), so E9 stays. Earlier: step 5b, the third grader seed, finished 27 Oct: seed 44 scores 0.2982 on the clean pairs, so O1 on clean data is met on the three-seed mean only, 0.3065; step 5 finished 26 Oct | Step 1 your PC (2.6 min); step 2 Kaggle account 1, T4, 1.4 h; steps 4 and 5 account 1, about 5–6 h; step 3 account 1, about 0.5 h | Go given 19 Oct. Steps renumbered 1–5 on 20 Oct (your decision): step 3 was 2b, step 4 was 3a, step 5 was 3b.

**Step 1 done** (19 Oct): [r16c-step1-ceiling-and-counting.ipynb](Champion_Task/r16c-step1-ceiling-and-counting.ipynb), results in [R16c-results/step1/](Champion_Task/R16c-results/step1/README.md).
- The ceiling: give each found building its main true grade. SAM 3 + R11's pieces would then reach mIoU 0.766 and Destroyed IoU 0.614 (0.798 and 0.661 if the grader may also reject non-buildings). Our corrected grader gets 0.541 and 0.208 on the same outlines, so the grader loses most of the score.
- Counting, on the 1,055 validation counting questions (the true masks answer 100%):
  - R11's blobs: 39.2% (37.2% counting every blob);
  - R16's best map: 36.9%;
  - a perfect grader on SAM 3's outlines: 55.3%.

  Our 7B can't be scored there, because it trained on these images. Validation numbers also run high: R9's counter scored about 33% here but 26.5% on the benchmark.

**Steps 2, 4 and 5 built** (19 Oct; step 5 got its own notebook on 20 Oct), with their logic checked on a synthetic image on your PC:
- **Step 2:** [r16c-step2-stronger-grader.ipynb](Champion_Task/r16c-step2-stronger-grader.ipynb), a copy of R16's notebook.
  - 128 px crops with a 32 px margin, 20 epochs, two seeds.
  - The epoch and a bias per grade are picked on 580 held-out training images.
  - The same finding and maps as R16, scored against the ceiling.
- **Step 4** (was 3a): [r16c-step4-sam3-training-images.ipynb](Champion_Task/r16c-step4-sam3-training-images.ipynb), a copy of E3's, runs SAM 3 on the training images (E3 took 2.1 s per image).
- **Step 5** (was 3b): [r16c-step5-grader-on-sam3-outlines.ipynb](Champion_Task/r16c-step5-grader-on-sam3-outlines.ipynb), step 2's notebook with `TRAIN_OUTLINES = "sam3"` already set: the grader trains on SAM 3's own outlines, with a 4th label, "None", for outlines that are mostly background. A diff against step 2's code shows only the intended changes, and it prints the check against step 2.

**Step 3 built** (20 Oct, was 2b): [r16c-step3-r11s7-pieces.ipynb](Champion_Task/r16c-step3-r11s7-pieces.ipynb), step 2's graders and biases with R11s7's pieces, evaluation only.

**Step 2 done (20 Oct, account 1, T4, 1.4 h): kept on both grader seeds, and the O1 gate passes on both.** Results in [R16c-results/step2/](Champion_Task/R16c-results/step2/README.md) (Kaggle's output folder name was `R16c-truth`; renamed locally on 20 Oct).

- SAM 3 + R11's pieces, against R11 with TTA (0.588 / 0.297):
  - seed 42: mIoU 0.587, Destroyed IoU **0.316** (+0.019);
  - seed 43: mIoU 0.585, Destroyed IoU **0.311** (+0.014).
- The other maps aren't kept: SAM 3 only reaches 0.299 and 0.297; the vote 0.286 and 0.273.
- The grader on the true buildings scores macro F1 0.778 and 0.784, against R16's 0.656 and BDAChat's 0.763. Both seeds picked epoch 6, with biases of about −1.9 (damaged) and −3.9 (destroyed) on the held-out training images.
- It closes 25–27% of the gap from R16b to the ceiling (0.614).
- Where it wins and loses (read-only checks on your PC, from its per-building table):
  - Turkey: 0.000 → 0.244 and 0.274;
  - xBD images: 0.456 → 0.383 and 0.346;
  - everything except Turkey: 0.410 → 0.353 and 0.327.
- Counting on the 1,055 validation questions: 36.8–39.1%, against 39.2% for R11's blobs and about 50% with a perfect grader. So counting from it on the benchmark (H1 V3) isn't worth GPU time yet.
- The two seeds are the grader's. R11 (seed 42) is the same in both.

**Step 5 done (26 Oct, account 1, T4, 3.8 h against the planned 1.5–2 h; the graders took 1 h and validation 36 min).**
- **It doesn't replace step 2.** Its SAM 3 + R11 map scores 0.2434 and 0.2158, against step 2's 0.3159 and 0.3106. This grader learned on SAM 3's outlines and over-calls R11's pieces as destroyed.
- **Its SAM 3-only map passes O1's gate on both grader seeds:**
  - all 645 pairs: 0.552 / 0.3347 and 0.552 / 0.3242;
  - E5's clean 605 pairs: 0.547 / 0.3161 and 0.547 / 0.3051.
  - It's the only map that passes on clean data.
  - It isn't kept against R11, because its mIoU is 0.035 lower.
- On the true buildings, macro F1 is 0.737 and 0.730 (step 2: 0.778 and 0.784).
- The Destroyed bias hit the search grid's edge (−4.0) in 38 of 40 epoch searches.
- Seed 43's per-building file rebuilds its maps only to within 0.0012 (seed 42's exactly); its clean score uses the lower value.
- Results in [R16c-results/step5/](Champion_Task/R16c-results/step5/README.md); the ledger has the details.

**Step 6 done (18 Nov, account 1, T4, 18 min): aligning crops at grading time doesn't help (`passes: false`).**
- [r16c-step6-aligned-crops.ipynb](Champion_Task/r16c-step6-aligned-crops.ipynb); results in [R16c-results/step6/](Champion_Task/R16c-results/step6/README.md).
- On the 605 clean pairs (mean of three seeds): V0 (unaligned) 0.3066 Destroyed IoU / 0.5473 mIoU; V1 (pair-aligned) 0.3048 / 0.5450; V2 (pair + local outline shift) 0.3014 / 0.5437.
- Resampling (10,000 redraws, V1 minus V0): −0.0018 (95% interval −0.0072 to +0.0029), so step 6b on the test pairs isn't needed. | Decided 20 Oct: steps 4 and 5 run now on account 1, as a stretch (step 5 replaces step 2 only if it beats it by the keep margin on both seeds). Step 3, the same graders with R11s7's pieces, follows R11s7. **26 Oct:** all five steps done. Step 5b, a third grader seed (44) for step 5's SAM 3 map, was built and dry-run checked after your go; it checks that seed 43's narrow clean pass isn't luck (about 2.5–3.5 h on account 1). **18 Nov:** step 6 done (aligning at grading time doesn't help). |

### System track

| ID | Task | Status | Where | Result | Next step |
|---|---|---|---|---|---|
| H2 | Per-building table and SQL counting agent | Done (22 Oct) | Kaggle T4 ×2, account 2, about 1.5 h | **R11's counting on the benchmark: 32.96% on the optical questions** (27.46% overall), against 26.51% for R9's tuned counter and 34.2% for the base 7B. Both models wrote valid SQL for all 100 sampled questions, and their counts matched the table on 99 and 100. Results in [H2-results/H2/](Champion_Task/H2-results/H2/README.md). | Its table feeds H2b, T2 and T3. Counting is still 1.2 points under KR2's bar. *(19 Nov: C4's counts clear it, 35.34% on 3,580 of these questions, the 3 others being on unreadable photos; E7 step 3.)* |
| H2b | Graded test of the SQL agent | Done | Noman's Kaggle account, 23 Oct, 47 min | No configuration passes (bar: 90% test-suite accuracy and RS(10) above 0). Best: Coder-3B in fp16, 73.9%. Our 7B in 4-bit: 69.0% [57.1, 80.5], RS(10) −89.6, with the most refusals of unanswerable questions (94%). The base VL-3B in 4-bit: 46.4%, RS(10) −365.7. Results in [H2b-results/H2b/](Champion_Task/H2b-results/H2b/README.md). | By the rule fixed 22 Oct: fixed queries only, no free-form questions. Any follow-up is your call; the re-run on the distilled 3B is needed only if free-form questions come back. |
| H2c | Free-form questions, second try | Not started | CPU (data), Kaggle (adapter and test) | — | After L2: question–SQL pairs, a fine-tuned adapter, a five-sample agreement gate, a new test. Pass rule fixed 24 Oct (90% and RS(10) above 0); if it fails, the system stays as it was. Steps in the roadmap. |
| H3 | VLM input upgrades (before + after, numbered marks, crops) | Not started | Kaggle GPU | — | After H1 V2. |
| H4 | GEOBench-VLM external counting test | **Done 21 Nov (73 min, account 4): the rule fails** ([results](Champion_Task/H4-results/H4/README.md)). 119 of 210 pairs are in DisasterM3 Instruct; on the 182 clean questions our counting's accuracy is 36.3% against the 7B's 50.0%, but its count is nearer the truth 110 times against 54. GEOBench's options can't support the claim either way. Built 21 Nov at your go; the question handling was checked on the PC on all 1,470 questions | Kaggle T4 ×2 on account 4, about 2 h with the smoke test | [h4-geobench-xbd-counting.ipynb](Champion_Task/h4-geobench-xbd-counting.ipynb); inputs in [H4-inputs/](Champion_Task/H4-inputs/). The rule and the expectation are fixed in the roadmap (H4). Found while building: rules that never see the photo get 49.2–68.9% on these options | None: the full run is done and the rule failed |
| H5 | Honest count ranges: a likely range for every count (Tamanna's Plan 3) | **Done 1 Dec: tested once on the 2,007 test photos** ([results](Tamanna_task_2/Plan_3/README.md)). Destroyed ranges hold the true count on 89.1% of photos (81.1% of the 684 with destroyed buildings), damaged on 88.8% (83.9% of 950); on the benchmark's questions 2.23× narrower than the options-only ranges (1.29× on destroyed). The damaged width limit was raised from 3 to 5 after validation, before the test. In the paper (§4.5). Earlier: approved 24 Nov; her validation pilot reproduced on the PC to 3 decimals | Her laptop, CPU only | Validation: 92% coverage overall, 78% on photos with destroyed buildings; as an option-free counting score, 3.15× narrower than a blind rule (1.56× on destroyed). [Plan](Tamanna_task_2/Plan_3/Plan_3_Honest_Count_Ranges.md) | None: the test run is done (her steps 2–4 and `count_ranges.py` committed; test files in her private Kaggle dataset `tamannamou123/h5-inputs`) |
| T2 | DisasTeller on local models | **Done 7 Dec (step 8): 60 reports for ten held-out test pairs, one per event, internet off, none of 1,027 numbers wrong, unsourced or misused; all five pass rules met** ([results](Offline_RAG_KR2/results/t2_step8_ten/README.md)). On the laptop (3 Dec): 12 reports for two pairs, 0 of 244 wrong. Steps 5 and 7 (20 Nov): the reports read C4's facts and every number is checked in code. Before that: the quality-fix run done 17 Nov (Ridita; checked 18 Nov: passed with the internet off). Earlier: offline proof passed 11 Nov, fixed flow; the comparison with July's reports done 16 Nov | Kaggle T4 ×2 | The guideline search passed its retrieval test (27 of 30) and runs on Kaggle with the internet off. CrewAI's agents failed with our 7B three ways (practice runs 2–4: a loop past the 16,384-token limit; one-sentence reports; a repeated tool call saved as the report). **The fixed flow** (code calls the tools and 18 searches; the 7B writes 28 sections) passed practice run 5 and **the proof run with the internet off (11 Nov):** rules 1–5, six reports of 192–787 words, 4 connections, all on the machine. Not solved: report quality (a wrong map reading repeated in three reports, a made-up hotline, few citations). [Ridita's README](Offline_RAG_KR2/README.md). | The wording, which code doesn't check yet: A1's wording checker (Future_Work), waiting on Aryan's human spot-check (10 Dec). Steps 5 and 7 (the report bridge and the number check) are done. |
| T2b | Who writes the report: the 7B or a small text model | **Done 22 Nov (full run 253 min, account 4): our 7B stays the writer** ([results](Offline_RAG_KR2/results/t2b/README.md)). Contradictions 3 against the 3B's 15; fake citations 3 against 0; 60 reports each. Built 21 Nov at your go; dry run on all ten scenes passed | Kaggle T4 ×2 on account 4, about 2.5–3 h with the smoke test | [t2b_writer_test.ipynb](Offline_RAG_KR2/t2b_writer_test.ipynb), [t2b_score.ipynb](Offline_RAG_KR2/t2b_score.ipynb), [t2b_flow.py](Offline_RAG_KR2/disasteller_offline/t2b_flow.py). How the rule's counts are made and the expectation, both fixed before the run: roadmap T2b | Full run after the smoke test, then the scoring on your PC. A swap needs your supervisor's agreement. |
| T3 | Offline demo and public showcase (Vercel website) | **In progress: all seven pages built 15–16 Nov; the map's controls, the reports' remaining known problems and a design pass added 17 Nov; on the real gallery (six validation pairs, 17 Nov), not deployed. Screenshots of every page and view: [Wireframes/](Wireframes/README.md) (18 Nov)** ([T3_Website/](T3_Website/README.md): the building map with zoom, pan, hide, search and its 3D damage city, the field model in the browser at 100% pixel agreement with the native run and 3.1–5.2 s per image, results charts, the six reports with print; you build until 17 Nov, then Aryan takes over what's left from 18 Nov by [his handover](Aryan_Task/T3_Website_Handover.md)). Open: the deploy, the booth-laptop and phone tests, the booth API. Earlier: wireframes 4 Nov (removed 18 Nov; in git history at `ffc9c9968`); Noman's React prototype pushed 9–10 Nov, reviewed 11 Nov ([review](Noman_task/Review_AeroRescue_site.md)) | — | — | Re-planned 24 Oct: a public showcase site and an interactive demo website on Vercel, with a live offline mode at the booth. You build it and choose the name and look later. In-browser feasibility test passed 24 Oct, in two runs: INT8 on WebAssembly took 2.1–5.5 s per image in Chrome and Edge, with output identical to the native run (System_Design_Notes §4.3; kit in `Champion_Task/T3-browser-test/`). The rest after T2. |
| L0 | A better 7B teacher before distilling | Done (28 Oct: the new 7B is kept by the rule fixed 19 Oct, on all questions and on E5's clean and strict sets: ORR +3.50, DTR +1.13, BBR −0.95, the others +0.22 to +0.64. It is L2's teacher. Step 2's training is complete: session 3b did steps 26–28 on 26 Oct, and checkpoint-28 is on Hugging Face. Its merge stopped on a library version clash (torchao), so a merge-only copy, `l0-step2-merge.ipynb`, merged it on 27 Oct (run 2, 10 min): exactly the 196 adapted projections changed, and `AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-mergedFP` is on Hugging Face. Earlier: the old 7B's full-size re-score and the smoke test on 20 Oct; sessions 1, 2 and 3a did steps 1–25 on 21–22 Oct) | Step 1: Kaggle account 1, T4 ×2, 1.7 h. Step 2: the old 7B's re-score of four tasks (about 11 h, account 3 then account 2), training (about 7–14 h on T4 ×2, account 3), then the new 7B on six tasks (about 12 h) | Decided 19 Oct: improve the 7B before distilling.

**Step 1 done (19 Oct):** [l0-step1-image-size-check.ipynb](Champion_Task/l0-step1-image-size-check.ipynb), results in [L0-step1-results/](Champion_Task/L0-step1-results/L0S1/README.md). The 1,211 optical questions, at three sizes for a 1024 px image (disaster type, 353 questions / relational, 858):
- 504 px, H1 V2's size, as the control: 71.1% / 23.3%;
- 616 px, our training cap: 75.4% / 26.9%;
- 1036 px, full size, the paper's: **75.6% / 31.1%**;
- for comparison: the paper's fine-tune 83.6% / 36.2%, the base model 66.6% / 23.9%.

What it shows:
- The control reproduced H1 V2 exactly, and every size reached the model as planned.
- Verdict by the rule fixed before the run (within 3 points of the paper closes the gap; half of each gap recovered closes it partly): **not closed**. Full size recovers 36% of the disaster-type gap and 61% of the relational gap.
- Full size becomes the 7B's test setting either way.

Background:
- Our recipe already copies the paper's (Appendix B.3): LoRA rank 64, alpha 16, lr 2e-4, global batch 256, 1 epoch, vision encoder frozen. Our run finished all 217 steps.
- The differences:
  - 4-bit QLoRA in fp16 on one T4;
  - images capped at about 512 tokens in training;
  - tested at 512 px (about 324 tokens), where the paper used full size (about 1,300).
- The answer format isn't the cause: our 7B answers with letters only on 99.9–100% of questions.
- Gaps to the paper's fine-tune at 512 px were −12.5 (disaster type) and −12.9 (relational); at full size they are −8.0 and −5.1. | Decided 19 Oct: step 2, a short extra training of our adapter at full size (1036 px) on disaster type and relational plus an equal replay sample (about 7,000 samples). Both models are then scored on every optical question. Done 28 Oct: kept. Next: L2 step 1 again with the new teacher. |
| L0b | Can the 7B learn to see damage? A small test of training its vision encoder | **Done 19 Nov (account 2): 176 of 300 right, against 100 for the frozen 7B and 212 for the grader; it stops by its rule** ([results](Champion_Task/L0b-results/L0b/README.md); ledger §7). Expectation met. On destroyed buildings alone it beats the grader (86 against 66). Built 18 Nov ([l0b-vision-encoder-crop-test.ipynb](Champion_Task/l0b-vision-encoder-crop-test.ipynb)). **19 Nov, smoke test 1 on account 2: training works, scoring stopped.**
- **Passed:**
  - the 300 Part B buildings were rebuilt 100% and the reference counts (212 / 100 / 99) verified;
  - LoRA went on 196 language and 160 vision modules (206 million parameters);
  - over 2 steps the loss fell from 1.53 to 1.41, `grad_norm` stayed finite (1.2, 1.5) and the learning rate left 0, so in half precision the update was real;
  - peak memory was 9.6 GB per T4, and the 2 steps took 0.7 min.
- **Stopped:** Cell 6, on Kaggle's torchao 0.10.0. Peft checks torchao when it puts the adapter on the fp16 7B, as L0's merge found on 26 Oct.
- **Fixed in a copy:** Cell 1 now removes torchao, as the merge and L2 step 3 do. Cell 6's answer readers and Cell 7 were dry-run on made-up answers for 12 and for 300 buildings, and every file was written.
- **Smoke test 2 (19 Nov, from the fixed copy): every cell passed.**
  - Cell 1 removed torchao, and the training repeated smoke test 1's numbers.
  - Cell 6 scored 12 buildings in 20.8 s (1.7 s each).
  - Cell 7 wrote the tables, the paired tests, the verdict and the README. On 12 buildings and after 2 steps the verdict means nothing.
- **Next: the full run** (`SMOKE_TEST = False`), about 1.5 h. The run notebook saved over this one brings both fixes in. (The first cell's false line about a leak exclusion was corrected before smoke test 1; nothing leaks, since Part B's buildings come from the 605 clean pairs.) | Kaggle T4, a few hours (a guess; memory check first) | — | Side experiment, after E6 and E7. Scored on Part B's 300 buildings against the grader (212) and the new 7B (100). Rule fixed in roadmap §7. |
| L2 step 1 | Teacher answers for the 7B → 3B distillation | Done (first run 19 Oct; again with the new 7B, `l2-step1-new-teacher.ipynb`, checked 4 Nov) | Kaggle account 1, T4 ×2 | **Again with the new 7B:** 3,265 of 3,265 answered, 1,146 kept: disaster type 91.2%, land use 54.2%, bearing bodies 45.2%, building counting 16.3%, relational 15.6%. Expectation met (at least 1,085 kept; disaster type and relational up). Results in [L2-step1-results/new-teacher/](Champion_Task/L2-step1-results/new-teacher/L2S1-new-teacher/README.md). **First run:** 4,000 answers generated; 1,085 (27%) match their label and are kept: disaster type 89.4%, land use 50.9%, bearing bodies 42.7%, building counting 15.6%, relational 13.3%, road counting 0%. Road counting labels are road-area percentages such as 5.22%, which the teacher can't hit exactly without the options; those 735 fall back to their labels. Cell 7's push failed: the dataset title already existed, and the code missed Kaggle's wording ("already in use") but still printed "Pushed". So the dataset `disasterm3-teacher-cot` doesn't hold this run's file. | Step 2 reads the manifest from the new-teacher run's notebook output, not from a dataset. |
| L2b | Explanations as a second skill ("why?" on request) | Not started | Kaggle T4 ×2, about 3–5 h | Planned 19 Oct (roadmap L2b, Paper_Audit §4.12): explanations written from the correct answer plus true mask facts, checked against those facts, then trained as a second task in step 2. | Build after step 1. |
| L2 step 2 | Train the 3B | **Done (23 Nov). Run 3 trained both 3Bs one full epoch ((c) 22 Nov, 13:56; (b) 23 Nov, 04:50). Run 4 (07:02–09:31) keeps (c) by the rule: 45.12% against 35.95%, p < 0.0001 ([results](Champion_Task/L2-step3-results/full/L2S3/README.md)). Run 5, (c) on the benchmark: smoke test passed 09:33–09:37, full run on account 2 from 09:38.** **24 Nov: run 5 redone with the overflow fix, with (b) scored too: (c) 43.74%, (b) 32.47%, our 7B 39.20% (mean of six); the counting lead holds on the fair questions ([comparison](Champion_Task/L2-step4-results/full/comparison/README.md)).** Earlier: running (20 Nov, from 05:35): run 3, both modes, started session by session by [the runner](Champion_Task/kaggle-runner/runner.ps1); (c)'s test smoke run passed, at 2.76 s per example (about 41.3 h per 3B). Before that: ready to run (run 3, both modes, with step 2b's fix in the training notebook since 19 Nov; run 1, soft labels: done 19 Nov, all 38,271 questions in three sessions; run 2, options rerun, done 18 Nov on account 2 with 806 kept of 2,249; run 3 (c) stopped 18 Nov on account 1 after 16 steps (4 h of training): every update skipped; step 2b, the fp16 diagnostic, done 19 Nov) | Kaggle T4 ×2 on accounts 3, 1 and 2, about 50 GPU h in all, estimated | Notebooks: [l2-step1b-soft-labels](Champion_Task/l2-step1b-soft-labels.ipynb), [l2-step1c-options-rerun](Champion_Task/l2-step1c-options-rerun.ipynb), [l2-step2-train-3b](Champion_Task/l2-step2-train-3b.ipynb), [l2-step2b-fp16-overflow-diagnostic](Champion_Task/l2-step2b-fp16-overflow-diagnostic.ipynb), [l2-step3-heldout-select](Champion_Task/l2-step3-heldout-select.ipynb), [l2-step4-winner-benchmark](Champion_Task/l2-step4-winner-benchmark.ipynb). Dry runs on your PC passed: the counts, stopping and resuming, the soft labels' alignment, every branch of the rule, and missing or unreadable pictures. **Run 2 (`l2-step1c-options-rerun.ipynb`, 18 Nov, account 2, 3.0 h): done, 806 kept of 2,249** (building counting 483 / 1,379 = 35.0%, road counting 253 / 699 = 36.2%, relational 70 / 171 = 40.9%), inside the expected 700–900 ([results](Champion_Task/L2-step1-results/options-rerun/L2S1c/README.md)). **Run 1 (`l2-step1b-soft-labels.ipynb`), account 3 (`redwannewaz`): done 19 Nov, all 38,271 questions in three sessions (11 h, 11 h, 2.85 h), 0 label mismatches.** On answer tokens, the 7B's top-1 token is the label's 87.0% of the time ([results](Champion_Task/L2-step1-results/soft-labels/L2S1b/README.md)): 87.5% on building counting, 90.8% on damaged-object recognition, 89.5% on scene recognition, 92.6% on disaster type, 80.8% on road counting and 79.0% on relational reasoning. The real pace was about 2.4 s per question (2.0 s in session 3). Sessions 1 and 2 printed a wrong pace because Cell 6 divided by the questions still to do; the soft labels aren't affected. | **Decided 8 Nov: train two 3Bs, (b) soft labels and (c) the options rerun, and keep the better one by the rule fixed in roadmap L2** (501 held-out after-photos, 1,962 questions; counting judged only where the largest option is 20 or less; McNemar, then count error, then (b)). Next (option A, 19 Nov): delete the failed checkpoint on Hugging Face, then run 3 for both modes with the training notebook, which has step 2b's fix in place: (c) on account 1, (b) on accounts 2 and 3; then the held-out choice and the winner on the benchmark (account 2). Steps under "Needs you now". |
| L3 | 4-bit 3B with handoff to the 7B | **Steps 1–5 done (24 Nov, rerun with the overflow fix):** 4-bit 3B 44.49% (no loss against fp16 overall), 3.03 GB peak, 1.72 s per question against the 7B's 4.83 s. Calibrated with temperature 2.0 (error 0.40 → 0.12). By the fixed rule the 3B answers everything; a per-task split would reach 48.15% but needs the 7B loaded too. **Step 6 done (25 Nov):** on a laptop CPU, 4.67 GB at peak and 39.72% against the T4's 40.83% on the same 360 questions (p = 0.60), but 84 s per question ([laptop results](Champion_Task/L3-results/laptop/README.md)) | Kaggle GPU (account 3), then the PC | [l3-4bit-3b-handoff.ipynb](Champion_Task/l3-4bit-3b-handoff.ipynb), [l3-handoff-calibration.ipynb](Champion_Task/l3-handoff-calibration.ipynb); [results](Champion_Task/L3-results/full/L3/README.md), [hand-off](Champion_Task/L3-results/full/L3/handoff/README.md) | NF4 instead of AutoAWQ (ledger). Your calls: the per-task split or the 3B alone, and whether to speed up the laptop run. |
| L4b | Is L4's near-zero result EfficientSAM3 or our setup? | **Done 18 Nov: the setup works, and L4 stands.** The formal reading is "setup", only because RV-M scored the dog 0.325; the other two models found both objects. At low thresholds the masks blanket built-up areas (33–42% of each photo against 15% building) instead of outlining buildings ([results](Champion_Task/L4b-results/L4b/README.md); details in the ledger) | Kaggle T4, 18 Nov | Dry-run on your PC with fake detections: the scoring runs and each reading comes out as designed | Check A: the repo's own example photo, "dog" and "person". Check B: 21 satellite photos at thresholds 0.5–0.05 and three prompts, against SAM 3's 0.2812 on the same photos. Reading fixed in its first cell: setup, domain (below 0.10), calibration (0.20 or more), or partly. |
| L4 | EfficientSAM3 against SAM 3 | **Done 18 Nov (run 2): no student passes.** Building IoU 0.010–0.054 on the 605 clean pairs, against SAM 3's 0.6302; 56–94% of photos got no detection | Kaggle T4, 18 Nov | [l4-efficientsam3-building-finding.ipynb](Champion_Task/l4-efficientsam3-building-finding.ipynb); [results](Champion_Task/L4-results/L4/README.md). Checkpoints filled 100% of each model; SAM 3's reference reproduced. 0.59–0.71 s per photo on a T4 (about 3× SAM 3), but 5–25 s on a 4-thread CPU. Details in the ledger. | Tests EfficientSAM3's three released full models (EV-M, RV-M, TV-M: 89–95M parameters against SAM 3's 841M) as building finders on the 605 clean validation pairs. Rule fixed in the notebook's first cell: Building IoU at least R9's 0.5905 and within 0.05 of SAM 3, faster and lighter than SAM 3 on the T4. |

### Housekeeping

| ID | Task | Status | Where | Result | Next step |
|---|---|---|---|---|---|
| — | Commit this week's work to git | Done | Your PC, pushed 19 Oct as `1b33574`, 22 Oct as `a736299` and `56df1c5`, 26 Oct as `5ff744c`, 28 Oct as `bd934391b` (after `7505d2a29`, the rename of Aryan's `BDC_Results.`), and 20 Nov as `1a5f38094` (E7 steps 3 and 3b, L0b, the Kaggle runner, 119 files; Ridita's T2 step 5 inputs are on GitHub since then) | `Essential_task_delegation\` and `others\`, plus `.gitignore`, `README.md` and `UPDATE.md` whenever they're modified (your rule, 19 Oct). The `.gitignore` was updated 19 Oct, so these stay local: bulk masks and maps that no notebook reads, L2 step 1's 71 MB training file, personal samples, the next report's draft and the editor's local settings. | Next commit: same scope, when you ask. |
| — | Update the roadmap and README with these results | Not started | — | — | Say when. |

## Change log

- **22 Nov 2026: the runner restarts a failed session by itself, once (your yes).**
  - **When:** a session ends as an error and Hugging Face holds a newer complete checkpoint with finite losses. Then the next session continues from it, and a Windows notification says so ("restarted by itself").
  - **It still stops on:** a second failure before a session passes, a cancelled session, or a log naming full storage or a GPU out of memory. `-Retry` resets the one restart.
  - **Tested** on the real repository and the two real crash logs: mode (b)'s GPU stall would have continued from checkpoint-140; the full-storage crash is refused. The self-test passes, and `-Check` runs.
  - **Why:** the GPU stall of 21 Nov left mode (b) idle for 17 h. The runner stopped it as designed, and my watchers were off to save quota.

- **21 Nov 2026 (morning, later): H4 built and its smoke test started on account 4, at your choice of the public xBD copy.**
  - **Built:**
    - [h4-geobench-xbd-counting.ipynb](Champion_Task/h4-geobench-xbd-counting.ipynb), reusing E7 step 2's R11 and counting code, E5 step 1's fingerprints and L2 step 4's prompts and scorer, copied so those stay as they are;
    - `H4-inputs/`: GEOBench's 1,470 xBD questions at a pinned revision, your PC's hashes of its 5,598 xBD training photos, and step 5's package list;
    - the private dataset `tamannamou123/h4-inputs`.
  - **Checked on the PC:** all 1,470 questions are read, typed and scored right (five types of 210; every truth is one of its options; 210 pairs from ten xBD events), and the rules that never see the photo were measured on them.
  - **Updated:** the top, at a glance, the run board, H4's row, [the ledger](Task_Ledger.md) (two decisions) and the roadmap (H4, as built).
- **21 Nov 2026 (morning): T2b built and its smoke test started on account 4 (your go: "T2b, then H4").**
  - **Built:**
    - new files only (top of this file);
    - the ten scenes' rows, hot spots and list in `disasteller_offline/t2b_scenes/`;
    - their 20 photos downloaded from account 3's benchmark mirror (git-ignored, `.gitignore` updated);
    - `pip_constraints.txt`, which pins the 107 packages step 5 installed.
  - **Checked:** the dry run on all ten scenes, and the photos (20 PNGs at the table's sizes). The guideline index copied to account 4 is account 3's, unchanged; your PC's copy has a newer `guideline_index.py`.
  - **Updated:** the top, at a glance, the run board, T2b's row, [the ledger](Task_Ledger.md) (three decisions) and the roadmap (T2b, as built).
- **21 Nov 2026 (02:28–03:30): Hugging Face's storage filled and stopped mode (b). You freed 43 GB, and (b)'s checkpoint-80 was recovered, checked, uploaded and used to restart (b) (your choice).**
  - **Checked:**
    - the space (private storage 55.9 of 100 GB after your deletion);
    - checkpoint-80 against checkpoint-70 (top of this file);
    - the upload's sizes;
    - that both modes run.
  - **Done for the restart:** the runner was paused while its record for (b) was set to step 80. Then `-Retry b` started session 4 on account 3. A watcher wakes me when either mode's session ends.
  - **Updated:** the top, at a glance, the run board, [the ledger](Task_Ledger.md) (two decisions; L2), [Team_Status](Team_Status.md) (the 3B) and the roadmap (L2).
- **20 Nov 2026 (late night): R16c step 7, the super-resolution test, done and checked.** Its results are in `R16c-results/step7/` (the pattern), with its log. Its executed notebook is saved over the repo copy; it differs only in `SMOKE_TEST = False`. The two large tables (13–14 MB) are kept in git, like step 6's.
  - **Updated:** the top, at a glance, the run board, [the ledger](Task_Ledger.md) (its entry), the roadmap (R16c) and Research_Directions §8.8.
- **20 Nov 2026 (night): T2 steps 5 and 7 finished. Runs 3 and 4 done and checked, at your go.**
  - **Rule 2** (a damage count used for staff, teams or shelters is "misused") was built and tested, including the page-header fix. It was measured on every run beside rule 1, in [the step 7 notebook](Offline_RAG_KR2/t2_step7_number_check.ipynb), which now covers all four runs.
  - **Run 3 missed its expectation:** the 7B kept the counts when asked again.
  - **Run 4 passes everything:** the C4 flow now uses its own copies of the requests, and a last guard is in place, which never acted.
  - Each run has its own named notebook, saved with its outputs, and results in the pattern (`results/t2_step5_c4_fix2/`, `…_fix3/`). The code went up as dataset versions 3 and 4.
  - **Your calls this evening:** yes to rule 2 and run 3; both fixes and run 4; no to rewriting git history for the AI co-author line in Ridita's commit of 25 Oct (recorded in the ledger).
  - **Updated:** the top, the run board, "Needs you now" (items 3 and 4 decided), [the ledger](Task_Ledger.md), [Team_Status](Team_Status.md), the roadmap (§1b and T2), System_Design_Notes §6 and Paper_Audit's O3 note.
- **20 Nov 2026 (evening): the number check (T2 step 7) built; fixes (a) and (b) built; step 5's run 2 done and checked.**
  - **Built:** [number_check.py](Offline_RAG_KR2/disasteller_offline/number_check.py), with its own tests on run 1's sentences, and [t2_step7_number_check.ipynb](Offline_RAG_KR2/t2_step7_number_check.ipynb), run on your PC in Jupyter with its outputs. It found run 1 failing.
  - **Fixes (a) and (b)** went into `fixed_flow_c4.py`. The dry run passed, including a wrong first answer asked again.
  - **Run 2** ran in the named copy [t2_step5_c4_fix_run.ipynb](Offline_RAG_KR2/t2_step5_c4_fix_run.ipynb), with the code as version 2 of the private dataset. It passes the five rules and step 7. Its results are saved in the pattern, and its executed notebook over the copy.
  - **Found by eye after it passed:** damage counts reused as staff numbers in Turkey's reports ("Needs you now", item 3).
  - **Updated:** the top, at a glance, the run board (done on Kaggle and on your PC; later), "Needs you now" (items 1–3), [the ledger](Task_Ledger.md), [Team_Status](Team_Status.md), the roadmap (§1b and T2), System_Design_Notes §6 and Paper_Audit's O3 note.
- **20 Nov 2026 (evening, later): the executed notebooks are saved, and the runner saves them from now on; the notification is reworded (your go).**
  - **Why they were missing:** `kaggle kernels output` lists only the files a notebook writes, and `kaggle kernels pull` returns the notebook as it was pushed, without outputs. Kaggle keeps the executed copy as `__notebook__.ipynb` and hands it out through the call Kaggle Hub uses (`DownloadKernelOutput`), which the command line doesn't offer.
  - **Now:** [fetch_notebook.py](Champion_Task/kaggle-runner/fetch_notebook.py) fetches one version's executed notebook. The runner saves it next to each session's log, as `L2-step2-results/train-<mode>-<smoke or sessionN>/l2-step2-train-3b.ipynb`. A failure there is only logged, since the notebook is a record, not a check.
  - **Saved for the runs so far:**
    - the six L2 sessions that had ended: both smoke tests, both 1-hour trials and both sessions 2. Each was checked for the right mode, settings, start and stop step;
    - T2 step 5's notebook, saved over [t2_step5_c4_run.ipynb](Offline_RAG_KR2/t2_step5_c4_run.ipynb): the same 22 cells, now with their outputs.

    The training notebook `l2-step2-train-3b.ipynb` stays without outputs, since the runner builds each session's copy from it.
  - **The notification** now reads "L2 lane (c): next session not started", and the log says "STOPPED, no next session started". The runner never touches a running session.
  - **Checked:** the runner parses, the new function saved all seven notebooks, and the runner's `-Check` works with the changed command call.
  - **Updated:** the top (the runner's description) and T2 step 5's results README.
- **20 Nov 2026 (evening): the runner's false stop fixed; both 3Bs back in training.** At 17:35 and 17:41 the runner stopped both modes, saying `checkpoint-45` wasn't on Hugging Face. It was there; the runner had misread the list (top of this file).
  - **Fixed** in `runner.ps1`'s Hugging Face check, at the one function every check goes through.
  - **Checked** with the runner's own `-Check`. Both modes were set back to "running" in its state file, so the timer's 17:50 pass checked session 2 again and started session 3, with no session started by hand. The runner's log says what was done and why.
  - **Updated:** the top (run 3), the run board, [the ledger](Task_Ledger.md) (L2), [Team_Status](Team_Status.md) (O4, the 3B) and the roadmap (L2).
- **20 Nov 2026 (morning): R16c step 7, the super-resolution test, built (your go: "yes to this").**
  - [r16c-step7-super-resolved-crops.ipynb](Champion_Task/r16c-step7-super-resolved-crops.ipynb), built from step 6's notebook, which is unchanged. Before any run, its rule and its expectation are fixed in the notebook, [the ledger](Task_Ledger.md) and the roadmap.
  - **Dry run on your PC** (made-up photos, stand-ins for the graders and the SR models): every check passed, the outputs were written, and the path where the versions differ works. The SR models' code was checked without downloading them: Real-ESRGAN's architecture is built at small size, and Swin2SR's API is tried on a tiny random model in your venv's `transformers` 5.12.
  - **Updated:** the top, the run board (ready to run), "Needs you now" (item 2, the run steps), the roadmap (R16c), [the ledger](Task_Ledger.md) (its entry) and Research_Directions §8.8.
- **20 Nov 2026 (morning): T2 step 5 done and checked.**
  - The run took 19 min, not the 45–60 I estimated. The results went into the usual pattern, `Offline_RAG_KR2/results/t2_step5_c4/` (the unpacked zip and the log), with a README: the pass rules, the expectation against the result, and a first look at the numbers.
  - **Checked:** both labelled maps by eye, and the counts in every report against the facts, rebuilt on your PC from the same files.
  - **Kaggle's command line returns the notebook without its outputs,** so the executed copy isn't saved; the log holds everything it printed. *(Evening: saved after all, over the run notebook; see the entry above.)*
  - **Updated:** the top, at a glance, the run board (done; later), "Needs you now" (item 1, new), [the ledger](Task_Ledger.md) (T2 step 5's entry), [Team_Status](Team_Status.md) (O3, the chain, Ridita's files), the roadmap (§1b, E7, T2), System_Design_Notes §6 and Paper_Audit's O3 note.
- **20 Nov 2026 (morning, later): T2 step 5 built and started on account 3.**
  - **Built** in new files (top of this file). The dry run on your PC, with stand-ins for the 7B and the guideline search, covered both scenes. It checked that the grade section cites each grade's own guideline section, that a patch photo is never told "buildings", that no ground-truth field reaches the model, and that an unknown scene stops the run.
  - **Two fixes from the dry run:** each grade now cites its own EMS-98 section (before, all three could cite the first section found), and a map label near the right edge now sits left of its marker.
  - **Your choice: account 3, not account 4.** I uploaded the dataset (private) and started the notebook from your PC with account 3's stored token.
  - **Updated:** the top, at a glance, the run board (running, with L2's two rows brought up to date; later), and [the ledger](Task_Ledger.md) (the account decision).
- **20 Nov 2026 (morning): L2 run 3 started by the runner.**
  - Your one-repository Hugging Face token was checked (AbrarAlam, fine-grained, read and write on `AbrarAlam/disasterm3-qwen25vl3b-l2` only). Account 2 can't see account 1's token dataset, so it's private.
  - The test passed after one correction to the runner's checks.
  - The timer was installed (Task Scheduler, every 15 minutes, no window). Its first run started (c)'s 1-hour trial and (b)'s smoke test.
  - **Updated:** the top, at a glance, the run board, "Needs you now" item 0, [the ledger](Task_Ledger.md) (the token decision) and the roadmap.
- **20 Nov 2026: E7 step 3b and L0b done and checked; the runner's test stopped on the secret.**
  - **E7 step 3b:** built as one notebook, smoke-tested (40 validation and 100 test photos), then run in place on your PC; every check passed. A per-class table for check A was added after the smoke test showed the drop, to explain it.
  - **L0b:** checked against its rule and its expectation (both as above). Moved `L0b-vision-encoder-crop-test-results/` to `L0b-results/` and git-ignored its 824 MB adapter.
  - **The runner:**
    - all three tokens verified, each against its own account;
    - one bug fixed before the test: finding an input notebook needed its owner's token, and the usernames are now in the plan, which also catches a token stored under the wrong account;
    - `setup-tokens.cmd` added (double-click), and a switch to collect a session without starting the next;
    - the test stopped on the secret, and your choice is item 0.
  - **Updated:** the top, at a glance, the run board, "Needs you now", the rows for E7 and L0b, [the ledger](Task_Ledger.md) (E7 step 3b; L0b), [Team_Status](Team_Status.md), the roadmap, System_Design_Notes §6, Paper_Audit's O2 note and Research_Directions.
- **19 Nov 2026 (night): E7 step 3 done and written up; the runner for L2 run 3 built (your option (b)).**
  - **E7 step 3:** the results above. After the run, read-only checks on your PC explained both misses. The extra rows are touching buildings separated (same building area; small rows barely change). The hot-spot shortfall sits on photos without destroyed buildings.
  - **The runner:** [kaggle-runner/runner.ps1](Champion_Task/kaggle-runner/runner.ps1) and [setup-tokens.ps1](Champion_Task/kaggle-runner/setup-tokens.ps1). Its state, log, lock and pause switch are git-ignored (`.gitignore` updated); the tokens live outside the project.
  - **Checked:** the self-test, the 3B repository gone from Hugging Face, and the soft labels complete (your screenshots: 78 shards on Kaggle, 78 on your PC).
  - **Found stale and fixed:** T2's row still said its quality-fix run was ready to run (done 17 Nov); E7's row still said "needs your decision"; O3's row said the parts don't come from one method.
  - **Updated:** the top, at a glance, the run board (running, ready, later, done on your PC), "Needs you now" (items 0 and the optional checks; run 3's steps 0 and 1 settled), the goals (O2, O3), the rows for E7, T2 and H2, [the ledger](Task_Ledger.md) (E7 step 3's entry; the runner decision), [Team_Status](Team_Status.md), the roadmap, System_Design_Notes §6, Paper_Audit's O2 note, Phase2_Plan and Research_Directions.
- **19 Nov 2026 (night): your decision, option A for the 3B; the changes went into the original notebook.**
  - A named copy (v2) was built first. On your call, its changes went into [l2-step2-train-3b.ipynb](Champion_Task/l2-step2-train-3b.ipynb) itself, with the notebook-edit tool, and v2 was deleted:
    - step 2b's fix;
    - the faster lookup;
    - `.detach()` on the logged losses;
    - the README title;
    - a "Changed on 19 Nov" section in Cell 0.
  - **The checkpoint folders stay `b/` and `c/`,** because you delete the failed checkpoint on Hugging Face. That also matters for steps 3 and 4, which read the finished adapters from `b/final` and `c/final`; v2's `b2/final` would have needed them changed.
  - **Checked:** the edited cells equal a version built from a snapshot (only the final line break of Cells 3 and 5 differs). In the dry run, the lookup finds the same files and only the one layer switches to full precision.
  - **Also deleted, at your request:** the failed run's local log. Its facts are in the ledger, and the log stays on Kaggle.

  **Updated:** the ledger (decisions), the top, the run board, "Needs you now" (run 3: the v2 steps), Team_Status and the roadmap.
- **19 Nov 2026 (night): L2 step 2b done and checked.** All 7 overflowing examples break at one vision layer, and keeping it in full precision fixes them at no cost; learning works with it. Every cell printed its ✓ line.
  - **Moved:** the download (`Champion_Task/l2-step2b-fp16-overflow-diagnostic-results/`) into `L2-step2-results/fp16-diagnostic/L2S2b/`.
  - **Updated:** the top, at a glance, the run board, "Needs you now" (run 3), [the ledger](Task_Ledger.md) (L2 step 2; its run 1 line still said running), [Team_Status](Team_Status.md) and the roadmap's measured line.
  - **Also on your PC:** OpenCV (`opencv-python-headless` 5.1.0) installed in the `cse499` venv at your request, for E7 step 3. NumPy is unchanged. `pip check` shows the venv's existing protobuf conflict (two Google packages want protobuf below 6), which isn't from this install.
- **19 Nov 2026 (night): your decision, C4 makes the damage map.** R11 maps the coarser xBD photos, and find-then-grade maps the sharper ones.
  - **Recorded:**
    - in [the ledger](Task_Ledger.md#every-option-in-plain-words-written-19-nov-for-the-decision): the decision, and every option in plain words (what it means, gives and costs, side by side, against the four goals);
    - in [System_Design_Notes §6](System_Design_Notes.md), the chain;
    - in the roadmap's E7 section and gate G6;
    - in Phase2_Plan;
    - in Paper_Audit's O1 note;
    - in [Team_Status](Team_Status.md): O1, the options and Ridita's T2 step 5.
  - **In this file:** the top, at a glance (no decision waiting), "Needs you now" item 1, the run board (E7 step 3) and the goals table. In that table, O1 is now met by C4, and O4's row had still said the soft labels were running.
- **19 Nov 2026 (night): L0b smoke test 1 (account 2) checked. The training works, but the scoring stopped on a package clash; fixed in a copy.**
  - **Training:** 2 steps on 24 crops. The loss fell from 1.53 to 1.41, `grad_norm` stayed finite, and the learning rate left 0. So the 7B trains its vision encoder in half precision without the 3B's NaN, at least on these crops. Peak memory was 9.6 GB.
  - **Cell 6 stopped:** `ImportError: Found an incompatible version of torchao` (Kaggle ships 0.10.0). The fix is to remove torchao in Cell 1, as L0's merge (26 Oct) and L2 step 3 do.
  - **Dry-run on your PC:** Cell 6's answer readers, and Cell 7 on made-up answers (12 and 300 buildings). It writes the tables, the paired tests, the verdict, the chart and the README.
  - **Next:** smoke test 2 from the fixed copy, then the full run (about 1.5 h, not the 2.5–3 h I guessed on 18 Nov).
- **19 Nov 2026 (evening): L2 run 1 complete. All 38,271 soft labels, checked; all three accounts free.**
  - **Session 3:** 5,135 questions in 2.85 h, 0 label mismatches, `complete: true`, the same teacher commit.
  - **Checked here:**
    - session 2's 67 shards are unchanged in the new download;
    - all 78 shards are well formed, with 38,271 distinct questions;
    - the 725,735 answer tokens and the 87.0% top-1 rate match the README.
  - **Moved:** the download (`Champion_Task/L2-step1b-soft-results/`) into `L2-step1-results/soft-labels/L2S1b/`.
  - **Corrected:** the at-a-glance line still listed Ridita's T2 quality-fix run as ready to run. It ran on 17 Nov and was checked on 18 Nov.
  - **Updated:** the top of this file, at a glance, the run board, the L2 step 2 row, "Needs you now" (runs 1 and 3), [Team_Status.md](Team_Status.md) (the 3B lines) and the roadmap's measured GPU line.
- **19 Nov 2026: L2 run 1 (soft labels for (b)), session 2 done and checked: 33,136 of 38,271 questions, 0 label mismatches.**
  - **Resumed correctly:** 16,400 done before, 16,736 in this session's 11 h (about 2.4 s each).
  - **Checked here:**
    - session 1's 33 shards are unchanged;
    - all 67 shards are well formed, with 33,136 distinct questions;
    - the answer tokens (616,852) and the top-1 rate (87.1%) match the README;
    - the teacher commit is the same as session 1's.
  - **Moved:** the download was in `Champion_Task/results/`; it's now in `L2-step1-results/soft-labels/L2S1b/`. The run notebook was saved over the built one.
  - **Next:** session 3, about 3.5–4 h.
  - **Updated:** the top of this file, the run board, the L2 step 2 row, "Needs you now" (run 1), [Team_Status.md](Team_Status.md) (the 3B lines, which still said Mode (c)'s training was ready) and the roadmap's GPU estimate (measured: about 25 h for the soft labels, not 5).
- **19 Nov 2026: Ridita's Layer 3 step 0 full run checked.** It passed all 7 checks (commit `36894c0e2`), and it agrees with E5's files:
  - the same 645 validation pairs, with the same true pixels per class;
  - the same pixel hashes for all 12,886 photos;
  - the same 40 leaks, and none new in any of the four combinations.

  Her proposal, Step 1's smoke test, falls within your go of 18 Nov. Updated: the top of this file, the Layer 3 item in "Needs you now", [Team_Status.md](Team_Status.md) (Ridita) and [System_Design_Notes.md §5](System_Design_Notes.md).
- **19 Nov 2026 (at your go): L2 step 2b built, the fp16 diagnostic for the 3B's training.** [l2-step2b-fp16-overflow-diagnostic.ipynb](Champion_Task/l2-step2b-fp16-overflow-diagnostic.ipynb): account 1, T4 ×2, about 45 min, estimated; not run yet.
  - **From the failed run's log** (deleted locally on 19 Nov; it stays on Kaggle, in account 1's run version):
    - 16 steps in 4 h 04 min of training, with `grad_norm` NaN and the learning rate 0 at every one;
    - `label_loss` NaN in 13 of 16, which puts about 1.3% of examples overflowing. A global batch of 256 then holds about 3, and one is enough to skip the update;
    - the data step took 33 min before training (105 s → 2,106 s), most of it checking image files one by one;
    - at step 10 it pushed `checkpoint-10` (no learning) to `AbrarAlam/disasterm3-qwen25vl3b-l2/c/checkpoints`. Step 2's Cell 2 would resume from it, so it gets deleted on Hugging Face before the first full run, and the restart starts at step 0;
    - the `accelerate launch` warning that `--mixed_precision` was set to `'no'` is harmless. The trainer turns fp16 on itself, and the learning rate stuck at 0 shows its gradient scaler skipping every update. Without the scaler, the NaN gradients would have been applied and the learning rate would have moved.
  - **Built:**
    - step 2's data rules, batches and loss are copied from its Cell 3 at build time, and the 3B is loaded as there;
    - the scan covers 440 examples, 50 per task and the 40 longest. The brief said about 200, which at 1.3% would show only 2–3 NaN;
    - the fixes run on the overflowing examples plus 15 others per task;
    - images are found from folder listings, with step 2's own counts still asserted;
    - the rule and the expectation are fixed in Cell 0.
  - **Dry run on your PC** (the `cse499` venv's CPU torch):
    - the image lookup matches file-by-file checks on 11 paths;
    - the sample has no duplicates, and Cell 4's self-checks pass;
    - on a toy model with Qwen's module names, Cells 5, 6 and 8 run end to end. The scan finds where each overflow starts, and (a) adds modules over 2 rounds until no NaN is left (4 → 0; clamping left all 4). Every undo restores the model, and the README is written.
    - Not tested here, for lack of a GPU: the 3B itself, bitsandbytes and the learning steps.
  - **Updated:** the top of this file, the run board (the failed run added to "Done on Kaggle"), the L2 step 2 row and "Needs you now", item 3. The other core docs change when the result is in.
- **18 Nov 2026 (night): Try it runs the before-and-after model; the 3B's training stopped; L0b reviewed; L4b checked.**
  - **Website:** Try it now runs the 8-bit before-and-after model (L1c, `r11_int8_static_keep1_3.onnx`), with two photo boxes: before, then after. A gallery button fills both, and the result has the before/after slider.
    - Three new facts, each tied to L1c's README: 33 MB; 0.263 destroyed and 0.573 mean IoU on the 605 clean pairs. The four places that said Try it reads only the after photo are reworded.
    - The parity check reads both photos. `onnx` was installed in Anaconda base to confirm the file's input and output.
    - **Checks:**
      - passed: the facts (46), types, lint, the build and the browser check (7 pages × 2 widths, nothing outside 127.0.0.1);
      - parity on Moore tornado 120: 99.9882% of pixels, passes;
      - parity on Santa Rosa 58: 99.8448%, **under the 99.9% rule**. The same 1,627 pixels differ with PNG copies, so it's the 8-bit arithmetic of the browser runtime against the native one, not decoding (T3 README).
    - About 5–9 s per pair in the browser.
  - **L2 run 3, the 3B on the options data (account 1): stopped after 4.3 h, with nothing learned.**
    - At step 10 of 211, `grad_norm` was NaN and the learning rate still 0: the trainer moves the rate only after a real update, so every update had been skipped.
    - One log shows `label_loss: nan` while the logged total loss stays finite (the trainer filters NaN out of it). Every example has answer tokens, so this is the half-precision forward pass overflowing on some examples, a known weakness of Qwen2.5-VL-3B in fp16. Our 7B trained fine in fp16 in L0.
    - It was also too slow: a step is a global batch of 256 at 912 s, so the epoch needs about 53 h, not the 20 h estimated.
    - **Needs a fix before any restart:** find the overflowing layer on a few examples, then keep it in full precision or clamp it. Consider a smaller share of the data per session.
  - **L0b reviewed, before any run (built by Gemini on 18 Nov):**
    - Its data and rule are sound. It rebuilds Part B's 300 buildings and asserts a 100% match, keeps the loss on the answer only, counts the LoRA modules exactly, and implements the fixed rule as written.
    - **Risks:**
      1. The same half-precision training as the 3B. The 7B was fine in fp16 in L0, but with the vision encoder frozen.
      2. The scaler's first steps are skipped, out of only 57 steps.
      3. About 2.5–3 h, not 1–1.5 h, at L0's speed.
      4. Its first cell claims a leak exclusion it doesn't do. It isn't needed, since the 300 buildings come from clean pairs.
    - **Before the full run:** a smoke test that checks the learning rate leaves 0 and `grad_norm` turns finite within a few steps.
  - **L4b checked:** see its row.
- **18 Nov 2026 (late): L4b built, at your go.** [l4b-efficientsam3-sanity-check.ipynb](Champion_Task/l4b-efficientsam3-sanity-check.ipynb), about 10 min on a T4, not run yet. It asks whether L4's near-zero result is EfficientSAM3 or our setup.
  - **Check A:** each model on the repo's own example photo, with "dog" and "person".
  - **Check B:** 21 satellite photos at four score thresholds and three prompts, against SAM 3's Building IoU on the same photos (0.2812).
  - **Reading and expectation:** both fixed in its first cell.
  - **Dry run:** on your PC, with fake detections, every reading comes out as designed.
- **18 Nov 2026 (night): L4 done; L2 step 1b session 1 done.**
  - **L4 (run 2):** no EfficientSAM3 model passes. Building IoU is 0.010–0.054 against SAM 3's 0.6302, most photos get no detection, and the CPU takes 5–25 s per photo. Full SAM 3 stays the finder and the 8-bit U-Net the field model. The ledger notes the one gap: no check that the setup finds objects in an ordinary photo (a 10-minute test).
  - **L2 step 1b, session 1:** 16,400 of 38,271 questions, 0 label mismatches. Two more sessions are needed: the printed 11 h projection is wrong, since Cell 6 divides by all the questions still to do.
  - **Folders renamed to the pattern:** `L4-results/L4/` and `L2-step1-results/soft-labels/L2S1b/`. The 40 MB of soft-label shards are git-ignored, since later sessions read them from Kaggle.
- **18 Nov 2026 (evening): L4 fixed for run 2; Team_Status brought up to date for Ridita.**
  - **L4 run 1** (built earlier today) stopped in Cell 1: `pip install -e` isn't seen by a running Kaggle kernel, so `import sam3` failed. The fix of Cell 1 that puts the clone on `sys.path` is kept. Checked against the repo (commit `bd0936c`): every `sam3` module the notebook needs is inside that folder, the missing optional packages are guarded, and the CPU path never calls a GPU-only kernel.
  - **Three more faults found and fixed before run 2, with no result seen.**
    - Cell 2 guessed the students from file names: it read `efficientvit-b0` as `b2` and could pick SAM 3.1 or stage-1 checkpoints.
    - Cell 5 kept the text encoder at 77 tokens, which the released 16-token checkpoints don't fit.
    - Cell 7 skipped the rule's memory condition.
    - The students are now the repo's three released full models, built as its README does. Each checkpoint must fill at least 95% of its model's parameters.
  - **Team_Status, Ridita:** her quality-fix run marked done and checked against her files, and her two questions answered: step 5 is hers, written with the table and hot-spot files as inputs; and her laptop tests go into the repository.
  - **At your request, later the same evening:**
    - the fixed L4 notebook replaced the project copy (the old one is kept in a temporary folder on your PC), and run 1's log `download.txt` is deleted;
    - `T3-gallery-export-results/gallery/` is out of git and ignored, since the site's `public/data/` holds the same 120 files;
    - R16c step 6's first cell now states seed 44's widened limit and why.
  - **Why R16c step 6 didn't help,** from its saved grades:
    - it changed 4.3% of grades, 1,481 for the better and 1,564 for the worse;
    - pairs shifted by more than 5 px were graded as well as well-aligned ones before alignment (0.818 against 0.820);
    - the grader's errors sit at the intact–damaged boundary and on SAM 3 outlines that aren't buildings.

    Details are in the ledger's step 6 entry.
- **18 Nov 2026: R16c step 6, L1c and L2 step 1c (run 2) done and checked; L2 step 1b (run 1) running on account 3; the website in screenshots; Noman's fixes checked.**
  - **R16c step 6 done (account 1, 18 min):** aligning crops at grading time doesn't help (V1 0.3048 vs V0 0.3066 Destroyed IoU on the 605 clean pairs; 10,000 redraws: −0.0018, 95% interval −0.0072 to +0.0029), so step 6b on the test pairs isn't needed. First try stopped in Cell 6 because seed 44's V0 differed by 0.0008 under `torch 2.11.0+cu130` vs `cu128`; `SCORE_TOL[44]` widened to `0.0015`. Moved to [R16c-results/step6/](Champion_Task/R16c-results/step6/README.md).
  - **L1c done (account 2, CPU, 2.2 h):** R11's 6-channel static INT8 export passes on both versions; `INT8 static, keep 1+3 FP32` (`r11_int8_static_keep1_3.onnx`, `33,163,619` bytes) wins at `1.35×` ONNX FP32 (`1,751 ms/image`), Destroyed IoU drop `0.0014` on all 645 and `0.0011` on the 605 clean pairs. Moved to [L1C-results/L1c/](Champion_Task/L1C-results/L1c/README.md).
  - **L2 step 1c (run 2) done (account 2, 3.0 h):** 806 kept of 2,249 answered (BDC 483 / 1,379 = 35.0%, DRE 253 / 699 = 36.2%, ORR 70 / 171 = 40.9%), inside the expected 700–900. Moved to [L2-step1-results/options-rerun/L2S1c/](Champion_Task/L2-step1-results/options-rerun/L2S1c/README.md). Unlocks L2 run 3 (`MODE = "c"`).
  - **L2 step 1b (run 1) running on account 3 (`redwannewaz`):** first try stopped at Cell 4 because `disasterm3-mirror` wasn't attached; re-run with it attached.
  - **[Wireframes/](Wireframes/README.md)** now holds 43 screenshots of the real build of 17 Nov, with a note on each: every page on desktop and phone, each How it works step, the building map's controls, layers, second method, six pairs and two panels. The 4 Nov wireframe page was removed (still in git history at `ffc9c9968`), and the folder moved here from the repository's root. Links in the roadmap and in this file updated.
  - **Noman's pushes of 17 Nov (`cec9b917d` to `4ac955001`)** fixed his review's sections 2 and 4 and most of section 5. Every number he changed matches its source file. Still missing: the line at the top of his README marking the site an out-of-date prototype. Recorded in his review, Team_Status and the ledger.
  - **R16c step 6** (aligned crops for the grader, built 17 Nov): run steps added under "Needs you now", item 1.
- **17 Nov 2026 (night): housekeeping, at your request.**
  - Four superseded October docs moved, not deleted, into [Archive/](Archive/): `segmentation_improvement_guide.md`, `mIoU_vs_Recall_Talking_Points.md`, `team_task_assignments.md` and `Team_task_ablation_audit_and_lead_execution_plan.md`. The one doc that linked them (Research_Directions) now points there.
  - Paper_Audit's three links to files that aren't in git now point to the committed CSE499A presentation (slide 22) and report (page 8), or name the local file.
  - `.gitignore` keeps the saved DhakaDriveX LinkedIn post and `Champion_Task/CSE499B Phase A Briefing.html` out of git.
  - The final report, poster, video and rehearsal wait for your go (timeline section).
  - Noman is offered the showcase website (his review's section 7; pushed).
- **17 Nov 2026 (evening): [Team_Status.md](Team_Status.md) written for the four teammates; Aryan's and Ridita's pushes of 17 Nov read for it.** Updated: the top of this file, "Needs you now" (items 2, 3 and 5, the push now covering the team status and the unpushed files of 4–11 Nov), the O3 row, the roadmap's T2 lines, the ledger (§9, Ridita and Aryan), and Aryan's and Noman's reviews (pointers to the status). Paper_Audit_and_Integration_Plan, Phase2_Plan, Research_Directions_Beyond_Finetuning and System_Design_Notes: nothing in them is stale by this, so no change.
- **17 Nov 2026: items 1, 2 and 3 of T3's work list done and checked, not pushed yet** (the map's zoom, pan, hide, search, folding panels and pointer card; print for a report; every problem Ridita's README lists now on the Reports page; a design and accessibility pass). Updated: the top of this file, "Needs you now" (item 5), the T3 row, [System_Design_Notes.md §4.6](System_Design_Notes.md), the roadmap's T3 status, the ledger (three decision rows), [Aryan's handover](Aryan_Task/T3_Website_Handover.md) (sections 2, 3.2, 3.5, the new 3.7, 5, 7, 8 and the assistant box) and the site's README. Paper_Audit_and_Integration_Plan, Phase2_Plan and Research_Directions_Beyond_Finetuning: nothing in them is about the website, so no change.
- **16 Nov 2026 (late): the seven pages pushed (`63d2e79e0`), and a numbered work list for 17 Nov written into "Needs you now", item 5** (the website polish left in Aryan's handover, the gallery export and the before-and-after model's 8-bit export, the booth API, the deploy, and showcase material). Updated: the top of this file and item 5. No other core doc said the work was unpushed, so no change there.
- **16 Nov 2026 (evening): T3's seven pages, 3D damage city, Try it and results charts built and checked.** Updated: the top of this file, the T3 row, "Needs you now" (item 5), [System_Design_Notes.md §4.6](System_Design_Notes.md), the roadmap's T3 status, the ledger (one decision row), [Aryan's handover](Aryan_Task/T3_Website_Handover.md) (sections 2, 3, 4, 5, 7 and 8: what is done and what is left for him) and the site's README. Paper_Audit_and_Integration_Plan, Phase2_Plan and Research_Directions_Beyond_Finetuning: nothing in them is about the website, so no change.
- **16 Nov 2026: T3 phase 1 built and handed to Aryan; features brought back from his prototype on real data.** Updated: the top of this file, the T3 row, "Needs you now" (item 5), [System_Design_Notes.md §4](System_Design_Notes.md) (new §4.6), the roadmap's T3 section and the ledger (decisions, Aryan's and Noman's entries). Paper_Audit_and_Integration_Plan, Phase2_Plan and Research_Directions_Beyond_Finetuning checked: nothing in them is about the website, so no change.
- **11 Nov 2026:**
  - **E7 step 2's results checked:** the choice of chain reopens. Its folder was moved to `E7-results/step2/` to match the naming pattern.
  - **E7 step 2b run on the PC, on your go:** the gap is noise, and the two models split by event. Its first run stopped at its own reproduction check, and the fix is recorded in the notebook.
  - **T2's offline proof** (Ridita, fixed flow) recorded and checked against her run notebooks; the T2 decision is settled.
  - **Noman's website reviewed,** in `Noman_task/Review_AeroRescue_site.md`.
  - **Update 4 written and compiled,** and the front-page README rewritten as the supervisor asked.
- **8 Nov 2026:**
  - **L2 decided and built:** two 3Bs, (b) and (c), with the held-out rule fixed before any run.
  - **T2 practice runs 2 and 3 recorded,** and the upload zips rebuilt for commit `0024ae8af`.

- **7 Nov 2026:** E6 done (2,007 clean pairs). The counting benchmark's options found to reveal the answer (a no-image rule scores 66.98%), so count error is added to E7's reporting. E7 step 1 run, step 2 built. L2 step 2's options (a), (b) and (c) written down, with (b) recommended, and my claim that training could learn the option pattern corrected. Repository links updated to `CSE499A-B`.
- **4 Nov 2026: L0b added to test later:** whether training the 7B's vision encoder helps. It has been frozen because the DisasterM3 paper's recipe freezes it, and training it has never been tested. A small crop test comes first, with its rule fixed in roadmap §7.

- **4 Nov 2026 (morning): first wireframes built** in `Wireframes/index.html` (removed 18 Nov; in git history at `ffc9c9968`): eight clickable screens plus three awkward states (no before-photo, facts missing, no GPU), no internet needed. Checked in headless Chrome at desktop and phone width (51 checks) and by eye. The folder is new and untracked, outside the usual `git add` scope.

- **4 Nov 2026 (later): focus set to the finder and grader, with parallel owners as suggestions (roadmap §1b); T3's wireframes can start now.** Update 3's corrected PDF pushed alone (`8b6fbd319`). Item 8's hidden link stays dead until `L2-step1-results/new-teacher/` is pushed. Stageshow skill installed globally for illustrations and animated demos on the story page, not in the project.

- **4 Nov 2026 (morning): one-chain plan written into the roadmap (§1b), with the guideline search in the chain; E7 and T2b added.** Update 3's two wrong lines fixed (the 7B's teacher answers are one sentence each, not reasoning; the open L2 step 2 choice is how the 3B learns from them). Stale rows here fixed: L2 step 1 is Done, T2 is Ready to run, and the Goals, run board and "At a glance" match. Ledger, System_Design_Notes, Paper_Audit, Phase2_Plan and Research_Directions got the same note.

- **4 Nov 2026 (night): E6 built** (the benchmark's test masks as a second, unseen test set) and dry-run checked; ready to run. The two rules settled on your PC first: 2,067 optical test pairs, 2,010 clean after leaving out copies of segmentation-pool images.

- **4 Nov 2026 (night): update 3 without Noman's section, and the file links in update 3 and the proposed solution set to white,** so the soft copies keep working links and the printed copies show none (your request).

- **4 Nov 2026 (later): update 3 and the proposed solution rewritten** to say concretely what each component is (inputs, training, output) and to link every result to its file on GitHub (your request); L2 step 1's new-teacher results checked and filed; `.gitignore` extended to its 68 MB training file.

- **4 Nov 2026: Aryan's and Ridita's 3–4 Nov pushes checked.** Aryan refiled v3 and v4 without the three corrections; Ridita built T2 steps 1–3 (DisasTeller on our local 7B), with the Kaggle proof run still to come. Ledger §9 and the feedback above updated; update 3's Ridita section now includes T2.

- **3 Nov 2026: Tamanna's Part B checked (neither 7B grades better than the grader); update 3 and the proposed solution drafted.** Details under Tamanna's item and the 5th-class item in "Needs you now".

- **28 Oct 2026 (update day): faux update 2 PDF and faux literature deck built.** Your part of the PDF covers Phase A only (E1, E2, D5/D5b, E3); the teammates' sections are kept from update 2. Details under the 5th-class item in "Needs you now".
- **28 Oct 2026 (night): L2 step 1 again built; guideline licences checked.**
  - `l2-step1-new-teacher.ipynb`, a named copy of the first run's notebook, built on your go and dry-run checked on your PC (the first run's subset reproduced, its 1,085 kept answers re-kept, resume and outputs tested). L2 step 1 marked Ready to run; the run board and "Needs you now" updated.
  - Licences read from each document's own copyright page or text, the arXiv page and the publishers' sites. The Sphere item became the guideline-texts decision, with four options.
- **28 Oct 2026 (later): teammates' 27 Oct pushes reviewed.**
  - Ridita: retrieval test recounted (27, 20 and 25 of 30), the internet-off Kaggle run's metadata and outputs checked, the offline DisasTeller copy compared with the original. No secrets or tool traces in her folder.
  - Aryan: v4's per-question files rescored on your PC, with R11's table alone, paired tests and E5's clean filter. No secrets or tool traces.
  - Tamanna: the two committed demo runs, their tiles against the validation split and E5's list, and the VLM's answers checked. No secrets.
  - Recorded in the ledger (§9), the roadmap (T2 steps 4, 4b and 6), System_Design_Notes §2.2 (why counts skip the VLM), the T2 row and "Needs you now".
- **28 Oct 2026: L0 step 2's verdict (kept) and R16c step 5b (O1 met on the three-seed mean only).**
  - The new 7B's parts A and B and step 5b downloaded and checked: every run notebook matches its build except the settings it was told to change; R11 reproduces; step 5b's rows rebuild its maps.
  - Moved into the pattern: `L0-step2-new-2results/` → `L0-step2-results/new-partA/`, `L0-step2-new-results/` → `new-partB/`, `R16c-step5b-third-grade-results/step5b/` → `R16c-results/step5b/`; the run notebooks renamed `l0-step2-full-size-rescore-new-partA.ipynb` and `-new-partB.ipynb`.
  - The verdict computed on your PC on all, clean and strict questions, with paired tests. L0 and R16c marked Done; the run board, "Needs you now" and the GPU plan updated. All four accounts are free.
  - Pushed on 28 Oct: `7505d2a29` (the rename of Aryan's `BDC_Results.`) and `bd934391b` (this week's work, the update 2 PDF and the literature review deck).
- **27 Oct 2026: Phase A re-checked for the supervisor update.**
  - E1's numbers all reproduce from its per-image counts. On the 605 clean pairs, 57.7% of R9's misses are called background (58.4% with TTA), so Gate G2 holds.
  - R12's extra tiles, checked by content against all 645 validation pairs: 2 twins outside E5's 40, so R12 trained on 42 leaked pairs. Its verdict stands. Recorded in the E5 README, the ledger (R12) and the roadmap (E5, R12).
  - E3 on clean data: SAM 3 0.6302 against R9's 0.5905, so Gate G3 holds. E2's verdict can't change (its drop is five times the leak's effect).
- **27 Oct 2026 (night, later): L0's merge done (run 2, account 3, 10 min).**
  - Every check passed: exactly the 196 adapted projections changed, of 729 weight tensors; no inf or NaN; the new 7B (7 files, 16.6 GB) is public on Hugging Face with every file's size matching.
  - Results moved from `l0-step2-merge-results/` to `L0-step2-results/merge/`. The downloaded run notebook replaced `l0-step2-merge.ipynb`; its code matches the build.
  - The new 7B's parts A (account 4) and B (account 2) can start now. Account 3 is free.
- **27 Oct 2026 (night): 5th-class deliverables.**
  - `others/CSE499B_update_2.tex` and `.pdf`: progress report update 2, 2 pages, in update 1's format.
  - The literature review deck: 21 slides, one per paper for 16 papers, as a web deck to export as PPTX.
  - Both are listed under "Needs you now" with the remaining steps (print, export, push).
- **27 Oct 2026 (later):** the merge's run 2 is running on account 3 and R16c step 5b on account 1. Accounts 2 and 4 are free.
  - The new 7B's evaluation now uses the re-score notebook's own two parts, so account 3 isn't needed: A (BDC, BBR) on account 4, B (DRE, DSR, DTR, ORR) on account 2.
  - Both start once the merge has pushed the model. Their run steps are under "Needs you now".
  - The run board is updated.
- **27 Oct 2026:** the merge's run 1 (account 3) stopped in Cell 2 on a check of mine.
  - Peft saves the 196 adapted modules as 88 name patterns, so the check misread a correct adapter. Nothing was merged or pushed.
  - Cell 2 now counts the adapter's 196 LoRA pairs. It was dry-run again on a model where peft shortens the names, and run 2's steps are under "Needs you now".
  - Run 1's log moved to `L0-step2-results/merge/run1-stopped-at-cell2/`. The fixed, output-free notebook replaced the downloaded run version.
  - **Account 4 (Tamanna's, 28.5 GPU h) added.** The new 7B's evaluation parts move to accounts 4, 2 and 3.
  - Sphere item: its text is still in the tracked `guideline_chunks.jsonl` (61 chunks).
  - Updated: the ledger, the roadmap and System_Design_Notes.
- **26 Oct 2026, 17:30:** your go ("build 1 and 2"). Two named copies were built, dry-run checked on your PC, and marked ready to run.
  - `l0-step2-merge.ipynb`: the training notebook's Cells 1, 2 and 6, with torchao removed and peft pinned to 0.21.2.
    - It downloads checkpoint-28's adapter only, and checks the weights before pushing.
    - Its dry run: a tiny model, a random adapter and a stand-in Hugging Face. It merged correctly; a bad adapter was stopped before the push.
  - `r16c-step5b-third-grader-seed.ipynb`: step 5 with seed 44.
    - Additions: clean scores, 6-decimal log-probabilities, a rebuild check and O1's verdict rule.
    - Its dry run: Cell 10 on step 5's real data reproduced R11 and seed 42's clean 0.3161; Cells 9 and 10 ran end to end on synthetic images.
  - **Correction:** step 5b takes about 2.5–3.5 h, not 1 h. Step 5's masks and crops alone took about 2 h.
  - Updated: the run board, Needs you now (with run steps), the R16c and L0 rows, the ledger, the roadmap and the E5 README.
- **26 Oct 2026, 15:45:** checked the downloads of E5 steps 1 and 2, R16c step 5 and L0 session 3b, plus Ridita's pushed `audit_outputs/`.
  - **Moved into the pattern:** `E5-step1-results/E5-step1/` → `E5-results/step1/`; `E5-step2-results/` → `E5-results/step2/`; `R16c-step5-results/` → `R16c-results/step5/` (each with its `__huggingface_repos__.json`); the L0 log → `L0-step2-results/train-session3b/`. The run notebooks replaced their output-free versions, as before.
  - **E5 done.** Every affected score was re-scored, with two numbers each.
    - O1 on clean data rests on R16c step 5's SAM 3 map (0.3161 and 0.3051).
    - R11 lost twice as much to the leak as the after-only U-Nets.
    - O2's counting is 32.47% on clean questions.
  - **R16c step 5:** doesn't replace step 2. Seed 43's file rebuilds its maps only to within 0.0012; the cause is unknown, and the lower value is used.
  - **L0:** training complete; the merge failed on torchao. A merge-only copy is proposed.
  - **Decisions added to "Needs you now":** O1's claim (step 5b recommended), the merge copy, and the AI-trace lines in Ridita's README. The Sphere item now notes that her commit removed the PDF.
  - Also updated: the run board, goals, task rows for E5, R16c and L0, the ledger, the roadmap, the E5 README, System_Design_Notes, Paper_Audit, Phase2_Plan and Research_Directions.
  - Graders (`*.pth`) stay local and git-ignored. No checkpoints were downloaded, so nothing to delete.
- **26 Oct 2026, 10:45:** Ridita's `val_train_leaks.csv` arrived. It matches `leaked_pairs_40.csv` exactly (40 pairs, the same twins and destroyed pixels), so the clean scores of 10:30 stand. Noted in the E5 README, the ledger and Ridita's prompt file.
- **26 Oct 2026, 10:30:** Ridita's audit README settles E5's count at 40: our 21 plus 19 whose socal_fire side isn't in xBD tier 1.
  - The list is saved as `E5-results/E5/leaked_pairs_40.csv`. It matches her 155,812 destroyed pixels and E1's per-image ground truth.
  - Clean scores without the 40: R16c 0.2838–0.2980 (O1 not met on clean data), R9 with TTA 0.2874; G2 still holds.
  - Still to come: step 2 (R11 and R11s7) and step 1 (the benchmark).
  - Updated: the E5 README, ledger, roadmap, System_Design_Notes, Paper_Audit, Phase2_Plan and Research_Directions.
- **26 Oct 2026, 10:00:** E5's re-score widened: every score a leak touched gets a clean version, with no 1% threshold (validation leak: R16c steps 2/3/5, R16, R11, R11s7, R9, R1, R9s7, E2; benchmark copies: L0 steps 1 and 2, H1 V1/V2/V2b, H2, R16c step 1's counting). R2–R8 and R10 aren't re-scored, reason in the ledger's E5. Roadmap E5 step 3 and the ledger updated.
- **26 Oct 2026, 09:30:** E5 extended with no GPU run, using E1's saved per-image counts:
  - **Clean scores:** R9, R1 and R9s7 have clean scores now. R9 with TTA goes from 0.3001 to 0.2937 without the 21 leaked pairs.
  - **E1's decision still holds:** 58.7% of missed destroyed pixels are called background without the 21 pairs, against the 40% rule, so R11 would still have gone first.
  - Recorded in [E5-results/E5/README.md](Champion_Task/E5-results/E5/README.md) and the ledger's E5 section.

- **26 Oct 2026, 09:25:** E5 step 1 ([e5-step1-hash-check.ipynb](Champion_Task/e5-step1-hash-check.ipynb)) and step 2 ([e5-step2-per-image-counts.ipynb](Champion_Task/e5-step2-per-image-counts.ipynb)) built, and both dry-run checked on your PC.
  - **The data:** your real `train_release.json` and DisasterM3 masks, with stand-in images.
  - **The split check passes:** 6,443 pairs; 645 validation pairs, 560 of them from xBD; 1,808,111 destroyed pixels. All of the PC check's 21 pairs are in validation.
  - **Planted copies:** every one was found as designed and nothing else matched. They were the known twin, an identical after-image, a recompressed before-image (listed as a near-copy, not counted), and benchmark copies flagged on the right questions.
  - **Step 2** ran with a stand-in model, since `segmentation_models_pytorch` isn't installed on your PC, and wrote all its files.
  - **Ready to run** on account 2; the run steps are under "Needs you now".

- **26 Oct 2026, 09:00:**
  - **Running:** L0 session 3b on account 3, and R16c step 5 on account 1.
  - **E5:** go given for step 1 (hash check) and step 2 (per-image counts), both being built for account 2. E5 now has a row here, a section in the ledger and one in the roadmap.
  - **The leak caveat carried everywhere O1 was stated:**
    - the ledger and roadmap (R16c steps 2 and 3);
    - System_Design_Notes §5;
    - snapshot notes at the top of Paper_Audit §2, the roadmap's §1, Phase2_Plan and Research_Directions.
  - **T2:** step 4 now names Ridita's hybrid search (meaning plus keywords), and a new step 4b tests it against each half alone before it's wired in. System_Design_Notes §1 and §2.1 updated to match.
  - **Open offers** are now listed under "Needs you now".

- **26 Oct 2026, 08:17:**
  - Teammates' pushes reviewed file by file. What's useful from each (Ridita's offline search and audit findings, Aryan's counts-in-the-prompt results, Tamanna's crop idea and two lessons) is recorded in [Task_Ledger §9](Task_Ledger.md), with pointers in the roadmap's T2, R11 and R13.
  - No number from Tamanna's Plan 2 is used: none traces back to a recorded run of the committed code.

- **26 Oct 2026, 07:18:** The prompt for Ridita (collect the leak and BRIGHT audit files, above all `val_train_leaks.csv`) saved as [Ridita_Task/E5_leak_audit_prompt.md](Ridita_Task/E5_leak_audit_prompt.md) and linked from E5 under "Needs you now".

- **26 Oct 2026, 07:10:** The work since 22 Oct pushed as `5ff744c` (39 files): H2b's results in their new folder, E5's leak check, the T3 browser test kit, System_Design_Notes and the doc updates, plus the TimeSpot PDF (added with `-f` past the lit-review folder's ignore rule; arXiv licenses it CC BY 4.0). No teammate had pushed since `a33aa8b`, so nothing was rebased. The saved LinkedIn post (`.mhtml`) stays local.

- **26 Oct 2026, 06:06:**
  - Teammates' pushes since 22 Oct, checked:
    - Ridita added `Offline_RAG_KR2/` (offline guideline search for DisasTeller, combining meaning and keyword search over six guideline sources, plus a building counter for R1's masks) and the corrected audit PDF, and deleted four files in her BRIGHT folder (no links in our docs broke).
    - Aryan added `BDC_PIPELINE_REPORT_v3.md` and a TEOChat notebook. Given counts from ground-truth masks, the fine-tuned 7B answers 96.5% of 1,701 optical counting questions; with counts from the old B1 U-Net, 24.0%.
  - E5 opened: the audit's train/validation leak was checked locally (21 leaked pairs against the audit's 40), and R16c was re-scored without them; O1 is now "at risk". Results in `Champion_Task/E5-results/E5/`.

- **26 Oct 2026, 03:06:** TimeSpot (ICML 2026) recorded in Paper_Audit §4.15, with its citation and BibTeX, and its PDF added to the lit review folder. Its methods were added where they'll be used and cited: L3 (a calibration check before the handoff threshold), H2c (RC-AUC) and T2 (a consistency check of report numbers); also System_Design_Notes §2.4 and §3.6, and the ledger.

- **24 Oct 2026, 06:19:** new section "Pace since Phase A, and the timeline to the showcase": the pace measured from the run board (26 Kaggle runs and 75.5 GPU hours in 6 days, limited by quota), the remaining work in GPU hours, and a projected week-by-week timeline to about 15 Dec.

- **24 Oct 2026, 06:08:**
  - New task H2c (your go): a second try at free-form questions, with its pass rule fixed now and a fallback to the system as it was. Roadmap, ledger and tracker updated.
  - The browser test kit is in `Champion_Task/T3-browser-test/` for teammates and their AI helpers (scripts, pinned packages, results, a README with caveats and an audit checklist). It was re-run end to end from a fresh copy: same output, slower timings (INT8 4.0–5.5 s per image), still within the limit.
  - Final showcase about 15 Dec (tentative). Layer 3 to be decided in mid-November.

- **24 Oct 2026, 06:05:** System_Design_Notes §3.7 added: how eight remote-sensing VLM projects handle and score free-form questions, and what H2b did and didn't rule out (descriptive questions answered by the VLM were never tested).

- **24 Oct 2026, 05:56:**
  - T3's in-browser feasibility test passed on this PC: L1b's INT8 model ran in Chrome and Edge with ONNX Runtime Web in 2.1–3.7 s per image, with output identical to the native run. INT8 on WebGPU failed (an unsupported operation); full precision on WebGPU took 1.1–1.4 s. Details in System_Design_Notes §4.3.
  - System_Design_Notes §3.5–3.6 added: what the literature shows on reliable text-to-SQL, and how H2b scored, with the alternatives and the penalty sensitivity table.

- **24 Oct 2026, 05:44:** your decisions recorded: T2, T3, L0 and L2 come before Layers 2–4, and a 3D damage city goes into the T3 website. The layer estimates and the open choices (Layer 3 if time allows; Layer 4 and real 3D as future work) are in System_Design_Notes §5.

- **24 Oct 2026, 05:42:** your T3 decisions recorded: you build the website, you choose the name and look later, and the in-browser segmenter will be tried after a feasibility test (pass rule fixed in System_Design_Notes §4.3). Roadmap, ledger and design notes updated.

- **24 Oct 2026, 05:34:** T3 re-planned (your go): a public showcase site, and an interactive, animated demo website on Vercel with a live offline mode at the booth. The reasoning, including what last season's winner (DhakaDriveX) showed, is in [System_Design_Notes.md](System_Design_Notes.md) §4; the build steps are in the roadmap's T3 section.

- **24 Oct 2026, 04:32:** new [System_Design_Notes.md](System_Design_Notes.md): the agent frameworks (LangChain, LangGraph, LangSmith), DisasTeller's offline and online modes for T2, and why free-form SQL waits after H2b. Linked from the roadmap (T2 step 6, H2b) and the ledger (H2b).

- **23 Oct 2026, 15:41:** H2b added to [Task_Ledger.md](Task_Ledger.md) and marked done in the roadmap (§7, with its result).

- **23 Oct 2026, 15:35:**
  - H2b done on Noman's account (47 min, all 8 configurations). Checked: the run notebook's code matches ours cell by cell, the table is R11's (117,687 buildings), and the package versions match the smoke tests.
  - Noman pushed the results as `Champion_Task/H2b - Results/` and the run notebook as `Noman_task/h2b-task-notebook-with-output.ipynb`. They were moved to [H2b-results/H2b/](Champion_Task/H2b-results/H2b/README.md) and over the output-free `h2b-sql-agent-graded-test.ipynb`, as with H2's run.

- **22 Oct 2026, 18:26:**
  - H2b's full run handed to Noman, on his own Kaggle account. The notebook (`SMOKE_TEST = False`) and H2's table on GitHub match the local copies.
  - This week's work pushed as `a736299` and `56df1c5`. The second push was first rejected because Tamanna had pushed three commits (her Plan_2 and DisasterVQA folders only). It was rebased onto them; no files in common.

- **22 Oct 2026, 09:50:** session 3a's download `L0-step2-results/results` was renamed to `L0-step2-results/train-session3a/`. Its `checkpoints/` (checkpoint-24 and checkpoint-25, 1.9 GB) were deleted after the log's push line and a sha256 match with Hugging Face.

- **22 Oct 2026, 09:30:**
  - H2b's smoke run was downloaded over the main notebook. It's kept as `Champion_Task/h2b-sql-agent-graded-test-smoke.ipynb`.
  - The main notebook was rebuilt cell by cell, output-free, with `SMOKE_TEST = False` and Cell 9's generation fix. A machine check confirmed every other cell is identical to the smoke run.

- **22 Oct 2026, 08:40:**
  - Session 2's download `L0-step2-results(1)` was moved to `L0-step2-results/train-session2/`.
  - Its `checkpoints/` (checkpoint-20 and checkpoint-24, 1.9 GB) were deleted under the standing rule. The run's log confirms the pushes, and the sha256 of each adapter and optimizer file matches Hugging Face.
  - H2's results are in `H2-results/H2/` (already in the pattern).
  - H2b's smoke test now also loads the base VL-3B.
  - R16c's status was corrected from "Running" to "Needs rerun".

- **22 Oct 2026, 01:20:** H2b built in `Champion_Task/` and added to the roadmap (§7, after H2). The local check's scripts are in a temporary folder, not the project.
- **22 Oct 2026:** the 8 papers H2b cites were added to `others/lit review_research papers/` as PDFs named by their titles:
  - Zhong et al. (EMNLP 2020) and DAIL-SQL (VLDB 2024), in their published versions;
  - TrustSQL, EHRSQL 2024, Dr.Spider, Rajkumar et al., Self-Debugging and Qwen2.5-Coder, from arXiv.

  Each was checked against its first page (title and authors). The folder is git-ignored, so they need `git add -f`.

- **21 Oct 2026, 21:01:** L0 training session 2 failed (account 3, committed about 19:42, crashed 20:41).
  - The log is `Champion_Task/l0-step2-topup-training.log`; the notebook with its outputs is `l0-step2-topup-training.ipynb`.
  - Restore 111 s, data 16 min, model load 1 min. Step 16's forward and backward passes ran (about 39 min); its optimizer update failed on both ranks in bitsandbytes' `cprefetch`.
  - The paged-flag cause was checked on your PC: `torch.save` and the optimizer's reload both keep `is_paged`.
  - Fixed Cell 2 (whole cell): `optim = "adamw_bnb_8bit"`, `time_limit_h = 5.0`.

- **21 Oct 2026, 20:25:** after the audit of Tamanna's and Noman's pull.
  - **Restored**, byte for byte from commit `1b33574`, because the pull had deleted them: Tamanna's `Plan_1/` (3 files) and `Plan_3/` plan, and `others/lit review_research papers/DisasterVQA.pdf`. The PDF is git-ignored by the folder rule, so it needs `git add -f` to stay tracked.
  - **H2 run copy built** in `Champion_Task/`: R11 with 8-view TTA instead of R9, a 20 px minimum for every class, `dtype=` instead of `torch_dtype=`, and the comparison with H1 V1 kept for information only.

- **21 Oct 2026, 20:05:** cleanup of `Champion_Task`, by your decision. It went from 13.4 GB to 3.5 GB.
  - **Deleted:**
    - `last.pth` and `best_by_val.pth` in all 13 U-Net run folders (26 files, 7.0 GB). All runs are finished; `final_model.pth` stays in each folder.
    - L0 session 1's local `checkpoints/` (checkpoint-12 and checkpoint-15, 1.95 GB). Both are on Hugging Face (`AbrarAlam/disasterm3-qwen25vl7b-qlora/l0s2/checkpoints`), confirmed by the run's push lines.
  - **`.gitignore`:** new rule `Essential_task_delegation/Champion_Task/**/checkpoints/`. Before it, L0's checkpoints weren't ignored.
  - **Standing rule from now on:** once a run's log confirms its checkpoints were pushed to Hugging Face, the local copies are deleted at once and kept git-ignored.
  - **You deleted** `R2-results/_output_.zip` (0.9 GB, an exact copy of `_output_/`). That's included in the 3.5 GB.
  - **Not deleted (not decided):** `R1(repeat)-results.zip`, R2's 114,773 cut-outs, step 4's masks, superseded masks and maps, the D5 zips, the duplicate `.txt` logs.

- **21 Oct 2026, 01:45:** your downloaded logs.
  - **L0 training, Version #7 (account 3), committed about 17:50 on 20 Oct:**
    - data took 1,861 s (6.7 min in the 13:12 run);
    - step 1 done at 4,368 s: 2,448 s per step, loss 0.5635;
    - out of memory in step 2's backward pass at 4,518 s;
    - the `StepOnCpu` fix removed the step-1 crash; the remaining gap is about 40 MiB.
    - **Fix:** `paged_adamw_8bit` in Cells 2 and 3; `time_limit_h` back to 10.0 from your 10.6.
  - **R16c step 5 (account 1):**
    - "Unique images" took 3,524 s and "Built 6,443 pairs" 29,326 s;
    - stopped in Cell 6 with account 1 at 0 GPU hours; no outputs.
  - The `.txt` files you downloaded are byte-identical copies of the `.log` files.

- **20 Oct 2026, 17:30:** L0 step 2's training, session 1, failed. Your log: `Champion_Task/l0-step2-topup-training.log`, with the failed run in `l0-step2-topup-training.ipynb`.
  - **What failed:**
    - setup went fine: data 7,018 examples, model 6.5 GB on GPU 0;
    - at the first step, both T4s ran out of GPU memory. GPU 0 asked for 832 MiB with 13.95 GiB already allocated of 14.56 GiB; GPU 1 asked for 220 MiB in the backward pass;
    - Cell 5's assert then failed, as the subagent had predicted for a crash.
  - **Cause, checked in the installed `transformers` (5.12.1) and `accelerate` (1.14.0) code:**
    - `Trainer._run_epoch` calls `get_batch_samples` for all 128 micro-batches of a step;
    - accelerate's data loader sends each one to the GPU (`send_to_device`);
    - full-size images are about 26 MB each in float32, and some examples have two.
  - **Fix:**
    - a `Trainer` subclass whose `get_batch_samples` moves each batch to the CPU as it's collected, with `pixel_values` in fp16, which the model casts them to anyway (`pixel_values.type(self.visual.dtype)`);
    - `training_step` moves each batch back to the GPU in turn.
  - **Tested on your PC:** `l0s2_cpu_batches_check.py`, a temporary script outside the project, confirmed CPU batches, 16 of 16 micro-batches trained, 2 steps of 8, and loss tokens counted.
  - L0 marked "Needs rerun".

- **20 Oct 2026, 13:15:** your decision: L0 step 2's training keeps the equal replay (A, 7,018 examples, about 19.5 h). L0 marked "Ready to run", with session 1 on account 3.
  - The notebook checks the time limit at each step's end (about 43 min per step), so a session can overrun `time_limit_h` by up to about 45 min. With about 20 min of setup and Kaggle's 12 h cap, the limit stays at 10.5 h or below.
  - At the measured speed, 10.0 and 10.5 both stop after step 15.

- **20 Oct 2026, 13:05:** the training's smoke test done on account 3 (`l0-step2-topup-training.ipynb` now holds it).
  - **Checks:**
    - versions as planned;
    - config pushed to Hugging Face, so the account's token can write;
    - 2 of 2 steps on both T4s, losses 0.844 → 0.461;
    - peak memory 14.7 GB on each GPU, including the longest example (3,092 tokens);
    - no merge, as intended.
  - **Projection:** 10.0 s per example, so 19.5 h for 7,018 examples, above the 7–14 h estimate. The tracker's rule for this case: you choose two sessions as planned, or a smaller replay.
  - L0 marked "Needs your decision".

- **20 Oct 2026, 12:40:** the old 7B's full-size re-score (L0 step 2, parts A and B) and R16c step 4 done and checked; step 5 and the training's smoke test running.
  - **Parts A and B:**
    - settings as planned (`MODEL = "old"`, each part's tasks, `SMOKE_TEST = False`), every image found, no errors, and neither stopped at the time limit;
    - every accuracy recounted from the per-question answers;
    - 8 unreadable images (BDC 3, BBR 2, DRE 2, DSR 1) are scored wrong, the same 8 that had no answer at 512 px.
  - **Against the expectation fixed before the run** ("the tasks move by a few points at most from 512 px; counting has the most to gain"): the four tasks moved −1.9 to +2.2, as expected. Counting fell 1.9 points instead of gaining.
  - **Run times** were longer than estimated: part A 8.6 h (7.3), part B 4.1 h (3.7). The new 7B's six-task evaluation is re-estimated at about 14.5 h.
  - **R16c step 4:** complete, 5,798 of 5,798 maps, 4.6 h (estimated 3.5–4; 2.6 s per image against 2.1 on validation).
    - Building IoU 0.629 on the training images, against 0.630 on validation (E3); destroyed footprint recall 0.693.
    - pip's numpy warning for `sam3` didn't stop it.
  - **Where the results are:** [L0-step2-results/old-partA/](Champion_Task/L0-step2-results/old-partA/L0S2/README.md), [old-partB/](Champion_Task/L0-step2-results/old-partB/L0S2/README.md) and [R16c-results/step4/](Champion_Task/R16c-results/step4/README.md).
    - You saved them as `L0-step2-partA-results/`, `L0-step2-partB-results/` and `R16c-step4-results/`. They were moved to the existing pattern the same day (your "fix on the go").
    - The run notebooks were renamed to `l0-step2-full-size-rescore-old-partA.ipynb` and `-old-partB.ipynb`, so the new 7B's runs can be `-new-…`.
    - Step 2's `__huggingface_repos__.json` moved from `R16c-results/` into `step2/`, beside step 4's own copy in `step4/`.
    - `r16c-step4-sam3-training-images.ipynb` now holds its run.
  - **Git:** step 4's 5,798 masks (84 MB) are now in `.gitignore`, by your decision. Only step 5 reads them, from the Kaggle output. The step's README, CSVs and JSONs are still committed.

- **20 Oct 2026, 08:20:** from your screenshots (08:18).
  - Running: R16c step 4 on account 1 (`abrarmohammedtanzim`), part A of the old 7B's re-score on account 3 (`redwannewaz`), part B on account 2 (`abrar2222864642`). R16c and L0 marked Running.
  - Part A's and part B's logs match their smoke-test checks: every image found (4,334 and 4,300), prompts checked, full size (1036 px).
  - Step 4's log shows pip's numpy warning for `sam3`; the run carried on past it, so it isn't an error.
  - Renamed on Kaggle (account 1): `l2-step1-teacher-rationales`, `r16-find-then-grade`. The notes that said "still so on Kaggle" are updated.
  - Account 3 (`redwannewaz`) also holds earlier notebooks (`D4_champion_model`, a `d4-champion-model-R…` one, and `d4-champion-model-r4-resume`), so some early D4 runs were there. Account 2's list shows `d4-champion-model-R9`.

- **20 Oct 2026, 07:46:** R11s7 done on account 2 (6.8 h) and checked.
  - Its config says seed 7 and 6 channels; its history has 40 continuous epochs; the last epoch matches `D4_R11s7.csv`; no errors in the log.
  - 0.5867 / 0.2869, or 0.5913 / 0.2928 with TTA. Against R11 with TTA: mIoU +0.004, Destroyed IoU −0.004.
  - The U-Net alone misses O1 on two seeds (TTA mean 0.2947). O1's second seed now rests on R16c step 3.
  - Step 3's run steps now include filling `EXPECTED_UNET` in Cell 2 from `D4_R11s7.csv`, so its first sanity check runs.
  - Account 2 is free: part B of the old 7B's re-score is ready to run there.

- **20 Oct 2026, 05:22:** the renames, carried into the other docs and the decks.
  - **R6 → R1s7, with a note**, in `Ablation_Study_Reference_and_QA_Prep.md`, `Phase2_Plan.md`, `Research_Directions_Beyond_Finetuning.md`, `Segmentation_Model_Explained.md`, `BRIGHT_Integration_Plan.md` and the next report's draft `CSE499B_Review_report_update.tex`.
  - **R16's "stage 1/2" → "the finding" and "the grading"** (the model is "find-then-grade") in `Phase2_Plan.md`, `Research_Directions_Beyond_Finetuning.md`, `Paper_Audit_and_Integration_Plan.md`, `Ablation_Study_Reference_and_QA_Prep.md` and the .tex draft.
  - **Decks:**
    - "Segmentation Ablation Study": R6 → R1s7 on 7 slides, with "named R6 at the review" where it's introduced, and a line on the cover; "two-stage" → "find-then-grade" on 2 slides.
    - "CSE499B Review Presentation" had no R6. Its timeline row now says "find-then-grade".
    - The exports in `others\` are unchanged.
  - **Older change-log entries** now give the new step numbers in brackets.
  - **Left as written:** Ridita's BRIGHT roadmap ("Stage 1/2" for her own cascade idea), September's `team_task_assignments.md`, the literature guide `segmentation_improvement_guide.md`, results READMEs, and O1's name "Strengthen the spatial stage".
  - **Link check:** every link in the ten edited docs resolves.
- **20 Oct 2026, 04:55:** renames, by your decisions.
  - **R6 → R1s7.**
    - The files: `d4-champion-model-R6.ipynb` → `d4-champion-model-R1s7.ipynb`; `R6-results/d4_R6/D4_R6.csv` → `R1s7-results/d4_R1s7/D4_R1s7.csv`.
    - The CSV's labels and `config.json` now say R1s7, with a note that it was R6. The scores are unchanged.
  - **L2:** `l2-stage1-teacher-rationales.ipynb` → `l2-step1-teacher-rationales.ipynb`; `L2-stage1-results/` → `L2-step1-results/`. `.gitignore` follows, so the 71 MB training file stays out of git (checked).
  - **R16:** `r16-two-stage-grader.ipynb` → `r16-find-then-grade.ipynb`.
  - **R16c's steps renumbered 1–5.**
    - Notebooks: `r16c-step2b-r11s7-pieces.ipynb` → `r16c-step3-r11s7-pieces.ipynb`; `r16c-step3a-sam3-training-images.ipynb` → `r16c-step4-sam3-training-images.ipynb`.
    - Step 5 has a new notebook of its own, `r16c-step5-grader-on-sam3-outlines.ipynb`. A diff against step 2 shows only the intended changes.
    - Step 2's results: `R16c-results/R16c-truth/` → `R16c-results/step2/`.
  - **Inside the notebooks:**
    - The three that haven't run were edited: titles, output folders `step3`, `step4` and `step5`, and finding/grading wording. The new tables' column is `found_by`.
    - The seven that ran keep their outputs. You make their changes by hand from [Manual_Notebook_Renames.md](Manual_Notebook_Renames.md).
  - **Fixed in the run steps:** Kaggle has no single-T4 option, so every step now says "GPU T4 x2". Your screenshot showed step 2 ran that way.
  - **R9 and R10:** the run versions of the notebooks are now in the folder (you downloaded them). Their printed scores match `D4_R9.csv` and `D4_R10.csv`.
  - **Left as they are:**
    - Kaggle's names of runs already done, the Hugging Face repo `disasterm3-d4-R6`, and saved outputs and result READMEs (records of what ran);
    - "two-stage" where older docs cite the literature, such as the xView2 winners' pipelines;
    - `R1(repeat)-results.zip`, as you asked.
- **20 Oct 2026, 02:40:** audit of `Champion_Task` (your request).
  - **Results match the docs:**
    - the D4 CSVs of R1–R12, R9s7 and E0;
    - E1/E2, E3 (and its 86% coverage, recomputed from the saved masks), E4;
    - H1 V1/V2/V2b, L0 step 1, L1/L1b, L2 step 1;
    - R16, R16b, R16c steps 1–2, T1 v3, D5/D5b.
  - **Every notebook that ran has its folder.** Step 2 ran on T4 ×2 for 1.37 h.
  - **Fixed in the docs:**
    - R12's next step said "second seed is R15": it is R11s7.
    - The R15 row said "Running (R11s7)": R15 is "Not started", and R11s7 has its own row.
    - The roadmap's R15 section and ID legend now say the same.
    - R16c went from "Running" to "Ready to run".
    - The R12 log link pointed to a file that is no longer in the folder.
  - **Not changed (suggestions, your call):**
    - `d4-champion-model-R9.ipynb` and `-R10.ipynb` have no outputs and carry R5's run record (6.54 h, ended 4 Oct 23:52). They are edited copies of R5's file, not the runs. Download the run versions from Kaggle if you want them, like R1–R8.
    - `R1(repeat)-results.zip` (685 MB) has no ID anywhere in the docs.
    - R6 is R1 with seed 7 (R1s7 by today's rule).
    - Folder names don't follow one pattern:
      - `R2-results/_output_/d4_R2` against `Rn-results/d4_Rn`;
      - `L1B-results/L1b`;
      - `H1-V1-results/H1` against `H1V2` and `H1V2b`;
      - L2 "step 1" against `l2-stage1` / `L2-stage1-results`;
      - `d4-champion-model-r4-resume.ipynb` in lower case;
      - R16c's `step1` against Kaggle's `R16c-truth`; later `R16c-sam3`, `R16c-step2b`, `R16c-step3a`.
- **20 Oct 2026, 01:40 (later):**
  - Your decisions: R16c step 3 (now steps 4 and 5) runs now on account 1, as a stretch; step 2b (now step 3) gets built for R11s7's pieces; account 3 starts with the old 7B's full-size re-score, then L0 step 2's training. Account 2 joins the re-score after R11s7.
  - Fixed before step 3's run (now step 5's rule): it replaces step 2 only if it beats step 2's kept map on both seeds by the keep margin.
  - R16c marked Running (step 3a, now step 4).
  - L0 step 2's re-score notebook built ([l0-step2-full-size-rescore.ipynb](Champion_Task/l0-step2-full-size-rescore.ipynb)) and dry-run on your PC; L0 marked Ready to run. Part A goes to account 3 now, part B to account 2 after R11s7.
  - L0 step 2's training notebook built ([l0-step2-topup-training.ipynb](Champion_Task/l0-step2-topup-training.ipynb)); its logic was checked on your PC on the real manifest. It trains a new adapter on the merged 7B, because the old adapter's layer pattern doesn't load in transformers 5. Its smoke test goes on the first free T4 ×2 account.
  - R16c step 2b built ([r16c-step3-r11s7-pieces.ipynb](Champion_Task/r16c-step3-r11s7-pieces.ipynb), renamed step 3 on 20 Oct): step 2's graders with R11s7's pieces, on account 1 after R11s7 and step 3. R11s7's reference numbers go into its Cell 2 when R11s7's results arrive.
- **20 Oct 2026, 01:40:**
  - R16c step 2 done on account 1 (1.4 h): kept on both grader seeds, and the O1 gate passes on both (Destroyed IoU 0.316 and 0.311, mIoU 0.587 and 0.585).
  - It wins on Turkey (0.000 → 0.24–0.27) and loses on xBD images (0.456 → 0.35–0.38). Counting stays at R11's level (37–39%).
  - R11s7 is running on account 2. A third account with 30 GPU hours is available.
  - Your decisions are needed on step 2b (now step 3; R11s7's pieces), step 3 (now steps 4 and 5), and account 3 for L0 step 2.
- **19 Oct 2026, 22:10:**
  - E4 done on account 2 (18 min). By the rule fixed before the run, "not the wrong place": R12 gains +0.007 on xBD images, within noise. But per event the gain follows the extra data (rank correlation +0.73; Palu +0.047).
  - Read-only checks on your PC found the real cause of O1's gap. Turkey's earthquake holds 37% of the destroyed pixels and R11 scores 0.000 there (91.5% called intact); without Turkey, R11 reaches 0.410. R16's grader finds 72–83% of Turkey's destroyed pixels.
  - Account 2 is free for R11s7.
- **19 Oct 2026, 21:40:**
  - Your decisions: L0 goes to step 2 (full-size training, judged on every optical question for both models); R11s7 runs on account 2 after E4; the thorough option is the default recommendation, but you decide.
  - [Task_Ledger.md](Task_Ledger.md) written: every finished task with its what, why, how, run, expectation, result and what it led to, plus your decisions so far.
  - GPU: account 1 10 h, account 2 14 h 50 min.
- **19 Oct 2026, 21:00:** E4 is running on account 2. Account 1 is free, so R16c step 2 can run there now.
- **19 Oct 2026, 20:45:**
  - E4 built (go given): an evaluation-only run that scores R12 against R11 per image source and per event, to test why R12's extra data didn't help. Ready to run on account 2, about 20–30 min.
  - R11's second seed is now named R11s7, after the naming rule (same recipe, another seed: name plus `s7`).
- **19 Oct 2026, 20:10:**
  - R12 done on account 2 with the fix (6.4 h), not kept: with TTA, mIoU 0.588 and Destroyed IoU 0.295, the same as R11. 8,021 more destroyed buildings didn't help.
  - L0 step 1 done on account 1 (1.7 h). At full size our 7B scores 75.6% on disaster type and 31.1% on relational (71.1% and 23.3% at 512 px). By the rule fixed before the run, the gap is not closed.
  - L0's next step and R15 now wait on your decision. R16c step 2 is still ready to run.
- **19 Oct 2026, 13:40:**
  - R16c step 1 done on your PC (2.6 min). With SAM 3's outlines, a perfect grader would reach Destroyed IoU 0.614 against our grader's 0.208. On the 1,055 validation counting questions, R16's best map answers 36.9% against 39.2% for R11.
  - R16c step 2 (a stronger grader, picked on held-out training images, two seeds) and step 3 (SAM 3 on the training images, then the grader on SAM 3's outlines) are built. Their logic was checked on a synthetic image. Step 2 is ready to run on account 1.
- **19 Oct 2026, 12:55:**
  - Your commit is pushed (`1b33574`).
  - R12's first run on account 2 stopped after 6 minutes in Cell 4b: the uploaded masks share the after-images' file names, so the code took the masks folder for the photos. The one-line fix is under "Needs you now".
  - R16's ceiling: with a perfect grader, SAM 3 + R11's outlines would reach Destroyed IoU 0.614 against our grader's 0.208. R16c, a stronger grader, is proposed and waits on your decision.
- **19 Oct 2026, 12:30:**
  - R16b done on your PC (7.3 min). Correcting R16's grader by the real grade shares improves every R16 map: the vote reaches Destroyed IoU 0.274 and mIoU 0.585. Intact buildings graded destroyed fall from 3,539 to 1,500. R11 with TTA stays ahead, so R16 isn't kept.
  - L0 step 1 is built and ready to run on account 1 (504, 616 and 1036 px, about 2–3 h).
  - `.gitignore` updated for the GitHub push; the commands are under "Needs you now".
  - GPU left: account 1 12 h, account 2 22 h.
- **19 Oct 2026, 11:00:** R16 done, not kept: Destroyed IoU 0.261 at best against R11's 0.297, and its grader over-grades intact buildings. O2 compared like for like with the DisasterM3 paper: on optical questions our 7B averages 36.1% against the base model's 31.2%, and counting is 2.2 points short (32.0% against 34.2%), not 3.7. The paper's own fine-tune reaches 40.4%, so we improve the 7B before distilling (new task L0; recipe compared with the paper's Appendix B.3).
- **19 Oct 2026, 10:00:** D5b made masks for tier3's 612 exam tiles on your PC; its lookup table matches D5's. R12 rebuilt to read both pools (1,619 tiles, 8,021 destroyed buildings) and ready to run on account 2. Run steps for R12 and R16 are under "Needs you now".
- **19 Oct 2026, 09:30:** Decisions: R12 takes option A (tier3's 612 exam tiles join it, for the O1 score only); R16 and R15 run regardless; R16 runs on account 1, which ran E3. R16's run steps are under "Needs you now".
- **19 Oct 2026, 09:00:** H1 V2b done: our 7B scores 30.5% on building counting (greedy), the best so far but below the base model's 34.2%; six-task mean 35.6%. Tier3 folder renamed to `dataset/xView2 Challenge Dataset - Tier 3 Data` (Antigravity IDE had it open) and added to `.gitignore`.
- **19 Oct 2026, 08:30:** L2 step 1 done: 1,085 of 4,000 teacher answers kept, and its push to the Kaggle dataset failed (step 2 will read the notebook output instead). Both accounts free. Tier3 extracted into `dataset\archive`; renaming it failed because the folder is in use.
- **19 Oct 2026, 08:20:** D5b done from the downloaded zip: tier3's unused tiles hold no destroyed buildings, but its 612 benchmark tiles hold 4,549. R12 waits on whether to add them.
- **19 Oct 2026, morning (later):** R12 built on the 6-channel recipe, and R16 built; both ready to run. R12 reads xBD's images from Kaggle's xView2 copy, so only D5's masks need uploading. R16's logic checked on a synthetic image. R13 corrected in the roadmap and Paper_Audit: no BRIGHT event is missing from DisasterM3, and Noto must be dropped. xBD tier3 is downloading from Kaggle for D5b.
- **19 Oct 2026, 07:06:** R16 now runs regardless of R12 (roadmap and tracker). R12's other sources checked against DisasterM3's train and benchmark lists: BRIGHT can't add optical destroyed examples, and every BRIGHT and xBD tier3 event is already in DisasterM3. R13 must skip Noto and BRIGHT's 6 optical events.
- **19 Oct 2026, afternoon:** Distilling Step-by-Step PDF downloaded to the papers folder and checked. The A-versus-B decision for the 3B is recorded in Paper_Audit §5.3, linked from the roadmap's L2b and Research_Directions §7.3.
- **19 Oct 2026, midday:** L2 step 1's smoke test passed; the teacher answers in one sentence, so step 1 is answer-level and takes about 2 h. Stricter answer check added. L2b planned (explanations on request), and Distilling Step-by-Step added to the paper audit.
- **19 Oct 2026, morning:** T1 v3 done on your PC: circles on the picture's edge fell from 20% to 1%, and 41 of the 46 checked circles sit on damage. T1 is finished.
- **19 Oct 2026, morning:** L2 step 1 hadn't started; it goes on account 1. R12's options written up for your decision.
- **19 Oct 2026, morning:** H1 V2b running on account 2. T1 v3 (circles off the edge) built as a copy of v2 and running on your PC. Account 1 has 14 h free.
- **19 Oct 2026, morning:** L1b done on its second run: INT8 now keeps accuracy (Destroyed IoU drop 0.0003), so the edge segmenter part of O4 is met.
- **19 Oct 2026, night:** L1b's first Kaggle run stopped at Cell 3: the DisasterM3 mirror wasn't attached. Needs a re-run with the dataset added; no code change.
- **19 Oct 2026, evening:** L2 step 1 started on Kaggle. H1 V2b built and ready to run. L1b stays on Kaggle CPU: running it on your PC would slow the laptop down.
- **19 Oct 2026, later:** H1 V2 done: six-task mean 34.2% (base model 31.2%); the fact line hurt every task, so it is not kept. Added H1 V2b. GPU hours left: account 1 14 h, account 2 24 h.
- **19 Oct 2026:** Tracker started. R11 finished and was reviewed (numbers checked against `D4_R11.csv`). T1 v2 finished on your PC. L1b and L2 step 1 built, ready to run. The original L2 teacher notebook was restored, and the changes live in the copy. `.gitignore` now skips `*.onnx`.
