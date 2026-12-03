# E8: grading each building better, with no training

From `e8-building-level-grading.ipynb` on the PC, from saved files only (R16c steps 5 and 5b, E5, E7 step 2, E3's masks). The rule and the expectation were fixed in its first cell before any candidate was scored.

**Verdict: E replaces today's grading in C4: confirmed on the test pairs.**

## The candidates on the 605 clean validation pairs (today's C4: destroyed IoU 0.3501, mIoU 0.5881)

```
                    candidate  parts  destroyed_iou   miou  building_iou  sharper_photos_destroyed_iou  gain_over_today
                            E      1         0.3626 0.5938        0.6826                        0.2830           0.0125
                  E+F(w=0.25)      2         0.3616 0.5939        0.6834                        0.2720           0.0115
                   E+F(w=0.5)      2         0.2795 0.5701        0.6825                        0.0699          -0.0705
                  E+F(w=0.75)      2         0.2621 0.5649        0.6817                        0.0279          -0.0879
                 F_all(w=0.0)      2         0.3269 0.5614        0.6329                        0.2830          -0.0232
                F_all(w=0.25)      2         0.3269 0.5675        0.6338                        0.2720          -0.0232
                 F_all(w=0.5)      2         0.2341 0.5392        0.6314                        0.0699          -0.1160
                F_all(w=0.75)      2         0.2127 0.5313        0.6293                        0.0279          -0.1374
           E+N(lam=0.25,r=64)      2         0.3629 0.5936        0.6829                        0.2825           0.0128
          E+N(lam=0.25,r=128)      2         0.3637 0.5940        0.6830                        0.2806           0.0136
            E+N(lam=0.5,r=64)      2         0.3561 0.5917        0.6827                        0.2696           0.0060
           E+N(lam=0.5,r=128)      2         0.3503 0.5901        0.6824                        0.2482           0.0002
 E+F(w=0.25)+N(lam=0.25,r=64)      3         0.3517 0.5915        0.6834                        0.2493           0.0017
E+F(w=0.25)+N(lam=0.25,r=128)      3         0.3512 0.5911        0.6837                        0.2443           0.0011
  E+F(w=0.25)+N(lam=0.5,r=64)      3         0.3403 0.5886        0.6833                        0.2241          -0.0097
 E+F(w=0.25)+N(lam=0.5,r=128)      3         0.3191 0.5825        0.6830                        0.1691          -0.0310
```

E: the three graders' probabilities averaged. F: the U-Net's per-outline vote mixed in with weight w (inside C4: sharper photos only; F_all: the outline map on every photo). N: each outline leans toward its neighbours within r px by λ.

## Once on the 2,007 clean test pairs

```
                               map  destroyed_iou (all)  miou (all)  destroyed_iou (sharper photos)  miou (sharper photos)  destroyed_iou (Turkey)  miou (Turkey)
today's C4 (mean of three graders)               0.4296      0.5555                          0.2397                 0.4403                  0.3231          0.457
                                 E               0.4379      0.5603                          0.2545                 0.4460                  0.3554          0.464
```

```
        comparison  observed  low_2.5%  high_97.5%  share_above_0
E minus today's C4    0.0084    0.0047      0.0124            1.0
```

## The expectation, against the result

```
                                        expectation (fixed before scoring)   met                        result
cell 2 reproduces every published score; every outline's position is found  True      checked in cells 2 and 3
                                       E gains 0.002 to 0.01 on validation False                       +0.0125
                    E + F gains 0.005 to 0.02, with w between 0.25 and 0.5  True      best +0.0115 at w = 0.25
                                                     F_all scores below C4  True             best F_all 0.3269
                       N moves destroyed IoU by less than 0.005 either way False largest change from E: 0.0122
                                                         the pick is E + F False                             E
```

Files: `candidates_validation.csv`, `expectation.csv`, `test_confirmation.csv`, `resampling.csv`.
