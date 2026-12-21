# L2 step 2 (with step 2b's fix): the 3B, option (c)

`Qwen/Qwen2.5-VL-3B-Instruct` held in 4-bit, a new LoRA adapter (rank 64, alpha 16) on the language model, the 7B's recipe (lr 2e-4, cosine, global batch 256, one epoch), images at most 768 x 28 x 28 pixels, the 501 held-out after-photos left out. (c): L2 step 1's data plus L2 step 1c's options examples, label loss only.

- Steps: 79 of 79 (complete)
- Examples: 20,160 (full run: 20,160, {'train': 9856, 'options': 144, 'seg': 10160}); by task {'disaster restoration advice': 1413, 'Disaster Bearing Bodies Recognition': 1327, 'Disaster Scene Recognition': 1304, 'Building Damage Counting': 2631, 'Disaster Type Recognition': 305, 'Road Damage Counting': 1321, 'disaster caption': 1368, 'relational reasoning': 331, 'Referring Expression Segmentation': 10160}
- The new 7B's answers used: 1,079
- Longest example: 1,832 tokens; peak GPU memory, process 0: 6.3 GB
- Losses: [5.919, 6.481, 5.573, 4.427, 3.351, 2.937, 2.088, 1.329, 0.813, 0.735, 0.72, 0.778, 0.73, 0.745, 0.718, 0.659, 0.675, 0.715, 0.676, 0.653, 0.67, 0.704, 0.679, 0.653, 0.693, 0.666, 0.69, 0.67, 0.665, 0.674, 0.647, 0.665, 0.648, 0.611, 0.66, 0.663, 0.649, 0.647, 0.636, 0.644, 0.634, 0.663, 0.659, 0.634, 0.648, 0.644, 0.662, 0.633, 0.682, 0.62, 0.644, 0.641, 0.663, 0.662, 0.633, 0.657, 0.651, 0.658, 0.618, 0.609, 0.615, 0.613, 0.661, 0.611, 0.615, 0.65, 0.631, 0.63, 0.628, 0.653, 0.645, 0.623, 0.625, 0.645, 0.642, 0.578, 0.617, 0.647, 0.633]
- Last step: 2.45 s per example on both GPUs; projected for all 20,160 examples: 13.7 h
- Versions: {'torch': '2.11.0+cu130', 'transformers': '5.20.2', 'peft': '0.22.0', 'accelerate': '1.15.0'}

Checkpoints: `AbrarAlam/disasterm3-qwen25vl3b-l2/d3-talk-draw/checkpoints`. Finished adapter: `AbrarAlam/disasterm3-qwen25vl3b-l2/d3-talk-draw/final`.