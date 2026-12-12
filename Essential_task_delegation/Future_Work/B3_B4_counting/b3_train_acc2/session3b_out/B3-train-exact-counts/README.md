# L2 step 2 (with step 2b's fix): the 3B, option (c)

`Qwen/Qwen2.5-VL-3B-Instruct` held in 4-bit, a new LoRA adapter (rank 64, alpha 16) on the language model, the 7B's recipe (lr 2e-4, cosine, global batch 256, one epoch), images at most 768 x 28 x 28 pixels, the 501 held-out after-photos left out. (c): L2 step 1's data plus L2 step 1c's options examples, label loss only.

- Steps: 136 of 239 (not complete: run the notebook again to continue)
- Examples: 60,941 (full run: 60,941, {'train': 53032, 'options': 806, 'exact_count': 7103}); by task {'Disaster Bearing Bodies Recognition': 7381, 'Building Damage Counting': 14332, 'Road Damage Counting': 7227, 'disaster caption': 7381, 'Disaster Type Recognition': 1543, 'disaster restoration advice': 7380, 'Disaster Scene Recognition': 6742, 'relational reasoning': 1852, 'Building Damage Counting (no options)': 7103}
- The new 7B's answers used: 1,079
- Longest example: 1,852 tokens; peak GPU memory, process 0: 5.93 GB
- Losses: [1.667, 1.648, 1.685, 1.599, 1.577, 1.461, 1.405, 1.393, 1.393, 1.32, 1.185, 1.176, 1.133, 1.095, 1.077, 1.05, 1.035, 1.037, 0.963, 0.938, 0.881, 0.918, 0.844, 0.916, 0.882, 0.829, 0.811, 0.832, 0.8, 0.814, 0.805, 0.77, 0.806, 0.769, 0.744, 0.766, 0.79, 0.735, 0.691, 0.724, 0.721, 0.758, 0.729, 0.658, 0.713, 0.648, 0.66, 0.68, 0.683, 0.722, 0.679, 0.643, 0.682, 0.621, 0.639, 0.68, 0.699, 0.672, 0.652, 0.697, 0.624, 0.641, 0.674, 0.739, 0.707, 0.697, 0.688, 0.603, 0.659, 0.611, 0.621, 0.684, 0.676, 0.676, 0.696, 0.661, 0.705, 0.641, 0.615, 0.609, 0.651, 0.673, 0.601, 0.724, 0.584, 0.679, 0.604, 0.635, 0.614, 0.644, 0.644, 0.597, 0.673, 0.613, 0.653, 0.635, 0.617, 0.629, 0.663, 0.63, 0.618, 0.655, 0.677, 0.65, 0.58, 0.593, 0.693, 0.615, 0.644, 0.589, 0.661, 0.62, 0.576, 0.657, 0.593, 0.631, 0.629, 0.65, 0.649, 0.572, 0.658, 0.569, 0.621, 0.616, 0.614, 0.592, 0.599, 0.588, 0.668, 0.647, 0.609, 0.641, 0.613, 0.606, 0.621, 0.649]
- Last step: 3.49 s per example on both GPUs; projected for all 60,941 examples: 59.0 h
- Versions: {'torch': '2.11.0+cu130', 'transformers': '5.20.2', 'peft': '0.22.0', 'accelerate': '1.15.0'}

Checkpoints: `AbrarAlam/disasterm3-qwen25vl3b-l2/b3-exact-count/checkpoints`. Finished adapter: `AbrarAlam/disasterm3-qwen25vl3b-l2/b3-exact-count/final`.