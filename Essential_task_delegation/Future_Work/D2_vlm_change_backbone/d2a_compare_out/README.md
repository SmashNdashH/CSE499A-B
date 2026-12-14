# D2a: the frozen VLM encoder's damage map against R11 and in the hybrid map

From `d2a-compare.ipynb` (a copy of step 9's comparison) with each D2a seed's per-photo counts. The rule was fixed in D2's README.

**Verdict: D2a passes step 1 (beats R11) but not step 2 (the hybrid map): E9's hybrid stays.**

## Step 1: against R11 (605 clean validation pairs, 8-view TTA)

```
          map  destroyed_iou   miou  building_iou  destroyed_recall  destroyed_precision  xbd_photos_destroyed_iou  turkey_destroyed_iou  gain_over_R11  miou_change
    R11 (TTA)         0.2692 0.5805        0.7429            0.3524               0.5327                    0.4356                0.0000         0.0000       0.0000
D2as123 (TTA)         0.3434 0.5996        0.7351            0.4638               0.5695                    0.4336                0.2755         0.0742       0.0191
    D2a (TTA)         0.3628 0.6043        0.7380            0.5124               0.5541                    0.4292                0.3363         0.0936       0.0238
  D2as7 (TTA)         0.3538 0.6032        0.7350            0.4797               0.5742                    0.4335                0.3084         0.0846       0.0226
```

## Step 2: in the hybrid map, against E9

```
                map  destroyed_iou   miou  building_iou  destroyed_recall  destroyed_precision  xbd_photos_destroyed_iou  turkey_destroyed_iou  gain_over_E9  miou_change
          E9 hybrid         0.3905 0.6008        0.6829            0.5533               0.5703                    0.4356                0.3954        0.0000       0.0000
hybrid with D2as123         0.3889 0.5965        0.6780            0.5437               0.5773                    0.4336                0.3954       -0.0016      -0.0043
    hybrid with D2a         0.3873 0.5947        0.6784            0.5489               0.5681                    0.4292                0.3954       -0.0032      -0.0061
  hybrid with D2as7         0.3884 0.5969        0.6769            0.5377               0.5832                    0.4335                0.3954       -0.0021      -0.0039
```
