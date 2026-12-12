# D2a: the frozen VLM encoder's damage map against R11 and in the hybrid map

From `d2a-compare.ipynb` (a copy of step 9's comparison) with each D2a seed's per-photo counts. The rule was fixed in D2's README.

**Verdict: self-test passed: R11's own counts give a gain of exactly 0 in step 1 and rebuild E9's 0.3905 in step 2.**

## Step 1: against R11 (605 clean validation pairs, 8-view TTA)

```
               map  destroyed_iou   miou  building_iou  destroyed_recall  destroyed_precision  xbd_photos_destroyed_iou  turkey_destroyed_iou  gain_over_R11  miou_change
         R11 (TTA)         0.2692 0.5805        0.7429            0.3524               0.5327                    0.4356                   0.0            0.0          0.0
selftest_R11 (TTA)         0.2692 0.5805        0.7429            0.3524               0.5327                    0.4356                   0.0            0.0          0.0
```

## Step 2: in the hybrid map, against E9

```
                     map  destroyed_iou   miou  building_iou  destroyed_recall  destroyed_precision  xbd_photos_destroyed_iou  turkey_destroyed_iou  gain_over_E9  miou_change
               E9 hybrid         0.3905 0.6008        0.6829            0.5533               0.5703                    0.4356                0.3954           0.0          0.0
hybrid with selftest_R11         0.3905 0.6008        0.6829            0.5533               0.5703                    0.4356                0.3954           0.0          0.0
```
