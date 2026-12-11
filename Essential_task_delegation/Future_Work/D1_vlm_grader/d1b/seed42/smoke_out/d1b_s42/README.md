# Future work D1b, seed 42: the VLM's encoder fine-tuned with LoRA as the building grader (SMOKE TEST)

Qwen/Qwen2.5-VL-3B-Instruct's vision encoder with LoRA (rank 16) on 159 layers, trained with the head on 471 cached buildings (about 1,000,000,000 per label). Cache 0 min, training 2 min, grading 1 min.

| Epoch | Steps | Loss | Held-out mean grade IoU | Time cap |
|---|---|---|---|---|
| 1 | 14 | 4.049 | 0.3824 | False |

Kept epoch 1, biases {'Intact': 0.0, 'Damaged': -2.25, 'Destroyed': 0.75, 'None': 0.0}. D1a reached 0.572 to 0.576 and step 9's ResNet-50s 0.626 to 0.631 on the same held-out measure.

Graded: 341 validation outlines and 391 test outlines; scored on the PC with `build_d1_compare.py`.

Files: `instances_val_d1b.csv`, `instances_test_d1b.csv`, `calibration.json`, `history.json`, `config.json`, `d1b_s42.pt` (also on Hugging Face under `d1-vlm-grader/`).
