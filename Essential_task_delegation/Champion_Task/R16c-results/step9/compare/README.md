# R16c step 9: do the graders that see more beat today's grading?

From `r16c-step9-compare.ipynb` on the PC, from saved files only: step 9's grades of every SAM 3 outline (`../step9/`, three Siamese ResNet-50 graders on 160 px crops with 96 px of surroundings, account 5, 2 Dec) and the files E8 used. The rule and the expectation were fixed in `r16c-step9-grader-sees-more.ipynb`'s first cell before the run.

**Verdict: E9 replaces E in C4: confirmed on the test pairs.**

## On the 605 clean validation pairs, in C4 (the U-Net on xBD photos, find-then-grade on the others)

E: the three step 5/5b graders averaged (today). E9: the three new graders averaged. E6: all six averaged.

```
                                     map  graders  destroyed_iou   miou  building_iou  sharper_photos_destroyed_iou  gain_over_E
new grader seed 42 alone (reported only)        1         0.3747 0.5961        0.6814                        0.3177       0.0121
new grader seed 43 alone (reported only)        1         0.3680 0.5948        0.6827                        0.3017       0.0054
new grader seed 44 alone (reported only)        1         0.3722 0.5964        0.6824                        0.3080       0.0096
                                       E        3         0.3626 0.5938        0.6826                        0.2830       0.0000
                                      E9        3         0.3905 0.6008        0.6829                        0.3449       0.0279
                                      E6        6         0.3819 0.5995        0.6833                        0.3216       0.0194
```

## Once on the 2,007 clean test pairs

```
map          scope  pairs  destroyed_iou   miou  building_iou  destroyed_precision  destroyed_recall
  E            all   2007         0.4379 0.5603        0.6233               0.5951            0.6239
  E         Turkey    414         0.3554 0.4640        0.6004               0.5188            0.5301
  E without Turkey   1593         0.4609 0.5838        0.6350               0.6144            0.6484
  E     xBD photos   1268         0.5789 0.6462        0.7056               0.6810            0.7944
  E sharper photos    739         0.2545 0.4460        0.5477               0.4333            0.3815
 E9            all   2007         0.4477 0.5657        0.6237               0.6029            0.6350
 E9         Turkey    414         0.3760 0.4795        0.6006               0.5162            0.5806
 E9 without Turkey   1593         0.4686 0.5873        0.6354               0.6276            0.6492
 E9     xBD photos   1268         0.5789 0.6462        0.7056               0.6810            0.7944
 E9 sharper photos    739         0.2752 0.4623        0.5483               0.4578            0.4084
```

```
comparison  observed  low_2.5%  high_97.5%  share_above_0
E9 minus E    0.0098    0.0013      0.0195         0.9889
```

## The expectation, against the result

```
expectation (fixed before the run; thresholds for its words set at comparison)   met                   result
                 cell 2 reproduces every published score; E rebuilds to 0.3626  True checked in cells 2 and 4
         each new grader's held-out grade IoU 0.63 to 0.66 (step 5: 0.61-0.62) False   0.6312, 0.6258, 0.6282
                                     E9 beats E by 0.005 to 0.02 on validation False                  +0.0279
                                      E6 beats E9 slightly (by less than 0.01) False        E6 - E9 = -0.0086
                      on the test pairs a gain of similar size (0.005 to 0.02)  True                  +0.0098
```

Files: `candidates_validation.csv`, `expectation.csv`, `breakdown_test.csv`, `resampling.csv`.
