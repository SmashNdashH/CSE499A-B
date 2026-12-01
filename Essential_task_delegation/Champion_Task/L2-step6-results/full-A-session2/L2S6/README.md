# L2 step 6, run A: small open vision-language models on the benchmark

Qwen/Qwen3-VL-2B-Instruct, OpenGVLab/InternVL3-2B-hf, untrained for disasters, fp16, one per T4, on the benchmark's 10,675 optical questions with L2 step 4's prompts, scorer and questions; each model at its default photo size, one question at a time, greedy. Mean of six: {'Qwen3-VL-2B-Instruct': 26.5, 'InternVL3-2B-hf': 26.97}. Overflowed answers: {'Qwen3-VL-2B-Instruct': 0, 'InternVL3-2B-hf': 0}; empty answers (unreadable photos or out of memory): {'Qwen3-VL-2B-Instruct': 8, 'InternVL3-2B-hf': 8}.

## Accuracy (%)

| task   |   questions |   Qwen3-VL-2B-Instruct_% |   InternVL3-2B-hf_% |   our_3B_c_fp16_% |   base_3B_paper_% |
|:-------|------------:|-------------------------:|--------------------:|------------------:|------------------:|
| DTR    |         353 |                    61.47 |               49.01 |             62.04 |              56.1 |
| BBR    |        2006 |                     8.82 |                6.48 |             16.65 |               5.7 |
| BDC    |        3583 |                    24.03 |               28.64 |             49.79 |              29.9 |
| DRE    |        1868 |                    23.98 |               27.94 |             46.63 |              21.2 |
| DSR    |        2007 |                    23.67 |               22.82 |             35.38 |              30.8 |
| ORR    |         858 |                    17.02 |               26.92 |             51.98 |              13.8 |

`our_3B_c_fp16_%` is our distilled 3B (c), L2 run 5; `base_3B_paper_%` the DisasterM3 paper's untrained Qwen2.5-VL-3B (Table 2).

Files: `results.csv`, `per_question.csv`, `answers.jsonl`, `speed.json`.
