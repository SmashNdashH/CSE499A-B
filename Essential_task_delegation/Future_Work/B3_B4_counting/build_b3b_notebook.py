"""B3b (17 Dec): B3's training with the exact-count examples capped at 300 per count (count-balanced).

B3 cut the 3B's mean count error from 4.12 to 3.52 without options but still answered "1" to 1,365 of 2,002 questions
and stayed below the blind rule (38.2% against 40.9% snapped). 1 is the most common target in its 7,103 exact-count
examples (1,662, 23%; 2: 993; 3: 684; 4: 517; 5: 456; 6 to 20: 101 to 313 each). B3b keeps at most 300 examples per
count, drawn with the run's seed, so 1 to 5 no longer dominate: 4,278 examples, the share of "1" 7%.

Copies b3_train/b3-train-3b-exact-counts.ipynb (acc1's copy, untouched) to b3b_train/ and changes only: the cap (in the
config and in the cell that builds the exact-count examples), the Hugging Face folders (b3b-balanced-count/), and the
smoke-test switch. Everything else is B3's (option (c)'s mix, the fp32 vision fix, the trainer, the pushes).
Run: python build_b3b_notebook.py [--full] [--acc3]   (default: the smoke test, on acc1)
--acc3 (19 Dec): the same notebook for acc3 (redwannewaz), which can read both kernel inputs (acc1's 7B teacher answers,
acc2's options re-run) while acc1 trains B6b; only the token dataset attached changes (the notebook finds the token
file by searching its inputs). Written to b3b_train_acc3/.
--acc4 (20 Dec): the same notebook for acc4 (tamannamou123), which can't read those two kernel outputs. Instead it
attaches tamannamou123/l2-step1-teacher-files, a private copy of the two files the notebook reads
(L2S1-new-teacher/disasterm3_distillation_cot_train.json and L2S1c/options_kept.jsonl, checked identical to the kernel
outputs by MD5 on 20 Dec). The notebook finds them by the same paths. Written to b3b_train_acc4/. Every account resumes
from the same Hugging Face checkpoints (b3b-balanced-count/checkpoints).
--acc5 (21 Dec): the same as --acc4 for acc5 (torshaalam), with its own teacher-files copy and token dataset; written to
b3b_train_acc5/. acc5 runs two GPU sessions at once, so it can take B3b's session 5 beside B6b's last session.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FULL = "--full" in sys.argv
ACC3 = "--acc3" in sys.argv
ACC4 = "--acc4" in sys.argv
ACC5 = "--acc5" in sys.argv
assert ACC3 + ACC4 + ACC5 <= 1, "one account at a time"
CAP = 300
nb = json.loads((HERE / "b3_train" / "b3-train-3b-exact-counts.ipynb").read_text(encoding="utf-8"))
cells = nb["cells"]


def src(i):
    return "".join(cells[i]["source"])


def put(i, text):
    cells[i]["source"] = text.splitlines(keepends=True)
    if cells[i]["cell_type"] == "code":
        cells[i]["outputs"], cells[i]["execution_count"] = [], None


def swap(text, old, new):
    assert text.count(old) == 1, f"expected once: {old[:70]!r} ({text.count(old)})"
    return text.replace(old, new)


c = src(2)
c = swap(c, "SMOKE_TEST = False             # B3 smoke passed (9 Dec); running FULL session 1 (auto-resumes from HF)",
         f"SMOKE_TEST = {not FULL}             # B3b: smoke first; then the full run (auto-resumes from HF)")
c = swap(c, '"hub_dir": "b3-exact-count/checkpoints", "final_dir": "b3-exact-count/final",',
         '"hub_dir": "b3b-balanced-count/checkpoints", "final_dir": "b3b-balanced-count/final",   # B3b: its own folders')
c = swap(c, '"add_exact_counts": ADD_EXACT_COUNTS, "exact_count_max": EXACT_COUNT_MAX,',
         f'"add_exact_counts": ADD_EXACT_COUNTS, "exact_count_max": EXACT_COUNT_MAX, "exact_count_cap": {CAP},   # B3b: at most {CAP} per count')
put(2, c)

c = src(3)
c = swap(c, '    assert len(b3_exact) > 0, "Expected non-empty exact-count training examples for B3"\n',
         '    assert len(b3_exact) > 0, "Expected non-empty exact-count training examples for B3"\n'
         '    # B3b: at most exact_count_cap examples per count, drawn with the run\'s seed (B3 had 1,662 of 7,103 answering "1")\n'
         '    cap = CFG.get("exact_count_cap")\n'
         '    if cap:\n'
         '        by_count = {}\n'
         '        for x in b3_exact:\n'
         '            by_count.setdefault(int(x["answer"]), []).append(x)\n'
         '        rng_cap = random.Random(CFG["seed"])\n'
         '        before = len(b3_exact)\n'
         '        b3_exact = [x for k in sorted(by_count) for x in (by_count[k] if len(by_count[k]) <= cap else rng_cap.sample(by_count[k], cap))]\n'
         '        log(f"B3b: exact-count examples capped at {cap} per count: {before:,} -> {len(b3_exact):,}; "\n'
         '            f"answer 1 now {sum(x[\'answer\'] == \'1\' for x in b3_exact):,}")\n')
put(3, c)
assert "import random" in "".join(src(i) for i in range(len(cells))), "the notebook must import random"

c = src(0)
put(0, "# Future work B3b (17 Dec): B3 with the exact-count examples capped at 300 per count\n\n"
       "B3 answered \"1\" to 1,365 of 2,002 counting questions without options; 1 was 23% of its exact-count targets. "
       "B3b keeps at most 300 examples per count (seeded draw): 4,278 examples, \"1\" at 7%. Everything else is B3's. "
       "Rule and expectation: `Future_Work/B3_B4_counting/README.md`, \"B3b\".\n\n" + c)

nb["cells"] = cells
out = HERE / ("b3b_train_acc3" if ACC3 else "b3b_train_acc4" if ACC4 else "b3b_train_acc5" if ACC5 else "b3b_train")
out.mkdir(exist_ok=True)
(out / "b3b-train-3b-balanced-counts.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
meta = json.loads((HERE / "b3_train" / "kernel-metadata.json").read_text(encoding="utf-8"))
owner = ("redwannewaz" if ACC3 else "tamannamou123" if ACC4 else "torshaalam" if ACC5 else "abrarmohammedtanzim")
meta.update(id=f"{owner}/b3b-train-3b-balanced-counts", title="b3b-train-3b-balanced-counts",
            code_file="b3b-train-3b-balanced-counts.ipynb")
if ACC3 or ACC4 or ACC5:
    assert "abrarmohammedtanzim/l2-hf-write-token" in meta["dataset_sources"], meta["dataset_sources"]
    meta["dataset_sources"] = [d.replace("abrarmohammedtanzim/l2-hf-write-token", f"{owner}/l2-hf-write-token")
                               for d in meta["dataset_sources"]]
if ACC4 or ACC5:
    assert sorted(meta["kernel_sources"]) == ["abrar2222864642/l2-step1c-options-rerun",
                                              "abrarmohammedtanzim/l2-step1-new-teacher"], meta["kernel_sources"]
    meta["kernel_sources"] = []
    meta["dataset_sources"].append(f"{owner}/l2-step1-teacher-files")
(out / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print(f"wrote {out} ({'full' if FULL else 'smoke'}; cap {CAP})")
