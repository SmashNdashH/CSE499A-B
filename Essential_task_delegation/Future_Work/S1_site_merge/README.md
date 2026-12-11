# S1. Site merge: the 8-part Home mockup into the live site, with the revamp items

Kept in future work by Abrar on 11 Dec 2026: not before the poster and the paper pass (Thursday 17 Dec). Plan: [`../../Future_Work_Implementation_Plan.md`](../../Future_Work_Implementation_Plan.md), §0b and §1.

## What
**The mockup:** `D:\CSE499AB_Frontend_Mockups\aftermap_home_8part_restructure_mockup.html` (outside the repo, 334 KB, last changed 10 Dec; an earlier copy without the sounds sits beside it, `..._before_sound.html`). It restructures Home into eight parts under a floating "cockpit" header:

| Part | In the mockup | On the live site today |
|---|---|---|
| 1 | Hero | Hero (headline, audience tabs, the down arrow added 11 Dec) |
| 2 | Verified proof: three evidence cards ("Verified on unseen disasters before any claim") | Not there |
| 3 | The problem: why damage assessment stalls in the first 72 hours | Not there |
| 4 | Six scroll stages over the 3D city ("six verified stages built on one building table") | Stages 01 to 06, already live |
| 5 | How it works in 3 steps | Only as the separate "How it works" page |
| 6 | Frequently asked questions (accordion) | Not there |
| 7 | Final call to action ("map a disaster scene without waiting for cloud access") | Not there |
| 8 | A 4-column footer | A simpler footer |

**Also from the mockup:**
- **Sounds:** a sound lab with three versions of each sound; Abrar's picks are the ones to keep. The lab itself is review-only and does not ship.
- **The contour terrain** of the inner pages.
- **The full CAD Inspect controls**: the dock is live, but the mockup has more of them.
- **The mockup's tab icon** (favicon).

**The revamp items that were waiting for the merge** (plan §0b and §4):
- **A3:** a faded, dashed outline on buildings that "need a look" (unsure grades: 58.5% graded right against 91.8% for the rest). Show 2 or 3 looks first.
- **A4:** distances in metres, and a GeoJSON export, for photos with coordinates. `geo.affine` is already in four `pair.json` files (Harvey, Palu, Santa Rosa, Moore), so metres per pixel come from it.
- **A7:** the laptop helper's switches on Try it.
- **A8:** large photos cut into tiles in the browser.
- **A10:** the "machine-translated" note on the Bangla pages comes off once Tamanna's corrections are applied.
- **Docs:** the site's README and DESIGN_DECISIONS move to prototype 3, and the showcase screenshots are retaken.

**Already live, so not part of the merge any more:** the Damage map switch, IoU as percentages with the guide card and "?" (10 to 11 Dec); and, with the 11 Dec push, the hero's down arrow, D7's "Open in Google Maps" and D6's offline street map. E1 (the GPT-4.1 caveat) went into the paper only, not the site (Abrar, 11 Dec). The audit fix plan's website section (B2) has nothing else waiting.

## Why
- The mockup is the Home page Abrar reviewed part by part. Merging it makes the live site tell the whole story: problem, proof, method, questions, call to action.
- The revamp items turn finished future-work results (A3, A4, A7, A8) into things a visitor can see and use.

## How (slice by slice, a screenshot for Abrar after each; SDN-0)
1. **Home parts 2, 3, 5, 6 and 7** as React sections in `src/pages/Home.tsx`. Every number comes from `src/data/facts.json` (no number typed into the page), and every string gets English and Bangla (`tx`).
2. **The header and the 4-column footer** (`src/site/`).
3. **CAD Inspect's extra controls and the contour terrain** (`src/site/CadInspect.tsx`, `scene.ts`).
4. **Sounds:** off by default, started only by a visitor's action, quiet under reduced motion. Keep only Abrar's picks; files inside the site, no outside requests.
5. **The tab icon** (`public/icons/`, `index.html`).
6. **The revamp items**, each its own slice: A3 (show 2 or 3 looks first), A4, A7, A8, A10.
7. **Docs:** the site's README, DESIGN_DECISIONS and screenshots.

## Acceptance (fixed before building)
- `npm run deploy:check` passes (facts checked strictly, types, lint, build).
- `npm run browser-check`: 0 outside requests, no console errors, no overflow at 390 px, and its scripted Explore test still behaves.
- Every new number is a fact from `facts.json` with its source; every new string has Bangla.
- Abrar approves each slice by screenshot before the next one starts.

## Effort and risks
- **Effort:** about 2 to 3 days of PC work; no GPU.
- **Risk:** the mockup is one 334 KB HTML file with its own CSS and scripts. Port it part by part into the React components; don't paste it whole.
- **Risk:** sounds and extra motion can annoy or distract; keep them opt-in.
- **Risk:** the Home page grows; keep the 3D scene's code split as it is.

## Status
Kept in future work (Abrar, 11 Dec). Start after the poster and the paper pass (Thursday 17 Dec), or earlier only at Abrar's word.
