# R16c step 9: a grader that sees more

A Siamese ResNet-50 on 160 px crops with 96 px of surroundings, 10 epochs, seeds [42, 43, 44]; otherwise R16c step 5's recipe. Trained in 235.8 min.

| Seed | Kept epoch | Held-out mean grade IoU | Label biases |
|---|---|---|---|
| 42 | 5 | 0.6312 | {'Intact': 0.0, 'Damaged': -2.25, 'Destroyed': -4.0, 'None': -2.5} |
| 43 | 5 | 0.6258 | {'Intact': 0.0, 'Damaged': -2.75, 'Destroyed': -4.0, 'None': -4.0} |
| 44 | 8 | 0.6282 | {'Intact': 0.0, 'Damaged': -2.75, 'Destroyed': -4.0, 'None': -3.0} |

Step 5's graders reached 0.6199 (seed 42) and 0.6081 (seed 43) on the same held-out measure.

Graded: 26,834 validation outlines and 137,760 test outlines. The maps are scored on the PC (the rule is in the notebook's first cell).

Files: `instances_val_step9.csv`, `instances_test_step9.csv`, `calibration.json`, `history.json`, `config.json`, `grader_seed*.pth` (also on Hugging Face).
