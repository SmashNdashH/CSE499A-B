# D8 (b): footprints + an after-only grader

R9 self-check on 605 clean validation pairs: mIoU 0.5402, destroyed 0.2874 (published (0.5402, 0.2874)).

| Map, 375 clean validation pairs | mIoU | Destroyed IoU | Building IoU |
|---|---|---|---|
| Footprints + after-only grader | 0.5362 | 0.2647 | 0.5704 |
| R9 with TTA | 0.5872 | 0.3645 | 0.6282 |

**Fails:** destroyed -0.0998 (rule > +0.013), mIoU -0.0510 (rule at most -0.005). Test: not used.

Graders: seed 42: epoch 2, held-out grade IoU 0.5885; seed 43: epoch 2, held-out grade IoU 0.5928; seed 44: epoch 8, held-out grade IoU 0.5983
