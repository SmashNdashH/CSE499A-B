"""
B3 CPU script: build exact-count no-options training targets for Qwen2.5-VL-3B
and verify connected-component mask counting on local sample photos.

Data sources:
1. Local train_release.json (D:/CSE499AB_project/train_release.json, 87.3 MB):
   Contains all 10,667 optical Building Damage Counting entries with integer ground_truth
   counts. Uses the exact held_out(e) MD5 rule from l2-step2-train-3b.ipynb so 0 of the
   501 held-out after-photos ever enter training.
2. Local mask verification:
   - Gallery 4-class masks (T3_Website_v2/public/gallery/pairs/*/mask.png)
   - xBD training polygon labels (data/xView2 Challenge Dataset - train and test/train/labels/)
     cross-checked against train_release.json on overlapping xBD photos.
3. Optional Kaggle mask mode (--kaggle-masks-root):
   DisasterM3's full training mask PNGs live on Kaggle at:
     /kaggle/input/datasets/abrarmohammedtanzim/disasterm3-mirror/DisasterM3_Instruct/masks/
   Passing --kaggle-masks-root reads train_building_{intact,damaged,destroyed}_mask/*.png
   directly and computes 8-connected component counts (>= 20 px) including zero-count questions.

Writes (default in this folder):
- exact_count_targets_train.jsonl (non-held-out exact-count training targets)
- exact_count_targets_summary.csv (count distribution and split audit)
- sample_mask_verification.csv (verification on local gallery + xBD sample photos)
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from scipy import ndimage

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent.parent
LOCAL_TRAIN_JSON = REPO_ROOT / "train_release.json"
LOCAL_GALLERY_DIR = REPO_ROOT / "Essential_task_delegation" / "T3_Website_v2" / "public" / "gallery" / "pairs"
LOCAL_XBD_LABELS = REPO_ROOT / "data" / "xView2 Challenge Dataset - train and test" / "train" / "labels"

HELD_OUT_EVERY = 20
MIN_COMPONENT_PX = 20

NUMBER_PROMPT = """Analyze both the pre-disaster and post-disaster images to answer the following question.

pre-disaster image:
<image>

post-disaster image:
<image>

Question: {prompt}

Your task is to respond with ONLY the number (e.g., 7). Do not include any explanation or other text."""

CLASS_PROMPTS = {
    "intact": "How many intact (undamaged) buildings are in this post-disaster image?",
    "damaged": "How many damaged buildings are in this post-disaster image?",
    "destroyed": "How many destroyed buildings are in this post-disaster image?",
}

XBD_SUBTYPE_TO_CLASS = {
    "no-damage": "intact",
    "minor-damage": "damaged",
    "major-damage": "damaged",
    "destroyed": "destroyed",
}


def name_of(path: str) -> str:
    return Path(str(path).replace("\\", "/")).name


def scene_of(entry: dict) -> str:
    if entry.get("post_image_path"):
        return name_of(entry["post_image_path"])
    return re.sub(r"_\d+(\.png)$", r"\1", name_of(entry.get("image_path", "")))


def held_out(entry: dict) -> bool:
    """Exact L2 step 2 MD5 hash split: 1 in 20 after-photos held out."""
    return int(hashlib.md5(scene_of(entry).encode("utf-8")).hexdigest(), 16) % HELD_OUT_EVERY == 0


def count_components_binary(mask_bin: np.ndarray, min_px: int = MIN_COMPONENT_PX) -> int:
    """Count 8-connected components with area >= min_px (matches E7 / buildingsFromMask)."""
    structure = np.ones((3, 3), dtype=np.int8)
    cc, n = ndimage.label(mask_bin > 0, structure=structure)
    if n == 0:
        return 0
    sizes = np.bincount(cc.ravel())[1:]
    return int(np.sum(sizes >= min_px))


def count_classes_from_4class_mask(mask: np.ndarray, min_px: int = MIN_COMPONENT_PX) -> dict[str, int]:
    """Count intact (1), damaged (2), destroyed (3) connected building patches."""
    return {
        "intact": count_components_binary(mask == 1, min_px=min_px),
        "damaged": count_components_binary(mask == 2, min_px=min_px),
        "destroyed": count_components_binary(mask == 3, min_px=min_px),
    }


def build_from_train_release(train_json: Path, max_count: int | None = None) -> tuple[list[dict], dict]:
    raw = json.loads(train_json.read_text(encoding="utf-8"))
    targets = []
    stats = collections.Counter()

    for idx, e in enumerate(raw):
        if e.get("task") != "Building Damage Counting":
            continue
        if (e.get("post_image_type") or e.get("image_type") or "Optical") != "Optical":
            stats["skipped_non_optical"] += 1
            continue
        if held_out(e):
            stats["skipped_held_out"] += 1
            continue
        gt = e.get("ground_truth")
        if gt is None or str(gt).strip() == "":
            stats["skipped_missing_gt"] += 1
            continue
        try:
            count_val = int(round(float(gt)))
        except (TypeError, ValueError):
            stats["skipped_non_numeric_gt"] += 1
            continue
        if count_val < 0:
            stats["skipped_negative"] += 1
            continue
        if max_count is not None and count_val > max_count:
            stats["skipped_above_max_count"] += 1
            continue

        prompt = e.get("prompts", "")
        prompt = prompt[0] if isinstance(prompt, list) else str(prompt)
        pre_p = e.get("pre_image_path", "")
        post_p = e.get("post_image_path", "")
        if not pre_p or not post_p:
            stats["skipped_missing_paths"] += 1
            continue

        targets.append({
            "raw_idx": idx,
            "scene": scene_of(e),
            "images": [pre_p, post_p],
            "prompt": NUMBER_PROMPT.format(prompt=prompt.strip()),
            "raw_question": prompt.strip(),
            "answer": str(count_val),
            "truth": count_val,
            "cls_description": str(e.get("cls_description", "")),
            "source": "train_release_ground_truth",
        })
        stats["kept"] += 1
        if count_val <= 20:
            stats["kept_le_20"] += 1
        else:
            stats["kept_gt_20"] += 1
        if count_val == 0:
            stats["kept_zero"] += 1

    return targets, dict(stats)


def build_from_kaggle_masks(kaggle_root: Path) -> list[dict]:
    """Build exact-count targets (including zeros) directly from Kaggle DisasterM3 training masks."""
    mask_dirs = {
        "intact": kaggle_root / "masks" / "train_building_intact_mask",
        "damaged": kaggle_root / "masks" / "train_building_damaged_mask",
        "destroyed": kaggle_root / "masks" / "train_building_destroyed_mask",
    }
    train_img_dir = kaggle_root / "train_images"
    post_imgs = sorted(train_img_dir.glob("*_post*.png"))
    rows = []
    for post_p in post_imgs:
        pre_name = post_p.name.replace("_post_", "_pre_").replace("_post.", "_pre.")
        pre_p = train_img_dir / pre_name
        if not pre_p.is_file():
            continue
        if held_out({"post_image_path": post_p.name}):
            continue
        stem = post_p.name.replace("_post_disaster", "").replace("_post", "")
        for cls_name, mdir in mask_dirs.items():
            mpath = mdir / stem
            if not mpath.is_file():
                mpath = mdir / post_p.name
            cnt = 0
            if mpath.is_file():
                arr = cv2.imread(str(mpath), cv2.IMREAD_GRAYSCALE)
                if arr is not None:
                    cnt = count_components_binary(arr > 0)
            rows.append({
                "scene": post_p.name,
                "images": [f"train_images/{pre_p.name}", f"train_images/{post_p.name}"],
                "prompt": NUMBER_PROMPT.format(prompt=CLASS_PROMPTS[cls_name]),
                "raw_question": CLASS_PROMPTS[cls_name],
                "answer": str(cnt),
                "truth": cnt,
                "cls_description": f"{cls_name} building counting (mask CC)",
                "source": "kaggle_mask_cc",
            })
    return rows


def verify_on_local_samples(targets: list[dict]) -> pd.DataFrame:
    """Verify connected-component counting on local gallery masks and xBD polygon labels."""
    rows = []

    # 1. Verify on local website gallery pairs (real 4-class mask PNGs on PC)
    if LOCAL_GALLERY_DIR.is_dir():
        for pair_dir in sorted(LOCAL_GALLERY_DIR.iterdir()):
            if not pair_dir.is_dir():
                continue
            mask_files = list(pair_dir.glob("*.png"))
            # Look for method mask or pair.json
            pair_json = pair_dir / "pair.json"
            if not pair_json.is_file():
                continue
            info = json.loads(pair_json.read_text(encoding="utf-8"))
            for mfile in sorted(pair_dir.glob("*_mask.png")):
                arr = cv2.imread(str(mfile), cv2.IMREAD_UNCHANGED)
                if arr is None:
                    continue
                if arr.ndim == 3:
                    arr = arr[:, :, 0]
                cc_counts = count_classes_from_4class_mask(arr)
                rows.append({
                    "sample_source": "local_gallery_mask",
                    "sample_id": f"{pair_dir.name}/{mfile.name}",
                    "intact_cc": cc_counts["intact"],
                    "damaged_cc": cc_counts["damaged"],
                    "destroyed_cc": cc_counts["destroyed"],
                    "train_release_gt": None,
                    "note": f"event={info.get('info', {}).get('event', '')}",
                })

    # 2. Cross-check local xBD polygon labels against train_release.json counts on 10 overlapping scenes
    if LOCAL_XBD_LABELS.is_dir() and targets:
        by_scene: dict[str, dict[str, int]] = collections.defaultdict(dict)
        for t in targets:
            desc = t["cls_description"].lower()
            for cls_key in ("intact", "damaged", "destroyed"):
                if cls_key in desc:
                    by_scene[t["scene"]][cls_key] = t["truth"]

        checked = 0
        for jpath in sorted(LOCAL_XBD_LABELS.glob("*_post_disaster.json")):
            # Convert xBD filename (dashes) to DisasterM3 naming (underscores)
            dm3_name = jpath.stem.replace("-", "_") + ".png"
            if dm3_name not in by_scene:
                continue
            data = json.loads(jpath.read_text(encoding="utf-8"))
            feats = (data.get("features") or {}).get("xy") or []
            poly_counts = collections.Counter()
            mask = np.zeros((1024, 1024), dtype=np.uint8)
            cls_to_id = {"intact": 1, "damaged": 2, "destroyed": 3}
            for f in feats:
                sub = (f.get("properties") or {}).get("subtype", "")
                mapped = XBD_SUBTYPE_TO_CLASS.get(sub)
                if not mapped:
                    continue
                poly_counts[mapped] += 1
                wkt = f.get("wkt", "")
                nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", wkt)]
                if len(nums) >= 6:
                    pts = np.array(list(zip(nums[0::2], nums[1::2])), dtype=np.int32)
                    cv2.fillPoly(mask, [pts], cls_to_id[mapped])
            cc_counts = count_classes_from_4class_mask(mask)
            rows.append({
                "sample_source": "xbd_label_vs_train_release",
                "sample_id": dm3_name,
                "intact_cc": cc_counts["intact"],
                "damaged_cc": cc_counts["damaged"],
                "destroyed_cc": cc_counts["destroyed"],
                "train_release_gt": json.dumps(by_scene[dm3_name], sort_keys=True),
                "note": f"xbd_polygons={dict(poly_counts)}",
            })
            checked += 1
            if checked >= 10:
                break

    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build B3 exact-count training targets on CPU.")
    parser.add_argument("--train-json", type=Path, default=LOCAL_TRAIN_JSON)
    parser.add_argument("--kaggle-masks-root", type=Path, default=None)
    parser.add_argument("--max-count", type=int, default=None, help="Optional upper cap (default: all counts).")
    parser.add_argument("--out-dir", type=Path, default=HERE)
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.kaggle_masks_root is not None:
        targets = build_from_kaggle_masks(args.kaggle_masks_root)
        stats = {"kept": len(targets), "source": "kaggle_mask_cc"}
    else:
        if not args.train_json.is_file():
            raise FileNotFoundError(
                f"Local train_release.json not found at {args.train_json}. "
                "On Kaggle, pass --train-json /kaggle/input/datasets/abrarmohammedtanzim/disasterm3-mirror/DisasterM3_Instruct/train_release.json"
            )
        targets, stats = build_from_train_release(args.train_json, max_count=args.max_count)

    # Strict zero-leak check against L2 step 2 held-out split
    leaked = [t for t in targets if held_out({"post_image_path": t["scene"]})]
    assert not leaked, f"Found {len(leaked)} held-out scenes in exact-count training targets!"

    out_jsonl = args.out_dir / "exact_count_targets_train.jsonl"
    with out_jsonl.open("w", encoding="utf-8") as fh:
        for t in targets:
            fh.write(json.dumps(t) + "\n")

    # Summary distribution CSV
    truths = pd.Series([t["truth"] for t in targets])
    summary_rows = [
        {"metric": "total_targets_written", "value": len(targets)},
        {"metric": "unique_training_scenes", "value": len({t["scene"] for t in targets})},
        {"metric": "held_out_leaks", "value": len(leaked)},
        {"metric": "count_eq_0", "value": int((truths == 0).sum())},
        {"metric": "count_1_to_5", "value": int(((truths >= 1) & (truths <= 5)).sum())},
        {"metric": "count_6_to_20", "value": int(((truths >= 6) & (truths <= 20)).sum())},
        {"metric": "count_gt_20", "value": int((truths > 20).sum())},
        {"metric": "median_truth", "value": float(truths.median()) if len(truths) else 0.0},
        {"metric": "max_truth", "value": int(truths.max()) if len(truths) else 0},
    ]
    for k, v in sorted(stats.items()):
        summary_rows.append({"metric": f"stat_{k}", "value": v})
    summary_df = pd.DataFrame(summary_rows)
    summary_df.to_csv(args.out_dir / "exact_count_targets_summary.csv", index=False)

    ver_df = verify_on_local_samples(targets)
    ver_df.to_csv(args.out_dir / "sample_mask_verification.csv", index=False)

    print("Exact-count target summary:")
    print(summary_df.to_string(index=False))
    print(f"\nLocal mask verification rows: {len(ver_df)}")
    if len(ver_df):
        print(ver_df.head(12).to_string(index=False))
    print(f"\nWrote {out_jsonl.name}, exact_count_targets_summary.csv, sample_mask_verification.csv")


if __name__ == "__main__":
    main()
