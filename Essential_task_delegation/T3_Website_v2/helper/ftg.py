# Find-then-grade on a laptop processor, as the system's map C4 uses it on sharper photos (R16c step 9, adopted 2 Dec):
# SAM 3 outlines every building on the before-photo, then three graders that see each building's surroundings grade
# it, and their calibrated probabilities are averaged.
# Word for word from the notebooks that were scored, with the source of each part named:
#   - SAM 3 on the CPU and segment(): l3-step8-c4-cpu-timing.ipynb, cell 2 (E7 step 2's segment);
#   - the grader, to_inputs, log_probs, square_box, building_crops: r16c-step9-grader-sees-more.ipynb, cells 7 and 10;
#   - the averaging of the three graders: r16c-step9-compare.ipynb, cell 3 (grader_probs_new, PROBS["E9"], classes).
# One change, at load time only: the grader is built with weights=None instead of ImageNet's, which training used as a
# starting point; the trained weights replace them at once, and nothing is downloaded.
import gc
import importlib.util
import json
import sys
import types
from contextlib import nullcontext
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision
from PIL import Image
from scipy import ndimage

from tiling import (
    TILE_OVERLAP,
    TILE_SIZE,
    compute_tiles,
    segment_tiled,
    stitch_class_masks,
    stitch_instance_tiles,
)

DEVICE = torch.device("cpu")
PROMPT, CONFIDENCE, GRID, MIN_INSTANCE_PX = "building", 0.5, 2, 10        # E7 step 2's (E3's and R16c step 4's) values
GRADES = ["Intact", "Damaged", "Destroyed"]
LABELS = GRADES + ["None"]
CROP, MARGIN = 160, 96                                                    # step 9's crops


# ── The graders (r16c-step9-grader-sees-more.ipynb, cell 10) ──
class SiameseGrader(nn.Module):
    """A shared ResNet-50 (step 5: ResNet-18) reads the before and the after crop (RGB + building mask each);
    [f_before, f_after, f_after - f_before] -> one score per label."""

    def __init__(self):
        super().__init__()
        net = torchvision.models.resnet50(weights=None)          # the trained weights are loaded next (see the header)
        rgb = net.conv1.weight.data
        net.conv1 = nn.Conv2d(4, 64, kernel_size=7, stride=2, padding=3, bias=False)
        net.conv1.weight.data = torch.cat([rgb, rgb.mean(1, keepdim=True)], 1)   # the mask channel starts as grey
        net.fc = nn.Identity()
        self.encoder = net
        self.head = nn.Sequential(nn.Linear(3 * 2048, 256), nn.ReLU(inplace=True), nn.Dropout(0.2),
                                  nn.Linear(256, len(LABELS)))

    def forward(self, before, after):
        fb, fa = self.encoder(before), self.encoder(after)
        return self.head(torch.cat([fb, fa, fa - fb], 1))


MEAN = torch.tensor([0.485, 0.456, 0.406], device=DEVICE).view(1, 3, 1, 1) * 255
STD = torch.tensor([0.229, 0.224, 0.225], device=DEVICE).view(1, 3, 1, 1) * 255


def to_inputs(x):
    """uint8 (B, 7, S, S) -> normalised before and after tensors (B, 4, S, S); the mask becomes -1 / +1."""
    x = x.to(DEVICE, non_blocking=True).float()
    mask = x[:, 6:7] / 127.5 - 1
    return torch.cat([(x[:, 0:3] - MEAN) / STD, mask], 1), torch.cat([(x[:, 3:6] - MEAN) / STD, mask], 1)


@torch.no_grad()
def log_probs(model, crops):
    """uint8 crops (N, 7, S, S), an array or a memmap -> log-probabilities (N, labels)."""
    model.eval()
    out = []
    for i in range(0, len(crops), 512):
        before, after = to_inputs(torch.from_numpy(np.ascontiguousarray(crops[i:i + 512])))
        with torch.amp.autocast("cuda", enabled=DEVICE.type == "cuda"):
            out.append(torch.log_softmax(model(before, after).float(), 1).cpu())
    return torch.cat(out).numpy() if out else np.zeros((0, len(LABELS)), np.float32)


# ── The crops (r16c-step9-grader-sees-more.ipynb, cell 7, with step 9's CROP and MARGIN) ──
def square_box(sl, h, w):
    """Square window around a building's (row, column) slices, MARGIN px wider on each side, kept inside the image."""
    y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
    side = min(max(y1 - y0, x1 - x0) + 2 * MARGIN, h, w)
    cy, cx = (y0 + y1) / 2, (x0 + x1) / 2
    top = int(round(min(max(cy - side / 2, 0), h - side)))
    left = int(round(min(max(cx - side / 2, 0), w - side)))
    return top, left, side


def building_crops(pre, post, labels, ids):
    """labels: int map of building ids (0 = none). Returns uint8 (len(ids), 7, CROP, CROP):
    before RGB, after RGB, and 255 where the pixel belongs to that building."""
    h, w = labels.shape
    slices = ndimage.find_objects(labels)
    out = np.empty((len(ids), 7, CROP, CROP), np.uint8)
    for n, lid in enumerate(ids):
        top, left, side = square_box(slices[lid - 1], h, w)
        win = (slice(top, top + side), slice(left, left + side))
        out[n, 0:3] = cv2.resize(pre[win], (CROP, CROP), interpolation=cv2.INTER_LINEAR).transpose(2, 0, 1)
        out[n, 3:6] = cv2.resize(post[win], (CROP, CROP), interpolation=cv2.INTER_LINEAR).transpose(2, 0, 1)
        out[n, 6] = cv2.resize((labels[win] == lid).astype(np.uint8) * 255, (CROP, CROP),
                               interpolation=cv2.INTER_NEAREST)
    return out


# ── The averaging (r16c-step9-compare.ipynb, cell 3) ──
def load_graders(paths, calibration):
    """{seed: model} and {seed: bias array}, from the three grader files and calibration_step9.json."""
    cal = json.loads(Path(calibration).read_text(encoding="utf-8"))
    models, biases = {}, {}
    for seed, path in paths.items():
        m = SiameseGrader()
        m.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
        models[seed] = m.to(DEVICE).eval()
        biases[seed] = np.array([cal[str(seed)]["bias"][l] for l in LABELS])
    return models, biases


def grader_probs(logp, bias):
    """A grader's calibrated probabilities (with its biases), columns intact, damaged, destroyed, none."""
    z = logp.astype(np.float64) + bias
    z -= z.max(1, keepdims=True)
    p = np.exp(z)
    return p / p.sum(1, keepdims=True)


def classes(p):
    label = p.argmax(1)
    return np.where(label < 3, label + 1, 0)


def grade(pre, post, ids_map, models, biases):
    """Every outline in ids_map graded by the averaged graders: (ids, classes 0-3, averaged probabilities)."""
    ids = np.unique(ids_map)
    ids = ids[ids > 0]
    if not len(ids):
        return ids, np.zeros(0, np.int64), np.zeros((0, len(LABELS)))
    crops = building_crops(pre, post, ids_map.astype(np.int64), ids)
    p = np.mean([grader_probs(log_probs(models[s], crops), biases[s]) for s in models], axis=0)
    return ids, classes(p), p


# ── SAM 3 on the CPU (l3-step8-c4-cpu-timing.ipynb, cell 2) ──
_processor = None


def load_sam3():
    """Loads SAM 3 for the CPU once (about 20 s, 3.45 GB), with the laptop test's four run-time redirections."""
    global _processor
    if _processor is not None:
        return _processor
    # SAM 3's video tracker imports a GPU-only kernel (sam3/model/edt.py, written in triton, which isn't on Windows) when
    # the package loads. Image segmentation never calls it, so a stand-in for that one module lets SAM 3 load on a CPU.
    if importlib.util.find_spec("triton") is None:
        _edt = types.ModuleType("sam3.model.edt")

        def _edt_triton(data):
            raise RuntimeError("SAM 3's video tracker called edt_triton, a GPU kernel this CPU run doesn't have")
        _edt.edt_triton = _edt_triton
        sys.modules["sam3.model.edt"] = _edt
    import sam3.model.vitdet as vitdet
    from sam3.model_builder import build_sam3_image_model
    from sam3.model.sam3_image_processor import Sam3Processor

    def _addmm_act_any_precision(activation, linear, mat1):
        # E3's fix: SAM 3's fused ViT-MLP op always computes in bfloat16; here it runs in the active precision
        y = F.linear(mat1, linear.weight, linear.bias)
        return F.gelu(y) if activation in (F.gelu, torch.nn.GELU) else F.relu(y)
    vitdet.addmm_act = _addmm_act_any_precision
    import sam3.model.decoder as _decoder
    import sam3.model.position_encoding as _posenc

    def _on_cpu(device):
        return "cpu" if str(device).startswith("cuda") else device

    class _TorchOnCpu:
        def __getattr__(self, name):
            return getattr(torch, name)

        def zeros(self, *args, device=None, **kwargs):
            return torch.zeros(*args, device=_on_cpu(device), **kwargs)
    _posenc.torch = _TorchOnCpu()
    if not torch.cuda.is_available():
        torch.Tensor.pin_memory = lambda self, *args, **kwargs: self
    _orig_coords = _decoder.TransformerDecoder._get_coords
    _decoder.TransformerDecoder._get_coords = staticmethod(lambda H, W, device: _orig_coords(H, W, _on_cpu(device)))
    _processor = Sam3Processor(build_sam3_image_model(device="cpu"), device="cpu", confidence_threshold=CONFIDENCE)
    return _processor


def _segment_single_tile(image, grid=GRID):
    """E3's segment(): the quarters separately, so each can return up to 200 objects; higher scores win any overlap."""
    processor = load_sam3()
    h, w = image.shape[:2]
    ids = np.zeros((h, w), np.uint16)
    next_id = 1
    for gy in range(grid):
        for gx in range(grid):
            y0, y1, x0, x1 = gy * h // grid, (gy + 1) * h // grid, gx * w // grid, (gx + 1) * w // grid
            with nullcontext():
                state = processor.set_image(Image.fromarray(image[y0:y1, x0:x1]))
                out = processor.set_text_prompt(prompt=PROMPT, state=state)
            masks = out["masks"][:, 0].cpu().numpy()
            scores = out["scores"].float().cpu().numpy()
            tile = ids[y0:y1, x0:x1]
            for k in np.argsort(scores):
                if masks[k].sum() >= MIN_INSTANCE_PX:
                    tile[masks[k]] = next_id
                    next_id += 1
    return ids


def segment(image, grid=GRID, tile_size=TILE_SIZE, overlap=TILE_OVERLAP, tile_segment_fn=None):
    """Segment buildings on any image size (A8).

    Images <= tile_size (1024 px) run as a single tile, matching E3/R16c exactly.
    Larger images are cut into 1024 px tiles with 64 px overlap, center-tile
    preference, and seam-crossing connected-component stitching.
    """
    runner = tile_segment_fn if tile_segment_fn is not None else (lambda tile: _segment_single_tile(tile, grid=grid))
    return segment_tiled(image, tile_segment_fn=runner, tile_size=tile_size, overlap=overlap,
                         min_instance_px=MIN_INSTANCE_PX)


def unload_sam3():
    """Frees SAM 3, so the next heavy model fits (the helper holds one at a time)."""
    global _processor
    _processor = None
    gc.collect()
