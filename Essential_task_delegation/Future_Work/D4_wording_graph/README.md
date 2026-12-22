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

### v1 plan, rule and expectation (19 Dec, Abrar's order: "D4 next version"; written before any v1 code)

- **A survey of the 60 ten-scene reports first (19 Dec, before building), to aim the new checks where there is something to find:**
  - **Hazard-specific actions are rare:** 5 "evacuate" mentions (3 on tornadoes, 1 wildfire, 1 earthquake), 1 aftershock mention (on an earthquake, correct), 0 water rescue or boats, 0 fire suppression. Almost every recommended action fits any hazard: shelters (199 mentions), debris clearance (155), medical points (72), search and rescue teams (47). So the action check can find little, as v0 did.
  - **Citations are where the reports go beyond A1:** 278 citations, all to passages the index holds.
    - EMS-98 (126) is always cited on damage or grade sentences, and INSARAG (63) on search and rescue sentences; both fit.
    - Sphere Shelter and Settlement (89) is cited on rescue-team sentences (25), damage sentences (12), shelter sentences (12), reconstruction sentences (8) and others (32), by a rough keyword match. Some of these cite a passage that doesn't support the sentence, a problem A1 can't see.
- **What v1 adds:**
  1. **Citation fit (the main part):** passage nodes for the cited documents' sections, each with topic edges (EMS-98 grade definitions → damage grades; INSARAG sections → search and rescue levels and team types; Sphere sections → shelter, settlement, living space, site planning). A sentence's claim types come from the lexicons. A citation is flagged when no path joins the cited passage to any claim in its sentence, for example a Sphere living-space standard cited for the number of rescue teams. Each flag names the passage, its topics and the sentence's claims.
  2. **Actions against the hazard (small):** action nodes (evacuate to high ground, aftershock precautions, water rescue, fire suppression, gas and chemical checks) with "applies to" edges to hazards, each citing its passage. A recommended action outside its hazards is flagged.
  3. **Phase 2, graph-guided retrieval:** hazard → action → passage paths as a retriever, scored with `Offline_RAG_KR2/retrieval_test/`'s 30 questions, beside today's hybrid search (27 of 30).
- **Rule (the same as v0's, with one clarification fixed now, before any v1 flag exists):**
  - **(a)** on the 18 hand-marked reports: at least 78 of the 82 marked phrases caught, at most 0.50 false alarms per report. This counts the checks the hand marks covered (A1's claim types). The hand marks never judged citation fit or action-hazard fit, so v1's new flag types are judged by (c), not counted as false alarms in (a). Without the clarification, every new citation flag would count as a false alarm, whether right or wrong.
  - **(c)** at least 80% of v1's new flags are real problems, by human labels (wrong or unsupported), on at least 20 labelled flags; a seeded sample if there are more than 40.
  - **Phase 2 is reported, not gating:** questions found, graph retriever alone and with the hybrid.
- **Expectation (19 Dec, before any v1 code):**
  - (a) unchanged: 78 of 82, 0.50.
  - **Citation fit:** 10 to 40 new flags on the 60 reports, mostly Sphere shelter passages cited on rescue-team or damage sentences.
  - **Action check:** 0 to 3 new flags.
  - (c): 60 to 85% real. Topic matching is coarse, and a passage can support a sentence in a way the lexicon misses, so (c) is the risk, about even odds.
  - Phase 2: the graph retriever alone finds 18 to 25 of 30; together with the hybrid, 27 to 29.
- **Human labels needed for (c):** at least 20 new flags, labelled blind like Aryan's A1 packet (`Aryan_Task/A1_wording_spotcheck_10Dec/` is the template). Abrar decides who labels.

### v1 result so far (19 Dec, PC, standard library, seconds; [`wording_graph_v1.py`](wording_graph_v1.py), [`results_v1/`](results_v1/))
- **Graph v1:** [`graph/wording_graph_v1.json`](graph/wording_graph_v1.json), 85 nodes and 72 edges: v0's, plus 8 claim topics, the 31 cited passages (each with "supports" edges to the topics its own text covers, read one by one), and 4 hazard-specific actions with "applies to" edges.
- **(a) unchanged:** v1 adds checks and changes none of v0's, so (a) stays at 78 of 82 and 0.50 ([`results/d4_summary.json`](results/d4_summary.json)).
- **Citation fit, on the 60 ten-scene reports: 35 flagged citations** ([`results_v1/v1_new_flags.csv`](results_v1/v1_new_flags.csv)); expected 10 to 40.
  - **Fix after the first run, reported openly:** the first run flagged 9. 129 of the 278 citations had no recognisable claim, mostly because they sit on a line of their own ("[A], [B], [C]") after the sentence they back up, which the sentence splitter keeps apart.
    - Such a line is now judged against the sentence before it in the same paragraph. That is a sentence-splitting fix; the rule and the graph are unchanged.
    - Judged citations went from 149 to 188 of 278; the other 90 sit in sentences with no claim the lexicons know ("align with the guidelines [ID]") and are not judged.
  - **By passage:**
    - the search and rescue levels (INSARAG2B-5.7.1), 11;
    - the hazardous-materials section (INSARAG2B-7.2), 4;
    - the INSARAG ethics section, 3;
    - Sphere planning and debris, 4;
    - the EMS-98 grades, 4, cited on debris and shelter sentences;
    - Sphere household items, 3;
    - other passages, 6.
  - **Examples:**
    - "…ensuring compliance with Sphere Handbook 2018 [SPHERE-1-p4] standards for housing": that passage is about debris removal.
    - "…ensuring safety for patients and medical staff. [INSARAG2B-3.10-p1]": that passage is INSARAG's ethics section.
  - **Probably false:** "These teams should focus on clearing debris and stabilizing partially collapsed structures. [INSARAG2B-5.7.1-p1]". The search and rescue levels do cover work in collapsed buildings; the lexicon didn't see "these teams" as a search and rescue claim. The human labels will show how often that happens.
- **Actions against the hazard: 0 flags** (expected 0 to 3), as the survey predicted.
- **(c) waits for human labels:** the packet is [`label_packet/`](label_packet/) ([its instructions](label_packet/README.md), [`citations_to_label.csv`](label_packet/citations_to_label.csv)).
  - **Contents:** 45 items in random order (seed 0): 30 of the 35 flagged citations and 15 unflagged ones as controls. Each item shows the report file, the sentence, the cited passage's ID and its full text.
  - **Labels:** supports, does_not_support or unsure, without knowing which items are flagged. The key stays in `results_v1/label_packet_key.csv`, outside the labeller's folder, for scoring only.
  - **Scoring:** (c) passes if at least 80% of the labelled flagged items are marked does_not_support. The controls show how often an unflagged citation is also wrong (what the check misses).
- **(c) result (23 Dec): passes.** Ridita labelled all 45 items blind, with a note on each.
  - **Her file:** `label_packet/Citations_to_label_Riditaa.csv`, pushed 23 Dec 01:26 and saved by Excel in Windows-1252, which the scorer reads.
  - **Scored by:** [`score_labels_v1.py`](score_labels_v1.py) → [`results_v1/label_scores.json`](results_v1/label_scores.json).

  | | Items | Marked does_not_support | Marked supports | Unsure |
  |---|---|---|---|---|
  | Flagged by v1 | 30 | **28 (93.3%)** | 2 | 0 |
  | Not flagged (controls) | 15 | 1 (6.7%) | 14 | 0 |

  - **Against the rule and expectation:** 93.3% of the flags are real problems, against the 80% bar on at least 20 flags. That is above the expected 60 to 85%, where I had put the odds at about even.
  - **The two she judged supported:** both cite the search-and-rescue levels (INSARAG2B-5.7.1) on a sentence about sector assessments. Her note says the passage does cover how teams assess sectors, so the topic lexicon was too narrow there, as the README warned.
  - **Controls:** 1 of the 15 unflagged citations was also wrong, so the check misses little on this sample.
  - **What it means:** the citation-fit check finds real misplaced citations with few false alarms. With (a) unchanged, **D4 v1 passes its rule.** It can sit beside A1's wording check in the report flow; whether to wire it in is Abrar's call.
- **Phase 2, graph-guided retrieval: no gain** ([`graph_retrieval.py`](graph_retrieval.py), [`results_v1/graph_retrieval.json`](results_v1/graph_retrieval.json)).
  - **How:** all 405 passages are joined to topics (their document's main topic plus the topics their words show). A question goes to its topics, and keyword ranking (BM25) orders the passages joined to them. Scored like the retrieval test: an expected passage in the top 3.
  - **Found in the top 3, of 30:**
    - the graph, 23 (expected 18 to 25);
    - the same keyword ranking on all passages, 24;
    - today's hybrid search (saved, 27 Oct), 27;
    - graph and hybrid fused, 26 (expected 27 to 29).
  - **What it means:** routing a question through topics drops passages that use other words for the same thing (for example rescue-team questions answered in the medical section). The graph's value is in checking citations, not in finding passages; the hybrid search stays.
