#!/usr/bin/env bash
set -euo pipefail

# Runtime startup script for Hugging Face Spaces / Cloud Run container (Future Work A12).
# Writes a container-scoped config.json under /tmp/helper_config.json pointing at $MODELS_DIR,
# keeps strict origin checks enabled, and starts the single-worker threaded helper server
# (one heavy model in RAM at a time).

MODELS_DIR="${MODELS_DIR:-/data/models}"
HELPER_PORT="${HELPER_PORT:-7860}"
HELPER_THREADS="${HELPER_THREADS:-4}"
CONFIG_OUT="/tmp/helper_config.json"

python - <<PY
import json, os
from pathlib import Path

models_dir = Path(os.environ.get("MODELS_DIR", "/data/models"))
port = int(os.environ.get("HELPER_PORT", "7860"))
threads = int(os.environ.get("HELPER_THREADS", "4"))

cfg = {
    "port": port,
    "allowed_origins": [
        "https://aftermap.vercel.app",
        "http://127.0.0.1:3000",
        "http://localhost:3000",
        "http://127.0.0.1:4173",
        "http://localhost:4173",
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    "max_upload_mb": 20,
    "max_image_px": 4096,
    "threads": threads,
    "models": {
        "grader_42": str(models_dir / "t3-helper-models/grader_step9_seed42.pth"),
        "grader_43": str(models_dir / "t3-helper-models/grader_step9_seed43.pth"),
        "grader_44": str(models_dir / "t3-helper-models/grader_step9_seed44.pth"),
        "calibration": str(models_dir / "t3-helper-models/calibration_step9.json"),
        "llama_server": str(models_dir / "llama.cpp/llama-server"),
        "3b_language": str(models_dir / "gguf/3b-c-Q4_K_M.gguf"),
        "3b_image": str(models_dir / "gguf/mmproj-3b-c-f16.gguf"),
        "7b_language": str(models_dir / "gguf/7b-l0s2-Q4_K_M.gguf"),
        "7b_image": str(models_dir / "gguf/mmproj-7b-l0s2-f16.gguf"),
    },
    "report_flow": {
        "flow_python": os.environ.get("FLOW_PYTHON", ""),
        "disasteller_dir": os.environ.get("DISASTELLER_DIR", ""),
        "guideline_index_dir": os.environ.get("GUIDELINE_INDEX_DIR", ""),
    },
}
Path("${CONFIG_OUT}").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
print(f"Wrote container helper config to ${CONFIG_OUT} (port={port}, models_dir={models_dir})")
PY

export HELPER_CONFIG="${CONFIG_OUT}"
exec gunicorn \
    --bind "0.0.0.0:${HELPER_PORT}" \
    --workers 1 \
    --threads 4 \
    --timeout 1800 \
    helper:app
