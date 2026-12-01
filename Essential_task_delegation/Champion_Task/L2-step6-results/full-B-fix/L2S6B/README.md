# L2 step 6, run B-fix: small open vision-language models on the benchmark

Qwen/Qwen2.5-VL-3B-Instruct, untrained for disasters, fp16, one per T4, on the benchmark's 10,675 optical questions with L2 step 4's prompts, scorer and questions; each model at its default photo size, one question at a time, greedy. Mean of six: {'Qwen2.5-VL-3B-Instruct': 26.55}. Overflowed answers: {'Qwen2.5-VL-3B-Instruct': 0}; empty answers (unreadable photos or out of memory): {'Qwen2.5-VL-3B-Instruct': 8}.

## Accuracy (%)

| task   |   questions |   Qwen2.5-VL-3B-Instruct_% |   our_3B_c_fp16_% |   base_3B_paper_% |
|:-------|------------:|---------------------------:|------------------:|------------------:|
| DTR    |         353 |                      55.24 |             62.04 |              56.1 |
| BBR    |        2006 |                       5.53 |             16.65 |               5.7 |
| BDC    |        3583 |                      30.76 |             49.79 |              29.9 |
| DRE    |        1868 |                      23.23 |             46.63 |              21.2 |
| DSR    |        2007 |                      30.64 |             35.38 |              30.8 |
| ORR    |         858 |                      13.87 |             51.98 |              13.8 |

`our_3B_c_fp16_%` is our distilled 3B (c), L2 run 5; `base_3B_paper_%` the DisasterM3 paper's untrained Qwen2.5-VL-3B (Table 2).

Files: `results.csv`, `per_question.csv`, `answers.jsonl`, `speed.json`.
