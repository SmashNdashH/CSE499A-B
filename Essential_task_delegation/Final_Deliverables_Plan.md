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

## The rule for numbers: everything that feeds the paper finishes by Sun 6 Dec

The paper reports what has finished by 6 Dec. Anything still running then is stated plainly as ongoing work, never guessed.

| Work | Owner | Feeds | Finish by | State on 30 Nov |
|---|---|---|---|---|
| The 3B (c) trained again with seed 7, then scored | Abrar's accounts | The 3B's seed noise | 3 Dec | Session 2 of about 6 running |
| The reinforcement-learning rerun (L2 step 5b) | Abrar's accounts | Counting with no options | 2 Dec | Smoke test running |
| Layer 3 step 3 (the diffusion fine-tune, InstructPix2Pix-style) | Ridita | Generated before-photos | **6 Dec** (was 8 Dec) | Compressor check passed; training next |
| Layer 3's write-up | Ridita | The paper's Layer 3 paragraph | **6 Dec** (was 12 Dec) | — |
| A second diffusion model on a rented GPU | Ridita | — | Only if it fits before 6 Dec; otherwise future work | Plan sent |
| H5 step 3 (the frozen count ranges) and the test | Tamanna | The paper's counting section | **4 Dec** | Step 2 done; destroyed frozen as G |
| Task A: R9 on RescueNet's drone photos | Tamanna | The paper's limits and scope | **5 Dec** | Brief sent |
| Task B: the after-photo-only mode on "Try it" | Tamanna | The website | **7 Dec** (was 9 Dec) | After Aryan's push |
| Task C: her website ideas 2, 4, 5 (and 1 after the freeze) | Tamanna | The website | **7 Dec** (was 11 Dec) | Build in new files now; wire in on 6–7 Dec |
| Task D: a ground-photo plan | Tamanna | Future work | Only a short note in the paper; no run before 8 Dec | — |
| The app (installable site and the local helper) | Aryan | The website, the demo | 6 Dec | Brief sent |

## The paper's outline (CVPR, 8 pages)

1. **Introduction:** offline damage assessment for rescue coordinators, from free satellite before/after photos, on a laptop with no GPU.
2. **Related work:** DisasterM3 and xBD; SAM 3; distilling vision-language models; low-bit inference.
3. **Method:** C4's damage map (R11 on xBD-style photos, find-then-grade elsewhere); the 3B distilled from our 7B; the formats for a laptop (8-bit U-Net, 4-bit 3B); the offline report chain with its number checks.
4. **Experiments:** the damage maps on 2,007 unseen test pairs; the six benchmark tasks against the paper's models; counting judged on the fair questions and with no options; memory and speed on a laptop; the seed-7 check; the count ranges.
5. **What didn't work:** super-resolution, the 4-bit 7B, generated before-photos (Layer 3), the reinforcement-learning pilot if it fails.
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
