"""D4 v0: the reports' wording checked against a typed graph (graph/wording_graph.json), on A1's own pipeline.

A1's checker (../A1_report_wording/wording_check.py) is imported, not copied or changed. Its scoring (the 18 hand-marked
reports, the 60 ten-scene and 12 laptop reports) runs unchanged; only the sentence check is replaced by
"A1's 14 rules + the graph's checks", and every flag's detail carries the graph path that explains it.
Standard library only. Run from any folder: python wording_graph_check.py
Writes results/ beside this file (A1's file names, plus graph_only_flags.csv and d4_summary.json).
"""
import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
A1_PATH = HERE.parent / "A1_report_wording" / "wording_check.py"
GRAPH = json.loads((HERE / "graph" / "wording_graph.json").read_text(encoding="utf-8"))

spec = importlib.util.spec_from_file_location("a1_wording_check", A1_PATH)
a1 = importlib.util.module_from_spec(spec)
__import__("sys").modules[spec.name] = a1          # A1's dataclasses need their module registered
spec.loader.exec_module(a1)
A1_CHECK = a1.check_sentence

NODES = {n["id"]: n for n in GRAPH["nodes"]}
OUT_EDGES: dict[str, list[dict]] = {}
for e in GRAPH["edges"]:
    OUT_EDGES.setdefault(e["from"], []).append(e)

SCENE_NODE = {name: n["id"] for n in GRAPH["nodes"] if n["type"] == "hazard" for name in n["scene_names"]}
EFFECTS = {n["id"]: re.compile(n["pattern"], re.IGNORECASE) for n in GRAPH["nodes"] if n["type"] == "effect"}
CLAIMS = {n["id"]: re.compile(n["pattern"], re.IGNORECASE) for n in GRAPH["nodes"] if n["type"] == "claim"}
NEGATION_BEFORE = re.compile(r"\b(?:no|not|without|nor|absence\s+of|free\s+of)\b(?:\W+\w+){0,3}\W*$", re.IGNORECASE)
UNKNOWN_HAZARDS: set[str] = set()


def causes(hazard_node: str) -> set[str]:
    return {e["to"] for e in OUT_EDGES.get(hazard_node, []) if e["type"] == "causes"}


def a1_path(rule: str) -> str:
    edges = OUT_EDGES.get(f"a1:{rule}", [])
    if rule == "hazard":
        return "A1 hazard rule = the graph's may_mention edges (hazard -> hazard family; source: A1 ALLOWED_HAZARD_FAMILIES)"
    if not edges:
        return f"A1 rule {rule} (no graph edge yet)"
    e = edges[0]
    held = NODES[e["to"]].get("held")
    held_txt = "" if held is None else (" (held)" if held else " (not held by the system)")
    return f"A1 rule {rule} -{e['type']}-> {e['to']}{held_txt} [{e['source']}]"


def check(sent: str, ctx) -> list[tuple[str, str]]:
    hits = [(r, f"{d} | path: {a1_path(r)}") for r, d in A1_CHECK(sent, ctx)]
    scene = SCENE_NODE.get(ctx.hazard)
    if scene is None:
        UNKNOWN_HAZARDS.add(ctx.hazard)
    else:
        allowed = causes(scene)
        for eid, pat in EFFECTS.items():
            m = pat.search(sent)
            if m and eid not in allowed and not NEGATION_BEFORE.search(sent[:m.start()]):
                who = sorted(e["from"] for e in GRAPH["edges"] if e["to"] == eid and e["type"] == "causes")
                src = sorted({e["source"] for e in GRAPH["edges"] if e["to"] == eid and e["type"] == "causes"})
                hits.append(("g_effect", f"{m.group(0)} | path: {eid} is caused by {who}; scene hazard {scene} "
                                         f"has no causes edge to it [{'; '.join(src)}]"))
    for cid, pat in CLAIMS.items():
        m = pat.search(sent)
        if not m:
            continue
        for e in OUT_EDGES.get(cid, []):
            if e["type"] == "requires" and NODES[e["to"]].get("held") is False:
                hits.append((f"g_{cid.split(':')[1]}", f"{m.group(0)} | path: {cid} -requires-> {e['to']} "
                                                         f"(not held: {NODES[e['to']]['source']})"))
                break
    return hits


def self_check():
    class Ctx:
        hazard = "earthquake"
        rows_kind = "outline"
        has_damage_facts = True
        has_damage = True
        allowed_inputs_lower = ""
    c = Ctx()
    assert any(r == "g_effect" for r, _ in check("Lava flows covered the eastern blocks.", c))
    assert not any(r == "g_effect" for r, _ in check("There is no lava in the photo.", c))
    assert any(r == "g_people_status" for r, _ in check("Many residents are trapped under the rubble.", c))
    assert not any(r.startswith("g_") for r, _ in check("Teams should search for trapped survivors.", c))
    assert any(r == "g_utilities_status" for r, _ in check("Power is out across the district.", c))
    assert any(r == "g_water_depth" for r, _ in check("Floodwater depth reached 2 m in places.", c))
    c.hazard = "tsunami"
    assert not any(r == "g_effect" for r, _ in check("Buildings were washed away near the shore.", c))


if __name__ == "__main__":
    self_check()
    a1.check_sentence = check
    a1.RESULTS_DIR = HERE / "results"
    summary = a1.run_all()
    flags = list(__import__("csv").DictReader((a1.RESULTS_DIR / "all_ten_and_laptop_flags.csv").open(encoding="utf-8")))
    graph_only = [f for f in flags if all(r.startswith("g_") for r in f["rules"].split(";"))]
    with_g = [f for f in flags if any(r.startswith("g_") for r in f["rules"].split(";"))]
    import csv
    with (a1.RESULTS_DIR / "graph_only_flags.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(flags[0].keys()) if flags else ["sentence"])
        w.writeheader()
        w.writerows(graph_only)
    all_flag_details = [d for f in flags for d in f["details"].split("; ") if d]
    with_edge = [d for d in all_flag_details if "no graph edge yet" not in d]
    a1_summary = json.loads((A1_PATH.parent / "results" / "summary.json").read_text(encoding="utf-8"))
    hm = summary["hand_marked"]
    d4 = {
        "graph": {"nodes": len(GRAPH["nodes"]), "edges": len(GRAPH["edges"])},
        "hand_marked_18": {"in_scope_caught": hm["in_scope_caught"], "in_scope_total": hm["in_scope_occurrences"],
                           "false_alarms_per_report": hm["strict_false_alarms_per_report"],
                           "a1": {"in_scope_caught": a1_summary["hand_marked"]["in_scope_caught"],
                                  "false_alarms_per_report": a1_summary["hand_marked"]["strict_false_alarms_per_report"]}},
        "rule_a_passes": hm["in_scope_caught"] >= 78 and hm["strict_false_alarms_per_report"] <= 0.50,
        "ten_and_laptop": {"flags": len(flags), "with_a_graph_flag": len(with_g), "graph_only": len(graph_only),
                           "by_graph_rule": {r: sum(1 for f in flags if r in f["rules"].split(";"))
                                             for r in sorted({r for f in flags for r in f["rules"].split(";") if r.startswith("g_")})}},
        "explained_by_a_graph_edge": f"{len(with_edge)} of {len(all_flag_details)} flag details",
        "unknown_scene_hazards": sorted(UNKNOWN_HAZARDS),
    }
    (a1.RESULTS_DIR / "d4_summary.json").write_text(json.dumps(d4, indent=2), encoding="utf-8")
    print(json.dumps(d4, indent=2))
