"""B6b step 1 (17 Dec): the teacher's "why?" explanations again, without the hidden-source wording.

B6's 3B learnt to write "the verified mask facts confirm..." (23 of 50 held-out explanations) because 942 of the 1,724
teacher explanations it was trained on say so: the 7B was shown the true mask counts and named them. This copies
b6_gen_7b/b6-gen-why-explanations-7b.ipynb (untouched) to b6b_gen_7b/ and changes only:
  - the prompt: one more rule, "write only about what the two photos show; never mention masks, facts, metadata,
    ground truth or verification" (the 7B still sees the counts, so its numbers stay right);
  - the code fact-check: an explanation that names a hidden source (mask, verified, fact(s), ground truth, metadata)
    is rejected, beside the old reasons;
  - the output folder on Hugging Face: b6b-why-explanations/ (B6's stays as it was);
  - the account: acc1 (its token dataset).
Run: python build_b6b_gen_notebook.py [--full]   (default: the 16-example smoke test)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FULL = "--full" in sys.argv
nb = json.loads((HERE / "b6_gen_7b" / "b6-gen-why-explanations-7b.ipynb").read_text(encoding="utf-8"))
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


put(0, src(0).replace("# Future Work B6 (Step 1):", "# Future Work B6b (Step 1, 17 Dec): B6's teacher explanations again, without naming masks or facts.\n\n"
                      "Changes from B6's notebook (copied, untouched): one more prompt rule (write only about what the photos show; never "
                      "mention masks, facts, metadata, ground truth or verification); the code check also rejects explanations that name "
                      "such a hidden source; outputs to `b6b-why-explanations/`. Why: 942 of B6's 1,724 kept explanations named the mask "
                      "facts, and B6's 3B copied it (23 of 50 held-out explanations).\n\n# (B6's original description follows)", 1))

c = src(2)
c = swap(c, 'HF_OUT_PREFIX = "b6-why-explanations"', 'HF_OUT_PREFIX = "b6b-why-explanations"   # B6b: its own folder; B6\'s stays')
c = swap(c, "SMOKE_TEST = False  # B6 step 1", f"SMOKE_TEST = {not FULL}  # B6b step 1 (smoke first: 16 entries); B6 step 1")
put(2, c)

c = src(4)
c = swap(c, "- Write plain text only, no bullet points or headings.\"\"\"",
         "- Write plain text only, no bullet points or headings.\n"
         "- Write only about what the two photos show. Never mention masks, facts, metadata, ground truth, or that anything "
         "was verified: the reader sees only the photos.\"\"\"")
c = swap(c, "    return len(reasons) == 0, reasons\n\ndef matches_label",
         "    # B6b: an explanation must not name a source the 3B will never see\n"
         "    for hit in HIDDEN_SOURCE_RE.finditer(text):\n"
         "        reasons.append(f\"hidden_source:{hit.group(0)}\")\n"
         "    return len(reasons) == 0, reasons\n\ndef matches_label")
c = swap(c, "def fact_check_b6(explanation, entry):",
         "HIDDEN_SOURCE_RE = re.compile(r\"(?i)\\bmasks?\\b|\\bverif\\w*|\\bfacts?\\b|ground[- ]truth|\\bmetadata\\b\")\n\n"
         "def fact_check_b6(explanation, entry):")
put(4, c)

nb["cells"] = cells
out = HERE / "b6b_gen_7b"
out.mkdir(exist_ok=True)
(out / "b6b-gen-why-explanations-7b.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
meta = json.loads((HERE / "b6_gen_7b" / "kernel-metadata.json").read_text(encoding="utf-8"))
meta.update(id="abrarmohammedtanzim/b6b-gen-why-explanations-7b", title="b6b-gen-why-explanations-7b",
            code_file="b6b-gen-why-explanations-7b.ipynb",
            dataset_sources=["abrarmohammedtanzim/disasterm3-mirror", "abrarmohammedtanzim/l2-hf-write-token"])
(out / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print(f"wrote {out} ({'full' if FULL else 'smoke'})")
