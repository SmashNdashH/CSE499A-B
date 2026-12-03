# L2 step 7: the "no photo" check

Run 1, `ours_3b_no_photo`: our 3B (c) with its photos taken out of the prompt. Run 2, `text3b_with_facts`: Qwen2.5-3B-Instruct, text only, given C4's facts for the question's after-photo. The benchmark's 10,675 optical questions, L2 step 4's prompts, scorer and question list, fp16, one T4 each, one question at a time, greedy. Mean of six, all questions: {'ours_3b_no_photo': 26.44, 'text3b_with_facts': 14.76}; on the 9,962 questions with C4's facts: {'ours_3b_no_photo': 26.77, 'text3b_with_facts': 14.69}. Our 3B (c) with photos: 43.74. Empty answers: {'ours_3b_no_photo': 0, 'text3b_with_facts': 0}.

## Accuracy (%)

| task   |   questions |   with_facts |   ours_3b_no_photo_% |   ours_3b_no_photo_with_facts_% |   text3b_with_facts_% |   text3b_with_facts_with_facts_% |   ours_3b_c_with_photos_% |
|:-------|------------:|-------------:|---------------------:|--------------------------------:|----------------------:|---------------------------------:|--------------------------:|
| DTR    |         353 |          353 |                22.38 |                           22.38 |                 27.76 |                            27.76 |                     62.04 |
| BBR    |        2006 |         1904 |                 7.88 |                            8.14 |                  0    |                             0    |                     16.65 |
| BDC    |        3583 |         3580 |                51.88 |                           51.84 |                 28.89 |                            28.91 |                     49.79 |
| DRE    |        1868 |         1818 |                46.79 |                           46.64 |                 22.06 |                            21.89 |                     46.63 |
| DSR    |        2007 |         1905 |                 9.77 |                            8.98 |                  6.23 |                             6.09 |                     35.38 |
| ORR    |         858 |          402 |                19.93 |                           22.64 |                  3.61 |                             3.48 |                     51.98 |

The paired tests against our 3B (c) with photos are made on the PC from `per_question.csv` and L2 step 4's.

Files: `results.csv`, `per_question.csv`, `answers.jsonl`, `speed.json`.
