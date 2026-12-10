# R16c step 10: grading each building in 8 views (7 Dec 2026, account 2)

**Result: fails its rule on validation, so today's map (E9) stays.** E9-TTA scores destroyed IoU **0.3865** on the 605 clean validation pairs, against E9's 0.3905 (gain -0.0040; the rule needed +0.005). The comparison and every number: [../step11/compare/README.md](../step11/compare/README.md), from [r16c-step10-11-compare.ipynb](../../r16c-step10-11-compare.ipynb).

## What, and why

- **What:** no training. Step 9's three ResNet-50 graders grade each building's crop in the 8 flips and turns, and the 8 answers are averaged; the label biases are picked again on step 9's held-out buildings. Notebook: [r16c-step10-grading-tta.ipynb](../../r16c-step10-grading-tta.ipynb); executed copy and Kaggle log here.
- **Why:** grading is the map's weak part (on the test pairs a perfect grader on SAM 3's outlines would lift the hybrid map to 0.544; corrected 10 Dec from a 0.614 ceiling measured on all 645 validation pairs, leaks included, which isn't comparable with E9). The U-Net gains a little from the same trick, so the graders might too.

## What happened on Kaggle

- **Self-checks passed:** without the views each grader gives step 9's held-out score (0.6311, 0.6258, 0.6281 against 0.6312, 0.6258, 0.6282); one view equals the plain grade to 2e-6.
- **Held-out grade IoU with the 8 views and new biases:** 0.6442, 0.6455, 0.6472 (+0.013 to +0.020).
- **Validation:** all 26,834 outlines on 576 images graded in 33.4 min, saved as `step10/instances_val_step10.csv`.
- **Then the run crashed:** cell 9, grading the 2,007 test pairs, stopped with "Kernel died" after about 3 h (most likely memory). Cell 10 never ran, so `calibration.json` was not written; the comparison takes the new biases from cell 7's printed lines and checks them against the executed notebook's text.
- **No rerun is needed:** the test pairs are used only after a validation pass, and E9-TTA failed validation.

## Expectation, fixed before the run, against the result

| Expected | Result | Met |
|---|---|---|
| Held-out grade IoU rises by 0.005 to 0.015 with the views | +0.0131, +0.0197, +0.0191 | no (rose more) |
| E9-TTA beats E9 on validation by 0.000 to 0.010 | -0.0040 | no |

The views help each grader on held-out training-style buildings, but the averaged map gets slightly worse on validation, mostly on the sharper photos (0.3330 against 0.3449).

## Files

- `step10/instances_val_step10.csv`: every validation outline's 8-view grades, per grader (log-probabilities, step 9's column names).
- `r16c-step10-grading-tta.ipynb`: the executed notebook from Kaggle (to the crash). `r16c-step10-grading-tta.log`: Kaggle's log.
