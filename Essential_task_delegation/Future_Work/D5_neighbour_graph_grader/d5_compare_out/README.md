# D5: does the graph network over neighbouring buildings beat E9?

From `d5-compare.ipynb` on the PC (a copy of step 9's comparison), with D5's grades from `d5b-graph-grader.ipynb`. The rule and the expectation were fixed in D5's README before the run.

**Verdict: E9 stays: E9 + D5 does not beat it by 0.005 on validation.**

## On the 605 clean validation pairs, in C4

```
                             map  destroyed_iou   miou  building_iou  destroyed_recall  destroyed_precision  sharper_photos_destroyed_iou  turkey_destroyed_iou  gain_over_E9
                              E9         0.3905 0.6008        0.6829            0.5533               0.5703                        0.3449                0.3954        0.0000
                         E9 + D5         0.3722 0.5962        0.6830            0.4902               0.6073                        0.2976                0.3457       -0.0183
D5 without edges (reported only)         0.3745 0.5973        0.6826            0.4869               0.6187                        0.3006                0.3493       -0.0160
```

## Expectation

```
   expectation (fixed before the run)   met  result
a validation gain of +0.003 to +0.015 False -0.0183
```
