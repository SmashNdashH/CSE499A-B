# L3 step 8: find-then-grade (C4's half for non-xBD photos) on a laptop processor

From `l3-step8-c4-cpu-timing.ipynb`, run in Jupyter on Abrar's PC with no GPU (Intel64 Family 6 Model 186 Stepping 2, GenuineIntel, 10 threads). SAM 3 in fp32 and the grader (seed 42) on 8 non-xBD test pairs, with E7 step 2's code.

**By the rule (at most 5 min per pair and 12 GB): usable on a laptop.** SAM 3 takes 162.9 s per photo on average (load 20.8 s), the grader 0.54 s; peak memory 6.85 GB. R11 on xBD photos: 1.75 (L1c: 8-bit, 4 threads of Kaggle's Xeon; not re-timed here).

## Per pair

```
                           pair  sam3_s  outlines_cpu  outlines_gpu  grader_s  total_s  Intact  Damaged  Destroyed  outline_change_pct
turkey_earthquake5_post_357.png   163.7            26            26      0.46   164.16      25        0          0                 0.0
turkey_earthquake3_post_260.png   145.1            28            30      0.50   145.60      25        0          0                -6.7
turkey_earthquake4_post_304.png   205.6            36            36      0.68   206.28      33        0          0                 0.0
    beriut_explosion_post_8.png   192.6             7             7      0.13   192.73       3        4          0                 0.0
   beriut_explosion_post_11.png   185.3            10            10      0.18   185.48       8        0          1                 0.0
        libya_flood_post_96.png   138.5            27            20      0.45   138.95      23        3          0                35.0
   noto_earthquake_post_151.png   138.5            26            26      0.41   138.91       6        2          6                 0.0
     ian_hurricane_post_758.png   134.2            94            94      1.49   135.69      91        1          1                 0.0
```

## Expectation against result

| expectation (30 Nov) | result | met |
|---|---|---|
| SAM 3 at 1-4 min per photo | 162.9 s mean | True |
| the grader under 5 s per photo | 0.54 s mean | True |
| SAM 3's load under 2 min | 20.8 s | True |
| peak memory 5-9 GB | 6.85 GB | True |
| outline counts within 10% of the GPU run on most photos | 7 of 8 | True |

Files: `per_pair.csv`, `summary.json`.
