# Future work D1a: the VLM's frozen encoder as the building grader

Qwen/Qwen2.5-VL-3B-Instruct's vision encoder, frozen, reads each building's before and after crop (224 px, 96 px of surroundings); a small head learns the grade from the building-weighted and whole-crop token means. Features 118 min, heads 4 min, grading 194 min.

| Seed | Kept epoch | Held-out mean grade IoU | Label biases |
|---|---|---|---|
| 42 | 12 | 0.5747 | {'Intact': 0.0, 'Damaged': -1.25, 'Destroyed': -2.25, 'None': -2.5} |
| 43 | 8 | 0.5722 | {'Intact': 0.0, 'Damaged': -1.25, 'Destroyed': -1.75, 'None': -2.0} |
| 44 | 25 | 0.5757 | {'Intact': 0.0, 'Damaged': -1.25, 'Destroyed': -2.25, 'None': -2.5} |

Step 9's ResNet-50 graders reached 0.6312 (seed 42) and 0.6258 (seed 43) on the same held-out measure.

Graded: 26,834 validation outlines and 137,760 test outlines. The maps are scored on the PC (the rule is in the notebook's first cell). Non-finite feature rows: 0.

Files: `instances_val_d1a.csv`, `instances_test_d1a.csv`, `calibration.json`, `history.json`, `config.json`, `d1a_head_seed*.pt` (also on Hugging Face under `d1-vlm-grader/`).
