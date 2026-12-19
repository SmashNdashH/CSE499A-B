"""Report rewriting (19 Dec): the notebook that runs ten_wording_flow.py on the ten held-out test scenes, on acc3.

Copies Offline_RAG_KR2/t2_step8_ten_scenes_run.ipynb (the 7 Dec ten-scene run, untouched) to rewrite_run/ and changes
only: the first cell's text, the flow ("ten" -> "ten_wording") and the work folder, this session's copy of
run_with_netlog.py (it also knows "ten_wording"), the two new files written into the code folder after the dataset's
files are checked (ten_wording_flow.py, and the A1 checker wording_check.py; the dataset stays as it is), the
"Wording guard" lines shown while it runs, and the zip's name. Internet off, as on 7 Dec.
Run: python build_rewrite_notebook.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT / "Offline_RAG_KR2" / "t2_step8_ten_scenes_run.ipynb"
NEW_FILES = {
    "ten_wording_flow.py": (ROOT / "Offline_RAG_KR2" / "disasteller_offline" / "ten_wording_flow.py").read_text(encoding="utf-8"),
    "wording_check.py": (HERE / "wording_check.py").read_text(encoding="utf-8"),
}
nb = json.loads(SRC.read_text(encoding="utf-8"))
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


put(0, """# Report rewriting: the wording checker inside the report flow, on the ten held-out test scenes (internet off)

Built 19 Dec 2026 (Abrar's order: "report rewriting after D3"). A copy of `Offline_RAG_KR2/t2_step8_ten_scenes_run.ipynb` (the 7 Dec ten-scene run, unchanged): same model (our 7B, fp16 in vLLM on two T4s), same scenes, same flow, same pass rules, internet off. The one change is the flow: `ten_wording_flow.py`, which is `ten_flow.py` plus the A1 wording checker (`wording_check.py`, its 14 fixed rules, unchanged) treated like a wrong number:
1. a sentence a rule flags joins the section's problems, so the 7B is asked once more, with a note naming the sentence and what it may not say;
2. a sentence still flagged after that is removed (the last guard), and the run log says which ("Wording guard").

Both files are written into the code folder after the dataset's files are checked; the dataset stays as it is.

**Rule (fixed 19 Dec, before any code ran; `Future_Work/A1_report_wording/README.md`, "Report rewriting"):** scored on the PC by the A1 checker, unchanged, on the 60 new reports: (1) at most 15 flagged sentences (against 144 on 7 Dec); (2) 0 wrong numbers; (3) at least 85% of the 7 Dec reports' 31,452 words.
""")

c = src(1)
flow_line = next(l for l in c.splitlines() if l.startswith("FLOW = "))
c = swap(c, flow_line, 'FLOW = "ten_wording"             # ten_wording_flow.py: ten_flow.py + the A1 wording check and guard')
c = swap(c, 'WORK = "/kaggle/working/t2_step8_ten"', 'WORK = "/kaggle/working/a1_rewrite_ten"')
put(1, c)

c = src(6)
c = swap(c, '"fixed": "fixed_flow.py", "c4": "fixed_flow_c4.py", "ten": "ten_flow.py"}\'',
         '"fixed": "fixed_flow.py", "c4": "fixed_flow_c4.py", "ten": "ten_flow.py", "ten_wording": "ten_wording_flow.py"}\'')
blob = json.dumps(NEW_FILES, ensure_ascii=False)
assert '"""' not in blob
c += ('\n\n# Report rewriting (19 Dec): the two new files, carried in this notebook (the dataset stays as it is)\n'
      f'NEW_FILES = json.loads(r"""{blob}""")\n'
      'for _name, _text in NEW_FILES.items():\n'
      '    with open(os.path.join(DT_DIR, _name), "w", encoding="utf-8") as f:\n'
      '        f.write(_text)\n'
      '    print(f"{_name:45} <- this notebook ({len(_text):,} characters)")\n'
      'print("run_with_netlog.py (this session\'s copy) also knows the flow \'ten_wording\': ten_wording_flow.py")\n')
put(6, c)

c = src(17)
c = swap(c, '"Number guard",', '"Number guard", "Wording guard",')
put(17, c)

c = src(20)
c = swap(c, 'f"/kaggle/working/t2_step8_ten_internet_{INTERNET}"', 'f"/kaggle/working/a1_rewrite_ten_internet_{INTERNET}"')
put(20, c)

put(21, "**After the run:** the outputs go into `Future_Work/A1_report_wording/rewrite_run/full_out/`, and the A1 checker "
        "scores the 60 new reports on the PC against the rule (`score_rewrite.py`).\n")

nb["cells"] = cells
out = HERE / "rewrite_run"
out.mkdir(exist_ok=True)
(out / "a1-report-rewriting.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
meta = json.loads((ROOT / "Future_Work" / "B5_B7_skills" / "b5_bangla_v2" / "kernel-metadata.json").read_text(encoding="utf-8"))
meta.update(id="redwannewaz/a1-report-rewriting", title="a1-report-rewriting", code_file="a1-report-rewriting.ipynb",
            enable_internet=False)
(out / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print(f"wrote {out}: {sum(len(t) for t in NEW_FILES.values()):,} characters of new code carried in the notebook")
