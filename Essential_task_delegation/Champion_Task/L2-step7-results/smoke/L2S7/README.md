# L2 step 7: the "no photo" check (SMOKE TEST)

Run 1, `ours_3b_no_photo`: our 3B (c) with its photos taken out of the prompt. Run 2, `text3b_with_facts`: Qwen2.5-3B-Instruct, text only, given C4's facts for the question's after-photo. The benchmark's 35 optical questions, L2 step 4's prompts, scorer and question list, fp16, one T4 each, one question at a time, greedy. Mean of six, all questions: {'ours_3b_no_photo': 21.03, 'text3b_with_facts': 5.55}; on the 25 questions with C4's facts: {'ours_3b_no_photo': 16.0, 'text3b_with_facts': 8.0}. Our 3B (c) with photos: 43.74. Empty answers: {'ours_3b_no_photo': 0, 'text3b_with_facts': 0}.

## Accuracy (%)

| task   |   questions |   with_facts |   ours_3b_no_photo_% |   ours_3b_no_photo_with_facts_% |   text3b_with_facts_% |   text3b_with_facts_with_facts_% |   ours_3b_c_with_photos_% |
|:-------|------------:|-------------:|---------------------:|--------------------------------:|----------------------:|---------------------------------:|--------------------------:|
| DTR    |           5 |            5 |                 0    |                               0 |                  0    |                                0 |                     62.04 |
| BBR    |           6 |            5 |                16.67 |                              20 |                  0    |                                0 |                     16.65 |
| BDC    |           7 |            5 |                42.86 |                              20 |                  0    |                                0 |                     49.79 |
| DRE    |           6 |            5 |                50    |                              40 |                 33.33 |                               40 |                     46.63 |
| DSR    |           6 |            5 |                16.67 |                               0 |                  0    |                                0 |                     35.38 |
| ORR    |           5 |            0 |                 0    |                             nan |                  0    |                              nan |                     51.98 |

The paired tests against our 3B (c) with photos are made on the PC from `per_question.csv` and L2 step 4's.

Files: `results.csv`, `per_question.csv`, `answers.jsonl`, `speed.json`.
