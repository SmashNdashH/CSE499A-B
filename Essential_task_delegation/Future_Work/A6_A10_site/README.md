# A6 (site truth pass), A10 (Bangla phase 1), and ThreeUI-level logo previews

Completed on 9 Dec 2026 (CPU only; real-phone offline test stays with Abrar's phone, and logo lock-in waits for Abrar's pick among Options A, B, and C).

## What

- **A6 (site truth pass):** brought every stale limit and future-idea statement on About, Results, How it works, BenchmarkPanelModal, ChainStory, and OurReports up to date using verified facts in `src/data/facts.json`, and raised all coarse-pointer/narrow-screen touch targets (including `.ws-countbtn`, `.oc-zoom button`, and `.lang-switch button`) to at least 44 px via `min-block-size` / `min-inline-size`.
- **A10 (Bangla, phase 1):** added an offline `EN / বাংলা` language toggle (`src/core/i18n.ts`, `localStorage`-persisted, syncing `document.documentElement.lang`), imported the bundled `@fontsource-variable/noto-sans-bengali` font (zero external CDN requests), translated the navigation frame, page headings/intros across all seven routes, and the code-written summary card (`src/core/summary.ts`, `WrittenSummary.tsx`, marked machine-translated), and extended `scripts/selfcheck.ts` to assert exact numeric parity between Bangla and English summaries.
- **ThreeUI-level brand mark (Option C + subtle axonometric A, approved 9 Dec):** implemented in `T3_Website_v2/src/site/BrandMark.tsx` (zero-overhang `fill-rule="evenodd"` isometric triage prism with subtle axonometric `A` on the intact left face, stepped after-state right elevation, and scan-datum accent plane), wired into `Layout.tsx` and `index.html`, with regenerated adaptive [favicon.svg](../../T3_Website_v2/public/icons/favicon.svg), `icon-192.png`, `icon-512.png`, and `icon-maskable-512.png`, plus standalone SVG/PNG exports in [brand_mark/](brand_mark/) for README, slides, and poster ([brand_mark_verified.png](brand_mark/brand_mark_verified.png)).

## Why

- Stale About and Results copy contradicted the completed 10-scene chain, laptop 3B/7B timings, failed generated before-photo test, and xBD ground-scale metadata (Future Work plan section 5).
- Touch buttons under 44 px failed WCAG 2.5.5 on phones (`phone_check_8Dec`).
- Offline Bangla UI and code-written summaries serve local field coordinators in Bangladesh (SDN-2, Goal O3) while keeping every number tied strictly to the building table.

## Expectation before running checks

- `npx tsc --noEmit`, `npx eslint src`, and `npm run deploy:check` (strict facts check, model files, validate, guidelines, palette, selfcheck including Bangla numeric parity, release build) all pass with 0 errors.
- `node scripts/browser-check.ts` passes on all 7 pages at 390 px and 1440 px with 0 console errors, 0 horizontal overflow, and 0 network requests outside `127.0.0.1`.
- Switching to `বাংলা` sets `html[lang="bn"]`, renders Noto Sans Bengali Variable cleanly, causes 0 overflow on 1440 px and 390 px, and emits 0 console errors.

## Actual result against the expectation

**All automated and visual checks passed (9 Dec 2026).**

| Check | Result |
|---|---|
| `npx tsc --noEmit` | **PASS** (0 errors) |
| `npx eslint src` | **PASS** (0 warnings/errors) |
| `npm run deploy:check` | **PASS** (62 facts, 21 anchors, 6 pairs valid, 18 guideline searches, palette CIE76 >= 20, selfcheck incl. Bangla number parity, production build clean with bundled `noto-sans-bengali-bengali-wght-normal.woff2`) |
| `node scripts/browser-check.ts` (7 pages x 2 widths) | **PASS** (38 distinct requests, **0 outside 127.0.0.1**, 0 console errors, 0 overflow at 390 px; map click, count, question, wheel, zoom, drag, hide, search, fold, 3D keyboard, and print all behaved) |
| Bangla visual check (`capture_logo_and_bn.mjs`) | **PASS** (`langAttr: "bn"`, desktop overflow `0`, mobile 390 px overflow `0`, 0 console errors; caught and fixed block `<Provenance />` inside parentheses on About page during visual review) |

## Files changed or added

- `Essential_task_delegation/T3_Website_v2/src/core/i18n.ts` (new): offline English/Bangla store and UI dictionary.
- `Essential_task_delegation/T3_Website_v2/src/core/summary.ts`: added Bangla code-written summary and range sentences preserving exact numeric tokens.
- `Essential_task_delegation/T3_Website_v2/src/site/Layout.tsx`: bundled `@fontsource-variable/noto-sans-bengali` import, `document.documentElement.lang` sync, `EN / বাংলা` header switch, machine-translation note when Bangla is active.
- `Essential_task_delegation/T3_Website_v2/src/site/site.css`: added `'Noto Sans Bengali Variable'` to all 3 font stacks and styled `.lang-switch` / `.lang-note`.
- `Essential_task_delegation/T3_Website_v2/src/index.css`: raised `.ws-countbtn`, `.oc-zoom button`, and `.lang-switch button` to 44 px using `min-block-size` / `min-inline-size` in the coarse-pointer / narrow-screen block.
- `Essential_task_delegation/T3_Website_v2/src/components/AboutSections.tsx`, `BenchmarkPanelModal.tsx`, `ChainStory.tsx`, `OurReports.tsx`, `WrittenSummary.tsx`: A6 stale-copy fixes and A10 Bangla summary wiring.
- `Essential_task_delegation/T3_Website_v2/src/pages/Home.tsx`, `HowItWorks.tsx`, `Explore.tsx`, `TryIt.tsx`, `Results.tsx`, `Reports.tsx`, `About.tsx`: A6 stale-copy fixes and A10 Bangla titles/intros.
- `Essential_task_delegation/T3_Website_v2/scripts/selfcheck.ts`: added Bangla/English numeric parity assertions.
- `Essential_task_delegation/Future_Work/A6_A10_site/aftermap_logo_preview.html`, `logo_preview_obsidian.png`, `logo_preview_paper.png`, `explore_bn_1440.png`, `about_bn_1440.png`, `capture_logo_and_bn.mjs`.

## Manual steps still for Abrar

1. **Pick a ThreeUI logo direction** from [logo_preview_obsidian.png](logo_preview_obsidian.png) / [logo_preview_paper.png](logo_preview_paper.png) (or open [aftermap_logo_preview.html](aftermap_logo_preview.html)) so it can be integrated into `Layout.tsx`, favicon, PWA icons, README, slides, and poster.
2. **Real-phone offline check (A6 step 4):** once deployed, open the live site on a real phone, visit all 7 pages, install to home screen, run Try it once online to cache the 8-bit model, switch to airplane mode (Wi-Fi + mobile data off), reopen the installed app, run Try it on a gallery pair, and record phone model, browser, completion, seconds, and any error.
3. **Bangla wording review:** have a Bangla-reading teammate check the interface copy and summary sentences before removing the machine-translated disclaimer.
