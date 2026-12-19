# A1. Checking the reports' wording, not only their numbers

Future-work item A1 of [Future_Work_Implementation_Plan.md](../../Future_Work_Implementation_Plan.md) (section "A1"). CPU only, on this PC. No model, no GPU, no download.

## What

A checker, [wording_check.py](wording_check.py), that reads every sentence of a report and flags the ones the inputs don't support. It uses fixed word rules only (regular expressions), no language model. It flags, for example, the wrong kind of disaster (a flood on an earthquake photo), "no dangerous zones" when the damage table has destroyed buildings, help written as if it had already happened, invented contact details, and roles or places that no input gives.

The reports are the six DisasTeller-style reports our fine-tuned Qwen2.5-VL-7B writes for each scene (expert team, social-media alerts, emergency team, staff allocation, public community, reconstruction plan). Until now only their numbers were checked (the number check: 0 wrong among 1,027 numbers in 60 reports).

## Why

The paper's third next step. The number check passes, but the words are unchecked. Our 7B called the Turkey earthquake's after-photo a flood, and that pair's reports say "Roads appear inundated" although the photo shows no water. Goal O3 (one offline system, with reports a coordinator can trust) needs the wording checked too.

## What it improves

- A report section with an unsupported sentence can be found by code, not only by a person reading every line.
- The site's hand marks (checked 7 Dec for 18 reports) can be extended to all 60 reports of the ten-scene run without reading 31,000 words by hand.
- Later (step 5 of the plan, not done here) a flagged section could be written again, as a wrong number already is.

## How

### Inputs (all on this PC)

| Input | Where |
|---|---|
| The 18 hand-marked reports | 12 of run 4 (20 Nov, Turkey earthquake 327 and Santa Rosa wildfire 155): `T3_Website_v2/public/reports/c4/`. 6 of the proof run (11 Nov, street photos of the Noto earthquake): `T3_Website_v2/public/reports/offline/` |
| The hand-marked phrases | `T3_Website_v2/src/core/reportNotes.ts`: `OUR_ERRORS` (32 phrases, run 4) and `KNOWN_ERRORS` (14 phrases, proof run) |
| The 60 reports of the ten-scene run (7 Dec) | `Offline_RAG_KR2/results/t2_step8_ten/t2_step8_ten_internet_off/run_*/reports/offline/` |
| The 12 laptop reports (llama.cpp rerun of run 4's two pairs) | `Offline_RAG_KR2/results/t2_laptop/t2_laptop_internet_off/run_*/reports/offline/` |
| What each report was written from | per run: the damage facts and the map reading (both printed in `run_log.txt`, written by code), our 7B's photo descriptions and the guideline searches (`llm_calls.jsonl`), the guideline passages (`Offline_RAG_KR2/guideline_chunks.jsonl`, looked up by the logged IDs) |

The run's damage facts give the event and its kind of disaster ("turkey earthquake (earthquake)"), the counts of intact, damaged and destroyed buildings (or "damage patches" on xBD photos, where one patch can hold several touching buildings), the hot spots and the safe areas. The proof run has no damage facts; its kind of disaster is "earthquake" (the Expert team's task says "post-earthquake images") and its damage comes from the grades the run found (G4 and G5 present).

### The rules

A report is split into sentences (headings skipped). Each rule looks at one sentence. A sentence with at least one rule firing is one flag.

| Rule | Flags a sentence that | Applies to |
|---|---|---|
| `hazard` | names a kind of disaster the scene's facts don't have (flood words on an earthquake, fire words on a tornado). Allowed: earthquake: earthquake words; flood: flood and storm words; wildfire: fire words; tornado: storm and wind words; tsunami: tsunami, flood and earthquake words; explosion: explosion and fire words | all |
| `no_damage` | denies damage or danger ("no high-risk zones", "no dangerous zones", "no additional medical points are required", "no visible damage" in the after-photo) when the facts have damaged or destroyed buildings, a hot spot, or a grade of G3 or more | all |
| `before_photo` | describes the before-photo with damage, debris, burning or flooding, with no "no", "not" or "without" in the sentence | all |
| `land_cover` | states the condition of roads, vegetation or open ground ("Roads appear inundated", "no visible vegetation"). The damage map grades buildings only, so only our 7B's photo description can say this | runs with damage facts |
| `as_done` | writes the response as already done or under way ("shelters were established", "are underway", "are in place", "our teams are actively working"). The system only suggests | all |
| `distance_safety` | turns a distance from mapped damage into safety ("412 pixels from the nearest estimated damage, ensuring safety for ...") or calls a place completely safe | all |
| `count_place` | puts a whole-photo count or grade in one part of the photo ("32 buildings ... in the north-west of the photo"). The facts give no count per area | runs with damage facts |
| `unit` | calls a count of damage patches "buildings" or "structures" ("the 3 damaged structures") | xBD photos (patches) |
| `contact` | gives a hotline, website, phone number, e-mail or web address that no input gives | all |
| `role` | gives a place a role (command centre, headquarters, staging area, ...) that no input gives | all |
| `facility` | says what buildings are used for and whether they stand ("no intact hospitals ... are present", "medical facilities remain unaffected"). No input says what a building is used for | all |
| `advice` | gives public safety advice that no input gives ("stay indoors", "shelter in place") | all |
| `unseeable` | says cracks, broken windows or similar small details are seen. A satellite photo at this size can't show them | runs with damage facts |
| `place` | names a street, hall, bridge, district or similar that appears in no input | all |

"No input gives" means: not in the run's damage facts, map reading, photo descriptions or guideline passages. The model's own earlier reports don't count as an input (otherwise a role made up in one report would make the next report's copy look supported). The rules were written from the kinds of error the hand marks name; the phrases themselves are not in the code.

### The hand-marked set and the scoring

- **Labelled items:** every place a hand-marked phrase occurs in its reports, found as the site finds it (left to right, no overlaps, case-sensitive).
- **In scope:** wording. Out of scope, but kept as marked text: the three staff, team and vehicle numbers of the proof run ("10 medical professionals", "3 Light, 2 Medium, and 1 Heavy", "10 vehicles") and its one guideline ID ("[EMS98-rc-grade-5]"). The number check and the ID guard of the current flow already handle these kinds. The catch rate with them counted is reported too.
- **Caught:** a labelled item is caught if a flagged sentence overlaps it.
- **False alarm (strict):** a flagged sentence that overlaps no hand-marked phrase. The site itself says "Other errors may be unmarked", so a strict false alarm can be a real error the hand marks missed.
- **False alarm (reviewed):** I read each strict false alarm against the scene's facts (and the photo where the claim is about what it shows) and sort it: (a) wrong, (b) unsupported (rests only on our 7B's photo description or on no input, may still be true), (c) a misfire (the sentence is fine). Reviewed false alarms are (c) only. Every one is listed with its reason, so Abrar can overrule any of them.

### Then

- Run the checker on the 60 reports of the ten-scene run and the 12 laptop reports. Count the flags by rule and by scene.
- On the 8 scenes that were never hand-marked (48 reports: all but Turkey and Santa Rosa), read the flags by hand: all of them if there are at most 60, otherwise a random sample of 60 (Python `random.Random(0)`). Count how many are real (a or b above) and how many are misfires.
- Step 4 of the plan (a small entailment model as a second pass) is a new dependency and a model download, so it is not done here. It is decided after this result.

## Expectation before the run (written 9 Dec, before the checker existed or ran)

**Pass rule (from the plan, made exact):** on the 18 hand-marked reports, the checker catches **at least 80%** of the in-scope labelled items, **and** has **at most 1.0 false alarm per report** on average (total false alarms / 18), by the **strict** count. If only the reviewed count meets the rule, the result is "passes on review only", and Abrar decides.

**Expected:**

| Expected before the run | Why |
|---|---|
| Catch rate 85 to 100% on the in-scope items | The rules were written from the same error kinds the hand marks name, so this is an in-sample score and optimistic |
| Misses: the two proof-run errors about which street holds what ("the collapsed bridge on South Central Asaichi Street", "In South Central Asaichi Street, deploy") | These place real names in the wrong relation. Word rules can't see that |
| Strict false alarms 0.3 to 1.0 per report | Likely sources: Santa Rosa's "Roads remain intact" sentences (`land_cover`, unmarked by hand) and proof-run sentences such as "Emergency services are working to clear debris" (`as_done`, unmarked) |
| Reviewed false alarms at most 0.3 per report | Most unmarked flags should be real errors of a kind the hand marks already name |
| **Pass rule met (strict)** | From the two lines above |
| Turkey 327 in the ten-scene run: at least one flagged sentence with an inundation word | Its expert and alerts reports are word for word those of run 4, which say "Roads appear inundated" |
| The 8 unmarked scenes: flags in most of the 48 reports, mostly `count_place`, `as_done`, `land_cover` and `distance_safety`; at least 70% of the hand-read flags real (a or b) | The same flow and the same model write all ten scenes, so the same habits should show |
| At least one wrong-hazard flag outside Turkey | Possible but not certain: it depends on how our 7B described each photo |
| The laptop's Turkey reports: inundation flags too, if its photo description also said flood | Not known before the run |

## Actual result against the expectation

**Run on 9 Dec 2026.** Both the untouched first implementation (`v1`, archived in `results/v1_summary.json`) and a dated bugfix (`v2`, aligning two regexes to the frozen rules above) are reported honestly below.

### 1. Scores on the 18 hand-marked reports (`results/hand_marked_items.csv`, `results/hand_review_strict_fa.csv`)

| Version | In-scope caught | All-items caught (incl. 9 out-of-scope) | Strict false alarms (total / per report) | Reviewed misfires `(c)` (total / per report) | Verdict against pass rule (`>=80%` catch and `<=1.0` strict FA/report) |
|---|---:|---:|---:|---:|---|
| **v1 (first untouched run)** | **78 / 82 (95.12%)** | 78 / 91 (85.71%) | 34 / 18 (**1.89**) | 26 / 18 (1.44) | **Fails strict rule** (23 misfires from matching generic `"ensure safety"` without distance/location; 2 misfires from `"For Hama Street"` / `"For South Central Asaichi Street"` not stripping leading `"For "`) |
| **v2 (9 Dec bugfix to match frozen rule wording)** | **78 / 82 (95.12%)** | 78 / 91 (85.71%) | **9 / 18 (0.50)** | **1 / 18 (0.06)** | **Passes strict rule** (`95.12% >= 80%`, `0.50 <= 1.0`) |

*Dated rule-implementation note (9 Dec 2026):* In `v1`, `distance_safety` matched generic phrases like `"avoid these areas to ensure safety"` with no mention of distance, pixels, or safe areas, and `place` failed to strip leading prepositions (`For`, `Across`, `Along`, etc.) before checking `allowed_inputs`. `v2` fixed only those two regex mismatches against the frozen definitions in lines 46 and 54; no rule definitions or hand-marked phrases were changed or added.

- **The 4 missed in-scope items (same in v1 and v2):**
  1. Proof run: `"the collapsed bridge on South Central Asaichi Street"` (expected miss: real names in the wrong relation).
  2. Proof run: `"In South Central Asaichi Street, deploy"` (expected miss: real names in the wrong relation).
  3. Run 4 Turkey `Reconstruction_plan.txt`: 2 later occurrences of `"in the north-west of the photo"` / `"in the west and north-east of the photo"` in sentences without an explicit building count next to the direction.
> **Who did this review (corrected 10 Dec):** the two "hand reviews" below were labelled by the AI agent that built the checker, not by a person, so they aren't an independent check. A human spot-check of 20 of the 60 sampled flags, blind to these labels, went to Aryan (`Aryan_Task/A1_wording_spotcheck_10Dec/`); the checker counts as confirmed only if at least 18 of the 20 come back (a) or (b). **Done: 19 of 20, confirmed (section 4 below).**

- **Hand review of all 9 v2 strict false alarms (`results/hand_review_strict_fa.csv`):**
  - `(a) wrong`: **2** (unmarked proof-run repeat `"streets are inundated with water and debris"`, and unmarked proof-run `as_done` `"Emergency services are working to clear debris..."`).
  - `(b) unsupported`: **6** (Santa Rosa `"Roads were intact"` + 3x `"Road networks remain intact"`, Santa Rosa unmarked `facility` error `"Since no medical facilities are operational..."`, and Turkey pre-photo `"no visible damage to buildings, roads, or open-space ground"`).
  - `(c) misfire`: **1** (`0.06` per report): proof run `"The bridge structure is visibly fractured and partially submerged in water"` (Picture3.png shows a bridge collapsed into a river, not a flood).

### 2. Results on the 60 ten-scene reports and 12 laptop reports (`results/scene_summary.csv`, `results/all_ten_and_laptop_flags.csv`)

- **Ten-scene run (60 reports across 10 scenes):** **144 flagged sentences across 42 of 60 reports** (`land_cover` 83, `count_place` 19, `as_done` 13, `hazard` 13, `distance_safety` 8, `before_photo` 5, `advice` 4, `contact` 3, `facility` 3, `unit` 2, `no_damage` 1).
- **Turkey 327 in ten-scene run:** **8 inundation/flood flags** caught (including `"Roads appear inundated"`), meeting the expectation.
- **Wrong-hazard flags outside Turkey (5 flags across 3 scenes):**
  - **Palu tsunami** (`palu_tsunami_00000180_post_disaster`): 2 flags (`"The disaster in this image is a hurricane"`, `"The hurricane has caused widespread destruction..."`) -> genuine wrong-hazard hallucination.
  - **Moore tornado** (`moore_tornado_00000045_post_disaster`): 2 flags (pre-disaster photo described as `"affected by inundation"`, and `"Roads appear partially submerged, and water accumulation is evident"`) -> genuine wrong-hazard + before-photo hallucination.
  - **Tuscaloosa tornado** (`tuscaloosa_tornado_00000037_post_disaster`): 1 negated-hazard misfire (`"no observable changes in spectral reflectance indicative of fire or flooding"`, though the same sentence is an unsupported `land_cover` vegetation claim).
- **Hand review of the 8 unmarked scenes (48 reports; 88 flags across 32 reports; seed-0 sample of 60 in `results/hand_review_unmarked_8_scenes.csv`):**
  - `(a) wrong`: **21 / 60 (35.0%)** (wrong hazards on Palu and Moore, damaged before-photos on Moore and Tuscaloosa, distance-as-safety on Beirut/Joplin/Moore/Noto, unsafe `"stay indoors"` advice on Joplin/Noto/Tuscaloosa, and `as_done` claims on Joplin/Libya/Moore/Noto/Palu/Tuscaloosa).
  - `(b) unsupported`: **39 / 60 (65.0%)** (road/vegetation/open-ground claims resting solely on 7B photo descriptions, including a self-contradiction inside Joplin's Expert report; 1 of these 39 had a negated-word `hazard` sub-misfire on Tuscaloosa).
  - `(c) sentence-level misfire`: **0 / 60 (0.0%)** (or **1 / 60 = 1.7%** counting the negated `hazard` sub-hit on row 56). Real-error/unsupported share is **98.3% to 100%**, well above the `>=70%` expectation.
- **Laptop rerun (12 reports for Turkey 327 and Santa Rosa 155):** **32 flagged sentences across 9 of 12 reports** (`count_place` 20, `land_cover` 11, `as_done` 1). **0 inundation flags on Turkey 327**: inspecting `t2_laptop`'s `llm_calls.jsonl` shows the 4-bit laptop 7B described Turkey's after-photo as an earthquake rather than a flood (though it did misdescribe the before-photo as damaged without naming it a pre-disaster photo in the sentence).

### 3. Check against every pre-registered expectation
- Catch rate 85-100% in-scope: **Met** (`95.12%`).
- Misses include the two proof-run street-relation errors: **Met** (both missed, plus 2 count-less quadrant lines in Turkey Reconstruction).
- Strict false alarms 0.3-1.0 per report: **Not met in v1 (`1.89`), Met in v2 (`0.50`)** after fixing two regex bugs against the frozen rules.
- Reviewed false alarms `<= 0.3` per report: **Met in v2 (`0.06`)**.
- Turkey 327 inundation flagged in ten-scene run: **Met** (8 flags).
- Unmarked 8 scenes: flags in most of 48 reports (`32 / 48 = 66.7%`) and `>=70%` real (`98.3%-100%`): **Met**.
- Wrong-hazard flags outside Turkey: **Met** (found genuine hurricane-on-tsunami in Palu and flood-on-tornado in Moore).

### 4. A person's spot-check: confirmed (Aryan's labels, pushed 13 Dec; scored 15 Dec)

- **What:** Aryan labelled 20 of the 60 sampled flags by hand, blind to the agent's labels ([his packet](../../Aryan_Task/A1_wording_spotcheck_10Dec/README.md), [his labels](../../Aryan_Task/A1_wording_spotcheck_10Dec/A1_spotcheck_20_flags_aryan.csv)).
- **Bar, fixed 10 Dec before he started:** at least 18 of 20 labelled (a) wrong or (b) unsupported.
- **Result: 19 of 20 real problems** (8 wrong, 11 unsupported, 1 misfire). **The checker's flags are confirmed by a person.**
- **Agreement with the agent's labels on the same 20:** the same letter on 16 of 20; real against misfire on 19 of 20.

  | Aryan \ agent | (a) wrong | (b) unsupported |
  |---|---:|---:|
  | (a) wrong | 5 | 3 |
  | (b) unsupported | 0 | 11 |
  | (c) misfire | 0 | 1 |

  - The one misfire: row 5, Moore tornado, `land_cover`: "The tornado's path is evident from the disrupted patterns of buildings and open-space ground." Aryan: the photo does show the swath, so the rule is too broad here. The agent had it as (b).
  - The 3 split cases are all `land_cover` claims about roads or open ground (Beirut row 6, Libya row 11, Joplin row 17), (a) for Aryan and (b) for the agent. Aryan judged them false for the scene; the agent only unsupported. Either way they count as real problems.
- **Why this check:** the agent that built the checker also labelled its flags, so its 98.3% "real" share was not independent. A blind person on a random 20 is the cheapest independent check. 18 of 20 was set so that two or more misfires (10% or more) would send the checker back for fixing.
- **What it doesn't show:** 20 flags is a small sample (19 of 20 gives an exact 95% range of 75.1% to 99.9% for the true share of real problems), and a spot-check of flags says nothing about what the checker misses. Misses were measured only on the 18 hand-marked reports (78 of 82 caught).
- **Script:** the comparison is a merge of `results/unmarked_8_scenes_sample60.csv` (row number = `idx`, counted from 1) and `results/hand_review_unmarked_8_scenes.csv` with Aryan's CSV, on the sentence and the scene.

Facts confirmed while reading the inputs:
- The 12 site reports of run 4 are the run's own output word for word (only line endings differ). The 6 proof-run reports match `results/t2_proof/t2_run_internet_off/run/reports/offline/`.
- In the ten-scene run (7 Dec), 7 of those 12 reports came out word for word the same (Turkey's expert and alerts reports and all six Santa Rosa reports).
- `fixed_flow.py`'s existing `contact_details` check misses `"hotline"` and `"website"` without digits; the `contact` rule catches all 3 occurrences in run 4 and 3 in the ten-scene run.

## Files

- `README.md`: this file (pre-registered rules, pass bar, expectations, and v1/v2 results).
- `wording_check.py`: standalone Python stdlib checker implementing the 14 rules and scoring protocol.
- `results/v1_summary.json`: archived untouched first-run metrics before the 9 Dec regex bugfix.
- `results/summary.json`: final v2 aggregate metrics across all 18 hand-marked, 60 ten-scene, and 12 laptop reports.
- `results/hand_marked_items.csv`: all 91 labelled phrase occurrences (82 in-scope) with caught/missed status and firing rules.
- `results/hand_marked_strict_false_alarms.csv` and `results/hand_review_strict_fa.csv`: all 9 v2 strict false alarms with `(a)/(b)/(c)` review labels and reasons.
- `results/scene_summary.csv` and `results/all_ten_and_laptop_flags.csv`: per-scene counts and every flagged sentence across all 72 ten-scene and laptop reports.
- `results/unmarked_8_scenes_sample60.csv` and `results/hand_review_unmarked_8_scenes.csv`: seed-0 sample of 60 flags from the 8 unmarked scenes with full `(a)/(b)/(c)` review.

## Alternatives considered and why not

- **NLI / entailment model as a second pass (plan step 4):** adds a new dependency and model download; deferred because pure fixed word rules already achieve 95.1% in-scope catch rate and 0.06 reviewed misfires per report (and catch wrong hazards across multiple unseen scenes).
- **LLM-as-a-judge wording check:** violates the CPU-only, deterministic verification design and risks the same hallucination bias as the writer model.

## Report rewriting: the checker inside the report flow (Abrar's order, 19 Dec: "report rewriting after D3")

- **What:** a copy of the report flow, `fixed_flow_c4_wording.py` (the original `fixed_flow_c4.py` stays as it ran). It treats a flagged sentence like a wrong number:
  1. **Ask again:** while a section is written, the wording rules run on its sentences. Any flag joins the flow's list of problems, so the 7B is asked once more to rewrite the section with a note naming the sentence and what it may not say. This is the same "ask again" step that wrong numbers and unshown citations already get.
  2. **Last guard:** a sentence still flagged after the second answer is removed, and the run log says which, as the number guard does for numbers.
- **The context for the rules** is built live from what the section was given (the damage facts, the map reading, the photo descriptions and the guideline passages shown), plus the scene's hazard, whether there is damage, and whether the rows are outlines or patches. The offline checker reads the same things back from a finished run's log.
- **Why:** the number check keeps every number right, but 144 sentences in 42 of the 60 reports were wrong or unsupported (19 of 20 confirmed by a person). The paper names "rewriting flagged wording as wrong numbers are rewritten now" as a next step.
- **Run:** the same 10 held-out test pairs and the same flow, model and settings as the 7 Dec ten-scene run, on acc3 (which owns the report chain's model, packages and data). Then the offline checker, unchanged, scores the new 60 reports exactly as it scored the old ones.
- **Rule (fixed 19 Dec, before any code ran):**
  1. **Flags:** the offline checker finds **at most 15 flagged sentences in the 60 new reports** (against 144), at least a 90% drop.
  2. **Numbers stay right:** the number check finds 0 wrong numbers, as before.
  3. **The reports keep their substance:** the new reports total **at least 85% of the old reports' words**, so the guard can't pass by deleting most of the text.
  - **Reported, not gating:** how many flagged sections the 7B fixed on the second answer and how many sentences the guard removed, by rule; minutes; a sample of 20 rewritten sentences for a person to read, as Aryan did for the flags.
- **Why these rules:** the guard alone would push flags towards 0, so rule 3 stops that from being a win by deletion. Rule 1 allows a few flags because the offline checker sees all of a run's inputs and the in-flow check only what each section saw, so they can differ at the edges.
- **Expectation (19 Dec, before any code ran):**
  - The second answer fixes **50 to 75%** of flagged sections; the guard removes the rest, **30 to 70 sentences**.
  - Final flags **0 to 8**, so rule 1 passes.
  - Words kept **90 to 97%**, so rule 3 passes.
  - Numbers wrong: 0.
  - The run takes **1.5 to 2.5 GPU h**, a little longer than the 7 Dec run because of the extra second answers.
  - The risk is `land_cover` (83 of the 144): our 7B's photo descriptions keep talking about roads, so the second answer may repeat them, and those sentences would then fall to the guard.
- **Checked on the PC before the run** ([`test_rewrite_flow.py`](test_rewrite_flow.py), all passing):
  - earlier reports don't count as support;
  - a flagged sentence becomes a problem note;
  - the guard removes exactly the flagged sentences;
  - the checker still finds the 7 Dec reports' 144 flags;
  - worst case, the guard alone on the 7 Dec reports would keep 91.0% of the words.
- **Result (19 Dec, 06:05 to about 07:35 on acc3; [score](rewrite_run/score/summary.json), [new reports](rewrite_run/full_out/a1_rewrite_ten/)): passes all three rules.** All 10 scenes finished (exit 0, no errors, no outside network calls, about 8 minutes a scene).

  | | 7 Dec reports | New reports | Rule |
  |---|---|---|---|
  | Flagged sentences (A1 checker, unchanged) | 144, in 42 of 60 reports | **0** | at most 15 |
  | Wrong numbers (T2 step 7's check, rule 2) | 0 of 1,027 | **0 of 1,038** | 0 |
  | Words | 31,452 | **30,367 (96.6%)** | at least 85% |

  - **The scorer reproduces 7 Dec exactly:** 144 flags, 1,027 numbers all correct. [`score_rewrite.py`](score_rewrite.py) scores both runs with the same code.
  - **Inside the flow:**
    - the first drafts had **55 flagged sentences in 35 sections** (land cover 27, as done 10, before-photo 5, count with place 4, hazard 3, distance as safety 3, unit 2, advice 1);
    - all 35 sections were asked again and the second answer kept;
    - the second answer cleared **24 of the 35 (69%)**;
    - the guard removed **12 sentences** from the other 11 (as done 3, land cover 3, count with place 3, before-photo 2, distance as safety 1).
  - **Why 55 first-draft flags, not 144:** later reports are given the earlier ones, and on 7 Dec a made-up phrase was copied from report to report ("Roads appear inundated" ran through Turkey's reports). Fixing a section as it is written stops the copying. So **55 → 0 within the run** is the like-for-like figure; 144 → 0 compares with the old run.
  - **Against the expectation:** the second answer cleared 69% (expected 50 to 75%); final flags 0 (expected 0 to 8); words 96.6% (expected 90 to 97%); 0 wrong numbers; about 1.5 GPU h. The guard removed 12 sentences, fewer than the expected 30 to 70, because the first drafts had fewer flags than the 7 Dec reports.
  - **What the checks can't see:** the first item of the reading sample says "67% of the area was completely destroyed", where the facts say 67% of the buildings. The number is right and no wording rule covers "of the area", so both checks pass it.
- **A person's reading (reported, not gating):** [`rewrite_run/read_packet/`](rewrite_run/read_packet/README.md), 20 of the 35 rewritten sections (seed 0): the flagged sentence(s) and the final section. Labels: fixed, still wrong, or lost or changed meaning; about an hour, no AI. Waiting for Abrar to choose a reader.
- **What it means:** inside the flow, the wording check works like the number check: every flagged sentence is rewritten or removed, with no number made wrong and little text lost. What remains is the kind of error no rule names, which is what the reading sample measures.

## What could still be done

1. Add a negation guard to `hazard` so phrases like `"no observable changes ... indicative of fire or flooding"` do not trigger `hazard` (1 rule-level misfire seen on Tuscaloosa).
2. Later, on Abrar's go for GPU runs (plan step 5 / item B8): integrate `wording_check.py` into a copy of `disasteller_offline/fixed_flow_c4.py` so any flagged section is rewritten automatically, just as wrong numbers are today.
