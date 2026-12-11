# Future work D1a: the VLM's frozen encoder as the building grader (SMOKE TEST)

Qwen/Qwen2.5-VL-3B-Instruct's vision encoder, frozen, reads each building's before and after crop (224 px, 96 px of surroundings); a small head learns the grade from the building-weighted and whole-crop token means. Features 1 min, heads 0 min, grading 1 min.

| Seed | Kept epoch | Held-out mean grade IoU | Label biases |
|---|---|---|---|
| 42 | 2 | 0.217 | {'Intact': 0.0, 'Damaged': -4.0, 'Destroyed': -4.0, 'None': -4.0} |

Step 9's ResNet-50 graders reached 0.6312 (seed 42) and 0.6258 (seed 43) on the same held-out measure.

Graded: 341 validation outlines and 391 test outlines. The maps are scored on the PC (the rule is in the notebook's first cell). Non-finite feature rows: 0.

Files: `instances_val_d1a.csv`, `instances_test_d1a.csv`, `calibration.json`, `history.json`, `config.json`, `d1a_head_seed*.pt` (also on Hugging Face under `d1-vlm-grader/`).
