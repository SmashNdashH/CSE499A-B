# D1. The VLM's eyes as the building grader

Part of the D-track (11 Dec 2026): the supervisor asked why our vision-language model (VLM) can't be changed inside its architecture to do the U-Net's job. D1 is the first and cheapest of three steps; D2 and D3 follow. Plan: [`../../Future_Work_Implementation_Plan.md`](../../Future_Work_Implementation_Plan.md), section D.

## What
- **Today's grader:** the hybrid map's find-then-grade path has SAM 3 outline every building on the before-photo, then three Siamese ResNet-50 graders (R16c step 9, called "E9") label each outline intact, damaged, destroyed or "not a building" from its before- and after-crops.
  - **Input:** two 160 px crops plus the building's outline.
  - **Training:** 10 epochs on SAM 3's outlines in 5,218 training images.
  - **Output:** four scores per building.
- **D1 swaps the ResNet-50 for the vision encoder of Qwen2.5-VL**, the same encoder our 3B uses. Our 3B's training changed only its language part, so this is exactly our 3B's encoder.
- **Three stages:**
  - **D1a, frozen (running 11 Dec):** each crop goes through the encoder once. A small head learns the grade from the building-weighted and whole-crop averages of the encoder's tokens.
    - Notebook: [`d1a-vlm-encoder-grader-probe.ipynb`](d1a-vlm-encoder-grader-probe.ipynb).
    - Builder: [`build_d1a_notebook.py`](build_d1a_notebook.py) copies step 9's data cells verbatim.
  - **D1b, fine-tuned:** low-rank adapters (LoRA) on the encoder's 32 blocks, trained end to end with the head, three seeds. Built after D1a reports.
  - **D1c, other encoders:**
    - the 7B's encoder (Qwen2.5-VL-7B);
    - the 7B encoder adapted on 1,800 building crops in L0b (its 824 MB adapter: `Champion_Task/L0b-results/L0b/adapter/`, local only; also in L0b's Kaggle output on account 2).

## Why
- **Grading, not finding, limits the map.** A perfect grader on SAM 3's outlines would lift the hybrid map from 0.448 to 0.544 destroyed IoU on the 2,007 test pairs, and Turkey from 0.376 to 0.703 (`Champion_Task/E7-results/audit_recheck_9dec/ceiling.csv`).
- **Shallow fusion already failed:**
  - our 7B grading crops in words got 176 of 300 buildings right, against 212 for the 45 MB grader (L0b, `Champion_Task/L0b-results/L0b/README.md`);
  - giving the 7B the U-Net's facts as text cost up to 9.9 points on a task (H1 V2, `Champion_Task/H1-V2-results/H1V2/README.md`).

  D1 tests deep fusion instead: the VLM's features feed the grader directly.
- **The research question:** do a general VLM's visual features grade building damage better than an ImageNet CNN, frozen and then fine-tuned, on the same outlines, data and rules?

## What it improves
- **Goal O1, the damage map:** the find-then-grade part, which matters most on sharper photos like Turkey's.
- **The CVPR version of the paper:** a controlled comparison of encoders, the first rung of the "deep integration" story.

## How (what to run)
1. **D1a smoke test:** acc5 (`torshaalam/d1a-vlm-encoder-grader-probe`, `SMOKE_TEST = True`), about 10 minutes.
   - Check the printed self-checks (patchify against the processor; finite features), the projected time, and that `instances_val_d1a.csv` and `instances_test_d1a.csv` have step 9's columns.
2. **D1a full run:** `python build_d1a_notebook.py --full`, then push the folder (same kernel id); about 3 to 4 h on a T4.
   - Download its output with `fetch_notebook.py` and `kg.ps1 <acc> kernels output` into `D1_vlm_grader/d1a_out/`.
3. **Score on the PC:** copy `Champion_Task/r16c-step9-compare.ipynb` to `Future_Work/D1_vlm_grader/d1a-compare.ipynb`.
   - Add the candidates "D1a" (three heads) and "E9 + D1a" (six graders).
   - Run the rule below in Jupyter so the outputs stay in the notebook.
4. **D1b:** copy the D1a notebook and replace "frozen features + head" with "encoder + LoRA (rank 16 on `qkv`, `proj` and the MLP of every block) + head".
   - Train on cached crops as step 9 does: 3 epochs, batch 32, encoder learning rate 1e-4, head 1e-3.
   - Use fp16 with the same full-precision layer, and push each grader to Hugging Face before grading.
   - About 4 h per seed on a T4; seeds 42, 43, 44 on three accounts at once.
5. **D1c:** the D1a notebook with `VLM_ID = "Qwen/Qwen2.5-VL-7B-Instruct"`. Its merged tokens have 3,584 numbers, and the full-precision layer name is the same. For L0b's adapter, attach L0b's output and apply the adapter to the 7B before taking `visual`.

## Data
The same inputs as R16c step 9: the DisasterM3 mirror, SAM 3's outlines on the training images (step 4) and on the validation images (E3), the test photos and E7 step 2's saved test outlines (`r16c-step9-test-outlines`, private, on accounts 1, 4 and 5).

## Compute and cost
| Stage | Estimate |
|---|---|
| D1a | about 3 to 4 GPU h |
| D1b | about 12 GPU h (3 seeds) |
| D1c, the 7B encoder | about 5 GPU h |

## The rule, fixed before the run (D1a's is in its notebook's first cell; D1b and D1c use the same)
1. **On the 605 clean validation pairs**, with the hybrid map built exactly as E9's:
   - a candidate must beat E9's 0.3905 destroyed IoU by at least 0.005;
   - its mIoU may be at most 0.01 below E9's 0.6008;
   - between candidates within 0.002, the one with fewer graders wins.
2. **Then the 2,007 test pairs, once** (one more labelled use of the test set):
   - it must beat E9's 0.4477, with the middle 95% of 10,000 paired redraws above 0 and mIoU at most 0.01 below 0.5657;
   - the interval over the 28 events and the Turkey score are reported beside it.

**Why this metric:**
- Destroyed IoU on the hybrid map is the paper's main score, and the 0.005 margin is the one every grader change has used (steps 9 to 11).
- **Alternatives, and why not:**
  - the held-out mean grade IoU is reported too, but it is not the decision, because steps 10 and 11 showed a better held-out grade can still make the map worse;
  - accuracy per building ignores building size.
- **Options from papers:**
  - an F1 per building, as in xView2;
  - object-level IoU, as in instance segmentation.

## Expectation (D1a, fixed before the run)
- Each head's held-out grade IoU: 0.55 to 0.62, against 0.626 to 0.631 for the ResNet-50s.
- D1a alone on validation: 0.33 to 0.38.
- E9 + D1a: 0.385 to 0.400.
- About a 1 in 4 chance of passing.

**Why:** a frozen encoder trained on web photos sees a small building through a few 28 px tokens.

D1b is expected to close most of the gap; D1c with the 7B, a little.

## Check
- Every number traces to `instances_*_d1a.csv` and the compare notebook's output.
- The PC rebuilds E9's 0.3905 before scoring anything new, as step 9's compare notebook does.

## Risks and fallback
- **Speed:** if feature extraction is too slow (the smoke test prints a projection), cut the test grading to the 739 sharper test pairs that find-then-grade actually grades. The rule does not change: xBD pairs go to the U-Net either way.
- **Overflow:** non-finite features are counted and reported. If more than 0.1% of rows, rerun with the whole encoder in fp32 (about 3 times slower).

## Feeds
- The paper's method and experiments (CVPR version), with a negative result kept if it fails.
- The ablation story "shallow fusion (H1 V2, L0b) against deep fusion (D1)".

## Related work
- Vision encoders as frozen backbones: linear probing in CLIP (Radford et al., ICML 2021).
- Siamese change classification: the xView2 baselines (Gupta et al., CVPRW 2019).
- Qwen2.5-VL's encoder: Bai et al., 2025.

## Status
- **11 Dec, 05:40:** D1a smoke test pushed to acc5 ([`d1a_smoke_out/`](d1a_smoke_out/)); it passed: 669 M encoder parameters, the patch order matches the processor's, no non-finite values. The head's learning rate went from 1e-3 to 1e-4 after its loss jumped from 1.41 to 4.04.
- **D1a full run (11 Dec, acc5, about 5.4 h; [`d1a_full_out/`](d1a_full_out/)):** features 118 min, heads 4 min, grading 194 min; 0 non-finite feature rows. The three heads are on Hugging Face (`d1-vlm-grader/`); the local copies were deleted.
- **D1a result (11 Dec, PC, [`d1a-compare.ipynb`](d1a-compare.ipynb), [`d1a_compare_out/README.md`](d1a_compare_out/README.md)): fails, E9 stays; the test pairs were not used.** Before scoring, the comparison rebuilt all 13 published scores and E9's 0.3905.

  | Map (605 clean validation pairs, hybrid map) | Destroyed IoU | mIoU | Destroyed recall | Sharper photos' destroyed IoU |
  |---|---|---|---|---|
  | E9 (step 9's three ResNet-50 graders) | 0.3905 | 0.6008 | 0.553 | 0.345 |
  | D1a (three heads on the frozen encoder) | 0.3015 (-0.089) | 0.5768 | 0.405 | 0.150 |
  | E9 + D1a (six graders averaged) | 0.3685 (-0.022) | 0.5959 | 0.492 | 0.292 |
  | Single heads (reported only) | 0.2946 to 0.3066 | | | |

  - **Against the expectation:**
    - held-out mean grade IoU 0.5722 to 0.5757: met (0.55 to 0.62);
    - D1a alone 0.3015: below the predicted 0.33 to 0.38;
    - E9 + D1a 0.3685: below the predicted 0.385 to 0.400;
    - D1a alone is not within 0.02 of E9 (-0.089).
  - **What it shows:**
    - the frozen encoder, trained on web photos, grades buildings much worse than a ResNet-50 trained on our crops;
    - the loss is on the sharper photos, the only ones the grader handles in the hybrid map (0.150 against 0.345);
    - adding its heads to E9's pulls the average down.
  - **Next, as fixed in D1a's first cell ("runs next either way"):** D1b fine-tunes the encoder with LoRA.
- **D1c result (11 Dec; acc3 about 5.7 h; PC [`d1c-compare.ipynb`](d1c-compare.ipynb), [`d1c_compare_out/README.md`](d1c_compare_out/README.md)): fails, E9 stays; the test pairs were not used.** Qwen2.5-VL-7B's frozen encoder, otherwise D1a unchanged. The heads are on Hugging Face (`d1-vlm-grader/d1c_head_seed*.pt`); the local copies were deleted.

  | Map (605 clean validation pairs) | Destroyed IoU | mIoU | Destroyed recall | Sharper photos |
  |---|---|---|---|---|
  | E9 | 0.3905 | 0.6008 | 0.553 | 0.345 |
  | D1c (7B's encoder, three heads) | 0.3164 (-0.074) | 0.5804 | 0.422 | 0.180 |
  | E9 + D1c | 0.3717 (-0.019) | 0.5959 | 0.498 | 0.299 |
  | D1a, for comparison (3B's encoder) | 0.3015 | 0.5768 | 0.405 | 0.150 |

  - **Against the expectation:**
    - held-out grade IoU 0.5864 to 0.5912, not within 0.01 of D1a's 0.5742 (+0.014): the 7B's encoder is a little better;
    - D1c alone and E9 + D1c fell below D1a's predicted ranges, as D1a's did.
  - **What it shows:** the larger model's encoder helps a little (+0.015 alone, +0.003 with E9) but is still far below a ResNet-50 trained on our crops.
- **D1b built and started (11 Dec), [`build_d1b_notebooks.py`](build_d1b_notebooks.py), one notebook per seed in [`d1b/`](d1b/):**
  - the 3B's encoder with LoRA (rank 16, 159 layers, 11.1 M trainable parameters) trained with the head;
  - a fixed balanced sample of about 24,000 training buildings, cached on disk;
  - training capped at 4.5 h; the rule and expectation are in each notebook's first cell.
  - **Smoke test (acc5) passed:** the adapters leave the features unchanged at the start; 0 non-finite steps; 8.75 s per step, so 3 epochs (5.5 h) will be cut by the cap.
  - **One change after the smoke test, before the full runs:** the head's learning rate is 1e-4, not the README's 1e-3. The smoke test's loss rose to 4.05, the same overshoot D1a's smoke test showed at 1e-3.
  - **Full runs from 11 Dec, about 10 h each:** seed 42 on acc5, 43 on acc4, 44 on acc3.
- **D1b result (11 Dec, 23:40; PC [`d1b-compare.ipynb`](d1b-compare.ipynb), [`d1b_compare_out/README.md`](d1b_compare_out/README.md)): fails, E9 stays; the test pairs were not used.**
  - **Training:** each seed did 2 full epochs over 23,886 cached buildings plus 1 step, cut by the 4.5 h cap; 0 non-finite steps. The adapters are on Hugging Face (`d1-vlm-grader/d1b_s*.pt`); the local copies were deleted.
  - **Held-out mean grade IoU:** 0.6213, 0.6254, 0.6179, close to step 9's ResNet-50s (0.626 to 0.631) and well above D1a's frozen 0.572 to 0.576.

  | Map (605 clean validation pairs) | Destroyed IoU | mIoU | Destroyed recall | Sharper photos |
  |---|---|---|---|---|
  | E9 | 0.3905 | 0.6008 | 0.553 | 0.345 |
  | D1b (three fine-tuned heads) | 0.3380 (-0.053) | 0.5854 | 0.462 | 0.232 |
  | E9 + D1b (six graders) | 0.3848 (-0.006) | 0.5998 | 0.526 | 0.330 |
  | Single seeds (reported only) | 0.3288 to 0.3404 | | | |

  - **Against the expectation (fixed before the run):** all three met: held-out 0.58 to 0.64; D1b alone 0.32 to 0.38 (0.338); E9 + D1b 0.375 to 0.395 (0.385).
  - **What it shows:**
    - fine-tuning the encoder closed most of the held-out gap to a ResNet-50 trained on our crops (0.62 against 0.63; frozen: 0.57);
    - on the map it still lags, most on the sharper photos (0.232 against 0.345);
    - adding it to E9 is level within noise (-0.006), not better;
    - as in steps 10 and 11, a better held-out grade doesn't guarantee a better map.
  - **What could still be tried (not planned):** more training than 2 epochs on 24,000 buildings (the ResNet-50s saw all 89,000 for 10 epochs).
  - **D2b's condition:** D2b runs only if D2a comes within 0.03 of R11, since D1b did not pass.
