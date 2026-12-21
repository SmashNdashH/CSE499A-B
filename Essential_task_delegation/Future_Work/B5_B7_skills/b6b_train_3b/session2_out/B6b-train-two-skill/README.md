# L2 step 2 (with step 2b's fix): the 3B, option (c)

`Qwen/Qwen2.5-VL-3B-Instruct` held in 4-bit, a new LoRA adapter (rank 64, alpha 16) on the language model, the 7B's recipe (lr 2e-4, cosine, global batch 256, one epoch), images at most 768 x 28 x 28 pixels, the 501 held-out after-photos left out. (c): L2 step 1's data plus L2 step 1c's options examples, label loss only.

- Steps: 87 of 217 (not complete: run the notebook again to continue)
- Examples: 55,359 (full run: 55,359, {'train': 53032, 'options': 806, 'why_explain': 1521}); by task {'Disaster Bearing Bodies Recognition': 7381, 'Building Damage Counting': 14332, 'Road Damage Counting': 7227, 'disaster caption': 7381, 'Disaster Type Recognition': 1543, 'disaster restoration advice': 7380, 'Disaster Scene Recognition': 6742, 'relational reasoning': 1852, 'Disaster Bearing Bodies Recognition (why)': 356, 'Building Damage Counting (why)': 275, 'Disaster Type Recognition (why)': 239, 'Disaster Scene Recognition (why)': 344, 'relational reasoning (why)': 307}
- The new 7B's answers used: 1,079
- Longest example: 1,852 tokens; peak GPU memory, process 0: 5.94 GB
- Losses: [1.817, 1.819, 1.764, 1.694, 1.641, 1.568, 1.477, 1.454, 1.393, 1.328, 1.239, 1.2, 1.154, 1.11, 1.006, 1.011, 1.042, 1.058, 0.961, 0.882, 0.825, 0.902, 0.918, 0.836, 0.933, 0.854, 0.86, 0.857, 0.81, 0.863, 0.803, 0.833, 0.828, 0.778, 0.72, 0.714, 0.798, 0.74, 0.726, 0.693, 0.79, 0.74, 0.712, 0.729, 0.728, 0.659, 0.688, 0.673, 0.71, 0.641, 0.704, 0.679, 0.719, 0.739, 0.714, 0.664, 0.681, 0.667, 0.696, 0.687, 0.713, 0.703, 0.663, 0.63, 0.647, 0.764, 0.679, 0.658, 0.673, 0.67, 0.709, 0.617, 0.659, 0.653, 0.684, 0.607, 0.66, 0.664, 0.677, 0.639, 0.606, 0.683, 0.655, 0.691, 0.646, 0.677, 0.656]
- Last step: 3.51 s per example on both GPUs; projected for all 55,359 examples: 53.9 h
- Versions: {'torch': '2.11.0+cu130', 'transformers': '5.20.2', 'peft': '0.22.0', 'accelerate': '1.15.0'}

Checkpoints: `AbrarAlam/disasterm3-qwen25vl3b-l2/b6b-two-skill/checkpoints`. Finished adapter: `AbrarAlam/disasterm3-qwen25vl3b-l2/b6b-two-skill/final`.