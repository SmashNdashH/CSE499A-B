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

## Build (17 Dec, Abrar's "D3 first"; the full run after the 19 Dec reset)

- **What changed from the plan above, and why:**
  - **Start from what is trained.** The LoRA continues from today's 3B (`c/final`) and the decoder starts from D2a's (`d2a/D2a/final_model.pth`; D2a's encoder is the frozen base encoder, which is what the 3B's vision tower is). Data: the 10,160 building-mask requests plus a replay of 10,000 of the 3B's own examples, so it keeps answering. About 79 optimizer steps of 256, roughly 20 GPU h, against 60 to 100+ from scratch.
  - **No new vocabulary.** The SEG token is `<|quad_start|>`, a grounding token Qwen2.5-VL already has, so the 151k-row embedding and output layer don't have to train.
  - **What D3 can show.** DisasterM3's building requests only name a damage class ("segment the destroyed buildings"; 10,160 of the 30,156 usable requests; 18,411 are roads, about 1,600 flooding, lava or "buildings near the flood"). Drawing them is mostly picking the class our damage map already draws, so the real question is the README's: does training the 3B to draw make its counting and answers better? Roads and the "near the flood" requests are left for later.
- **Design:** [`d3_head.py`](d3_head.py): forward hooks keep the vision tower's blocks 7, 15, 23 and 31 from the 3B's own forward pass, restored to image order per photo; D2a's decoder with a FiLM scale-and-shift per depth from the SEG token's last hidden state (zero-initialised) and a new 1-channel head. **Checked on a tiny random Qwen2.5-VL on the PC** ([`d3_tiny_test.py`](d3_tiny_test.py), CPU, a few seconds): the window-order restore is exact for two photos of different sizes; a mask comes out; gradients reach the head and FiLM, and after one step the language model through the SEG hidden state; none reach the frozen vision tower through the hooks.
- **Notebook:** [`build_d3_notebook.py`](build_d3_notebook.py) builds `d3_train_<account>/d3-train-talk-draw.ipynb` from B3's training notebook (untouched): the start points, the data, the loss (answer loss + 2 x BCE + 0.5 x Dice on drawing requests; LISA's weights), learning rate 1e-4, folders `d3-talk-draw/`, the head saved with every checkpoint and restored on resume. Smoke test on acc2 this week; the full run on acc1 after the reset.
- **Rule (the plan's, fixed before the run):** (1) the six tasks: mean of six at most 1 point below 43.74%; (2) counting with no options from the drawn mask (8-connected parts) beats the blind rule's 40.9% beyond chance (exact McNemar, p < 0.05) on the 2,002 fair questions; (3) referring segmentation gIoU and cIoU reported. Plus, reported: the 3B's own counting answers (with options and without), against today's 3B and its seed 7, which is the research question.
- **Expectation (17 Dec, before the smoke test):**
  - Six tasks: 42.5 to 45.5%, so rule 1 likely passes (the replay keeps the answers; one training run, so within the two seeds' 43.74 to 46.81 counts as no change).
  - Counting from the drawn mask: snapped 38 to 44%, mean error 3.5 to 4.5; beating the blind rule beyond chance about one chance in four (the hybrid map's own counts were level with it, 42.2%, p = 0.46).
  - gIoU on building requests: 0.35 to 0.45 (D2a's destroyed IoU is 0.36 on clean validation pairs).
  - The 3B's own counting answers: no change beyond the seed noise; a gain would be the interesting result.
  - Smoke test: the mask loss falls over 16 examples; peak memory under 15 GB per T4.

### Smoke tests (17 Dec, acc2)
- **Smoke 1** ([output](d3_train_abrar2222864642/smoke1_out/)): ran end to end (16 examples, 2 optimizer steps of 8); loss 6.04 then 5.84, but the gradient norm was `nan` on both steps. Read then as the decoder overflowing in fp16, so `D3Head.forward` now runs entirely in fp32 (autocast off); the tiny test still passes.
- **Smoke 2** ([output](d3_train_abrar2222864642/smoke2_out/)): the same, with the fp32 head. Loss 6.35 then 6.21 (mask BCE 0.92 and 1.15, Dice 0.89 and 1.00, answer loss 5.15 and 4.81), gradient norm `nan` on both steps again, learning rate still 0 at both. Peak memory 6.0 GB on GPU 0 (under 15 GB: passes). Projected full run 18.6 GPU h.
- **What the two smokes show:** the loss is finite, so the forward pass is sound; the `nan` is in the backward pass. The learning rate stayed at its warm-up start (0) because the trainer moves the schedule only when an optimizer step really ran, so fp16's loss scaler skipped both steps. That happens when scaled gradients overflow fp16 (largest value 65,504) at the scaler's starting scale of 65,536; it then halves the scale and tries again. B3's smoke test had the same on one of its two steps and trained normally. Two steps can't tell "the scale is settling" from "the gradient is always inf or nan".
- **Smoke 3:** 96 examples, 12 optimizer steps, half of them drawing, options or exact-count requests ([`build_d3_notebook.py`](build_d3_notebook.py)), output to `d3_train_abrar2222864642/smoke3_out/`.
  - **Rule:** if the gradient norm turns finite within the 12 steps and the learning rate leaves 0, the scaler settled: go to the full run. If it is `nan` on all 12 (a scale down to 16), it is a real fault: find the layer with the first inf before any full run.
  - **Expectation (before the run):** 3 to 6 skipped steps, then finite gradient norms of about 0.3 to 3 (B3's was 0.38), and the mask loss starting to fall on the last steps. Each skipped step in the full run costs one of its about 79 steps (about 15 minutes of two T4s), so 3 to 6 would waste 1 to 2 GPU h; if more, start the full run's scaler lower.
  - **Result (17 Dec, about 08:40; [output](d3_train_abrar2222864642/smoke3_out/)): passes; the full run can go.**
    - **Steps:** 12 of 12 ran. Steps 1 to 3 were skipped by the scaler, the 3 I expected at the low end. From step 4 on, the gradient norm is finite (8.5, 12.3, 7.4, 4.5, 6.7, 1.6, 7.1, 6.1, 2.5) and the learning rate left 0 at step 5.
    - **Gradient size:** the norms are larger than the 0.3 to 3 I expected (B3's was 0.38). Gradient clipping at 1.0 caps every update, so this is safe. It probably comes from the mask loss and the new SEG answer, which the 3B has never been trained to give.
    - **Loss:** total 6.15 at step 1, 0.98 at step 12; answer loss 4.99 down to 0.85. Mask BCE fell from 0.85 to 0.49 to 0.54 over steps 1 to 10, as expected. Dice stayed between 0.70 and 1.00, too few steps to judge. Steps 11 and 12 drew no masks.
    - **Cost:** peak memory 6.3 GB on GPU 0. 3.59 s per example, so the full run is projected at 20.1 GPU h: two sessions on acc1 after the 19 Dec reset. The 3 skipped steps cost about 0.75 GPU h at that rate (a step is about 15 minutes of the session). They happen once, because a resumed session restores the scaler from the checkpoint.

### Scoring, built 19 Dec (runs when training finishes; acc2, about 10 GPU h left this week)
- **Part 1, rule 1, the six tasks** ([`build_d3_score_six_notebook.py`](build_d3_score_six_notebook.py) → `d3_score_six/`):
  - It is B6's score notebook with D3's adapter: a copy of the benchmark notebook that gave today's 3B its 43.74%, with D3 (`d3-talk-draw/final`) and today's 3B answering the 10,675 questions side by side.
  - Passes if D3's mean of six is at least 42.74%. The paired McNemar against today's 3B is reported beside it.
- **Part 2, rules 2 and 3, the drawn masks** ([`build_d3_score_masks_notebook.py`](build_d3_score_masks_notebook.py) → `d3_score_masks/`).
  - **How it runs:** it is a copy of the training notebook with an evaluation switch. It builds the model exactly as in training (4-bit, step 2b's fp32 fix, the chat template, the image size, the hooks), loads D3's final adapter and head, and draws a mask for each item, split across the two T4s.
  - **Rule 2:** the 2,002 fair counting questions, picked exactly as step 4d picks them, with the same IDs. Each becomes a drawing request for the class it asks about, with training's most common wording per class:
    - intact: "Segment the buildings that are unaffected by the disaster.";
    - damaged: "Classify and separate the partially affected buildings.";
    - destroyed: "Classify and separate the completely destroyed buildings.".
    Every question maps to a class (intact 2,671, damaged 1,345, destroyed 966 of the task's 4,982). The count is the number of 8-connected parts of the mask, snapped to the nearest option, against the blind rule (exact McNemar, p < 0.05). Also reported: the count with parts of 50 px or more, exact share and mean error, and accuracy by class.
  - **Rule 3:** the held-out scenes' building-mask requests (the 1-in-20 rule), with their own wording: gIoU and cIoU, overall and by class.
  - **Checked on the PC:** both notebooks build, every code cell parses, and the merge-and-score cell runs on made-up rows.
- **Order:** both notebooks' smoke tests first, then the full runs, on acc2 after D3's session 2.
- **Not built yet (reported, not gating):** the 3B's own counting answers without options, with D3's adapter. That would be the cs7-style notebook pointed at `d3-talk-draw/final`; it needs hours from the next week.

## Feeds
The CVPR version's main contribution (if it passes), or its future work.

## Related work
- **LISA**, Reasoning Segmentation via Large Language Model (Lai et al., CVPR 2024).
- **GLaMM**, Pixel Grounding Large Multimodal Model (Rasheed et al., CVPR 2024).
- **PixelLM** (Ren et al., CVPR 2024).
- **GeoPixel**, pixel grounding for remote sensing (Shabbir et al., ICML 2025).
- **DisasterM3** (Wang et al., 2025): the data and the benchmark.

## Status
Planned 11 Dec 2026. Built 17 Dec (Abrar's "D3 first"). Smokes 1 and 2 ran with both steps skipped by fp16's loss scaler; smoke 3 (12 steps) showed the scale settles after 3 skipped steps, with finite gradients and the mask loss falling. The full run (about 20 GPU h, two sessions) goes on acc1 after the 19 Dec 06:00 reset, then the scoring notebook (to build: gIoU and cIoU, counting from the drawn mask against the blind rule, the six tasks).
