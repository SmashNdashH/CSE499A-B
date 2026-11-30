# L2 step 4e: the 3B (c) at full photo size, against 756 px

From `l2-step4e-compare.ipynb` on the PC, from step 4e's saved answers (account 2, 30 Nov, 8.29 h), run 5 and L3. The rule was fixed in `l2-step4e-3b-full-size.ipynb`'s first cell before the run.

**By the rule: the photo-size caveat is dropped.** Mean of six, 756 px → full size: fp16 43.74 → 44.2, 4 bits 44.49 → 45.16 (within 1 point: {'fp16': True, '4 bits': True}). Clean: fp16 43.43 → 43.92, 4 bits 44.17 → 44.88. Overflowed answers: {'c_fp16': 0, 'c_nf4': 0}.

## By task

```
  copy    task  756px_%  full_%  change  only_full_right  only_756_right      p  same_answer_%
  fp16     DTR    62.04   61.76   -0.28               18              19 1.0000           86.4
  fp16     BBR    16.65   17.45    0.80               89              73 0.2385           64.7
  fp16     BDC    49.79   50.27    0.47               80              63 0.1807           92.2
  fp16     DRE    46.63   46.25   -0.37               15              22 0.3240           96.1
  fp16     DSR    35.38   34.73   -0.65              124             137 0.4577           65.0
  fp16     ORR    51.98   54.78    2.80               67              43 0.0279           81.5
  fp16 all six    40.88   41.22    0.34              393             357 0.2012           81.6
4 bits     DTR    63.17   62.61   -0.57               17              19 0.8679           86.7
4 bits     BBR    16.55   17.70    1.15               97              74 0.0922           66.1
4 bits     BDC    48.17   48.53    0.36               63              50 0.2589           92.0
4 bits     DRE    48.72   48.55   -0.16               20              23 0.7608           95.7
4 bits     DSR    34.63   34.73    0.10              124             122 0.9492           67.1
4 bits     ORR    55.71   58.86    3.15               68              41 0.0124           82.8
4 bits all six    40.88   41.44    0.56              389             329 0.0276           82.2
```

## Fair counting questions (2,002, largest option 20 or less)

- blind rule: 40.91%
- full fp16: 58.49%
- full 4 bits: 54.75%
- 756 px fp16: 57.39%
- 756 px 4 bits: 53.85%

Files: `by_task.csv`, `summary.json`; the run in `../L2S4E/`.
