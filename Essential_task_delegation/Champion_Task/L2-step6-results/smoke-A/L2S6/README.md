# L2 step 6, run A: small open vision-language models on the benchmark (SMOKE TEST)

Qwen/Qwen3-VL-2B-Instruct, OpenGVLab/InternVL3-2B-hf, untrained for disasters, fp16, one per T4, on the benchmark's 35 optical questions with L2 step 4's prompts, scorer and questions; each model at its default photo size, one question at a time, greedy. Mean of six: {'Qwen3-VL-2B-Instruct': 19.61, 'InternVL3-2B-hf': 24.05}. Overflowed answers: {'Qwen3-VL-2B-Instruct': 0, 'InternVL3-2B-hf': 0}; empty answers (unreadable photos or out of memory): {'Qwen3-VL-2B-Instruct': 5, 'InternVL3-2B-hf': 5}.

## Accuracy (%)

| task   |   questions |   Qwen3-VL-2B-Instruct_% |   InternVL3-2B-hf_% |   our_3B_c_fp16_% |   base_3B_paper_% |
|:-------|------------:|-------------------------:|--------------------:|------------------:|------------------:|
| DTR    |           5 |                    20    |               60    |             62.04 |              56.1 |
| BBR    |           6 |                    16.67 |               16.67 |             16.65 |               5.7 |
| BDC    |           7 |                    14.29 |               14.29 |             49.79 |              29.9 |
| DRE    |           6 |                    16.67 |               33.33 |             46.63 |              21.2 |
| DSR    |           6 |                    50    |                0    |             35.38 |              30.8 |
| ORR    |           5 |                     0    |               20    |             51.98 |              13.8 |

`our_3B_c_fp16_%` is our distilled 3B (c), L2 run 5; `base_3B_paper_%` the DisasterM3 paper's untrained Qwen2.5-VL-3B (Table 2).

Files: `results.csv`, `per_question.csv`, `answers.jsonl`, `speed.json`.
