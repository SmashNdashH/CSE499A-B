# Table 4's missing cells, filled from our own files and one CPU measurement (9 Dec)

**What.** The paper's Table 4 (`others/CVPR_paper/figures/generate_tables.py`, `build_tab4_efficiency`) had "n/a" in eight cells: the four U-Nets' peak memory, find-then-grade's disk size, our 7B's fp16 disk size and per-question time, and the 4-bit 7B's disk size.

**Why.** Abrar asked for every "n/a" to carry a real number from our own runs.

**How, cell by cell.**

| Cell | Value | Where it comes from |
|---|---|---|
| After-only U-Net, ONNX FP32, peak memory | 944 MiB (0.99 GB) | Measured today: `peak_memory.csv`, by `measure_peak_memory.mjs` |
| After-only U-Net, ONNX INT8, peak memory | 812 MiB (0.85 GB) | Same |
| Before-and-after U-Net, ONNX FP32, peak memory | 1,005 MiB (1.05 GB) | Same |
| Before-and-after U-Net, ONNX INT8, peak memory | 820 MiB (0.86 GB) | Same |
| Find-then-grade, disk | 3.50 GB: SAM 3's `sam3.pt` 3,450,062,241 bytes (Hugging Face cache, `facebook/sam3`, snapshot `3c879f39`) plus the seed-42 ResNet-18 grader the laptop timing used, `R16c-results/step5/grader_seed42.pth`, 46,373,907 bytes | File sizes on this PC (the grader path is in `l3-step8-c4-cpu-timing.ipynb`) |
| Our 7B, fp16, disk | 16.58 GB: one safetensors file of 16,584,414,880 bytes | The Hub's file list for `AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-mergedFP` at commit `def8f6c8`, read with `huggingface_hub.HfApi().model_info(..., files_metadata=True)`; nothing was downloaded |
| Our 7B, NF4, disk | 16.58 GB, the same file | `l3-step7-7b-4bit-benchmark.ipynb` loads that repo with `load_in_4bit=True`, `bnb_4bit_quant_type="nf4"`: it is quantized as it loads, so there is no separate 4-bit file |
| Our 7B, fp16, time per question | 4.57 s | `L0-step2-results/new-partA/L0S2/config.json` (BBR and BDC, 5,589 questions, `run_hours` 7.7) and `new-partB` (DRE, DSR, DTR, ORR, 5,086 questions, 5.86 h): 13.56 h for 10,675 questions on two T4s in batches of 8. It is the whole run's wall clock per question, not a one-question timing like the other rows. |

**The memory measurement.** `node measure_peak_memory.mjs` runs each model in a fresh Node process with ONNX Runtime Node 1.20.1 (from the website's `node_modules`), 4 intra-op threads, on one 1024 x 1024 input filled with 0.5 (memory does not depend on the pixel values), twice, and reads the process's maximum resident set (`process.resourceUsage().maxRSS`, the peak working set on Windows). The PC is the laptop of the paper's laptop rows (Intel Core i9-13900H, 16 GB). A fresh Node process uses about 50 MiB before the model loads; the values include it.

**Expectation before running.** The 8-bit models should need less memory than the 32-bit ones, but not four times less, because activations for a 1024 x 1024 input dominate; under about 1.5 GB each.

**Result against the expectation.** As expected: 812 to 1,005 MiB, and 8 bits saves 132 to 185 MiB, not three quarters.

**Alternatives considered.** Python's onnxruntime (the runtime of the latency rows, on Kaggle's Xeon) is not installed in this PC's project environment; installing it was avoided. The Node runtime is the one the website's model check uses. The memory numbers are therefore from a different machine and runtime than the latency numbers in the same rows, which the table caption says.
