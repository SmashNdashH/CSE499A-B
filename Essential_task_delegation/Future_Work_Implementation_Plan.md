# Future work: implementation plan (9 Dec 2026)

Every "next step", "future work", "not built" and "on hold" item found in the paper, the project docs, the final deck and the website, turned into steps the team can start on. Written 9 Dec 2026, after the final presentation. Nothing here has been run yet.

**How to read it.**
- Section 1 is the one-screen summary.
- Section 2 has each item in full: what it is, why, how, effort, the result expected before the run, the check, the risks and the fallback.
- Section 3 is the schedule (today, this week with GPU time, later).
- Section 4 lists what feeds the later revamp (website, README, poster, final paper pass).
- Section 5 lists the places where the paper, the deck or the site no longer match the files.

**The four CSE499B goals, in words** (named O1 to O4 in the review report):
- **O1, the damage map:** a map that marks every building intact, damaged or destroyed, good enough to pass the project's bar.
- **O2, counting and questions:** counts and answers about a scene that beat the base language model.
- **O3, one offline system:** map, counts, danger heatmap and written reports from one laptop, with no internet.
- **O4, small hardware:** models small enough for a laptop or a phone.

**Rules for every item** (from the project's standing rules):
- Copy a notebook before changing it; the original and its outputs stay untouched.
- Write the pass rule and the expected result before the run, in the notebook's first cell.
- Test pairs: the 2,007 clean test pairs have already been scored for several methods (`Essential_task_delegation/Champion_Task/Champion_Audit_8Dec/CHAMPION_AUDIT_FIX_PLAN.md`, section 1). Choose on the 605 clean validation pairs only. A new test score is one more use of the test set and must be reported as such.
- No GPU or Kaggle run without Abrar's go. Long runs push their trained result before any scoring.
- Numbers only for RescueNet (no photo, mask or picture made from them leaves a private place).
- No em dashes. Plain words first; internal labels only in brackets.

Effort figures are estimates for one person, unless a file is cited.

---

## 0. Sources read

| Source | What it gave |
|---|---|
| `others/CVPR_paper/author-kit-CVPR2027-v1/main.tex` (Experiments, What Didn't Work, Limits and Scope, Conclusion) | The paper's three next steps (drone transfer to a new storm, counting without answer options, checking report wording); the limits (no radar or ground photos, Noto range failure, wide damaged ranges, wording errors); the larger editing model "built but not run" |
| `others/slides/final_9dec/body.html` (slide "What comes next", 11 of 13) | Five items: drone photos, counting in words, checked wording, Bangla reports, real coordinates |
| `Essential_task_delegation/T3_Website_v2/src/components/AboutSections.tsx` | The site's limits and "Future ideas, not built" (before-photo guessing, 3D reconstruction, shaking, ground sensors, thermal, access routes) |
| `Essential_task_delegation/T3_Website_v2/DESIGN_DECISIONS.md` | Unbuilt picks: the Bangla switch and the summary card in other languages; the three-part cards; the "needs a look" marking for buildings the graders disagree on; helper pieces 1 to 5; a helper test suite of 25 to 40 tests |
| `Essential_task_delegation/T3_Website_v2/helper/README.md` | The helper does `/status`, `/map` and `/ask`; reports are "Next" |
| `Essential_task_delegation/System_Architecture_Plan.md` | The planned Try it switches, tiling of large photos, sharing to phones, the portable folder, GeoTIFF support, model files "to be put on Hugging Face" |
| `Essential_task_delegation/System_Design_Notes.md` §4.7, §4.8, §5 | The text gap on visitors' photos, the drone and ground-photo options, Layers 2 to 4 (3D reconstruction, generated before-photos, inverse physics) |
| `Essential_task_delegation/Research_Directions_Beyond_Finetuning.md` §5, §8.8, §9 | Reinforcement learning ideas still open (counting reward, report-quality reward), diffusion-generated data |
| `Essential_task_delegation/Paper_Audit_and_Integration_Plan.md` | Radar data as future work; AWQ through a maintained tool as optional |
| `Essential_task_delegation/Progress_Tracker.md` (Goals, run board, task tables) | Not-started tasks: BRIGHT footprints, rubble crops, free-form questions, input upgrades, explanations; Kaggle quotas |
| `Essential_task_delegation/Champion_Task/Champion_Audit_8Dec/CHAMPION_AUDIT_FIX_PLAN.md` (sections 1, 3, 4b) | Where the hybrid map's gain comes from, the routing rule as "the next thing to fix", hosting paths beyond Vercel |
| `Essential_task_delegation/Layer3_Task/README.md` | Generated before-photos closed as a negative result; the larger model (step 3b) built and on hold |
| `Essential_task_delegation/Tamanna_task_2/Plan_4/`, `Plan_5/`, `Plan_6/` | Drone results by seed; the ground-photo plan left as future work |
| `Essential_task_delegation/Aryan_Task/phone_check_8Dec/README.md` | Phone check: what is fixed, what is still under 44 px |
| `Essential_task_delegation/Offline_RAG_KR2/results/t2_step8_ten/README.md` | The 60 reports and their number check, on this PC |

---

## 1. Summary

| # | Item | Goal | From | Runs on | Effort | Start |
|---|---|---|---|---|---|---|
| A1 | Check the reports' wording, not only their numbers | O3 | paper, deck | PC, CPU | 1 to 2 days | **today** |
| A2 | A better routing rule for the hybrid map | O1 | audit | PC, CPU | 1 day | **today** |
| A3 | "Needs a look": mark buildings the three graders disagree on | O1, O3 | design decisions | PC, CPU | 1 day | **today** |
| A4 | Real coordinates and metres for xBD photos | O3 | deck, architecture plan | PC, CPU | 1 to 2 days | **today** |
| A5 | Fix the count ranges: damaged width and the Noto failure | O2, O3 | paper | PC, CPU | 1 day | this week |
| A6 | Site truth pass: stale limits, touch sizes, a real-phone offline check | O3 | site, phone check | PC + a phone | half a day | **today** |
| A7 | The helper on the site: Try it switches, the report job, its tests | O3 | design decisions, architecture plan | PC, CPU | 2 to 3 days | this week |
| A8 | Large satellite photos: cut into tiles and stitch back | O3 | design decisions, architecture plan | PC, CPU | 1 day | this week |
| A9 | Portable helper folder, model download script, model files on Hugging Face | O3, O4 | design decisions, architecture plan | PC | 1 day | this week |
| A10 | Bangla, phase 1: the site and a code-written summary in Bangla | O3 | deck, design decisions | PC | 1 to 2 days | this week |
| A11 | Phones over the laptop's Wi-Fi, with a pairing code | O3 | design decisions, architecture plan | PC + a phone | 1 day | after A7 |
| A12 | An online demo of the heavy parts | O3 | audit §4b | PC, then a host | half a day to 1 day | after A7 |
| B1 | Drone map: a steady epoch rule and more seeds | O1 (scope) | paper, deck | Kaggle T4 | about 3 GPU h | **needs go** |
| B2 | Drone map on a new storm | O1 (scope) | paper, deck | Kaggle T4 + CPU | 1 to 2 days, under 2 GPU h | after B1 |
| B3 | Counting in words: train the 3B to give exact counts | O2 | paper, deck | Kaggle T4 | 10 to 20 GPU h | **needs go** |
| B4 | Counting with reinforcement learning, second design | O2 | research directions | Kaggle T4 | about 10 GPU h | after B3 |
| B5 | Bangla, phase 2: reports in Bangla, numbers still checked | O3 | deck | Kaggle T4 or laptop | 2 days | after A10 |
| B6 | "Why?" explanations as a second skill of the 3B | O3, O4 | roadmap, tracker | Kaggle 2 x T4 | 3 to 5 GPU h | later |
| B7 | Free-form questions, second try | O3 | roadmap, tracker | CPU + Kaggle | 5 to 10 GPU h | later |
| B8 | Reinforcement learning for report quality | O3 | research directions | Kaggle | heavy | after A1 |
| C1 | A ground-photo path (phone photos described, never mapped) | O3 | design notes, deliverables plan | GPU | weeks | research bet |
| C2 | Generated before-photos with a larger model | O1 | paper, Layer 3 | rented GPU | weeks, money | research bet |
| C3 | Radar (SAR) photos | O1 | paper, audit plan | GPU | weeks | research bet |
| C4 | Real 3D reconstruction of one site | none (showcase) | site, design notes | GPU | 2 to 3 weeks | research bet |
| C5 | Where shaking was strongest (one earthquake) | none (research) | site, design notes | CPU | 3 to 4 weeks | research bet, after A4 |
| C6 | Cleared access routes | O3 | site | CPU | weeks | research bet, after A4 |
| C7 | Parked map ideas: BRIGHT footprints, rubble crops | O1 | tracker | GPU | about 13 GPU h | parked |
| X | Not planned: thermal imagery, ground-sensor advice | none | site | n/a | n/a | no data for it |

---

## 2. The items

### A. CPU work that can start today (Abrar alone, no GPU)

#### A1. Check the reports' wording, not only their numbers
- **What:** a checker that reads each report section and flags sentences the inputs don't support: the wrong hazard (a flood on an earthquake photo), "no damage" when the table has destroyed buildings, places or roles no input gives, and invented contact details. Today only numbers are checked.
- **Why:** the paper's third next step. The number check passes (0 wrong among 1,027 numbers in 60 reports), but the wording is unchecked: the 7B called the Turkey earthquake's after-photo a flood, and that pair's reports say "roads appear inundated" (`main.tex`, Reports). Goal O3: reports a coordinator can trust.
- **How:**
  1. Build a labelled set from what is already marked by hand: the known-error phrases in `T3_Website_v2/src/core/reportNotes.ts` (`KNOWN_ERRORS`) and the marked phrases of our 12 reports (`T3_Website_v2/src/components/OurReports.tsx`, checked 7 Dec).
  2. Write `Offline_RAG_KR2/wording_check.py` with rules first (no model): hazard words against the scene's hazard (the facts file has the event); "no damage", "no high-risk zones" and similar against the table's destroyed and damaged counts; street names, phone numbers and roles that appear in no input (the inputs are logged in each run's `llm_calls.jsonl`).
  3. Score it on the hand-marked set (catch rate and false alarms), then run it on the 60 reports of `Offline_RAG_KR2/results/t2_step8_ten/t2_step8_ten_internet_off/run_*/reports/` and on the 12 laptop reports in `results/t2_laptop/`.
  4. Only if rules miss too much: add a small entailment model on the CPU as a second pass. That is a new dependency; decide after step 3.
  5. Later, in the flow: a flagged section is written again, like a wrong number (`disasteller_offline/fixed_flow_c4.py`), in a copy of the flow.
- **Data:** all on this PC (the reports, their inputs, the guideline index).
- **Effort:** 1 to 2 days. No GPU.
- **Expected before the run:** the rules catch most hazard and "no damage" errors and few invented places; at least one flagged sentence in the Turkey 327 reports ("inundated").
- **Check:** on the hand-marked set, catch rate and false alarms, written down before scoring. Pass rule (proposed): catches at least 80% of marked phrases with at most 1 false alarm per report.
- **Risks and fallback:** rules miss paraphrases. Fallback: report the catch rate honestly and keep the hand marks on the site.
- **Feeds:** paper (Limits, Conclusion), site (Reports page notes), poster.

#### A2. A better routing rule for the hybrid map
- **What:** the hybrid map sends xBD-named photos to the before-and-after U-Net and all others to find-then-grade, by the source in the file name. Find a rule that sends each photo to the method that reads it better.
- **Why:** the hybrid's gain over the U-Net comes from the Turkey earthquake alone. On the 8 other non-xBD events (325 test pairs) the U-Net scores 0.2304 destroyed IoU and the hybrid 0.1532, so routing those to find-then-grade loses; grouped by event, the gain over the U-Net is not significant (95% interval -0.0295 to +0.1101). The audit calls the routing rule "the next thing to fix" (`CHAMPION_AUDIT_FIX_PLAN.md`, sections 1 and 3). Goal O1.
- **How:**
  1. Copy `Champion_Task/e7-step2c-mix-choice.ipynb` to `e7-step2d-routing-rule.ipynb`.
  2. Candidates, all decided on the 605 clean validation pairs only: route by ground resolution (xBD labels give it, see A4; other sources by photo size and building size); route by building size from SAM 3's outlines (small buildings to the U-Net); route by agreement (when the U-Net and the graders disagree on a building, a fixed tie rule).
  3. First check that validation has enough non-xBD, non-Turkey pairs to choose on. If not, say so and stop at the analysis (step 5).
  4. Pass rule before the run: beats the current hybrid on validation destroyed IoU beyond noise (10,000 paired resamples, as in E7).
  5. If it passes: one test confirmation, reported as a further use of the test set, with event-level intervals (as in E7 step 2b).
- **Data:** saved per-pair files on this PC: `Champion_Task/E7-results/step2b/per_pair_destroyed.csv` (test), the validation outputs step 2c reads, and the per-building grader outputs in `Champion_Task/R16c-results/step9/step9/instances_val_step9.csv` (26,834 rows) and `instances_test_step9.csv` (137,760 rows).
- **Effort:** 1 day. No GPU.
- **Expected:** a small gain at most on validation; the honest result may be "no rule chosen on validation fixes the 8 events".
- **Risks and fallback:** too few validation pairs from those events. Fallback: state the limit and the per-event numbers in the paper.
- **Feeds:** paper (Damage maps, Limits), README, poster if it passes.

#### A3. "Needs a look": mark buildings the three graders disagree on
- **What:** each building's three grader opinions are already saved. Where they disagree, the site draws the building faded with a dashed outline and a "needs a look" note, and the paper reports how often sure and unsure buildings are graded right.
- **Why:** a locked design pick that was never built (`T3_Website_v2/DESIGN_DECISIONS.md`, SDN-3, 3.1). It shows uncertainty per building instead of hiding it. Goals O1 and O3.
- **How:**
  1. New CPU notebook `Champion_Task/r16c-step9b-disagreement.ipynb` (new file, no original changed).
  2. From `instances_val_step9.csv`: per building, the three graders' top class and the averaged probability; "unsure" = the graders' top classes differ, or the averaged top probability is below a threshold chosen on validation.
  3. Join each outline's true class (the perfect-grader cell of `e7-step2-chain-on-test-pairs.ipynb` builds the per-outline truth; reuse that code on the validation masks).
  4. Report: share of buildings marked unsure; accuracy on sure and on unsure buildings.
  5. Site: add an `unsure` flag per building to the gallery export copy (`T3_Website_v2/DATA_CONTRACT.md` gets the field), then draw it in `OfflineCanvas.tsx` and say it in the building card. Diagonal stripes are taken by "destroyed", so use the dashed outline (DESIGN_DECISIONS custom note).
- **Data:** on this PC; the validation masks may need fetching (check before starting).
- **Effort:** 1 day for the numbers, 1 more for the site.
- **Expected:** unsure buildings graded right far less often than sure ones; marking well under a third of buildings.
- **Check:** accuracy gap between sure and unsure buildings on validation, with a resampled interval. Pass rule (proposed): the gap is above zero beyond noise; otherwise the marking is not shipped.
- **Risks and fallback:** the threshold overfits validation. Fallback: use disagreement of top classes only (no threshold).
- **Feeds:** site (Explore, Try it), paper (one sentence and a number), poster.

#### A4. Real coordinates and metres for xBD photos
- **What:** place maps on real-world coordinates and give distances and areas in metres, where the photo's source allows it. Export building outlines as GeoJSON for QGIS or Google Earth.
- **Why:** a deck item ("Real coordinates") and a "later" item of `System_Architecture_Plan.md` §4 (GeoTIFF). The site says every distance is in pixels. But xBD's label files carry both map coordinates (`lng_lat`) and pixel outlines (`xy`), and a ground scale: `data/xView2 Challenge Dataset - train and test/train/labels/guatemala-volcano_00000000_post_disaster.json` has `gsd` 1.4085 metres per pixel. Goal O3; it also unlocks C5 and C6.
- **How:**
  1. CPU script `T3_Website_v2/scripts/geo-from-xbd.ts` (or a Python script beside the gallery export): for each gallery pair from xBD, fit the pixel-to-coordinate transform from the label's matching `xy` and `lng_lat` polygons; store `gsd` and the transform in the pair's `pair.json` (a new optional field in `DATA_CONTRACT.md`).
  2. Site: where the field exists, show metres beside pixels and add "Download as GeoJSON" next to the existing map downloads (`src/core/exportMap.ts`). Where it doesn't, keep pixels and say why.
  3. Helper (later): read GeoTIFF uploads for their transform, so visitors' own georeferenced photos get metres too.
  4. Reports: give distances in metres where known; the number check then checks metres.
- **Data:** xBD labels are on this PC (`data/xView2 Challenge Dataset - train and test/`). Mapping DisasterM3 file names to xBD names needs a check first.
- **Effort:** 1 to 2 days. No GPU.
- **Expected:** every xBD-sourced gallery pair gets metres; non-xBD pairs (Turkey and the others) stay in pixels.
- **Check:** for 20 buildings, the fitted transform puts each `xy` corner within 1 pixel of its `lng_lat` point; one map opened in QGIS lines up with base imagery (screenshot kept local).
- **Risks and fallback:** some DisasterM3 photos are crops or resizes of the xBD tile, which breaks the transform. Fallback: only pairs whose photo matches the xBD tile byte for byte (pixel hash) get coordinates.
- **Feeds:** site (Explore, Try it, About limits), README, poster, paper (Limits).

#### A5. Fix the count ranges: damaged width and the Noto failure
- **What:** the count ranges hold the true count about 90% of the time, but the damaged ranges are wider than planned (median width 8 against the 5 expected), and on the Noto earthquake the destroyed ranges hold only 44.1% of its 34 photos with destroyed buildings (`main.tex`, Count ranges).
- **Why:** honest ranges are a selling point (89.1% held on 2,007 test photos). Goals O2 and O3.
- **How:**
  1. Copy the range notebook of `Tamanna_task_2/Plan_3/` (the one that writes `ranges.json`) to a new name.
  2. Candidate changes, chosen on the 605 validation photos only: groups by photo resolution as well as hazard; a separate group for sharper (non-xBD) earthquake photos; the damaged width target as a pass rule (median at most 6).
  3. Score on validation with cross-validation inside the calibration set (no test).
  4. One test confirmation only if a change passes, reported as a further test use.
- **Data:** on this PC (`Tamanna_task_2/Plan_3/step3_results/`, per-photo counts).
- **Effort:** 1 day.
- **Expected:** narrower damaged ranges at the same coverage are unlikely without a better damaged count; the Noto fix may cost width elsewhere.
- **Check:** coverage at least 88% and median width rule, both fixed before the run.
- **Risks and fallback:** too few earthquake photos in validation for their own group. Fallback: keep today's ranges and state the Noto failure (already in the paper).
- **Feeds:** paper (Count ranges), site (count chips), poster.

#### A6. Site truth pass: stale limits, touch sizes, a real-phone offline check
- **What:** bring the site's own words up to date, fix the last two small touch targets, and test the installed app offline on a real phone.
- **Why:** several "limits" and "future ideas" lines on the About page are out of date (section 5 below). The phone check left the map's zoom buttons at 36 x 36 px and the count buttons at 38 px tall, under 44 px (`Aryan_Task/phone_check_8Dec/README.md`). The Home page says "The in-browser model is not yet tested on a real phone" (`T3_Website_v2/src/pages/Home.tsx`).
- **How:**
  1. Edit `src/components/AboutSections.tsx`: move "Guessing the before photo" from future ideas to a measured negative result; replace "No language model has been measured on a laptop processor" with the laptop numbers (3B: 84 s per question; reports: 45 to 50 min per pair), each through a fact in `src/data/facts.json` with its source; update "The parts don't run as one chain yet" (the ten-scene run used one chain).
  2. Fix the `vl3b_peak_memory` note in `facts.json` ("The distillation hasn't been run yet").
  3. Touch sizes: `.oc-zoom button` and `.ws-countbtn` to 44 px in the coarse-pointer block of `src/index.css`.
  4. Real phone: install the app, go offline, run Try it on a gallery pair; record time and whether it finishes.
- **Effort:** half a day.
- **Check:** `npm run deploy:check` and `npm run browser-check` pass; the phone result written in the tracker.
- **Feeds:** the site revamp directly.

#### A7. The helper on the site: Try it switches, the report job, its tests
- **What:** when the laptop helper answers, Try it shows which models it found, a "Full map" switch (find-then-grade through SAM 3), an "Ask a question" box (the 3B), and "Write the six reports" with a progress bar ("report 3 of 6") that survives closing the page.
- **Why:** helper pieces 1 and 2 (`DESIGN_DECISIONS.md`, SDN-5) and `System_Architecture_Plan.md` §4. Today the helper has `/status`, `/map` and `/ask` (`helper/README.md`), and the site never calls it. The report flow already passes on this PC (`helper/build/README.md`). The locked pick also asks for a focused suite of 25 to 40 helper tests (SDN-5, 5.4), and the helper has none.
- **How:**
  1. Helper: add `POST /report` as a background job (one at a time), running the report flow in its own environment with the 4-bit 7B, plus `GET /report/<id>` for progress; the number check runs on every report; when the 7B files are missing, return the code-written summary instead, labelled as such.
  2. Site: a `useHelper()` hook in `src/core/` that polls `http://127.0.0.1:8765/status`; `TryItRunner.tsx` shows the switches only when it answers. The helper's origin check (`helper/config.json`) must list the site's addresses.
  3. Tests: `helper/tests/test_helper.py` with Flask's test client: status, origin refusal, file type and size limits, one map on a tiny fixture, one question with a stub model, report job states, the number check on a planted wrong number.
- **Data and compute:** this PC (the model files are in `D:\CSE499_laptop_test\gguf`, the graders in the team's Kaggle dataset `t3-helper-models`).
- **Effort:** 2 to 3 days.
- **Expected:** a full map in about 254 s and an answer in about 105 s on this laptop, as measured on 3 Dec (`helper/README.md`); six reports in 45 to 50 min per pair (`main.tex`).
- **Check:** the tests pass; with the network off, one pair goes from photos to six reports through the site.
- **Risks and fallback:** a 16 GB laptop holds one heavy model at a time; the job must free each before loading the next. Fallback: reports only from the command line, with the site's switch hidden.
- **Feeds:** site, README, poster (the system figure), paper (one sentence: A25 asks for the website and offline app).

#### A8. Large satellite photos: cut into tiles and stitch back
- **What:** photos larger than 1024 px are cut into 1024 px tiles with 64 px overlap, mapped tile by tile, and joined; buildings cut by a tile edge are joined back.
- **Why:** helper piece 3 (`DESIGN_DECISIONS.md`); `System_Architecture_Plan.md` §4 says "today the middle square is cropped". Real post-disaster scenes are much larger than 1024 px. Goal O3.
- **How:** one tiling function shared by the browser model's worker (`src/core/segment.worker.ts`) and the helper (`helper/ftg.py`); overlap regions resolved by keeping the centre tile's pixels; building joining by connected components across seams.
- **Effort:** 1 day.
- **Check:** a 2048 x 2048 mosaic of four validation tiles gives the same counts as the four tiles mapped alone, within the seam buildings, which are counted once.
- **Risks and fallback:** memory on phones for big photos. Fallback: a size limit with a clear message.

#### A9. Portable helper folder, model download script, model files on Hugging Face
- **What:** one small zip with the helper and `start-helper.cmd`; a PowerShell script that downloads the model files from Hugging Face once and checks each file's hash; then fully offline.
- **Why:** helper piece 5 (`DESIGN_DECISIONS.md`); `System_Architecture_Plan.md` §3 marks the 3B GGUF (3.27 GB) and the 7B report writer (4.68 + 1.35 GB) "to be put on Hugging Face". Goals O3 and O4.
- **How:**
  1. Upload the GGUF files to a public Hugging Face repo (public repos don't count toward the 100 GB private cap; check `usedStorage` first).
  2. `helper/get-models.ps1`: download, SHA-256 check, place by `config.json`.
  3. Zip the helper with a bundled Python or a one-line environment setup; SAM 3 stays gated, so the script asks for the user's own token and says why.
- **Effort:** 1 day (uploads take hours on home internet).
- **Check:** on a second Windows account with no repo, the zip plus the script reach a working `/status` offline.

#### A10. Bangla, phase 1: the site and a code-written summary in Bangla
- **What:** a language switch for the whole site (English and Bangla), and the code-written summary card in Bangla, built from the same templates and the same table numbers.
- **Why:** a deck item ("Bangla reports and the website in Bangla, so local responders can read them") and a locked pick (`DESIGN_DECISIONS.md`, SDN-2, 2.1). Goal O3.
- **How:**
  1. Strings: move page text into one dictionary per language (`src/core/i18n.ts`, a plain object, no library).
  2. Font: bundle a Bangla font as an npm package, like the current fonts (the site's rule: no outside font requests).
  3. Summary: translate the templates in `src/core/summary.ts` by hand (the whole team reads Bangla); numbers stay as digits from the table.
  4. A Bangla-reading teammate checks every page against a list.
- **Effort:** 1 to 2 days.
- **Check:** `npm run selfcheck` extended so the Bangla summary contains exactly the same numbers as the English one.
- **Risks and fallback:** long words overflow buttons at 390 px. Fallback: shorter Bangla labels.

#### A11. Phones over the laptop's Wi-Fi, with a pairing code
- **What:** search teams near the command post view results on their phones through the laptop's own Wi-Fi. Off by default; a switch on the laptop opens it and shows a 6-digit code that a phone must type; off again when the helper closes.
- **Why:** helper piece 4 and mode B+ of `System_Architecture_Plan.md` §2 (decided 3 Dec: yes, after the helper works). Goal O3.
- **How:** the helper binds to the local network only when switched on; a session token from the code; phones get read-only pages; every model still runs on the laptop.
- **Effort:** 1 day, after A7.
- **Check:** a phone without the code gets nothing; with it, it sees the map and the reports; nothing listens once the switch is off.
- **Risks:** exposing a server on a network. Never without the code and the origin check.

#### A12. An online demo of the heavy parts
- **What:** a way to show the full map, questions and reports online without the booth laptop.
- **Why:** Vercel can't run SAM 3, the graders or the language models (`CHAMPION_AUDIT_FIX_PLAN.md` §4b).
- **How (the audit's recommendation):** for a booth demo, the laptop helper through a tunnel (lowest effort, the origin check must allow the public site); for a public demo, a Hugging Face Space on CPU first.
- **Effort:** half a day for the tunnel; 1 day for a Space.
- **Risks:** a tunnel exposes the laptop; never without the origin check. SAM 3 is gated, so a Space needs our token as a secret.

### B. Needs Abrar's go for GPU time (Kaggle)

Kaggle quotas before the 7 Dec runs: account 1 45.00 h; accounts 2, 3 and 5 30.00 h each; account 4 about 29.2 h; reset on Saturdays (`Progress_Tracker.md`, run board).

#### B1. Drone map: a steady epoch rule and more seeds
- **What:** the drone map (the after-only U-Net fine-tuned on drone photos) passes the bars on unseen ground with one seed and fails with another.
- **Why:** the paper's first next step and the deck's "Drone photos". Seed 42 passes (building IoU 0.534, destroyed IoU 0.412); seed 7 fails (0.385 and 0.327), because the epoch rule, decided on a validation zone with little destruction, kept epoch 1 of 40 (`main.tex`, Limits; `Progress_Tracker.md` run board). It is "steady" only when seeds agree.
- **How:**
  1. Copy `Tamanna_task_2/Plan_4/taska-a3-1-finetune-r9-area.ipynb` to a new name; change only the epoch rule, fixed before the run: either a fixed epoch count chosen from seed 42's curve, or a validation zone re-drawn to hold enough destroyed buildings (checked on the area split, `taska-a3-0-area-split.ipynb`, CPU).
  2. Run seeds 42, 7 and one more (three runs at about 0.73 GPU h each, `main.tex`), each pushing its weights before scoring.
  3. Score with the copied test notebook on the same 436 held-out photos.
- **Expected:** all three seeds pass both bars (building at least 0.47, destroyed at least 0.23).
- **Check:** the bars above, per seed, and the three-seed mean.
- **Risks and fallback:** the held-out area is one end of one town. Fallback: report the seed spread as it is.
- **Feeds:** paper (Limits), deck, poster, site (only as a research check, not in the shipping app).

#### B2. Drone map on a new storm
- **What:** test the drone map on drone photos of a different storm.
- **Why:** the paper says transfer to a new storm is untested (`main.tex`, Limits). `System_Design_Notes.md` §4.8 names FloodNet as a second drone set with damage labels.
- **How:**
  1. Licence check first, then download to a private place (numbers only are shared, as with RescueNet).
  2. Read its label scheme first, then map its labels onto our classes on the CPU; if they don't map onto intact, damaged and destroyed, test building finding only and say so.
  3. Bring photos to 0.5 m per pixel first: the drone map falls to 0.32 and 0.11 at 1.25 m (`System_Design_Notes.md` §4.8).
  4. Score once, zero-shot, with the B1 model.
- **Expected:** building IoU near the bar at best; destroyed IoU not comparable if the labels differ.
- **Effort:** 1 to 2 days; under 2 GPU h.
- **Risks:** label mismatch makes the test weaker than it sounds. State that plainly.

#### B3. Counting in words: train the 3B to give exact counts
- **What:** teach the 3B to answer "how many buildings are destroyed?" with a number, without answer options.
- **Why:** the paper's second next step and the deck's "Counting in words". Without options, the 3B's numbers snapped to the nearest option score 35.6%, below a blind rule's 40.9% (p = 0.002), with a mean error of 4.12 buildings (`main.tex`, Counting). The map already counts without options. Goal O2.
- **How:**
  1. CPU: build exact-count training targets from the true masks of the training photos (counts by class from connected building patches, as the building table counts them).
  2. Copy `Champion_Task/l2-step2-train-3b.ipynb` to a new name; add the count questions with number answers (no options) to the existing training mix; nothing else changes.
  3. Score on the 2,002 fair counting questions with no options, as in `Champion_Task/L2-step4-results/full/no-options/`.
- **Compute:** the last 3B training took a smoke test, a 1-hour trial and five more sessions on one account (`Progress_Tracker.md`, run board). Budget 10 to 20 GPU h.
- **Expected before the run:** snapped accuracy above the blind rule's 40.9%, mean error below 4.12.
- **Check:** exact McNemar test against the rule on the same questions; both rules fixed before the run.
- **Risks and fallback:** the benchmark's six-task score drops. Fallback: keep today's 3B; counts on the site come from the table anyway.

#### B4. Counting with reinforcement learning, second design
- **What:** a second GRPO run with a reward that pays only for exact or within-one answers, and photos with few buildings first.
- **Why:** the first design collapsed to two answers (2 and 9) and in 501 of 935 groups every sampled answer scored the same, so they taught nothing (`main.tex`, What Didn't Work). `Research_Directions_Beyond_Finetuning.md` §8.8 names these two fixes.
- **How:** copy the step-5b notebook (`Champion_Task/L2-step5-results/b-full/` holds its outputs); change only the reward and the question order. Start from B3's model if B3 passes.
- **Compute:** the last run took 9 h for 187 updates (`Research_Directions_Beyond_Finetuning.md` §8.8).
- **Check:** exact answers above 22.6% (the starting point) and snapped accuracy above 40.9%.
- **Risks:** the same collapse. Stop early if all answers in a batch score the same for most groups.

#### B5. Bangla, phase 2: reports in Bangla, numbers still checked
- **What:** the six reports in Bangla.
- **Why:** the deck's "Bangla reports".
- **How:** first measure, before building anything: ask the 7B to write one section in Bangla for 2 scenes and run the number check on it. If it holds, add a language option to a copy of the flow; if not, translate the English reports with the same model and run the number check on the translation.
- **Effort:** 2 days; a T4 session, or the laptop at 45 to 50 min per pair.
- **Check:** 0 wrong numbers, as in English; a Bangla reader marks wording errors with A1's labels.
- **Risks:** our 7B's Bangla is unmeasured. Fallback: phase 1's code-written Bangla summary only.

#### B6. "Why?" explanations as a second skill of the 3B
- **What:** when asked "why?", the 3B explains its answer, from facts checked against the true mask.
- **Why:** planned 19 Oct, not started (`Progress_Tracker.md`, L2b; `Next_Steps_Roadmap.md`, L2b). Goals O3 and O4.
- **How:** generate explanations from the correct answer plus mask facts with the 7B, check them against those facts in code, then train them as a second task in a copy of the 3B training notebook.
- **Compute:** 3 to 5 h on two T4s (tracker estimate).
- **Check:** six-task score within noise of today's 3B; explanations' facts checked in code.

#### B7. Free-form questions, second try
- **What:** let users ask their own questions, answered by SQL over the building table, with a gate that refuses when unsure.
- **Why:** not started (`Progress_Tracker.md`, H2c). The first try met no reliability bar (`System_Design_Notes.md` §3).
- **How:** question and SQL pairs (CPU), a fine-tuned adapter, a five-sample agreement gate, a new test; pass rule fixed 24 Oct (90% and RS(10) above 0), steps in `Next_Steps_Roadmap.md` (H2c).
- **Compute:** 5 to 10 GPU h.
- **Fallback:** the fixed questions stay (they answer from the table today).

#### B8. Reinforcement learning for report quality
- **What:** use the report checks as a reward (wrong numbers and invented details penalised, citations of passages the model was really shown rewarded) to train the 7B or 3B.
- **Why:** `Research_Directions_Beyond_Finetuning.md` §8.8 names it as a candidate; A1 gives the wording half of the reward.
- **How:** only after A1's checker is scored; then DPO first (cheaper than GRPO).
- **Compute:** heavy; many generations per prompt on a T4.
- **Check:** wrong numbers stay at 0 and A1's flagged sentences fall, on scenes not used in training.

### C. Longer research bets

#### C1. A ground-photo path
- **What:** our 7B describes a phone photo of one building for the reports. A description, never a map.
- **Why:** the system reads only straight-down photos (`main.tex`, Limits); the ground-photo plan was left as future work (`Final_Deliverables_Plan.md`, Task D).
- **How:** pick a labelled ground-photo damage set (licence check first); score the 7B's descriptions against the labels; only then wire it into the flow.
- **Risk:** unmeasured quality; weeks of work.

#### C2. Generated before-photos with a larger model
- **What:** when no before-photo exists, generate one from the after-photo.
- **Why:** two generators failed the bar (pix2pix 0.4216, a fine-tuned InstructPix2Pix 0.3816, against the 0.5604 bar; `main.tex`, What Didn't Work). A larger editing model (FLUX 3 Image Klein with a LoRA) is built but on hold (`Layer3_Task/README.md`, step 3b; script `Layer3_Task/layer3_step3b_flux3_klein.py`).
- **How:** run step 3b only with a rented 48 GB GPU and money approved; same rule as step 3a.
- **Expected:** low odds, since even an edited ceiling scored only 0.5334 (`main.tex`).

#### C3. Radar (SAR) photos
- **What:** read radar images, which see through cloud and at night.
- **Why:** the system doesn't read radar (`main.tex`, Limits); BRIGHT's post-disaster images are radar (`Paper_Audit_and_Integration_Plan.md`).
- **How:** a separate radar branch trained on BRIGHT's radar pairs; DisasterM3's radar questions as a test.
- **Risk:** a new model family; weeks.

#### C4. Real 3D reconstruction of one site
- **What:** a 3D model of one disaster site from drone video taken from several angles (Gaussian splatting), viewable in the browser.
- **Why:** a site "future idea"; `System_Design_Notes.md` §5.1 estimates 2 to 3 weeks and 5 to 10 GPU h. Not in O1 to O4.
- **Risk:** licensed footage; camera positions can fail on blurry video. It stands apart from the satellite pipeline.

#### C5. Where shaking was strongest
- **What:** for one earthquake, fit how damage falls off with distance from the source, and compare with the official shake map.
- **Why:** a site "future idea"; `System_Design_Notes.md` §5.1 (3 to 4 weeks, high risk: it needs map coordinates for each image).
- **How:** after A4, the xBD Mexico earthquake pairs have coordinates; use the true grades first, our map's grades second.
- **Risk:** few destroyed buildings in those photos; earthquakes are our weakest case.

#### C6. Cleared access routes
- **What:** route rescue teams along roads that are still open.
- **Why:** a site "future idea"; it needs the road network and the images placed on a map.
- **How:** after A4, overlay an offline road map (licence check) and mark roads crossing destroyed buildings or debris.
- **Risk:** our maps grade buildings, not roads.

#### C7. Parked map ideas
- **What:** pre-disaster footprints from BRIGHT (about 7 GPU h) and rubble-centred crop mining (about 6 GPU h, optional) for the U-Net (`Progress_Tracker.md`, R13 and R14; `Next_Steps_Roadmap.md`).
- **Why parked:** the map goal is met by the hybrid map, and extra xBD tiles changed nothing (R12, `Progress_Tracker.md`, Goals). Revisit only if A2 shows the U-Net is the bottleneck on some events.

### X. Not planned
- **Thermal imagery:** our photos have no thermal channel (`AboutSections.tsx`).
- **Advice on ground sensors:** our data has no information about a building's structure or the spaces inside the rubble (`AboutSections.tsx`).

---

## 3. Schedule

**Today (CPU, Abrar alone):**
1. A6, the site truth pass (half a day): it feeds the revamp directly.
2. A1, the wording check (start: the labelled set and the rules).
3. A2, the routing study (start: count the validation pairs per event first).
4. A3, the "needs a look" numbers.
5. A4, coordinates for xBD photos (start: the file-name mapping check).

**This week (CPU and the PC):** A5, A7 (then A11, A12), A8, A9, A10.

**This week with GPU, on Abrar's go:** B1 (about 3 GPU h), then B2; B3 (10 to 20 GPU h, one account). Order by quota: B1 on any account, B3 on the account with the most hours.

**Later:** B4 after B3; B5 after A10; B8 after A1; B6, B7 when time allows.

**Research bets (no date):** C1 to C6. C7 stays parked.

---

## 4. What feeds the revamp

| Revamp part | Items |
|---|---|
| **Website** (prototype 3, deployed) | A6 first; then A3 (marking), A4 (metres, GeoJSON), A7 (helper switches), A8 (tiling), A10 (Bangla); B1's result as a research note only |
| **README** | A1, A2, A4, A7, A9 (how to run the helper offline), B1, B3 |
| **Poster** | A1 (wording check), A3, A4, B1, B3, plus a scannable QR code linking to the live Vercel web app (`https://aftermap.vercel.app`) |
| **Final paper pass** | A1 (Limits, Conclusion), A2 (Damage maps, Limits), A3 (one sentence and a number), A5 (Count ranges), B1 and B2 (Limits), B3 and B4 (Counting), plus a future-work paragraph listing C1 to C6 by name |

---

## 5. Where the paper, the deck or the site no longer match the files

| Where | What it says | What the files show |
|---|---|---|
| Site, About, "Future ideas" (`T3_Website_v2/src/components/AboutSections.tsx`) | "Guessing the before photo ... Planned as a test" | The test was run and failed: pix2pix 0.4216 and InstructPix2Pix 0.3816 against the 0.5604 bar (`main.tex`, What Didn't Work; `Layer3_Task/README.md`) |
| Site, About, limits (same file) | "No language model has been measured on a laptop processor or a phone yet. The reports were written on two cloud GPUs" | The 3B ran on a laptop processor at 84 s per question and 4.67 GB, and the chain wrote 12 reports on the laptop in 45 to 50 min per pair (`main.tex`, Speed and memory; Reports) |
| Site, `vl3b_peak_memory` note (`T3_Website_v2/src/data/facts.json`) | "The distillation hasn't been run yet, and no language model has been measured on a laptop" | The 3B is trained and scored (43.74%, `main.tex`, six tasks) and measured on a laptop (above) |
| Site, About, limits (same file as row 1) | "The parts don't run as one chain yet" | The ten-scene run wrote 60 reports from the hybrid map's building table, counts and heatmap in one flow (`Offline_RAG_KR2/results/t2_step8_ten/README.md`) |
| Site, About, limits (same file) | "Distances and areas are in pixels. The dataset's masks carry no ground scale" | True for DisasterM3's masks, but xBD's label files give a ground scale and coordinates (`gsd` 1.4085 m per pixel and `lng_lat` polygons in `data/xView2 Challenge Dataset - train and test/train/labels/guatemala-volcano_00000000_post_disaster.json`), so metres are possible for xBD-sourced photos (A4) |
| Site, Home, devices (`T3_Website_v2/src/pages/Home.tsx`) | "The in-browser model is not yet tested on a real phone" | No real-phone Try it result was found in the files read (the 8 Dec phone check ran Try it without photos for this prototype; `Aryan_Task/phone_check_8Dec/README.md`), so the line stands until A6's test |
| Deck, slide 12 (`others/slides/final_9dec/body.html`) | "1st of 26 models on the DisasterM3 benchmark" | No results file with a 26-model ranking was found in the files read; the comparison file lists our models, the paper's Table 2 models and four small open models (`Champion_Task/L2-step4-results/full/comparison/README.md`). The site already dropped this claim |
| Deck, slide 11 (same file) | "Our first drone model already passes our bar on ground it never saw" | True for one of two seeds; the other seed fails (`main.tex`, Limits). The slide's notes say so, the slide text doesn't |
| Paper, Method and Conclusion (`main.tex`) | "a distilled 3B model" | The 3B trains mostly on DisasterM3's labels, with 1,079 teacher answers and 806 option examples (`CHAMPION_AUDIT_FIX_PLAN.md`, A19). Already on the paper fix list |
