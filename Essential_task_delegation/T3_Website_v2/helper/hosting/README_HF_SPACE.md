---
title: Aftermap Heavy Model Helper
emoji: 🛰️
colorFrom: slate
colorTo: blue
sdk: docker
app_port: 7860
---

# Aftermap Helper: Hosting Beyond Vercel (Future Work A12)

> **Status:** Ready-to-deploy hosting config only. Nothing has been deployed. Keep the Vercel static website (`https://aftermap.vercel.app`) with its in-browser 8-bit U-Net as the default offline-capable path.

Follows [CHAMPION_AUDIT_FIX_PLAN.md](../../../Champion_Task/Champion_Audit_8Dec/CHAMPION_AUDIT_FIX_PLAN.md) section 4b.

## Why Vercel alone is not enough

Vercel serves static files and short CPU serverless functions. It cannot hold SAM 3 (3.45 GB), the three Siamese ResNet-50 graders (300 MB), the 4-bit Qwen2.5-VL-3B (3.27 GB), or the 4-bit Qwen2.5-VL-7B report writer (6.03 GB) in memory.

## Path 1 (Recommended for a public online demo): Hugging Face Space (Docker, CPU first)

1. Create a new **Docker** Hugging Face Space (free CPU Basic 2 vCPU / 16 GB RAM first; upgrade to T4/L4 GPU only if speed is needed).
2. Add Space Secrets (Settings -> Variables and secrets; NEVER commit tokens into git):
   - `HF_TOKEN`: read token for an account that has accepted Meta's gated `facebook/sam3` licence and can pull the private grader repo if not mirrored publicly.
   - `HELPER_EXTRA_ORIGINS`: `https://aftermap.vercel.app` (already set as default in `Dockerfile`).
3. Copy `helper/` files plus `helper/hosting/Dockerfile`, `helper/hosting/start_space.sh`, and this file (renamed to `README.md` in the Space root) into the Space repository.
4. Also copy `Offline_RAG_KR2/disasteller_offline/number_check.py` (or mount `Offline_RAG_KR2`) if running full 7B reports; without the 7B GGUF files, `POST /report` automatically returns the clearly labelled deterministic code-written summary checked against the building table.
5. Note on latency and storage:
   - Free CPU Spaces run find-then-grade in roughly 3 minutes per photo (similar to Abrar's laptop) and sleep after inactivity.
   - Public Hugging Face model repos do not count toward the 100 GB private storage cap; check `usedStorage` before uploading GGUFs and verify the Qwen2.5-VL-3B Research Licence before making 3B GGUF files public.

## Path 2 (Lowest effort for a live booth demo): Laptop Helper through a Tunnel

Run the helper on the booth laptop and expose it temporarily through Cloudflare Tunnel (never without strict origin checks!):

```powershell
# 1. Allow the public Vercel site in addition to localhost:
$env:HELPER_EXTRA_ORIGINS = "https://aftermap.vercel.app"

# 2. Start the helper on loopback (127.0.0.1:8765):
& "D:\CSE499AB_project\cse499\Scripts\python.exe" helper.py

# 3. In a second terminal, open a temporary HTTPS tunnel:
cloudflared tunnel --url http://127.0.0.1:8765
```

Stop `cloudflared` and close the helper immediately after the booth session.

## Path 3 (Production scale-to-zero GPU): Google Cloud Run

The same `Dockerfile` runs on Cloud Run (`--port 7860 --memory 16Gi --concurrency 1`). Set `--max-instances` to cap spend and mount model weights from Cloud Storage or persistent volume.
