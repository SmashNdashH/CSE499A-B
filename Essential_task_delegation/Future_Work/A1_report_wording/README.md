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

**Not run yet (stopped 9 Dec on the usage limit).** The pass rule and the expectation above are written and fixed. The checker itself is not written, so there is no catch rate, no false-alarm count and no flag on Turkey 327 yet. Nothing above has been met or missed.

Facts found while reading the inputs (these hold whatever the checker finds):
- The 12 site reports of run 4 are the run's own output word for word (only the line endings differ: CRLF on the site). The 6 proof-run reports on the site equal `results/t2_proof/t2_run_internet_off/run/reports/offline/` the same way.
- In the ten-scene run (7 Dec), 7 of these 12 reports came out word for word the same again: Turkey's expert and alerts reports and all six Santa Rosa reports. So Turkey 327's expert report there still says "Roads appear inundated". The other 4 Turkey reports differ in wording.
- Each report section's full question is not logged. What each run gave the model can still be rebuilt from its files: the damage facts and the map reading are printed in `run_log.txt`; the photo descriptions and the guideline IDs of each search are in `llm_calls.jsonl`; the passage texts are in `Offline_RAG_KR2/guideline_chunks.jsonl`.
- The proof run's own map reading (written by our 7B) says "no dangerous zones have been identified". So "no dangerous zones" in its reports does come from an input, but that input is wrong (the grades include G4 and G5). This is why `no_damage` tests the grades and counts, not the inputs' wording.
- `fixed_flow.py` already has a contact-detail check (`contact_details`: phone numbers, e-mail and web addresses). It misses "contact our emergency hotline or visit our website", which has no digits. The `contact` rule adds the words "hotline" and "website".

## Files

- This README (the rules, the scoring, the pass rule and the expectation, fixed before any run).
- Planned, not written yet: `wording_check.py` (the checker and the scoring, Python standard library only) and `results/` (the labelled items with caught or not, every flag by rule and scene, and the hand review).

## What could still be done

Next steps, in order:
1. Write `wording_check.py` in this folder exactly to the rules and scoring above (no change to them after seeing results; any change gets its own dated note).
2. Run it on the 18 hand-marked reports. Write the catch rate and the strict and reviewed false alarms against the pass rule.
3. Run it on the 60 ten-scene reports and the 12 laptop reports. Check the Turkey 327 inundation flag. Read the flags on the 8 unmarked scenes (all, or a seed-0 sample of 60).
4. Only if the rules miss too much: a small entailment model as a second pass (new dependency and a model download; needs Abrar's go).
5. Later, in a copy of the flow: a flagged section is written again, like a wrong number (`disasteller_offline/fixed_flow_c4.py`). Needs a GPU run and Abrar's go.
