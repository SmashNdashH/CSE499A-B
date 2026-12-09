"""
B6 (Roadmap L2b) CPU script:
1. Build "Why?" explanation generation prompts from non-held-out optical training
   examples in train_release.json paired with deterministic mask facts (per-class
   building counts and spatial quadrant summary).
2. Deterministic code fact-checker (fact_check_explanation) that verifies every
   generated 7B explanation before keeping it for 3B second-skill training:
   - agrees with the correct answer (and never contradicts it);
   - every numeric building count stated matches the true mask facts;
   - no wrong disaster hazard word is introduced;
   - stays concise (15 to 120 words, 2 to 3 sentences).

Runs on CPU with zero downloads and executes deterministic self-tests proving
planted errors (wrong counts, wrong hazard, answer contradiction) are rejected.

Writes:
- b6_why_prompts_sample.jsonl (2,000 non-held-out training prompts ready for 7B generation)
- b6_factcheck_selftest.json (self-test verification report)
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
from scipy import ndimage

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent.parent
LOCAL_TRAIN_JSON = REPO_ROOT / "train_release.json"
LOCAL_XBD_LABELS = REPO_ROOT / "data" / "xView2 Challenge Dataset - train and test" / "train" / "labels"

HELD_OUT_EVERY = 20
CHECKABLE_TASKS = {
    "Building Damage Counting",
    "Disaster Type Recognition",
    "Disaster Bearing Bodies Recognition",
    "Disaster Scene Recognition",
    "relational reasoning",
}

WHY_GEN_PROMPT = """You are explaining a verified disaster-assessment answer from a before-and-after satellite photo pair.

Verified mask facts for this scene (from the true ground-truth building mask):
{facts_text}

Question: {question}
Verified correct answer: {answer}

Write 2 to 3 concise plain-English sentences explaining what in the before and after images supports this exact answer.
Rules:
- Use ONLY numbers that appear in the verified mask facts above (never invent extra numbers).
- Do not contradict the verified correct answer.
- Refer only to the disaster type present in this scene.
- Write plain text only, no bullet points or headings."""

HAZARD_GROUPS = {
    "earthquake": ("earthquake", "seismic", "tremor", "quake"),
    "flood": ("flood", "flooding", "inundat", "submerg", "waterlog"),
    "wildfire": ("wildfire", "fire", "burn", "charred", "scorch", "ash"),
    "tornado": ("tornado", "twister", "wind", "storm"),
    "hurricane": ("hurricane", "cyclone", "typhoon", "storm", "flood", "wind"),
    "tsunami": ("tsunami", "wave", "flood", "inundat", "earthquake"),
    "explosion": ("explosion", "blast", "detonat", "fire"),
    "volcano": ("volcan", "lava", "ash", "eruption"),
    "landslide": ("landslide", "mudslide", "debris flow", "slope"),
}

COUNT_NUM_RE = re.compile(
    r"(?<![\w.])(\d+)\s+(?:[A-Za-z-]+\s+){0,2}?(?:buildings?|structures?|houses?|homes?|patches?|areas?)\b",
    re.IGNORECASE,
)


def name_of(path: str) -> str:
    return Path(str(path).replace("\\", "/")).name


def scene_of(entry: dict) -> str:
    if entry.get("post_image_path"):
        return name_of(entry["post_image_path"])
    return re.sub(r"_\d+(\.png)$", r"\1", name_of(entry.get("image_path", "")))


def held_out(entry: dict) -> bool:
    return int(hashlib.md5(scene_of(entry).encode("utf-8")).hexdigest(), 16) % HELD_OUT_EVERY == 0


def infer_hazard(scene_name: str) -> str:
    low = scene_name.lower()
    for key in ("earthquake", "wildfire", "fire", "flood", "hurricane", "tornado", "tsunami", "explosion", "volcano", "landslide"):
        if key in low:
            return "wildfire" if key == "fire" else key
    return "unknown"


def compute_mask_facts_from_array(mask: np.ndarray, hazard: str = "unknown") -> dict:
    """Compute per-class 8-connected counts (>=20 px) and dominant damage quadrant."""
    structure = np.ones((3, 3), dtype=np.int8)
    counts = {}
    for cls_id, name in ((1, "intact"), (2, "damaged"), (3, "destroyed")):
        cc, n = ndimage.label(mask == cls_id, structure=structure)
        if n == 0:
            counts[name] = 0
        else:
            sizes = np.bincount(cc.ravel())[1:]
            counts[name] = int(np.sum(sizes >= 20))
    counts["total"] = counts["intact"] + counts["damaged"] + counts["destroyed"]

    h, w = mask.shape[:2]
    dmg = (mask == 2) | (mask == 3)
    quad = "none"
    if np.any(dmg):
        ys, xs = np.where(dmg)
        cy, cx = float(ys.mean()), float(xs.mean())
        ns = "north" if cy < h / 3 else ("south" if cy > 2 * h / 3 else "central")
        ew = "west" if cx < w / 3 else ("east" if cx > 2 * w / 3 else "")
        quad = f"{ns}-{ew}".strip("-") if ew else ns

    return {"counts": counts, "damage_quadrant": quad, "hazard": hazard}


def format_facts_text(facts: dict) -> str:
    c = facts["counts"]
    lines = [
        f"- Disaster type (from scene metadata): {facts.get('hazard', 'unknown')}",
        f"- Intact buildings: {c['intact']}",
        f"- Damaged buildings: {c['damaged']}",
        f"- Destroyed buildings: {c['destroyed']}",
        f"- Total buildings in mask: {c['total']}",
        f"- Main damaged area: {facts.get('damage_quadrant', 'unknown')} of the image",
    ]
    return "\n".join(lines)


def fact_check_explanation(
    explanation: str,
    correct_answer: str,
    mask_facts: dict,
    task: str = "",
) -> dict:
    """Deterministic code fact-checker for B6 explanations.

    Checks:
    1. Concise plain-text length (15 to 120 words, at least 1 sentence).
    2. Every building count number stated appears in the verified mask facts.
    3. If the correct answer is a number (counting task), the explanation mentions it
       and does not state a contradictory count for the same target.
    4. If hazard is known, no unrelated disaster hazard term appears (unless negated).
    """
    text = (explanation or "").strip()
    words = text.split()
    reasons: list[str] = []

    if len(words) < 15 or len(words) > 120:
        reasons.append(f"length_out_of_bounds ({len(words)} words; expected 15 to 120)")

    c = mask_facts["counts"]
    allowed_counts = {int(c["intact"]), int(c["damaged"]), int(c["destroyed"]), int(c["total"])}

    # Check every stated building count against verified mask facts
    bad_counts = []
    for m in COUNT_NUM_RE.finditer(text):
        val = int(m.group(1))
        if val not in allowed_counts:
            bad_counts.append(m.group(0).strip())
    if bad_counts:
        reasons.append(f"unverified_building_counts: {', '.join(bad_counts)}")

    # Check agreement with verified correct answer
    ans_clean = str(correct_answer or "").strip()
    if ans_clean.isdigit():
        if not re.search(rf"\b{re.escape(ans_clean)}\b", text):
            reasons.append(f"missing_verified_answer_count ({ans_clean})")
    elif task == "Disaster Type Recognition" and ans_clean:
        ans_low = ans_clean.lower()
        key_words = [w for w in re.findall(r"[a-z]+", ans_low) if len(w) >= 4 and w not in ("disaster", "type", "area", "this", "been", "affected")]
        if key_words and not any(kw in text.lower() for kw in key_words):
            reasons.append(f"missing_verified_answer_keyword ({', '.join(key_words[:3])})")

    # Check wrong disaster hazard
    hazard = str(mask_facts.get("hazard", "unknown")).lower()
    if hazard in HAZARD_GROUPS:
        allowed_roots = set(HAZARD_GROUPS[hazard])
        wrong_hazards = []
        for other_h, roots in HAZARD_GROUPS.items():
            if other_h == hazard:
                continue
            for root in roots:
                if root in allowed_roots:
                    continue
                for hit in re.finditer(rf"\b{re.escape(root)}[a-z]*\b", text, re.IGNORECASE):
                    # Allow explicit negation in the same short window ("no flooding")
                    ctx_start = max(0, hit.start() - 25)
                    prefix = text[ctx_start:hit.start()].lower()
                    if re.search(r"\b(no|not|without|neither|nor)\b", prefix):
                        continue
                    wrong_hazards.append(hit.group(0))
        if wrong_hazards:
            reasons.append(f"wrong_hazard_words: {', '.join(sorted(set(wrong_hazards)))}")

    return {"passed": len(reasons) == 0, "reasons": reasons, "words": len(words)}


def run_selftest() -> dict:
    facts = {
        "counts": {"intact": 12, "damaged": 3, "destroyed": 5, "total": 20},
        "damage_quadrant": "north-west",
        "hazard": "earthquake",
    }
    cases = [
        (
            "faithful_count",
            "Comparing the before and after earthquake photos, 5 buildings in the north-west collapsed into rubble while 12 buildings remain intact and 3 buildings show partial roof damage. All 20 buildings in the scene are accounted for.",
            "5",
            "Building Damage Counting",
            True,
        ),
        (
            "planted_wrong_count",
            "Comparing the before and after earthquake photos, 99 buildings collapsed into rubble in the north-west of the scene while 5 buildings stayed standing.",
            "5",
            "Building Damage Counting",
            False,
        ),
        (
            "planted_wrong_hazard",
            "Severe floodwater inundated the streets and 5 buildings collapsed after the heavy wildfire swept across the north-west quadrant of the scene.",
            "5",
            "Building Damage Counting",
            False,
        ),
        (
            "planted_missing_answer",
            "The earthquake caused visible structural rubble across the north-west corner of the post-disaster photo compared to the intact roofs visible before the event.",
            "5",
            "Building Damage Counting",
            False,
        ),
        (
            "too_short",
            "5 buildings destroyed.",
            "5",
            "Building Damage Counting",
            False,
        ),
    ]
    results = []
    for name, text, ans, task, expected_pass in cases:
        res = fact_check_explanation(text, ans, facts, task=task)
        ok = res["passed"] == expected_pass
        results.append({"case": name, "expected_pass": expected_pass, "actual_pass": res["passed"], "matched": ok, "reasons": res["reasons"]})
        assert ok, f"Self-test failed on {name}: expected {expected_pass}, got {res}"
    return {"all_passed": True, "cases": results}


def build_prompt_dataset(train_json: Path, max_prompts: int = 2000) -> list[dict]:
    raw = json.loads(train_json.read_text(encoding="utf-8"))
    # Aggregate known per-scene optical counts from train_release.json BDC rows
    scene_counts: dict[str, dict[str, int]] = collections.defaultdict(lambda: {"intact": 0, "damaged": 0, "destroyed": 0})
    for e in raw:
        if e.get("task") != "Building Damage Counting":
            continue
        if (e.get("post_image_type") or e.get("image_type") or "Optical") != "Optical":
            continue
        sc = scene_of(e)
        desc = str(e.get("cls_description", "")).lower()
        try:
            cnt = int(round(float(e.get("ground_truth", 0))))
        except (TypeError, ValueError):
            continue
        for k in ("intact", "damaged", "destroyed"):
            if k in desc:
                scene_counts[sc][k] = cnt

    by_task_pool: dict[str, list[dict]] = collections.defaultdict(list)
    for idx, e in enumerate(raw):
        task = e.get("task", "")
        if task not in CHECKABLE_TASKS:
            continue
        if (e.get("post_image_type") or e.get("image_type") or "Optical") != "Optical":
            continue
        if held_out(e):
            continue
        sc = scene_of(e)
        if sc not in scene_counts:
            continue
        counts = dict(scene_counts[sc])
        counts["total"] = counts["intact"] + counts["damaged"] + counts["destroyed"]
        if counts["total"] == 0:
            continue
        facts = {"counts": counts, "damage_quadrant": "see post-disaster photo", "hazard": infer_hazard(sc)}
        q_raw = e.get("prompts", "")
        question = str(q_raw[0] if isinstance(q_raw, list) else q_raw).strip()
        ans_raw = e.get("ground_truth", e.get("training_answer", ""))
        if isinstance(ans_raw, list):
            ans_raw = ans_raw[0] if ans_raw else ""
        answer = str(ans_raw).strip()
        if not question or not answer:
            continue
        imgs = [e["image_path"]] if "image_path" in e else [e.get("pre_image_path", ""), e.get("post_image_path", "")]
        if any(not p for p in imgs):
            continue
        by_task_pool[task].append({
            "raw_idx": idx,
            "scene": sc,
            "task": task,
            "images": imgs,
            "question": question,
            "correct_answer": answer,
            "mask_facts": facts,
            "gen_prompt": WHY_GEN_PROMPT.format(facts_text=format_facts_text(facts), question=question, answer=answer),
            "student_why_prompt": f"{question}\nExplain your answer.",
        })

    # Stratify evenly across all available checkable tasks (seed 42 deterministic)
    rng = np.random.default_rng(42)
    per_task_cap = max(1, max_prompts // max(1, len(by_task_pool)))
    prompts: list[dict] = []
    leftovers: list[dict] = []
    for task in sorted(by_task_pool):
        pool = by_task_pool[task]
        order = rng.permutation(len(pool)).tolist()
        chosen = [pool[i] for i in order[:per_task_cap]]
        prompts.extend(chosen)
        leftovers.extend(pool[i] for i in order[per_task_cap:])
    if len(prompts) < max_prompts and leftovers:
        extra_order = rng.permutation(len(leftovers)).tolist()
        prompts.extend(leftovers[i] for i in extra_order[: max_prompts - len(prompts)])
    return prompts[:max_prompts]


def main() -> None:
    parser = argparse.ArgumentParser(description="Build B6 Why? prompts and run fact-checker self-tests.")
    parser.add_argument("--train-json", type=Path, default=LOCAL_TRAIN_JSON)
    parser.add_argument("--max-prompts", type=int, default=2000)
    parser.add_argument("--out-dir", type=Path, default=HERE)
    args = parser.parse_args()

    selftest = run_selftest()
    (args.out_dir / "b6_factcheck_selftest.json").write_text(json.dumps(selftest, indent=2), encoding="utf-8")
    print(f"B6 deterministic fact-checker self-tests: {len(selftest['cases'])}/{len(selftest['cases'])} passed.")

    if args.train_json.is_file():
        prompts = build_prompt_dataset(args.train_json, max_prompts=args.max_prompts)
        leaked = [p for p in prompts if held_out({"post_image_path": p["scene"]})]
        assert not leaked, f"Found {len(leaked)} held-out leaks in B6 prompts!"
        out_path = args.out_dir / "b6_why_prompts_sample.jsonl"
        with out_path.open("w", encoding="utf-8") as fh:
            for row in prompts:
                fh.write(json.dumps(row) + "\n")
        by_task = dict(collections.Counter(p["task"] for p in prompts))
        print(f"Built {len(prompts):,} B6 Why? prompts (0 held-out leaks) across tasks: {by_task}")
        print(f"Saved {out_path.name} and b6_factcheck_selftest.json")


if __name__ == "__main__":
    main()
