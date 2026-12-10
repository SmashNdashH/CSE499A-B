# D4. A guideline knowledge graph that checks the reports' wording

Part of the D-track (11 Dec 2026, the supervisor's knowledge-graph question). CPU only. It builds on A1's wording checker. Plan: [`../../Future_Work_Implementation_Plan.md`](../../Future_Work_Implementation_Plan.md), section D.

## What
A small graph of what our reports are allowed to say, and a checker that tests every report sentence against it.

**Node types:**
- **Hazard:** earthquake, flood, tsunami, hurricane or storm, tornado, wildfire, volcano, explosion, conflict; taken from DisasterM3's event names.
- **Observable effect:** water or inundation, fire or burn scars, collapse or rubble, roof damage, ash or lava, debris lines.
- **Claim type:** A1's eleven rule types (hazard, no damage, as done, distance as safety, advice, contact, facility, unit, before-photo, count with place, land cover).
- **Evidence source:**
  - what the system has: building grades, counts, positions, hot spots, guideline passages;
  - what it doesn't: roads, people, utilities, water levels, casualties.
- **Damage grade:** EMS-98 grades 1 to 5, and our intact, damaged and destroyed.
- **Action:** INSARAG search and rescue levels; Sphere shelter and settlement standards.
- **Guideline passage:** the 405 passages of our index, by ID.

**Edges:**
- hazard causes effect;
- claim requires evidence;
- action applies to hazard;
- grade maps to class;
- passage supports action.

**The checker:**
- finds claims in a sentence with lexicons built from the nodes' names and synonyms (no model);
- looks up the scene's hazard from its facts file;
- flags a sentence when no path in the graph allows it;
- every flag carries the path that failed, for example: "inundation requires hazard in {flood, tsunami, hurricane}; scene hazard = earthquake".

**Phase 2: graph-guided retrieval.** Passages are found through hazard -> action -> passage, compared with today's embedding + BM25 search on its 30 test queries (27 of 30 found today).

## Why
- The paper's main open problem: code checks every number (0 wrong among 1,027), but not the wording. The 7B called the Turkey earthquake a flood, and that pair's reports say "roads appear inundated".
- A1's rules catch it, but the rules are patterns in code. The graph makes them data, which is:
  - **conditional on the hazard:** the same sentence is fine on a flood and wrong on an earthquake;
  - **aware of evidence:** "roads are clear" needs a road layer we don't have;
  - **explainable:** each flag names its reason;
  - **extendable:** a new hazard is a node, not new code.
- The supervisor asked whether a knowledge graph fits the project. This is where it does real work.

## What it improves
- **Goal O3:** reports whose wording is checked, not only their numbers.
- **The CVPR version:** a "graph-constrained verification of generated reports" contribution.

## How
1. **The graph:** `graph/wording_graph.json` (nodes with types, names and synonyms; edges with types). Write it by hand from:
   - A1's rules (`../A1_report_wording/wording_check.py`);
   - DisasterM3's event list;
   - EMS-98's grade definitions and the INSARAG and Sphere passages in `Offline_RAG_KR2/guideline_chunks.jsonl`, each node citing its passage ID.
2. **The checker:** `wording_graph_check.py`. It reads a report, splits sentences (as A1), finds claims, tests paths and writes one row per flag with its path. Standard library only.
3. **Score:**
   - **(a) Against A1's numbers on the 18 hand-marked reports** (`../A1_report_wording/results/hand_marked_items.csv`): catch rate on the 82 marked phrases (A1: 78, 95.1%) and false alarms per report (A1: 0.50).
   - **(b) New flags on the 60 ten-scene reports** (`Offline_RAG_KR2/results/t2_step8_ten/t2_step8_ten_internet_off/run_*/reports/`): how many sentences A1 misses that the graph flags, and the reverse.
   - **(c) Precision of (b) by human labels:** Aryan's 20 labels first (`Aryan_Task/A1_wording_spotcheck_10Dec/`), then a second human sample of new flags.
4. **Phase 2 retrieval:** a copy of `Offline_RAG_KR2/retrieval_test/`'s scorer with a graph-path retriever beside the hybrid one.
5. **Later, in the flow:** a flagged section is written again, like a wrong number, in a copy of `disasteller_offline/fixed_flow_c4.py`.

## The rule, fixed before scoring
- **(a)** catches at least 78 of the 82 marked phrases (A1's level) with at most 0.50 false alarms per report;
- **(c)** at least 80% of the graph's new flags are real problems (human labels: wrong or unsupported), on at least 20 labelled flags.

**Why these:** (a) keeps A1's bar, so the graph is never a step back; (c) tests the new part on human judgement, not the agent's.

**Alternatives, and why not:**
- an entailment model (natural language inference) on each sentence: a new dependency and a black box. Kept as a later comparison.
- an LLM judge: not independent of the writer, and it needs a GPU.

**Options from papers:** FactKG-style claim verification over a graph (Kim et al., ACL 2023).

## Expectation
- (a) equal to A1, since the same lexicons are underneath.
- (b) 5 to 20 new flags, mostly hazard-effect clashes and evidence gaps (roads, people).
- (c) passes if Aryan's labels confirm A1's flags.

## Compute and cost
CPU only. 1 to 2 days for the graph and checker, half a day for scoring.

## Risks and fallback
- **The graph is just A1 in another form:** then say so. The gain is explanation and extension, measured as the share of flags with a stated path (target: all).
- **Too few human labels:** ask for a second 20-flag sample (Aryan's packet is the template).

## Feeds
- The CVPR version (reports section).
- The site's Reports page (flags with their reasons).
- The poster, if it passes before Thursday 17 Dec.

## Related work
- **GraphRAG**, From Local to Global (Edge et al., 2024): graph-guided retrieval.
- **FactKG** (Kim et al., ACL 2023): fact verification over a knowledge graph.
- **EMS-98** (Grünthal, 1998): the damage grades.
- **Survey of hallucination in natural language generation** (Ji et al., ACM Computing Surveys, 2023).

## Later: D9, the combination
- OpenStreetMap features from D6's extracts (roads, hospitals, shelters) become nodes linked to the buildings of photos with coordinates (A4).
- The reports may then state relations the code has checked, such as "the hospital 300 m north of the destroyed cluster".
- Needs D4, D6 and A4's metres; xBD photos only.

## Status

**v0 run, 11 Dec 2026 (PC, standard library, about 1 minute):**
- **Files:** [`graph/wording_graph.json`](graph/wording_graph.json) (42 nodes, 27 edges) and [`wording_graph_check.py`](wording_graph_check.py).
  - It runs A1's own scoring pipeline (A1's file is imported, not copied or changed) with each sentence checked by "A1's 14 rules + the graph".
  - Every flag's detail carries its graph path.
  - Results: [`results/`](results/) (A1's file names, plus `d4_summary.json` and `graph_only_flags.csv`).
- **(a) Passes:** 78 of 82 in-scope marked phrases caught, 0.50 false alarms per report on the 18 hand-marked reports. Identical to A1, so the graph's checks added no false alarm.
- **(b) Missed the expectation:** 0 new flags on the 60 ten-scene and 12 laptop reports, against the expected 5 to 20.
  - **Checked by hand:** the reports never assert facts about people, utilities or water depth. Injuries and casualties appear only as planning ("manage potential injuries", "treat injured individuals"), which the checks correctly leave alone.
  - The other new claim types (volcanic ash or lava, surge or waves, wind damage outside their hazards) don't occur either.
- **Explanation:** 271 of 302 flag details now name a graph edge and its source. The other 31 come from A1 rules the graph has no edge for yet (as done, contact, role, facility, advice, place, before-photo, unit).
- **(c) Not scored yet:** it needs new graph flags to label.

**What v0 means:** on these reports, the graph equals A1 plus explanations. The writer's prompts already keep it from asserting unseen facts. The graph's value must come from what A1 can't express.

**Next (v1), the checks A1 can't do:**
- **Actions against the hazard:** action nodes from INSARAG and Sphere passages, with "applies to" edges to hazards. A recommended action whose hazard doesn't match the scene's is flagged, for example "evacuate to higher ground" after an earthquake. A1's "advice" rule catches only a fixed list of phrases.
- **Citation fit:** a cited passage must sit on a path from the scene's hazard to the claim it supports. Today 35 of 280 sections keep a citation problem (paper, Reports).
- **Phase 2:** graph-guided retrieval on the 30 retrieval queries.

The rule for v1 is the same: (a) at A1's level, then (c) at least 80% real on at least 20 human-labelled new flags.
