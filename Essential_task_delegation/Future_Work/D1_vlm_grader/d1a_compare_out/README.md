# D1a: do the VLM-encoder graders beat E9?

From `d1a-compare.ipynb` on the PC (a copy of step 9's comparison), with D1a's grades from Kaggle. The rule and the expectation were fixed in the D1a notebook's first cell before the run.

**Verdict: E9 stays: neither D1a nor E9 + D1a beats it by 0.005 on validation.**

## On the 605 clean validation pairs, in the hybrid map

```
                                   map  graders  destroyed_iou   miou  building_iou  destroyed_recall  destroyed_precision  sharper_photos_destroyed_iou  gain_over_E9
D1a head seed 42 alone (reported only)        1         0.3066 0.5784        0.6811            0.4088               0.5508                        0.1587       -0.0839
D1a head seed 43 alone (reported only)        1         0.2946 0.5757        0.6823            0.3940               0.5388                        0.1340       -0.0959
D1a head seed 44 alone (reported only)        1         0.2970 0.5753        0.6808            0.4071               0.5233                        0.1471       -0.0935
                                    E9        3         0.3905 0.6008        0.6829            0.5533               0.5703                        0.3449        0.0000
                                   D1a        3         0.3015 0.5768        0.6818            0.4048               0.5414                        0.1500       -0.0890
                              E9 + D1a        6         0.3685 0.5959        0.6828            0.4922               0.5946                        0.2919       -0.0220
```

## Expectation

```
                      expectation (fixed before the run)   met                 result
        each head's held-out mean grade IoU 0.55 to 0.62  True 0.5747, 0.5722, 0.5757
                    D1a alone on validation 0.33 to 0.38 False                 0.3015
                   E9 + D1a on validation 0.385 to 0.400 False                 0.3685
D1a alone within 0.02 of E9 (then D1b is likely to pass) False                -0.0890
```
