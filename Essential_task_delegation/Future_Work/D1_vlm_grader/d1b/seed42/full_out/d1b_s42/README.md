# Future work D1b, seed 42: the VLM's encoder fine-tuned with LoRA as the building grader

Qwen/Qwen2.5-VL-3B-Instruct's vision encoder with LoRA (rank 16) on 159 layers, trained with the head on 23,886 cached buildings (about 6,000 per label). Cache 11 min, training 319 min, grading 243 min.

| Epoch | Steps | Loss | Held-out mean grade IoU | Time cap |
|---|---|---|---|---|
| 1 | 746 | 0.803 | 0.6163 | False |
| 2 | 746 | 0.5595 | 0.6213 | False |
| 3 | 1 | 0.447 | 0.6182 | True |

Kept epoch 2, biases {'Intact': 0.0, 'Damaged': -1.0, 'Destroyed': -2.0, 'None': -2.5}. D1a reached 0.572 to 0.576 and step 9's ResNet-50s 0.626 to 0.631 on the same held-out measure.

Graded: 26,834 validation outlines and 137,760 test outlines; scored on the PC with `build_d1_compare.py`.

Files: `instances_val_d1b.csv`, `instances_test_d1b.csv`, `calibration.json`, `history.json`, `config.json`, `d1b_s42.pt` (also on Hugging Face under `d1-vlm-grader/`).
