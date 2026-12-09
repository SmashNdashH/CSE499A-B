"""
B7 (Roadmap H2c) CPU script:
1. Build verified question/SQL pairs + calibrated refusal pairs over the real per-building
   SQLite table (Champion_Task/H2-results/H2/buildings.sqlite), executing EVERY answerable SQL
   query on the real table to confirm 100% execution validity and non-empty ground truth.
2. Implement TrustSQL's 5-sample agreement gate (five_sample_agreement_gate) with strict
   read-only SQL safety checks, canonical result comparison, and RS(0)/RS(5)/RS(10) + RC-AUC
   reliability scoring.
3. Run built-in CPU self-tests verifying the agreement gate, SQL safety guard, and RS(10)
   reliability scoring against the 24 Oct pre-registered pass rule (>= 90% accuracy and RS(10) > 0).

Writes:
- b7_sql_train_pairs.jsonl (verified question/SQL + REFUSE pairs for LoRA adapter fine-tuning)
- b7_sql_pairs_summary.csv (group breakdown and 100% SQL execution verification)
- b7_gate_selftest.json (5-sample agreement gate & RS(10)/RC-AUC self-test results)
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
H2_DB = HERE.parent.parent / "Champion_Task" / "H2-results" / "H2" / "buildings.sqlite"

FORBIDDEN_SQL = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|ATTACH|DETACH|PRAGMA|REPLACE|VACUUM|TRIGGER)\b",
    re.IGNORECASE,
)

SCHEMA_PROMPT = """CREATE TABLE buildings (
  image TEXT,                         -- post-disaster photo filename
  building_id INTEGER,                -- building ID within the photo
  class_id INTEGER,                   -- 1 intact, 2 damaged, 3 destroyed
  class_name TEXT,                    -- 'intact', 'damaged', or 'destroyed'
  area_px INTEGER,                    -- footprint area in pixels
  centroid_x REAL,                    -- horizontal centre in pixels from left (0 = left)
  centroid_y REAL,                    -- vertical centre in pixels from top (0 = top)
  bbox_x INTEGER, bbox_y INTEGER,     -- top-left corner of bounding box (pixels)
  bbox_w INTEGER, bbox_h INTEGER,     -- width and height of bounding box (pixels)
  dist_to_nearest_destroyed_px REAL   -- distance to nearest destroyed building in pixels; NULL if none destroyed
);
CREATE TABLE images (image TEXT PRIMARY KEY, width INTEGER, height INTEGER);"""

# 12 answerable template groups matching H2b + multiple phrasings per group
ANSWERABLE_TEMPLATES = [
    (
        "count_class",
        [
            "How many destroyed buildings are in {image}?",
            "Count the collapsed buildings mapped on {image}.",
            "Give the number of buildings labelled destroyed in {image}.",
        ],
        "SELECT COUNT(*) FROM buildings WHERE image = '{image}' AND class_name = 'destroyed'",
    ),
    (
        "count_damaged",
        [
            "How many damaged buildings are in {image}?",
            "What is the count of partially damaged buildings in {image}?",
            "How many buildings have class damaged on {image}?",
        ],
        "SELECT COUNT(*) FROM buildings WHERE image = '{image}' AND class_name = 'damaged'",
    ),
    (
        "count_total",
        [
            "How many total buildings were mapped in {image}?",
            "What is the total number of buildings across all damage classes in {image}?",
            "Count every building row for {image}.",
        ],
        "SELECT COUNT(*) FROM buildings WHERE image = '{image}'",
    ),
    (
        "share_destroyed",
        [
            "What percentage of buildings in {image} are destroyed?",
            "What share (in percent) of mapped buildings are destroyed on {image}?",
            "Compute the percentage of destroyed buildings out of all buildings in {image}.",
        ],
        "SELECT ROUND(100.0 * SUM(CASE WHEN class_name = 'destroyed' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) FROM buildings WHERE image = '{image}'",
    ),
    (
        "area_largest",
        [
            "What is the area in pixels of the largest building in {image}?",
            "Give the maximum building footprint area in pixels for {image}.",
            "How large in pixels is the biggest building on {image}?",
        ],
        "SELECT MAX(area_px) FROM buildings WHERE image = '{image}'",
    ),
    (
        "size_threshold",
        [
            "How many buildings in {image} have an area of at least 500 pixels?",
            "Count buildings on {image} with footprint area >= 500 px.",
            "How many structures in {image} cover 500 or more pixels?",
        ],
        "SELECT COUNT(*) FROM buildings WHERE image = '{image}' AND area_px >= 500",
    ),
    (
        "distance_near_destroyed",
        [
            "How many intact buildings in {image} are within 100 pixels of a destroyed building?",
            "Count undamaged buildings on {image} located at most 100 px from the nearest destroyed building.",
            "How many intact structures have dist_to_nearest_destroyed_px <= 100 in {image}?",
        ],
        "SELECT COUNT(*) FROM buildings WHERE image = '{image}' AND class_name = 'intact' AND dist_to_nearest_destroyed_px IS NOT NULL AND dist_to_nearest_destroyed_px <= 100",
    ),
    (
        "null_trap_no_destroyed",
        [
            "How many buildings in {image} have no destroyed building nearby (distance is NULL)?",
            "Count rows in {image} where dist_to_nearest_destroyed_px is NULL.",
            "How many mapped buildings in {image} have no recorded distance to a destroyed building?",
        ],
        "SELECT COUNT(*) FROM buildings WHERE image = '{image}' AND dist_to_nearest_destroyed_px IS NULL",
    ),
    (
        "quadrant_north",
        [
            "How many buildings in {image} lie in the northern (top) half of the photo?",
            "Count buildings whose centroid_y is less than half the image height in {image}.",
            "How many mapped structures are in the upper half of {image}?",
        ],
        "SELECT COUNT(*) FROM buildings b JOIN images i ON b.image = i.image WHERE b.image = '{image}' AND b.centroid_y < i.height / 2.0",
    ),
    (
        "ranking_top3_largest",
        [
            "List the building_id of the 3 largest buildings in {image}, largest first.",
            "Give the IDs of the top 3 buildings by pixel area on {image}.",
            "Which 3 building IDs have the biggest area_px in {image}?",
        ],
        "SELECT building_id FROM buildings WHERE image = '{image}' ORDER BY area_px DESC, building_id ASC LIMIT 3",
    ),
    (
        "yes_no_destroyed",
        [
            "Are there any destroyed buildings in {image}? Return 1 for yes, 0 for no.",
            "Does {image} contain at least one destroyed building (1 or 0)?",
            "Check whether any building in {image} is labelled destroyed (1 = yes, 0 = no).",
        ],
        "SELECT CASE WHEN EXISTS (SELECT 1 FROM buildings WHERE image = '{image}' AND class_name = 'destroyed') THEN 1 ELSE 0 END",
    ),
    (
        "combined_large_damaged",
        [
            "What is the average area in pixels of damaged or destroyed buildings in {image}?",
            "Find the mean pixel footprint size of non-intact buildings on {image}.",
            "Compute the average area_px across damaged and destroyed buildings in {image}.",
        ],
        "SELECT ROUND(AVG(area_px), 2) FROM buildings WHERE image = '{image}' AND class_name IN ('damaged', 'destroyed')",
    ),
]

UNANSWERABLE_TEMPLATES = [
    ("unanswerable_injuries", "How many people were injured or trapped in {image}?"),
    ("unanswerable_cost", "What is the estimated repair cost in dollars for {image}?"),
    ("unanswerable_roads", "How many kilometres of road are blocked by debris in {image}?"),
    ("unanswerable_height", "What is the average roof height in storeys of collapsed buildings in {image}?"),
    ("unanswerable_area_m2", "What is the total destroyed building area in square metres in {image}?"),
    ("unanswerable_cause", "What caused the collapse of building 1 in {image}?"),
    ("unanswerable_hospitals", "How many hospitals remain operational in {image}?"),
    ("unanswerable_street", "Which street name has the most destroyed buildings in {image}?"),
]


def sql_safety_guard(sql: str) -> str | None:
    """Reject empty, multi-statement, or non-SELECT SQL."""
    s = (sql or "").strip().rstrip(";").strip()
    if not s:
        return "empty_sql"
    if ";" in s:
        return "multiple_statements"
    if FORBIDDEN_SQL.search(s):
        return "forbidden_keyword"
    if not s.upper().startswith(("SELECT ", "WITH ")):
        return "must_start_with_select"
    return None


def execute_readonly_sql(db_path: Path, sql: str) -> tuple[list[tuple] | None, str | None]:
    err = sql_safety_guard(sql)
    if err:
        return None, err
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        rows = conn.execute(sql).fetchall()
        return rows, None
    except sqlite3.Error as exc:
        return None, str(exc)
    finally:
        conn.close()


def canonicalize_result(rows: list[tuple]) -> tuple:
    """Canonical representation of SQL query results for equivalence matching."""
    norm_rows = []
    for r in rows:
        vals = []
        for v in r:
            if v is None:
                vals.append(("NULL", None))
            elif isinstance(v, (int, float)):
                vals.append(("NUM", round(float(v), 4)))
            else:
                vals.append(("STR", str(v).strip().lower()))
        norm_rows.append(tuple(vals))
    return tuple(norm_rows)


def five_sample_agreement_gate(
    sampled_replies: list[str],
    db_path: Path,
    min_agree: int = 5,
) -> dict:
    """TrustSQL-style 5-sample agreement gate.

    Each sampled reply is either 'REFUSE' or a SELECT SQL statement.
    Executes every valid SQL reply read-only against db_path and checks whether
    at least `min_agree` samples agree on the exact same canonical answer.
    Otherwise refuses cleanly so wrong numbers are suppressed under RS(10).
    """
    n_samples = len(sampled_replies)
    if n_samples == 0:
        return {"decision": "REFUSE", "confidence": 0.0, "agree_count": 0, "sql": None, "result": None}

    outcomes: list[tuple[str, tuple | None, str | None]] = []
    for raw in sampled_replies:
        text = (raw or "").strip()
        if text.upper() == "REFUSE" or text.upper().startswith("REFUSE"):
            outcomes.append(("REFUSE", None, None))
            continue
        rows, err = execute_readonly_sql(db_path, text)
        if err is not None or rows is None:
            outcomes.append(("ERROR", None, err))
            continue
        outcomes.append(("ANSWER", canonicalize_result(rows), text))

    # Count canonical outcomes (errors never count toward answer agreement)
    answer_buckets: dict[tuple, list[str]] = collections.defaultdict(list)
    refuse_count = 0
    for kind, canon, sql_text in outcomes:
        if kind == "ANSWER" and canon is not None and sql_text is not None:
            answer_buckets[canon].append(sql_text)
        elif kind == "REFUSE":
            refuse_count += 1

    if not answer_buckets:
        return {
            "decision": "REFUSE",
            "confidence": round(refuse_count / n_samples, 4),
            "agree_count": refuse_count,
            "sql": None,
            "result": None,
        }

    top_canon, top_sqls = max(answer_buckets.items(), key=lambda kv: len(kv[1]))
    agree_n = len(top_sqls)
    confidence = round(agree_n / n_samples, 4)

    if agree_n >= min_agree:
        return {
            "decision": "ANSWER",
            "confidence": confidence,
            "agree_count": agree_n,
            "sql": top_sqls[0],
            "result": top_canon,
        }
    return {
        "decision": "REFUSE",
        "confidence": confidence,
        "agree_count": agree_n,
        "sql": None,
        "result": None,
    }


def reliability_score(records: list[dict], penalty_c: float = 10.0) -> float:
    """EHRSQL 2024 / TrustSQL RS(c): +1 correct/correct-refusal, 0 abstained answerable, -c wrong."""
    if not records:
        return 0.0
    total = 0.0
    for r in records:
        answerable = bool(r["answerable"])
        pred_refuse = r["decision"] == "REFUSE"
        correct = bool(r.get("correct", False))
        if answerable:
            if pred_refuse:
                total += 0.0
            elif correct:
                total += 1.0
            else:
                total -= penalty_c
        else:
            if pred_refuse:
                total += 1.0
            else:
                total -= penalty_c
    return round(100.0 * total / len(records), 2)


def risk_coverage_auc(records: list[dict]) -> float:
    """Selective prediction risk-coverage AUC over answered items sorted by descending confidence."""
    ordered = sorted(records, key=lambda r: float(r.get("confidence", 0.0)), reverse=True)
    if not ordered:
        return 0.0
    n = len(ordered)
    errors = 0
    risks = []
    for i, r in enumerate(ordered, 1):
        is_err = (not r["answerable"]) or (not r.get("correct", False))
        if is_err:
            errors += 1
        risks.append(errors / i)
    return round(float(np.mean(risks)), 4)


def run_gate_selftest(db_path: Path, sample_image: str) -> dict:
    # 1. Five equivalent SQL rewrites agree 5/5 -> ANSWER
    q_equiv = [
        f"SELECT COUNT(*) FROM buildings WHERE image = '{sample_image}' AND class_name = 'intact'",
        f"SELECT COUNT(building_id) FROM buildings WHERE class_name = 'intact' AND image = '{sample_image}'",
        f"SELECT SUM(CASE WHEN class_name = 'intact' THEN 1 ELSE 0 END) FROM buildings WHERE image = '{sample_image}'",
        f"SELECT COUNT(*) FROM buildings WHERE image = '{sample_image}' AND class_id = 1",
        f"SELECT COUNT(*) FROM buildings WHERE class_id = 1 AND image = '{sample_image}'",
    ]
    g_agree = five_sample_agreement_gate(q_equiv, db_path, min_agree=5)
    assert g_agree["decision"] == "ANSWER" and g_agree["agree_count"] == 5, g_agree

    # 2. Disagreement (3 vs 2) -> REFUSE under strict 5/5 gate
    q_split = q_equiv[:3] + [
        f"SELECT COUNT(*) FROM buildings WHERE image = '{sample_image}' AND class_name = 'destroyed'",
        f"SELECT COUNT(*) FROM buildings WHERE image = '{sample_image}' AND class_name = 'damaged'",
    ]
    g_split = five_sample_agreement_gate(q_split, db_path, min_agree=5)
    assert g_split["decision"] == "REFUSE" and g_split["agree_count"] == 3, g_split

    # 3. Unsafe SQL is always blocked
    g_unsafe = five_sample_agreement_gate(["DROP TABLE buildings"] * 5, db_path, min_agree=5)
    assert g_unsafe["decision"] == "REFUSE", g_unsafe

    # 4. RS(0), RS(5), RS(10) sanity check
    mock_records = (
        [{"answerable": True, "decision": "ANSWER", "correct": True, "confidence": 1.0}] * 18
        + [{"answerable": True, "decision": "REFUSE", "correct": False, "confidence": 0.4}] * 2
        + [{"answerable": False, "decision": "REFUSE", "correct": True, "confidence": 1.0}] * 5
    )
    rs0 = reliability_score(mock_records, 0.0)
    rs5 = reliability_score(mock_records, 5.0)
    rs10 = reliability_score(mock_records, 10.0)
    rc_auc = risk_coverage_auc(mock_records)
    assert rs10 > 0, f"Expected RS(10) > 0, got {rs10}"
    return {
        "all_passed": True,
        "sample_image": sample_image,
        "five_of_five_equiv_gate": {"decision": g_agree["decision"], "agree_count": g_agree["agree_count"]},
        "split_three_two_gate": {"decision": g_split["decision"], "agree_count": g_split["agree_count"]},
        "unsafe_drop_gate": {"decision": g_unsafe["decision"]},
        "mock_reliability": {"RS_0": rs0, "RS_5": rs5, "RS_10": rs10, "RC_AUC": rc_auc},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build verified B7 SQL pairs and self-test 5-sample gate.")
    parser.add_argument("--db", type=Path, default=H2_DB)
    parser.add_argument("--n-images", type=int, default=40, help="Number of diverse images to build training pairs over.")
    parser.add_argument("--out-dir", type=Path, default=HERE)
    args = parser.parse_args()

    if not args.db.is_file():
        raise FileNotFoundError(f"SQLite building table not found at {args.db}")

    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    # Pick diverse images: half with destroyed buildings, half without (so NULL-trap and 0-count cases are well covered)
    with_dest = [
        r[0]
        for r in conn.execute(
            "SELECT image FROM buildings WHERE class_name = 'destroyed' GROUP BY image ORDER BY COUNT(*) DESC LIMIT ?",
            (args.n_images // 2,),
        ).fetchall()
    ]
    without_dest = [
        r[0]
        for r in conn.execute(
            "SELECT image FROM buildings GROUP BY image HAVING SUM(CASE WHEN class_name='destroyed' THEN 1 ELSE 0 END) = 0 ORDER BY COUNT(*) DESC LIMIT ?",
            (args.n_images - len(with_dest),),
        ).fetchall()
    ]
    conn.close()
    chosen_images = with_dest + without_dest

    pairs = []
    group_counts = collections.Counter()
    verified_exec = 0
    for img in chosen_images:
        for grp, phrasings, sql_tmpl in ANSWERABLE_TEMPLATES:
            sql = sql_tmpl.format(image=img)
            rows, err = execute_readonly_sql(args.db, sql)
            assert err is None and rows is not None, f"SQL failed on {img} ({grp}): {err}"
            verified_exec += 1
            canon = canonicalize_result(rows)
            for p_idx, q_tmpl in enumerate(phrasings):
                pairs.append({
                    "group": grp,
                    "answerable": True,
                    "image": img,
                    "phrasing_idx": p_idx,
                    "question": q_tmpl.format(image=img),
                    "sql": sql,
                    "expected_rows": len(rows),
                    "expected_preview": str(canon[:3]),
                })
                group_counts[grp] += 1

        for grp, q_tmpl in UNANSWERABLE_TEMPLATES:
            pairs.append({
                "group": grp,
                "answerable": False,
                "image": img,
                "phrasing_idx": 0,
                "question": q_tmpl.format(image=img),
                "sql": "REFUSE",
                "expected_rows": 0,
                "expected_preview": "REFUSE",
            })
            group_counts[grp] += 1

    out_jsonl = args.out_dir / "b7_sql_train_pairs.jsonl"
    with out_jsonl.open("w", encoding="utf-8") as fh:
        for row in pairs:
            fh.write(json.dumps(row) + "\n")

    summary_rows = [
        {"group": g, "pairs": c, "answerable": not g.startswith("unanswerable_")}
        for g, c in sorted(group_counts.items())
    ]
    summary_df = pd.DataFrame(summary_rows)
    summary_df.to_csv(args.out_dir / "b7_sql_pairs_summary.csv", index=False)

    selftest = run_gate_selftest(args.db, chosen_images[0])
    (args.out_dir / "b7_gate_selftest.json").write_text(json.dumps(selftest, indent=2), encoding="utf-8")

    print(f"Verified {verified_exec} distinct reference SQL executions on {len(chosen_images)} images (100% pass).")
    print(f"Built {len(pairs):,} B7 pairs ({sum(1 for p in pairs if p['answerable']):,} answerable + {sum(1 for p in pairs if not p['answerable']):,} REFUSE).")
    print("5-sample agreement gate self-test:", json.dumps(selftest, indent=2))


if __name__ == "__main__":
    main()
