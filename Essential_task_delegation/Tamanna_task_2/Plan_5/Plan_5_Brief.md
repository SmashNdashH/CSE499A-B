# Plan 5 brief: A3's second seed and two checks for the final deliverables, 7 Dec 2026

From Abrar. **Owner: Tamanna.** Your Plan 4 Tasks B, C and D are now done by Abrar: B and C on the website, in both prototypes; D as a short future-work note in the paper. Plan 5 is three small tasks. As before, it's numbers only: no RescueNet photo or mask leaves your PC or your private Kaggle dataset.

## 1. A3 with a second seed: check the run and write it up (due within a day of the run ending; expected Mon 7 Dec)

- **Why:** A3 passed both bars with one seed. A second seed shows whether that holds or was luck. The paper then gives the mean of the two seeds.
- **What runs:** on your Kaggle account, started by Abrar's script once the run already on that account ends (Kaggle runs one GPU session per account). Copies of A3's two notebooks, with only the seed (7) and the output names changed:
  - [taska-a3-1s7-finetune-r9-area.ipynb](../Plan_4/taska-a3-1s7-finetune-r9-area.ipynb) (GPU, about 45 min);
  - [taska-a3-2s7-test-area-once.ipynb](../Plan_4/taska-a3-2s7-test-area-once.ipynb) (CPU, about 25 min).

  A3's own notebooks and results stay unchanged.
- **The rule, fixed before the run:** A3s7 passes A3's bars on the 436 held-out photos with flips and turns: building IoU at least 0.47 and destroyed IoU at least 0.23. **Expected:** building 0.50 to 0.57, destroyed 0.36 to 0.46.
- **Check:**
  - every check in both logs prints as passed;
  - the chosen epoch in `choice.json`;
  - the scores in `scores.csv`.
- **Write:** a section "A3 with seed 7" at the end of [TaskA3_AreaSplit_README.md](../Plan_4/TaskA3_AreaSplit_README.md). Give the expectation against the result, then both seeds and their mean for building IoU, destroyed IoU and mIoU.
- **Save** the numbers-only outputs (CSV and JSON only) in `Plan_4/results/TaskA3s7-finetune/` and `Plan_4/results/TaskA3s7-RescueNet-area/`.
- **Send back:** the commit, and one line: pass or fail, and the two-seed mean.

## 2. Check the paper's drone numbers (due Mon 7 Dec, 20:00)

- **Read:** the paper, [others/CSE499B_Paper.pdf](../../../others/CSE499B_Paper.pdf) (Abrar pushes it today): section 6, "Limits and Scope", and table 5's RescueNet rows.
- **Check every RescueNet number** against your files: [A1](../Plan_4/TaskA_RescueNet_README.md), [A2](../Plan_4/TaskA2_FineTune_README.md), [A3](../Plan_4/TaskA3_AreaSplit_README.md).
- **Check the words too:** same storm (Hurricane Michael), unseen ground of the same town, not a new event.
- **Send back:** one line per problem (the place, what it says, what it should say, the file that shows it), or "no problems found".

## 3. Licence check: no RescueNet pictures anywhere we publish (due Tue 8 Dec, 12:00)

- **Why:** we don't republish RescueNet's photos or masks, so our rule is numbers only. You know the dataset best.
- **Check these places** for any RescueNet photo, mask, crop, or picture made from them:
  - the website: `Essential_task_delegation/T3_Website/` and `T3_Website_v2/` (the `public/` folders and the pages);
  - the poster: `others/poster/`;
  - the slides: the decks in `others/`;
  - the paper's figures: `others/CVPR_paper/figures/`;
  - everything in git: `git ls-files | grep -i rescue`, then open each image it lists.
- **Send back:** "none found", or the file paths.
