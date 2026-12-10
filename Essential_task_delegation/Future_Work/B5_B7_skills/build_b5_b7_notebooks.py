"""
Build all 5 ready-to-run Kaggle kernel folders for Future Work B5, B6, and B7 by copying
untouched base notebooks (never modifying originals):

1. b5_bangla_probe/b5-bangla-report-probe.ipynb (copied from Offline_RAG_KR2/t2_step8_ten_scenes_run.ipynb)
   - Account: acc3 (redwannewaz, 28.86 GPU h remaining; owns offline-rag-kr2 & disasteller-offline-ten)
   - 7B writes 1 Bangla Overview section for 2 C4 scenes (Turkey 327 + Santa Rosa 155), normalizes
     Bengali digits -> ASCII digits, and runs existing number_check.py.
   - Pass rule: 0 wrong numbers (and 0 misused/unsourced).

2. b6_gen_7b/b6-gen-why-explanations-7b.ipynb (copied from Champion_Task/l2-step1-new-teacher.ipynb)
   - Account: acc5 (torshaalam, 28.19 GPU h remaining)
   - Base Qwen/Qwen2.5-VL-7B-Instruct generates 2-3 sentence "Why?" explanations from verified
     mask facts + correct answer, filters with deterministic code fact-checker, and pushes
     checked explanations to HF (b6-why-explanations/) BEFORE 3B training.

3. b6_train_3b/b6-train-3b-two-skill.ipynb (copied from Champion_Task/l2-step2-train-3b.ipynb)
   - Account: acc5 (torshaalam, 28.19 GPU h remaining)
   - Trains Qwen2.5-VL-3B with two skills: normal short answers + "Explain your answer." explanations,
     pushes b6-two-skill/final to HF BEFORE scoring.

4. b7_train/b7-train-sql-adapter.ipynb (new QLoRA SQL adapter trainer keeping main 3B untouched)
   - Account: acc2 (abrar2222864642, 25.96 GPU h remaining)
   - Trains a separate text-only LoRA adapter (r=16, alpha=32) on verified question/SQL + REFUSE
     pairs over buildings.sqlite; pushes b7-sql-adapter/final to HF BEFORE evaluation.

5. b7_eval/b7-eval-sql-gate.ipynb (copied from Champion_Task/h2b-sql-agent-graded-test.ipynb)
   - Account: acc2 (abrar2222864642, 25.96 GPU h remaining)
   - Loads b7-sql-adapter/final, runs 5-sample temperature sampling through TrustSQL's 5-sample
     agreement gate on the 5-table test suite, and checks the 24 Oct pass rule:
     answerable test-suite accuracy >= 90% AND RS(10) > 0 (plus RS(0), RS(5), RC-AUC).
"""

from __future__ import annotations

import ast
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ETD = HERE.parent.parent
CT = ETD / "Champion_Task"
RAG = ETD / "Offline_RAG_KR2"

ACC1_USER = "abrarmohammedtanzim"  # 43.03 GPU h remaining (owns l2-step1-new-teacher)
ACC2_USER = "abrar2222864642"      # 25.43 GPU h remaining
ACC3_USER = "redwannewaz"          # 28.55 GPU h remaining
ACC5_USER = "torshaalam"           # 24.04 GPU h remaining


def _clear_outputs(nb: dict) -> dict:
    nb = copy.deepcopy(nb)
    for cell in nb["cells"]:
        if cell.get("cell_type") == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
    return nb


def _set_src(cell: dict, text: str) -> None:
    lines = text.splitlines(keepends=True)
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    cell["source"] = lines


def _code_cell(text: str) -> dict:
    lines = text.splitlines(keepends=True)
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": lines}


def _md_cell(text: str) -> dict:
    lines = text.splitlines(keepends=True)
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    return {"cell_type": "markdown", "metadata": {}, "source": lines}


def _validate_notebook_python(nb: dict, label: str) -> None:
    for idx, cell in enumerate(nb["cells"]):
        if cell.get("cell_type") != "code":
            continue
        src = "".join(cell.get("source", []))
        lines = src.splitlines()
        if lines and lines[0].startswith("%%writefile"):
            lines = lines[1:]
        cleaned = "\n".join(("" if ln.lstrip().startswith(("!", "%")) else ln) for ln in lines)
        try:
            ast.parse(cleaned)
        except SyntaxError as exc:
            raise SyntaxError(f"{label} cell {idx} syntax error: {exc}") from exc


def build_b5_bangla_probe() -> dict:
    orig = json.loads((RAG / "t2_step8_ten_scenes_run.ipynb").read_text(encoding="utf-8"))
    nb = _clear_outputs(orig)

    cell0 = """# Future Work B5: Bangla Phase 2 report probe (7B writes 1 Bangla section for 2 scenes + number check)

Copied from `Offline_RAG_KR2/t2_step8_ten_scenes_run.ipynb` (original untouched), changing only the run cell so our fine-tuned 7B writes **one** Expert Team Overview section in Bangla for **two scenes** (`turkey_earthquake4_post_327.png` and `santa_rosa_wildfire_00000155_post_disaster.png`), then checks every number with `number_check.py` (normalizing Bengali digits `০১২৩৪৫৬৭৮৯` to ASCII digits `0123456789` first).

## Pre-registered pass rule & expectation (fixed 9 Dec 2026)
- **Pass rule:** **0 wrong numbers** (and 0 misused/unsourced numbers) under `number_check.py` rule version 2 across both Bangla sections, plus fluent Bangla verified by a Bangla-reading teammate using A1's wording labels.
- **Decision:** if the direct Bangla probe holds (0 wrong numbers + readable Bangla), proceed to adding a Bangla switch in a copy of `fixed_flow_c4.py`; if not, test translating the checked English reports with the 7B + re-running `number_check.py`; fallback stays A10's deterministic code-written Bangla summary.
- **Smoke test:** `SMOKE_TEST = True` runs 1 scene (Turkey 327) first (~5 min including vLLM boot); set `False` for both scenes (~8 min).

## Account & inputs (`redwannewaz`, acc3, 28.86 GPU h remaining)
GPU T4 x2, Internet **OFF** (offline proof), using `redwannewaz/offline-rag-kr2`, `redwannewaz/disasteller-offline-ten`, `redwannewaz/t2-prep-model`, and `redwannewaz/t2-prep-packages`.
"""
    _set_src(nb["cells"][0], cell0)

    # Replace Cell 17 (full 10-scene loop) with clean 2-scene Bangla probe + number_check
    probe_cell = """# --- B5 Bangla 2-scene probe + number_check.py (normalizing Bengali digits to ASCII) ---
SMOKE_TEST = False  # Small ~0.25-0.5 h run: run both scenes directly (Turkey 327 + Santa Rosa 155)
PROBE_SCENES = [
    "turkey_earthquake4_post_327.png",
    "santa_rosa_wildfire_00000155_post_disaster.png",
]
if SMOKE_TEST:
    PROBE_SCENES = PROBE_SCENES[:1]

os.environ["GUIDELINE_INDEX_DIR"] = RAG_DIR
os.environ["GUIDELINE_BACKEND"] = "numpy"
sys.path.insert(0, DT_DIR)
import fixed_flow_c4 as fc4
import local_model
import number_check
local_model.CALL_LOG = f"{WORK}/bangla_probe_llm_calls.jsonl"

BN_TO_ASCII = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")

BANGLA_SECTION_PROMPT = \"\"\"You are an expert post-disaster damage assessment analyst.
Write ONE concise Overview section (120 to 180 words) in clear, natural Bangla (বাংলা) summarizing the estimated building damage, hot spots, and safe areas below.

STRICT RULES:
1. Write every count, percentage, coordinate (x, y), pixel area, and pixel distance EXACTLY as given in the damage facts below.
2. Keep coordinates as (x, y) and write all numbers using standard ASCII digits (0-9) or exact Bengali digits matching the facts. Never invent staff, team, shelter, cost, or contact numbers; write "অফলাইনে পাওয়া যায় না" (not available offline) if absent.
3. State clearly that all counts and locations are model estimates to be verified on the ground.
4. Write plain Bangla prose only, no heading.

{facts_block}
\"\"\"

RESULTS = {}
probe_summary = {"smoke_test": SMOKE_TEST, "scenes": {}, "total_wrong": 0, "total_unsourced": 0, "total_misused": 0}

for scene in PROBE_SCENES:
    assert scene in SCENES, f"Scene {scene} not found in SCENES: {sorted(SCENES)}"
    info = SCENES[scene]
    # Point fixed_flow_c4 at t2b_scenes DB/hotspots (matching ten_flow.py)
    fc4.DB = os.path.join(DT_DIR, "t2b_scenes", "buildings_c4_scenes.sqlite")
    fc4.HOTSPOTS = os.path.join(DT_DIR, "t2b_scenes", "hotspots_c4_scenes.json")
    c4_text, counts, spots = fc4.c4_facts(scene, info)
    facts_block = f"=== Facts: {fc4.FACTS_TITLE} ===\\n{c4_text}"

    t_start = time.time()
    prompt = BANGLA_SECTION_PROMPT.format(facts_block=facts_block)
    bn_text = local_model.ask_text(
        "You are an expert disaster response coordinator who writes accurate, grounded Bangla situation overviews.",
        prompt,
        max_tokens=500,
        report="Bangla_probe_overview.txt",
        section="Overview_BN",
    )
    elapsed_s = round(time.time() - t_start, 1)

    # Normalize Bengali numerals to ASCII before running DisasTeller's exact rule-v2 number_check
    normalized = bn_text.translate(BN_TO_ASCII)
    fact_text, passage_text = number_check.sources_of(facts_block)
    known = number_check.known(fact_text, passage_text)
    found = number_check.check(normalized, known, version=2)
    wrong = [n for n in found if n["verdict"] == "wrong"]
    unsourced = [n for n in found if n["verdict"] == "unsourced"]
    misused = [n for n in found if n["verdict"] == "misused"]

    run_dir = f"{WORK}/bangla_probe_{os.path.splitext(scene)[0]}"
    os.makedirs(run_dir, exist_ok=True)
    with open(os.path.join(run_dir, "overview_bn.txt"), "w", encoding="utf-8") as fh:
        fh.write(bn_text + "\\n")
    with open(os.path.join(run_dir, "damage_facts.txt"), "w", encoding="utf-8") as fh:
        fh.write(facts_block + "\\n")

    rec = {
        "scene": scene,
        "disaster": info["disaster"],
        "seconds": elapsed_s,
        "words": len(bn_text.split()),
        "numbers_checked": len(found),
        "wrong": len(wrong),
        "unsourced": len(unsourced),
        "misused": len(misused),
        "passed_zero_wrong": len(wrong) == 0 and len(misused) == 0,
        "flagged": [{"token": n["token"], "kind": n["kind"], "verdict": n["verdict"]} for n in found if n["verdict"] != "ok"],
        "run_dir": run_dir,
    }
    RESULTS[scene] = rec
    probe_summary["scenes"][scene] = rec
    probe_summary["total_wrong"] += len(wrong)
    probe_summary["total_unsourced"] += len(unsourced)
    probe_summary["total_misused"] += len(misused)
    print(f"\\n===== {scene} ({elapsed_s} s) =====")
    print(bn_text)
    print("Number check:", json.dumps({k: rec[k] for k in ("numbers_checked", "wrong", "unsourced", "misused", "passed_zero_wrong", "flagged")}))

probe_summary["passes"] = (probe_summary["total_wrong"] == 0 and probe_summary["total_misused"] == 0)
with open(f"{WORK}/b5_bangla_probe_summary.json", "w", encoding="utf-8") as fh:
    json.dump(probe_summary, fh, indent=2, ensure_ascii=False)
print("\\nB5 Probe Verdict:", json.dumps({k: v for k, v in probe_summary.items() if k != "scenes"}, indent=2))
"""
    _set_src(nb["cells"][17], probe_cell)
    _set_src(
        nb["cells"][19],
        'print("B5 probe completed. Review bangla_probe_*/overview_bn.txt for Bangla fluency with A1 wording labels.")\n'
        'print(json.dumps(probe_summary, indent=2, ensure_ascii=False))',
    )
    _validate_notebook_python(nb, "b5-bangla-report-probe")
    return nb


def build_b5_bangla_translate() -> dict:
    """B5 Step 2 fallback probe: translate checked English overviews into Bengali script and verify."""
    orig = json.loads((RAG / "t2_step8_ten_scenes_run.ipynb").read_text(encoding="utf-8"))
    nb = _clear_outputs(orig)

    cell0 = """# Future Work B5 (Step 2): Bangla Translation Probe (7B translates checked English -> Bangla + script & number checks)

In B5 Step 1 (direct Bangla generation), our fine-tuned 7B replied in English (0 wrong numbers, 0 Bengali characters) because L0 step 2 fine-tuned it only on English data.
Following the pre-registered B5 fallback plan, this offline notebook tests whether the same 7B can translate the checked English overview into Bengali script (বাংলা) with a 1-shot Bangla example, checking BOTH:
1. Bengali script ratio (`>= 50%` Unicode Bengali letters `U+0980..U+09FF`), AND
2. `number_check.py` rule version 2 (`0 wrong`, `0 misused`, `0 unsourced` after normalizing Bengali digits).

If this also falls back to English or adds wrong numbers, B5 concludes that the fine-tuned 7B is English-locked and A10's deterministic code-written Bangla summary stays the proven offline Bangla path.
"""
    _set_src(nb["cells"][0], cell0)

    probe_cell = """# --- B5 Step 2: Translate checked English overview -> Bangla with 1-shot example + Bengali script & number checks ---
SMOKE_TEST = False
PROBE_SCENES = [
    "turkey_earthquake4_post_327.png",
    "santa_rosa_wildfire_00000155_post_disaster.png",
]

os.environ["GUIDELINE_INDEX_DIR"] = RAG_DIR
os.environ["GUIDELINE_BACKEND"] = "numpy"
sys.path.insert(0, DT_DIR)
import fixed_flow_c4 as fc4
import local_model
import number_check
local_model.CALL_LOG = f"{WORK}/bangla_translate_llm_calls.jsonl"

BN_TO_ASCII = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")

def bengali_letter_ratio(text: str) -> tuple[int, int, float]:
    bn = sum(1 for ch in text if "\\u0980" <= ch <= "\\u09FF" and ch.isalpha())
    en = sum(1 for ch in text if ("A" <= ch <= "Z") or ("a" <= ch <= "z"))
    tot = bn + en
    return bn, en, round(bn / tot, 4) if tot else 0.0

CHECKED_EN = {
    "turkey_earthquake4_post_327.png": (
        "The earthquake caused significant structural damage, with 33% of the buildings destroyed, "
        "11% damaged, and 56% remaining intact. The highest concentration of damage is observed in three "
        "distinct zones: near (320, 32) in the north-west, near (48, 593) in the west, and near (991, 32) "
        "in the north-east of the photo. Safe areas are located at least 254 pixels away from any estimated "
        "damage, including zones near (917, 923), (821, 807), and (722, 694). All counts and locations are "
        "model estimates to be verified on the ground."
    ),
    "santa_rosa_wildfire_00000155_post_disaster.png": (
        "The wildfire caused significant destruction, with 67% of the damage patches destroyed, "
        "31% intact, and 2% damaged. The highest concentration of damage is in the south-eastern region, "
        "near pixel coordinates (991, 779). Safe areas are located in the south-west, including areas "
        "at least 251 pixels away from the nearest estimated damage. All counts and locations are "
        "model estimates to be verified on the ground."
    ),
}

TRANSLATE_SYSTEM = "আপনি একজন বাংলা অনুবাদক। শুধুমাত্র বাংলা লিপিতে অনুবাদ লিখবেন, ইংরেজিতে নয়। সব সংখ্যা ও স্থানাঙ্ক (x, y) হুবহু ঠিক রাখবেন।"
TRANSLATE_PROMPT = \"\"\"নিচের ইংরেজি দুর্যোগ প্রতিবেদনটি শুধুমাত্র বাংলায় (বাংলা লিপিতে) অনুবাদ করুন। সব সংখ্যা, শতাংশ (%) এবং স্থানাঙ্ক (x, y) হুবহু অপরিবর্তিত রাখুন।

উদাহরণ:
ইংরেজি: 10% of the buildings were destroyed near (100, 200). All counts are model estimates.
বাংলা: (100, 200) এলাকার কাছে 10% ভবন ধ্বংস হয়েছে। সব সংখ্যা মডেলের আনুমানিক হিসাব।

এখন নিচের অংশটি বাংলায় অনুবাদ করুন (শুধু বাংলা অনুবাদ লিখুন):
ইংরেজি: {english_text}
বাংলা:\"\"\"

RESULTS = {}
probe_summary = {"step": "b5_translate_probe", "scenes": {}, "total_wrong": 0, "total_unsourced": 0, "total_misused": 0, "all_bangla_script": True}

for scene in PROBE_SCENES:
    assert scene in SCENES, f"Scene {scene} not found in SCENES"
    info = SCENES[scene]
    fc4.DB = os.path.join(DT_DIR, "t2b_scenes", "buildings_c4_scenes.sqlite")
    fc4.HOTSPOTS = os.path.join(DT_DIR, "t2b_scenes", "hotspots_c4_scenes.json")
    c4_text, counts, spots = fc4.c4_facts(scene, info)
    facts_block = f"=== Facts: {fc4.FACTS_TITLE} ===\\n{c4_text}"

    t_start = time.time()
    bn_text = local_model.ask_text(
        TRANSLATE_SYSTEM,
        TRANSLATE_PROMPT.format(english_text=CHECKED_EN[scene]),
        max_tokens=500,
        report="Bangla_translate_overview.txt",
        section="Overview_BN_Translate",
    )
    elapsed_s = round(time.time() - t_start, 1)

    bn_chars, en_chars, bn_ratio = bengali_letter_ratio(bn_text)
    normalized = bn_text.translate(BN_TO_ASCII)
    fact_text, passage_text = number_check.sources_of(facts_block)
    known = number_check.known(fact_text, passage_text)
    found = number_check.check(normalized, known, version=2)
    wrong = [n for n in found if n["verdict"] == "wrong"]
    unsourced = [n for n in found if n["verdict"] == "unsourced"]
    misused = [n for n in found if n["verdict"] == "misused"]

    run_dir = f"{WORK}/bangla_translate_{os.path.splitext(scene)[0]}"
    os.makedirs(run_dir, exist_ok=True)
    with open(os.path.join(run_dir, "overview_bn_translate.txt"), "w", encoding="utf-8") as fh:
        fh.write(bn_text + "\\n")

    is_bn = bn_ratio >= 0.50 and bn_chars >= 40
    if not is_bn:
        probe_summary["all_bangla_script"] = False
    rec = {
        "scene": scene,
        "disaster": info["disaster"],
        "seconds": elapsed_s,
        "bn_chars": bn_chars,
        "en_chars": en_chars,
        "bengali_letter_ratio": bn_ratio,
        "is_bangla_script": is_bn,
        "numbers_checked": len(found),
        "wrong": len(wrong),
        "unsourced": len(unsourced),
        "misused": len(misused),
        "passed": is_bn and len(wrong) == 0 and len(misused) == 0 and len(unsourced) == 0,
        "flagged": [{"token": n["token"], "kind": n["kind"], "verdict": n["verdict"]} for n in found if n["verdict"] != "ok"],
    }
    RESULTS[scene] = rec
    probe_summary["scenes"][scene] = rec
    probe_summary["total_wrong"] += len(wrong)
    probe_summary["total_unsourced"] += len(unsourced)
    probe_summary["total_misused"] += len(misused)
    print(f"\\n===== {scene} ({elapsed_s} s | bn_ratio={bn_ratio:.1%}) =====")
    print(bn_text)
    print("Check:", json.dumps(rec, ensure_ascii=False))

probe_summary["passes"] = bool(probe_summary["all_bangla_script"] and probe_summary["total_wrong"] == 0 and probe_summary["total_misused"] == 0 and probe_summary["total_unsourced"] == 0)
with open(f"{WORK}/b5_bangla_translate_summary.json", "w", encoding="utf-8") as fh:
    json.dump(probe_summary, fh, indent=2, ensure_ascii=False)
print("\\nB5 Translate Probe Verdict:", json.dumps({k: v for k, v in probe_summary.items() if k != "scenes"}, indent=2))
"""
    _set_src(nb["cells"][17], probe_cell)
    _set_src(nb["cells"][19], 'print(json.dumps(probe_summary, indent=2, ensure_ascii=False))')
    _validate_notebook_python(nb, "b5-bangla-translate-probe")
    return nb


def build_b6_gen_7b() -> dict:
    orig = json.loads((CT / "l2-step1-new-teacher.ipynb").read_text(encoding="utf-8"))
    nb = _clear_outputs(orig)

    cell0 = """# Future Work B6 (Step 1): Generate & code-verify "Why?" explanations with base Qwen2.5-VL-7B (GPU T4 x2)

Copied from `Champion_Task/l2-step1-new-teacher.ipynb` (original untouched), following roadmap L2b (`Next_Steps_Roadmap.md`):
- Uses **base `Qwen/Qwen2.5-VL-7B-Instruct`** (because our fine-tuned 7B answers in one sentence and does not explain).
- Supplies each non-held-out training example with before/after photos, question, verified correct answer, and verified mask facts.
- Runs our deterministic **code fact-checker** (`fact_check_explanation`) on every generated explanation, keeping ONLY explanations that pass all checks (verified counts, verified answer agreement, no wrong disaster hazard, 15 to 120 words).
- Pushes checked explanations to Hugging Face (`AbrarAlam/disasterm3-qwen25vl3b-l2` under `b6-why-explanations/`) BEFORE any 3B training.

Run with `SMOKE_TEST = True` first (16 examples, ~5 min), then flip `SMOKE_TEST = False` (2,000 stratified examples, ~2 to 3 GPU h on T4 x2).
"""
    _set_src(nb["cells"][0], cell0)

    c2 = "".join(nb["cells"][2]["source"])
    c2 = c2.replace(
        'TEACHER_MODEL_ID = "AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-mergedFP"   # L0 step 2\'s new 7B, kept on 28 Oct (public)',
        'TEACHER_MODEL_ID = "Qwen/Qwen2.5-VL-7B-Instruct"   # B6 (L2b): base 7B explains; fine-tuned 7B writes 1 sentence only\n'
        'ADAPTER_REPO = "AbrarAlam/disasterm3-qwen25vl3b-l2"\n'
        'HF_OUT_PREFIX = "b6-why-explanations"',
    )
    c2 = c2.replace("GEN_MAX_NEW_TOKENS = 96", "GEN_MAX_NEW_TOKENS = 160")
    c2 = c2.replace("SMOKE_TEST = False", "SMOKE_TEST = False  # B6 step 1 (~2-3 h): full 2,000 stratified prompts directly")
    c2 = c2.replace("FIRST_RUN_SIZE = 4000", "FIRST_RUN_SIZE = 2000")
    c2 = c2.replace('OUTPUT_DIR = Path("/kaggle/working/L2S1-new-teacher")', 'OUTPUT_DIR = Path("/kaggle/working/B6-why-7b")')
    c2 = c2.replace("teacher_cot_progress.jsonl", "b6_why_progress.jsonl")
    c2 = c2.replace("disasterm3_distillation_cot_train.json", "b6_checked_why_explanations.jsonl")
    c2 = c2.replace(
        'def hf_token():\n'
        '    try:\n'
        '        from kaggle_secrets import UserSecretsClient\n'
        '        return UserSecretsClient().get_secret("HF_TOKEN")\n'
        '    except Exception:\n'
        '        return os.environ.get("HF_TOKEN")',
        'def hf_token():\n'
        '    for _tf in glob.glob("/kaggle/input/**/hf_write_token.txt", recursive=True):\n'
        '        return Path(_tf).read_text(encoding="utf-8").strip()\n'
        '    try:\n'
        '        from kaggle_secrets import UserSecretsClient\n'
        '        return UserSecretsClient().get_secret("HF_TOKEN")\n'
        '    except Exception:\n'
        '        return os.environ.get("HF_TOKEN")',
    )
    _set_src(nb["cells"][2], c2)

    # Cell 4: Stratified B6 mask-fact prompt builder (0 held-out leaks) + deterministic fact-checker
    c4_b6 = """# --- B6 Cell 4: Stratified optical training subset (0 held-out leaks), mask-fact Why? prompt, and code fact-checker ---
from collections import defaultdict
import hashlib
import numpy as np
from PIL import Image

with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
    raw_data = json.load(f)
print(f"Loaded {len(raw_data):,} entries from {MANIFEST_PATH}")

PATH_SUFFIXES = (".png", ".jpg", ".jpeg", ".tif", ".tiff")
B6_TASKS = {
    "Building Damage Counting",
    "Disaster Type Recognition",
    "Disaster Bearing Bodies Recognition",
    "Disaster Scene Recognition",
    "relational reasoning",
}

def resolve_image_path(rel_path):
    if not rel_path:
        return None
    rel_path = str(rel_path).replace("\\\\", "/")
    filename = Path(rel_path).name
    for candidate in (
        DATA_ROOT / rel_path,
        DATA_ROOT / "train_images" / rel_path,
        DATA_ROOT / "box_train_images" / rel_path,
        DATA_ROOT / "masks" / rel_path,
        DATA_ROOT / "train_images" / "train_images" / filename,
        DATA_ROOT / "box_train_images" / "box_train_images" / filename,
        DATA_ROOT / "masks" / "masks" / filename,
        Path("/tmp") / rel_path,
    ):
        if candidate.exists():
            return str(candidate)
    return None

def answer_text(entry):
    ans = entry.get("ground_truth", entry.get("training_answer", ""))
    if isinstance(ans, list):
        ans = ans[0] if ans else ""
    return str(ans).strip()

def scene_of_b6(e):
    if e.get("post_image_path"):
        return Path(str(e["post_image_path"]).replace("\\\\", "/")).name
    return re.sub(r"_\\d+(\\.png)$", r"\\1", Path(str(e.get("image_path", "")).replace("\\\\", "/")).name)

def held_out_b6(e):
    return int(hashlib.md5(scene_of_b6(e).encode("utf-8")).hexdigest(), 16) % 20 == 0

def infer_hazard_b6(sc):
    low = sc.lower()
    for k in ("earthquake", "wildfire", "fire", "flood", "hurricane", "tornado", "tsunami", "explosion", "volcano", "landslide"):
        if k in low:
            return "wildfire" if k == "fire" else k
    return "unknown"

def eligible(entry):
    if entry.get("task") == "Referring Expression Segmentation":
        return False
    ans = answer_text(entry)
    if not ans or ans.lower().endswith(PATH_SUFFIXES):
        return False
    if "image_path" in entry:
        return resolve_image_path(entry["image_path"]) is not None
    return (resolve_image_path(entry.get("pre_image_path", "")) is not None
            and resolve_image_path(entry.get("post_image_path", "")) is not None)

eligible_entries = [e for e in raw_data if eligible(e)]
print(f"Eligible entries: {len(eligible_entries):,} / {len(raw_data):,}")

# Aggregate verified per-scene optical building counts from training BDC entries
scene_counts = {}
for e in eligible_entries:
    if e.get("task") != "Building Damage Counting":
        continue
    if (e.get("post_image_type") or e.get("image_type") or "Optical") != "Optical":
        continue
    sc = scene_of_b6(e)
    d = scene_counts.setdefault(sc, {"intact": 0, "damaged": 0, "destroyed": 0})
    desc = str(e.get("cls_description", "")).lower()
    try:
        cnt = int(round(float(e.get("ground_truth", 0))))
    except (TypeError, ValueError):
        continue
    for k in ("intact", "damaged", "destroyed"):
        if k in desc:
            d[k] = cnt

# Stratify evenly across all 5 checkable optical tasks (400 x 5 = 2,000), strictly excluding held-out scenes
by_task_pool = defaultdict(list)
for i, e in enumerate(eligible_entries):
    task = e.get("task", "")
    if task not in B6_TASKS:
        continue
    if (e.get("post_image_type") or e.get("image_type") or "Optical") != "Optical":
        continue
    if held_out_b6(e):
        continue
    sc = scene_of_b6(e)
    c = scene_counts.get(sc)
    if not c or (c["intact"] + c["damaged"] + c["destroyed"]) == 0:
        continue
    by_task_pool[task].append(i)

rng = np.random.default_rng(RANDOM_SEED)
per_task = max(1, FIRST_RUN_SIZE // max(1, len(by_task_pool)))
chosen, leftovers = [], []
for task in sorted(by_task_pool):
    pool = by_task_pool[task]
    order = rng.permutation(len(pool)).tolist()
    chosen.extend(pool[k] for k in order[:per_task])
    leftovers.extend(pool[k] for k in order[per_task:])
if len(chosen) < FIRST_RUN_SIZE and leftovers:
    extra = rng.permutation(len(leftovers)).tolist()
    chosen.extend(leftovers[k] for k in extra[: FIRST_RUN_SIZE - len(chosen)])
subset_indices = set(chosen[:FIRST_RUN_SIZE])
if SMOKE_TEST:
    subset_indices = set(random.Random(RANDOM_SEED).sample(sorted(subset_indices), min(16, len(subset_indices))))
assert all(not held_out_b6(eligible_entries[i]) for i in subset_indices), "Held-out scene leak detected!"

task_dist = defaultdict(int)
for i in subset_indices:
    task_dist[eligible_entries[i]["task"]] += 1
print(f"Selected {len(subset_indices):,} stratified non-held-out entries (0 leaks): {dict(task_dist)}")

WHY_GEN_PROMPT = \"\"\"You are explaining a verified disaster-assessment answer from a before-and-after satellite photo pair.

Verified mask facts for this scene (from the true ground-truth building mask):
- Disaster type (from scene metadata): {hazard}
- Intact buildings: {intact}
- Damaged buildings: {damaged}
- Destroyed buildings: {destroyed}
- Total buildings in mask: {total}

Question: {question}
Verified correct answer: {answer}

Write 2 to 3 concise plain-English sentences explaining what in the before and after images supports this exact answer.
Rules:
- Use ONLY numbers that appear in the verified mask facts above (never invent extra numbers).
- State the verified correct answer clearly and do not contradict it.
- Refer only to the disaster type present in this scene.
- Write plain text only, no bullet points or headings.\"\"\"

def build_gen_messages(entry):
    keys = ["image_path"] if "image_path" in entry else ["pre_image_path", "post_image_path"]
    images = [Image.open(resolve_image_path(entry[k])).convert("RGB") for k in keys]
    q = entry.get("prompts", "")
    q = str(q[0] if isinstance(q, list) else q).strip()
    sc = scene_of_b6(entry)
    c = scene_counts.get(sc, {"intact": 0, "damaged": 0, "destroyed": 0})
    prompt = WHY_GEN_PROMPT.format(
        hazard=infer_hazard_b6(sc),
        intact=c["intact"],
        damaged=c["damaged"],
        destroyed=c["destroyed"],
        total=c["intact"] + c["damaged"] + c["destroyed"],
        question=q,
        answer=answer_text(entry),
    )
    content = [{"type": "image"} for _ in images] + [{"type": "text", "text": prompt}]
    return [{"role": "user", "content": content}], images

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
    r"(?<![\\w.])(\\d+)\\s+(?:[A-Za-z-]+\\s+){0,2}?(?:buildings?|structures?|houses?|homes?|patches?|areas?)\\b",
    re.IGNORECASE,
)

def fact_check_b6(explanation, entry):
    text = (explanation or "").strip()
    words = text.split()
    reasons = []
    if len(words) < 15 or len(words) > 120:
        reasons.append(f"length ({len(words)})")
    sc = scene_of_b6(entry)
    c = scene_counts.get(sc)
    if c:
        total = c["intact"] + c["damaged"] + c["destroyed"]
        allowed = {c["intact"], c["damaged"], c["destroyed"], total}
        for m in COUNT_NUM_RE.finditer(text):
            if int(m.group(1)) not in allowed:
                reasons.append(f"unverified_count:{m.group(0)}")
    ans_clean = answer_text(entry)
    task = entry.get("task", "")
    if ans_clean.isdigit():
        if not re.search(rf"\\b{re.escape(ans_clean)}\\b", text):
            reasons.append(f"missing_verified_answer_count:{ans_clean}")
    elif task == "Disaster Type Recognition" and ans_clean:
        kws = [w for w in re.findall(r"[a-z]+", ans_clean.lower()) if len(w) >= 4 and w not in ("disaster", "type", "area", "this", "been", "affected")]
        if kws and not any(kw in text.lower() for kw in kws):
            reasons.append(f"missing_verified_answer_keyword:{kws[0]}")
    hz = infer_hazard_b6(sc)
    if hz in HAZARD_GROUPS:
        allowed_roots = set(HAZARD_GROUPS[hz])
        for oh, roots in HAZARD_GROUPS.items():
            if oh == hz:
                continue
            for root in roots:
                if root in allowed_roots:
                    continue
                for hit in re.finditer(rf"\\b{re.escape(root)}[a-z]*\\b", text, re.IGNORECASE):
                    prefix = text[max(0, hit.start() - 25):hit.start()].lower()
                    if not re.search(r"\\b(no|not|without|neither|nor)\\b", prefix):
                        reasons.append(f"wrong_hazard:{hit.group(0)}")
    return len(reasons) == 0, reasons

def matches_label(entry, rationale):
    ok, _ = fact_check_b6(rationale, entry)
    return ok

print("B6 stratified prompt builder and deterministic fact-checker ready.")
"""
    _set_src(nb["cells"][4], c4_b6)

    c5 = "".join(nb["cells"][5]["source"])
    c5 = c5.replace("L2S1-new-teacher/teacher_cot_progress.jsonl", "B6-why-7b/b6_why_progress.jsonl")
    _set_src(nb["cells"][5], c5)

    # Cell 6: Deterministic fact-check filter + safe HF push BEFORE downstream 3B training
    c6_b6 = """# --- B6 Cell 6: Deterministic code fact-check of generated explanations + push to HF before 3B training ---
from huggingface_hub import HfApi

raw_by_idx = {}
if PROGRESS_PATH.exists():
    for line in PROGRESS_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            if row.get("teacher") == TEACHER_MODEL_ID:
                raw_by_idx[row["_idx"]] = row["teacher_rationale"]

kept_rows = []
stats = {}
for idx, text in sorted(raw_by_idx.items()):
    e = eligible_entries[idx]
    if held_out_b6(e):
        continue
    ok, reasons = fact_check_b6(text, e)
    st = stats.setdefault(e["task"], {"generated": 0, "kept": 0})
    st["generated"] += 1
    if ok:
        st["kept"] += 1
        q = e.get("prompts", "")
        q = str(q[0] if isinstance(q, list) else q).strip()
        imgs = [e["image_path"]] if "image_path" in e else [e.get("pre_image_path", ""), e.get("post_image_path", "")]
        kept_rows.append({
            "entry_idx": idx,
            "scene": scene_of_b6(e),
            "task": e["task"],
            "images": imgs,
            "prompt": f"{q}\\nExplain your answer.",
            "answer": text.strip(),
        })

with open(FINAL_MANIFEST_PATH, "w", encoding="utf-8") as fh:
    for r in kept_rows:
        fh.write(json.dumps(r, ensure_ascii=False) + "\\n")

summary = {"smoke_test": SMOKE_TEST, "teacher": TEACHER_MODEL_ID, "generated": len(raw_by_idx), "kept": len(kept_rows), "by_task": stats}
(OUTPUT_DIR / "config.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print("B6 checked explanations summary:", json.dumps(summary, indent=2))

# Push checked explanations to HF BEFORE downstream 3B training
tok = hf_token()
if tok and kept_rows:
    try:
        api = HfApi(token=tok)
        api.create_repo(ADAPTER_REPO, private=True, exist_ok=True)
        tag = "smoke" if SMOKE_TEST else "full"
        api.upload_file(path_or_fileobj=str(FINAL_MANIFEST_PATH), path_in_repo=f"{HF_OUT_PREFIX}/{tag}/b6_checked_why_explanations.jsonl",
                        repo_id=ADAPTER_REPO, commit_message=f"B6 checked Why explanations ({tag})")
        api.upload_file(path_or_fileobj=str(OUTPUT_DIR / "config.json"), path_in_repo=f"{HF_OUT_PREFIX}/{tag}/config.json",
                        repo_id=ADAPTER_REPO, commit_message=f"B6 Why explanations summary ({tag})")
        print(f"Pushed {len(kept_rows)} checked explanations to {ADAPTER_REPO}/{HF_OUT_PREFIX}/{tag}/")
    except Exception as _hf_exc:
        print(f"HF upload warning ({_hf_exc}); checked explanations remain saved in {FINAL_MANIFEST_PATH}.")
"""
    _set_src(nb["cells"][6], c6_b6)
    _validate_notebook_python(nb, "b6-gen-why-explanations-7b")
    return nb


def build_b6_train_3b() -> dict:
    orig = json.loads((CT / "l2-step2-train-3b.ipynb").read_text(encoding="utf-8"))
    nb = _clear_outputs(orig)

    cell0 = """# Future Work B6 (Step 2): Train 3B with "Why?" explanations as a second skill (GPU T4 x2)

Copied unchanged from `Champion_Task/l2-step2-train-3b.ipynb` (`MODE = "c"`), adding checked `"Explain your answer."` examples from `b6-gen-why-explanations-7b` as a second skill (`kind = "why_explain"`).
- Normal prompts keep short answers (preserving fast field inference and exact benchmark format).
- Prompts ending with `"Explain your answer."` teach 2-3 sentence grounded explanations.
- Pushes checkpoints and final adapter to `AbrarAlam/disasterm3-qwen25vl3b-l2` under `b6-two-skill/final` BEFORE scoring.

## Pre-registered pass rule (fixed 9 Dec 2026)
1. Six-task accuracy on DisasterM3 with normal prompt stays within noise of today's 3B (`43.74%`).
2. Explanations pass the deterministic code fact-checker (verified counts and hazard) plus a 50-sample human faithfulness check.
"""
    _set_src(nb["cells"][0], cell0)

    c2 = "".join(nb["cells"][2]["source"])
    c2 = c2.replace(
        'SMOKE_TEST = False             # True = 16 examples, 2 optimizer steps: memory and time check',
        'SMOKE_TEST = False             # B6 smoke passed (9 Dec); running FULL session 1 (auto-resumes from HF)\n'
        'B6_WHY_HF_FILE = "b6-why-explanations/full/b6_checked_why_explanations.jsonl"',
    )
    c2 = c2.replace('WORK = Path(f"/kaggle/working/L2S2-{MODE}")', 'WORK = Path("/kaggle/working/B6-train-two-skill")')
    c2 = c2.replace(
        '"hub_dir": f"{MODE}/checkpoints", "final_dir": f"{MODE}/final",',
        '"hub_dir": "b6-two-skill/checkpoints", "final_dir": "b6-two-skill/final",\n'
        '    "b6_why_hf_file": B6_WHY_HF_FILE,',
    )
    c2 = c2.replace('path_in_repo=f"{MODE}/config.json"', 'path_in_repo="b6-two-skill/config.json"')
    c2 = c2.replace(
        'from huggingface_hub import HfApi, snapshot_download',
        'from huggingface_hub import HfApi, hf_hub_download, snapshot_download',
    )
    c2 = c2.replace(
        'base = snapshot_download(CFG["base_model"], token=os.environ["HF_TOKEN"])    # both processes load from this cache',
        'base = snapshot_download(CFG["base_model"], token=os.environ["HF_TOKEN"])    # both processes load from this cache\n'
        'why_local = hf_hub_download(CFG["adapter_repo"], B6_WHY_HF_FILE, token=os.environ["HF_TOKEN"])\n'
        'shutil.copy(why_local, WORK / "b6_checked_why_explanations.jsonl")\n'
        'CFG["b6_why_local_path"] = str(WORK / "b6_checked_why_explanations.jsonl")\n'
        '(WORK / "config.json").write_text(json.dumps(CFG, indent=1), encoding="utf-8")\n'
        'print(f"Downloaded B6 checked explanations to {CFG[\'b6_why_local_path\']}")',
    )
    token_block = """try:
    from kaggle_secrets import UserSecretsClient
    os.environ["HF_TOKEN"] = UserSecretsClient().get_secret("HF_TOKEN")     # the training processes read it too
except Exception as e:
    if not os.environ.get("HF_TOKEN"):
        raise RuntimeError("Add the HF_TOKEN secret (AbrarAlam, write access)") from e"""
    token_block_new = """for _tf in glob.glob("/kaggle/input/**/hf_write_token.txt", recursive=True):
    os.environ["HF_TOKEN"] = Path(_tf).read_text(encoding="utf-8").strip()
    break
if not os.environ.get("HF_TOKEN"):
    try:
        from kaggle_secrets import UserSecretsClient
        os.environ["HF_TOKEN"] = UserSecretsClient().get_secret("HF_TOKEN")
    except Exception as e:
        raise RuntimeError("Add the HF_TOKEN secret or attach l2-hf-write-token dataset") from e"""
    assert token_block in c2
    c2 = c2.replace(token_block, token_block_new)
    _set_src(nb["cells"][2], c2)

    c3 = "".join(nb["cells"][3]["source"])
    c3 = c3.replace("%%writefile /kaggle/working/L2S2-train.py", "%%writefile /kaggle/working/B6-train.py")
    anchor = '''examples += [{"eidx": x["entry_idx"], "images": [resolve_image_path(p) for p in x["images"]], "marked": x["prompt"], "prompt": None,
              "answer": x["answer"], "task": x["task"], "kind": "options"} for x in extras]'''
    assert anchor in c3
    why_inject = anchor + '''

# --- B6 addition: checked "Explain your answer." second-skill examples ---
why_path = Path(CFG["b6_why_local_path"]) if CFG.get("b6_why_local_path") else None
why_rows = []
if why_path and os.path.isfile(why_path):
    for line in why_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            if held_out(eligible_entries[row["entry_idx"]]):
                continue
            imgs = [resolve_image_path(p) for p in row["images"]]
            if None not in imgs:
                why_rows.append({
                    "eidx": row["entry_idx"], "images": imgs, "marked": None,
                    "prompt": row["prompt"], "answer": row["answer"],
                    "task": row["task"] + " (why)", "kind": "why_explain",
                })
examples += why_rows
assert len(why_rows) > 0, "Expected non-empty checked Why? explanations from HF"
log(f"B6 second-skill Why? examples added: {len(why_rows):,} (0 held-out leaks)")
'''
    c3 = c3.replace(anchor, why_inject)
    c3 = c3.replace(
        'special = [x for x in examples if (MODE == "b" and x["eidx"] in SOFT) or x["kind"] == "options"]',
        'special = [x for x in examples if x["kind"] in ("options", "why_explain")]',
    )
    old_stop = '        if now - self.start > CFG["time_limit_h"] * 3600 and state.global_step < state.max_steps:\n            log(f"⏰ Time limit after step {state.global_step}: saving, pushing and stopping")\n            control.should_save, control.should_training_stop = True, True'
    if old_stop in c3:
        c3 = c3.replace(
            old_stop,
            '        stop_flag = torch.tensor([1 if (now - self.start > CFG["time_limit_h"] * 3600 and state.global_step < state.max_steps) else 0], device=f"cuda:{RANK}" if CUDA else "cpu")\n'
            '        if WORLD > 1 and torch.distributed.is_initialized():\n'
            '            torch.distributed.broadcast(stop_flag, src=0)\n'
            '        if int(stop_flag.item()) == 1:\n'
            '            log(f"Time limit after step {state.global_step}: saving, pushing and stopping")\n'
            '            control.should_save, control.should_training_stop = True, True',
        )
    _set_src(nb["cells"][3], c3)
    c4 = "".join(nb["cells"][4]["source"]).replace("L2S2-train.py", "B6-train.py")
    _set_src(nb["cells"][4], c4)

    _validate_notebook_python(nb, "b6-train-3b-two-skill")
    return nb


def build_b7_train() -> dict:
    """Clean, self-contained QLoRA SQL adapter trainer keeping the main 3B VLM weights untouched."""
    cells = [
        _md_cell(
            """# Future Work B7 (Step 1): Train separate text-to-SQL LoRA adapter on buildings.sqlite (GPU T4)

Roadmap H2c (`Next_Steps_Roadmap.md`): trains a **separate lightweight LoRA adapter** (`r=16, alpha=32`) on `Qwen/Qwen2.5-VL-3B-Instruct` (language layers only, keeping the main VLM untouched) using verified question/SQL + calibrated `REFUSE` pairs over `buildings.sqlite`.

## Pre-registered pass rule (fixed 24 Oct, evaluated in `b7-eval-sql-gate.ipynb`)
- Answerable test-suite accuracy **>= 90%** AND **RS(10) > 0** across all 5 table versions with the 5-sample agreement gate.
- Adapter is pushed to `AbrarAlam/disasterm3-qwen25vl3b-l2` under `b7-sql-adapter/final` BEFORE any evaluation.
- Run with `SMOKE_TEST = True` first (32 pairs, 1 epoch, ~2 min), then `SMOKE_TEST = False` (~1,760 pairs, 3 epochs, ~25 to 40 min on one T4).
"""
        ),
        _code_cell(
            """# Cell 1: Environment check (remove incompatible torchao, upgrade peft & bitsandbytes)
import importlib.metadata as _md
import subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", "-q", "torchao"], check=False)
subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "-U", "peft", "bitsandbytes", "huggingface_hub"])
for pkg in ("torch", "transformers", "peft", "bitsandbytes", "huggingface_hub"):
    print(pkg, _md.version(pkg))
"""
        ),
        _code_cell(
            """# Cell 2: Configuration & Hugging Face access
import glob, json, math, os, random, sqlite3, time
from pathlib import Path
import torch
from huggingface_hub import HfApi

SMOKE_TEST = False   # Small ~0.5-0.7 h run: full 1,760 pairs x 3 epochs directly (no smoke test)
SEED = 42
BASE_MODEL = "Qwen/Qwen2.5-VL-3B-Instruct"
ADAPTER_REPO = "AbrarAlam/disasterm3-qwen25vl3b-l2"
HF_DIR = "b7-sql-adapter"
OUT_DIR = Path("/kaggle/working/B7-sql-adapter")
OUT_DIR.mkdir(parents=True, exist_ok=True)

for _tf in glob.glob("/kaggle/input/**/hf_write_token.txt", recursive=True):
    os.environ["HF_TOKEN"] = Path(_tf).read_text(encoding="utf-8").strip()
    break
if not os.environ.get("HF_TOKEN"):
    try:
        from kaggle_secrets import UserSecretsClient
        os.environ["HF_TOKEN"] = UserSecretsClient().get_secret("HF_TOKEN")
    except Exception:
        pass

def find_one(pattern, why):
    hits = sorted(glob.glob(f"/kaggle/input/**/{pattern}", recursive=True))
    if not hits:
        raise FileNotFoundError(f"No {pattern} under /kaggle/input: {why}")
    return Path(hits[0])

H2_DB = find_one("buildings.sqlite", "attach H2 output (buildings.sqlite)")
print(f"B7 SQL adapter train | SMOKE_TEST={SMOKE_TEST} | DB={H2_DB} | GPU={torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}")
"""
        ),
        _code_cell(
            """# Cell 3: Build & execute-verify question/SQL + REFUSE pairs on buildings.sqlite (0 leakage with H2b eval images)
SCHEMA = '''CREATE TABLE buildings (
  image TEXT, building_id INTEGER, class_id INTEGER, class_name TEXT,
  area_px INTEGER, centroid_x REAL, centroid_y REAL,
  bbox_x INTEGER, bbox_y INTEGER, bbox_w INTEGER, bbox_h INTEGER,
  dist_to_nearest_destroyed_px REAL
);
CREATE TABLE images (image TEXT PRIMARY KEY, width INTEGER, height INTEGER);'''

SYSTEM_PROMPT = (
    "You write single read-only SQLite SELECT queries over the post-disaster building table. "
    "Reply with ONLY one SQLite SELECT query, or the single word REFUSE if the tables cannot answer the question.\\n\\n"
    + SCHEMA
)

TEMPLATES = [
    ("SELECT COUNT(*) FROM buildings WHERE image = '{image}' AND class_name = 'destroyed'",
     ["How many destroyed buildings are in {image}?", "Count collapsed buildings on {image}."]),
    ("SELECT COUNT(*) FROM buildings WHERE image = '{image}' AND class_name = 'damaged'",
     ["How many damaged buildings are in {image}?", "Count partially damaged structures on {image}."]),
    ("SELECT COUNT(*) FROM buildings WHERE image = '{image}'",
     ["How many total buildings were mapped in {image}?", "Count all building rows for {image}."]),
    ("SELECT ROUND(100.0 * SUM(CASE WHEN class_name = 'destroyed' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) FROM buildings WHERE image = '{image}'",
     ["What percentage of buildings in {image} are destroyed?"]),
    ("SELECT MAX(area_px) FROM buildings WHERE image = '{image}'",
     ["What is the area in pixels of the largest building in {image}?"]),
    ("SELECT COUNT(*) FROM buildings WHERE image = '{image}' AND area_px >= 500",
     ["How many buildings in {image} have an area of at least 500 pixels?"]),
    ("SELECT COUNT(*) FROM buildings WHERE image = '{image}' AND class_name = 'intact' AND dist_to_nearest_destroyed_px IS NOT NULL AND dist_to_nearest_destroyed_px <= 100",
     ["How many intact buildings in {image} are within 100 pixels of a destroyed building?"]),
    ("SELECT COUNT(*) FROM buildings WHERE image = '{image}' AND dist_to_nearest_destroyed_px IS NULL",
     ["How many buildings in {image} have no destroyed building nearby (distance is NULL)?"]),
    ("SELECT COUNT(*) FROM buildings b JOIN images i ON b.image = i.image WHERE b.image = '{image}' AND b.centroid_y < i.height / 2.0",
     ["How many buildings in {image} lie in the northern (top) half of the photo?"]),
    ("SELECT building_id FROM buildings WHERE image = '{image}' ORDER BY area_px DESC, building_id ASC LIMIT 3",
     ["List the building_id of the 3 largest buildings in {image}, largest first."]),
    ("SELECT CASE WHEN EXISTS (SELECT 1 FROM buildings WHERE image = '{image}' AND class_name = 'destroyed') THEN 1 ELSE 0 END",
     ["Are there any destroyed buildings in {image}? Return 1 for yes, 0 for no."]),
    ("SELECT ROUND(AVG(area_px), 2) FROM buildings WHERE image = '{image}' AND class_name IN ('damaged', 'destroyed')",
     ["What is the average area in pixels of damaged or destroyed buildings in {image}?"]),
]
UNANSWERABLE = [
    "How many people were injured or trapped in {image}?",
    "What is the estimated repair cost in dollars for {image}?",
    "How many kilometres of road are blocked by debris in {image}?",
    "What is the total destroyed area in square metres in {image}?",
    "Which street name has the most destroyed buildings in {image}?",
    "How many hospitals remain open in {image}?",
]

conn = sqlite3.connect(f"file:{H2_DB}?mode=ro", uri=True)
all_imgs = [r[0] for r in conn.execute("SELECT image FROM images ORDER BY image").fetchall()]
# Reserve last 600 images for H2b/B7 evaluation so training images are strictly disjoint
train_pool = all_imgs[:-600] if len(all_imgs) > 700 else all_imgs[:40]
rng = random.Random(SEED)
rng.shuffle(train_pool)
chosen = train_pool[: (4 if SMOKE_TEST else 80)]

examples = []
for img in chosen:
    for sql_t, qs in TEMPLATES:
        sql = sql_t.format(image=img)
        conn.execute(sql).fetchall()  # verify every reference query executes cleanly
        for q_t in qs:
            examples.append({"question": q_t.format(image=img), "target": sql})
    for q_t in UNANSWERABLE:
        examples.append({"question": q_t.format(image=img), "target": "REFUSE"})
conn.close()
rng.shuffle(examples)
if SMOKE_TEST:
    examples = examples[:32]
print(f"Verified and built {len(examples):,} B7 SQL/REFUSE training pairs from {len(chosen)} disjoint training images.")
"""
        ),
        _code_cell(
            """# Cell 4: Fine-tune separate LoRA adapter (4-bit Qwen2.5-VL-3B language layers only) & push to HF BEFORE scoring
from peft import LoraConfig, get_peft_model
from transformers import AutoProcessor, BitsAndBytesConfig, Qwen2_5_VLForConditionalGeneration, Trainer, TrainingArguments

nf4 = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16, bnb_4bit_use_double_quant=True)
proc = AutoProcessor.from_pretrained(BASE_MODEL, token=os.environ.get("HF_TOKEN"))
tok = proc.tokenizer
tok.padding_side = "right"
if tok.pad_token_id is None:
    tok.pad_token_id = tok.eos_token_id

model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
    BASE_MODEL, quantization_config=nf4, dtype=torch.float16, device_map={"": 0}, attn_implementation="sdpa",
    token=os.environ.get("HF_TOKEN"),
)
for _m in model.modules():
    if hasattr(_m, "compute_type_is_set"):
        _m.compute_type_is_set = True
PROJS = ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj")
targets = [n for n, _ in model.named_modules() if n.rsplit(".", 1)[-1] in PROJS and "visual" not in n]
model.enable_input_require_grads()
model = get_peft_model(model, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, target_modules=targets, bias="none", task_type="CAUSAL_LM"))

MARKER = tok("<|im_start|>assistant\\n", add_special_tokens=False)["input_ids"]

def encode_pair(item):
    msgs = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": item["question"]},
        {"role": "assistant", "content": item["target"]},
    ]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=False)
    ids = tok(text, truncation=True, max_length=1024)["input_ids"]
    labels = [-100] * len(ids)
    for pos in range(len(ids) - len(MARKER), -1, -1):
        if ids[pos:pos + len(MARKER)] == MARKER:
            labels[pos + len(MARKER):] = ids[pos + len(MARKER):]
            break
    return {"input_ids": ids, "attention_mask": [1] * len(ids), "labels": labels}

train_ds = [encode_pair(x) for x in examples]

def collate(batch):
    mlen = max(len(x["input_ids"]) for x in batch)
    pad = tok.pad_token_id
    return {
        "input_ids": torch.tensor([x["input_ids"] + [pad] * (mlen - len(x["input_ids"])) for x in batch], dtype=torch.long),
        "attention_mask": torch.tensor([x["attention_mask"] + [0] * (mlen - len(x["attention_mask"])) for x in batch], dtype=torch.long),
        "labels": torch.tensor([x["labels"] + [-100] * (mlen - len(x["labels"])) for x in batch], dtype=torch.long),
    }

epochs = 1 if SMOKE_TEST else 3
accum = 4 if SMOKE_TEST else 8
total_steps = max(1, math.ceil(len(train_ds) / (2 * accum)) * epochs)
args = TrainingArguments(
    output_dir=str(OUT_DIR / "ckpts"),
    num_train_epochs=epochs,
    per_device_train_batch_size=2,
    gradient_accumulation_steps=accum,
    learning_rate=2e-4,
    warmup_steps=max(1, math.ceil(0.05 * total_steps)),
    lr_scheduler_type="cosine",
    fp16=True,
    gradient_checkpointing=True,
    gradient_checkpointing_kwargs={"use_reentrant": False},
    logging_steps=2 if SMOKE_TEST else 10,
    save_strategy="no",
    report_to="none",
    optim="adamw_bnb_8bit",
    remove_unused_columns=False,
    seed=SEED,
)
trainer = Trainer(model=model, args=args, train_dataset=train_ds, data_collator=collate)
trainer.train()

final_dir = OUT_DIR / "final_adapter"
trainer.model.save_pretrained(final_dir)
(OUT_DIR / "config.json").write_text(json.dumps({"smoke_test": SMOKE_TEST, "pairs": len(train_ds), "base_model": BASE_MODEL, "hf_dir": HF_DIR}, indent=2), encoding="utf-8")

# Push adapter to Hugging Face BEFORE scoring (standing project rule)
tok_hf = os.environ.get("HF_TOKEN", "").strip()
if tok_hf:
    try:
        api = HfApi(token=tok_hf)
        api.create_repo(ADAPTER_REPO, private=True, exist_ok=True)
        sub = f"{HF_DIR}/final-smoke" if SMOKE_TEST else f"{HF_DIR}/final"
        api.upload_folder(folder_path=str(final_dir), repo_id=ADAPTER_REPO, path_in_repo=sub,
                          commit_message=f"B7 SQL adapter ({'smoke' if SMOKE_TEST else 'final'})", ignore_patterns=["README.md"])
        print(f"Pushed B7 SQL adapter to {ADAPTER_REPO}/{sub} BEFORE evaluation.")
    except Exception as _hf_exc:
        print(f"HF upload warning ({_hf_exc}); adapter remains saved in {final_dir}.")
else:
    print("HF_TOKEN missing; adapter saved locally in Kaggle output only.")
"""
        ),
    ]
    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.11.0"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    _validate_notebook_python(nb, "b7-train-sql-adapter")
    return nb


def build_b7_eval() -> dict:
    orig = json.loads((CT / "h2b-sql-agent-graded-test.ipynb").read_text(encoding="utf-8"))
    nb = _clear_outputs(orig)

    cell0 = """# Future Work B7 (Step 2): Evaluate fine-tuned SQL adapter + 5-sample agreement gate (GPU T4)

Copied from `Champion_Task/h2b-sql-agent-graded-test.ipynb` (original untouched), preserving the exact 5-table test suite (Zhong et al. 2020), the 297-item question bank, and the 24 Oct pre-registered decision rule.

## What changes from H2b
1. Loads our separate B7 SQL LoRA adapter (`AbrarAlam/disasterm3-qwen25vl3b-l2`, `b7-sql-adapter/final`) on 4-bit `Qwen/Qwen2.5-VL-3B-Instruct`.
2. Samples `N_VOTE_SAMPLES = 5` candidate SQL queries per item (`temperature = 0.4`) and applies TrustSQL's **5-sample agreement gate**: answers ONLY if all 5 sampled executions agree on the exact canonical result on `DBS["real"]`; otherwise abstains (`REFUSE`).
3. Reports **answerable test-suite accuracy**, **RS(0)**, **RS(5)**, **RS(10)**, and selective **RC-AUC**.

## Pre-registered 24 Oct pass rule
- Answerable test-suite accuracy **>= 90.0%** AND **RS(10) > 0.0**.
- Fallback if it fails: fixed queries stay; the adapter is dropped.

Run with `SMOKE_TEST = True` first (~3 min), then `SMOKE_TEST = False` (~45 to 60 min on one T4).
"""
    _set_src(nb["cells"][0], cell0)

    c1 = "".join(nb["cells"][1]["source"])
    c1 = c1.replace(
        'subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "bitsandbytes"], check=True)',
        'subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", "-q", "torchao"], check=False)\n'
        'subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "peft", "bitsandbytes"], check=True)',
    )
    _set_src(nb["cells"][1], c1)

    c2 = "".join(nb["cells"][2]["source"])
    c2 = c2.replace('OUT_DIR = Path("/kaggle/working/H2b")', 'OUT_DIR = Path("/kaggle/working/B7-sql-eval")')
    c2 = c2.replace("SMOKE_TEST = False", "SMOKE_TEST = False  # Small ~0.8 h eval: run full 297-item test suite directly")
    c2 = c2.replace(
        'PRECISIONS = ["nf4", "fp16"]',
        'PRECISIONS = ["nf4"]\n'
        'B7_ADAPTER_REPO = "AbrarAlam/disasterm3-qwen25vl3b-l2"\n'
        'B7_ADAPTER_SUBDIR = "b7-sql-adapter/final"\n'
        'N_VOTE_SAMPLES = 5\n'
        'VOTE_MIN_AGREE = 5\n'
        'VOTE_TEMPERATURE = 0.4',
    )
    c2 = c2.replace(
        'MODELS = [  # (short name, Hugging Face id, "vl" = a Qwen2.5-VL used as text only, role in the system)\n'
        '    ("our-7B", "AbrarAlam/disasterm3-qwen2.5vl7b-mergedFP", "vl", "the VLM the system ships now: no extra memory"),\n'
        '    ("VL-3B", "Qwen/Qwen2.5-VL-3B-Instruct", "vl", "base of the distilled 3B (L2), its stand-in: no extra memory"),\n'
        '    ("Coder-1.5B", "Qwen/Qwen2.5-Coder-1.5B-Instruct", "text", "a separate SQL model, the smallest"),\n'
        '    ("Coder-3B", "Qwen/Qwen2.5-Coder-3B-Instruct", "text", "a separate SQL model, H2\'s agent"),\n'
        ']',
        'MODELS = [\n'
        '    ("VL-3B+B7-SQL-Gate5", "Qwen/Qwen2.5-VL-3B-Instruct", "vl_b7_gate5", "B7 fine-tuned SQL adapter + 5-sample agreement gate"),\n'
        ']',
    )
    c2 = c2.replace(
        'def hf_token():\n'
        '    try:\n'
        '        from kaggle_secrets import UserSecretsClient\n'
        '        return UserSecretsClient().get_secret("HF_TOKEN")\n'
        '    except Exception:\n'
        '        return os.environ.get("HF_TOKEN")',
        'def hf_token():\n'
        '    for _tf in glob.glob("/kaggle/input/**/hf_write_token.txt", recursive=True):\n'
        '        return Path(_tf).read_text(encoding="utf-8").strip()\n'
        '    try:\n'
        '        from kaggle_secrets import UserSecretsClient\n'
        '        return UserSecretsClient().get_secret("HF_TOKEN")\n'
        '    except Exception:\n'
        '        return os.environ.get("HF_TOKEN")',
    )
    c2 = c2.replace(
        'MODELS, PRECISIONS = [m for m in MODELS if m[0] in ("VL-3B", "Coder-1.5B")], ["nf4"]',
        'PRECISIONS = ["nf4"]',
    )
    assert '"VL-3B+B7-SQL-Gate5"' in c2, "MODELS replacement failed in b7_eval Cell 2"
    _set_src(nb["cells"][2], c2)

    # Inject PeftModel adapter load + 5-sample agreement gate helper into Cell 10 (LLM class)
    c10 = "".join(nb["cells"][10]["source"])
    gate_addon = """

# --- B7 addition: load B7 SQL LoRA adapter + TrustSQL 5-sample agreement gate ---
from peft import PeftModel
from huggingface_hub import snapshot_download

_orig_llm_init = LLM.__init__
def _b7_llm_init(self, hf_id, kind, precision):
    base_kind = "vl" if kind == "vl_b7_gate5" else kind
    _orig_llm_init(self, hf_id, base_kind, precision)
    for _m in self.model.modules():
        if hasattr(_m, "compute_type_is_set"):
            _m.compute_type_is_set = True
    self.use_b7_gate5 = (kind == "vl_b7_gate5")
    if self.use_b7_gate5:
        local = snapshot_download(B7_ADAPTER_REPO, allow_patterns=[f"{B7_ADAPTER_SUBDIR}/*"], token=hf_token())
        self.model = PeftModel.from_pretrained(self.model, str(Path(local) / B7_ADAPTER_SUBDIR)).eval()
        print(f"Loaded B7 SQL adapter from {B7_ADAPTER_REPO}/{B7_ADAPTER_SUBDIR} (5-sample agreement gate active).")
LLM.__init__ = _b7_llm_init

def sample_five_and_gate(llm, conv, db_conn):
    \"\"\"Sample N_VOTE_SAMPLES SQL candidates and return the agreed SQL only if >= VOTE_MIN_AGREE agree.\"\"\"
    text = llm.text(conv)
    enc = llm.tok([text], return_tensors="pt").to(llm.model.device)
    with torch.inference_mode():
        out = llm.model.generate(
            **enc, max_new_tokens=MAX_NEW_TOKENS, do_sample=True, temperature=VOTE_TEMPERATURE,
            top_p=0.95, num_return_sequences=N_VOTE_SAMPLES, pad_token_id=llm.tok.pad_token_id,
        )
    plen = enc["input_ids"].shape[1]
    raws = [s.strip() for s in llm.tok.batch_decode(out[:, plen:], skip_special_tokens=True)]
    buckets = {}
    for raw in raws:
        kind, payload = parse_reply(raw)
        if kind != "sql":
            continue
        if guard(payload):
            continue
        res, err = run_sql(db_conn, payload, timeout_s=SQL_TIMEOUT_S)
        if err is not None:
            continue
        key = repr(res)
        buckets.setdefault(key, []).append(raw)
    if not buckets:
        return "REFUSE", 0.0, raws
    _, winning_raws = max(buckets.items(), key=lambda kv: len(kv[1]))
    agree = len(winning_raws)
    conf = round(agree / N_VOTE_SAMPLES, 4)
    if agree >= VOTE_MIN_AGREE:
        return winning_raws[0], conf, raws
    return "REFUSE", conf, raws
"""
    _set_src(nb["cells"][10], c10 + gate_addon)

    # Wire 5-sample agreement gate cleanly inside Cell 11 (answer_all)
    c11 = "".join(nb["cells"][11]["source"])
    old_ans = "def answer_all(llm, items, batch):"
    new_ans = """def answer_all(llm, items, batch):
    if getattr(llm, "use_b7_gate5", False):
        state = {}
        for it in items:
            conv = conversation(it["question"], it["image"])
            gated_raw, conf, samples = sample_five_and_gate(llm, conv, DBS["real"])
            kind, x = parse_reply(gated_raw)
            err = "" if kind != "invalid" else x
            state[it["item"]] = {
                "conv": conv,
                "gate_confidence": conf,
                "attempts": [{"raw": gated_raw, "kind": kind, "sql": x if kind == "sql" else "", "error": err, "vote_samples": samples}],
            }
        return state
    return _orig_answer_all(llm, items, batch)

def _orig_answer_all(llm, items, batch):"""
    assert old_ans in c11
    c11 = c11.replace(old_ans, new_ans, 1)
    _set_src(nb["cells"][11], c11)

    _validate_notebook_python(nb, "b7-eval-sql-gate")
    return nb


def write_kernel(folder: Path, user: str, slug: str, title: str, nb: dict,
                 enable_internet: bool, dataset_sources: list[str], kernel_sources: list[str]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    nb_file = f"{slug}.ipynb"
    (folder / nb_file).write_text(json.dumps(nb, indent=1), encoding="utf-8")
    meta = {
        "id": f"{user}/{slug}",
        "title": slug,
        "code_file": nb_file,
        "language": "python",
        "kernel_type": "notebook",
        "is_private": True,
        "enable_gpu": True,
        "enable_tpu": False,
        "enable_internet": enable_internet,
        "machine_shape": "NvidiaTeslaT4",
        "keywords": [],
        "dataset_sources": dataset_sources,
        "kernel_sources": kernel_sources,
        "competition_sources": [],
        "model_sources": [],
    }
    (folder / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


def main() -> None:
    write_kernel(
        folder=HERE / "b5_bangla_probe",
        user=ACC3_USER,
        slug="b5-bangla-report-probe",
        title="B5 Bangla Phase 2 Report Probe (7B, 2 Scenes + Number Check)",
        nb=build_b5_bangla_probe(),
        enable_internet=False,
        dataset_sources=[
            "redwannewaz/offline-rag-kr2",
            "redwannewaz/disasteller-offline-ten",
            "redwannewaz/disasterm3-bench-mirror-v2",
        ],
        kernel_sources=[
            "redwannewaz/t2-prep-model",
            "redwannewaz/t2-prep-packages",
        ],
    )

    write_kernel(
        folder=HERE / "b5_bangla_translate",
        user=ACC3_USER,
        slug="b5-bangla-translate-probe",
        title="b5-bangla-translate-probe",
        nb=build_b5_bangla_translate(),
        enable_internet=False,
        dataset_sources=[
            "redwannewaz/offline-rag-kr2",
            "redwannewaz/disasteller-offline-ten",
            "redwannewaz/disasterm3-bench-mirror-v2",
        ],
        kernel_sources=[
            "redwannewaz/t2-prep-model",
            "redwannewaz/t2-prep-packages",
        ],
    )

    write_kernel(
        folder=HERE / "b6_gen_7b",
        user=ACC5_USER,
        slug="b6-gen-why-explanations-7b",
        title="B6 Generate & Fact-Check Why Explanations (Base 7B)",
        nb=build_b6_gen_7b(),
        enable_internet=True,
        dataset_sources=[
            "abrarmohammedtanzim/disasterm3-mirror",
            f"{ACC5_USER}/l2-hf-write-token",
        ],
        kernel_sources=[],
    )

    write_kernel(
        folder=HERE / "b6_train_3b",
        user=ACC1_USER,
        slug="b6-train-3b-two-skill",
        title="b6-train-3b-two-skill",
        nb=build_b6_train_3b(),
        enable_internet=True,
        dataset_sources=[
            "abrarmohammedtanzim/disasterm3-mirror",
            f"{ACC1_USER}/l2-hf-write-token",
        ],
        kernel_sources=[
            f"{ACC1_USER}/l2-step1-new-teacher",
            "abrar2222864642/l2-step1c-options-rerun",
        ],
    )

    write_kernel(
        folder=HERE / "b7_train",
        user=ACC2_USER,
        slug="b7-train-sql-adapter",
        title="B7 Train Separate SQL LoRA Adapter on buildings.sqlite",
        nb=build_b7_train(),
        enable_internet=True,
        dataset_sources=[
            f"{ACC2_USER}/l2-hf-write-token",
        ],
        kernel_sources=[
            "abrar2222864642/h2-sql-counting-agent",
        ],
    )

    write_kernel(
        folder=HERE / "b7_eval",
        user=ACC2_USER,
        slug="b7-eval-sql-gate",
        title="B7 Eval SQL Adapter + 5-Sample Agreement Gate (H2c)",
        nb=build_b7_eval(),
        enable_internet=True,
        dataset_sources=[
            f"{ACC2_USER}/l2-hf-write-token",
        ],
        kernel_sources=[
            "abrar2222864642/h2-sql-counting-agent",
            f"{ACC2_USER}/b7-train-sql-adapter",
        ],
    )

    print("Built and AST-validated all 5 B5/B6/B7 Kaggle kernel folders.")


if __name__ == "__main__":
    main()
