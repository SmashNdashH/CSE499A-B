# L2 step 6, compared again with the fixed untrained 3B: four small open models, untrained, against our 3B (c)

From `l2-step6-compare-B-fix.ipynb` on the PC (audit fix C1, 10 Dec), a copy of `l2-step6-compare.ipynb` with one change: the untrained Qwen2.5-VL-3B comes from run B-fix (`../full-B-fix/`, with the fp32 vision-layer fix, no overflowed answers) instead of run B. The other models come from run B (`../full-B/`), run A (`../full-A-session2/`, which holds both sessions' answers) and L2 run 5 (our 3B (c), fp16). Same 10,675 questions, prompts and scorer. The earlier comparison stays in `../compare/`.

| Model | Mean of six | Clean | Fair counting |
|---|---|---|---|
| our 3B (c) | 43.74 | 43.43 | 57.39 |
| Qwen3-VL-4B | 33.37 | 33.12 | 28.92 |
| InternVL3-2B | 26.97 | 26.68 | 31.92 |
| Qwen2.5-VL-3B (untrained) | 26.55 | 26.39 | 34.92 |
| Qwen3-VL-2B | 26.5 | 26.24 | 32.72 |
| Blind rule | — | — | 40.91 |

Clean: without the 186 questions whose after-photo is a training photo. Fair counting: the 2,002 counting questions whose largest option is 20 or less, where the blind rule can't win by picking the middle option.

## Our 3B against each, question by question (exact McNemar, all 10,675 questions pooled)

The pooled accuracy weights each task by its number of questions, so it differs from the mean of six (ours: 40.88 pooled, 43.74 as the mean of six).

- **Qwen3-VL-4B:** ours right and theirs wrong on 2,829, the reverse on 1,152; +15.71 points pooled, p = 2.4e-160
- **Qwen3-VL-2B:** ours right and theirs wrong on 3,038, the reverse on 998; +19.11 points pooled, p = 1.2e-236
- **InternVL3-2B:** ours right and theirs wrong on 2,585, the reverse on 761; +17.09 points pooled, p = 3.5e-230
- **Qwen2.5-VL-3B (untrained):** ours right and theirs wrong on 2,747, the reverse on 959; +16.75 points pooled, p = 2e-197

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
Qwen2.5-VL-3B (untrained)                    DTR        353   62.04     55.24               6.80               53                 29    0.011          False
Qwen2.5-VL-3B (untrained)                    BBR       2006   16.65      5.53              11.12              263                 40  2.2e-41           True
Qwen2.5-VL-3B (untrained)                    BDC       3583   49.79     30.76              19.03             1084                402  1.9e-72           True
Qwen2.5-VL-3B (untrained)                    DRE       1868   46.63     23.23              23.39              728                291  8.3e-44           True
Qwen2.5-VL-3B (untrained)                    DSR       2007   35.38     30.64               4.73              279                184  1.2e-05           True
Qwen2.5-VL-3B (untrained)                    ORR        858   51.98     13.87              38.11              340                 13  1.9e-83           True
Qwen2.5-VL-3B (untrained) all questions (pooled)      10675   40.88     24.13              16.75             2747                959   2e-197           True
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
Qwen2.5-VL-3B (untrained)                blind rule               425               545 0.00013
               our 3B (c) Qwen2.5-VL-3B (untrained)               597               147 4.2e-65
```

## Checks and caveats

- **Our scorer against the paper's:** the untrained Qwen2.5-VL-3B scores 26.55 with our pipeline; the DisasterM3 paper reports 26.25 for the same model (Table 2). By task: DTR 55.24 against 56.1, BBR 5.53 against 5.7, BDC 30.76 against 29.9, DRE 23.23 against 21.2, DSR 30.64 against 30.8, ORR 13.87 against 13.8.
- **Overflowed answers** (fp16, only "!"): {'Qwen3-VL-4B-Instruct': 0, 'Qwen2.5-VL-3B-Instruct': 0, 'Qwen3-VL-2B-Instruct': 0, 'InternVL3-2B-hf': 0}. Run B-fix runs the untrained Qwen2.5-VL-3B with the fp32 vision-layer fix, as our 3B's run does.
- Every model ran untrained, at its own default photo size, one question at a time, greedy; our 3B at 756 px (L2 step 4e: full size changes it by under 1 point).

Files: `paired_tests.csv`, `fair_counting_tests.csv`, `summary.json`.
