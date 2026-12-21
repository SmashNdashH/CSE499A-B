# L2 step 2 (with step 2b's fix): the 3B, option (c)

`Qwen/Qwen2.5-VL-3B-Instruct` held in 4-bit, a new LoRA adapter (rank 64, alpha 16) on the language model, the 7B's recipe (lr 2e-4, cosine, global batch 256, one epoch), images at most 768 x 28 x 28 pixels, the 501 held-out after-photos left out. (c): L2 step 1's data plus L2 step 1c's options examples, label loss only.

- Steps: 129 of 228 (not complete: run the notebook again to continue)
- Examples: 58,116 (full run: 58,116, {'train': 53032, 'options': 806, 'exact_count': 4278}); by task {'Disaster Bearing Bodies Recognition': 7381, 'Building Damage Counting': 14332, 'Road Damage Counting': 7227, 'disaster caption': 7381, 'Disaster Type Recognition': 1543, 'disaster restoration advice': 7380, 'Disaster Scene Recognition': 6742, 'relational reasoning': 1852, 'Building Damage Counting (no options)': 4278}
- The new 7B's answers used: 1,079
- Longest example: 1,852 tokens; peak GPU memory, process 0: 5.95 GB
- Losses: [1.743, 1.758, 1.695, 1.663, 1.554, 1.511, 1.44, 1.393, 1.322, 1.24, 1.263, 1.231, 1.103, 1.128, 1.078, 1.065, 0.952, 0.961, 0.987, 0.913, 0.919, 0.949, 0.839, 0.823, 0.88, 0.776, 0.833, 0.806, 0.754, 0.747, 0.77, 0.77, 0.788, 0.808, 0.717, 0.742, 0.674, 0.757, 0.749, 0.803, 0.724, 0.7, 0.772, 0.793, 0.708, 0.695, 0.779, 0.689, 0.699, 0.732, 0.671, 0.713, 0.666, 0.696, 0.674, 0.725, 0.732, 0.66, 0.671, 0.665, 0.629, 0.716, 0.69, 0.67, 0.683, 0.707, 0.685, 0.634, 0.689, 0.647, 0.677, 0.636, 0.631, 0.626, 0.628, 0.607, 0.662, 0.646, 0.631, 0.638, 0.637, 0.615, 0.695, 0.629, 0.665, 0.591, 0.617, 0.691, 0.652, 0.648, 0.669, 0.667, 0.618, 0.624, 0.654, 0.662, 0.663, 0.598, 0.623, 0.561, 0.684, 0.656, 0.63, 0.665, 0.64, 0.61, 0.605, 0.649, 0.64, 0.613, 0.622, 0.588, 0.639, 0.595, 0.629, 0.584, 0.608, 0.575, 0.619, 0.623, 0.602, 0.641, 0.645, 0.631, 0.59, 0.596, 0.637, 0.603, 0.6]
- Last step: 3.25 s per example on both GPUs; projected for all 58,116 examples: 52.5 h
- Versions: {'torch': '2.11.0+cu130', 'transformers': '5.20.2', 'peft': '0.22.0', 'accelerate': '1.15.0'}

Checkpoints: `AbrarAlam/disasterm3-qwen25vl3b-l2/b3b-balanced-count/checkpoints`. Finished adapter: `AbrarAlam/disasterm3-qwen25vl3b-l2/b3b-balanced-count/final`.