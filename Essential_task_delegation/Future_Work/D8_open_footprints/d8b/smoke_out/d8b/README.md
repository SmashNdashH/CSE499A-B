# D8 (b): footprints + an after-only grader (SMOKE TEST)

R9 self-check on 8 clean validation pairs: mIoU 0.5546, destroyed 0.1227 (published (0.5402, 0.2874)).

| Map, 375 clean validation pairs | mIoU | Destroyed IoU | Building IoU |
|---|---|---|---|
| Footprints + after-only grader | 0.2878 | 0.0000 | 0.6154 |
| R9 with TTA | 0.5205 | 0.0000 | 0.6260 |

**Fails:** destroyed +0.0000 (rule > +0.013), mIoU -0.2327 (rule at most -0.005). Test: not used.

Graders: seed 42: epoch 1, held-out grade IoU 0.3942
