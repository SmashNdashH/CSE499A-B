# L2 step 6, run B: small open vision-language models on the benchmark

Qwen/Qwen3-VL-4B-Instruct, Qwen/Qwen2.5-VL-3B-Instruct, untrained for disasters, fp16, one per T4, on the benchmark's 10,675 optical questions with L2 step 4's prompts, scorer and questions; each model at its default photo size, one question at a time, greedy. Mean of six: {'Qwen3-VL-4B-Instruct': 33.37, 'Qwen2.5-VL-3B-Instruct': 25.82}. Overflowed answers: {'Qwen3-VL-4B-Instruct': 0, 'Qwen2.5-VL-3B-Instruct': 443}; empty answers (unreadable photos or out of memory): {'Qwen3-VL-4B-Instruct': 8, 'Qwen2.5-VL-3B-Instruct': 8}.

## Accuracy (%)

| task   |   questions |   Qwen3-VL-4B-Instruct_% |   Qwen2.5-VL-3B-Instruct_% |   our_3B_c_fp16_% |   base_3B_paper_% |
|:-------|------------:|-------------------------:|---------------------------:|------------------:|------------------:|
| DTR    |         353 |                    64.02 |                      52.97 |             62.04 |              56.1 |
| BBR    |        2006 |                     7.33 |                       5.28 |             16.65 |               5.7 |
| BDC    |        3583 |                    24.45 |                      29.81 |             49.79 |              29.9 |
| DRE    |        1868 |                    23.88 |                      22.64 |             46.63 |              21.2 |
| DSR    |        2007 |                    26.21 |                      30.34 |             35.38 |              30.8 |
| ORR    |         858 |                    54.31 |                      13.87 |             51.98 |              13.8 |

`our_3B_c_fp16_%` is our distilled 3B (c), L2 run 5; `base_3B_paper_%` the DisasterM3 paper's untrained Qwen2.5-VL-3B (Table 2).

Files: `results.csv`, `per_question.csv`, `answers.jsonl`, `speed.json`.
