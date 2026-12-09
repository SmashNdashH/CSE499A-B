# Hugging Face Spaces / Container hosting prep for the Aftermap local helper (Future Work A12).
# Follows CHAMPION_AUDIT_FIX_PLAN.md section 4b: CPU-first Docker Space exposing /status, /map,
# /ask, and /report (with automatic code-written summary fallback when 7B GGUF is absent).
# Do NOT bake gated weights (SAM 3) or API tokens into this image; supply HF_TOKEN as a Space secret.

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=7860 \
    HELPER_HOST=0.0.0.0 \
    HELPER_PORT=7860 \
    HELPER_EXTRA_ORIGINS=https://aftermap.vercel.app \
    MODELS_DIR=/data/models

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    ca-certificates \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Non-root user required by Hugging Face Spaces Docker SDK
RUN useradd -m -u 1000 user
WORKDIR /app

# Install CPU PyTorch + core helper dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir \
    flask==3.1.0 \
    gunicorn==23.0.0 \
    numpy==1.26.4 \
    scipy==1.13.1 \
    pillow==10.4.0 \
    opencv-python-headless==4.10.0.84 \
    psutil==6.1.0 \
    huggingface_hub==0.26.2 && \
    pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu \
    torch==2.5.1 \
    torchvision==0.20.1

# Copy helper modules (build context: Essential_task_delegation/T3_Website_v2/helper)
COPY helper.py ftg.py tiling.py report_job.py config.json models.manifest.json /app/
COPY hosting/start_space.sh /app/start_space.sh
RUN chmod +x /app/start_space.sh && mkdir -p /data/models /app/tmp/jobs && chown -R user:user /app /data

USER user
EXPOSE 7860

ENTRYPOINT ["/app/start_space.sh"]
