"""Joins the scene recordings into the demo video: 1920 x 1080, 30 fps, H.264 with a silent AAC track (as CSE499A's
video has an audio track). Scenes play at normal speed; the model's wait is fast-forwarded and its caption says so.

Length rule (Abrar, 1 Dec 2026): about a minute. A little over 60 s is fine. Only if the total would pass 90 s are the
other scenes sped up, all by the same amount, to fit 90 s. (The 24 Nov version was held to exactly 60.0 s.)

    python scripts/demo-video/edit_demo.py [out-name.mp4]     # RUN_ID picks the folder, as in record_demo.mjs
"""
import json
import os
import subprocess
import sys
from pathlib import Path

RUN_ID = os.environ.get("RUN_ID", "2026-12-01")
HERE = Path(__file__).resolve().parents[2] / "checks" / "demo-video" / RUN_ID   # where record_demo.mjs put the scenes
MAX_TOTAL = 90.0
MAX_RUN_SPEED = 5.0
RUN_SHOWN = 3.6                  # the model's wait stays at least this long on screen, so its caption can be read
OUT = HERE / (sys.argv[1] if len(sys.argv) > 1 else "demo.mp4")


def duration(f):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-map", "0:v", "-f", "null", "-", "-progress", "pipe:1"],
                         capture_output=True, text=True).stdout
    t = [l.split("=")[1] for l in out.splitlines() if l.startswith("out_time=")][-1]
    h, m, s = t.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


files = sorted(HERE.glob("scene_*.webm"))
assert len(files) == 9, f"{len(files)} scene files in {HERE}"
durs = {f.stem.split("_", 2)[2]: duration(f) for f in files}
SPEED = {"run": min(MAX_RUN_SPEED, max(2.0, durs["run"] / RUN_SHOWN))}
rest = sum(d for n, d in durs.items() if n != "run")
run_out = durs["run"] / SPEED["run"]
uniform = max(1.0, rest / (MAX_TOTAL - run_out))     # 1.0 unless the whole would pass 90 s
for n in durs:
    if n != "run":
        SPEED[n] = uniform
plan, total = [], 0.0
for f in files:
    name = f.stem.split("_", 2)[2]
    d, k = durs[name], round(SPEED[name], 4)
    plan.append((f, name, d, k, d / k))
    total += d / k
for f, name, d, k, out in plan:
    print(f"{name:8s} {d:6.2f} s  x{k:<6} -> {out:6.2f} s")
print(f"total {total:.2f} s (other scenes x{uniform:.3f})")
assert total <= MAX_TOTAL + 0.05

inputs, chains = [], []
for i, (f, name, d, k, out) in enumerate(plan):
    inputs += ["-i", str(f)]
    chains.append(f"[{i}:v]setpts=(PTS-STARTPTS)/{k},fps=30,scale=1920:1080:flags=lanczos,setsar=1[v{i}]")
joined = "".join(f"[v{i}]" for i in range(len(plan)))
graph = ";".join(chains) + f";{joined}concat=n={len(plan)}:v=1:a=0,format=yuv420p[v]"
cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
       "-filter_complex", graph, "-map", "[v]", "-map", f"{len(plan)}:a",
       "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-r", "30", "-c:a", "aac", "-b:a", "96k",
       "-t", f"{total:.3f}", "-movflags", "+faststart", str(OUT)]
subprocess.run(cmd, check=True)
probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_name,width,height,r_frame_rate",
                        "-of", "json", str(OUT)], capture_output=True, text=True).stdout
info = json.loads(probe)
print(f"wrote {OUT}: {float(info['format']['duration']):.2f} s, {int(info['format']['size']) / 1e6:.1f} MB,",
      [(s["codec_name"], s.get("width"), s.get("height"), s.get("r_frame_rate")) for s in info["streams"]])
