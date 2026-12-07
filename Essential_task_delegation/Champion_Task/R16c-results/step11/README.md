# R16c step 11: a ConvNeXt-Tiny grader (7 Dec 2026, accounts 5, 1 and 4)

**Result: fails its rule on validation, so today's map (E9) stays.** On the 605 clean validation pairs E11 (the three ConvNeXt graders averaged) scores destroyed IoU **0.3727** and E9+E11 (all six) **0.3851**, against E9's 0.3905; the rule needed +0.005. The test pairs were not used. The comparison and every number: [compare/README.md](compare/README.md), from [r16c-step10-11-compare.ipynb](../../r16c-step10-11-compare.ipynb).

## What, and why

- **What:** step 9's recipe (160 px crops with 96 px of surroundings, 10 epochs, the held-out choice of epoch and label biases) with a Siamese **ConvNeXt-Tiny** in place of ResNet-50, learning rate 1e-4. One seed per account at once: 42 (account 5), 43 (account 1), 44 (account 4). Each grader was pushed to Hugging Face before grading. Notebook: [r16c-step11-convnext-grader.ipynb](../../r16c-step11-convnext-grader.ipynb); executed copies and logs in `s42/`, `s43/`, `s44/`.
- **Why:** a newer network might grade better, and averaged with E9 its different mistakes might cancel.

## Result against the expectation fixed before the run

| Expected | Result | Met |
|---|---|---|
| Each ConvNeXt grader's held-out grade IoU 0.62 to 0.65 (ResNet-50: 0.6258 to 0.6312) | 0.6598, 0.6522, 0.6507 | no (higher) |
| E11 within ±0.01 of E9 on validation | -0.0178 | no |
| E9+E11 beats E9 by 0.005 to 0.015 | -0.0054 | no |

**What it shows:** the ConvNeXt graders are better on the held-out buildings of the training images, but their maps are worse on validation, mostly on the sharper photos (E11 0.2971 against E9's 0.3449). Each ConvNeXt grader alone scores 0.3497 to 0.3668, below each ResNet-50 grader alone (0.3680 to 0.3747, step 9). A better held-out grade did not mean a better map, so the held-out measure is not a safe stand-in for the map score.

## Files

- `s42/`, `s43/`, `s44/`: each seed's executed notebook and Kaggle log, and `step11/` (`instances_val_step11.csv`, `instances_test_step11.csv`, `calibration.json`, `history.json`, `config.json`, `README.md`). The weights (`grader_seed*.pth`) are on Hugging Face only.
- `compare/`: the PC comparison of steps 10 and 11 (`README.md`, `candidates_validation.csv`, `expectation.csv`).
