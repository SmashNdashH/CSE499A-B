# D2b: the LoRA-fine-tuned VLM encoder's damage map against R11, in the hybrid map, and against D2a

From `d2b-compare.ipynb` (a copy of D2a's comparison) with each run's per-photo counts. The rule was fixed in D2's README.

**Verdict: D2b passes step 1 (beats R11) but not step 2 (the hybrid map): E9's hybrid stays.**

## Step 1: against R11 (605 clean validation pairs, 8-view TTA)

```
          map  destroyed_iou   miou  building_iou  destroyed_recall  destroyed_precision  xbd_photos_destroyed_iou  turkey_destroyed_iou  gain_over_R11  miou_change
    R11 (TTA)         0.2692 0.5805        0.7429            0.3524               0.5327                    0.4356                0.0000         0.0000       0.0000
D2as123 (TTA)         0.3434 0.5996        0.7351            0.4638               0.5695                    0.4336                0.2755         0.0742       0.0191
    D2a (TTA)         0.3628 0.6043        0.7380            0.5124               0.5541                    0.4292                0.3363         0.0936       0.0238
  D2as7 (TTA)         0.3538 0.6032        0.7350            0.4797               0.5742                    0.4335                0.3084         0.0846       0.0226
    D2b (TTA)         0.3672 0.6105        0.7456            0.5187               0.5570                    0.4291                0.3494         0.0980       0.0300
  D2bs7 (TTA)         0.3682 0.6133        0.7417            0.5163               0.5620                    0.4342                0.3437         0.0990       0.0328
```

## Step 2: in the hybrid map, against E9

```
                map  destroyed_iou   miou  building_iou  destroyed_recall  destroyed_precision  xbd_photos_destroyed_iou  turkey_destroyed_iou  gain_over_E9  miou_change
          E9 hybrid         0.3905 0.6008        0.6829            0.5533               0.5703                    0.4356                0.3954        0.0000       0.0000
hybrid with D2as123         0.3889 0.5965        0.6780            0.5437               0.5773                    0.4336                0.3954       -0.0016      -0.0043
    hybrid with D2a         0.3873 0.5947        0.6784            0.5489               0.5681                    0.4292                0.3954       -0.0032      -0.0061
  hybrid with D2as7         0.3884 0.5969        0.6769            0.5377               0.5832                    0.4335                0.3954       -0.0021      -0.0039
    hybrid with D2b         0.3871 0.5999        0.6816            0.5465               0.5702                    0.4291                0.3954       -0.0034      -0.0009
  hybrid with D2bs7         0.3900 0.6013        0.6796            0.5543               0.5681                    0.4342                0.3954       -0.0005       0.0005
```

## D2b against D2a (same seed)

```
 seed    d2a    d2b  d2b_minus_d2a  miou_d2b_minus_d2a  xbd_d2b_minus_d2a
  D2b 0.3628 0.3672         0.0044              0.0062            -0.0001
D2bs7 0.3538 0.3682         0.0144              0.0102             0.0007
```
