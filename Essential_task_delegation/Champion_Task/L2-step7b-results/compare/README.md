# L2 step 7b: does every model read the counting options, or did (c)'s multiple-choice examples teach it?

From `l2-step7b-compare.ipynb` on the PC, from saved answers only: run A (`../A-full/`, account 5, our 3B (b) and the untrained Qwen2.5-VL-3B without photos), run B (`../B-full/`, account 3, our 7B without photos), L2 step 7 run 1 (our 3B (c) without photos) and L2 run 5 (the blind rule, and (c) with photos). Same 10,675 questions, prompts and scorer.

**Verdict, by the rule fixed before the runs: THE MULTIPLE-CHOICE EXAMPLES TAUGHT IT: (c) without photos beats all three without photos on fair counting, and (b) does not beat the blind rule.**

## Fair building counting (2,002 questions whose largest option is 20 or less), question by question (exact McNemar)

Beyond chance only below p = 0.05 / 3 = 0.0167.

```
                                                               test  first_%  second_%  only_first_right  only_second_right             p  first_beats_second_beyond_chance
                               (c) no photo vs our 3B (b), no photo    64.04     30.22               894                217  5.464550e-98                              True
                  (c) no photo vs untrained Qwen2.5-VL-3B, no photo    64.04     34.67               693                105 5.200982e-107                              True
                                   (c) no photo vs our 7B, no photo    64.04     48.55               348                 38  8.076727e-64                              True
                             our 3B (b), no photo vs the blind rule    30.22     40.91               385                599  9.323362e-12                             False
untrained Qwen2.5-VL-3B, no photo vs the blind rule (reported only)    34.67     40.91               313                438  5.768553e-06                             False
                 our 7B, no photo vs the blind rule (reported only)    48.55     40.91               536                383  5.031623e-07                              True
```

## Every task, photos taken out

Columns: (c) with photos, then each model without photos. Percent right.

```
                        c_with_photos  c_no_photo  b_no_photo  untrained_no_photo  7b_no_photo
DTR                             62.04       22.38       22.95               20.40        24.08
BBR                             16.65        7.88        7.83                1.00         5.43
BDC                             49.79       51.88       20.51               30.34        38.10
DRE                             46.63       46.79       28.43               21.84        21.63
DSR                             35.38        9.77        6.88                2.39        14.30
ORR                             51.98       19.93        5.01                5.36         2.21
mean of six                     43.74       26.44       15.27               13.55        17.63
fair building counting          57.39       64.04       30.22               34.67        48.55
```

## The expectation against the result

The expectation was fixed in words before the runs; the numeric thresholds were set at comparison time and are stated in each line.

```
                           expectation (words fixed before the run; thresholds set at comparison)   met result
                        our 3B (b), no photo: well below (c)'s 64.04% (more than 10 points below)  True 30.22%
           untrained Qwen2.5-VL-3B, no photo: well below (c)'s 64.04% (more than 10 points below)  True 34.67%
                            our 7B, no photo: well below (c)'s 64.04% (more than 10 points below)  True 48.55%
             our 3B (b), no photo: near or below the blind rule's 40.91% (at most 5 points above)  True 30.22%
untrained Qwen2.5-VL-3B, no photo: near or below the blind rule's 40.91% (at most 5 points above)  True 34.67%
                 our 7B, no photo: near or below the blind rule's 40.91% (at most 5 points above) False 48.55%
```

Files: `fair_counting_tests.csv`, `per_task.csv`, `expectation.csv`, `summary.json`.
