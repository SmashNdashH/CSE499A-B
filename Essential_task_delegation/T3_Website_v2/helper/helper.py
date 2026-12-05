# The local helper: a small server on this computer only (127.0.0.1), which the website calls for what a browser
# can't run: the full damage map on sharper photos (SAM 3 + the three step-9 graders), and questions answered by our
# 3B through llama.cpp. Reports come next. One heavy model is held at a time, so it fits a 16 GB laptop.
#   python helper.py            (or double-click start-helper.cmd)
# The plan: ../../System_Architecture_Plan.md; the checks: README.md beside this file.
import base64
import io
import json
import shutil
import subprocess
import threading
import time
import urllib.request
from pathlib import Path

import cv2
import numpy as np
import psutil
from flask import Flask, jsonify, request
from PIL import Image

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
MODELS = {k: Path(v) for k, v in CONFIG["models"].items()}
TMP = HERE / "tmp"
shutil.rmtree(TMP, ignore_errors=True)                     # emptied on every start
TMP.mkdir()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = CONFIG["max_upload_mb"] * 1024 * 1024
BUSY = threading.Lock()                                    # one job at a time: the models share the laptop's memory
STATE = {"loaded": None, "job": None}


# ── Who may call it: the site's own addresses only ──
@app.after_request
def cors(resp):
    origin = request.headers.get("Origin")
    if origin in CONFIG["allowed_origins"]:
        resp.headers["Access-Control-Allow-Origin"] = origin
        resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
        resp.headers["Vary"] = "Origin"
    return resp


@app.before_request
def only_the_site():
    origin = request.headers.get("Origin")
    if request.method == "OPTIONS":
        return ("", 204) if origin in CONFIG["allowed_origins"] else ("", 403)
    if origin and origin not in CONFIG["allowed_origins"]:
        return jsonify(error="This helper answers only the website on this computer."), 403
    return None


def photo(data):
    """PNG or JPEG bytes -> an RGB array; anything else is refused."""
    if not (data[:8] == b"\x89PNG\r\n\x1a\n" or data[:3] == b"\xff\xd8\xff"):
        raise ValueError("Only PNG and JPEG photos are accepted.")
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if img is None or max(img.shape[:2]) > 4096:
        raise ValueError("The photo could not be read, or is larger than 4096 px.")
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


# ── Models: one heavy model at a time ──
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


def ensure_map_models():
    import ftg
    stop_llama()
    if not _graders:
        _graders["models"], _graders["biases"] = ftg.load_graders(
            {s: MODELS[f"grader_{s}"] for s in (42, 43, 44)}, MODELS["calibration"])
    ftg.load_sam3()
    STATE["loaded"] = "SAM 3 and the three graders"
    return ftg


def ensure_llama(which, port=8096):
    """Starts llama-server with the 3B ("3b") or the 7B ("7b"), freeing SAM 3 first."""
    if _server["which"] == which and _server["proc"] and _server["proc"].poll() is None:
        return f"http://127.0.0.1:{port}"
    import ftg
    ftg.unload_sam3()
    stop_llama()
    cmd = [str(MODELS["llama_server"]), "-m", str(MODELS[f"{which}_language"]), "--mmproj", str(MODELS[f"{which}_image"]),
           "--host", "127.0.0.1", "--port", str(port), "-np", "1", "--jinja", "-t", str(CONFIG["threads"])]
    cmd += ["-c", "4096", "--image-max-tokens", "768"] if which == "3b" else ["-c", "16384"]
    _server["proc"] = subprocess.Popen(cmd, stdout=open(TMP / f"llama_{which}.log", "w"), stderr=subprocess.STDOUT)
    _server["which"] = which
    t0 = time.time()
    while time.time() - t0 < 600:
        try:
            if urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2).status == 200:
                STATE["loaded"] = f"the {which.upper()} in llama-server"
                return f"http://127.0.0.1:{port}"
        except Exception:
            time.sleep(1)
    raise RuntimeError(f"llama-server with the {which} did not start in 10 minutes")


# ── GET /status ──
@app.get("/status")
def status():
    found = {k: {"found": p.exists(), "gb": round(p.stat().st_size / 1e9, 2) if p.exists() else None} for k, p in MODELS.items()}
    can = {"map": all(found[f"grader_{s}"]["found"] for s in (42, 43, 44)) and found["calibration"]["found"],
           "ask": all(found[k]["found"] for k in ("llama_server", "3b_language", "3b_image")),
           "report": False}                                 # the report job is the next step
    import importlib.util
    if importlib.util.find_spec("sam3") is None:          # installed? (importing it here would need ftg's CPU stand-ins)
        can["map"] = False
    return jsonify(helper="CSE499B Group 5 local helper", models=found, can=can, loaded=STATE["loaded"],
                   busy=BUSY.locked(), free_memory_gb=round(psutil.virtual_memory().available / 1e9, 2))


# ── POST /map: the full map for sharper photos ──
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
        t0 = time.time()
        ftg = ensure_map_models()
        t1 = time.time()
        ids_map = ftg.segment(pre)
        t2 = time.time()
        ids, cls, p = ftg.grade(pre, post, ids_map, _graders["models"], _graders["biases"])
        t3 = time.time()
        mask = np.zeros(ids_map.shape, np.uint8)            # 0 background, 1 intact, 2 damaged, 3 destroyed
        lut = np.zeros(int(ids_map.max()) + 1, np.uint8)
        lut[ids] = cls
        mask = lut[ids_map]
        ok, png = cv2.imencode(".png", mask)
        return jsonify(model="Find-then-grade: SAM 3 outlines, three step-9 graders averaged (R16c step 9)",
                       outlines=int(len(ids)), counts={n: int((cls == k).sum()) for k, n in ((1, "intact"), (2, "damaged"), (3, "destroyed"), (0, "not a building"))},
                       seconds={"load": round(t1 - t0, 1), "sam3": round(t2 - t1, 1), "graders": round(t3 - t2, 1)},
                       mask_png=base64.b64encode(png.tobytes()).decode(),
                       note="A model's estimate, to be checked by people on the ground.")
    finally:
        BUSY.release()


# ── POST /ask: a question about the pair, answered by our 3B ──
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


def sized(img, max_pixels=MAX_PIXELS):
    """The image at the 3B's cap, as the laptop test (L3 step 6) and the T4 runs scaled it."""
    from transformers.models.qwen2_vl.image_processing_qwen2_vl import smart_resize
    if img.width * img.height <= max_pixels:
        return img
    h, w = smart_resize(img.height, img.width, 56 * 56, max_pixels)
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
    options = [o.strip() for o in request.form.get("options", "").split("\n") if o.strip()][:8]
    if options:
        text = SINGLE_CHOICE.format(prompt=question, options_str=" ".join(f"{chr(65 + i)}. {o}" for i, o in enumerate(options)))
    else:
        text = FREE.format(prompt=question)
    if not BUSY.acquire(blocking=False):
        return jsonify(error="The helper is busy with another job."), 409
    try:
        url = ensure_llama("3b")
        images, parts = [data_url(pre), data_url(post)], []
        pieces = text.split("<image>")                     # L0 step 2's layout: each '<image>' gap gets its photo
        for n, piece in enumerate(pieces):
            if piece:
                parts.append({"type": "text", "text": piece})
            if n < len(pieces) - 1:
                parts.append({"type": "image_url", "image_url": {"url": images[n]}})
        body = {"messages": [{"role": "user", "content": parts}], "temperature": 0, "top_k": 1, "seed": 0,
                "max_tokens": 32 if options else 160, "cache_prompt": False}
        t = time.time()
        r = json.loads(urllib.request.urlopen(urllib.request.Request(f"{url}/v1/chat/completions", json.dumps(body).encode(),
                                                                     {"Content-Type": "application/json"}), timeout=1800).read())
        answer = r["choices"][0]["message"]["content"].strip()
        return jsonify(model="Our 3B (c), 4-bit, in llama.cpp", answer=answer, seconds=round(time.time() - t, 1),
                       with_options=bool(options),
                       note=("Chosen from the options you gave." if options else
                             "A free answer: the 3B was trained and tested on multiple-choice questions, so free answers are untested.")
                       + " A model's estimate, to be checked by people on the ground.")
    finally:
        BUSY.release()


def clear_leftovers(port=8096):
    """A llama-server this helper started last time, if its window was closed: Windows doesn't stop children with it."""
    for p in psutil.process_iter(["name", "cmdline"]):
        try:
            if (p.info["name"] or "").startswith("llama-server") and str(port) in " ".join(p.info["cmdline"] or []):
                p.kill()
                print(f"Stopped a llama-server left from last time (process {p.pid}).")
        except psutil.Error:
            pass


if __name__ == "__main__":
    clear_leftovers()
    print(f"Local helper on http://127.0.0.1:{CONFIG['port']} (this computer only). Stop it with Ctrl+C.")
    try:
        app.run(host="127.0.0.1", port=CONFIG["port"], threaded=True)
    finally:
        stop_llama()
