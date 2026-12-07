# R16c step 11: a ConvNeXt-Tiny grader

A Siamese ConvNeXt-Tiny on 160 px crops with 96 px of surroundings, 10 epochs, seeds [42]; otherwise R16c step 9's recipe, learning rate 0.0001. Trained in 50.3 min.

| Seed | Kept epoch | Held-out mean grade IoU | Label biases |
|---|---|---|---|
| 42 | 5 | 0.6598 | {'Intact': 0.0, 'Damaged': -1.75, 'Destroyed': -3.25, 'None': -3.25} |

Step 9's ResNet-50 graders reached 0.6312 (seed 42), 0.6258 (43) and 0.6282 (44) on the same held-out measure.

Graded: 26,834 validation outlines and 137,760 test outlines. The maps are scored on the PC (the rule is in the notebook's first cell).

Files: `instances_val_step11.csv`, `instances_test_step11.csv`, `calibration.json`, `history.json`, `config.json`, `grader_seed*.pth` (also on Hugging Face).
