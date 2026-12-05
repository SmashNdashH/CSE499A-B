# Handoff plan (written Fri 4 Dec 2026, when the weekly limit ran out)

Everything needed to continue, in order, without re-deriving anything. Deadlines: **paper numbers close Sun 6 Dec; all deliverables Tue 8 Dec** ([Final_Deliverables_Plan.md](Final_Deliverables_Plan.md)). The system plan this follows: [System_Architecture_Plan.md](System_Architecture_Plan.md). The day-by-day log: [Progress_Tracker.md](Progress_Tracker.md).

## 0. State at handoff

| Area | State | Where |
|---|---|---|
| Damage map | **0.4477** on the 2,007 test pairs (three step-9 graders averaged), in the README, website facts, paper Table 1 and Figure 1, core docs | [R16c step 9](Champion_Task/R16c-results/step9/compare/README.md) |
| The 3B | Seed 42 stays the system's model; seed 7 scored 46.81; the paper reports both (mean 45.28). Step 7b: its 806 multiple-choice examples taught it to read the counting options | README §4.4 rows 18–19 |
| Laptop report chain | **Proved:** run 4 replicated on the PC's processor with the 4-bit 7B and its image part: both pairs pass, 244 numbers, 0 wrong/unsourced/misused, 45–50 min per pair | [t2_laptop](Offline_RAG_KR2/results/t2_laptop/t2_laptop/README.md), [build scripts](T3_Website_v2/helper/build/README.md) |
| Local helper | `GET /status`, `POST /map`, `POST /ask` work and pass their checks (249/249 grades; map counts exact; 3B answers); `/report` not built | [T3_Website_v2/helper/README.md](T3_Website_v2/helper/README.md) |
| Website prototype 2 | Home rebuilt as a hero with **three candidate looks** (`?look=a`, `b`, `c`), typecheck and lint pass, **not yet screenshotted or shown to Abrar**. Prototype 1 (`T3_Website/`) untouched | `T3_Website_v2/src/pages/Home.tsx`, `src/site/site.css` (block "the hero in three candidate looks") |
| Kaggle | All five accounts idle (quotas reset Sat 5 Dec: acc1 45.00 h, acc2/acc3/acc5 30.00 h, acc4 ~29.2 h left). **Task A3 COMPLETED 6 Dec on acc4 (`tamannamou123`):** A3-1 smoke (2.0 min) + full 40 epochs (42.0 min, epoch 31) + A3-2 CPU test (22.3 min, 9/9 checks) all passed; **A3 PASSES both bars on unseen ground** (`0.5343` building IoU, `0.4115` destroyed IoU, `0.5246` mIoU) | [TaskA3_AreaSplit_README.md](Tamanna_task_2/Plan_4/TaskA3_AreaSplit_README.md) |
| Model files (outside git) | `D:\CSE499_laptop_test\gguf\`: `7b-l0s2-Q4_K_M.gguf` (4.68 GB), `7b-l0s2-Q8_0.gguf` (8.10 GB, unused, can be deleted), `mmproj-7b-l0s2-f16.gguf` (1.35 GB), the 3B's two files; graders in `D:\CSE499_laptop_test\t3-helper-models\`; the report flow's environment `D:\CSE499_laptop_test\flow-venv` (CrewAI 1.15.2). D: had 18 GB free | n/a |

**Abrar's standing rules for this work:** show 2–3 options and in-between screenshots for any design work, never only the finished build; update the progress tracker at every start, finish and decision; give git commands, never run them; no em dashes in reportable files; keep the keep-warm 55-min timer chain (re-arm first when it fires) unless the weekly limit is nearly out.

## 1. Website prototype 2 (Abrar's bar: CityPulse's level)

What he asked on 4 Dec: brighter, bolder and more premium (not gaudy); better colours and typography; a hero with wow factor that sells; no clipped background; keep mouse and scroll interaction without two effects clashing; a CityPulse-level landing **and** a separate cinematic 3D page, **and** a rich, dramatic opening scene.

1. **Show the three looks (first thing, about 15 min):**
   - `cd Essential_task_delegation/T3_Website_v2`, `npx vite --port 3005 --strictPort` (background).
   - Screenshot `http://127.0.0.1:3005/?look=a`, `?look=b`, `?look=c` at 1440×900 and 390×844 with headless Chrome (`--use-angle=swiftshader --enable-unsafe-swiftshader`; puppeteer-core is in the site's node_modules; wait about 4 s for the scene).
   - Check: no console errors; on A and B the header floats over the scene (`html[data-page="home"] .a-bar` is fixed); on C the page is light and the scene is framed on the right; the contour background is gone from home (it stays on the other pages).
   - Show Abrar the six screenshots and ask: A night operations (Bricolage Grotesque, ember-to-amber accent, scene full screen, words bottom-left), B signal (Unbounded, cobalt-to-cyan, words centred), C field report (Instrument Serif, safety orange, light, scene framed). He may mix (for example C's type with A's layout).
2. **After his pick:** delete the other two looks' CSS and font imports (`Layout.tsx` imports all three; `package.json` has all three fonts), make the look permanent (drop `?look=`), and carry its tokens (palette, display face) to all seven pages, with a light and dark switch (save the choice in `localStorage` inside try/catch). Screenshot two other pages and show him before going on.
3. **The rich opening scene** (`src/components/HeroScene3D.tsx`), shown to him half-way:
   - lit windows on intact buildings: a canvas texture of a window grid (warm and cool, random on and off) as the emissive map on the blocks' sides; damaged buildings with fewer lit windows that flicker;
   - destroyed buildings as low rubble (small random boxes inside each outline) with rising embers (additive `Points` that drift up and fade), and a faint red glow;
   - bloom (three's `UnrealBloomPass`, `three/examples/jsm/postprocessing`), fog kept, the searchlight beam kept, a blinking helicopter light circling hot spot 1;
   - a fly-in on load (from high and far to the orbit, about 4 s, eased);
   - mouse parallax (the camera leans toward the pointer) and scroll (the camera dollies and tilts as the hero scrolls away); the wheel always scrolls the page, never zooms the scene;
   - reduced motion: still image, no fly-in; pause when off screen (already);
   - the panel says: "An illustration from our model's real building map: positions and damage colours are the model's; windows, rubble and embers are decoration." (the site's rule: nothing invented is presented as data).
4. **The separate 3D page** (`/city`): the same scene full screen with a pair picker (the six gallery pairs), the counts panel, and the camera controls; link it from the header and the hero.
5. **Device mockups like CityPulse's:** one composed picture of a laptop, a phone and a tablet overlapping, each showing a real screenshot of the site in the chosen look (retake the screenshots after step 2), with small labels ("Building map", "In the field", "Reports").
6. **Checks before calling it done:** `npm run typecheck`, `lint`, `facts`, `palette`, `selfcheck`, `npm run build`; screenshots at 1440 and 390 of all pages; no console errors; Lighthouse accessibility still 100; the scene's frame rate acceptable on the laptop (pause if slow).

## 2. The helper's remaining parts (`T3_Website_v2/helper/`)

1. **`POST /report`, a background job (about 45–50 min per pair):**
   - Input: the two photos plus the map's building table and hot spots (the site already computes both in its worker; send them as JSON).
   - Write them in the report flow's scene format: read `Offline_RAG_KR2/disasteller_offline/disasteller_inputs.py` (`get_building_counts`, `get_hotspots_and_safe_areas`) and `c4_scenes/` (`buildings_c4_scenes.sqlite` in H2's columns plus `kind`, an `images` table; `hotspots_c4_scenes.json` in T1 v3's format; `scenes.json`) and write one new scene the same way, into a job folder under `helper/tmp/`.
   - Run the flow exactly as `helper/build/laptop_reports.py` does (copy of `disasteller_offline`, `Local_image` with the two photos, the env variables, `run_with_netlog.py`, in `D:\CSE499_laptop_test\flow-venv`), with the 7B through `ensure_llama("7b")` (context 16,384).
   - `GET /report/<job>`: progress from the run log's "Report finished" lines (0–6), and at the end the six texts, run 4's pass rules (`check_run.py`) and the number check (the `t2_laptop_number_check` logic).
   - `/status` then reports `can.report` true when the 7B's two files and `flow-venv` exist.
2. **"Try it" switches** (`src/components/TryItRunner.tsx`): when `GET http://127.0.0.1:8765/status` answers: a status panel (which models, free memory); a "Full map (sharper photos)" switch that calls `/map` and feeds the returned 4-class mask into the same building-table and heatmap code as the in-browser model; an "Ask a question" box (with optional options, one per line) that calls `/ask`; a "Write the six reports" button with a progress bar that polls `/report/<job>`. Every result names its model and carries the decision line. With no helper, nothing changes.
3. **Large photos:** in the browser worker, cut photos larger than 1024 px into 1024 tiles and stitch the masks (today the middle square is cropped); in the helper, SAM 3 already works on quarters of any size.
4. **Phones over the laptop's Wi-Fi** (Abrar: yes, after the helper): an option `--lan` that also serves the built site from the helper and listens on the laptop's network address, with a short pairing code shown on the laptop and required on each phone; phones only view (no install, no in-browser model over plain http).
5. **Packaging:** `start-helper.cmd` uses the repository's `cse499` environment today. For a target laptop: a `get-models.ps1` that downloads every model file from Hugging Face once (put the 7B's two GGUF files on a public repo: Qwen2.5-VL-7B is Apache 2.0; check the 3B's Qwen research licence before making its files public; SAM 3 stays gated, the user requests access), plus a README with the two environments to create.

## 3. Results and docs still to do

- **Paper text** (numbers close Sun 6 Dec, all runs now finished): the laptop report chain (244 numbers, 0 wrong, 45–50 min per pair on a processor), the seed result (43.74 and 46.81, mean 45.28), step 7b's finding as a limitation, Ridita's Layer 3 negative result (`0.3816` mIoU), Tamanna's A2/A3 drone results (A3 unseen ground passes both bars at `0.5343` / `0.4115` vs A2 seen ground `0.6546` / `0.5400` and R9 `0.2401` / `0.1481`), and `0.4477` everywhere. Table 1, Table 5, and Figure 1 already carry all verified numbers (`others/CVPR_paper/figures/generate_tables.py`, `generate_figures.py`).
- **Slides and posters next week, with 0.448** (paused by Abrar): `others/slides/animated/slides_body.html` (bars and headline: 0.438 → 0.448, Turkey 0.355 → 0.376, without Turkey 0.461 → 0.469), `others/slides/build_slides.py`, the Signal `.pptx` via a python-pptx script like the E8 one (`0.438` → `0.448`, chart series `(0.4477, 0.3760, 0.4686)`), then `restyle_signal_like_deck.py` and `embed_fonts.ps1`; the three poster HTMLs (stat 0.448; groups All 0.4477, Turkey 0.3760, Other events 0.4686), rendered with `render_poster.mjs`. Show Abrar the new look options first (his rule), since he may want them restyled too.
- **Teammates:**
  - Tamanna: **Task A3 COMPLETED and verified 6 Dec** ([TaskA3_AreaSplit_README.md](Tamanna_task_2/Plan_4/TaskA3_AreaSplit_README.md)). A3-0 finished 3 Dec (19/19 checks, 0 overlaps); on 6 Dec, A3-1 smoke (2.0 min), A3-1 full 40 epochs (42.0 min on T4, epoch 31 of 40) and A3-2 CPU test (22.3 min, 9/9 checks) all finished on `acc4`: **A3 PASSES both bars on unseen ground** (436 held-out photos: TTA building IoU `0.5343` vs bar `0.47`, destroyed IoU `0.4115` vs bar `0.23`, mIoU `0.5246`; vs R9 `0.2401` / `0.1481` and A2 seen ground `0.6546` / `0.5400`). Task A is closed for today's paper freeze; Tasks B & C follow by Mon 7 Dec.
  - Ridita: **Done and verified 6 Dec** (commits `08b436def` and `5c94f8783`). Step 3a (InstructPix2Pix fine-tune, 10 epochs / 57,980 pairs, 772.2 min) scored **0.3816** mIoU with R11 on the 605 clean pairs (`0.0927` destroyed IoU), failing all three rule tests (bar `0.5604`; `-0.1586` vs R9 `0.5402`; `-0.0230` vs `copy` `0.4046`), with step 2d picture scores worse than pix2pix on every score (KID `0.0373`, L1 away `-0.4526`). Layer 3 closes cleanly as a negative result, CraftX (step 3b) is closed, and the system stays on R9 when no before-photo exists.
  - Aryan: part 1 of the app is his and done; part 2 (the helper) is now Abrar's (note at the top of his brief).
- **Git** (Abrar runs it): `git add Essential_task_delegation/ others/ README.md .gitignore`, a commit message without any AI attribution, `git pull --rebase --autostash`, `git push`. The update 7 PDF (`others/CSE499B_update_7.pdf`) stays local unless he says otherwise (`git reset others/CSE499B_update_7.pdf` before committing).

## 4. Order for the next session

1. Re-arm the keep-warm timer (if the limit allows) and read this file and the tracker's top entries.
2. Check with teammates on remaining website/app deliverables (Tamanna's A3 and Ridita's Layer 3 are both done and synced 6 Dec).
3. Website step 1: the three looks' screenshots, his pick (section 1).
4. While he decides: the helper's `/report` (section 2.1), which needs no design choices.
5. Website steps 2–6 with screenshots at each step; the "Try it" switches (section 2.2).
6. Sun 6 Dec: paper numbers; Mon 7 – Tue 8 Dec: slides and posters in the chosen look, then everything checked and pushed.
