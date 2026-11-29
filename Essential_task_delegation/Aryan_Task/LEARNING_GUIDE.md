# Project Learning Guide: Terms, Models, RAG, and System Flow

This guide explains the main ideas used in this repository in plain language and connects them to the project files. It is for learning, not a replacement for experiment reports: when exact results matter, follow the linked source reports and their stated dataset split.

**Project:** Resource-Efficient Neural Architectures for Post-Disaster Damage Assessment and Rescue Guidance (NSU CSE499A/B, Group 5).

**Start here:** [README.md](README.md) is the project overview; [Essential_task_delegation/Project_Guide.md](Essential_task_delegation/Project_Guide.md) is the detailed beginner guide and tracks the latest integrated status. This file focuses on concepts and vocabulary.

## 1. The problem and the system

Responders need a fast estimate of building damage after disasters, sometimes without internet. The project uses satellite imagery to create a damage map, turns that map into a table of building instances, calculates counts and priority areas with deterministic code, searches response guidelines locally, and uses a vision-language model (VLM) to draft reports.

```text
Before/after satellite images
        │
        ├── segmentation model ──► pixel-level damage map
        │                              │
        │                              ├── connected components ──► building table ──► exact SQL counts
        │                              └── spatial analysis ──► damage-density heatmap
        │
        └── offline guideline index ──► retrieved passages + citations
                                               │
                  map facts + counts + passages ──► local VLM ──► responder reports
```

The map and counts are estimates based on image models. They are decision support for human responders, not proof of structural safety, survivor presence, or a substitute for field assessment.

## 2. Data and damage labels

| Term | Meaning in this project |
|---|---|
| **Image pair** | Two views of the same place: before the disaster and after it. Some tasks use only the after-image; change detection needs both. |
| **Pre / post image** | Common code terms for before / after images. |
| **Mask / label mask** | An image-sized grid whose pixel values encode the target class. It is the answer key during supervised training and evaluation. |
| **Ground truth** | Human/dataset-provided reference labels used to train or score a model. It is not available to the model during normal inference. |
| **Four-class map** | `0 = background`, `1 = intact`, `2 = damaged`, `3 = destroyed`. The project aligns these labels with the xBD joint damage scale, with some project-specific aggregation. |
| **Pixel-level segmentation** | Assigning a class to every pixel. It differs from object detection, which predicts boxes, and instance segmentation, which also separates individual objects. |
| **Instance / building** | A single connected region treated as one building candidate. Connected-component extraction is a practical approximation: touching buildings may merge and fragmented roofs may split. |
| **xBD / xView2** | Before-and-after disaster imagery and damage labels used as an important source within the wider project dataset. |
| **DisasterM3** | Dataset used for visual-language tasks and damage data. Its Instruct portion supplies training examples; Bench is a multiple-choice evaluation set. |
| **Train / validation / test** | Train updates model weights; validation guides comparisons and choices; test is held back for final confirmation. Reuse or overlap between splits can inflate scores. |
| **Data leakage** | Information from training appearing in validation/test, for example duplicate or shared images. The project audits this and reports a clean 605-pair validation subset and a separate 2,007-pair test set. |
| **Class imbalance** | Classes have very different frequencies. Destroyed pixels are especially rare (about 0.33% in the segmentation data), so a model can ignore them and still score high on raw pixel accuracy. |

The code and reports do not all use one identical dataset or split. Always read the experiment report before comparing two scores.

## 3. Neural-network and computer-vision terms

### Segmentation architectures

**U-Net** is an encoder-decoder network for dense maps. The encoder reduces image resolution while extracting increasingly abstract features; the decoder upsamples to the original resolution. **Skip connections** pass fine-detail features from encoder stages to decoder stages, helping preserve building edges.

**ResNet-50 / ResNet-18** are convolutional neural-network backbones. ResNet uses residual/skip blocks to make deeper networks trainable. In this project ResNet-50 is used as a U-Net encoder, while ResNet-18 is used in a building grader.

**Siamese network** means two branches with shared weights process related inputs. The grader compares crops from before and after imagery to judge a building's damage state.

### The two main map approaches

1. **Before-and-after U-Net:** stacks the two RGB images into six channels and predicts a four-class map. It can learn visual changes directly. In project reports this approach is also called the R11 family.
2. **Find-then-grade:** SAM 3 proposes building outlines from the pre-disaster image; a trained Siamese ResNet-18 grader compares paired crops and assigns a damage class. This can help with unusual oblique imagery where an image-wide U-Net may struggle.

**C4 / combined mix** selects between these methods by imagery source: before-and-after U-Net for xBD imagery and find-then-grade for other imagery. The README reports this as the strongest combined map on the held-out test set; details and protocol are in [E7 step 2c](Essential_task_delegation/Champion_Task/E7-results/step2c/README.md).

**SAM 3** is a pretrained segmentation model used to propose object masks from a text concept such as “building.” It is a proposal/finding stage here, not the damage classifier and not a model trained by the team.

### Training and prediction

| Term | Plain meaning |
|---|---|
| **Parameter / weight** | A learned numeric setting inside a neural network. Training adjusts weights; inference uses them without updating them. |
| **Pretraining** | Learning generic features on a large dataset before adapting a model to a narrower task. The U-Net encoder starts from ImageNet-pretrained weights. |
| **Fine-tuning** | Continuing training of an existing model on project examples. |
| **Epoch** | One pass through the training examples. |
| **Batch** | Examples processed together before a weight update. Gradient accumulation emulates a larger batch over several smaller computations. |
| **Loss** | A training objective measuring how wrong predictions are relative to labels. |
| **Gradient / backpropagation** | The gradient estimates how each weight affects loss; backpropagation computes it so an optimizer can update weights. |
| **Optimizer (AdamW)** | Rule for updating weights using gradients, a learning rate, and regularization. |
| **Learning rate** | Size of each weight update. A schedule changes it over training; cosine decay lowers it smoothly. |
| **Augmentation** | Label-preserving changes to training examples, such as flips, rotations, crops, or brightness shifts, to improve generalization. |
| **Weighted sampler** | Selects rare-class examples more often during training. |
| **Copy-paste** | Adds labeled rare objects from training images into other training crops. It must not use validation/test pixels. |
| **Focal Tversky loss** | Overlap-based loss configured to penalize missed rare-class pixels heavily; used to address class imbalance. |
| **Lovász-Softmax** | A loss designed to better align pixel classification training with IoU. |
| **Inference** | Running a frozen model on new data to get predictions. |
| **Checkpoint** | Saved model weights (sometimes with optimizer state) that can be loaded or resumed. |
| **Seed** | Fixed random-number starting point used to make an experiment more reproducible. Different seeds can still yield different scores. |
| **TTA (test-time augmentation)** | Predicts transformed copies of an input (for example rotations/flips), maps predictions back, and averages them. It can improve robustness at extra inference cost. |

### Evaluation metrics

For one class, **IoU (Intersection over Union)** is:

```text
IoU = true-positive pixels / (true-positive + false-positive + false-negative pixels)
```

IoU ranges from 0 (no overlap) to 1 (perfect overlap). **Destroyed IoU** is crucial because destroyed pixels are rare. **mIoU** is the mean IoU across the evaluated classes. **Building IoU** merges intact, damaged, and destroyed into “building” to assess footprint finding separately from damage grading.

**Precision** asks “of the pixels predicted as this class, what share is correct?” **Recall** asks “of the true pixels in this class, what share was found?” **Confusion matrix** counts true-vs-predicted classes. **Accuracy** is the share of correct labels/answers; for imbalanced segmentation, pixel accuracy alone is misleading.

**Bootstrap interval** estimates uncertainty by repeatedly resampling examples. **McNemar test** compares two models on the same questions and focuses on cases where their correctness differs. A **p-value** is evidence against a no-difference assumption; it is not the probability that a model is correct.

## 4. Language and vision-language models

**LLM (large language model)** reads and generates text. **VLM (vision-language model)** accepts images as well as text. The project uses Qwen2.5-VL models for visual question answering and report writing; model variants include a fine-tuned 7B and a distilled 3B.

**Foundation/base model** is the pretrained starting model. **Fine-tuned model** has been adapted using task examples. **7B / 3B** refer approximately to billions of model parameters, not accuracy or image size.

**Token** is a text or image unit processed by a transformer. It may be a word, word fragment, or visual patch. Context length limits the total prompt plus answer the model can handle.

**Transformer** is a neural-network architecture built around attention, which lets tokens use information from other tokens. **Attention** computes which other tokens are relevant. **Vision encoder** converts image patches into visual features; the language model reasons over those features and text.

### Efficient fine-tuning terms

**LoRA (Low-Rank Adaptation)** freezes most base weights and trains small adapter matrices inserted into selected layers. **QLoRA** trains LoRA adapters while storing the frozen base weights in a 4-bit representation to save GPU memory. In this repository, the Qwen2.5-VL-7B reproduction uses QLoRA due to limited GPU hardware; details and departures from the paper are logged in [DISASTERM3_DEVIATIONS.md](support/Abrar/Implementation_DisasterM3/DISASTERM3_DEVIATIONS.md).

**Quantization** stores weights with fewer bits. It reduces memory and can improve speed, with possible numerical/quality trade-offs. **NF4** is a 4-bit format used for QLoRA base weights. **INT8** is used for the compact segmentation model. **FP16 / BF16 / FP32** are 16-/16-/32-bit floating point formats; lower precision uses less memory but can affect numerical stability.

**Distillation** trains a smaller “student” to imitate a larger “teacher.” Here a 3B VLM is trained from answers produced/checked from the 7B. Distillation is not simply compressing a file: it is a separate training process.

**SFT (supervised fine-tuning)** trains a model to produce target answers for input examples. **Assistant-only loss** means the loss is calculated on target answer tokens rather than the prompt. **LoRA rank** controls adapter capacity; **alpha** scales its contribution; **dropout** randomly suppresses adapter activations during training to reduce overfitting.

## 5. RAG: retrieval-augmented generation

**RAG** combines document search with language generation. Instead of asking a model to rely only on its stored training knowledge, the system retrieves relevant reference passages and gives them to the model as context. Retrieval can improve grounding and provide traceable citations, but it does not guarantee the generated answer is correct.

### This project's offline guideline RAG

The offline index covers 405 sections/chunks from response and damage references including EMS-98, xBD, IWG-SEM, INSARAG, and Sphere. The main implementation is [guideline_index.py](Essential_task_delegation/Offline_RAG_KR2/guideline_index.py); the local search tool is [pdf_search_tool.py](Essential_task_delegation/Offline_RAG_KR2/disasteller_offline/pdf_search_tool.py). The project guide describes an evaluated retrieval result of 27/30 test queries at top 3.

```text
Reference PDFs / text
  → split at headings and paragraphs into chunks
  → attach source metadata and citation ID to every chunk
  → embed chunks and build keyword index
Question
  → embedding similarity search + BM25 keyword search
  → reciprocal-rank fusion combines ranked lists
  → return top passages with citation IDs
  → local VLM writes a report section using supplied facts/passages
```

| RAG term | Explanation |
|---|---|
| **Corpus** | The set of documents available for search. |
| **Chunk** | A small text passage indexed independently. Chunk size trades context against search precision. |
| **Embedding** | A vector (list of numbers) representing text meaning. Similar meanings tend to have nearby vectors. |
| **Embedding model** | Converts a query or passage into a vector. This index uses `all-MiniLM-L6-v2`. |
| **Vector search** | Finds passages whose embeddings are most similar to the query embedding. |
| **BM25** | A lexical ranking method that scores documents using shared query terms and their frequency. It can find exact technical vocabulary that semantic search misses. |
| **Hybrid search** | Combines semantic vector search and lexical search. |
| **Reciprocal Rank Fusion (RRF)** | Combines multiple ranked result lists using their rank positions, avoiding the need to compare unlike raw score scales. |
| **Top-k** | Return the first *k* ranked passages; the tool returns three. |
| **Citation ID** | Stable label attached to a source passage (e.g. `[EMS98-masonry-grade-5]`) so a report can identify its reference. It is useful only if the ID maps back to the source and the passage supports the claim. |
| **Grounding** | Limiting an answer to supplied evidence and known facts. Retrieval helps, but the model may still misread or overstate evidence. |
| **Hallucination** | A plausible-sounding but unsupported or invented statement. The report flow also checks some numbers and citations in code. |
| **Offline inference** | Retrieval and generation run from local files and models without external network calls. Offline capability requires model weights, tokenizer/runtime, index, and dependencies to be present locally. |

The repository's current report system uses a **fixed flow**: code calls image, map, count, and guideline tools in a known order; the local model writes report sections. This is more constrained than a fully **agentic** system where an AI agent chooses tools and their order. The earlier agentic vision-RAG experiment that grades cropped buildings is documented separately in [Plan 2](Essential_task_delegation/Tamanna_task_2/Plan_2/README.md); that experiment found neither tested 7B graded better than the trained grader on its 300-building sample.

## 6. Structured counting, maps, and reporting

**Connected-component labeling** groups adjacent pixels of the same predicted class into candidate objects. **Bounding box** is the smallest rectangle around a region. **Centroid** is its geometric center. **Pixel area** is the number of mask pixels assigned to the object. These become fields in the building table.

The building table changes a picture into structured records that can be queried. **SQL** is a language for selecting and aggregating rows from a database. A fixed query such as `COUNT(*) WHERE damage_class = 'destroyed'` gives a reproducible count of table rows. This makes the query exact relative to the table; it does **not** make the underlying map or detected buildings ground truth.

The H2 counting work tests SQL generation against a per-building SQLite table. Its report is [H2 README](Essential_task_delegation/Champion_Task/H2-results/H2/README.md). An **oracle count** means a hand-written correct query over the existing table, not a perfect count of real-world buildings.

**Heatmap / density map** summarizes where predicted damage is spatially concentrated. A **hot spot** is a selected high-density area for prioritizing inspection. A **safe staging zone** is a candidate open area farther from predicted damage, not a certified safe location. Heatmaps do not detect survivors.

**DisasTeller** is the report-writing workflow adapted in the project. Reports use retrieved guideline passages and map-related facts. The local model is served through **vLLM**, an inference engine, with a local API endpoint. A fixed workflow and network logging support offline operation and auditing.

## 7. Deployment and resource terms

| Term | Explanation |
|---|---|
| **GPU / VRAM** | A graphics processor accelerates neural-network work; VRAM is its dedicated memory. |
| **OOM** | “Out of memory”: a model or computation exceeded available RAM/VRAM. |
| **ONNX** | Portable format for representing trained models. |
| **ONNX Runtime Web** | Runtime that executes ONNX models in browsers. The project's small segmentation model runs locally through WebAssembly (WASM). |
| **WASM (WebAssembly)** | A compact low-level runtime format supported by modern browsers, used to run model inference on-device. |
| **Edge model** | Model intended to run near the user (e.g. laptop/browser) with lower memory, compute, and network needs. |
| **Static quantization** | Quantization using calibration-derived activation ranges fixed ahead of inference. It differs from dynamic quantization, which computes some ranges at runtime. |
| **Latency / throughput** | Latency is time per request; throughput is requests processed per unit time. Faster inference can trade off with memory use or prediction quality. |
| **Hugging Face Hub** | A repository service used to store and retrieve model weights and datasets. A private model may require authentication to download. |
| **Kaggle** | Hosted notebook environment used for some training and evaluation runs. Results should be tied to the saved notebook/run artifact. |

The website's `Try it` page runs the compact segmentation model on the visitor's device. Model file, input channels, normalization, and worker code are described in [T3_Website/README.md](Essential_task_delegation/T3_Website/README.md).

## 8. Research and experiment vocabulary

| Term | Meaning |
|---|---|
| **Baseline** | Reference system used to compare a proposed method. |
| **Ablation** | Experiment that removes or changes one component to estimate its contribution. |
| **Benchmark** | Fixed dataset and scoring procedure for comparing systems. |
| **Multiple-choice option bias** | A benchmark flaw where answer choices reveal patterns unrelated to image understanding. Project audits found a blind option rule can score unusually high on some counting questions; use count error and fair subsets too. |
| **Generalization** | Performance on new examples, events, or imaging conditions beyond training data. |
| **Domain shift** | Test images differ from training images (e.g. off-nadir angle, sensor, geography, disaster type). |
| **Ablation study** | Controlled comparison of variants, such as loss functions, sampler, architecture, or augmentation. |
| **Reproducibility** | Enough code, configuration, data identification, seeds, and run records are available to repeat an experiment. |
| **Confidence interval** | Range generated by a stated statistical procedure to show uncertainty in an estimate. It is not a guarantee that the true value lies there. |

Project results are not all directly comparable. Check whether models used the same examples, class definitions, preprocessing, resolution, postprocessing, and evaluation metric. The detailed chronology and caveats are in [Project_Guide.md](Essential_task_delegation/Project_Guide.md), [Task_Ledger.md](Essential_task_delegation/Task_Ledger.md), and the experiment-specific README files.

## 9. Acronyms at a glance

| Acronym | Expansion / project use |
|---|---|
| **AI / ML / DL** | Artificial intelligence / machine learning / deep learning. |
| **CNN** | Convolutional neural network, commonly used for image features. |
| **LLM / VLM** | Large language model / vision-language model. |
| **RAG** | Retrieval-augmented generation. |
| **SAM** | Segment Anything Model; here SAM 3 proposes building masks. |
| **USAR** | Urban Search and Rescue. |
| **INSARAG** | International Search and Rescue Advisory Group; publishes response/search-and-rescue guidance. |
| **EMS-98** | European Macroseismic Scale 1998, including earthquake damage grades. |
| **IoU / mIoU** | Intersection over Union / mean Intersection over Union. |
| **TTA** | Test-time augmentation. |
| **SQL / SQLite** | Structured Query Language / a lightweight local relational database. |
| **ONNX / WASM** | Open Neural Network Exchange / WebAssembly. |
| **SFT / LoRA / QLoRA** | Supervised fine-tuning / Low-Rank Adaptation / quantized LoRA. |
| **FP16 / BF16 / INT8 / NF4** | Numeric formats with 16-, 16-, 8-, and 4-bit representations. |
| **RRF / BM25** | Reciprocal Rank Fusion / lexical search-ranking algorithm. |
| **O1–O4** | Project objectives: damage map; counting/VLM; offline reports; compact field models. |
| **R / E / H / T / L** | Experiment families: segmentation runs / evaluation / counting / product features / language and field models. See the project guide for run-specific names. |

## 10. Suggested learning order

1. Read [Essential_task_delegation/Project_Guide.md](Essential_task_delegation/Project_Guide.md) Parts 1–2 for the system and data vocabulary.
2. Read [Segmentation_Model_Explained.md](Essential_task_delegation/Segmentation_Model_Explained.md) to study U-Net, masks, loss, training, and inference.
3. Read [Offline_RAG_KR2/README.md](Essential_task_delegation/Offline_RAG_KR2/README.md), then inspect `guideline_index.py` and `disasteller_offline/pdf_search_tool.py` to see chunking and hybrid retrieval.
4. Read [H2 README](Essential_task_delegation/Champion_Task/H2-results/H2/README.md) to understand the difference between estimating a map, making a table, and querying the table.
5. Read [T3_Website/README.md](Essential_task_delegation/T3_Website/README.md) for the browser deployment path.
6. For QLoRA details, study [GLOSSARY.md](support/Abrar/Implementation_DisasterM3/GLOSSARY.md) and [DISASTERM3_DEVIATIONS.md](support/Abrar/Implementation_DisasterM3/DISASTERM3_DEVIATIONS.md).

### One-sentence summary

The project combines computer vision for damage maps, structured data and SQL for auditable counts, hybrid offline RAG for authoritative guidance, and local language models for readable reports, with compact quantized models for field use.
