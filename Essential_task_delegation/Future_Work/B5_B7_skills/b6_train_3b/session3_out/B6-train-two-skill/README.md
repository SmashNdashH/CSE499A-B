# L2 step 2 (with step 2b's fix): the 3B, option (c)

`Qwen/Qwen2.5-VL-3B-Instruct` held in 4-bit, a new LoRA adapter (rank 64, alpha 16) on the language model, the 7B's recipe (lr 2e-4, cosine, global batch 256, one epoch), images at most 768 x 28 x 28 pixels, the 501 held-out after-photos left out. (c): L2 step 1's data plus L2 step 1c's options examples, label loss only.

- Steps: 121 of 217 (not complete: run the notebook again to continue)
- Examples: 55,488 (full run: 55,488, {'train': 53032, 'options': 806, 'why_explain': 1650}); by task {'Disaster Bearing Bodies Recognition': 7381, 'Building Damage Counting': 14332, 'Road Damage Counting': 7227, 'disaster caption': 7381, 'Disaster Type Recognition': 1543, 'disaster restoration advice': 7380, 'Disaster Scene Recognition': 6742, 'relational reasoning': 1852, 'Disaster Bearing Bodies Recognition (why)': 362, 'Building Damage Counting (why)': 313, 'Disaster Type Recognition (why)': 302, 'Disaster Scene Recognition (why)': 369, 'relational reasoning (why)': 304}
- The new 7B's answers used: 1,079
- Longest example: 1,852 tokens; peak GPU memory, process 0: 5.95 GB
- Losses: [1.722, 1.708, 1.733, 1.754, 1.624, 1.551, 1.49, 1.525, 1.365, 1.284, 1.286, 1.235, 1.115, 1.041, 1.165, 1.12, 1.047, 1.048, 1.017, 0.906, 0.887, 0.97, 0.927, 0.885, 0.936, 0.918, 0.905, 0.906, 0.792, 0.878, 0.833, 0.827, 0.712, 0.803, 0.762, 0.768, 0.676, 0.777, 0.776, 0.711, 0.682, 0.759, 0.738, 0.745, 0.763, 0.72, 0.719, 0.706, 0.725, 0.695, 0.686, 0.737, 0.714, 0.703, 0.693, 0.702, 0.694, 0.713, 0.687, 0.654, 0.71, 0.703, 0.639, 0.673, 0.679, 0.689, 0.653, 0.653, 0.689, 0.628, 0.657, 0.708, 0.693, 0.604, 0.655, 0.631, 0.642, 0.664, 0.633, 0.635, 0.64, 0.664, 0.651, 0.678, 0.673, 0.598, 0.604, 0.614, 0.66, 0.678, 0.563, 0.612, 0.61, 0.63, 0.677, 0.647, 0.636, 0.663, 0.59, 0.64, 0.563, 0.647, 0.639, 0.601, 0.604, 0.657, 0.653, 0.639, 0.616, 0.699, 0.66, 0.623, 0.61, 0.656, 0.554, 0.57, 0.583, 0.606, 0.692, 0.6, 0.577]
- Last step: 3.59 s per example on both GPUs; projected for all 55,488 examples: 55.3 h
- Versions: {'torch': '2.11.0+cu130', 'transformers': '5.20.2', 'peft': '0.22.0', 'accelerate': '1.15.0'}

Checkpoints: `AbrarAlam/disasterm3-qwen25vl3b-l2/b6-two-skill/checkpoints`. Finished adapter: `AbrarAlam/disasterm3-qwen25vl3b-l2/b6-two-skill/final`.