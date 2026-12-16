# D2. The VLM's encoder as a change-detection backbone

Part of the D-track (11 Dec 2026, the supervisor's question on changing the VLM's architecture). This is the main experiment; D1 comes first, D3 builds on D2. Plan: [`../../Future_Work_Implementation_Plan.md`](../../Future_Work_Implementation_Plan.md), section D.

## What
A damage map made by the VLM's own vision encoder.

**Architecture:**
- Qwen2.5-VL-3B's vision encoder reads the before- and after-photo with shared weights (a Siamese setup).
- Features are taken from four depths: blocks 7, 15, 23 and 31, the encoder's full-attention blocks.
- At each depth, the before and after features are fused as [before, after, |after - before|] and reduced by a 1x1 convolution.
- A DPT-style decoder (Ranftl et al.) brings them back to full resolution step by step.
- A small CNN branch on the six raw channels (ResNet-18 stem, 1/2 and 1/4 resolution) adds the fine detail that 14 px patches lose.
- **Output:** a 4-class mask (background, intact, damaged, destroyed), the same as our U-Net's.

**Two stages:**
- **D2a, frozen encoder:** only the decoder and CNN branch train.
- **D2b, encoder fine-tuned:** LoRA, rank 16, on all 32 blocks.

**Training:** our before-and-after U-Net's recipe (R11), unchanged where the encoder allows:
- the focal Tversky loss (alpha 0.3, beta 0.7, gamma 2) with a Lovász term (weight 0.4) for the last 20%;
- the damage-favouring sampler;
- the same 6,443 pairs and split;
- 784 px crops (28 tokens a side; R11: 768);
- inference on 1036 px padded photos, with 8-view TTA as R11.

**Technical note (window order):** the encoder keeps its intermediate tokens in window order. The block outputs must be put back in image order (`reverse_indices` at the 2x2 merge-unit level, as the encoder's own `forward` does before its merger) before they can be reshaped into a (H/14, W/14) map. Self-check it on a synthetic image whose patches encode their own positions.

## Why
- The supervisor's question, answered at the architecture level: can the VLM itself produce the U-Net's dense map?
- Shallow fusion (text) failed for us. D1 tests features per building; D2 tests features per pixel.

## What it improves
- **Goal O1:** a second map family. If it ties or beats the U-Net, the system needs one encoder, not three models.
- **The CVPR version:** "do VLM features map disaster damage better than a CNN?", answered under our rules, with two seeds and event-grouped intervals.

## How
1. **Copy the code:**
   - copy `Champion_Task/d4-champion-model-R11.ipynb` (or the notebook that trained R11; find it from `Champion_Task/R11-results/`) to `Future_Work/D2_vlm_change_backbone/d2a-vlm-backbone-frozen.ipynb`;
   - replace `build_model` with the Siamese encoder + decoder above;
   - keep every data, loss and evaluation cell.
2. **Self-checks first:**
   - window-order restore;
   - output shape (1, 4, 784, 784);
   - finite features with the full-precision last block (as D1);
   - one training step on 2 pairs;
   - memory under 15 GB at batch 2.
3. **Smoke test:** 20 pairs, 1 epoch. Print the projected epoch time.
4. **Full D2a:** 15 epochs (the time budget, stated; R11 used 40) on one T4, seeds 42 and 7. Push each checkpoint to Hugging Face before scoring.
5. **Evaluate with E5's protocol:** the 645 validation images and the 605 clean ones, full resolution, single view and 8-view TTA. Then, if the rule passes, the 2,007 test pairs once, through `Champion_Task/e7-step2-chain-on-test-pairs.ipynb`'s scoring (a copy).
6. **D2b:** the same notebook with LoRA on the encoder, only if D2a is within 0.03 of R11 on validation destroyed IoU, or if D1b passes.

## Data
The DisasterM3 mirror on Kaggle (as R11), the clean split files from E5, and the test photos (`redwannewaz/disasterm3-bench-mirror-v2`).

## Compute and cost
| Stage | Estimate |
|---|---|
| D2a | about 8 to 10 GPU h per seed (15 epochs) |
| D2b | about 15 to 20 GPU h per seed |
| Total with two seeds | 25 to 40 GPU h for D2a, more with D2b |

## The rule, fixed before the run
The project's keep rule for a new map model, against R11 with TTA on the 605 clean validation pairs (0.2692 destroyed IoU, 0.5805 mIoU):
- destroyed IoU must rise by more than 0.013 (the seed noise), on both seeds or their mean;
- mIoU may not drop by more than 0.005.

**Then, in the hybrid map:** D2 in the U-Net's place on xBD photos must beat E9's 0.3905 by at least 0.005, then the test pairs once (0.4477, redraw interval above 0, the event interval and Turkey reported).

**Why these numbers:** they are the rules every map model since R1 has met or failed (`Task_Ledger.md` §1), so D2's result is comparable with all of them.

**Alternatives, and why not:**
- building-level F1 (xView2's metric) is reported beside, not the rule;
- a new margin would make the result incomparable with the earlier runs.

## Expectation, to be fixed in D2a's first cell before its run
- **D2a:** below R11 on xBD photos (the frozen encoder's 14 px patches blur small buildings) but closer on the sharper photos. Roughly 0.20 to 0.27 destroyed IoU on the clean validation pairs; Turkey above R11's 0.087.
- **D2b:** level with R11 at best.

These ranges are a guess, written so a surprise is visible. Rewrite them in the notebook if the smoke test's numbers suggest otherwise, before the full run.

## Risks and fallback
- **Memory at 784 px:** two photos of 3,136 patches each through 32 blocks, under LoRA. Fallback: 560 px crops (20 tokens), gradient checkpointing, batch 1 with accumulation.
- **Half-precision overflow:** the last block in fp32, as our 3B.
- **Slow training:** fewer epochs, stated as a budget.
- **If D2 fails:** it is a negative result with a clear lesson (the encoder's patch size against building size), reported as such.

## Feeds
The CVPR version (method, main table, ablation of frozen against fine-tuned), D3 (its decoder), the poster's "next steps".

## Related work
- **DPT**, Vision Transformers for Dense Prediction (Ranftl et al., ICCV 2021): the decoder.
- **ViT-Adapter** (Chen et al., ICLR 2023): a CNN branch beside a ViT for dense tasks.
- **ChangeCLIP** (Dong et al., ISPRS Journal of Photogrammetry and Remote Sensing, 2024) and **BAN**, foundation-model change detection (Li et al., IEEE TGRS 2024): CLIP-style encoders for remote-sensing change detection.
- **xBD** (Gupta et al., CVPRW 2019): the data.

## Status
- **D2a built 11 Dec** ([`build_d2a_notebook.py`](build_d2a_notebook.py) from R11's notebook; one notebook per seed in [`d2a/`](d2a/)).
  - **R11 unchanged:** data, sampler, loss, training loop and E-protocol evaluation.
  - **New:** the frozen encoder with the window-order restore (self-checked against the encoder's own patch embeddings on a 224 x 280 photo); a DPT-style decoder over blocks 7, 15, 23 and 31; a ResNet-18 detail branch; 9.3 M trainable parameters.
  - **Smoke tests on acc4, three tries:**
    - the first stopped at `get_window_index`, which transformers 5 moved to `transformers.vision_utils.get_vision_window_index`;
    - the second ran, but its validation loss was NaN: summing 3 x 1280 encoder channels in half precision overflows on full-size photos;
    - **the third passed**, with the 1 x 1 reduce in full precision and a new self-check of finite logits on a 1036 px padded photo. Validation loss 0.427, peak memory 10.1 GB.
  - **Before the full runs:** checkpoints go to the repo the accounts' write tokens are limited to (`AbrarAlam/disasterm3-qwen25vl3b-l2`, folder `d2a/<run>/`), pushed at every validation epoch. R11's own per-run repo would have failed with those tokens.
- **Full runs from 11 Dec, 19:00:**
  - `D2a` (seed 42) on acc4, 10 h this session;
  - `D2as7` (seed 7) on acc3, 7.5 h this session.

  Both resume from Hugging Face after the 12 Dec reset until their 15 epochs are done, then the final evaluation.
- **12 Dec, 00:53:** an extra seed, `D2as123`, on acc5, reported beside the rule's two seeds.
- **Interim, not a result (12 Dec, 02:30), D2as7 session 1** ([`d2a/seed7/session1_out/`](d2a/seed7/session1_out/)):
  - progress: 4 of 15 epochs, about 90 min per epoch plus 17 min per validation; the checkpoints are on Hugging Face (`d2a/D2as7/`);
  - in-training validation (all 645 images, single view): epoch 2 mIoU 0.492, destroyed 0.240; **epoch 4 mIoU 0.536, destroyed 0.290**;
  - R11's training history on the same measure: epoch 4 mIoU 0.500, destroyed 0.206; its final epoch 40 mIoU 0.581, destroyed 0.291. So D2a matches R11's final destroyed IoU at epoch 4, above the expectation fixed before the run (0.20 to 0.27);
  - **the verdict waits** for the rule's measure (the final epoch, 8-view TTA, the 605 clean pairs, both seeds).
  - Session 2 starts on acc3 at 06:03 (acc3's 3.3 h left can't reach the next save).
- **12 Dec, sessions 2 and 3:** D2as7 reached epoch 10 (in-training destroyed 0.330 at epoch 8, single view), D2as123 epoch 10 (0.321 at epoch 8); both continue on acc3 and acc5. Local checkpoints deleted after each Hugging Face push.
- **13 Dec, 00:18: D2a (seed 42) finished all 15 epochs and its final evaluation** ([`d2a/seed42/final_out/d4_D2a/`](d2a/seed42/final_out/d4_D2a/): `D4_D2a.csv`, `per_image_counts.csv`, `history.json`; the model on Hugging Face, `d2a/D2a/`). **One seed, not yet the verdict:**

  | Seed 42, last epoch, full photos | mIoU | Destroyed IoU |
  |---|---|---|
  | All 645 validation pairs, single view / TTA | 0.5964 / 0.6087 | 0.3606 / 0.3798 |
  | **605 clean pairs, TTA (the rule's measure)** | **0.6043** | **0.3628** |
  | R11 with TTA on the same 605 clean pairs | 0.5805 | 0.2692 |

  - On the rule's measure seed 42 is +0.094 destroyed IoU and +0.024 mIoU above R11 (the rule needs more than +0.013 and at most -0.005), far above the expectation fixed before the run (0.20 to 0.27 destroyed IoU on the clean pairs, below R11).
  - **The verdict waits for D2as7's final evaluation** (both seeds or their mean, through [`d2a-compare.ipynb`](d2a-compare.ipynb)); then step 2 (the hybrid with D2a in R11's place against E9 on validation) and, only if both pass, the test pairs once.
- **14 Dec: verdict, all three seeds ([`d2a-compare.ipynb`](d2a-compare.ipynb), [`d2a_compare_out/README.md`](d2a_compare_out/README.md)): step 1 passes, step 2 fails; E9's hybrid stays and the test pairs were not used.** Every rebuilt reference score reproduced its published value first.

  | 605 clean validation pairs, TTA | Destroyed IoU | mIoU | xBD photos, destroyed | Turkey, destroyed |
  |---|---|---|---|---|
  | R11 | 0.2692 | 0.5805 | 0.4356 | 0.0000 |
  | D2a, seed 42 | 0.3628 | 0.6043 | 0.4292 | 0.3363 |
  | D2a, seed 7 | 0.3538 | 0.6032 | 0.4335 | 0.3084 |
  | D2a, seed 123 (reported only) | 0.3434 | 0.5996 | 0.4336 | 0.2755 |
  | E9 hybrid (today's map) | **0.3905** | 0.6008 | 0.4356 | 0.3954 |
  | Hybrid with D2a (seed 42 / 7) in R11's place | 0.3873 / 0.3884 | 0.5947 / 0.5969 | | |

  - **Step 1 (against R11): passes on both seeds**, +0.094 and +0.085 destroyed IoU, mIoU +0.024 and +0.023 (rule: more than +0.013, mIoU at most -0.005). Far above the expectation (0.20 to 0.27).
  - **Step 2 (in the hybrid against E9): fails**, -0.003 and -0.002 destroyed IoU, mIoU -0.006 and -0.004 (rule: +0.005).
  - **Why:** D2a's whole gain is on the sharper, partly angled photos (Turkey 0.31 to 0.34 against R11's 0.00); on xBD photos it is level with R11 (0.429 to 0.434 against 0.436). The hybrid sends those sharper photos to find-then-grade already (Turkey 0.395), and uses R11 only on xBD photos, where D2a adds nothing.
  - **What it means:** as one model, the 3B's frozen encoder with a small decoder is a much better map than the CNN U-Net (0.36 against 0.27) and needs no building finder, though it stays below the two-path hybrid (0.39). A stand-alone D2a map is a simpler option for a site or device that can't run SAM 3, if it fits; not planned. The models are on Hugging Face (`d2a/D2a/`, `d2a/D2as7/`, `d2a/D2as123/`); local checkpoints deleted.

### D2b, the encoder fine-tuned (Abrar's "go 2", 15 Dec)
- **Its condition holds:** step 6 above runs D2b if D2a is within 0.03 of R11; D2a is 0.085 to 0.094 above it.
- **What changed from step 6, and why:** step 6 planned D2a's notebook with LoRA, trained from scratch for 15 epochs. D2a's own epochs took about 90 minutes (the README's 8 to 10 GPU h per seed was low: 15 epochs of 90 minutes plus 8 validations of 17 minutes is about 25 h per seed). Back-propagating through the encoder makes an epoch several times that, so 15 epochs would take about 70 GPU h per seed, more than the five accounts' 55 h before the 19 Dec reset. So D2b is **warm-started from D2a's trained decoder** (same seed; LoRA's B starts at zero, so D2b's first step is exactly D2a's model) and fine-tuned for a stated budget of epochs (3, set from the smoke test's projected epoch time).
  - **Why warm start is sound:** it is LP-FT (Kumar et al., "Fine-Tuning can Distort Pretrained Features and Underperform Out-of-Distribution", ICLR 2022): train the head on frozen features first, then fine-tune, which distorts the pretrained features less than fine-tuning with a random head. It also makes D2b against D2a a clean ablation: the only addition is fine-tuning the encoder.
  - **Alternatives, and why not:** from scratch with fewer epochs (undertrained against D2a's 15, so an unfair comparison); one seed only (the rule needs two, or their mean); waiting for the reset (the course ends this week).
- **The recipe:** LoRA rank 16, alpha 32, on every block's attention (`qkv`, `proj`; 64 layers); the encoder's own weights frozen; gradient checkpointing in the encoder; learning rates 1e-4 (LoRA) and 2e-5 (decoder and detail branch, already trained), cosine; everything else D2a's. Checkpoints to Hugging Face `d2b/<run>/` after every epoch. Built by [`build_d2b_notebook.py`](build_d2b_notebook.py) from D2a's seed-42 notebook (untouched); one folder per seed and account in [`d2b/`](d2b/). The LoRA set-up (64 layers found by the pattern, gradients reaching them under checkpointing) was checked first on a tiny random Qwen2.5-VL encoder on the PC.
- **The rule (unchanged, D2a's):** step 1 against R11 (more than +0.013 destroyed IoU on the 605 clean pairs with TTA, both seeds or their mean; mIoU at most -0.005); step 2, in the hybrid against E9 (+0.005 over 0.3905); then the test pairs once. D2b against D2a (same seed) reported beside it.
- **Expectation, before the smoke test (15 Dec, 02:20):** fine-tuning should help most where 14 px patches blur small buildings, the xBD photos, where D2a was level with R11. D2b at 0.35 to 0.39 destroyed IoU (step 1 passes again), xBD photos 0.43 to 0.45, the hybrid at 0.388 to 0.396, so step 2 (0.3955 needed) passes only at the top of that range. A drop below D2a would mean the short fine-tune overfits or distorts the features.
- **Smoke test (acc4, 15 Dec):**
  - **Try 1 (04:57) stopped at the LoRA step:** peft refuses Kaggle's torchao 0.10 ("incompatible version of torchao"), the clash L0's merge hit on 26 Oct. The 3B's notebooks remove torchao first; D2a's notebook never needed peft. A builder bug (an `outputs` field on the markdown cell) then crashed papermill's error report and hid the real error until the executed notebook was read. Both fixed in the builder.
  - **Try 2 (05:24 to 05:52) passed:** warm start loaded D2a's 74 tensors (LoRA's 128 at their initial values); LoRA on 64 layers, 3.93 M weights (13.2 M trainable in all); one training step at the full 4 x 784 px batch **12.5 s, peak memory 8.6 GB**; projected epoch (5,798 pairs) **5.04 h**, plus about 17 min of validation. Its validation numbers (8 photos, 280 px crops) mean nothing. Outputs in [`d2b/smoke_out/`](d2b/smoke_out/) (model files deleted).
- **Epoch budget:** 3 (about 16 h of training plus the final evaluation per seed). Session limit 11.3 h, so a session fits two epochs and the next finishes the third and the evaluation.
- **Full runs (pushed 05:54):** seed 42 (`D2b`) on acc4 (20.0 GPU h left); seed 7 (`D2bs7`) on acc1 (12.6 h), its second session on acc3 or acc5 from Hugging Face (`d2b/D2bs7/`).
- **Seed 42, session 1 (05:54 to 12:12, acc4):** epoch 1 took 352 min with its validation (5.9 h, against 5.3 projected: the smoke test timed the GPU step on random tensors, not the data loading), so the time guard stopped before epoch 2 (5.9 + 5.9 h would pass the 11.3 h limit). Checkpoint pushed to `d2b/D2b/`; local copies deleted. In-training validation after epoch 1 (645 photos, single view, not the rule's measure): mIoU 0.5901, destroyed 0.3489; D2a's final on the same measure was 0.5964 and 0.3606. Outputs in [`d2b/seed42_tamannamou123/session1_out/`](d2b/seed42_tamannamou123/session1_out/).
- **Result (16 Dec, about 03:40): step 1 passes, step 2 fails; E9's hybrid stays and the test pairs were not used.** From [`d2b-compare.ipynb`](d2b-compare.ipynb) (built by [`build_d2b_compare.py`](build_d2b_compare.py), a copy of D2a's comparison; it rebuilt R11's 0.2692, E9's 0.3905 and D2a's three seeds exactly before scoring D2b); outputs in [`d2b_compare_out/`](d2b_compare_out/README.md). Each seed's final evaluation: [`d2b/seed42_tamannamou123/session3_out/`](d2b/seed42_tamannamou123/session3_out/), [`d2b/seed7_torshaalam/session3_out/`](d2b/seed7_torshaalam/session3_out/); models on Hugging Face (`d2b/D2b/`, `d2b/D2bs7/`), local copies deleted.

  | 605 clean validation pairs, TTA | Destroyed IoU | mIoU | xBD photos, destroyed | Turkey, destroyed | In the hybrid (E9: 0.3905) |
  |---|---|---|---|---|---|
  | R11 | 0.2692 | 0.5805 | 0.4356 | 0.0000 | 0.3905 (it is E9's map) |
  | D2a, seeds 42 / 7 (frozen) | 0.3628 / 0.3538 | 0.6043 / 0.6032 | 0.4292 / 0.4335 | 0.3363 / 0.3084 | 0.3873 / 0.3884 |
  | **D2b, seeds 42 / 7 (LoRA)** | **0.3672 / 0.3682** | **0.6105 / 0.6133** | 0.4291 / 0.4342 | 0.3494 / 0.3437 | 0.3871 / 0.3900 |

  - **Step 1 (against R11): passes on both seeds,** +0.098 and +0.099 destroyed IoU, mIoU +0.030 and +0.033 (rule: more than +0.013, mIoU at most -0.005).
  - **Step 2 (in the hybrid against E9): fails,** -0.0034 and -0.0005 (rule: +0.005), mIoU -0.0009 and +0.0005.
  - **What fine-tuning added (D2b against D2a, same seed):** destroyed IoU +0.004 and +0.014 (mean +0.009), mIoU +0.006 and +0.010. The mean is inside the project's seed noise for destroyed IoU (0.013), and D2a's own three seeds span 0.343 to 0.363. On xBD photos it added nothing (-0.0001, +0.0007); the gain is again on the sharper photos (Turkey +0.013 and +0.035), which the hybrid already grades with find-then-grade.
  - **Why the hybrid can't gain:** the hybrid uses the map model only on xBD photos, and there every model we have scored, R11, D2a and D2b, frozen or fine-tuned, lands at 0.429 to 0.436 destroyed IoU. That ceiling isn't the encoder's: whatever limits destroyed IoU on xBD photos (DisasterM3's merged damage classes, small destroyed buildings, outline error; Research_Directions §9b) limits a fine-tuned 3B encoder as much as a CNN.
  - **Against the expectation (written before the smoke test):** D2b 0.35 to 0.39 (hit: 0.367, 0.368); xBD photos 0.43 to 0.45 (seed 42 0.429 just below, seed 7 0.434 inside); hybrid 0.388 to 0.396 (seed 42 0.387 just below, seed 7 0.390 inside); step 2 passing only at the top of that range (it didn't pass). The guess that fine-tuning would help most on xBD photos was wrong.
  - **Cost:** 17.6 and 18.0 GPU h of training plus 2.3 h of evaluation per seed, about 40 GPU h for both, on acc1, acc3, acc4 and acc5.
  - **What it means:** as a single map model, the 3B's encoder with LoRA is the best we have (0.37 destroyed IoU, 0.61 mIoU, against R11's 0.27 and 0.58), and fine-tuning it is worth less than a seed's variation over keeping it frozen. In the full system, E9's two-path hybrid stays: the VLM encoder does not lift the xBD photos where the hybrid uses a map model.
- **So each session runs one epoch,** and a seed takes three sessions (about 19.5 GPU h with the final evaluation). Seed 42: sessions 2 and 3 on acc4 (13.3 h left; if the final evaluation runs out of hours, it reruns alone from the saved checkpoint on acc2). Seed 7: session 2 on acc3, session 3 on acc5.
