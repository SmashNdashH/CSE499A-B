"""
Background report job manager for the local helper (Future Work A7).

Handles POST /report and GET /report/<job_id>:
- Writes one scene folder in disasteller_offline format under helper/tmp/jobs/<job_id>/
  (c4_scenes/buildings_c4_scenes.sqlite, hotspots_c4_scenes.json, scenes.json, and
  Disaster_image/Local_image/1_before_... + 2_after_...).
- Enforces ONE heavy job at a time via the helper's shared lock.
- Frees heavy models (SAM 3, graders, 3B server) before starting the 7B report writer,
  and stops the 7B server on exit.
- Persists resumable state (status, progress "report N of 6", reports, number checks)
  atomically to helper/tmp/jobs/<job_id>/state.json so the page can close and reopen
  or the helper can restart without losing completed job state.
- Runs Offline_RAG_KR2/disasteller_offline/number_check.py on every generated report.
- Falls back cleanly to a deterministic code-written summary labelled as such when the
  7B GGUF files or flow-venv are missing.
"""

from __future__ import annotations

import gc
import importlib.util
import json
import os
import re
import shutil
import sqlite3
import subprocess
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from PIL import Image

REPORT_FILES = [
    "Expert_team_report.txt",
    "Alerts_team_report_for_social_media.txt",
    "Emergency_team_report.txt",
    "Emergency_service_human_resource_allocation.txt",
    "Public_community_report.txt",
    "Reconstruction_plan.txt",
]

REPORT_TITLES = {
    "Expert_team_report.txt": "Expert Team Summary (Code-Written Fallback)",
    "Alerts_team_report_for_social_media.txt": "Alerts Team Summary (Code-Written Fallback)",
    "Emergency_team_report.txt": "Emergency Service Summary (Code-Written Fallback)",
    "Emergency_service_human_resource_allocation.txt": "Human Resource Summary (Code-Written Fallback)",
    "Public_community_report.txt": "Public Community Summary (Code-Written Fallback)",
    "Reconstruction_plan.txt": "Reconstruction Summary (Code-Written Fallback)",
}

CLASS_ID_TO_NAME = {1: "intact", 2: "damaged", 3: "destroyed"}
CLASS_NAME_TO_ID = {"intact": 1, "damaged": 2, "destroyed": 3}

SAFE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{4,64}$")
SAFE_NAME_RE = re.compile(r"[^A-Za-z0-9._-]+")


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sanitize_filename(name: str, fallback: str) -> str:
    base = Path(name or "").name
    cleaned = SAFE_NAME_RE.sub("_", base).strip("._")
    if not cleaned:
        cleaned = fallback
    if not cleaned.lower().endswith((".png", ".jpg", ".jpeg")):
        cleaned += ".png"
    return cleaned


def load_number_check_module(disasteller_dir: Path | None = None):
    """Import Offline_RAG_KR2/disasteller_offline/number_check.py without modifying it."""
    candidates = []
    if disasteller_dir is not None:
        candidates.append(Path(disasteller_dir) / "number_check.py")
    here = Path(__file__).resolve().parent
    candidates.append(here.parent.parent / "Offline_RAG_KR2" / "disasteller_offline" / "number_check.py")
    for path in candidates:
        if path.is_file():
            spec = importlib.util.spec_from_file_location("aftermap_number_check", str(path))
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                return mod
    raise FileNotFoundError(
        "Could not locate Offline_RAG_KR2/disasteller_offline/number_check.py."
    )


def build_damage_facts_text(scene_name: str, info: dict, counts: dict, hotspots: dict) -> str:
    """Build the exact damage facts block read by fixed_flow_c4.py and number_check.py."""
    many = "buildings" if info["kind"] == "outline" else "damage patches"
    total = int(counts["total"])

    def share(n: int) -> str:
        pct = round(100 * n / total) if total else 0
        return f"{n} of {total} {many} ({pct}%)"

    lines = [
        "=== Facts: damage facts for the photo pair (from the system's damage model; estimates) ===",
        f"Photo pair: {info['before_image']} (before) and {scene_name} (after), "
        f"{info['event'].replace('_', ' ')} ({info['disaster']}); "
        f"each photo is {info['width']} x {info['height']} pixels.",
        f"Damage map: {info['method']}, the system's damage model. Everything below is the model's estimate, "
        "to be checked on the ground. Positions are in pixels from the photo's top-left corner.",
    ]
    if info["kind"] == "patch":
        lines.append(
            "On this photo the model counts connected damage patches, not single buildings: one patch can "
            "hold several touching buildings, so the counts below are of damage patches."
        )
    lines += [
        f"Estimated {many} by damage state (each percentage is a share of the {many} in the table, not of the "
        "photo's area):",
        f"- intact: {share(int(counts['intact']))}",
        f"- damaged: {share(int(counts['damaged']))}",
        f"- destroyed: {share(int(counts['destroyed']))}",
        f"- all {many} in the table: {total}",
    ]
    hot = hotspots.get("hot_spots") or []
    safe = hotspots.get("safe_areas") or []
    lines.append(
        "Hot spots (where the estimated damage is densest; hot spot 1 is the strongest):"
        if hot
        else "Hot spots: none (no zone of dense estimated damage)."
    )
    for h in hot:
        px = h.get("point_xy") or [0, 0]
        lines.append(
            f"- hot spot {h['rank']}: around ({int(px[0])}, {int(px[1])}), the {h.get('where', 'photo')} of the "
            f"photo; zone of {int(h.get('area_px', 0))} pixels"
        )
    lines.append(
        "Safe areas (open ground farthest from the estimated damage):"
        if safe
        else "Safe areas: none found."
    )
    for a in safe:
        xy = a.get("xy") or [0, 0]
        lines.append(
            f"- safe area {a['rank']}: around ({int(xy[0])}, {int(xy[1])}), the {a.get('where', 'photo')} of the "
            f"photo; {int(a.get('distance_px', 0))} pixels from the nearest estimated damage"
        )
    return "\n".join(lines)


def run_number_check_on_report(
    report_text: str,
    facts_block: str,
    number_check_mod=None,
    disasteller_dir: Path | None = None,
) -> dict:
    """Run DisasTeller's rule-v2 number check on one report and return structured counts."""
    nc = number_check_mod or load_number_check_module(disasteller_dir)
    fact_text, passage_text = nc.sources_of(facts_block)
    known = nc.known(fact_text, passage_text)
    found = nc.check(report_text, known, version=2)
    wrong = [n for n in found if n["verdict"] == "wrong"]
    unsourced = [n for n in found if n["verdict"] == "unsourced"]
    misused = [n for n in found if n["verdict"] == "misused"]
    flagged = [
        {"token": n["token"], "kind": n["kind"], "verdict": n["verdict"], "sentence": n["sentence"]}
        for n in found
        if n["verdict"] != "ok"
    ]
    return {
        "checked": len(found),
        "wrong": len(wrong),
        "unsourced": len(unsourced),
        "misused": len(misused),
        "passed": len(flagged) == 0,
        "flagged": flagged,
    }


def _normalize_building_row(row: dict, idx: int, scene_name: str, default_kind: str) -> tuple:
    bid = int(row.get("building_id", row.get("id", idx + 1)))
    if "class_id" in row and row["class_id"] is not None:
        cid = int(row["class_id"])
        cname = str(row.get("class_name") or CLASS_ID_TO_NAME.get(cid, "intact")).lower()
    else:
        cname = str(row.get("class_name", "intact")).lower()
        cid = CLASS_NAME_TO_ID.get(cname, 1)
    if cid not in (1, 2, 3):
        raise ValueError(f"Building {bid} has invalid class_id {cid}; expected 1, 2 or 3.")
    cname = CLASS_ID_TO_NAME[cid]
    area = int(row.get("area_px", 0))
    cx = float(row.get("centroid_x", 0.0))
    cy = float(row.get("centroid_y", 0.0))
    bx = int(row.get("bbox_x", int(round(cx))))
    by = int(row.get("bbox_y", int(round(cy))))
    bw = int(row.get("bbox_w", 0))
    bh = int(row.get("bbox_h", 0))
    dist = row.get("dist_to_nearest_destroyed_px")
    dist_val = None if dist is None else float(dist)
    kind = str(row.get("kind") or default_kind)
    return (scene_name, bid, cid, cname, area, cx, cy, bx, by, bw, bh, dist_val, kind)


def write_scene_folder(
    job_dir: Path,
    pre_rgb,
    post_rgb,
    buildings: list[dict],
    hotspots: dict,
    scene_name: str,
    before_name: str,
    event: str = "uploaded_scene",
    disaster: str = "disaster",
    source: str = "other",
    kind: str = "outline",
    method: str = "find-then-grade",
) -> dict:
    """Create a complete disasteller_offline scene folder under job_dir/scene/."""
    if not isinstance(buildings, list):
        raise ValueError("'buildings' must be a JSON list of building rows.")
    if not isinstance(hotspots, dict):
        raise ValueError("'hotspots' must be a JSON object with 'hot_spots' and 'safe_areas'.")

    h, w = int(post_rgb.shape[0]), int(post_rgb.shape[1])
    scene_root = job_dir / "scene"
    c4_dir = scene_root / "c4_scenes"
    local_img_dir = scene_root / "Disaster_image" / "Local_image"
    c4_dir.mkdir(parents=True, exist_ok=True)
    local_img_dir.mkdir(parents=True, exist_ok=True)

    # Save before and after photos with the exact prefixes fixed_flow_c4.py expects
    Image.fromarray(pre_rgb).save(local_img_dir / f"1_before_{before_name}", format="PNG")
    Image.fromarray(post_rgb).save(local_img_dir / f"2_after_{scene_name}", format="PNG")

    # Build buildings_c4_scenes.sqlite matching E7 step 3 / make_c4_scenes.py schema
    db_path = c4_dir / "buildings_c4_scenes.sqlite"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute(
            """CREATE TABLE buildings (
                image TEXT,
                building_id INTEGER,
                class_id INTEGER,
                class_name TEXT,
                area_px INTEGER,
                centroid_x REAL,
                centroid_y REAL,
                bbox_x INTEGER,
                bbox_y INTEGER,
                bbox_w INTEGER,
                bbox_h INTEGER,
                dist_to_nearest_destroyed_px REAL,
                kind TEXT,
                PRIMARY KEY (image, building_id)
            )"""
        )
        conn.execute(
            "CREATE TABLE images (image TEXT PRIMARY KEY, width INTEGER, height INTEGER, source TEXT, method TEXT)"
        )
        conn.execute("CREATE INDEX idx_buildings_class ON buildings (image, class_name)")
        conn.execute(
            "INSERT INTO images VALUES (?, ?, ?, ?, ?)",
            (scene_name, w, h, source, method),
        )
        normalized = [_normalize_building_row(r, i, scene_name, kind) for i, r in enumerate(buildings)]
        if normalized:
            conn.executemany(
                "INSERT INTO buildings VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                normalized,
            )
        conn.commit()
    finally:
        conn.close()

    counts = {"intact": 0, "damaged": 0, "destroyed": 0}
    for row in normalized:
        counts[row[3]] += 1
    counts["total"] = counts["intact"] + counts["damaged"] + counts["destroyed"]

    # Normalize hotspots record matching hotspots_c4_scenes.json
    hot_list = []
    for idx, hs in enumerate(hotspots.get("hot_spots") or [], 1):
        pt = hs.get("point_xy") or [0, 0]
        hot_list.append({
            "rank": int(hs.get("rank", idx)),
            "point_xy": [int(round(pt[0])), int(round(pt[1]))],
            "area_px": int(round(hs.get("area_px", 0))),
            "where": str(hs.get("where", "photo")),
            "peak": float(hs.get("peak", 0.0)),
        })
    safe_list = []
    for idx, sa in enumerate(hotspots.get("safe_areas") or [], 1):
        xy = sa.get("xy") or [0, 0]
        safe_list.append({
            "rank": int(sa.get("rank", idx)),
            "xy": [int(round(xy[0])), int(round(xy[1]))],
            "distance_px": int(round(sa.get("distance_px", 0))),
            "where": str(sa.get("where", "photo")),
        })

    hotspot_record = {
        "image": scene_name,
        "event": event,
        "source": source,
        "method": method,
        "hot_spots": hot_list,
        "safe_areas": safe_list,
    }
    (c4_dir / "hotspots_c4_scenes.json").write_text(
        json.dumps([hotspot_record], indent=1), encoding="utf-8"
    )

    scene_info = {
        "before_image": before_name,
        "event": event,
        "disaster": disaster,
        "source": source,
        "kind": kind,
        "method": method,
        "width": w,
        "height": h,
    }
    (c4_dir / "scenes.json").write_text(
        json.dumps({scene_name: scene_info}, indent=1), encoding="utf-8"
    )

    damage_facts = build_damage_facts_text(scene_name, scene_info, counts, hotspot_record)
    (job_dir / "damage_facts.txt").write_text(damage_facts, encoding="utf-8")

    return {
        "scene_root": scene_root,
        "scene_info": scene_info,
        "counts": counts,
        "hotspots": hotspot_record,
        "damage_facts": damage_facts,
    }


def build_code_written_reports(
    scene_name: str,
    scene_info: dict,
    counts: dict,
    hotspots: dict,
    fallback_reason: str,
) -> dict[str, str]:
    """Generate clearly labelled deterministic code-written summaries for all 6 report slots.

    Every number comes straight from the building table and hot spots so the number
    checker passes with 0 wrong, 0 unsourced, and 0 misused figures.
    """
    many = "buildings" if scene_info["kind"] == "outline" else "damage patches"
    total = int(counts["total"])
    intact = int(counts["intact"])
    damaged = int(counts["damaged"])
    destroyed = int(counts["destroyed"])
    pct_intact = round(100 * intact / total) if total else 0
    pct_damaged = round(100 * damaged / total) if total else 0
    pct_destroyed = round(100 * destroyed / total) if total else 0

    hot_lines = []
    for h in hotspots.get("hot_spots") or []:
        x, y = h["point_xy"]
        hot_lines.append(
            f"- Hot spot {h['rank']}: around ({x}, {y}), the {h['where']} of the photo, "
            f"zone of {h['area_px']} pixels."
        )
    if not hot_lines:
        hot_lines.append("- Hot spots: none found by the damage map.")

    safe_lines = []
    for a in hotspots.get("safe_areas") or []:
        x, y = a["xy"]
        safe_lines.append(
            f"- Safe area {a['rank']}: around ({x}, {y}), the {a['where']} of the photo, "
            f"{a['distance_px']} pixels from the nearest estimated damage."
        )
    if not safe_lines:
        safe_lines.append("- Safe areas: none found by the damage map.")

    header = (
        "Mode: offline, code-written summary (7B report writer not installed)\n\n"
        f"Note: {fallback_reason} Every number below is copied directly from the building table "
        "and hot spots by code; no language model generated this text.\n"
    )
    overview_block = (
        f"Scene: {scene_info['event'].replace('_', ' ')} ({scene_info['disaster']}), "
        f"{scene_info['width']} x {scene_info['height']} pixels, mapped by {scene_info['method']}.\n"
        f"Estimated {many}: {total} total, with {intact} intact ({pct_intact}%), "
        f"{damaged} damaged ({pct_damaged}%), and {destroyed} destroyed ({pct_destroyed}%). "
        "All counts and locations are model estimates to be checked on the ground."
    )
    grades_block = (
        f"- Destroyed {many}: {destroyed} (EMS-98 Grade 5).\n"
        f"- Damaged {many}: {damaged} (EMS-98 Grades 2 to 4).\n"
        f"- Intact {many}: {intact} (at most EMS-98 Grade 1)."
    )

    sections_by_file = {
        "Expert_team_report.txt": (
            f"## Overview\n{overview_block}\n\n"
            f"## Disaster grade of each location\n{grades_block}\n\n"
            f"## Hot spots and safe areas\n" + "\n".join(hot_lines + safe_lines)
        ),
        "Alerts_team_report_for_social_media.txt": (
            f"## Danger area alert\n{overview_block}\n" + "\n".join(hot_lines) + "\n\n"
            "## Advisory\nLocations are model estimates in image pixels. Contact details and live "
            "evacuation orders are not available offline."
        ),
        "Emergency_team_report.txt": (
            f"## Priority zones\n" + "\n".join(hot_lines) + "\n\n"
            f"## Open areas farthest from mapped damage\n" + "\n".join(safe_lines) + "\n\n"
            "## Shelter and hospital counts\nStaff, shelter, and hospital capacity numbers are "
            "not available offline. Verify ground access before staging."
        ),
        "Emergency_service_human_resource_allocation.txt": (
            f"## Damage overview\n{overview_block}\n\n"
            f"## Priority search zones\n" + "\n".join(hot_lines) + "\n\n"
            "## Personnel and team counts\nExact staff, rescue team, vehicle, and supply counts "
            "are not available offline."
        ),
        "Public_community_report.txt": (
            f"## Current situation\n{overview_block}\n\n"
            f"## Areas with densest mapped damage\n" + "\n".join(hot_lines) + "\n\n"
            "## Further help\nLocal hotline numbers, shelter capacities, and official addresses "
            "are not available offline."
        ),
        "Reconstruction_plan.txt": (
            f"## Assessment of damage\n{overview_block}\n\n"
            f"## Grade breakdown\n{grades_block}\n\n"
            "## Funding and materials\nCost, budget, material quantities, and workforce counts "
            "are not available offline."
        ),
    }

    reports: dict[str, str] = {}
    for filename in REPORT_FILES:
        title = REPORT_TITLES[filename]
        reports[filename] = f"{header}\n# {title}\n\n{sections_by_file[filename]}\n"
    return reports


class JobBusyError(RuntimeError):
    """Raised when a report or map/ask job is already running."""


class ReportJobManager:
    """Coordinates single-job background report generation with disk-backed resumable state."""

    def __init__(
        self,
        jobs_dir: Path,
        busy_lock: threading.Lock,
        config: dict,
        here: Path,
        prepare_7b_fn: Callable[[], str],
        cleanup_7b_fn: Callable[[], None],
        flow_runner: Callable[..., dict[str, str]] | None = None,
    ) -> None:
        self.jobs_dir = Path(jobs_dir)
        self.jobs_dir.mkdir(parents=True, exist_ok=True)
        self.busy_lock = busy_lock
        self.config = config
        self.here = Path(here)
        self.prepare_7b_fn = prepare_7b_fn
        self.cleanup_7b_fn = cleanup_7b_fn
        self.flow_runner = flow_runner
        self._state_lock = threading.Lock()
        self._jobs: dict[str, dict[str, Any]] = {}
        self._active_job_id: str | None = None

    def _resolve_path(self, raw: str | None) -> Path | None:
        if not raw:
            return None
        p = Path(raw)
        return p if p.is_absolute() else (self.here / p).resolve()

    def report_flow_paths(self) -> dict[str, Path | None]:
        flow_cfg = self.config.get("report_flow") or {}
        models = self.config.get("models") or {}
        return {
            "llama_server": self._resolve_path(models.get("llama_server")),
            "7b_language": self._resolve_path(models.get("7b_language")),
            "7b_image": self._resolve_path(models.get("7b_image")),
            "flow_python": self._resolve_path(flow_cfg.get("flow_python")),
            "disasteller_dir": self._resolve_path(
                flow_cfg.get("disasteller_dir") or "../../Offline_RAG_KR2/disasteller_offline"
            ),
            "guideline_index_dir": self._resolve_path(
                flow_cfg.get("guideline_index_dir") or "../../Offline_RAG_KR2"
            ),
        }

    def check_7b_available(self) -> tuple[bool, list[str]]:
        paths = self.report_flow_paths()
        missing = []
        for key in ("llama_server", "7b_language", "7b_image", "flow_python", "disasteller_dir"):
            p = paths[key]
            if p is None or not p.exists():
                missing.append(key)
        return len(missing) == 0, missing

    def _state_path(self, job_id: str) -> Path:
        return self.jobs_dir / job_id / "state.json"

    def _save_state(self, state: dict[str, Any]) -> None:
        job_id = state["job_id"]
        path = self._state_path(job_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(state, indent=2), encoding="utf-8")
        os.replace(tmp, path)

    def _update_state(self, job_id: str, **updates: Any) -> dict[str, Any]:
        with self._state_lock:
            state = self._jobs[job_id]
            state.update(updates)
            state["updated_at"] = _utc_now()
            snapshot = json.loads(json.dumps(state))
            self._save_state(snapshot)
            return snapshot

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        if not SAFE_ID_RE.match(job_id or ""):
            return None
        with self._state_lock:
            if job_id in self._jobs:
                return json.loads(json.dumps(self._jobs[job_id]))
        path = self._state_path(job_id)
        if path.is_file():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                # If the helper restarted mid-run, surface cleanly as interrupted/resumable
                if data.get("status") in ("queued", "running"):
                    data["resumed_from_disk"] = True
                return data
            except (OSError, json.JSONDecodeError):
                return None
        return None

    def active_job_summary(self) -> dict[str, Any] | None:
        with self._state_lock:
            jid = self._active_job_id
            if not jid or jid not in self._jobs:
                return None
            st = self._jobs[jid]
            if st["status"] not in ("queued", "running"):
                return None
            return {
                "job_id": st["job_id"],
                "status": st["status"],
                "mode": st["mode"],
                "progress": dict(st["progress"]),
                "scene_name": st["scene_name"],
            }

    def list_jobs(self, limit: int = 20) -> list[dict[str, Any]]:
        """List saved jobs from memory and disk, newest first (read-only phone view)."""
        found: dict[str, dict[str, Any]] = {}
        if self.jobs_dir.is_dir():
            for child in self.jobs_dir.iterdir():
                if not child.is_dir() or not SAFE_ID_RE.match(child.name):
                    continue
                st_file = child / "state.json"
                if st_file.is_file():
                    try:
                        found[child.name] = json.loads(st_file.read_text(encoding="utf-8"))
                    except (OSError, json.JSONDecodeError):
                        pass
        with self._state_lock:
            for jid, st in self._jobs.items():
                found[jid] = json.loads(json.dumps(st))

        items = sorted(found.values(), key=lambda x: x.get("created_at", ""), reverse=True)[:limit]
        return [
            {
                "job_id": it["job_id"],
                "status": it["status"],
                "mode": it["mode"],
                "scene_name": it["scene_name"],
                "progress": it["progress"],
                "created_at": it.get("created_at"),
                "finished_at": it.get("finished_at"),
                "is_code_written_fallback": it.get("is_code_written_fallback", False),
                "number_check_passed": it.get("number_check_passed"),
            }
            for it in items
        ]

    def _run_real_7b_flow(
        self,
        job_dir: Path,
        scene_name: str,
        on_progress: Callable[[int, str], None],
    ) -> dict[str, str]:
        paths = self.report_flow_paths()
        dt_src = paths["disasteller_dir"]
        guideline_dir = paths["guideline_index_dir"]
        flow_python = paths["flow_python"]

        dt_dir = job_dir / "disasteller"
        if dt_dir.exists():
            shutil.rmtree(dt_dir, ignore_errors=True)
        shutil.copytree(
            dt_src,
            dt_dir,
            ignore=shutil.ignore_patterns("__pycache__", "c4_scenes", "t2b_scenes", "Disaster_image"),
        )
        shutil.copytree(job_dir / "scene" / "c4_scenes", dt_dir / "c4_scenes")
        shutil.copytree(job_dir / "scene" / "Disaster_image", dt_dir / "Disaster_image")

        # Register the "c4" flow in the copied run_with_netlog.py, matching build/laptop_reports.py
        netlog = dt_dir / "run_with_netlog.py"
        text = netlog.read_text(encoding="utf-8")
        old = '"fixed": "fixed_flow.py"}'
        if '"c4":' not in text and old in text:
            netlog.write_text(
                text.replace(old, '"fixed": "fixed_flow.py", "c4": "fixed_flow_c4.py"}'),
                encoding="utf-8",
            )

        run_dir = job_dir / "run"
        run_dir.mkdir(parents=True, exist_ok=True)
        on_progress(0, "Starting 7B llama-server")
        base_url = self.prepare_7b_fn()

        env = {k: v for k, v in os.environ.items() if k != "DISASTELLER_ONLINE"}
        env.update(
            LOCAL_LLM_PROVIDER="hosted_vllm",
            LOCAL_LLM_MODEL="disasterm3-7b",
            LOCAL_LLM_BASE_URL=f"{base_url}/v1",
            LOCAL_LLM_CONTEXT="16384",
            GUIDELINE_BACKEND="numpy",
            GUIDELINE_INDEX_DIR=str(guideline_dir),
            HF_HUB_OFFLINE="1",
            TRANSFORMERS_OFFLINE="1",
            CUDA_VISIBLE_DEVICES="",
            PYTHONDONTWRITEBYTECODE="1",
            PYTHONIOENCODING="utf-8",
            PYTHONUNBUFFERED="1",
            DISASTELLER_FLOW="c4",
            C4_SCENE=scene_name,
            LOCAL_LLM_CALL_LOG="llm_calls.jsonl",
            CREWAI_DISABLE_TELEMETRY="true",
            CREWAI_TRACING_ENABLED="false",
            CREWAI_DISABLE_VERSION_CHECK="true",
        )

        completed = 0
        on_progress(0, "Running offline 7B report flow")
        proc = subprocess.Popen(
            [str(flow_python), str(dt_dir / "run_with_netlog.py")],
            cwd=str(run_dir),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        assert proc.stdout is not None
        with open(run_dir / "run_log.txt", "w", encoding="utf-8") as log_f:
            for line in proc.stdout:
                log_f.write(line)
                if "Report finished:" in line:
                    completed = min(len(REPORT_FILES), completed + 1)
                    on_progress(completed, f"Completed {completed} of {len(REPORT_FILES)} reports")
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"Offline report flow exited with code {rc}; see run_log.txt.")

        out_dir = run_dir / "reports" / "offline"
        reports: dict[str, str] = {}
        for filename in REPORT_FILES:
            p = out_dir / filename
            if p.is_file():
                reports[filename] = p.read_text(encoding="utf-8", errors="replace")
        if len(reports) < len(REPORT_FILES):
            missing = [f for f in REPORT_FILES if f not in reports]
            raise RuntimeError(f"Report flow finished without writing: {', '.join(missing)}.")
        return reports

    def start_job(
        self,
        pre_rgb,
        post_rgb,
        buildings: list[dict],
        hotspots: dict,
        scene_name: str | None = None,
        before_name: str | None = None,
        event: str = "uploaded_scene",
        disaster: str = "disaster",
        source: str = "other",
        kind: str = "outline",
        method: str = "find-then-grade",
        requested_mode: str = "auto",
    ) -> dict[str, Any]:
        """Validate scene, acquire single-job lock, write scene folder, launch background job."""
        if not self.busy_lock.acquire(blocking=False):
            raise JobBusyError("The helper is busy with another job.")

        job_id = uuid.uuid4().hex[:12]
        job_dir = self.jobs_dir / job_id
        clean_after = sanitize_filename(scene_name or "", f"scene_{job_id}_post.png")
        clean_before = sanitize_filename(before_name or "", f"scene_{job_id}_pre.png")

        try:
            scene_bundle = write_scene_folder(
                job_dir=job_dir,
                pre_rgb=pre_rgb,
                post_rgb=post_rgb,
                buildings=buildings,
                hotspots=hotspots,
                scene_name=clean_after,
                before_name=clean_before,
                event=event,
                disaster=disaster,
                source=source,
                kind=kind,
                method=method,
            )
        except Exception:
            shutil.rmtree(job_dir, ignore_errors=True)
            self.busy_lock.release()
            raise

        has_7b, missing_parts = self.check_7b_available()
        use_7b = (requested_mode != "fallback") and (self.flow_runner is not None or has_7b)
        fallback_reason = None
        if not use_7b:
            if requested_mode == "fallback":
                fallback_reason = (
                    "Code-written summary requested explicitly. This is a deterministic summary "
                    "from the building table and hot spots, not a 7B language-model report."
                )
            else:
                fallback_reason = (
                    f"7B report writer not ready (missing: {', '.join(missing_parts)}). "
                    "Generated a deterministic code-written summary from the building table and "
                    "hot spots instead."
                )

        now = _utc_now()
        state: dict[str, Any] = {
            "job_id": job_id,
            "status": "queued",
            "mode": "7b" if use_7b else "code_summary",
            "is_code_written_fallback": not use_7b,
            "fallback_reason": fallback_reason,
            "scene_name": clean_after,
            "scene_dir": str(scene_bundle["scene_root"]),
            "progress": {
                "completed": 0,
                "total": len(REPORT_FILES),
                "label": f"report 0 of {len(REPORT_FILES)}",
                "stage": "Scene folder prepared",
            },
            "created_at": now,
            "updated_at": now,
            "finished_at": None,
            "reports": {},
            "number_checks": {},
            "number_check_passed": None,
            "error": None,
        }

        with self._state_lock:
            self._jobs[job_id] = state
            self._active_job_id = job_id
            self._save_state(state)

        thread = threading.Thread(
            target=self._worker,
            args=(job_id, job_dir, clean_after, scene_bundle, use_7b, fallback_reason),
            daemon=True,
            name=f"report-job-{job_id}",
        )
        thread.start()
        return json.loads(json.dumps(state))

    def _worker(
        self,
        job_id: str,
        job_dir: Path,
        scene_name: str,
        scene_bundle: dict,
        use_7b: bool,
        fallback_reason: str | None,
    ) -> None:
        disasteller_dir = self.report_flow_paths()["disasteller_dir"]

        def on_progress(completed: int, stage: str) -> None:
            self._update_state(
                job_id,
                status="running",
                progress={
                    "completed": completed,
                    "total": len(REPORT_FILES),
                    "label": f"report {completed} of {len(REPORT_FILES)}",
                    "stage": stage,
                },
            )

        lock_held = True

        def release_once() -> None:
            nonlocal lock_held
            if lock_held:
                lock_held = False
                with self._state_lock:
                    if self._active_job_id == job_id:
                        self._active_job_id = None
                self.busy_lock.release()

        try:
            on_progress(0, "Freeing earlier heavy models")
            self.cleanup_7b_fn()
            gc.collect()

            if use_7b:
                if self.flow_runner is not None:
                    reports = self.flow_runner(job_dir, scene_name, scene_bundle, on_progress)
                else:
                    reports = self._run_real_7b_flow(job_dir, scene_name, on_progress)
            else:
                reports = build_code_written_reports(
                    scene_name=scene_name,
                    scene_info=scene_bundle["scene_info"],
                    counts=scene_bundle["counts"],
                    hotspots=scene_bundle["hotspots"],
                    fallback_reason=fallback_reason or "Code-written summary fallback.",
                )
                out_dir = job_dir / "run" / "reports" / "offline"
                out_dir.mkdir(parents=True, exist_ok=True)
                for idx, filename in enumerate(REPORT_FILES, 1):
                    (out_dir / filename).write_text(reports[filename], encoding="utf-8")
                    on_progress(idx, f"Wrote code summary {idx} of {len(REPORT_FILES)}")

            # Run number check on every report against the scene's damage facts
            nc_mod = load_number_check_module(disasteller_dir)
            facts_block = scene_bundle["damage_facts"]
            checks: dict[str, dict] = {}
            all_passed = True
            for filename, text in reports.items():
                res = run_number_check_on_report(text, facts_block, number_check_mod=nc_mod)
                checks[filename] = res
                if not res["passed"]:
                    all_passed = False

            # Free models and release single-job lock BEFORE publishing status="done"
            # so a client polling "done" can immediately start the next job without a race 409.
            try:
                self.cleanup_7b_fn()
            except Exception:
                pass
            gc.collect()
            release_once()

            self._update_state(
                job_id,
                status="done",
                finished_at=_utc_now(),
                progress={
                    "completed": len(reports),
                    "total": len(REPORT_FILES),
                    "label": f"report {len(reports)} of {len(REPORT_FILES)}",
                    "stage": "Finished",
                },
                reports=reports,
                number_checks=checks,
                number_check_passed=all_passed,
            )
        except Exception as exc:
            try:
                self.cleanup_7b_fn()
            except Exception:
                pass
            gc.collect()
            release_once()
            self._update_state(
                job_id,
                status="error",
                finished_at=_utc_now(),
                error=str(exc),
                progress={
                    "completed": self._jobs[job_id]["progress"]["completed"],
                    "total": len(REPORT_FILES),
                    "label": self._jobs[job_id]["progress"]["label"],
                    "stage": "Failed",
                },
            )
        finally:
            release_once()
