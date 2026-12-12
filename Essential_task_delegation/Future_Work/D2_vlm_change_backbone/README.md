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
