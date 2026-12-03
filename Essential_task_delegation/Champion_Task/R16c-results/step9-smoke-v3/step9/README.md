# R16c step 9: a grader that sees more (SMOKE TEST)

A Siamese ResNet-50 on 160 px crops with 96 px of surroundings, 2 epochs, seeds [42]; otherwise R16c step 5's recipe. Trained in 0.2 min.

| Seed | Kept epoch | Held-out mean grade IoU | Label biases |
|---|---|---|---|
| 42 | 2 | 0.3203 | {'Intact': 0.0, 'Damaged': -4.0, 'Destroyed': -2.75, 'None': -4.0} |

Step 5's graders reached 0.6199 (seed 42) and 0.6081 (seed 43) on the same held-out measure.

Graded: 341 validation outlines and 391 test outlines. The maps are scored on the PC (the rule is in the notebook's first cell).

Files: `instances_val_step9.csv`, `instances_test_step9.csv`, `calibration.json`, `history.json`, `config.json`, `grader_seed*.pth` (also on Hugging Face).
