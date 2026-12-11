# Future work D1c: the VLM's frozen encoder as the building grader

Qwen/Qwen2.5-VL-7B-Instruct's vision encoder, frozen, reads each building's before and after crop (224 px, 96 px of surroundings); a small head learns the grade from the building-weighted and whole-crop token means. Features 127 min, heads 6 min, grading 207 min.

| Seed | Kept epoch | Held-out mean grade IoU | Label biases |
|---|---|---|---|
| 42 | 21 | 0.5912 | {'Intact': 0.0, 'Damaged': -1.5, 'Destroyed': -2.25, 'None': -2.5} |
| 43 | 24 | 0.5864 | {'Intact': 0.0, 'Damaged': -1.25, 'Destroyed': -2.25, 'None': -4.0} |
| 44 | 9 | 0.5875 | {'Intact': 0.0, 'Damaged': -1.0, 'Destroyed': -2.25, 'None': -2.5} |

Step 9's ResNet-50 graders reached 0.6312 (seed 42) and 0.6258 (seed 43) on the same held-out measure.

Graded: 26,834 validation outlines and 137,760 test outlines. The maps are scored on the PC (the rule is in the notebook's first cell). Non-finite feature rows: 0.

Files: `instances_val_d1c.csv`, `instances_test_d1c.csv`, `calibration.json`, `history.json`, `config.json`, `d1c_head_seed*.pt` (also on Hugging Face under `d1-vlm-grader/`).
