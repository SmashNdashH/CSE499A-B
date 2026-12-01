# L2 step 2, (c) with seed 7: the 3B, option (c), trained again

`Qwen/Qwen2.5-VL-3B-Instruct` held in 4-bit, a new LoRA adapter (rank 64, alpha 16) on the language model, the 7B's recipe (lr 2e-4, cosine, global batch 256, one epoch), images at most 768 x 28 x 28 pixels, the 501 held-out after-photos left out. (c): L2 step 1's data plus L2 step 1c's options examples, label loss only.

- Steps: 124 of 211 (not complete: run the notebook again to continue)
- Examples: 53,838 (full run: 53,838, {'train': 53032, 'options': 806}); by task {'Disaster Bearing Bodies Recognition': 7381, 'Building Damage Counting': 14332, 'Road Damage Counting': 7227, 'disaster caption': 7381, 'Disaster Type Recognition': 1543, 'disaster restoration advice': 7380, 'Disaster Scene Recognition': 6742, 'relational reasoning': 1852}
- The new 7B's answers used: 1,079
- Longest example: 1,852 tokens; peak GPU memory, process 0: 5.95 GB
- Losses: [1.714, 1.754, 1.71, 1.66, 1.626, 1.526, 1.436, 1.461, 1.372, 1.298, 1.272, 1.206, 1.115, 1.07, 1.062, 1.058, 1.04, 0.998, 0.918, 0.949, 0.849, 0.909, 0.938, 0.859, 0.818, 0.822, 0.859, 0.82, 0.694, 0.843, 0.805, 0.794, 0.743, 0.783, 0.763, 0.743, 0.737, 0.777, 0.689, 0.737, 0.69, 0.692, 0.74, 0.703, 0.753, 0.715, 0.694, 0.646, 0.66, 0.683, 0.672, 0.676, 0.678, 0.662, 0.665, 0.652, 0.624, 0.668, 0.654, 0.675, 0.686, 0.617, 0.606, 0.692, 0.67, 0.665, 0.648, 0.637, 0.63, 0.589, 0.636, 0.646, 0.644, 0.658, 0.622, 0.695, 0.66, 0.631, 0.63, 0.645, 0.585, 0.652, 0.624, 0.655, 0.61, 0.665, 0.667, 0.646, 0.597, 0.611, 0.599, 0.576, 0.629, 0.645, 0.575, 0.613, 0.61, 0.646, 0.676, 0.582, 0.587, 0.626, 0.635, 0.624, 0.609, 0.608, 0.672, 0.579, 0.573, 0.563, 0.651, 0.603, 0.62, 0.594, 0.604, 0.571, 0.6, 0.592, 0.615, 0.675, 0.646, 0.642, 0.607, 0.607]
- Last step: 3.65 s per example on both GPUs; projected for all 53,838 examples: 54.6 h
- Versions: {'torch': '2.11.0+cu130', 'transformers': '5.20.2', 'peft': '0.22.0', 'accelerate': '1.15.0'}

Checkpoints: `AbrarAlam/disasterm3-qwen25vl3b-l2/c-s7/checkpoints`. Finished adapter: `AbrarAlam/disasterm3-qwen25vl3b-l2/c-s7/final`.