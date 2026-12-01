# L2 step 6, run B: small open vision-language models on the benchmark (SMOKE TEST)

Qwen/Qwen3-VL-4B-Instruct, Qwen/Qwen2.5-VL-3B-Instruct, untrained for disasters, fp16, one per T4, on the benchmark's 35 optical questions with L2 step 4's prompts, scorer and questions; each model at its default photo size, one question at a time, greedy. Mean of six: {'Qwen3-VL-4B-Instruct': 27.38, 'Qwen2.5-VL-3B-Instruct': 17.54}. Overflowed answers: {'Qwen3-VL-4B-Instruct': 0, 'Qwen2.5-VL-3B-Instruct': 0}; empty answers (unreadable photos or out of memory): {'Qwen3-VL-4B-Instruct': 5, 'Qwen2.5-VL-3B-Instruct': 5}.

## Accuracy (%)

| task   |   questions |   Qwen3-VL-4B-Instruct_% |   Qwen2.5-VL-3B-Instruct_% |   our_3B_c_fp16_% |   base_3B_paper_% |
|:-------|------------:|-------------------------:|---------------------------:|------------------:|------------------:|
| DTR    |           5 |                    40    |                      60    |             62.04 |              56.1 |
| BBR    |           6 |                    33.33 |                       0    |             16.65 |               5.7 |
| BDC    |           7 |                    14.29 |                      28.57 |             49.79 |              29.9 |
| DRE    |           6 |                     0    |                       0    |             46.63 |              21.2 |
| DSR    |           6 |                    16.67 |                      16.67 |             35.38 |              30.8 |
| ORR    |           5 |                    60    |                       0    |             51.98 |              13.8 |

`our_3B_c_fp16_%` is our distilled 3B (c), L2 run 5; `base_3B_paper_%` the DisasterM3 paper's untrained Qwen2.5-VL-3B (Table 2).

Files: `results.csv`, `per_question.csv`, `answers.jsonl`, `speed.json`.
