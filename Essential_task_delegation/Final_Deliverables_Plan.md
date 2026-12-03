# Final deliverables: the plan to 8 Dec 2026

From Abrar, 30 Nov 2026. **Everything is final on Tue 8 Dec.** The weekly updates are over: update 6 onwards are kept only as records.

## What is due on 8 Dec

| Deliverable | Format | Where it goes | Who |
|---|---|---|---|
| **The report: our research paper draft** | CVPR style (IEEE two-column, the official CVPR LaTeX author kit), 8 pages plus references | A double-sided printed copy to class; the PDF on GitHub | Abrar |
| **The presentation** | PPTX, the Group 5 footer on every slide | On GitHub | Abrar |
| **The poster** | One page for the showcase, its size per the course's rules | Printed for the booth | Abrar |
| **The website and the app** | The showcase site, installable and offline, with the local helper | Deployed and on GitHub | Aryan (app, due 6 Dec), Tamanna (her tasks B and C) |

The course's marks: the Project Presentation is 20%, split into 10% for the presentation and 10% for the report; the report's requirements stay as before.

## Before that: the project demonstration (from 2 Dec)

From the course manual (`Course Manual - Proj_Thesis.pdf`, read 1 Dec):
- **Our demonstration class:** Wed 25 Nov's class, postponed to Wed 2 Dec. That is the class where the supervisor asked to go through every part of the code and the repository, with the one-minute video.
- **When, per the manual:** the two classes before the last one. Three of the six groups are called at random on day 1 and the other three on day 2, in back-to-back 20-minute slots. Each group starts and stops on time itself; if the group before runs over, the next group starts anyway when its slot begins.
- **Marks:** 20% of the course: the demonstration 8%, the code 8%, and the viva (spoken questions) 4%.
- **Due on GitHub before the first demonstration class:** the code and the one-minute demo video. Nothing pushed later counts. Groups present only from what's on GitHub, on the classroom computer, with no laptops.
- **The repository layout the course requires:** a main code file named `main` at the root, `README.md`, `requirements.txt`, and the folders `data/`, `support/` and `others/`. `others/` holds the final PPTX and report PDF, the update PPTX and report PDF, and the one-minute video.
- **In the slot:**
  - introduce all five members by full name;
  - show the GitHub home page with the README, then scroll through the commit history;
  - go through every part of the code on GitHub, in technical language;
  - play the one-minute video, which shows the system running.
- **Gaps found on 1 Dec:**
  - there is no `main.py` at the root. Abrar's call on 2 Dec: none. The README's new "How to run each part" section says how to run every part instead;
  - the 71.6 s video was still only on the PC (pushed 2 Dec, 00:00, as `95898e82a`).

## The rule for numbers: everything that feeds the paper finishes by Sun 6 Dec

The paper reports what has finished by 6 Dec. Anything still running then is stated plainly as ongoing work, never guessed.

| Work | Owner | Feeds | Finish by | State on 30 Nov |
|---|---|---|---|---|
| The 3B (c) trained again with seed 7, then scored | Abrar's accounts | The 3B's seed noise | 3 Dec | Trained in full 2 Dec (211 of 211 steps, 12:01). Scoring runs on account 5 since 12:27, about 4 h |
| The "no photo" check (L2 step 7): our 3B with its photos taken out, and a text-only 3B given C4's facts | Abrar's accounts (account 5) | The paper's ablation: does the 3B need the photo? | 3 Dec | **Done 2 Dec: vision stays** (26.44 and 14.76 against 43.74); the counting tasks are answered from the options ([results](Champion_Task/L2-step7-results/compare/README.md)) |
| Why only the 3B (c) reads the options (L2 step 7b): the 3B (b), our 7B and the untrained 3B with no photo | Abrar's accounts (accounts 5 and 3) | The paper's benchmark finding | 3 Dec | Smoke tests passed; full runs since 15:20 (account 5) and 15:22 (account 3) |
| Grading each building better: E8 (no training: an ensemble of the three graders, the U-Net's vote, the neighbours) and R16c step 9 (a grader that sees more) | Abrar's PC and accounts | The damage map (the grader is the weak part: a perfect grader reaches 0.614) | 4 Dec | E8 runs on the PC; R16c step 9 being built |
| The reinforcement-learning rerun (L2 step 5b) | Abrar's accounts | Counting with no options | 2 Dec | **Done 1 Dec: fails** (34.2% snapped, against the blind rule's 40.9%; mean error 4.20 → 3.54). "What didn't work" |
| The small open models, untrained (L2 step 6) | Abrar's accounts | The six tasks, against models of our size | 2 Dec | Run B done: Qwen3-VL-4B 33.37, Qwen2.5-VL-3B 26.55 with the overflow fix (25.82 without), ours 43.74. **Done 1 Dec:** Qwen3-VL-2B 26.50, InternVL3-2B 26.97; ours ahead of all four beyond chance ([comparison](Champion_Task/L2-step6-results/compare/README.md)) |
| Layer 3 step 3 (the diffusion fine-tune, InstructPix2Pix-style) | Ridita | Generated before-photos | **6 Dec** (was 8 Dec) | Compressor check passed; training next |
| Layer 3's write-up | Ridita | The paper's Layer 3 paragraph | **6 Dec** (was 12 Dec) | — |
| A second diffusion model on a rented GPU | Ridita | — | Only if it fits before 6 Dec; otherwise future work | Plan sent |
| H5 step 3 (the frozen count ranges) and the test | Tamanna | The paper's counting section | **4 Dec** | **Done 1 Dec** (`f43434c8b`): destroyed 0.891 / 0.811, damaged 0.888 / 0.839 (width 8), 2.23× narrower than blind; Noto fails |
| Task A: R9 on RescueNet's drone photos | Tamanna | The paper's limits and scope | **5 Dec** | **A1 done 1 Dec: doesn't transfer** (building IoU 0.318, destroyed 0.099; bars 0.47 and 0.23). **A2 done 2 Dec: the fine-tune passes** (0.738 and 0.559), within the same storm and drone flights. The GPS overlap check is due 4 Dec, on Abrar's go |
| Task B: the after-photo-only mode on "Try it" | Tamanna | The website | **7 Dec** (was 9 Dec) | After Aryan's push |
| Task C: her website ideas 2, 4, 5 (and 1 after the freeze) | Tamanna | The website | **7 Dec** (was 11 Dec) | Build in new files now; wire in on 6–7 Dec |
| Task D: a ground-photo plan | Tamanna | Future work | Only a short note in the paper; no run before 8 Dec | — |
| The app (installable site and the local helper) | Aryan | The website, the demo | 6 Dec | Brief sent |

## The paper's outline (CVPR, 8 pages)

1. **Introduction:** offline damage assessment for rescue coordinators, from free satellite before/after photos, on a laptop with no GPU.
2. **Related work:** DisasterM3 and xBD; SAM 3; distilling vision-language models; low-bit inference.
3. **Method:** C4's damage map (R11 on xBD-style photos, find-then-grade elsewhere); the 3B distilled from our 7B; the formats for a laptop (8-bit U-Net, 4-bit 3B); the offline report chain with its number checks.
4. **Experiments:** the damage maps on 2,007 unseen test pairs; the six benchmark tasks against the paper's models and small open models of our size; counting judged on the fair questions and with no options; memory and speed on a laptop; the seed-7 check; the count ranges.
5. **What didn't work:** super-resolution, the 4-bit 7B, generated before-photos (Layer 3), reinforcement learning for counting (two runs, both failed: the model learned to guess toward the middle).
6. **Limits and scope:** satellite or straight-down photos only; drones (RescueNet); counting.
7. **Conclusion.**

Every number comes from a results file in this repository, as in [Model_Comparison_Report.md](Model_Comparison_Report.md).

## Days

| Day | What |
|---|---|
| Mon 30 Nov | This plan; teammates told their new dates |
| Tue 1 – Wed 2 Dec | The paper's skeleton in the CVPR template; method and the finished experiments written |
| Thu 3 – Fri 4 Dec | The seed-7, RL and H5 results in; the slides and the poster drafted |
| Sat 5 – Sun 6 Dec | The last results in (RescueNet, Layer 3); the website and app checked |
| Mon 7 Dec | Full read-through, figures, references; print test |
| Tue 8 Dec | Final: the PDF and the PPTX on GitHub, the printed report, the poster |
