# D3. One model that answers and draws

Part of the D-track (11 Dec 2026). The most ambitious of the three VLM steps; it needs D2's decoder. Plan: [`../../Future_Work_Implementation_Plan.md`](../../Future_Work_Implementation_Plan.md), section D.

## What
Our 3B learns to output masks as well as words, in the style of LISA (Lai et al., CVPR 2024):
- **A new token:** a special `<SEG>` token is added to the 3B's vocabulary.
- **When the 3B emits it**, the language model's last hidden state at that token goes through a small projection.
- **That projection conditions D2's decoder** (cross-attention or a FiLM scale-and-shift on each decoder stage). The decoder then draws the mask from the encoder's features of the same photos.
- **Inputs:** the before- and after-photo and a request, such as "outline the destroyed buildings" or "outline the damaged buildings near the road".
- **Outputs:** an answer in words plus a 4-class or 1-class mask.
- **Training:**
  - DisasterM3's Referring Expression Segmentation entries: we used their masks to train the U-Net but left the task itself out of the 3B's training;
  - plus the 3B's usual six-task question data, so it keeps answering;
  - LoRA on the language model (as now), the decoder trained, and the encoder frozen or LoRA as D2 decides.

## Why
- The full answer to the supervisor: the VLM changed inside its architecture so that it does the U-Net's job and its own, from the same features.
- **The research question:** does learning to draw damage help answering about it (counting, especially), or the reverse? Our counting result (the 3B reads answer options, not buildings: 64.04% of fair counting questions with no photo) suggests answers grounded in a mask could help.

## What it improves
- **Goal O2:** grounded counting, so counts come from the model's own mask, not the options.
- **Goal O1:** a referring map ("only the destroyed ones on the east side").
- **The CVPR version:** the headline contribution if it works.

## How
1. **Prerequisites:** D2a or D2b trained (the decoder), and the 3B (`AbrarAlam/disasterm3-qwen25vl3b-l2/c/final`).
2. **Copy the code:** copy `Champion_Task/l2-step2-train-3b.ipynb` (the 3B's training) to `Future_Work/D3_talk_and_draw/d3-seg-token-train.ipynb`, then:
   - add `<SEG>` to the tokenizer and resize the embeddings;
   - add the decoder and the projection;
   - the loss becomes the 3B's answer loss + the mask loss (D2's) on examples with a mask;
   - keep the full-precision fix for the vision layer and the GPU-0 stop broadcast across GPUs.
3. **Data:** a new example builder from `train_release.json`: Referring Expression Segmentation entries with optical photos, held-out after-photos excluded (the same 1-in-20 rule as the 3B's training), each with its prompt and mask.
4. **Smoke test:** 16 examples. Check the mask loss falls and that answers still parse.
5. **Full run:** one epoch, sessions resumed from Hugging Face checkpoints as B3 and B6 do, on two T4s (DDP).
6. **Evaluate:**
   - the benchmark's referring-segmentation questions (gIoU and cIoU, LISA's measures);
   - the six tasks (must not drop more than 1 point against 43.74%);
   - fair counting with no options (count from the drawn mask against the blind rule's 40.9%).

## Compute and cost
60 to 100+ GPU h. High risk on T4s:
- no bfloat16, and half precision overflows in the vision part;
- the 3B in 4-bit plus a decoder must fit 15 GB per GPU.

## The rule, to be fixed in the notebook's first cell before the full run
- **The six tasks:** the mean of six at most 1 point below 43.74%.
- **Counting:** with no options, fair counting by the drawn mask beats the blind rule's 40.9% beyond chance (exact McNemar, p < 0.05).
- **Referring segmentation:** gIoU reported against the benchmark's published models, if its table has them.

## Expectation
Uncertain. Write it into the notebook's first cell after D2's results, before the full run.

## Risks and fallback
- **Out of memory:** a 1-class mask head, LoRA rank 8, gradient checkpointing.
- **Answers degrade:** lower the mask-loss weight (fix the weight before the run).
- **Too slow:** a single-task run (segmentation only) first, reported as such.

## Feeds
The CVPR version's main contribution (if it passes), or its future work.

## Related work
- **LISA**, Reasoning Segmentation via Large Language Model (Lai et al., CVPR 2024).
- **GLaMM**, Pixel Grounding Large Multimodal Model (Rasheed et al., CVPR 2024).
- **PixelLM** (Ren et al., CVPR 2024).
- **GeoPixel**, pixel grounding for remote sensing (Shabbir et al., ICML 2025).
- **DisasterM3** (Wang et al., 2025): the data and the benchmark.

## Status
Planned 11 Dec 2026. Not built. Starts after D2.
