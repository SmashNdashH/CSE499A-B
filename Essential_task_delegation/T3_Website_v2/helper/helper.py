# The local helper: a small server on this computer only (127.0.0.1 by default), which the website calls for what
# a browser cannot run:
#   - POST /map: full find-then-grade map (SAM 3 + three step-9 graders), with 1024 px tiling + 64 px overlap and
#     seam-crossing stitching for images larger than 1024 px (A8);
#   - POST /ask: questions answered by our 4-bit 3B through llama.cpp;
#   - POST /report + GET /report/<job_id>: background report job with one-job lock, progress ("report N of 6"),
#     resumable disk state, number check on every report, and code-written summary fallback when 7B is missing (A7);
#   - Optional --lan mode (strictly off by default, cleared on exit): serves the built static site + read-only phone
#     endpoints on the laptop's Wi-Fi IP with a 6-digit pairing code and session token (A11).
#
# Run:
#   python helper.py            (this computer only, 127.0.0.1:8765)
#   python helper.py --lan      (opens Wi-Fi pairing mode with a fresh 6-digit code)
#
# The plan: ../../System_Architecture_Plan.md and ../../Future_Work_Implementation_Plan.md (A7, A8, A11).
import argparse
import base64
import gc
import importlib.util
import io
import json
import math
import os
import secrets
import socket
import subprocess
import threading
import time
import urllib.request
from pathlib import Path

import cv2
import numpy as np
import psutil
from flask import Flask, jsonify, make_response, request, send_from_directory
from PIL import Image

from report_job import JobBusyError, ReportJobManager
from tiling import TILE_OVERLAP, TILE_SIZE, compute_tiles

HERE = Path(__file__).resolve().parent
CONFIG_PATH = Path(os.environ.get("HELPER_CONFIG", str(HERE / "config.json")))
CONFIG = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
MODELS = {k: Path(v) for k, v in CONFIG["models"].items()}

TMP = HERE / "tmp"
TMP.mkdir(exist_ok=True)
JOBS_DIR = TMP / "jobs"
JOBS_DIR.mkdir(parents=True, exist_ok=True)
for leftover_log in TMP.glob("llama_*.log"):
    try:
        leftover_log.unlink()
    except OSError:
        pass

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = CONFIG["max_upload_mb"] * 1024 * 1024
BUSY = threading.Lock()  # one heavy job at a time: the models share the laptop's memory
STATE = {"loaded": None, "job": None}

# --- Off-by-default Wi-Fi pairing mode for phones (A11) ---
LAN_STATE = {
    "enabled": False,
    "ip": None,
    "port": CONFIG["port"],
    "code": None,
    "tokens": set(),
    "static_dir": None,
    "failed_attempts": 0,
}
PAIR_COOKIE = "aftermap_pair"
LOOPBACK_ADDRS = {"127.0.0.1", "::1"}
READ_ONLY_PHONE_PREFIXES = ("/phone/",)
PHONE_MUTATING_PATHS = {"/map", "/ask", "/report"}


def detect_lan_ip() -> str:
    """Return the laptop's LAN IPv4 address without sending network traffic."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("10.255.255.255", 1))
        ip = sock.getsockname()[0]
        if ip and not ip.startswith("127."):
            return ip
    except OSError:
        pass
    finally:
        sock.close()
    try:
        ip = socket.gethostbyname(socket.gethostname())
        if ip and not ip.startswith("127."):
            return ip
    except OSError:
        pass
    return "127.0.0.1"


def enable_lan_mode(
    lan_ip: str | None = None,
    port: int | None = None,
    static_dir: Path | None = None,
    code: str | None = None,
) -> str:
    """Enable Wi-Fi pairing mode in RAM and return the 6-digit pairing code."""
    ip = lan_ip or detect_lan_ip()
    chosen_port = int(port if port is not None else CONFIG["port"])
    pair_code = code if code is not None else f"{secrets.randbelow(1_000_000):06d}"
    dist_dir = Path(static_dir) if static_dir is not None else (HERE.parent / "dist")
    LAN_STATE.update(
        enabled=True,
        ip=ip,
        port=chosen_port,
        code=pair_code,
        tokens=set(),
        static_dir=dist_dir if dist_dir.is_dir() else None,
        failed_attempts=0,
    )
    return pair_code


def disable_lan_mode() -> None:
    """Turn off Wi-Fi pairing mode and clear all in-memory pairing codes and tokens."""
    LAN_STATE.update(
        enabled=False,
        ip=None,
        port=CONFIG["port"],
        code=None,
        tokens=set(),
        static_dir=None,
        failed_attempts=0,
    )


def effective_allowed_origins() -> set[str]:
    """Allowed web origins from config.json, optional HELPER_EXTRA_ORIGINS, and active LAN URL."""
    allowed = set(CONFIG.get("allowed_origins") or [])
    extra = os.environ.get("HELPER_EXTRA_ORIGINS", "")
    for item in extra.split(","):
        item = item.strip()
        if item:
            allowed.add(item)
    if LAN_STATE["enabled"] and LAN_STATE["ip"]:
        p = LAN_STATE["port"]
        allowed.add(f"http://{LAN_STATE['ip']}:{p}")
        allowed.add(f"http://127.0.0.1:{p}")
        allowed.add(f"http://localhost:{p}")
    return allowed


def _is_loopback(remote_addr: str | None) -> bool:
    return (remote_addr or "127.0.0.1") in LOOPBACK_ADDRS


def _extract_pair_token() -> str | None:
    auth = request.headers.get("Authorization", "")
    if auth.lower().startswith("bearer "):
        tok = auth[7:].strip()
        if tok:
            return tok
    hdr = request.headers.get("X-Pair-Token", "").strip()
    if hdr:
        return hdr
    cookie = request.cookies.get(PAIR_COOKIE, "").strip()
    return cookie or None


def _has_valid_pair_token() -> bool:
    if not LAN_STATE["enabled"]:
        return False
    token = _extract_pair_token()
    if not token:
        return False
    return any(secrets.compare_digest(token, valid) for valid in LAN_STATE["tokens"])


# --- Who may call it: strict origin check + LAN pairing gate ---
@app.after_request
def cors(resp):
    origin = request.headers.get("Origin")
    if origin and origin in effective_allowed_origins():
        resp.headers["Access-Control-Allow-Origin"] = origin
        resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        resp.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, X-Pair-Token"
        if LAN_STATE["enabled"]:
            resp.headers["Access-Control-Allow-Credentials"] = "true"
        resp.headers["Vary"] = "Origin"
    return resp


@app.before_request
def security_gate():
    origin = request.headers.get("Origin")
    allowed = effective_allowed_origins()
    if request.method == "OPTIONS":
        return ("", 204) if (origin and origin in allowed) else ("", 403)
    if origin and origin not in allowed:
        return jsonify(error="This helper answers only the website on this computer."), 403

    remote = request.remote_addr
    path = request.path

    # Dedicated /phone/* endpoints are off unless --lan is enabled, and always require a token
    if path.startswith(READ_ONLY_PHONE_PREFIXES):
        if not LAN_STATE["enabled"]:
            return jsonify(error="Wi-Fi phone pairing mode is off."), 403
        if not _has_valid_pair_token():
            return jsonify(error="Pairing required. Enter the 6-digit code shown on the laptop."), 401
        return None

    # Loopback laptop calls pass straight through after origin check
    if _is_loopback(remote):
        return None

    # Non-loopback (LAN phone) requests are refused completely when --lan is off
    if not LAN_STATE["enabled"]:
        return jsonify(error="This helper listens on this computer only. Start with --lan to pair phones."), 403

    # Phones are strictly read-only: heavy model endpoints stay laptop-only
    if path in PHONE_MUTATING_PATHS and request.method == "POST":
        return jsonify(error="Phones over Wi-Fi have read-only access. Run models on the laptop."), 403

    # Pairing endpoint and static frontend assets are reachable before pairing
    if path == "/pair":
        return None
    if request.method == "GET" and (path == "/status" or path.startswith("/report/")):
        if not _has_valid_pair_token():
            return jsonify(error="Pairing required. Enter the 6-digit code shown on the laptop."), 401
        return None

    return None


def photo(data: bytes):
    """PNG or JPEG bytes -> an RGB array; anything else is refused."""
    if not (data[:8] == b"\x89PNG\r\n\x1a\n" or data[:3] == b"\xff\xd8\xff"):
        raise ValueError("Only PNG and JPEG photos are accepted.")
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    max_px = int(CONFIG.get("max_image_px", 4096))
    if img is None or max(img.shape[:2]) > max_px:
        raise ValueError(f"The photo could not be read, or is larger than {max_px} px.")
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


# --- Models: one heavy model at a time ---
_graders = {}
_server = {"proc": None, "which": None}


def stop_llama():
    if _server["proc"] is not None:
        _server["proc"].terminate()
        try:
            _server["proc"].wait(timeout=60)
        except subprocess.TimeoutExpired:
            _server["proc"].kill()
    _server.update(proc=None, which=None)
    if STATE["loaded"] and "llama-server" in STATE["loaded"]:
        STATE["loaded"] = None


def release_map_models():
    """Unload SAM 3 and the three ResNet graders to free RAM before another heavy stage."""
    try:
        import ftg
        ftg.unload_sam3()
    except Exception:
        pass
    _graders.clear()
    if STATE["loaded"] == "SAM 3 and the three graders":
        STATE["loaded"] = None
    gc.collect()


def release_all_models():
    """Free every heavy model currently loaded (used between report stages)."""
    release_map_models()
    stop_llama()
    STATE["loaded"] = None
    gc.collect()


def ensure_map_models():
    import ftg
    stop_llama()
    if not _graders:
        _graders["models"], _graders["biases"] = ftg.load_graders(
            {s: MODELS[f"grader_{s}"] for s in (42, 43, 44)}, MODELS["calibration"]
        )
    ftg.load_sam3()
    STATE["loaded"] = "SAM 3 and the three graders"
    return ftg


def ensure_llama(which, port=None):
    """Starts llama-server with the 3B ('3b') or the 7B ('7b'), freeing SAM 3 first."""
    chosen_port = int(port if port is not None else (8096 if which == "3b" else 8095))
    if _server["which"] == which and _server["proc"] and _server["proc"].poll() is None:
        return f"http://127.0.0.1:{chosen_port}"
    release_map_models()
    stop_llama()
    cmd = [
        str(MODELS["llama_server"]),
        "-m", str(MODELS[f"{which}_language"]),
        "--mmproj", str(MODELS[f"{which}_image"]),
        "--host", "127.0.0.1",
        "--port", str(chosen_port),
        "-np", "1",
        "--jinja",
        "-t", str(CONFIG["threads"]),
    ]
    if which == "3b":
        cmd += ["-c", "4096", "--image-max-tokens", "768"]
    else:
        cmd += ["--alias", "disasterm3-7b", "-c", "16384"]
    _server["proc"] = subprocess.Popen(
        cmd,
        stdout=open(TMP / f"llama_{which}.log", "w", encoding="utf-8"),
        stderr=subprocess.STDOUT,
    )
    _server["which"] = which
    t0 = time.time()
    while time.time() - t0 < 600:
        try:
            if urllib.request.urlopen(f"http://127.0.0.1:{chosen_port}/health", timeout=2).status == 200:
                STATE["loaded"] = f"the {which.upper()} in llama-server"
                return f"http://127.0.0.1:{chosen_port}"
        except Exception:
            time.sleep(1)
    raise RuntimeError(f"llama-server with the {which} did not start in 10 minutes")


REPORT_JOBS = ReportJobManager(
    jobs_dir=JOBS_DIR,
    busy_lock=BUSY,
    config=CONFIG,
    here=HERE,
    prepare_7b_fn=lambda: ensure_llama("7b", port=8095),
    cleanup_7b_fn=release_all_models,
)


# --- GET /status ---
@app.get("/status")
def status():
    found = {
        k: {"found": p.exists(), "gb": round(p.stat().st_size / 1e9, 2) if p.exists() else None}
        for k, p in MODELS.items()
    }
    can_map = all(found[f"grader_{s}"]["found"] for s in (42, 43, 44)) and found["calibration"]["found"]
    if importlib.util.find_spec("sam3") is None:
        can_map = False
    can_ask = all(found[k]["found"] for k in ("llama_server", "3b_language", "3b_image"))
    can_report_7b, missing_report = REPORT_JOBS.check_7b_available()
    can = {
        "map": can_map,
        "ask": can_ask,
        "report": can_report_7b,
        "report_summary": True,
    }
    lan_url = f"http://{LAN_STATE['ip']}:{LAN_STATE['port']}" if (LAN_STATE["enabled"] and LAN_STATE["ip"]) else None
    return jsonify(
        helper="CSE499B Group 5 local helper",
        models=found,
        can=can,
        report_missing=missing_report,
        loaded=STATE["loaded"],
        busy=BUSY.locked(),
        active_report_job=REPORT_JOBS.active_job_summary(),
        lan={"enabled": LAN_STATE["enabled"], "url": lan_url},
        tiling={"tile_size": TILE_SIZE, "overlap": TILE_OVERLAP},
        free_memory_gb=round(psutil.virtual_memory().available / 1e9, 2),
    )


# --- POST /map: the full map for sharper photos (with A8 large-photo tiling) ---
@app.post("/map")
def full_map():
    try:
        pre, post = photo(request.files["before"].read()), photo(request.files["after"].read())
    except (KeyError, ValueError) as e:
        return jsonify(error=str(e) if isinstance(e, ValueError) else "Send both photos, 'before' and 'after'."), 400
    if pre.shape != post.shape:
        return jsonify(error="The two photos must be the same size: the model compares them pixel by pixel."), 400
    if not BUSY.acquire(blocking=False):
        return jsonify(error="The helper is busy with another job."), 409
    try:
        h, w = pre.shape[:2]
        tiles = compute_tiles(h, w, tile_size=TILE_SIZE, overlap=TILE_OVERLAP)
        t0 = time.time()
        ftg = ensure_map_models()
        t1 = time.time()
        ids_map = ftg.segment(pre)
        t2 = time.time()
        ids, cls, _ = ftg.grade(pre, post, ids_map, _graders["models"], _graders["biases"])
        t3 = time.time()
        lut = np.zeros(int(ids_map.max()) + 1, np.uint8)
        if len(ids):
            lut[ids] = cls
        mask = lut[ids_map]
        _, png = cv2.imencode(".png", mask)
        return jsonify(
            model="Find-then-grade: SAM 3 outlines, three step-9 graders averaged (R16c step 9)",
            outlines=int(len(ids)),
            counts={
                n: int((cls == k).sum())
                for k, n in ((1, "intact"), (2, "damaged"), (3, "destroyed"), (0, "not a building"))
            },
            tiled=len(tiles) > 1,
            tiles=len(tiles),
            image_size=[int(h), int(w)],
            seconds={"load": round(t1 - t0, 1), "sam3": round(t2 - t1, 1), "graders": round(t3 - t2, 1)},
            mask_png=base64.b64encode(png.tobytes()).decode(),
            note="A model's estimate, to be checked by people on the ground.",
        )
    finally:
        BUSY.release()


# --- POST /ask: a question about the pair, answered by our 3B ---
SINGLE_CHOICE = """Analyze both the pre-disaster and post-disaster images to answer the following question. Choose the best option from the candidate options provided.

pre-disaster image:
<image>

post-disaster image:
<image>

Question: {prompt}
Options: {options_str}

Your task is to respond with ONLY the capital letter of the correct option (e.g., C). Do not include any explanation or other text."""
FREE = """Analyze both the pre-disaster and post-disaster images to answer the following question.

pre-disaster image:
<image>

post-disaster image:
<image>

Question: {prompt}

Answer in one or two sentences."""
MAX_PIXELS = 768 * 28 * 28


def _fallback_smart_resize(height: int, width: int, min_pixels: int, max_pixels: int, factor: int = 28):
    """Pure-Python equivalent of Qwen2-VL smart_resize when transformers is not installed."""
    h_bar = max(factor, round(height / factor) * factor)
    w_bar = max(factor, round(width / factor) * factor)
    if h_bar * w_bar > max_pixels:
        beta = math.sqrt((height * width) / max_pixels)
        h_bar = max(factor, math.floor(height / beta / factor) * factor)
        w_bar = max(factor, math.floor(width / beta / factor) * factor)
    elif h_bar * w_bar < min_pixels:
        beta = math.sqrt(min_pixels / (height * width))
        h_bar = math.ceil(height * beta / factor) * factor
        w_bar = math.ceil(width * beta / factor) * factor
    return int(h_bar), int(w_bar)


def sized(img, max_pixels=MAX_PIXELS):
    """The image at the 3B's cap, as the laptop test (L3 step 6) and the T4 runs scaled it."""
    if img.width * img.height <= max_pixels:
        return img
    try:
        from transformers.models.qwen2_vl.image_processing_qwen2_vl import smart_resize
        h, w = smart_resize(img.height, img.width, 56 * 56, max_pixels)
    except Exception:
        h, w = _fallback_smart_resize(img.height, img.width, 56 * 56, max_pixels)
    return img.resize((w, h), Image.BICUBIC)


def data_url(arr):
    buf = io.BytesIO()
    sized(Image.fromarray(arr)).save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


@app.post("/ask")
def ask():
    try:
        pre, post = photo(request.files["before"].read()), photo(request.files["after"].read())
        question = request.form["question"].strip()[:500]
    except (KeyError, ValueError) as e:
        return jsonify(error=str(e) if isinstance(e, ValueError) else "Send 'before', 'after' and 'question'."), 400
    if not question:
        return jsonify(error="The 'question' field cannot be empty."), 400
    options = [o.strip() for o in request.form.get("options", "").split("\n") if o.strip()][:8]
    if options:
        text = SINGLE_CHOICE.format(
            prompt=question,
            options_str=" ".join(f"{chr(65 + i)}. {o}" for i, o in enumerate(options)),
        )
    else:
        text = FREE.format(prompt=question)
    if not BUSY.acquire(blocking=False):
        return jsonify(error="The helper is busy with another job."), 409
    try:
        url = ensure_llama("3b")
        images, parts = [data_url(pre), data_url(post)], []
        pieces = text.split("<image>")  # L0 step 2's layout: each '<image>' gap gets its photo
        for n, piece in enumerate(pieces):
            if piece:
                parts.append({"type": "text", "text": piece})
            if n < len(pieces) - 1:
                parts.append({"type": "image_url", "image_url": {"url": images[n]}})
        body = {
            "messages": [{"role": "user", "content": parts}],
            "temperature": 0,
            "top_k": 1,
            "seed": 0,
            "max_tokens": 32 if options else 160,
            "cache_prompt": False,
        }
        t = time.time()
        r = json.loads(
            urllib.request.urlopen(
                urllib.request.Request(
                    f"{url}/v1/chat/completions",
                    json.dumps(body).encode(),
                    {"Content-Type": "application/json"},
                ),
                timeout=1800,
            ).read()
        )
        answer = r["choices"][0]["message"]["content"].strip()
        return jsonify(
            model="Our 3B (c), 4-bit, in llama.cpp",
            answer=answer,
            seconds=round(time.time() - t, 1),
            with_options=bool(options),
            note=(
                "Chosen from the options you gave."
                if options
                else "A free answer: the 3B was trained and tested on multiple-choice questions, so free answers are untested."
            )
            + " A model's estimate, to be checked by people on the ground.",
        )
    finally:
        BUSY.release()


# --- POST /report & GET /report/<job_id>: background report job (A7) ---
def _read_json_field(name: str):
    if name in request.files:
        raw = request.files[name].read().decode("utf-8")
    elif name in request.form:
        raw = request.form[name]
    else:
        raise ValueError(f"Missing required field '{name}'.")
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Field '{name}' is not valid JSON: {exc.msg}.") from exc


@app.post("/report")
def start_report():
    try:
        before_file = request.files["before"]
        after_file = request.files["after"]
        pre = photo(before_file.read())
        post = photo(after_file.read())
    except (KeyError, ValueError) as e:
        return jsonify(error=str(e) if isinstance(e, ValueError) else "Send both photos, 'before' and 'after'."), 400
    if pre.shape != post.shape:
        return jsonify(error="The two photos must be the same size: the model compares them pixel by pixel."), 400
    try:
        buildings = _read_json_field("buildings")
        hotspots = _read_json_field("hotspots")
    except ValueError as e:
        return jsonify(error=str(e)), 400

    event = request.form.get("event", "uploaded_scene").strip() or "uploaded_scene"
    disaster = request.form.get("disaster", "disaster").strip() or "disaster"
    source = request.form.get("source", "other").strip() or "other"
    kind = request.form.get("kind", "outline").strip() or "outline"
    method = request.form.get("method", "find-then-grade").strip() or "find-then-grade"
    requested_mode = request.form.get("mode", "auto").strip().lower() or "auto"
    scene_name = request.form.get("scene_name") or after_file.filename
    before_name = request.form.get("before_name") or before_file.filename

    try:
        state = REPORT_JOBS.start_job(
            pre_rgb=pre,
            post_rgb=post,
            buildings=buildings,
            hotspots=hotspots,
            scene_name=scene_name,
            before_name=before_name,
            event=event,
            disaster=disaster,
            source=source,
            kind=kind,
            method=method,
            requested_mode=requested_mode,
        )
    except JobBusyError:
        return jsonify(
            error="The helper is busy with another job.",
            active_report_job=REPORT_JOBS.active_job_summary(),
        ), 409
    except ValueError as e:
        return jsonify(error=str(e)), 400

    return jsonify(state), 202


@app.get("/report/<job_id>")
def get_report(job_id: str):
    state = REPORT_JOBS.get_job(job_id)
    if state is None:
        return jsonify(error="Report job not found."), 404
    return jsonify(state), 200


# --- A11: Wi-Fi pairing & read-only phone endpoints ---
@app.post("/pair")
def pair_phone():
    if not LAN_STATE["enabled"] or not LAN_STATE["code"]:
        return jsonify(error="Wi-Fi phone pairing mode is off."), 403
    payload = request.get_json(silent=True) or {}
    submitted = str(payload.get("code", request.form.get("code", ""))).strip()
    if not submitted or not secrets.compare_digest(submitted, LAN_STATE["code"]):
        LAN_STATE["failed_attempts"] += 1
        return jsonify(error="Invalid 6-digit pairing code."), 403
    token = secrets.token_urlsafe(32)
    LAN_STATE["tokens"].add(token)
    resp = make_response(
        jsonify(
            paired=True,
            token=token,
            access="read-only",
            note="Read-only phone session active until the helper closes on the laptop.",
        ),
        200,
    )
    resp.set_cookie(PAIR_COOKIE, token, httponly=True, samesite="Strict", path="/")
    return resp


@app.get("/phone/reports")
def phone_list_reports():
    return jsonify(jobs=REPORT_JOBS.list_jobs(), access="read-only"), 200


@app.get("/phone/reports/<job_id>")
def phone_get_report(job_id: str):
    state = REPORT_JOBS.get_job(job_id)
    if state is None:
        return jsonify(error="Report job not found."), 404
    return jsonify(
        job_id=state["job_id"],
        status=state["status"],
        mode=state["mode"],
        is_code_written_fallback=state.get("is_code_written_fallback", False),
        fallback_reason=state.get("fallback_reason"),
        progress=state["progress"],
        scene_name=state["scene_name"],
        reports=state.get("reports", {}),
        number_checks=state.get("number_checks", {}),
        number_check_passed=state.get("number_check_passed"),
        access="read-only",
    ), 200


# --- Static built site serving in --lan mode only ---
@app.get("/")
def serve_root():
    if not LAN_STATE["enabled"] or not LAN_STATE["static_dir"]:
        return jsonify(error="Static site serving is available only in --lan mode."), 404
    return send_from_directory(str(LAN_STATE["static_dir"]), "index.html")


@app.get("/<path:asset_path>")
def serve_static(asset_path: str):
    if not LAN_STATE["enabled"] or not LAN_STATE["static_dir"]:
        return jsonify(error="Not found."), 404
    static_dir = LAN_STATE["static_dir"]
    candidate = (static_dir / asset_path).resolve()
    try:
        candidate.relative_to(static_dir.resolve())
    except ValueError:
        return jsonify(error="Forbidden path."), 403
    if candidate.is_file():
        return send_from_directory(str(static_dir), asset_path)
    return send_from_directory(str(static_dir), "index.html")


def clear_leftovers(ports=(8095, 8096)):
    """Stop any llama-server this helper started earlier (Windows doesn't always stop children)."""
    port_strs = {str(p) for p in ports}
    for p in psutil.process_iter(["name", "cmdline"]):
        try:
            cmd = " ".join(p.info["cmdline"] or [])
            if (p.info["name"] or "").startswith("llama-server") and any(ps in cmd for ps in port_strs):
                p.kill()
                print(f"Stopped a llama-server left from last time (process {p.pid}).")
        except psutil.Error:
            pass


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="CSE499B Group 5 local offline helper server.")
    parser.add_argument(
        "--lan",
        action="store_true",
        default=False,
        help="Open read-only Wi-Fi pairing mode for phones on the laptop LAN IP (off by default).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("HELPER_PORT", CONFIG["port"])),
        help="Port to listen on (default from config.json: 8765).",
    )
    parser.add_argument(
        "--host",
        default=os.environ.get("HELPER_HOST", ""),
        help="Override bind host (defaults to 127.0.0.1, or 0.0.0.0 when --lan is passed).",
    )
    parser.add_argument(
        "--static-dir",
        default=str(HERE.parent / "dist"),
        help="Built static site directory to serve in --lan mode (default: ../dist).",
    )
    return parser.parse_args(argv)


if __name__ == "__main__":
    args = parse_args()
    clear_leftovers()
    if args.lan:
        lan_ip = detect_lan_ip()
        code = enable_lan_mode(lan_ip=lan_ip, port=args.port, static_dir=Path(args.static_dir))
        bind_host = args.host or "0.0.0.0"
        print(f"Local helper on http://127.0.0.1:{args.port} and Wi-Fi LAN http://{lan_ip}:{args.port}.")
        print(f"Phone pairing is ON (read-only). 6-digit pairing code: {code}")
        print("Pairing turns off automatically when you close this window (Ctrl+C).")
    else:
        disable_lan_mode()
        bind_host = args.host or "127.0.0.1"
        print(f"Local helper on http://{bind_host}:{args.port} (this computer only). Stop it with Ctrl+C.")
    try:
        app.run(host=bind_host, port=args.port, threaded=True)
    finally:
        disable_lan_mode()
        stop_llama()
