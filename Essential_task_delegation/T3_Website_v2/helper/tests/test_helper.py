"""
Focused CPU-only test suite for the Aftermap local helper (Future Work A7, A8, A9, A11).

Runs with either unittest or pytest using tiny fixtures and stub models ONLY.
Never loads SAM 3, ResNet graders, Qwen 3B, or Qwen 7B weights.
"""

from __future__ import annotations

import base64
import io
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import threading
import time
import types
import unittest
from pathlib import Path
from unittest import mock

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

HELPER_DIR = Path(__file__).resolve().parent.parent
if str(HELPER_DIR) not in sys.path:
    sys.path.insert(0, str(HELPER_DIR))

import ftg  # noqa: E402
import helper  # noqa: E402
from report_job import REPORT_FILES, ReportJobManager  # noqa: E402
from tiling import (  # noqa: E402
    TILE_OVERLAP,
    TILE_SIZE,
    compute_tiles,
    segment_tiled,
    stitch_class_masks,
)


def make_png_bytes(h: int = 64, w: int = 64, color: tuple[int, int, int] = (40, 80, 120)) -> bytes:
    arr = np.full((h, w, 3), color, dtype=np.uint8)
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    return buf.getvalue()


def make_jpeg_bytes(h: int = 64, w: int = 64, color: tuple[int, int, int] = (90, 50, 30)) -> bytes:
    arr = np.full((h, w, 3), color, dtype=np.uint8)
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="JPEG")
    return buf.getvalue()


def sample_buildings() -> list[dict]:
    return [
        {
            "building_id": 1,
            "class_id": 1,
            "class_name": "intact",
            "area_px": 120,
            "centroid_x": 16.0,
            "centroid_y": 16.0,
            "bbox_x": 10,
            "bbox_y": 10,
            "bbox_w": 12,
            "bbox_h": 10,
            "dist_to_nearest_destroyed_px": 40.0,
            "kind": "outline",
        },
        {
            "building_id": 2,
            "class_id": 2,
            "class_name": "damaged",
            "area_px": 140,
            "centroid_x": 32.0,
            "centroid_y": 32.0,
            "bbox_x": 26,
            "bbox_y": 26,
            "bbox_w": 14,
            "bbox_h": 10,
            "dist_to_nearest_destroyed_px": 18.0,
            "kind": "outline",
        },
        {
            "building_id": 3,
            "class_id": 3,
            "class_name": "destroyed",
            "area_px": 160,
            "centroid_x": 48.0,
            "centroid_y": 48.0,
            "bbox_x": 40,
            "bbox_y": 40,
            "bbox_w": 16,
            "bbox_h": 10,
            "dist_to_nearest_destroyed_px": 0.0,
            "kind": "outline",
        },
    ]


def sample_hotspots() -> dict:
    return {
        "hot_spots": [
            {"rank": 1, "point_xy": [48, 48], "area_px": 400, "where": "south-east", "peak": 0.91}
        ],
        "safe_areas": [
            {"rank": 1, "xy": [10, 10], "distance_px": 36, "where": "north-west"}
        ],
    }


def wait_for_job(client, job_id: str, timeout: float = 5.0) -> dict:
    deadline = time.time() + timeout
    last = {}
    while time.time() < deadline:
        resp = client.get(f"/report/{job_id}")
        last = resp.get_json()
        if last and last.get("status") in ("done", "error"):
            return last
        time.sleep(0.02)
    raise AssertionError(f"Job {job_id} did not finish within {timeout}s; last state: {last}")


class HelperTestBase(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = Path(tempfile.mkdtemp(prefix="aftermap_helper_test_"))
        self.orig_jobs = helper.REPORT_JOBS
        self.orig_max_len = helper.app.config["MAX_CONTENT_LENGTH"]
        self.orig_max_px = helper.CONFIG.get("max_image_px", 4096)
        self.orig_extra_origins = os.environ.pop("HELPER_EXTRA_ORIGINS", None)
        helper.disable_lan_mode()
        helper.STATE["loaded"] = None
        helper._graders.clear()
        self.cleanup_calls = []

        def fake_cleanup():
            self.cleanup_calls.append("cleanup")

        helper.REPORT_JOBS = ReportJobManager(
            jobs_dir=self.tmp_dir / "jobs",
            busy_lock=helper.BUSY,
            config=helper.CONFIG,
            here=helper.HERE,
            prepare_7b_fn=lambda: "http://127.0.0.1:8095",
            cleanup_7b_fn=fake_cleanup,
        )
        self.client = helper.app.test_client()

    def tearDown(self):
        # Ensure BUSY is never left locked if a test asserted lock behavior
        if helper.BUSY.locked():
            try:
                helper.BUSY.release()
            except RuntimeError:
                pass
        helper.disable_lan_mode()
        helper.REPORT_JOBS = self.orig_jobs
        helper.app.config["MAX_CONTENT_LENGTH"] = self.orig_max_len
        helper.CONFIG["max_image_px"] = self.orig_max_px
        if self.orig_extra_origins is not None:
            os.environ["HELPER_EXTRA_ORIGINS"] = self.orig_extra_origins
        else:
            os.environ.pop("HELPER_EXTRA_ORIGINS", None)
        shutil.rmtree(self.tmp_dir, ignore_errors=True)


# ---------------------------------------------------------------------------
# 1. /status and origin validation (6 tests)
# ---------------------------------------------------------------------------
class TestStatusAndOrigins(HelperTestBase):
    def test_01_status_returns_capabilities_and_fields(self):
        resp = self.client.get("/status")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["helper"], "CSE499B Group 5 local helper")
        for key in ("map", "ask", "report", "report_summary"):
            self.assertIn(key, data["can"])
        self.assertTrue(data["can"]["report_summary"])
        self.assertIsNone(data["active_report_job"])
        self.assertFalse(data["busy"])
        self.assertFalse(data["lan"]["enabled"])
        self.assertEqual(data["tiling"], {"tile_size": TILE_SIZE, "overlap": TILE_OVERLAP})

    def test_02_status_cors_allows_configured_origin(self):
        resp = self.client.get("/status", headers={"Origin": "http://127.0.0.1:3005"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.headers.get("Access-Control-Allow-Origin"), "http://127.0.0.1:3005")
        self.assertEqual(resp.headers.get("Vary"), "Origin")

    def test_03_status_refuses_disallowed_origin_403(self):
        resp = self.client.get("/status", headers={"Origin": "https://evil.example"})
        self.assertEqual(resp.status_code, 403)
        self.assertIn("error", resp.get_json())

    def test_04_options_preflight_allowed_vs_disallowed(self):
        ok = self.client.options("/status", headers={"Origin": "http://localhost:4173"})
        self.assertEqual(ok.status_code, 204)
        bad = self.client.options("/status", headers={"Origin": "https://unknown.example"})
        self.assertEqual(bad.status_code, 403)

    def test_05_extra_origins_env_extends_allowlist(self):
        os.environ["HELPER_EXTRA_ORIGINS"] = "https://aftermap.vercel.app"
        ok = self.client.get("/status", headers={"Origin": "https://aftermap.vercel.app"})
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.headers.get("Access-Control-Allow-Origin"), "https://aftermap.vercel.app")
        bad = self.client.get("/status", headers={"Origin": "https://other.vercel.app"})
        self.assertEqual(bad.status_code, 403)

    def test_06_status_never_leaks_pairing_code_or_tokens(self):
        code = helper.enable_lan_mode(lan_ip="192.168.1.50", port=8765, code="739204")
        resp = self.client.get("/status")
        self.assertEqual(resp.status_code, 200)
        raw = resp.get_data(as_text=True)
        self.assertNotIn(code, raw)
        data = resp.get_json()
        self.assertTrue(data["lan"]["enabled"])
        self.assertEqual(data["lan"]["url"], "http://192.168.1.50:8765")


# ---------------------------------------------------------------------------
# 2. Photo & upload validation (5 tests)
# ---------------------------------------------------------------------------
class TestPhotoValidation(HelperTestBase):
    def test_07_photo_accepts_valid_png_and_jpeg(self):
        png_arr = helper.photo(make_png_bytes(32, 48))
        jpg_arr = helper.photo(make_jpeg_bytes(40, 24))
        self.assertEqual(png_arr.shape, (32, 48, 3))
        self.assertEqual(jpg_arr.shape, (40, 24, 3))

    def test_08_photo_rejects_non_image_bytes(self):
        with self.assertRaises(ValueError):
            helper.photo(b"not a png or jpeg file")
        resp = self.client.post(
            "/map",
            data={
                "before": (io.BytesIO(b"hello world"), "before.txt"),
                "after": (io.BytesIO(make_png_bytes()), "after.png"),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("PNG and JPEG", resp.get_json()["error"])

    def test_09_photo_rejects_oversized_dimensions(self):
        helper.CONFIG["max_image_px"] = 64
        with self.assertRaises(ValueError):
            helper.photo(make_png_bytes(80, 32))

    def test_10_map_rejects_mismatched_dimensions(self):
        resp = self.client.post(
            "/map",
            data={
                "before": (io.BytesIO(make_png_bytes(64, 64)), "pre.png"),
                "after": (io.BytesIO(make_png_bytes(64, 48)), "post.png"),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("same size", resp.get_json()["error"])

    def test_11_map_rejects_missing_file_and_oversized_upload(self):
        missing = self.client.post(
            "/map",
            data={"before": (io.BytesIO(make_png_bytes()), "pre.png")},
            content_type="multipart/form-data",
        )
        self.assertEqual(missing.status_code, 400)

        helper.app.config["MAX_CONTENT_LENGTH"] = 512
        too_big = self.client.post(
            "/map",
            data={
                "before": (io.BytesIO(make_png_bytes(128, 128)), "pre.png"),
                "after": (io.BytesIO(make_png_bytes(128, 128)), "post.png"),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(too_big.status_code, 413)


# ---------------------------------------------------------------------------
# 3. POST /map fake path & busy lock (3 tests)
# ---------------------------------------------------------------------------
class TestMapEndpoint(HelperTestBase):
    def _make_fake_ftg(self):
        fake = types.SimpleNamespace()

        def fake_segment(pre):
            ids = np.zeros(pre.shape[:2], dtype=np.uint16)
            ids[4:20, 4:20] = 1
            ids[24:44, 24:44] = 2
            return ids

        def fake_grade(pre, post, ids_map, models, biases):
            ids = np.array([1, 2], dtype=np.int64)
            cls = np.array([1, 3], dtype=np.int64)
            probs = np.array([[0.9, 0.05, 0.03, 0.02], [0.05, 0.1, 0.8, 0.05]])
            return ids, cls, probs

        fake.segment = fake_segment
        fake.grade = fake_grade
        return fake

    def test_12_map_fake_path_returns_mask_and_counts(self):
        fake_ftg = self._make_fake_ftg()
        helper._graders["models"] = {}
        helper._graders["biases"] = {}
        with mock.patch.object(helper, "ensure_map_models", return_value=fake_ftg):
            resp = self.client.post(
                "/map",
                data={
                    "before": (io.BytesIO(make_png_bytes(64, 64)), "pre.png"),
                    "after": (io.BytesIO(make_png_bytes(64, 64)), "post.png"),
                },
                content_type="multipart/form-data",
            )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["outlines"], 2)
        self.assertEqual(data["counts"], {"intact": 1, "damaged": 0, "destroyed": 1, "not a building": 0})
        self.assertFalse(data["tiled"])
        self.assertEqual(data["tiles"], 1)
        mask_bytes = base64.b64decode(data["mask_png"])
        mask = cv2.imdecode(np.frombuffer(mask_bytes, np.uint8), cv2.IMREAD_UNCHANGED)
        self.assertEqual(mask.shape, (64, 64))
        self.assertEqual(int(mask[10, 10]), 1)
        self.assertEqual(int(mask[30, 30]), 3)

    def test_13_map_large_image_reports_tiled_metadata(self):
        fake_ftg = self._make_fake_ftg()
        helper._graders["models"] = {}
        helper._graders["biases"] = {}
        with mock.patch.object(helper, "ensure_map_models", return_value=fake_ftg):
            resp = self.client.post(
                "/map",
                data={
                    "before": (io.BytesIO(make_png_bytes(1200, 1200)), "pre.png"),
                    "after": (io.BytesIO(make_png_bytes(1200, 1200)), "post.png"),
                },
                content_type="multipart/form-data",
            )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["tiled"])
        self.assertEqual(data["tiles"], 4)
        self.assertEqual(data["image_size"], [1200, 1200])

    def test_14_map_returns_409_when_busy(self):
        self.assertTrue(helper.BUSY.acquire(blocking=False))
        resp = self.client.post(
            "/map",
            data={
                "before": (io.BytesIO(make_png_bytes()), "pre.png"),
                "after": (io.BytesIO(make_png_bytes()), "post.png"),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(resp.status_code, 409)


# ---------------------------------------------------------------------------
# 4. POST /ask fake path & validation (4 tests)
# ---------------------------------------------------------------------------
class TestAskEndpoint(HelperTestBase):
    def _fake_urlopen(self, reply_text: str, captured: list):
        def _opener(req, timeout=None):
            captured.append(json.loads(req.data.decode("utf-8")))
            payload = json.dumps({"choices": [{"message": {"content": reply_text}}]}).encode("utf-8")
            return io.BytesIO(payload)

        return _opener

    def test_15_ask_with_options_uses_single_choice_prompt(self):
        captured = []
        with mock.patch.object(helper, "ensure_llama", return_value="http://127.0.0.1:8096"), \
             mock.patch.object(helper.urllib.request, "urlopen", side_effect=self._fake_urlopen("B", captured)):
            resp = self.client.post(
                "/ask",
                data={
                    "before": (io.BytesIO(make_png_bytes()), "pre.png"),
                    "after": (io.BytesIO(make_png_bytes()), "post.png"),
                    "question": "How many buildings are destroyed?",
                    "options": "0\n1\n2",
                },
                content_type="multipart/form-data",
            )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["answer"], "B")
        self.assertTrue(data["with_options"])
        self.assertEqual(len(captured), 1)
        content = captured[0]["messages"][0]["content"]
        text_joined = " ".join(p["text"] for p in content if p["type"] == "text")
        self.assertIn("A. 0 B. 1 C. 2", text_joined)
        self.assertEqual(sum(1 for p in content if p["type"] == "image_url"), 2)

    def test_16_ask_without_options_labels_free_answer_untested(self):
        captured = []
        with mock.patch.object(helper, "ensure_llama", return_value="http://127.0.0.1:8096"), \
             mock.patch.object(helper.urllib.request, "urlopen", side_effect=self._fake_urlopen("One roof collapsed.", captured)):
            resp = self.client.post(
                "/ask",
                data={
                    "before": (io.BytesIO(make_png_bytes()), "pre.png"),
                    "after": (io.BytesIO(make_png_bytes()), "post.png"),
                    "question": "What changed?",
                },
                content_type="multipart/form-data",
            )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertFalse(data["with_options"])
        self.assertIn("untested", data["note"].lower())

    def test_17_ask_rejects_missing_or_empty_question(self):
        r1 = self.client.post(
            "/ask",
            data={
                "before": (io.BytesIO(make_png_bytes()), "pre.png"),
                "after": (io.BytesIO(make_png_bytes()), "post.png"),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(r1.status_code, 400)

        r2 = self.client.post(
            "/ask",
            data={
                "before": (io.BytesIO(make_png_bytes()), "pre.png"),
                "after": (io.BytesIO(make_png_bytes()), "post.png"),
                "question": "   ",
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(r2.status_code, 400)

    def test_18_ask_returns_409_when_busy(self):
        self.assertTrue(helper.BUSY.acquire(blocking=False))
        resp = self.client.post(
            "/ask",
            data={
                "before": (io.BytesIO(make_png_bytes()), "pre.png"),
                "after": (io.BytesIO(make_png_bytes()), "post.png"),
                "question": "Any rubble?",
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(resp.status_code, 409)


# ---------------------------------------------------------------------------
# 5. A8 Large-photo tiling & seam-crossing stitching (6 tests)
# ---------------------------------------------------------------------------
class TestLargePhotoTiling(unittest.TestCase):
    def test_19_compute_tiles_single_tile_at_1024(self):
        tiles = compute_tiles(1024, 1024, tile_size=1024, overlap=64)
        self.assertEqual(len(tiles), 1)
        t = tiles[0]
        self.assertEqual((t.y0, t.y1, t.x0, t.x1), (0, 1024, 0, 1024))
        self.assertEqual((t.core_y0, t.core_y1, t.core_x0, t.core_x1), (0, 1024, 0, 1024))

    def test_20_compute_tiles_2048_overlap_and_exact_core_partition(self):
        tiles = compute_tiles(2048, 2048, tile_size=1024, overlap=64)
        self.assertGreater(len(tiles), 1)
        # Every tile is 1024 x 1024
        for t in tiles:
            self.assertEqual(t.y1 - t.y0, 1024)
            self.assertEqual(t.x1 - t.x0, 1024)
        # Core regions partition [0, 2048) x [0, 2048) with every pixel covered exactly once
        cover = np.zeros((2048, 2048), dtype=np.int32)
        for t in tiles:
            cover[t.core_y0:t.core_y1, t.core_x0:t.core_x1] += 1
        self.assertTrue(np.all(cover == 1))
        # Adjacent tiles overlap by at least 64 px
        row0 = [t for t in tiles if t.row == 0]
        for a, b in zip(row0, row0[1:]):
            self.assertGreaterEqual(a.x1 - b.x0, 64)

    def _build_synthetic_2048_mosaic(self):
        """Synthetic 2048x2048 4-quadrant mosaic with buildings inside quadrants and straddling tile seams.

        Buildings placed across both the 1024 quadrant seams AND the 768 / 1280 tile-core seams
        so every seam type (vertical, horizontal, and 4-way corner) is exercised.
        Returns (pre_rgb, post_rgb, specs) where each spec is (y0, y1, x0, x1, class_id).
        """
        pre = np.zeros((2048, 2048, 3), dtype=np.uint8)
        post = np.zeros((2048, 2048, 3), dtype=np.uint8)
        specs = [
            # 4 interior buildings, one in each 1024x1024 quadrant
            (100, 160, 100, 160, 1),      # Q0 intact
            (100, 160, 1800, 1860, 2),    # Q1 damaged
            (1800, 1860, 100, 160, 3),    # Q2 destroyed
            (1800, 1860, 1800, 1860, 1),  # Q3 intact
            # Straddling vertical core seam x=768 and x=1280
            (250, 320, 740, 800, 3),      # vertical seam x=768 (destroyed)
            (1500, 1570, 1250, 1310, 2),  # vertical seam x=1280 (damaged)
            # Straddling horizontal core seam y=768 and y=1280
            (740, 800, 250, 320, 2),      # horizontal seam y=768 (damaged)
            (1250, 1310, 1500, 1570, 3),  # horizontal seam y=1280 (destroyed)
            # Straddling 4-way tile core corner (y=768, x=768) and mosaic center (y=1024, x=1024)
            (744, 796, 744, 796, 3),      # 4-way core corner (destroyed)
            (994, 1054, 994, 1054, 1),    # 4-quadrant mosaic center (intact)
        ]
        # Encode building footprint in pre[:, :, 0]=200 and damage class signature in post RGB
        class_colors = {1: (40, 220, 40), 2: (220, 160, 40), 3: (240, 30, 30)}
        for y0, y1, x0, x1, cls_id in specs:
            pre[y0:y1, x0:x1] = (200, 200, 200)
            post[y0:y1, x0:x1] = class_colors[cls_id]
        return pre, post, specs

    def test_21_2048_mosaic_seam_buildings_have_zero_split_duplication(self):
        pre, _, specs = self._build_synthetic_2048_mosaic()

        def stub_tile_segment(crop):
            cc, _ = ndimage.label(crop[:, :, 0] > 100)
            return cc.astype(np.uint16)

        stitched = segment_tiled(pre, stub_tile_segment, tile_size=1024, overlap=64, min_instance_px=10)
        unique_ids = np.unique(stitched)
        unique_ids = unique_ids[unique_ids > 0]
        self.assertEqual(len(unique_ids), len(specs), "Seam-straddling buildings must be stitched, not split")
        # Each ground-truth rectangle maps to exactly ONE stitched ID across its entire footprint
        seen_ids = set()
        for y0, y1, x0, x1, _ in specs:
            box_ids = np.unique(stitched[y0:y1, x0:x1])
            self.assertEqual(len(box_ids), 1)
            self.assertGreater(int(box_ids[0]), 0)
            seen_ids.add(int(box_ids[0]))
        self.assertEqual(len(seen_ids), len(specs))

    def test_22_stitching_preserves_distinct_intra_tile_touching_buildings(self):
        # Two distinct buildings touching at x=200 INSIDE Tile 0 (away from any tile seam)
        # must NOT be merged by seam stitching.
        pre = np.zeros((1200, 1200, 3), dtype=np.uint8)
        pre[100:140, 160:200, 0] = 100  # building A
        pre[100:140, 200:240, 0] = 200  # building B immediately adjacent to A inside same tile

        def stub_tile_segment(crop):
            out = np.zeros(crop.shape[:2], dtype=np.uint16)
            out[crop[:, :, 0] == 100] = 1
            out[crop[:, :, 0] == 200] = 2
            return out

        stitched = segment_tiled(pre, stub_tile_segment, tile_size=1024, overlap=64, min_instance_px=10)
        id_a = int(stitched[120, 180])
        id_b = int(stitched[120, 220])
        self.assertGreater(id_a, 0)
        self.assertGreater(id_b, 0)
        self.assertNotEqual(id_a, id_b)

    def test_23_2048_mosaic_end_to_end_grade_exact_class_preservation(self):
        pre, post, specs = self._build_synthetic_2048_mosaic()

        def stub_tile_segment(crop):
            cc, _ = ndimage.label(crop[:, :, 0] > 100)
            return cc.astype(np.uint16)

        ids_map = ftg.segment(pre, tile_size=1024, overlap=64, tile_segment_fn=stub_tile_segment)

        # Deterministic fake grader reading post-crop RGB under the building mask
        def fake_log_probs(model, crops):
            out = np.full((len(crops), 4), -10.0, dtype=np.float32)
            for i in range(len(crops)):
                m = crops[i, 6] > 127
                r = float(crops[i, 3][m].mean())
                g = float(crops[i, 4][m].mean())
                if r > 225 and g < 80:
                    cls_idx = 2  # Destroyed -> class 3
                elif r > 180 and g > 120:
                    cls_idx = 1  # Damaged -> class 2
                else:
                    cls_idx = 0  # Intact -> class 1
                out[i, cls_idx] = 0.0
            return out

        fake_models = {42: object(), 43: object(), 44: object()}
        fake_biases = {s: np.zeros(4, dtype=np.float64) for s in fake_models}
        with mock.patch.object(ftg, "log_probs", side_effect=fake_log_probs):
            ids, cls, _ = ftg.grade(pre, post, ids_map, fake_models, fake_biases)

        self.assertEqual(len(ids), len(specs))
        lut = np.zeros(int(ids_map.max()) + 1, dtype=np.uint8)
        lut[ids] = cls
        full_mask = lut[ids_map]

        # Verify exact class preservation for EVERY building, including all seam-straddling ones
        for y0, y1, x0, x1, expected_cls in specs:
            vals = np.unique(full_mask[y0:y1, x0:x1])
            self.assertEqual(vals.tolist(), [expected_cls])

        expected_counts = {c: sum(1 for s in specs if s[4] == c) for c in (1, 2, 3)}
        actual_counts = {c: int((cls == c).sum()) for c in (1, 2, 3)}
        self.assertEqual(actual_counts, expected_counts)

    def test_24_stitch_class_masks_resolves_seam_buildings_and_preserves_class(self):
        tiles = compute_tiles(2048, 2048, tile_size=1024, overlap=64)
        gt = np.zeros((2048, 2048), dtype=np.uint8)
        # 1 interior intact, 1 vertical-seam destroyed, 1 4-way corner damaged
        gt[100:150, 100:150] = 1
        gt[300:360, 740:800] = 3
        gt[740:800, 740:800] = 2

        tile_masks = [(t, gt[t.y0:t.y1, t.x0:t.x1].copy()) for t in tiles]
        stitched_cls, cc_ids = stitch_class_masks(tile_masks, 2048, 2048)
        self.assertTrue(np.array_equal(stitched_cls, gt))
        self.assertEqual(int(cc_ids.max()), 3)


# ---------------------------------------------------------------------------
# 6. A7 Background /report job, lock, progress, number check, fallback, resume (7 tests)
# ---------------------------------------------------------------------------
class TestReportJobEndpoint(HelperTestBase):
    def _post_report(self, extra=None):
        data = {
            "before": (io.BytesIO(make_png_bytes(64, 64)), "turkey_pre_1.png"),
            "after": (io.BytesIO(make_png_bytes(64, 64)), "turkey_post_1.png"),
            "buildings": json.dumps(sample_buildings()),
            "hotspots": json.dumps(sample_hotspots()),
            "event": "turkey_earthquake",
            "disaster": "earthquake",
        }
        if extra:
            data.update(extra)
        return self.client.post("/report", data=data, content_type="multipart/form-data")

    def test_25_report_fallback_code_summary_when_7b_missing(self):
        with mock.patch.object(helper.REPORT_JOBS, "check_7b_available", return_value=(False, ["7b_language", "flow_python"])):
            resp = self._post_report()
        self.assertEqual(resp.status_code, 202)
        job_id = resp.get_json()["job_id"]
        done = wait_for_job(self.client, job_id)
        self.assertEqual(done["status"], "done")
        self.assertEqual(done["mode"], "code_summary")
        self.assertTrue(done["is_code_written_fallback"])
        self.assertIn("7b_language", done["fallback_reason"])
        self.assertEqual(done["progress"]["label"], "report 6 of 6")
        self.assertEqual(len(done["reports"]), 6)
        self.assertTrue(done["number_check_passed"])
        for fname in REPORT_FILES:
            self.assertIn("code-written summary", done["reports"][fname].lower())
            self.assertTrue(done["number_checks"][fname]["passed"])

        # Confirm disasteller_offline scene folder was written with valid SQLite + JSON
        scene_root = Path(done["scene_dir"])
        self.assertTrue((scene_root / "c4_scenes" / "buildings_c4_scenes.sqlite").is_file())
        self.assertTrue((scene_root / "c4_scenes" / "hotspots_c4_scenes.json").is_file())
        self.assertTrue((scene_root / "c4_scenes" / "scenes.json").is_file())
        conn = sqlite3.connect(str(scene_root / "c4_scenes" / "buildings_c4_scenes.sqlite"))
        row_count = conn.execute("SELECT COUNT(*) FROM buildings").fetchone()[0]
        conn.close()
        self.assertEqual(row_count, 3)

    def test_26_report_7b_runner_progress_and_number_check_catches_planted_errors(self):
        seen_progress = []

        def fake_7b_runner(job_dir, scene_name, scene_bundle, on_progress):
            reports = {}
            for idx, fname in enumerate(REPORT_FILES, 1):
                if idx == 1:
                    # Plant one wrong building count (999) and one misused count (3 medical personnel)
                    reports[fname] = (
                        "Mode: offline, fixed flow\n\n"
                        "There are 999 destroyed buildings and 3 medical personnel needed."
                    )
                else:
                    reports[fname] = (
                        "Mode: offline, fixed flow\n\n"
                        "Of 3 buildings, 1 intact, 1 damaged, and 1 destroyed."
                    )
                on_progress(idx, f"Wrote {fname}")
                seen_progress.append(idx)
            return reports

        helper.REPORT_JOBS.flow_runner = fake_7b_runner
        resp = self._post_report()
        self.assertEqual(resp.status_code, 202)
        done = wait_for_job(self.client, resp.get_json()["job_id"])
        self.assertEqual(done["status"], "done")
        self.assertEqual(done["mode"], "7b")
        self.assertFalse(done["is_code_written_fallback"])
        self.assertEqual(seen_progress, [1, 2, 3, 4, 5, 6])
        self.assertFalse(done["number_check_passed"])
        expert_check = done["number_checks"]["Expert_team_report.txt"]
        self.assertGreaterEqual(expert_check["wrong"], 1)
        self.assertGreaterEqual(expert_check["misused"], 1)
        self.assertTrue(done["number_checks"]["Reconstruction_plan.txt"]["passed"])

    def test_27_report_single_job_lock_returns_409_and_status_tracks_active_job(self):
        started = threading.Event()
        release = threading.Event()

        def blocking_runner(job_dir, scene_name, scene_bundle, on_progress):
            on_progress(2, "Running report 2")
            started.set()
            release.wait(timeout=5.0)
            return {f: "Mode: offline\n\nOf 3 buildings, 1 destroyed." for f in REPORT_FILES}

        helper.REPORT_JOBS.flow_runner = blocking_runner
        r1 = self._post_report()
        self.assertEqual(r1.status_code, 202)
        job_id = r1.get_json()["job_id"]
        self.assertTrue(started.wait(timeout=3.0))

        # Status must show busy + active_report_job with "report 2 of 6"
        st = self.client.get("/status").get_json()
        self.assertTrue(st["busy"])
        self.assertIsNotNone(st["active_report_job"])
        self.assertEqual(st["active_report_job"]["job_id"], job_id)
        self.assertEqual(st["active_report_job"]["progress"]["label"], "report 2 of 6")

        # Second POST /report returns 409 while first job holds the lock
        r2 = self._post_report()
        self.assertEqual(r2.status_code, 409)
        self.assertEqual(r2.get_json()["active_report_job"]["job_id"], job_id)

        release.set()
        done = wait_for_job(self.client, job_id)
        self.assertEqual(done["status"], "done")
        st_after = self.client.get("/status").get_json()
        self.assertFalse(st_after["busy"])
        self.assertIsNone(st_after["active_report_job"])

    def test_28_report_resumes_state_from_disk_after_memory_clear(self):
        with mock.patch.object(helper.REPORT_JOBS, "check_7b_available", return_value=(False, ["7b_language"])):
            resp = self._post_report()
        job_id = resp.get_json()["job_id"]
        done = wait_for_job(self.client, job_id)
        self.assertEqual(done["status"], "done")

        # Simulate helper restart by clearing in-memory cache
        helper.REPORT_JOBS._jobs.clear()
        reloaded = self.client.get(f"/report/{job_id}")
        self.assertEqual(reloaded.status_code, 200)
        data = reloaded.get_json()
        self.assertEqual(data["job_id"], job_id)
        self.assertEqual(data["status"], "done")
        self.assertEqual(len(data["reports"]), 6)

    def test_29_report_validates_inputs_and_unknown_job_404(self):
        bad_json = self._post_report(extra={"buildings": "{not valid json"})
        self.assertEqual(bad_json.status_code, 400)

        bad_type = self._post_report(extra={"buildings": json.dumps({"not": "a list"})})
        self.assertEqual(bad_type.status_code, 400)

        missing_job = self.client.get("/report/nonexistent123")
        self.assertEqual(missing_job.status_code, 404)

    def test_30_report_frees_heavy_models_before_and_after_job(self):
        with mock.patch.object(helper.REPORT_JOBS, "check_7b_available", return_value=(False, ["7b_language"])):
            resp = self._post_report()
        wait_for_job(self.client, resp.get_json()["job_id"])
        self.assertGreaterEqual(len(self.cleanup_calls), 2)

    def test_31_models_manifest_valid_sha256_and_licence_notes(self):
        manifest_path = HELPER_DIR / "models.manifest.json"
        self.assertTrue(manifest_path.is_file())
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        by_id = {m["id"]: m for m in manifest["models"]}
        self.assertIn("sam3", by_id)
        self.assertTrue(by_id["sam3"]["gated"])
        self.assertIn("3b_language", by_id)
        self.assertTrue(by_id["3b_language"].get("licence_check_required"))
        for entry in manifest["models"]:
            if not entry["gated"]:
                self.assertGreater(entry["bytes"], 0)
                sha = entry["sha256"]
                self.assertEqual(len(sha), 64)
                int(sha, 16)  # valid hex


# ---------------------------------------------------------------------------
# 7. A11 Off-by-default Wi-Fi pairing mode for phones (6 tests)
# ---------------------------------------------------------------------------
class TestLanWifiPairing(HelperTestBase):
    def setUp(self):
        super().setUp()
        self.static_dir = self.tmp_dir / "dist"
        self.static_dir.mkdir()
        (self.static_dir / "index.html").write_text("<html><body>Aftermap Phone View</body></html>", encoding="utf-8")

    def test_32_pairing_is_off_by_default(self):
        self.assertFalse(helper.LAN_STATE["enabled"])
        self.assertEqual(self.client.post("/pair", json={"code": "000000"}).status_code, 403)
        self.assertEqual(self.client.get("/phone/reports").status_code, 403)
        # Non-loopback client blocked even on /status when --lan is off
        lan_req = self.client.get("/status", environ_base={"REMOTE_ADDR": "192.168.1.42"})
        self.assertEqual(lan_req.status_code, 403)

    def test_33_pairing_valid_code_issues_token_and_serves_phone_readonly(self):
        # Create one completed report job so phone has something to view
        with mock.patch.object(helper.REPORT_JOBS, "check_7b_available", return_value=(False, ["7b_language"])):
            r_job = self.client.post(
                "/report",
                data={
                    "before": (io.BytesIO(make_png_bytes()), "pre.png"),
                    "after": (io.BytesIO(make_png_bytes()), "post.png"),
                    "buildings": json.dumps(sample_buildings()),
                    "hotspots": json.dumps(sample_hotspots()),
                },
                content_type="multipart/form-data",
            )
        job_id = r_job.get_json()["job_id"]
        wait_for_job(self.client, job_id)

        code = helper.enable_lan_mode(lan_ip="192.168.1.25", port=8765, static_dir=self.static_dir, code="482913")
        phone_env = {"REMOTE_ADDR": "192.168.1.42"}

        # Static index serves on LAN before pairing so phone can open the pairing screen
        root_resp = self.client.get("/", environ_base=phone_env)
        try:
            self.assertEqual(root_resp.status_code, 200)
            self.assertIn("Aftermap Phone View", root_resp.get_data(as_text=True))
        finally:
            root_resp.close()

        # Pair with valid 6-digit code
        pair_resp = self.client.post(
            "/pair",
            json={"code": code},
            headers={"Origin": "http://192.168.1.25:8765"},
            environ_base=phone_env,
        )
        self.assertEqual(pair_resp.status_code, 200)
        token = pair_resp.get_json()["token"]
        self.assertTrue(len(token) >= 20)

        # Read-only phone endpoints succeed with token
        auth_headers = {"Authorization": f"Bearer {token}", "Origin": "http://192.168.1.25:8765"}
        st = self.client.get("/status", headers=auth_headers, environ_base=phone_env)
        self.assertEqual(st.status_code, 200)
        lst = self.client.get("/phone/reports", headers=auth_headers, environ_base=phone_env)
        self.assertEqual(lst.status_code, 200)
        self.assertEqual(lst.get_json()["jobs"][0]["job_id"], job_id)
        detail = self.client.get(f"/phone/reports/{job_id}", headers=auth_headers, environ_base=phone_env)
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.get_json()["access"], "read-only")

    def test_34_pairing_wrong_code_returns_403(self):
        helper.enable_lan_mode(lan_ip="192.168.1.25", port=8765, static_dir=self.static_dir, code="482913")
        resp = self.client.post(
            "/pair",
            json={"code": "111111"},
            environ_base={"REMOTE_ADDR": "192.168.1.42"},
        )
        self.assertEqual(resp.status_code, 403)
        self.assertEqual(len(helper.LAN_STATE["tokens"]), 0)

    def test_35_pairing_missing_or_invalid_token_returns_401(self):
        helper.enable_lan_mode(lan_ip="192.168.1.25", port=8765, static_dir=self.static_dir, code="482913")
        phone_env = {"REMOTE_ADDR": "192.168.1.42"}
        self.assertEqual(self.client.get("/status", environ_base=phone_env).status_code, 401)
        self.assertEqual(self.client.get("/phone/reports", environ_base=phone_env).status_code, 401)
        self.assertEqual(
            self.client.get("/phone/reports", headers={"Authorization": "Bearer wrongtoken"}, environ_base=phone_env).status_code,
            401,
        )

    def test_36_pairing_preserves_origin_check_and_blocks_mutating_phone_posts(self):
        code = helper.enable_lan_mode(lan_ip="192.168.1.25", port=8765, static_dir=self.static_dir, code="482913")
        phone_env = {"REMOTE_ADDR": "192.168.1.42"}

        # Disallowed Origin is rejected even with valid code
        bad_origin_pair = self.client.post(
            "/pair",
            json={"code": code},
            headers={"Origin": "https://attacker.example"},
            environ_base=phone_env,
        )
        self.assertEqual(bad_origin_pair.status_code, 403)

        # Pair cleanly, then confirm heavy mutating endpoints are still blocked (403) for phones
        token = self.client.post("/pair", json={"code": code}, environ_base=phone_env).get_json()["token"]
        headers = {"Authorization": f"Bearer {token}"}
        for endpoint in ("/map", "/ask", "/report"):
            resp = self.client.post(endpoint, headers=headers, environ_base=phone_env)
            self.assertEqual(resp.status_code, 403, f"Phone POST {endpoint} must be blocked as read-only")

        # Disallowed origin with valid token still blocked
        bad_origin_get = self.client.get(
            "/phone/reports",
            headers={"Authorization": f"Bearer {token}", "Origin": "https://attacker.example"},
            environ_base=phone_env,
        )
        self.assertEqual(bad_origin_get.status_code, 403)

    def test_37_disable_lan_mode_invalidates_tokens_on_shutdown(self):
        code = helper.enable_lan_mode(lan_ip="192.168.1.25", port=8765, static_dir=self.static_dir, code="482913")
        phone_env = {"REMOTE_ADDR": "192.168.1.42"}
        token = self.client.post("/pair", json={"code": code}, environ_base=phone_env).get_json()["token"]
        self.assertEqual(
            self.client.get("/phone/reports", headers={"Authorization": f"Bearer {token}"}, environ_base=phone_env).status_code,
            200,
        )
        helper.disable_lan_mode()
        self.assertEqual(
            self.client.get("/phone/reports", headers={"Authorization": f"Bearer {token}"}, environ_base=phone_env).status_code,
            403,
        )
        self.assertEqual(self.client.post("/pair", json={"code": code}, environ_base=phone_env).status_code, 403)


if __name__ == "__main__":
    unittest.main(verbosity=2)
