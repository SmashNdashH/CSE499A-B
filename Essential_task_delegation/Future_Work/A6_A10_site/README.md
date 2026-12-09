# A6 (site truth pass) and A10 (Bangla, phase 1): stopped early, 9 Dec

**Status: started, not finished.** The work was stopped part-way because the usage limit was close. The site builds and its type check and lint pass; nothing on any page has changed yet.

## What, why, expectation

- **A6:** bring the About page's stale lines up to date (see section 5 of `../../Future_Work_Implementation_Plan.md`), fix the stale note in the fact `vl3b_peak_memory`, and raise the map's zoom buttons (36 px) and count buttons (38 px) to 44 px touch targets.
- **A10:** a language switch (English and Bangla) for the site's frame and page titles, and the code-written summary card in Bangla, marked "machine-translated, check before use", with a bundled Bangla font (no request outside the site's own origin).
- **Expectation:** all checks pass; every new number is a fact with its source and find strings.

## Done

1. **Facts (`src/data/facts.json`):**
   - `vl3b_peak_memory`: the stale note ("The distillation hasn't been run yet, and no language model has been measured on a laptop") is replaced by: the reports are written by our 7B and the 3B answers questions only; a 3B report writer would fit a laptop's graphics card. Its model line no longer says "distilled".
   - Five new facts, each with its source and find strings, ready for the About page (not yet used on any page):
     - `laptop_3b_seconds`: 84 s per question, from `Champion_Task/L3-results/laptop/README.md`.
     - `laptop_report_minutes_wildfire`: 45 min, from `Offline_RAG_KR2/results/t2_laptop/t2_laptop_internet_off/laptop_summary_santa_rosa.json`.
     - `laptop_report_minutes_quake`: 50 min, from `laptop_summary_turkey.json` in the same folder.
     - `generated_before_miou`: 0.422 and 0.382, from `Layer3_Task/README.md`.
     - `generated_before_bar`: 0.560, from the same file.
2. **Bangla font installed:** `@fontsource-variable/noto-sans-bengali` 5.3.1, pinned exactly (OFL licence). It is in `package.json` and `package-lock.json` but **not imported anywhere yet**, so the build doesn't include it.

## Not done (next session)

1. **A6, About page (`src/components/AboutSections.tsx`):**
   - Replace "The parts don't run as one chain yet". Use the facts `report_number_check_ten` and `report_numbers_checked_ten`.
   - Replace "No language model has been measured on a laptop processor or a phone yet". Use the facts `laptop_3b_seconds`, `laptop_report_minutes_wildfire` and `laptop_report_minutes_quake`.
   - Move "Guessing the before photo" from the future ideas to the limits as a failed test. Use the facts `generated_before_miou`, `generated_before_bar` and `field_unet_miou_clean`.
   - Reword "The dataset's masks carry no ground scale": xBD's label files do carry one. No number needed.
2. **A6, the same stale wording elsewhere:**
   - "don't run as one chain yet": the Results page's opening line (`src/pages/Results.tsx`) and `src/components/BenchmarkPanelModal.tsx`.
   - "for two test pairs": `src/pages/HowItWorks.tsx`.
   - "the dataset gives no ground scale": `src/components/ChainStory.tsx` (line 75) and `src/components/OurReports.tsx` (line 69).
3. **A6, touch sizes:** in the coarse-pointer block at the end of `src/index.css`, add `.ws-countbtn { min-height: 44px; }` and `.oc-zoom button { width: 44px; height: 44px; }`.
4. **A10, the whole phase:**
   - `src/core/i18n.ts`: a plain dictionary per language, plus a small store kept in `localStorage`.
   - The switch in the header (`src/site/Layout.tsx`) and the font import there.
   - Add 'Noto Sans Bengali Variable' to the three font stacks in `src/site/site.css`.
   - Bangla page titles and opening lines.
   - Bangla templates in `src/core/summary.ts` and `src/components/WrittenSummary.tsx`, marked machine-translated.
   - Extend `scripts/selfcheck.ts` so the Bangla summary holds exactly the same numbers as the English one.
   - Then a Bangla-reading teammate checks every page against a list.
5. **The real-phone offline check (A6 step 4)**, for Abrar's phone (steps below).

## Files changed

- `Essential_task_delegation/T3_Website_v2/src/data/facts.json`: one note and one model line changed; five facts added.
- `Essential_task_delegation/T3_Website_v2/package.json`: one dependency added. npm's reformatting of `engines` was put back as it was.
- `Essential_task_delegation/T3_Website_v2/package-lock.json`: the font package's entry (written by npm).
- `Essential_task_delegation/Future_Work/A6_A10_site/README.md`: this file.

## Checks run (9 Dec, in T3_Website_v2)

| Check | Result |
|---|---|
| `node scripts/check-facts.ts` | passes: 62 facts, 21 anchors, 0 held back; every find string found |
| `npx tsc --noEmit` | passes, no errors |
| `npx eslint src` | passes, no problems |
| `npm run deploy:check` | **not run** (stopped early) |
| `browser-check.ts` on port 4173 | **not run** (stopped early; no preview server was running) |

## Phone check for Abrar (A6 step 4)

Run this once the site with these changes is deployed.

1. On your phone, open the live site in Chrome (Android) or Safari (iPhone), on Wi-Fi.
2. Open every page once: Home, How it works, Explore, Try it, Results, Reports, About.
3. Install the app:
   - Android: Chrome menu, then "Install app" or "Add to Home screen".
   - iPhone: Share, then "Add to Home Screen".
4. Open the installed app once while still online. On Try it, run one gallery pair, so the model file is stored.
5. Turn on airplane mode, with Wi-Fi and mobile data both off.
6. Close the app fully, then open it again from the home screen.
7. Go to Try it and run one gallery pair. Time it from the press to the finished map. Write down:
   - the phone model;
   - the browser;
   - whether the map finished;
   - the seconds it took;
   - any error message.
8. While still offline, open the other six pages and note any page that doesn't load.
9. Send the notes. They go in `Progress_Tracker.md`, and the Home page line "The in-browser model is not yet tested on a real phone" gets replaced by the result.
