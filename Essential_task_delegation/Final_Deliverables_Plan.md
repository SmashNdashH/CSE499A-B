# Final deliverables: the plan to 8 Dec 2026

From Abrar, 30 Nov 2026. **Everything is final on Tue 8 Dec.** The weekly updates are over: update 6 onwards are kept only as records.

> **11 Dec: after 8 Dec.** The paper, the deck and the site were delivered; this file is now a record. What remains:
> - **By Thursday 17 Dec:**
>   - the poster presentation (A0 landscape, with the scannable QR code to https://aftermap.vercel.app);
>   - the course paper's final pass (A3's sentence, B1 as a second look, B4 and B7 as negative results, A1 only if a person confirms it, and a future-work paragraph naming the D-track);
>   - the site revamp parts the poster shows.
> - **The CVPR version of the paper** waits for the next call for papers.
> - The open items and their state are in [Future_Work_Implementation_Plan.md §0b](Future_Work_Implementation_Plan.md); the latest status is in [Progress_Tracker.md](Progress_Tracker.md).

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
| The 3B (c) trained again with seed 7, then scored | Abrar's accounts | The 3B's seed noise | 3 Dec | **Done 2 Dec: 46.81** (seed 42: 43.74); the result holds by its rule. Seed 42 stays the system's model; the paper reports both and their mean, 45.28 ([results](Champion_Task/L2-step4-results/cs7-full/L2S4/README.md)) |
| The "no photo" check (L2 step 7): our 3B with its photos taken out, and a text-only 3B given C4's facts | Abrar's accounts (account 5) | The paper's ablation: does the 3B need the photo? | 3 Dec | **Done 2 Dec: vision stays** (26.44 and 14.76 against 43.74); the counting tasks are answered from the options ([results](Champion_Task/L2-step7-results/compare/README.md)) |
| Why only the 3B (c) reads the options (L2 step 7b): the 3B (b), our 7B and the untrained 3B with no photo | Abrar's accounts (accounts 5 and 3) | The paper's benchmark finding | 3 Dec | **Done 2 Dec: the 806 multiple-choice training examples taught it** (fair counting without photos: (c) 64.04%, our 7B 48.55%, untrained 34.67%, (b) 30.22%) ([results](Champion_Task/L2-step7b-results/compare/README.md)) |
| Grading each building better: E8 (no training: an ensemble of the three graders, the U-Net's vote, the neighbours) and R16c step 9 (a grader that sees more) | Abrar's PC and accounts | The damage map (the grader is the weak part: on the test pairs a perfect grader would lift the hybrid map to 0.544, against 0.448; corrected 10 Dec from a 0.614 ceiling measured on the leaked 645 validation pairs) | 4 Dec | **Done 2 Dec, both adopted in turn:** E8 0.4379, then R16c step 9's three graders that see more, averaged: **0.4477** on the test pairs ([E8](Champion_Task/E8-results/README.md), [step 9](Champion_Task/R16c-results/step9/compare/README.md)). In the README, the website and the paper on 3 Dec; the slides and posters next week. **7 Dec: two more tries both failed on validation** (8 flips and turns 0.3865; ConvNeXt graders 0.3727, or 0.3851 averaged with E9; E9 0.3905), so E9 stays ([steps 10-11](Champion_Task/R16c-results/step11/compare/README.md)) |
| The reinforcement-learning rerun (L2 step 5b) | Abrar's accounts | Counting with no options | 2 Dec | **Done 1 Dec: fails** (34.2% snapped, against the blind rule's 40.9%; mean error 4.20 → 3.54). "What didn't work" |
| The small open models, untrained (L2 step 6) | Abrar's accounts | The six tasks, against models of our size | 2 Dec | Run B done: Qwen3-VL-4B 33.37, Qwen2.5-VL-3B 26.55 with the overflow fix (25.82 without), ours 43.74. **Done 1 Dec:** Qwen3-VL-2B 26.50, InternVL3-2B 26.97; ours ahead of all four beyond chance ([comparison](Champion_Task/L2-step6-results/compare/README.md)) |
| Layer 3 step 3 (the diffusion fine-tune, InstructPix2Pix-style) | Ridita | Generated before-photos | **6 Dec** (was 8 Dec) | **Done 4-5 Dec (verified 6 Dec): fails all three tests** (R11 mIoU **0.3816** vs 0.5604 bar, below R9 0.5402 and `copy` 0.4046; pix2pix 0.4216; step 2d picture scores worse than pix2pix on every score). System stays on R9 / no before-photo ([step 3c](Layer3_Task/results/step3c-ip2p/README.md), [picture scores](Layer3_Task/results/step3c-scores/README.md)) |
| Layer 3's write-up | Ridita | The paper's Layer 3 paragraph | **6 Dec** (was 12 Dec) | **Done 4-5 Dec (verified 6 Dec)** ([Layer3_Task/README.md](Layer3_Task/README.md)) |
| A second diffusion model on a rented GPU | Ridita | None (closed) | Only if it fits before 6 Dec; otherwise future work | **Not run (closed):** on hold unless step 3a passed 0.5604 (Abrar, 1 Dec); step 3a failed at 0.3816 |
| H5 step 3 (the frozen count ranges) and the test | Tamanna | The paper's counting section | **4 Dec** | **Done 1 Dec** (`f43434c8b`): destroyed 0.891 / 0.811, damaged 0.888 / 0.839 (width 8), 2.23× narrower than blind; Noto fails |
| Task A: R9 on RescueNet's drone photos | Tamanna | The paper's limits and scope | **5 Dec** | **Done 1-6 Dec (all parts complete):** **A1 (1 Dec)** zero-shot fails (`0.318` / `0.099` vs bars `0.47` / `0.23`). **A2 (2 Dec)** fine-tune passes (`0.738` / `0.559`), but **A2-3 (3 Dec)** found 449/450 overlap (seen ground only). **A3 (area split, 3-6 Dec, 0 overlap, 436 held-out photos) PASSES both bars on unseen ground:** TTA building IoU **`0.5343`**, destroyed IoU **`0.4115`**, mIoU **`0.5246`** (vs R9 `0.2401` / `0.1481`, A2 `0.6546` / `0.5400`, 0.73 GPU h; [A3 README](Tamanna_task_2/Plan_4/TaskA3_AreaSplit_README.md)). **A3s7 (second seed, 7 Dec) fails the building bar** (`0.3851` / `0.3267`): the epoch rule kept epoch 1 of 40, so the pass holds for one of two seeds ([A3s7](Tamanna_task_2/Plan_4/results/TaskA3s7-RescueNet-area/README.md)) |
| Task B: the after-photo-only mode on "Try it" | Tamanna (built by Abrar, 7 Dec) | The website | **7 Dec** (was 9 Dec) | **Done 7 Dec, in both prototypes:** R9 in the browser matches the native run on 100% (October image) and 99.9858% (Moore) of pixels; deploy check passes; works offline ([README](Tamanna_task_2/Plan_4/TaskB_AfterPhotoOnly_README.md)) |
| Task C: her website ideas 2, 4, 5 (and 1 after the freeze) | Tamanna (built by Abrar, 7 Dec) | The website | **7 Dec** (was 11 Dec) | **Done 7 Dec, all four ideas in both prototypes:** where the model was wrong, the written summary, our 12 reports on the Reports page, and H5's count ranges on five gallery pairs; checks pass except Lighthouse, not run ([README](Tamanna_task_2/Plan_4/TaskC_WebsiteIdeas_README.md)) |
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
| Sat 5 – Sun 6 Dec | The last results in (RescueNet A3 and Layer 3 both done and verified 6 Dec); the website and app checked |
| Mon 7 Dec | Full read-through, figures, references; print test |
| Tue 8 Dec | Final: the PDF and the PPTX on GitHub, the printed report, the poster |
