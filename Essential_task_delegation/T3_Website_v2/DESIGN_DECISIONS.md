# Project Design Decisions (Locked Choices)
> Shared source of truth for everyone working on the site.
> Edit any line below to re-tune that specific module without touching unrelated code.

- **Project:** CSE499B Group 5 offline building-damage assessment: the website (prototype 2, this folder; prototype 1 in `../T3_Website/`) and the laptop helper (`helper/`). Working name "Aftermap" (a placeholder).
- **Constraints:** academic capstone, final on Tue 8 Dec 2026. The site's own rules stay: no AI chatbot or online service, no real-world maps, GPS or metres, no rescue orders the system didn't produce, every number from the facts file or the building table. RescueNet numbers only (no RescueNet photos, masks or derived pictures).
- **Last Updated:** 2026-12-09

## Locked Module Picks
- **SDN-1 (Frontend Visuals & Layout):** `1.1=[open: looks A, B or C of 4 Dec, or a mockup set]`, `1.2=B` (a rich procedural 3D damage scene: windows, rubble, embers, glow, fly-in; picked 4 Dec), `1.3=A` (tile-free 3D blocks, in place), `1.4=[open]` | Custom notes: `phones checked by emulation only for now (7 Dec); look C's legend card renders blurred (to fix)`
- **SDN-2 (UX & Multilingual Clarity):** `2.1=custom` (the whole site switches English / Bangla; the summary card, written by code with numbers from the building table, also in Hindi, Urdu, Arabic, Turkish, Japanese, Indonesian, Spanish, French and Chinese, marked "machine-translated, check before use"; Arabic and Urdu right to left), `2.2=A` (stored fonts, including the Bangla and other scripts, so it works offline), `2.3=[open]` | Custom notes: `three-part cards ("what the map shows", "what to check first", "what we're not sure about") on each hot-spot card and on a tapped building in Try it and Explore; every number from the building table`
- **SDN-3 (Uncertainty & Safety):** `3.1=custom` (a building the three graders disagree on is drawn faded with a dashed outline and a "needs a look" note; counts shown as ranges; how often sure and unsure buildings are graded right is measured on validation and shown), `3.2=n/a` (the system takes no actions; the site never gives orders), `3.3=B` (our 7B writes the reports with the number check and its last guard; a code-written summary, labelled as such, stands in when the 7B is missing) | Custom notes: `diagonal stripes already mean "destroyed" in our colours, so they are not used for "unsure"`
  - **Reading the overlap numbers (picked 11 Dec, live site):** every IoU is shown as a percentage (44.8%, not 0.448; differences in percentage points); a guide card on Results, "How to read the overlap numbers" (look B: the overlap drawn as two shapes, then what it measures, how to judge ours against the numbers beside it, why it looks low and what mean IoU is; every number from `facts.json`); a round "?" (look A's) beside each IoU number opens a short native pop-up linking to the card. Browsers without pop-ups get a plain link to the card; no polyfill (option i). The pop-up is pinned under its "?" only where anchor positioning exists, otherwise centred.
  - **Explore's "Damage map" switch (11 Dec, live site):** under the flat map; off greys out the three class checkboxes with their ticks kept and a note (option a); with all three unticked it reads off, and turning it on ticks all three.
- **SDN-4 (AI/ML & Validation):** `4.1=n/a` (the models are fixed by the experiments), `4.2=custom` (unseen test pairs, Turkey on its own, unseen ground, two seeds, the negative result kept), `4.3=C` (ranked hot spots only; no crew assignment) | Custom notes: `[none]`
- **SDN-5 (Backend Ops, adapted to a one-laptop helper):** `5.1=n/a` (no database server; the building table is SQLite), `5.2=custom` (helper off or missing: the site uses the browser model with a banner saying which one made the map), `5.3=SKIPPED` (one laptop, one user, one heavy model at a time), `5.4=B` (a focused suite of 25 to 40 tests for the helper) | Helper pieces, picked 7 Dec:
  1. **Write the six reports:** a background job, one at a time; "report 3 of 6" with a progress bar; the page can be closed and reopened; the number check runs on every report; a code-written summary when the 7B isn't installed.
  2. **Try it:** a switch per feature (the full map, the reports, the questions), each shown only when the helper answers.
  3. **Large photos:** cut into 1024 px tiles with 64 px overlap; buildings cut by a tile edge are joined back.
  4. **Phones over the laptop's Wi-Fi:** off by default; a switch on the laptop opens it to the local network and shows a 6-digit code that a phone must type; off again when the helper closes.
  5. **Portable folder:** one small zip with the helper and `start-helper.cmd`; a PowerShell script downloads the model files from Hugging Face and checks each file's hash (internet needed once).
- **SDN-6 (Pitch & Freeze):** `6.1=n/a` (academic deck and poster), `6.2=A` (a plain-English five-box architecture diagram for the poster and the deck), `6.3=[open]` | Custom notes: `no invented Taka figures (we have no cost data); no AI-tool disclosure in committed files (project rule); poster MUST include a scannable QR code linking to the live Vercel web app (https://aftermap.vercel.app)`

## Teammate tasks moved to Abrar (7 Dec)
- Tamanna's Plan 4 tasks B and C (the after-photo-only switch on Try it; "where the model was wrong"; the code-written "look here first" paragraph; our own 12 reports beside their pairs) are built in **both** prototypes. Task D (ground photos) is a future-work note in the paper.
- **Task B built 7 Dec in both prototypes, all checks pass** ([README](../Tamanna_task_2/Plan_4/TaskB_AfterPhotoOnly_README.md)): the switch "I have only an after-photo" runs R9 in 8 bits; it reuses the map's on/off switch style.

## 11 Dec additions (Abrar, live site)
- **Hero down arrow:** the original hero's square icon button (Alder & Stone page), only the arrow; the scan pulse already lives in CAD Inspect. A link to `#stage-01` (works without script); on click the camera goes back to its scroll path, the page scrolls smoothly (instantly under reduced motion) and focus moves to stage 01's heading. 44 x 44 px, 10 px corners, the pills' border and hover.
- **D7, "Open in Google Maps (online)":** a chip after the pair names on Explore, only for pairs with `geo` (Harvey, Palu, Santa Rosa); a plain link in a new tab, so nothing loads until a click.
- **D6, "Street map":** a third view chip beside "Flat map" and "3D damage city", on the same three pairs. OpenStreetMap data stored with the site (`public/basemap/`), drawn by MapLibre with a small unlabelled style in the palette's ground colours; the damage outlines on top in the damage palette. Attribution on the map, under it and on About.

## Slice Sign-Off Log
- [ ] Slice 1 (`SDN-1` Visual Shell / Hero) approved by Abrar
- [ ] Slice 2 (`SDN-2` + `SDN-3` Core UX, languages and uncertainty) approved by Abrar
- [ ] Slice 3 (`SDN-4` validation numbers for "unsure" buildings) approved by Abrar
- [ ] Slice 4 (`SDN-5` helper pieces 1 to 5 and its tests) approved by Abrar
- [ ] Slice 5 (`SDN-6` deck, poster, video and final link check) approved by Abrar
