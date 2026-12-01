# L2 step 6: four small open models, untrained, against our 3B (c)

From `l2-step6-compare.ipynb` on the PC, from the saved answers of run B (`../full-B/`), run A (`../full-A-session2/`, which holds both sessions' answers) and L2 run 5 (our 3B (c), fp16). Same 10,675 questions, prompts and scorer.

| Model | Mean of six | Clean | Fair counting |
|---|---|---|---|
| our 3B (c) | 43.74 | 43.43 | 57.39 |
| Qwen3-VL-4B | 33.37 | 33.12 | 28.92 |
| InternVL3-2B | 26.97 | 26.68 | 31.92 |
| Qwen3-VL-2B | 26.5 | 26.24 | 32.72 |
| Qwen2.5-VL-3B (untrained) | 25.82 | 25.65 | 34.17 |
| Blind rule | — | — | 40.91 |

Clean: without the 186 questions whose after-photo is a training photo. Fair counting: the 2,002 counting questions whose largest option is 20 or less, where the blind rule can't win by picking the middle option.

## Our 3B against each, question by question (exact McNemar, all 10,675 questions pooled)

The pooled accuracy weights each task by its number of questions, so it differs from the mean of six (ours: 40.88 pooled, 43.74 as the mean of six).

- **Qwen3-VL-4B:** ours right and theirs wrong on 2,829, the reverse on 1,152; +15.71 points pooled, p = 2.4e-160
- **Qwen3-VL-2B:** ours right and theirs wrong on 3,038, the reverse on 998; +19.11 points pooled, p = 1.2e-236
- **InternVL3-2B:** ours right and theirs wrong on 2,585, the reverse on 761; +17.09 points pooled, p = 3.5e-230
- **Qwen2.5-VL-3B (untrained):** ours right and theirs wrong on 2,779, the reverse on 927; +17.35 points pooled, p = 2.3e-212

A difference counts as beyond chance below p = 0.05 / 28 (Bonferroni over every test in `paired_tests.csv`).

## By task

```
                    model                   task  questions  ours_%  theirs_%  ours_minus_theirs  only_ours_right  only_theirs_right        p  beyond_chance
              Qwen3-VL-4B                    DTR        353   62.04     64.02              -1.98               45                 52     0.54          False
              Qwen3-VL-4B                    BBR       2006   16.65      7.33               9.32              272                 85  6.1e-24           True
              Qwen3-VL-4B                    BDC       3583   49.79     24.45              25.34             1336                428 1.9e-108           True
              Qwen3-VL-4B                    DRE       1868   46.63     23.88              22.75              579                154  9.8e-59           True
              Qwen3-VL-4B                    DSR       2007   35.38     26.21               9.17              443                259  3.8e-12           True
              Qwen3-VL-4B                    ORR        858   51.98     54.31              -2.33              154                174     0.29          False
              Qwen3-VL-4B all questions (pooled)      10675   40.88     25.17              15.71             2829               1152 2.4e-160           True
              Qwen3-VL-2B                    DTR        353   62.04     61.47               0.57               48                 46     0.92          False
              Qwen3-VL-2B                    BBR       2006   16.65      8.82               7.83              259                102  7.1e-17           True
              Qwen3-VL-2B                    BDC       3583   49.79     24.03              25.76             1268                345 7.5e-124           True
              Qwen3-VL-2B                    DRE       1868   46.63     23.98              22.64              672                249  1.4e-45           True
              Qwen3-VL-2B                    DSR       2007   35.38     23.67              11.71              448                213  3.6e-20           True
              Qwen3-VL-2B                    ORR        858   51.98     17.02              34.97              343                 43  3.5e-59           True
              Qwen3-VL-2B all questions (pooled)      10675   40.88     21.77              19.11             3038                998 1.2e-236           True
             InternVL3-2B                    DTR        353   62.04     49.01              13.03               73                 27  4.7e-06           True
             InternVL3-2B                    BBR       2006   16.65      6.48              10.17              265                 61  1.9e-31           True
             InternVL3-2B                    BDC       3583   49.79     28.64              21.16              983                225 2.8e-113           True
             InternVL3-2B                    DRE       1868   46.63     27.94              18.68              549                200    2e-38           True
             InternVL3-2B                    DSR       2007   35.38     22.82              12.56              445                193  7.4e-24           True
             InternVL3-2B                    ORR        858   51.98     26.92              25.06              270                 55  3.2e-35           True
             InternVL3-2B all questions (pooled)      10675   40.88     23.79              17.09             2585                761 3.5e-230           True
Qwen2.5-VL-3B (untrained)                    DTR        353   62.04     52.97               9.07               60                 28  0.00085           True
Qwen2.5-VL-3B (untrained)                    BBR       2006   16.65      5.28              11.37              268                 40  1.4e-42           True
Qwen2.5-VL-3B (untrained)                    BDC       3583   49.79     29.81              19.98             1101                385  5.5e-80           True
Qwen2.5-VL-3B (untrained)                    DRE       1868   46.63     22.64              23.98              729                281  1.9e-46           True
Qwen2.5-VL-3B (untrained)                    DSR       2007   35.38     30.34               5.03              281                180  2.9e-06           True
Qwen2.5-VL-3B (untrained)                    ORR        858   51.98     13.87              38.11              340                 13  1.9e-83           True
Qwen2.5-VL-3B (untrained) all questions (pooled)      10675   40.88     23.53              17.35             2779                927 2.3e-212           True
```

## Fair counting tests

```
                    model                        vs  only_model_right  only_other_right       p
              Qwen3-VL-4B                blind rule               357               597 7.3e-15
               our 3B (c)               Qwen3-VL-4B               725               155 8.8e-89
              Qwen3-VL-2B                blind rule               383               547 8.4e-08
               our 3B (c)               Qwen3-VL-2B               642               148 4.5e-74
             InternVL3-2B                blind rule               356               536 1.8e-09
               our 3B (c)              InternVL3-2B               664               154 3.6e-76
Qwen2.5-VL-3B (untrained)                blind rule               416               551 1.6e-05
               our 3B (c) Qwen2.5-VL-3B (untrained)               606               141 1.9e-69
```

## Checks and caveats

- **Our scorer against the paper's:** the untrained Qwen2.5-VL-3B scores 25.82 with our pipeline; the DisasterM3 paper reports 26.25 for the same model (Table 2). By task: DTR 52.97 against 56.1, BBR 5.28 against 5.7, BDC 29.81 against 29.9, DRE 22.64 against 21.2, DSR 30.34 against 30.8, ORR 13.87 against 13.8.
- **Overflowed answers** (fp16, only "!"): {'Qwen3-VL-4B-Instruct': 0, 'Qwen2.5-VL-3B-Instruct': 443, 'Qwen3-VL-2B-Instruct': 0, 'InternVL3-2B-hf': 0}. Run B's untrained Qwen2.5-VL-3B has no overflow fix; those answers are scored wrong. Our 3B's run has the fix.
- Every model ran untrained, at its own default photo size, one question at a time, greedy; our 3B at 756 px (L2 step 4e: full size changes it by under 1 point).

Files: `paired_tests.csv`, `fair_counting_tests.csv`, `summary.json`.
