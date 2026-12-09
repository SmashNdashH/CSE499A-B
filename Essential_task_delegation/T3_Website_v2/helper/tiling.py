"""
Large-photo tiling with overlap, center-tile preference, and seam-crossing
connected-component stitching for the local helper (Future Work A8).

Images up to TILE_SIZE (1024 px) on both sides stay a single tile. Larger
images are cut into TILE_SIZE x TILE_SIZE tiles with at least TILE_OVERLAP
(64 px) overlap between adjacent tiles. Every output pixel belongs to the
core region of the tile whose center is closest to that pixel, and buildings
crossing a tile core seam are stitched back into a single instance via
union-find across seam-adjacent foreground pixels so no building is split or
double-counted.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable

import numpy as np
from scipy import ndimage

TILE_SIZE = 1024
TILE_OVERLAP = 64


@dataclass(frozen=True)
class TileSpec:
    """One tile window and its non-overlapping center-preferred core region."""

    index: int
    row: int
    col: int
    y0: int
    y1: int
    x0: int
    x1: int
    core_y0: int
    core_y1: int
    core_x0: int
    core_x1: int

    @property
    def local_core_y0(self) -> int:
        return self.core_y0 - self.y0

    @property
    def local_core_y1(self) -> int:
        return self.core_y1 - self.y0

    @property
    def local_core_x0(self) -> int:
        return self.core_x0 - self.x0

    @property
    def local_core_x1(self) -> int:
        return self.core_x1 - self.x0


def _axis_spans(length: int, tile_size: int, overlap: int) -> list[tuple[int, int, int, int]]:
    """Return (start, end, core_start, core_end) spans covering [0, length).

    Uses the minimum tile count needed so every adjacent tile pair overlaps by
    at least `overlap` pixels, spaced evenly so seams stay as far as possible
    from tile edges. Core boundaries split each overlap at its exact midpoint,
    which is equivalent to choosing the tile whose center is closest.
    """
    if length <= 0:
        raise ValueError(f"Axis length must be positive, got {length}.")
    if tile_size <= 0:
        raise ValueError(f"tile_size must be positive, got {tile_size}.")
    if overlap < 0 or overlap >= tile_size:
        raise ValueError(f"overlap must satisfy 0 <= overlap < tile_size, got {overlap}.")
    if length <= tile_size:
        return [(0, length, 0, length)]

    step = tile_size - overlap
    n_tiles = math.ceil((length - overlap) / step)
    if n_tiles == 1:
        starts = [0]
    else:
        max_start = length - tile_size
        starts = [int(round(i * max_start / (n_tiles - 1))) for i in range(n_tiles)]
        starts[0] = 0
        starts[-1] = max_start

    spans = []
    for i, s in enumerate(starts):
        e = s + tile_size
        core_s = 0 if i == 0 else (starts[i - 1] + tile_size + s) // 2
        core_e = length if i == n_tiles - 1 else (s + tile_size + starts[i + 1]) // 2
        spans.append((s, e, core_s, core_e))
    return spans


def compute_tiles(
    height: int,
    width: int,
    tile_size: int = TILE_SIZE,
    overlap: int = TILE_OVERLAP,
) -> list[TileSpec]:
    """Compute tile windows and center-preferred core regions for (height, width)."""
    y_spans = _axis_spans(height, tile_size, overlap)
    x_spans = _axis_spans(width, tile_size, overlap)
    tiles: list[TileSpec] = []
    idx = 0
    for r, (y0, y1, cy0, cy1) in enumerate(y_spans):
        for c, (x0, x1, cx0, cx1) in enumerate(x_spans):
            tiles.append(TileSpec(idx, r, c, y0, y1, x0, x1, cy0, cy1, cx0, cx1))
            idx += 1
    return tiles


class _UnionFind:
    """Disjoint-set union for merging seam-crossing building IDs."""

    def __init__(self) -> None:
        self.parent: dict[int, int] = {}

    def find(self, x: int) -> int:
        root = x
        while self.parent.get(root, root) != root:
            root = self.parent[root]
        while self.parent.get(x, x) != root:
            nxt = self.parent[x]
            self.parent[x] = root
            x = nxt
        return root

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return
        if ra < rb:
            self.parent[rb] = ra
        else:
            self.parent[ra] = rb


def _collect_seam_merges(
    ids_map: np.ndarray,
    tile_owner: np.ndarray,
    tiles: list[TileSpec],
) -> _UnionFind:
    """Find foreground instance ID pairs touching across tile core seams (8-connected)."""
    uf = _UnionFind()
    h, w = ids_map.shape

    y_seams = sorted({t.core_y0 for t in tiles if 0 < t.core_y0 < h})
    x_seams = sorted({t.core_x0 for t in tiles if 0 < t.core_x0 < w})

    # Horizontal seams: row y-1 vs row y (vertical + diagonal neighbors)
    for y in y_seams:
        top = ids_map[y - 1]
        bot = ids_map[y]
        top_t = tile_owner[y - 1]
        bot_t = tile_owner[y]
        for dx in (0, -1, 1):
            if dx == 0:
                a, b, ta, tb = top, bot, top_t, bot_t
            elif dx == -1:
                a, b, ta, tb = top[1:], bot[:-1], top_t[1:], bot_t[:-1]
            else:
                a, b, ta, tb = top[:-1], bot[1:], top_t[:-1], bot_t[1:]
            touch = (a > 0) & (b > 0) & (a != b) & (ta != tb)
            if np.any(touch):
                pairs = np.unique(np.stack([a[touch], b[touch]], axis=1), axis=0)
                for u, v in pairs.tolist():
                    uf.union(int(u), int(v))

    # Vertical seams: col x-1 vs col x (horizontal + diagonal neighbors)
    for x in x_seams:
        left = ids_map[:, x - 1]
        right = ids_map[:, x]
        left_t = tile_owner[:, x - 1]
        right_t = tile_owner[:, x]
        for dy in (0, -1, 1):
            if dy == 0:
                a, b, ta, tb = left, right, left_t, right_t
            elif dy == -1:
                a, b, ta, tb = left[1:], right[:-1], left_t[1:], right_t[:-1]
            else:
                a, b, ta, tb = left[:-1], right[1:], left_t[:-1], right_t[1:]
            touch = (a > 0) & (b > 0) & (a != b) & (ta != tb)
            if np.any(touch):
                pairs = np.unique(np.stack([a[touch], b[touch]], axis=1), axis=0)
                for u, v in pairs.tolist():
                    uf.union(int(u), int(v))

    return uf


def stitch_instance_tiles(
    tile_masks: list[tuple[TileSpec, np.ndarray]],
    height: int,
    width: int,
    min_instance_px: int = 1,
) -> np.ndarray:
    """Stitch per-tile instance ID maps using center-tile cores and seam union-find.

    Buildings lying inside a single tile keep their separate IDs. Buildings cut
    by a core seam are merged into a single connected instance ID across tiles.
    Returns a dense uint32 instance ID map (0 = background, 1..N = instances).
    """
    ids_map = np.zeros((height, width), dtype=np.int32)
    tile_owner = np.full((height, width), -1, dtype=np.int32)
    tiles = [spec for spec, _ in tile_masks]

    offset = 0
    for spec, local_ids in tile_masks:
        expected_h = spec.y1 - spec.y0
        expected_w = spec.x1 - spec.x0
        if local_ids.shape != (expected_h, expected_w):
            raise ValueError(
                f"Tile {spec.index} mask shape {local_ids.shape} does not match "
                f"expected {(expected_h, expected_w)}."
            )
        core = local_ids[
            spec.local_core_y0:spec.local_core_y1,
            spec.local_core_x0:spec.local_core_x1,
        ]
        dest_slice = (slice(spec.core_y0, spec.core_y1), slice(spec.core_x0, spec.core_x1))
        tile_owner[dest_slice] = spec.index
        fg = core > 0
        if np.any(fg):
            placed = np.zeros_like(core, dtype=np.int32)
            placed[fg] = core[fg].astype(np.int32) + offset
            ids_map[dest_slice] = placed
            offset += int(core.max())

    if offset == 0:
        return np.zeros((height, width), dtype=np.uint32)

    uf = _collect_seam_merges(ids_map, tile_owner, tiles)

    # Relabel densely 1..N while optionally dropping sub-threshold slivers
    unique_ids = np.unique(ids_map)
    unique_ids = unique_ids[unique_ids > 0]
    root_map: dict[int, int] = {}
    lut = np.zeros(int(unique_ids.max()) + 1, dtype=np.int32)
    next_id = 1
    for uid in unique_ids.tolist():
        root = uf.find(int(uid))
        if root not in root_map:
            root_map[root] = next_id
            next_id += 1
        lut[uid] = root_map[root]
    stitched = lut[ids_map]

    if min_instance_px > 1:
        counts = np.bincount(stitched.ravel())
        keep_lut = np.zeros(len(counts), dtype=np.uint32)
        new_id = 1
        for cid in range(1, len(counts)):
            if counts[cid] >= min_instance_px:
                keep_lut[cid] = new_id
                new_id += 1
        return keep_lut[stitched]

    return stitched.astype(np.uint32)


def segment_tiled(
    image: np.ndarray,
    tile_segment_fn: Callable[[np.ndarray], np.ndarray],
    tile_size: int = TILE_SIZE,
    overlap: int = TILE_OVERLAP,
    min_instance_px: int = 10,
) -> np.ndarray:
    """Run `tile_segment_fn` over 1024 px tiles with 64 px overlap and stitch seams.

    For images <= tile_size on both sides, calls `tile_segment_fn(image)` once
    without tiling overhead.
    """
    h, w = image.shape[:2]
    tiles = compute_tiles(h, w, tile_size=tile_size, overlap=overlap)
    if len(tiles) == 1:
        return tile_segment_fn(image)

    tile_masks = []
    for spec in tiles:
        crop = image[spec.y0:spec.y1, spec.x0:spec.x1]
        local_ids = tile_segment_fn(crop)
        tile_masks.append((spec, np.asarray(local_ids)))
    return stitch_instance_tiles(tile_masks, h, w, min_instance_px=min_instance_px)


def stitch_class_masks(
    tile_class_masks: list[tuple[TileSpec, np.ndarray]],
    height: int,
    width: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Stitch per-tile 4-class masks (0..3) using center-tile cores and seam voting.

    Returns `(class_mask, instance_ids)` where:
    - `class_mask` is uint8 (H, W) with classes 0..3; any foreground connected
      component crossing a tile core seam receives a single consistent class
      (majority pixel vote across its pixels, ties broken toward higher damage).
    - `instance_ids` is uint32 (H, W) with 8-connected foreground building IDs
      so seam-crossing buildings are counted once.
    """
    class_mask = np.zeros((height, width), dtype=np.uint8)
    tile_owner = np.full((height, width), -1, dtype=np.int32)
    tiles = [spec for spec, _ in tile_class_masks]

    for spec, local_cls in tile_class_masks:
        core = local_cls[
            spec.local_core_y0:spec.local_core_y1,
            spec.local_core_x0:spec.local_core_x1,
        ]
        dest = (slice(spec.core_y0, spec.core_y1), slice(spec.core_x0, spec.core_x1))
        class_mask[dest] = core.astype(np.uint8)
        tile_owner[dest] = spec.index

    fg = class_mask > 0
    structure = np.ones((3, 3), dtype=np.int8)
    cc, n_cc = ndimage.label(fg, structure=structure)
    if n_cc == 0:
        return class_mask, cc.astype(np.uint32)

    # Identify connected components that touch more than one tile core
    y_seams = sorted({t.core_y0 for t in tiles if 0 < t.core_y0 < height})
    x_seams = sorted({t.core_x0 for t in tiles if 0 < t.core_x0 < width})
    seam_ccs: set[int] = set()
    for y in y_seams:
        both = (cc[y - 1] > 0) & (cc[y] > 0)
        seam_ccs.update(cc[y - 1, both].tolist())
        seam_ccs.update(cc[y, both].tolist())
    for x in x_seams:
        both = (cc[:, x - 1] > 0) & (cc[:, x] > 0)
        seam_ccs.update(cc[both, x - 1].tolist())
        seam_ccs.update(cc[both, x].tolist())

    if seam_ccs:
        slices = ndimage.find_objects(cc)
        for cid in sorted(seam_ccs):
            if cid <= 0:
                continue
            sl = slices[cid - 1]
            if sl is None:
                continue
            sub_cc = cc[sl] == cid
            vals = class_mask[sl][sub_cc]
            unique_vals = np.unique(vals)
            if len(unique_vals) <= 1:
                continue
            # Majority vote over classes 1, 2, 3; ties favor higher severity (3 > 2 > 1)
            best_cls = 1
            best_count = -1
            for cls_id in (1, 2, 3):
                cnt = int(np.sum(vals == cls_id))
                if cnt > best_count or (cnt == best_count and cls_id > best_cls):
                    best_count = cnt
                    best_cls = cls_id
            class_mask[sl][sub_cc] = best_cls

    return class_mask, cc.astype(np.uint32)
