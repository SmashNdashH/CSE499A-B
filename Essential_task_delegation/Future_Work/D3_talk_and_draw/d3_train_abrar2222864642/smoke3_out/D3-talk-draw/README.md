# L2 step 2 (with step 2b's fix): the 3B, option (c) (SMOKE TEST)

`Qwen/Qwen2.5-VL-3B-Instruct` held in 4-bit, a new LoRA adapter (rank 64, alpha 16) on the language model, the 7B's recipe (lr 2e-4, cosine, global batch 8, one epoch), images at most 768 x 28 x 28 pixels, the 501 held-out after-photos left out. (c): L2 step 1's data plus L2 step 1c's options examples, label loss only.

- Steps: 12 of 12 (complete)
- Examples: 96 (full run: 20,160, {'train': 9856, 'options': 144, 'seg': 10160}); by task {'disaster restoration advice': 1413, 'Disaster Bearing Bodies Recognition': 1327, 'Disaster Scene Recognition': 1304, 'Building Damage Counting': 2631, 'Disaster Type Recognition': 305, 'Road Damage Counting': 1321, 'disaster caption': 1368, 'relational reasoning': 331, 'Referring Expression Segmentation': 10160}
- The new 7B's answers used: 1,079
- Longest example: 1,832 tokens; peak GPU memory, process 0: 6.3 GB
- Losses: [6.148, 6.229, 9.16, 6.161, 8.888, 3.761, 3.29, 3.72, 1.203, 3.081, 1.72, 0.982]
- Last step: 3.59 s per example on both GPUs; projected for all 20,160 examples: 20.1 h
- Versions: {'torch': '2.11.0+cu130', 'transformers': '5.20.2', 'peft': '0.22.0', 'accelerate': '1.15.0'}

How to read the smoke test:
- Loss: about 0.4-1.2 is the 7B's first training level on answer tokens. Above 3, the labels are misaligned.
- Peak memory under about 14 GB leaves room on a T4 (15 GB).
- Over 10.5 projected hours, the full run takes two or more sessions (it continues from Hugging Face).

Checkpoints: `AbrarAlam/disasterm3-qwen25vl3b-l2/d3-talk-draw/checkpoints`. Finished adapter: `AbrarAlam/disasterm3-qwen25vl3b-l2/d3-talk-draw/final`.