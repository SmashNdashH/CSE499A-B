# L2 step 7: does our 3B need the photo?

From `l2-step7-compare.ipynb` on the PC, from the saved answers of the run (`../full/L2S7/`, account 5, 2 Dec, 0.79 GPU h) and L2 run 5 (our 3B (c) with photos, fp16). Same 10,675 questions, prompts and scorer.

**Verdict, by the rule fixed before the run: VISION STAYS: neither run is level with our 3B; both go into the paper's ablation table as the "no photo" baselines.**

| Task | With photos | Run 1: no photo | Run 2: text-only with facts |
|---|---|---|---|
| disaster type (DTR) | 62.04 | 22.38 | 27.76 |
| damaged objects (BBR) | 16.65 | 7.88 | 0.0 |
| building counting (BDC) | 49.79 | 51.88 | 28.89 |
| road damage (DRE) | 46.63 | 46.79 | 22.06 |
| scene (DSR) | 35.38 | 9.77 | 6.23 |
| relations (ORR) | 51.98 | 19.93 | 3.61 |
| **Mean of six** | **43.74** | **26.44** | **14.76** |

## Each run against our 3B with photos, question by question (exact McNemar)

Beyond chance only below p = 0.05 / 14.

```
                                run                   task  questions  with_photos_%  run_%  with_photos_minus_run  only_with_photos_right  only_run_right             p  beyond_chance
            run 1: our 3B, no photo                    DTR        353          62.04  22.38                  39.66                     147               7  3.261656e-35           True
            run 1: our 3B, no photo                    BBR       2006          16.65   7.88                   8.77                     291             115  1.069305e-18           True
            run 1: our 3B, no photo                    BDC       3583          49.79  51.88                  -2.09                     154             229  1.492503e-04           True
            run 1: our 3B, no photo                    DRE       1868          46.63  46.79                  -0.16                      75              78  8.716178e-01          False
            run 1: our 3B, no photo                    DSR       2007          35.38   9.77                  25.61                     597              83  7.951910e-97           True
            run 1: our 3B, no photo                    ORR        858          51.98  19.93                  32.05                     311              36  9.143739e-56           True
            run 1: our 3B, no photo all questions (pooled)      10675          40.88  31.26                   9.62                    1575             548 1.746246e-114           True
run 2: text-only 3B with C4's facts                    DTR        353          62.04  27.76                  34.28                     158              37  5.258683e-19           True
run 2: text-only 3B with C4's facts                    BBR       2006          16.65   0.00                  16.65                     334               0 5.714937e-101           True
run 2: text-only 3B with C4's facts                    BDC       3583          49.79  28.89                  20.90                    1102             353  9.415935e-90           True
run 2: text-only 3B with C4's facts                    DRE       1868          46.63  22.06                  24.57                     649             190  2.137481e-59           True
run 2: text-only 3B with C4's facts                    DSR       2007          35.38   6.23                  29.15                     640              55 2.378729e-127           True
run 2: text-only 3B with C4's facts                    ORR        858          51.98   3.61                  48.37                     421               6 4.757057e-116           True
run 2: text-only 3B with C4's facts all questions (pooled)      10675          40.88  15.93                  24.95                    3304             641  0.000000e+00           True
```

## Counting, split by whether the options give the answer away

Fair: the questions whose largest option is 20 or less, where the blind rule can't win by picking the middle option.

```
task                        questions    n  blind_rule_%  with_photos_%  no_photo_%  text_facts_%
 BDC fair (largest option 20 or less) 2002         40.91          57.39       64.04         32.47
 BDC       pattern (largest above 20) 1581        100.00          40.16       36.50         24.35
 BDC                              all 3583         66.98          49.79       51.88         28.89
 DRE fair (largest option 20 or less) 1560         30.06          48.14       48.72         23.46
 DRE       pattern (largest above 20)  308        100.00          38.96       37.01         14.94
 DRE                              all 1868         41.60          46.63       46.79         22.06
```

## The expectation, fixed before the run, against the result

```
                      expectation (fixed before the run)   met                             result
                     run 1: mean of six well below 43.74  True                              26.44
                  run 1: disaster type near chance (20%)  True                             22.38%
                      run 1: relations near chance (20%)  True                             19.93%
                    run 1: road damage near chance (20%) False         46.79%, with photos 46.63%
  run 1: scene and damaged objects far below with photos  True scene 9.77%, damaged objects 7.88%
                     run 2: mean of six well below 43.74  True                              14.76
run 2: building counting rises toward the table's 33-35% False                             28.89%
```

Files: `paired_tests.csv`, `counting_split.csv`, `expectation.csv`, `summary.json`.
