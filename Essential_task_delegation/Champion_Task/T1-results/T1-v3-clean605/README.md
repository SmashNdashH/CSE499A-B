# T1 v3 survivability heatmap on the 605 clean validation pairs

From `t1-survivability-heatmap-v3-clean605.ipynb` (audit fix C2, 10 Dec, PC). T1 v3's saved per-image results (`../T1-v3/T1_per_image.csv`) re-scored without the 40 validation pairs that share a photo with training (E5's split, from `L4-results/L4/l4_per_image.csv`). Same masks (`R9_tta`), hot spots and tests; nothing re-mapped. The all-645 rows reproduce T1 v3's `T1_summary.csv` exactly.

| subset | images | with_destroyed | hot_spots | zone_on_destroyed_% | point_on_destroyed_% | point_on_damage_% | point_on_destroyed_with_destroyed_% | safe_on_building_% |
|---|---|---|---|---|---|---|---|---|
| all 645 | 645 | 216 | 694 | 34.87 | 28.67 | 73.63 | 50.13 | 2.82 |
| clean 605 | 605 | 183 | 628 | 29.94 | 23.41 | 72.61 | 44.28 | 3.08 |
| leaked 40 | 40 | 33 | 66 | 81.82 | 78.79 | 83.33 | 80.0 | 0.0 |

- `point_on_destroyed`: hot spots whose marked point is within 20 px (a 41 x 41 square) of a true destroyed building; `zone_on_destroyed`: hot-spot zones that overlap one; `safe_on_building`: safe areas on a true building.
- **Use the clean-605 row.** The 40 leaked pairs are near-copies of training fire photos and score far higher, so the all-645 numbers overstate T1 v3. For unseen test photos, E7 step 3 scored the hybrid map's hot spots instead.
- **Expected before the run** (from the 8 Dec audit): 23.41% and 44.28% on clean 605. **Result:** 23.41% and 44.28%, met.

Files: `T1_summary_clean605.csv` (every row of T1 v3's summary, for all 645, clean 605 and leaked 40).
