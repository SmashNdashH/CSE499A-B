"""
Build ready-to-run Kaggle notebooks for Future Work B3 and B4 by copying the untouched
base notebooks in Champion_Task/ (originals are never edited):

1. b3_train/b3-train-3b-exact-counts.ipynb (copied from l2-step2-train-3b.ipynb)
   - Account: acc1 (abrarmohammedtanzim, 43.09 GPU h remaining)
   - Adds exact number-answer count questions (no options, from training scenes only,
     excluding all 501 held-out scenes) to option (c)'s training mix; nothing else changes.
   - Adds SMOKE_TEST = True at top of Cell 2; pushes checkpoints & final adapter to
     AbrarAlam/disasterm3-qwen25vl3b-l2 under b3-exact-count/ BEFORE scoring.
   - Also adds rank-0 stop broadcast in DDP (audit item C5).

2. b3_eval/b3-eval-no-options.ipynb (copied from l2-step4d-counts-without-options.ipynb)
   - Account: acc1 (abrarmohammedtanzim)
   - Evaluates b3-exact-count/final on all 2,002 fair building-counting questions with NO options
     and checks the pre-registered pass rule: snapped > 40.9% (exact McNemar p < 0.05) AND
     mean absolute error < 4.12 buildings.

3. b4_grpo/b4-grpo-counting-v2.ipynb (copied from l2-step5b-grpo-counting.ipynb)
   - Account: acc3 (redwannewaz, 28.86 GPU h remaining)
   - Configurable BASE_ADAPTER_SUBDIR ("c/final" by default, or "b3-exact-count/final" if B3 passes).
   - Exact three fixes: strict exact/within-1 reward (1.0 exact, 0.5 within 1, 0.0 otherwise),
     few-buildings-first ordering (ascending truth 1..20), and rolling flat-group early stop.
   - Pushes adapter checkpoints + final adapter to b4-grpo-v2/final BEFORE scoring.
   - Pre-registered pass rule: exact > 22.6% AND snapped > 40.9% (exact McNemar p < 0.05).
"""

from __future__ import annotations

import ast
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CT = HERE.parent.parent / "Champion_Task"

ACC1_USER = "abrarmohammedtanzim"  # 43.09 GPU h remaining
ACC3_USER = "redwannewaz"          # 28.86 GPU h remaining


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


def build_b3_train() -> dict:
    orig = json.loads((CT / "l2-step2-train-3b.ipynb").read_text(encoding="utf-8"))
    nb = _clear_outputs(orig)

    cell0 = """# Future Work B3 (Training): Teach the 3B to give exact counts without answer options (GPU T4 x2)

Copied unchanged from `Champion_Task/l2-step2-train-3b.ipynb` (`MODE = "c"`), adding **only** exact number-answer counting questions (no answer options) built from non-held-out optical training photos into the training mix, plus a `SMOKE_TEST = True` switch and rank-0 DDP stop broadcast.

## Pre-registered pass rule & expectation (fixed 9 Dec 2026 before any B3 run)
- **Evaluated in `b3-eval-no-options.ipynb`** on the 2,002 fair building-counting questions with NO answer options:
  1. Snapped to the nearest option: accuracy **> 40.9%** (blind rule), significant under exact McNemar (`p < 0.05`).
  2. Mean absolute error **< 4.12** buildings (today's 3B no-options baseline; also compared to C4's 3.78).
- **Expected before the run:** snapped accuracy 42 to 52% (clearing 40.9%) and mean error 2.8 to 3.8 buildings.
- **Weight safety:** checkpoints push every 10 optimizer steps and final adapter pushes to `AbrarAlam/disasterm3-qwen25vl3b-l2` under `b3-exact-count/final` BEFORE any scoring.

## How to run on Kaggle (`abrarmohammedtanzim`, acc1, 43.09 GPU h remaining)
1. Run with `SMOKE_TEST = True` first (~2 min, 16 examples including exact-count rows).
2. Flip `SMOKE_TEST = False` for full 1-epoch training (resumes automatically across 10.5 h sessions via Hugging Face).
3. Once complete (`b3-exact-count/final` on HF), run `b3-eval-no-options.ipynb`.
"""
    _set_src(nb["cells"][0], cell0)

    c2 = "".join(nb["cells"][2]["source"])
    assert 'SMOKE_TEST = False' in c2
    c2 = c2.replace(
        'SMOKE_TEST = False             # True = 16 examples, 2 optimizer steps: memory and time check',
        'SMOKE_TEST = False             # B3 smoke passed (9 Dec); running FULL session 1 (auto-resumes from HF)\n'
        'ADD_EXACT_COUNTS = True        # B3 change: append exact number-answer count questions (no options)\n'
        'EXACT_COUNT_MAX = 20           # Train exact counts on fair range 1..20 (plus optional 0 from masks)',
    )
    c2 = c2.replace(
        'WORK = Path(f"/kaggle/working/L2S2-{MODE}")',
        'WORK = Path("/kaggle/working/B3-train-exact-counts")',
    )
    c2 = c2.replace(
        '"hub_dir": f"{MODE}/checkpoints", "final_dir": f"{MODE}/final",',
        '"hub_dir": "b3-exact-count/checkpoints", "final_dir": "b3-exact-count/final",\n'
        '    "add_exact_counts": ADD_EXACT_COUNTS, "exact_count_max": EXACT_COUNT_MAX,',
    )
    c2 = c2.replace(
        'path_in_repo=f"{MODE}/config.json"',
        'path_in_repo="b3-exact-count/config.json"',
    )
    # Support token dataset fallback (for CLI runner runs without Kaggle secrets)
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

    # Cell 3: inject exact-count training examples into `examples` and fix DDP stop broadcast
    c3 = "".join(nb["cells"][3]["source"])
    c3 = c3.replace("%%writefile /kaggle/working/L2S2-train.py", "%%writefile /kaggle/working/B3-train.py")
    anchor = '''examples += [{"eidx": x["entry_idx"], "images": [resolve_image_path(p) for p in x["images"]], "marked": x["prompt"], "prompt": None,
              "answer": x["answer"], "task": x["task"], "kind": "options"} for x in extras]'''
    assert anchor in c3
    exact_injection = anchor + '''

# --- B3 addition: exact number-answer count questions (no options) from non-held-out training entries ---
B3_NUMBER_PROMPT = """Analyze both the pre-disaster and post-disaster images to answer the following question.

pre-disaster image:
<image>

post-disaster image:
<image>

Question: {prompt}

Your task is to respond with ONLY the number (e.g., 7). Do not include any explanation or other text."""

if CFG.get("add_exact_counts", True):
    exact_max = CFG.get("exact_count_max", 20)
    b3_exact = []
    for i in train_idx:
        e = eligible_entries[i]
        if e.get("task") != "Building Damage Counting":
            continue
        if (e.get("post_image_type") or e.get("image_type") or "Optical") != "Optical":
            continue
        gt = e.get("ground_truth")
        try:
            cnt = int(round(float(gt)))
        except (TypeError, ValueError):
            continue
        if not (0 <= cnt <= exact_max):
            continue
        imgs = images_of(e)
        if None in imgs or len(imgs) != 2:
            continue
        b3_exact.append({
            "eidx": i,
            "images": imgs,
            "marked": B3_NUMBER_PROMPT.format(prompt=prompt_of(e).strip()),
            "prompt": None,
            "answer": str(cnt),
            "task": "Building Damage Counting (no options)",
            "kind": "exact_count",
        })
    assert len(b3_exact) > 0, "Expected non-empty exact-count training examples for B3"
    examples += b3_exact
    log(f"B3 exact-count no-options examples added: {len(b3_exact):,} (0..{exact_max}, 0 held-out leaks)")
'''
    c3 = c3.replace(anchor, exact_injection)

    # Also update smoke-test special sampling to include exact_count examples
    c3 = c3.replace(
        'special = [x for x in examples if (MODE == "b" and x["eidx"] in SOFT) or x["kind"] == "options"]',
        'special = [x for x in examples if x["kind"] in ("options", "exact_count")]',
    )

    # Audit item C5: synchronize time-limit stop decision across DDP ranks via broadcast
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

    # Cell 4: update launch script path
    c4 = "".join(nb["cells"][4]["source"])
    c4 = c4.replace("L2S2-train.py", "B3-train.py")
    _set_src(nb["cells"][4], c4)

    _validate_notebook_python(nb, "b3-train-3b-exact-counts")
    return nb


def build_b3_eval() -> dict:
    orig = json.loads((CT / "l2-step4d-counts-without-options.ipynb").read_text(encoding="utf-8"))
    nb = _clear_outputs(orig)

    cell0 = """# Future Work B3 (Evaluation): Exact counts with NO answer options on 2,002 fair questions (GPU T4)

Copied from `Champion_Task/l2-step4d-counts-without-options.ipynb`, evaluating the B3-trained 3B adapter (`b3-exact-count/final`) on all 2,002 fair building-counting questions with no answer options shown.

## Pre-registered pass rule (fixed 9 Dec 2026)
1. **Test 1 (snapped vs blind rule):** snapped accuracy **> 40.9%** AND exact McNemar `p < 0.05` against the blind no-image rule on the same 2,002 fair questions.
2. **Test 2 (mean error vs today's 3B):** mean absolute count error **< 4.12** buildings (also reports comparison against C4 raw count `3.78`).

Set `SMOKE_TEST = True` for a 16-question check (~1 min), then `SMOKE_TEST = False` for all 2,002 fair questions (~60 min on one T4).
"""
    _set_src(nb["cells"][0], cell0)

    c2 = "".join(nb["cells"][2]["source"])
    c2 = c2.replace(
        "SMOKE_TEST = False             # True = 16 questions",
        'SMOKE_TEST = False             # B3 eval (~1 h on one T4): full 2,002 fair questions directly\n'
        'ADAPTER_SUBDIR = "b3-exact-count/final"   # B3 trained adapter pushed before scoring',
    )
    c2 = c2.replace(
        'OUT_DIR = Path("/kaggle/working/L2S4D")',
        'OUT_DIR = Path("/kaggle/working/B3-eval-no-options")',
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
        'local = snapshot_download(ADAPTER_REPO, allow_patterns=[f"{which}/final/*"], token=hf_token())\n'
        '        model = PeftModel.from_pretrained(model, str(Path(local) / which / "final")).merge_and_unload()',
        'local = snapshot_download(ADAPTER_REPO, allow_patterns=[f"{ADAPTER_SUBDIR}/*"], token=hf_token())\n'
        '        model = PeftModel.from_pretrained(model, str(Path(local) / ADAPTER_SUBDIR)).merge_and_unload()',
    )
    c2 = c2.replace(
        'selection = json.loads(one("L2S3/selection.json", "attach Your Work -> l2-step3-heldout-select").read_text(encoding="utf-8"))\n'
        'WINNER = selection["winner"]\n'
        'assert WINNER in ("b", "c"), "step 3\'s output holds no winner: was it a smoke test?"',
        'selection = {"winner": "b3-exact-count", "reason": "B3 exact no-options counting adapter"}\n'
        'WINNER = "b3-exact-count"',
    )
    _set_src(nb["cells"][2], c2)

    # Cell 6: add exact McNemar test against blind rule (40.9%) and pass rule verdict
    c6 = "".join(nb["cells"][6]["source"])
    extra_check = """
# --- B3 pre-registered pass rule: snapped > 40.9% (exact McNemar p < 0.05) AND mean error < 4.12 ---
from scipy.stats import binomtest

blind_right = pd.Series([no_image_rule(v) == t for v, t in zip(Q["values"], Q["truth_letter"])], index=Q.index)
only_b3 = int((Q["nearest_right"] & ~blind_right).sum())
only_blind = int((~Q["nearest_right"] & blind_right).sum())
mcnemar_p = float(binomtest(only_b3, only_b3 + only_blind, 0.5).pvalue) if (only_b3 + only_blind) else 1.0
blind_pct = round(100 * float(blind_right.mean()), 2)
test1_pass = bool(summary["nearest_option_right_pct"] > blind_pct and mcnemar_p < 0.05)
test2_pass = bool(summary["mean_abs_error"] < 4.12)
summary["b3_pass_rule"] = {
    "blind_rule_pct": blind_pct,
    "only_b3_right": only_b3,
    "only_blind_right": only_blind,
    "mcnemar_p": mcnemar_p,
    "test1_snapped_beats_blind": test1_pass,
    "test2_mean_error_below_4_12": test2_pass,
    "mean_error_below_c4_3_78": bool(summary["mean_abs_error"] < 3.78),
    "passes": bool(test1_pass and test2_pass),
}
(OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print("B3 pass rule verdict:", json.dumps(summary["b3_pass_rule"], indent=2))
"""
    _set_src(nb["cells"][6], c6 + extra_check)
    _validate_notebook_python(nb, "b3-eval-no-options")
    return nb


def build_b4_grpo() -> dict:
    orig = json.loads((CT / "l2-step5b-grpo-counting.ipynb").read_text(encoding="utf-8"))
    nb = _clear_outputs(orig)

    cell0 = """# Future Work B4: Counting with reinforcement learning (GRPO v2: strict reward, few-buildings-first, flat-group early stop)

Copied from `Champion_Task/l2-step5b-grpo-counting.ipynb` (original untouched), preserving all safety guards (`answer_safe` for unreadable photos, checkpoint uploads every 25 updates, and final adapter push to HF BEFORE scoring).

## What changes from step 5b (and nothing else)
1. **Configurable base adapter (`BASE_ADAPTER_SUBDIR`):** defaults to `"c/final"` (today's 3B) and can be switched in one line to `"b3-exact-count/final"` to stack on B3 if B3 passes.
2. **Strict exact / within-1 reward:** `1.0` if `n == truth`, `0.5` if `|n - truth| == 1`, else `0.0` (0.0 without a number). Removes the smooth partial-credit plateau that caused step 5b to collapse onto two numbers (`2` and `9`).
3. **Few-buildings-first ordering:** training questions are ordered ascending by `truth` (`1..20`, deterministic tie-break within each count) instead of random order, so early updates learn exact counting on small counts first.
4. **Flat-group early stop:** monitors rolling flat-group fraction (`std(rewards) < 1e-6` over the last 64 questions); stops training cleanly and still pushes the adapter BEFORE scoring if `>= 75%` of recent groups produce zero learning signal (step 5b had 501 / 935 flat groups).

## Pre-registered pass rule (fixed 9 Dec 2026)
On the 2,002 fair building-counting questions with no options:
1. **Exact count accuracy > 22.6%** (above the 22.58% starting baseline).
2. **Snapped accuracy > 40.9%** (beats blind rule under exact McNemar `p < 0.05`).

## Account & run steps (`redwannewaz`, acc3, 28.86 GPU h remaining)
1. Run with `SMOKE_TEST = True` first (8 questions / 2 updates + 16 fair questions plus the unreadable photo).
2. Flip `SMOKE_TEST = False` for the 9 h run (~10 GPU h budget).
"""
    _set_src(nb["cells"][0], cell0)

    c2 = "".join(nb["cells"][2]["source"])
    assert "SMOKE_TEST = False" in c2
    c2 = c2.replace(
        "SMOKE_TEST = False             # True = 8 training questions (2 updates), 16 fair questions plus the unreadable one",
        'SMOKE_TEST = False             # B4 smoke passed (9 Dec); running FULL 9 h GRPO v2 run\n'
        'BASE_ADAPTER_SUBDIR = "c/final"  # Set to "b3-exact-count/final" to stack on B3 weights',
    )
    c2 = c2.replace('OUT_DIR = Path("/kaggle/working/L2S5B")', 'OUT_DIR = Path("/kaggle/working/B4-GRPO-v2")')
    c2 = c2.replace('HF_DIR = "rl-count-b"', 'HF_DIR = "b4-grpo-v2"')
    c2 = c2.replace('MERGED = Path("/tmp/l2s5b_merged_fp16")', 'MERGED = Path("/tmp/b4_grpo_v2_merged_fp16")')
    c2 = c2.replace(
        '"eval_batch": 8, "eval_questions": 16 if SMOKE_TEST else None, "smoke_test": SMOKE_TEST}',
        '"eval_batch": 8, "eval_questions": 16 if SMOKE_TEST else None, "smoke_test": SMOKE_TEST,\n'
        '       "base_adapter_subdir": BASE_ADAPTER_SUBDIR, "flat_window": 64, "flat_stop_rate": 0.75, "flat_min_seen": 80}',
    )
    _set_src(nb["cells"][2], c2)

    # Cell 3: strict exact/within-1 reward + few-buildings-first ordering
    c3 = "".join(nb["cells"][3]["source"])
    old_reward = '''def reward(answer, truth):
    """Fixed 30 Nov: 1 for the exact count, else 1 - |n - truth| / max(truth, 2), never below 0; 0 without a number."""
    n = number(answer)
    if n != n:
        return 0.0
    return 1.0 if n == truth else max(0.0, 1.0 - abs(n - truth) / max(truth, 2))

assert reward("7", 7) == 1.0 and reward("5", 7) == 1 - 2 / 7 and reward("no", 3) == 0.0 and reward("3", 1) == 0.0'''
    new_reward = '''def reward(answer, truth):
    """B4 strict reward (9 Dec): 1.0 exact, 0.5 within 1, 0.0 otherwise (0.0 without a number)."""
    n = number(answer)
    if n != n:
        return 0.0
    diff = abs(n - truth)
    if diff == 0:
        return 1.0
    if diff <= 1.0:
        return 0.5
    return 0.0

assert reward("7", 7) == 1.0 and reward("6", 7) == 0.5 and reward("5", 7) == 0.0 and reward("no", 3) == 0.0'''
    assert old_reward in c3, "Expected reward block in step 5b Cell 3"
    c3 = c3.replace(old_reward, new_reward)

    old_order = 'random.Random(CFG["seed"]).shuffle(train)\ntrain = train[:CFG["max_questions"]]'
    new_order = (
        'random.Random(CFG["seed"]).shuffle(train)\n'
        'train.sort(key=lambda q: q["truth"])   # B4 curriculum: few-buildings-first (1..20)\n'
        'train = train[:CFG["max_questions"]]'
    )
    assert old_order in c3
    c3 = c3.replace(old_order, new_order)
    _set_src(nb["cells"][3], c3)

    # Cell 4: configurable base adapter path
    c4 = "".join(nb["cells"][4]["source"])
    c4 = c4.replace(
        'local = snapshot_download(ADAPTER_REPO, allow_patterns=["c/final/*"], token=hf_token())',
        'local = snapshot_download(ADAPTER_REPO, allow_patterns=[f"{BASE_ADAPTER_SUBDIR}/*"], token=hf_token())',
    )
    c4 = c4.replace(
        'PeftModel.from_pretrained(base, str(Path(local) / "c" / "final"))',
        'PeftModel.from_pretrained(base, str(Path(local) / BASE_ADAPTER_SUBDIR))',
    )
    _set_src(nb["cells"][4], c4)

    # Cell 5: add rolling flat-group early stop
    c5 = "".join(nb["cells"][5]["source"])
    c5 = c5.replace(
        'group_rewards = []',
        'group_rewards, flat_flags, stopped_flat = [], [], False',
    )
    old_flat = '''    if float(r.std()) < 1e-6:                    # equal scores: no advantage, nothing to learn from this group
        skipped += 1
    else:'''
    new_flat = '''    is_flat = float(r.std()) < 1e-6
    flat_flags.append(1 if is_flat else 0)
    if is_flat:                                  # equal scores: no advantage, nothing to learn from this group
        skipped += 1
    else:'''
    assert old_flat in c5
    c5 = c5.replace(old_flat, new_flat)
    old_append = '    log.append(entry)\nTRAIN_HOURS = (time.time() - t0) / 3600'
    new_append = (
        '    log.append(entry)\n'
        '    if (not SMOKE_TEST) and seen >= CFG["flat_min_seen"]:\n'
        '        recent_flat = float(np.mean(flat_flags[-CFG["flat_window"]:]))\n'
        '        if recent_flat >= CFG["flat_stop_rate"]:\n'
        '            stopped_flat = True\n'
        '            print(f"Flat-group early stop at question {seen}: {recent_flat:.1%} of last {CFG[\'flat_window\']} groups flat.", flush=True)\n'
        '            break\n'
        'TRAIN_HOURS = (time.time() - t0) / 3600'
    )
    assert old_append in c5
    c5 = c5.replace(old_append, new_append)
    _set_src(nb["cells"][5], c5)

    # Cell 6: add B4 pass rule (exact > 22.6% AND snapped > 40.9%)
    c6 = "".join(nb["cells"][6]["source"])
    c6 = c6.replace(
        'test2 = bool(stats(AFTER)["mean_abs_error"] < 3.78)',
        'test2 = bool(stats(AFTER)["exact_pct"] > 22.6)\n'
        'summary_extra_b4 = {"stopped_flat_early": stopped_flat, "exact_above_22_6": test2, "mean_error_below_3_78": bool(stats(AFTER)["mean_abs_error"] < 3.78)}',
    )
    c6 = c6.replace(
        '"test2_mean_error_below_3.78": test2, "passes": test1 and test2,',
        '"test2_exact_above_22_6": test2, "stopped_flat_early": stopped_flat, "passes": test1 and test2,',
    )
    c6 = c6.replace(
        'f"- **Test 2** (mean error below C4\'s 3.78): {test2}", f"- **Passes:** {summary[\'passes\']}",',
        'f"- **Test 2** (exact count accuracy > 22.6%): {test2}", f"- **Passes:** {summary[\'passes\']}",',
    )
    _set_src(nb["cells"][6], c6)

    _validate_notebook_python(nb, "b4-grpo-counting-v2")
    return nb


def write_kernel(folder: Path, user: str, slug: str, title: str, nb: dict,
                 dataset_sources: list[str], kernel_sources: list[str],
                 live_slug: str | None = None) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    nb_file = f"{slug}.ipynb"
    (folder / nb_file).write_text(json.dumps(nb, indent=1), encoding="utf-8")
    kid = live_slug or slug
    meta = {
        "id": f"{user}/{kid}",
        "title": kid,
        "code_file": nb_file,
        "language": "python",
        "kernel_type": "notebook",
        "is_private": True,
        "enable_gpu": True,
        "enable_tpu": False,
        "enable_internet": True,
        "machine_shape": "NvidiaTeslaT4",
        "keywords": [],
        "dataset_sources": dataset_sources,
        "kernel_sources": kernel_sources,
        "competition_sources": [],
        "model_sources": [],
    }
    (folder / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


def main() -> None:
    b3_train_nb = build_b3_train()
    write_kernel(
        folder=HERE / "b3_train",
        user=ACC1_USER,
        slug="b3-train-3b-exact-counts",
        title="b3-train-3b-with-exact-no-options-counts",
        nb=b3_train_nb,
        dataset_sources=[
            "abrarmohammedtanzim/disasterm3-mirror",
            f"{ACC1_USER}/l2-hf-write-token",
        ],
        kernel_sources=[
            f"{ACC1_USER}/l2-step1-new-teacher",
            "abrar2222864642/l2-step1c-options-rerun",
        ],
        live_slug="b3-train-3b-with-exact-no-options-counts",
    )

    b3_eval_nb = build_b3_eval()
    write_kernel(
        folder=HERE / "b3_eval",
        user=ACC1_USER,
        slug="b3-eval-no-options",
        title="b3-eval-no-options",
        nb=b3_eval_nb,
        dataset_sources=[
            "redwannewaz/disasterm3-bench-mirror-v2",
            f"{ACC1_USER}/l2-hf-write-token",
        ],
        kernel_sources=[],
    )

    b4_nb = build_b4_grpo()
    write_kernel(
        folder=HERE / "b4_grpo",
        user=ACC3_USER,
        slug="b4-grpo-counting-v2",
        title="b4-grpo-counting-v2",
        nb=b4_nb,
        dataset_sources=[
            "abrarmohammedtanzim/disasterm3-mirror",
            "redwannewaz/disasterm3-bench-mirror-v2",
            f"{ACC3_USER}/l2-hf-write-token",
        ],
        kernel_sources=[],
    )
    print("Built and AST-validated all 3 B3/B4 Kaggle kernel folders.")


if __name__ == "__main__":
    main()
