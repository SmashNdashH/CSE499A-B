"""
ten_wording_flow.py
-------------------
New file (19 Dec 2026, report rewriting; rule and expectation in Future_Work/A1_report_wording/README.md,
"Report rewriting"). ten_flow.py's run (fixed_flow_c4.py on T2b's ten test scenes, unchanged) with the A1 wording
checker (wording_check.py, its 14 fixed rules, unchanged) inside the flow, treated like a wrong number:
  1. while a section is written, a sentence a rule flags joins the flow's problems, so the 7B is asked once more,
     with a note naming the sentence and what it may not say (the fixed flow's own "ask again" step);
  2. a sentence still flagged after that is removed (the last guard), and the run log says which, as the number
     guard does for numbers.
The rules' context is built from what the run was given: the damage facts, the map reading, the photo descriptions
and the guideline passages, never the model's own earlier reports (as the offline checker builds it), plus the
scene's hazard, its row kind and whether its facts show damage. Wording problems are not "made up" in the fixed
flow's sense, so a second answer is not refused for one; the guard removes what is left.
Run it like ten_flow.py, with DISASTELLER_FLOW=ten_wording and C4_SCENE=<one of the ten after-photos>.
"""
import json
import os
import re
import time
from pathlib import Path

import fixed_flow_c4 as c4
import wording_check as wc

ff = c4.ff
c4.SCENE_DIR = os.path.join(c4.HERE, "t2b_scenes")                 # ten_flow.py's scenes
c4.DB = os.path.join(c4.SCENE_DIR, "buildings_c4_scenes.sqlite")
c4.HOTSPOTS = os.path.join(c4.SCENE_DIR, "hotspots_c4_scenes.json")
c4.SCENES = json.load(open(os.path.join(c4.SCENE_DIR, "scenes.json"), encoding="utf-8"))

# What each rule means, for the note to the model
RULE_NOTES = {
    "hazard": "names a kind of disaster that this scene's facts don't have",
    "no_damage": "denies damage or danger, but the facts show damaged or destroyed buildings or a hot spot",
    "before_photo": "describes damage, debris, fire or water in the before-photo",
    "land_cover": "states the condition of roads, vegetation or open ground, which the damage model doesn't map",
    "as_done": "writes the response as already done or under way; the system only suggests what to do",
    "distance_safety": "turns a distance from the mapped damage into a promise of safety",
    "count_place": "puts a whole-photo count or grade in one part of the photo; the facts give no count per area",
    "unit": "calls damage patches buildings or structures; on this photo the counts are of damage patches",
    "contact": "gives a hotline, phone number, e-mail or website that no fact gives",
    "role": "gives a place a role (command centre, staging area, ...) that no fact gives",
    "facility": "says what buildings are used for, or whether such buildings stand, which no fact says",
    "advice": "gives public safety advice that no fact gives",
    "unseeable": "claims small details (cracks, broken windows) a satellite photo at this size can't show",
    "place": "names a street, district or building that appears in no fact",
}
FACTS_BLOCK = re.compile(r"(?m)^=== Facts: (.*?) ===\n")
LIVE = {"base": None, "inputs": set()}     # the scene's fixed fields, and every input text seen so far (lower case)


def allowed_inputs(facts: str) -> str:
    """The section's facts without the model's own earlier reports (the offline checker excludes them too)."""
    parts = FACTS_BLOCK.split(facts)
    return "\n".join(body for title, body in zip(parts[1::2], parts[2::2]) if not title.startswith("report of the"))


def context(facts: str) -> "wc.RunContext":
    if LIVE["base"] is None:
        info = c4.SCENES[c4.SCENE]
        _, counts, spots = c4.c4_facts(c4.SCENE, info)
        LIVE["base"] = {"hazard": info["disaster"].strip().lower(), "rows_kind": info["kind"].strip().lower(),
                        "has_damage": counts["damaged"] > 0 or counts["destroyed"] > 0 or bool(spots["hot_spots"])}
    LIVE["inputs"].add(allowed_inputs(facts).lower())
    b = LIVE["base"]
    return wc.RunContext(run_id="live", group="ten", scene_name=c4.SCENE, hazard=b["hazard"], rows_kind=b["rows_kind"],
                         has_damage_facts=True, has_damage=b["has_damage"],
                         allowed_inputs_lower="\n".join(sorted(LIVE["inputs"])), report_dir=Path("."))


def flagged(text: str, facts: str) -> list:
    """[(sentence span, [(rule, detail), ...])] for each sentence a rule flags."""
    ctx = context(facts)
    out = []
    for span in wc.split_sentences(text):
        hits = wc.check_sentence(span.text, ctx)
        if hits:
            out.append((span, hits))
    return out


def wording_problems(text: str, facts: str) -> list:
    """The flagged sentences as the fixed flow's problems: (kind, items, note to the model)."""
    problems = []
    for span, hits in flagged(text, facts):
        rules = sorted({rule for rule, _ in hits})
        problems.append((f"wording_{rules[0]}", [span.text.strip()],
                         f"Rewrite or leave out the sentence \"{span.text.strip()}\": it "
                         + "; it ".join(RULE_NOTES.get(r, r) for r in rules)
                         + ". Write only what the facts above give."))
    return problems


def remove_flagged(text: str, facts: str) -> tuple:
    """The last guard: the text without the sentences still flagged, tidied; and what was removed, by rule."""
    hits = flagged(text, facts)
    if not hits:
        return text, []
    out = text
    for span, _ in sorted(hits, key=lambda h: h[0].start, reverse=True):
        out = out[:span.start] + out[span.end:]
    lines = []
    for line in out.splitlines():
        stripped = re.sub(r"[ \t]{2,}", " ", line).rstrip()
        if re.fullmatch(r"\s*(?:[-*+]|\d+[.)])?\s*", stripped):      # a bullet left empty
            if stripped.strip():
                continue
        lines.append(stripped)
    out = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    if not out:
        out = "Not available offline: the facts don't support this section's statements."
    return out, [{"sentence": s.text.strip(), "rules": sorted({r for r, _ in h})} for s, h in hits]


_c4_find_problems = c4.find_problems                                 # the fixed flow's checks + the number check


def find_problems(text, facts, must_cite):
    return _c4_find_problems(text, facts, must_cite) + wording_problems(text, facts)


ff.find_problems = find_problems                                     # check_answer looks it up when it runs
_c4_check_answer = c4.check_answer                                   # ask again, number guard, ID guard


def check_answer(system, prompt, text, facts, must_cite, again_start, again_end, kept_if, max_tokens, fields):
    kept = _c4_check_answer(system, prompt, text, facts, must_cite, again_start, again_end, kept_if, max_tokens, fields)
    guarded, removed = remove_flagged(kept, facts)
    if removed:
        print(f"Wording guard: {fields['report']} / {fields['section']}: removed {len(removed)} sentence(s): "
              + "; ".join(f"{r['rules']} {r['sentence'][:80]!r}" for r in removed))
        ff.local_model._log_call({"kind": "wording_guard", "time": round(time.time(), 3), **fields, "removed": removed})
    return guarded


ff.check_answer = check_answer                                       # write_section looks it up when it runs

if __name__ == "__main__":
    c4.main()
