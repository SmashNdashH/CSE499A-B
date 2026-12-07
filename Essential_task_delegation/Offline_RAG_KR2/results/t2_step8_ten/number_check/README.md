# T2 step 7: the numbers in T2 step 5's runs, side by side

Made by [t2_step8_number_check.ipynb](../../../t2_step8_number_check.ipynb) (T2 step 7's cells), on T2 step 8's ten scenes.
- Run 1 (`t2_step5_c4`) is the first run.
- Run 2 (`t2_step5_c4_fix`) adds fix (a), clearer facts, and fix (b), the number check while writing.
- Run 3 (`t2_step5_c4_fix2`), if listed, adds rule 2 to the check while writing.
- Run 4 (`t2_step5_c4_fix3`), if listed, adds requests that don't ask for numbers the facts lack, and a last guard.

**Rule 1** (fixed before run 1) passes a run with no wrong number. **Rule 2** (20 Nov, evening, fixed before run 3) also fails it for a misused number: a damage count used for staff, teams, shelters or other resources.

```
         run  rule                                      scene  numbers  ok  wrong  unsourced  misused verdict
t2_step8_ten     1                   beriut_explosion_post_16       71  71      0          0        0  passes
t2_step8_ten     1                   hawaii_wildfire_post_646      100 100      0          0        0  passes
t2_step8_ten     1      joplin_tornado_00000147_post_disaster      109 109      0          0        0  passes
t2_step8_ten     1                        libya_flood_post_90       98  98      0          0        0  passes
t2_step8_ten     1       moore_tornado_00000045_post_disaster       96  96      0          0        0  passes
t2_step8_ten     1                   noto_earthquake_post_162      120 120      0          0        0  passes
t2_step8_ten     1        palu_tsunami_00000180_post_disaster      134 134      0          0        0  passes
t2_step8_ten     1 santa_rosa_wildfire_00000155_post_disaster       91  91      0          0        0  passes
t2_step8_ten     1                turkey_earthquake4_post_327      115 115      0          0        0  passes
t2_step8_ten     1  tuscaloosa_tornado_00000037_post_disaster       93  93      0          0        0  passes
t2_step8_ten     2                   beriut_explosion_post_16       71  71      0          0        0  passes
t2_step8_ten     2                   hawaii_wildfire_post_646      100 100      0          0        0  passes
t2_step8_ten     2      joplin_tornado_00000147_post_disaster      109 109      0          0        0  passes
t2_step8_ten     2                        libya_flood_post_90       98  98      0          0        0  passes
t2_step8_ten     2       moore_tornado_00000045_post_disaster       96  96      0          0        0  passes
t2_step8_ten     2                   noto_earthquake_post_162      120 120      0          0        0  passes
t2_step8_ten     2        palu_tsunami_00000180_post_disaster      134 134      0          0        0  passes
t2_step8_ten     2 santa_rosa_wildfire_00000155_post_disaster       91  91      0          0        0  passes
t2_step8_ten     2                turkey_earthquake4_post_327      115 115      0          0        0  passes
t2_step8_ten     2  tuscaloosa_tornado_00000037_post_disaster       93  93      0          0        0  passes
```

Every number, with its verdict under both rules and its sentence, is in each run's folder (`numbers.csv`, `README.md`).
