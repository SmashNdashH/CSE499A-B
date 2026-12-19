"""Checks for the report-rewriting flow (Offline_RAG_KR2/disasteller_offline/ten_wording_flow.py), on the PC, no model.

1. The flow's own logic, with stand-ins for the report flow's modules (they need the model server): earlier reports
   don't count as support; a flagged sentence becomes a problem note; the last guard removes exactly the flagged
   sentences and tidies what is left.
2. The worst case for the rule "the new reports keep at least 85% of the old reports' words": the 7 Dec ten-scene
   reports with only the guard (as if the 7B fixed nothing when asked again), scored with the offline checker's own
   context. Prints the sentences and words that would go.
Run: python test_rewrite_flow.py
"""
import importlib.util
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                                  # Essential_task_delegation
FLOW = ROOT / "Offline_RAG_KR2" / "disasteller_offline" / "ten_wording_flow.py"
RUNS = ROOT / "Offline_RAG_KR2" / "results" / "t2_step8_ten" / "t2_step8_ten_internet_off"
sys.path.insert(0, str(HERE))
import wording_check as wc  # noqa: E402

# --- 1. the flow's logic, with stand-ins ----------------------------------------------------------------------------
logged = []
ff = types.SimpleNamespace(find_problems=None, check_answer=None,
                           local_model=types.SimpleNamespace(_log_call=logged.append))
c4 = types.ModuleType("fixed_flow_c4")
c4.ff, c4.HERE, c4.SCENE = ff, str(HERE), "scene_x.png"
c4.find_problems = lambda text, facts, must_cite: [("number_wrong", ["7"], "a number note")] if "seven" in text else []
c4.check_answer = lambda system, prompt, text, *a, **k: text          # the first answer is kept, as is
c4.c4_facts = lambda scene, info: ("", {"damaged": 3, "destroyed": 1}, {"hot_spots": [{"rank": 1}]})
sys.modules["fixed_flow_c4"] = c4
real_load = __import__("json").load
__import__("json").load = lambda f, **k: {"scene_x.png": {"disaster": "Earthquake", "kind": "outline"}}
try:
    open_ = open
    import builtins
    builtins.open = lambda *a, **k: types.SimpleNamespace(read=lambda: "{}")   # scenes.json, read at import
    spec = importlib.util.spec_from_file_location("ten_wording_flow", FLOW)
    twf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(twf)
finally:
    builtins.open = open_
    __import__("json").load = real_load
twf.c4.SCENES = {"scene_x.png": {"disaster": "Earthquake", "kind": "outline"}}

facts = ("=== Facts: damage facts for the photo pair ===\nEstimated buildings: damaged 3, destroyed 1. hot spot 1.\n\n"
         "=== Facts: report of the Expert team ===\nThe Main Street command centre is ready.\n")
assert "command centre" not in twf.allowed_inputs(facts), "an earlier report must not count as an input"
text = ("The earthquake damaged 3 buildings.\nRoads appear inundated near the hot spot.\n"
        "- Shelters were established in the safe area.\n- The hot spot needs search teams first.")
probs = twf.find_problems(text, facts, False)
kinds = sorted(k for k, _, _ in probs)
assert any(k.startswith("wording_") for k in kinds), kinds
assert all(k.startswith("wording_") for k in kinds), "no number problem expected in this text"
assert any("Rewrite or leave out the sentence" in n for _, _, n in probs)
kept = twf.check_answer("s", "p", text, facts, False, "", "", None, 400, {"report": "R.txt", "section": "S"})
assert "inundated" not in kept and "were established" not in kept, kept
assert "The earthquake damaged 3 buildings." in kept and "The hot spot needs search teams first." in kept, kept
assert logged and logged[-1]["kind"] == "wording_guard" and len(logged[-1]["removed"]) == 2, logged
assert "\n- \n" not in kept and not kept.startswith("- \n"), repr(kept)
assert twf.find_problems("seven roads appear flooded", facts, False)[0][0] == "number_wrong"
print("1. flow logic: earlier reports excluded; flags become notes; the guard removed exactly the 2 flagged "
      f"sentences and kept the rest:\n{kept}\n")

# --- 2. the worst case on the 7 Dec reports: the guard alone ---------------------------------------------------------
chunks = wc.load_guideline_chunks()
total_words = kept_words = n_flags = n_reports_flagged = 0
by_rule = {}
for run_dir in sorted(RUNS.glob("run_*")):
    rep_dir = run_dir / "reports" / "offline"
    ctx = wc.build_run_context(run_dir.name, "ten", run_dir, rep_dir, chunks)
    for rep in sorted(rep_dir.glob("*.txt")):
        text = rep.read_text(encoding="utf-8")
        words = len(text.split())
        spans = [(s, wc.check_sentence(s.text, ctx)) for s in wc.split_sentences(text)]
        spans = [(s, h) for s, h in spans if h]
        out = text
        for s, _ in sorted(spans, key=lambda x: x[0].start, reverse=True):
            out = out[:s.start] + out[s.end:]
        total_words += words
        kept_words += len(out.split())
        n_flags += len(spans)
        n_reports_flagged += bool(spans)
        for _, h in spans:
            for r in {r for r, _ in h}:
                by_rule[r] = by_rule.get(r, 0) + 1
print(f"2. the 7 Dec reports: {n_flags} flagged sentences in {n_reports_flagged} reports (A1 counted 144 in 42); "
      f"by rule {dict(sorted(by_rule.items(), key=lambda x: -x[1]))}")
print(f"   the guard alone would keep {kept_words:,} of {total_words:,} words ({100 * kept_words / total_words:.1f}%; "
      "rule 3 needs at least 85%)")
assert n_flags == 144, f"the offline checker's count changed: {n_flags}"
print("ALL CHECKS PASSED")
