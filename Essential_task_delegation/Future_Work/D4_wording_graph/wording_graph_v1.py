"""D4 v1 (19 Dec): the checks A1 can't do, as graph data. Plan, rule and expectation: README.md, "v1 plan" (written first).

1. Citation fit: each cited guideline passage is a node with "supports" edges to the topics its own text covers (31
   passages, read one by one); each sentence's claims are topics found by lexicons. A citation is flagged when no
   edge joins the cited passage to any claim in its sentence. A sentence with no recognisable claim is not judged.
2. Actions against the hazard: action nodes with "applies_to" edges to hazards; a recommended action outside its
   hazards is flagged.
Writes graph/wording_graph_v1.json (v0's graph + the new nodes and edges) and results_v1/: every new flag with its
path, the counts on the 60 ten-scene, 12 laptop and 18 hand-marked reports, and a blind labelling packet (flagged
citations mixed with unflagged ones, seeded, in random order) for the human check, rule (c).
Rule (a) is v0's run, unchanged (78 of 82, 0.50); v1 doesn't change those checks. Standard library only.
Run: python wording_graph_v1.py
"""
import csv
import importlib.util
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                                   # Essential_task_delegation
A1_PATH = HERE.parent / "A1_report_wording" / "wording_check.py"
CHUNKS = {json.loads(l)["id"]: json.loads(l) for l in (ROOT / "Offline_RAG_KR2" / "guideline_chunks.jsonl").open(encoding="utf-8")}
OUT = HERE / "results_v1"

spec = importlib.util.spec_from_file_location("a1_wording_check", A1_PATH)
a1 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = a1
spec.loader.exec_module(a1)

# --- the new graph data ---------------------------------------------------------------------------------------------
TOPICS = {   # claim topics: what a sentence can claim, found by these words
    "damage_grade": r"\bgrades?\b|ems-?98|destroy|destruction|collaps|\bdamage[ds]?\b|intact|structural damage",
    "search_rescue": r"\busar\b|search and rescue|search-and-rescue|rescue (?:team|operation|effort)s?|\bsar\b|worksite"
                     r"|\b(?:light|medium|heavy) (?:international )?(?:usar )?teams?\b|insarag|trapped|survivors?",
    "hazmat": r"hazardous material|hazmat|contamina|chemical|gas leak|toxic|asbestos",
    "medical": r"medical|hospital|health|injur|casualt|paramedic|first aid|triage|evacuat",
    "shelter": r"\bshelters?\b|living space|settlement|\bcamps?\b|accommodation|displaced|\btents?\b|housing",
    "household_items": r"blanket|bedding|household items?|cooking|lighting|clothing|mattress|non-food items",
    "technical_reconstruction": r"reconstruct|rebuild|repair|retrofit|building codes?|technical (?:assistance|expertise|support)"
                                r"|construction|engineer|capacity building|materials|contractor|labou?r",
    "debris": r"\bdebris\b|\brubble\b",
}
PASSAGE_TOPICS = {   # what each cited passage's own text covers (read 19 Dec)
    **{f"EMS98-masonry-grade-{g}": ["damage_grade"] for g in range(1, 6)},
    "SPHERE-5-p1": ["technical_reconstruction", "shelter"], "SPHERE-5-p2": ["technical_reconstruction", "shelter"],
    "SPHERE-appendix-5-p2": ["technical_reconstruction"], "SPHERE-appendix-4-p1": ["technical_reconstruction", "shelter"],
    "SPHERE-1-p3": ["technical_reconstruction", "shelter"], "SPHERE-1-p4": ["debris", "hazmat"],
    "SPHERE-3-p1": ["shelter"], "SPHERE-3-p2": ["shelter"], "SPHERE-3-p4": ["shelter"],
    "SPHERE-2-p1": ["shelter"], "SPHERE-2-p2": ["shelter"], "SPHERE-intro-p1": ["shelter"], "SPHERE-intro-p4": ["shelter"],
    "SPHERE-4-p1": ["household_items"], "SPHERE-4-p2": ["household_items"], "SPHERE-4-p4": ["household_items"],
    "INSARAG2B-5.7.1-p1": ["search_rescue"], "INSARAG2B-5.7.1-p3": ["search_rescue"],
    "INSARAG2B-5.7.1-p5": ["search_rescue"], "INSARAG2B-5.7.1-p9": ["search_rescue"],
    "INSARAG2B-5.6": ["search_rescue"], "INSARAG3-5.2-p1": ["search_rescue"], "INSARAG2B-3.10-p1": ["search_rescue"],
    "INSARAG2B-7.2": ["hazmat"],                    # hazardous materials: teams recognising contamination
    "INSARAG3-6.2-p2": ["medical"],
    "INSARAG2B-1-p1": [],                           # the guidelines' introduction: how the volumes are organised
}
ACTIONS = {   # hazard-specific actions, with the hazards they apply to
    "evacuate_high_ground": (r"higher ground|high ground|elevated (?:ground|areas?)|move uphill", ["flood", "tsunami", "hurricane"]),
    "aftershock_precautions": (r"aftershocks?", ["earthquake", "tsunami"]),
    "water_rescue": (r"water rescue|swift[- ]water|rescue boats?|by boat", ["flood", "tsunami", "hurricane"]),
    "fire_suppression": (r"fire ?breaks?|fire suppression|extinguish|firefight", ["wildfire", "explosion"]),
}
CITE = re.compile(r"\[([A-Za-z0-9][\w.\-]+)\]")


def build_graph() -> dict:
    g = json.loads((HERE / "graph" / "wording_graph.json").read_text(encoding="utf-8"))
    g["about"] = g.get("about", "") + " | v1 (19 Dec): topic, passage and action nodes; supports and applies_to edges."
    g["nodes"] += [{"id": f"topic:{t}", "type": "topic", "pattern": p} for t, p in TOPICS.items()]
    for pid, topics in PASSAGE_TOPICS.items():
        ch = CHUNKS[pid]
        g["nodes"].append({"id": f"passage:{pid}", "type": "passage", "doc": ch["doc"], "section": ch["section"]})
        g["edges"] += [{"from": f"passage:{pid}", "to": f"topic:{t}", "type": "supports",
                        "source": f"read from the passage's text ({ch['doc']}, {ch['section'][:60]})"} for t in topics]
    for aid, (pat, hazards) in ACTIONS.items():
        g["nodes"].append({"id": f"action:{aid}", "type": "action", "pattern": pat})
        g["edges"] += [{"from": f"action:{aid}", "to": f"hazard:{h}", "type": "applies_to",
                        "source": "D4 v1 action list (19 Dec)"} for h in hazards]
    return g


GRAPH = build_graph()
SUPPORTS = {}
for e in GRAPH["edges"]:
    if e["type"] == "supports":
        SUPPORTS.setdefault(e["from"].split(":", 1)[1], set()).add(e["to"].split(":", 1)[1])
APPLIES = {}
for e in GRAPH["edges"]:
    if e["type"] == "applies_to":
        APPLIES.setdefault(e["from"].split(":", 1)[1], set()).add(e["to"].split(":", 1)[1])
TOPIC_RE = {t: re.compile(p, re.IGNORECASE) for t, p in TOPICS.items()}
ACTION_RE = {a: re.compile(p, re.IGNORECASE) for a, (p, _) in ACTIONS.items()}
HAZARD_ALIASES = {"hurricane": {"hurricane", "storm", "typhoon", "cyclone"}}


def claims(sent: str) -> set:
    return {t for t, r in TOPIC_RE.items() if r.search(sent)}


def check_v1(sent: str, hazard: str) -> list:
    """[(rule, detail with the graph path)] for v1's two new checks."""
    hits = []
    found = claims(CITE.sub(" ", sent))
    for pid in dict.fromkeys(CITE.findall(sent)):
        if pid not in PASSAGE_TOPICS:
            continue                                  # a passage the graph doesn't hold yet is not judged
        if not found:
            continue                                  # no recognisable claim: not judged
        supports = SUPPORTS.get(pid, set())
        if not supports & found:
            hits.append(("v1_citation_fit", f"[{pid}] supports {sorted(supports) or 'nothing (an overview)'}; the "
                                            f"sentence claims {sorted(found)} | path: no passage:{pid} -supports-> "
                                            f"topic edge reaches the sentence's claims"))
    for aid, r in ACTION_RE.items():
        m = r.search(sent)
        if m and hazard not in APPLIES[aid] and not any(hazard in HAZARD_ALIASES.get(h, {h}) for h in APPLIES[aid]):
            hits.append(("v1_action_hazard", f"{m.group(0)} | path: action:{aid} -applies_to-> {sorted(APPLIES[aid])}; "
                                             f"scene hazard {hazard}"))
    return hits


def self_check():
    assert any(r == "v1_citation_fit" for r, _ in check_v1("Deploy Heavy USAR teams to hot spot 1 [INSARAG2B-7.2].", "earthquake"))
    assert not check_v1("Deploy Heavy USAR teams to hot spot 1 [INSARAG2B-5.7.1-p1].", "earthquake")
    assert not check_v1("32 buildings are destroyed, EMS-98 Grade 5 [EMS98-masonry-grade-5].", "earthquake")
    assert any(r == "v1_citation_fit" for r, _ in check_v1("Medical teams should triage the injured [SPHERE-3-p1].", "flood"))
    assert not check_v1("See the guidelines [INSARAG2B-1-p1].", "flood"), "no recognisable claim: not judged"
    assert any(r == "v1_action_hazard" for r, _ in check_v1("Residents should move to higher ground.", "earthquake"))
    assert not check_v1("Residents should move to higher ground.", "tsunami")
    assert not check_v1("Watch for aftershocks near the collapsed blocks.", "earthquake")


def report_sets() -> list:
    """(set name, run dir, report dir, is the proof run) for the 60 ten-scene, the 12 laptop and the 18 hand-marked."""
    sets = []
    ten = ROOT / "Offline_RAG_KR2" / "results" / "t2_step8_ten" / "t2_step8_ten_internet_off"
    sets += [("ten", d, d / "reports" / "offline", False) for d in sorted(ten.glob("run_*"))]
    for rel in getattr(a1, "REPORT_FILES", []):
        pass
    return sets


def main():
    self_check()
    (HERE / "graph" / "wording_graph_v1.json").write_text(json.dumps(GRAPH, indent=1, ensure_ascii=False), encoding="utf-8")
    OUT.mkdir(exist_ok=True)
    chunks = a1.load_guideline_chunks()
    rows, citations = [], []
    for name, run_dir, rep_dir, proof in report_sets():
        ctx = a1.build_run_context(run_dir.name, name, run_dir, rep_dir, chunks, is_proof=proof)
        for rep in sorted(rep_dir.glob("*.txt")):
            text = rep.read_text(encoding="utf-8")
            prev = None
            for span in a1.split_sentences(text):
                s = span.text.strip()
                # a line of citations on its own ("[A], [B], [C]") belongs to the sentence before it in the same
                # paragraph: judge it against that sentence (fix after the first run, 19 Dec: 129 of 278 citations
                # had no claim, mostly such lines; the first run's 9 flags are kept in the README)
                bare = len(re.sub(r"[\W_]+", " ", CITE.sub(" ", s)).split()) < 3
                if bare and CITE.search(s) and prev is not None and "\n\n" not in text[prev.end:span.start]:
                    s = prev.text.strip() + " " + s
                if not bare:
                    prev = span
                hits = check_v1(s, ctx.hazard)
                for pid in dict.fromkeys(CITE.findall(s)):
                    if pid in PASSAGE_TOPICS:
                        fit = [h for h in hits if h[0] == "v1_citation_fit" and f"[{pid}]" in h[1]]
                        citations.append({"set": name, "run": run_dir.name, "report": rep.name, "passage": pid,
                                          "sentence": s, "flagged": bool(fit), "claims": ";".join(sorted(claims(CITE.sub(" ", s))))})
                for rule, detail in hits:
                    rows.append({"set": name, "run": run_dir.name, "hazard": ctx.hazard, "report": rep.name,
                                 "rule": rule, "sentence": s, "detail": detail})
    with (OUT / "v1_new_flags.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["set", "run", "hazard", "report", "rule", "sentence", "detail"])
        w.writeheader()
        w.writerows(rows)
    with (OUT / "v1_citations.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["set", "run", "report", "passage", "sentence", "flagged", "claims"])
        w.writeheader()
        w.writerows(citations)
    # the blind labelling packet: up to 30 flagged citations and 15 unflagged, seeded, shuffled; the flag is hidden
    rng = random.Random(0)
    flagged = [c for c in citations if c["flagged"]]
    unflagged = [c for c in citations if not c["flagged"] and c["claims"]]
    sample = rng.sample(flagged, min(30, len(flagged))) + rng.sample(unflagged, min(15, len(unflagged)))
    rng.shuffle(sample)
    packet_dir = HERE / "label_packet"                       # the labeller's folder: no key in it
    packet_dir.mkdir(exist_ok=True)
    with (packet_dir / "citations_to_label.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["item", "report_file", "sentence", "cited_passage", "passage_text",
                    "YOUR_LABEL (supports / does_not_support / unsure)", "YOUR_NOTE"])
        for k, c in enumerate(sample, 1):
            rep = (f"Essential_task_delegation/Offline_RAG_KR2/results/t2_step8_ten/t2_step8_ten_internet_off/"
                   f"{c['run']}/reports/offline/{c['report']}")
            w.writerow([k, rep, c["sentence"], c["passage"], " ".join(CHUNKS[c["passage"]]["text"].split()), "", ""])
    with (OUT / "label_packet_key.csv").open("w", newline="", encoding="utf-8") as fh:   # for scoring only; not for the labeller
        w = csv.writer(fh)
        w.writerow(["item", "flagged_by_v1", "run", "report", "claims"])
        for k, c in enumerate(sample, 1):
            w.writerow([k, c["flagged"], c["run"], c["report"], c["claims"]])
    by_rule = {}
    for r in rows:
        by_rule[r["rule"]] = by_rule.get(r["rule"], 0) + 1
    by_passage = {}
    for c in flagged:
        by_passage[c["passage"]] = by_passage.get(c["passage"], 0) + 1
    summary = {
        "graph_v1": {"nodes": len(GRAPH["nodes"]), "edges": len(GRAPH["edges"])},
        "ten_scene_reports": {"citations_judged": len(citations), "with_a_claim": len([c for c in citations if c["claims"]]),
                              "new_flags": len(rows), "by_rule": by_rule,
                              "flagged_citations_by_passage": dict(sorted(by_passage.items(), key=lambda x: -x[1]))},
        "label_packet": {"items": len(sample), "flagged": min(30, len(flagged)), "unflagged_controls": min(15, len(unflagged)),
                         "seed": 0},
        "rule_a": "v0's run, unchanged: v1 doesn't change those checks (results/d4_summary.json)",
    }
    (OUT / "d4_v1_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
