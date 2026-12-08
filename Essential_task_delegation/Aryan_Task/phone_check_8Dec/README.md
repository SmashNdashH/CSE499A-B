# Phone check in Chrome device mode (8 Dec 2026)

Checked in Chrome (headless device mode, touch enabled) at `390 x 844` (iPhone 12–14) and `412 x 915` (Pixel 7) across all seven pages (`/`, `/how`, `/explore`, `/results`, `/reports`, `/try`, `/about`) on both `T3_Website_v2` (prototype 2) and `T3_Website` (prototype 1), running with gallery fixtures (`vite --mode fixtures`). No fixes were made.

## Summary

- **0** pages had full-page horizontal overflow (`documentElement.scrollWidth === window.innerWidth` on all 7 pages at both sizes).
- **0** console or page errors on any page.
- **Try it:** in `T3_Website` (`v1`), `hurricane_harvey_00000472` was selected and the model run button was triggered. In `T3_Website_v2` (`v2`), `fixtures` has no satellite photo files on this machine (`photos no`), so the gallery photo picker was not shown and only the page layout and disabled run button were checked.

## Problems found

| Prototype | Page | Size | What is wrong | Screenshot |
|---|---|---|---|---|
| `T3_Website_v2` | Home (`/`) | `390 x 844`, `412 x 915` | Hero lead text ("Two satellite photos in...") and "Open the building map" button overlap the 3D scene's legend ("Hurricane Harvey / intact 0 / damaged 42 / destroyed 0 / Hot spots 3 / Safe areas 3"), making both hard to read. | [v2_home_390x844_overlap_and_tabs.png](v2_home_390x844_overlap_and_tabs.png), [v2_home_412x915_overlap_and_tabs.png](v2_home_412x915_overlap_and_tabs.png) |
| `T3_Website_v2` | Home (`/`) | `390 x 844`, `412 x 915` | Role tabs ("Rescue coordinator", "Search team", "Planner") wrap "Planner" onto a second row, and each button is 40 px tall (under 44 px). | [v2_home_390x844_overlap_and_tabs.png](v2_home_390x844_overlap_and_tabs.png), [v2_home_412x915_overlap_and_tabs.png](v2_home_412x915_overlap_and_tabs.png) |
| `T3_Website_v2` | All pages (header) | `390 x 844`, `412 x 915` | "Install app" button wraps onto two lines and narrows the nav strip; nav links ("How it works", "Explore", "Try it", "Results", "Reports", "About") are 31 px tall (under 44 px), and "Reports" and "About" sit off-screen in the horizontal scroll strip. | [v2_home_390x844_overlap_and_tabs.png](v2_home_390x844_overlap_and_tabs.png) |
| `T3_Website_v2` | Explore (`/explore`) | `390 x 844`, `412 x 915` | Pair/action chips (`.ws-chip`, 38 px tall), building list buttons (32 px tall), and building hide-eye buttons (`.ws-eye`, 32 x 32 px) are under 44 px. Map building highlight and 3D hover states (`.oc-b.is-pickable:hover`, `.city-b:hover`) are hover-only (tapping a building still opens its facts). | [v2_explore_390x844_small_targets.png](v2_explore_390x844_small_targets.png) |
| `T3_Website_v2` | Reports (`/reports`) | `390 x 844`, `412 x 915` | Report selector buttons ("Expert team", "Alerts team", etc.) are 36 px tall, and "Copy the text" / "Print this report" (`.ws-chip`) are 38 px tall (under 44 px). | [v2_reports_390x844_small_buttons.png](v2_reports_390x844_small_buttons.png) |
| `T3_Website` | All pages (header) | `390 x 844`, `412 x 915` | Nav links ("How it works", "Explore", "Try it", "Results", "Reports", "About") are 31 px tall (under 44 px), and "Reports" and "About" overflow past the right edge of the nav strip. | [v1_home_390x844_nav_bar.png](v1_home_390x844_nav_bar.png) |
| `T3_Website` | Explore (`/explore`) | `390 x 844`, `412 x 915` | Pair/method/action chips (`.ws-chip`, 38 px tall), building list buttons (32 px tall), and building hide-eye buttons (`.ws-eye`, 32 x 32 px) are under 44 px. Map building and 3D hover styles (`.oc-b.is-pickable:hover`, `.city-b:hover`) have no `:focus` equivalent. | [v1_explore_390x844_small_targets.png](v1_explore_390x844_small_targets.png) |
| `T3_Website` | Reports (`/reports`) | `390 x 844`, `412 x 915` | Report selector buttons are 36 px tall, and "Copy the text" / "Print this report" are 38 px tall (under 44 px). | [v1_reports_390x844_small_buttons.png](v1_reports_390x844_small_buttons.png) |
| `T3_Website` | Try it (`/try`) | `390 x 844`, `412 x 915` | Gallery photo selector chips (`.ws-chip`) are 38 px tall (under 44 px), and the selected photo name `hurricane_harvey_00000472` wraps mid-number across two lines (`...0000047` / `2`). | [v1_try_390x844_small_chips_and_wrap.png](v1_try_390x844_small_chips_and_wrap.png) |

## Recheck, 8 Dec

Rechecked on commit `8dee0606a` (includes `440e48367`) in Chrome headless device mode (`390 x 844` and `412 x 915`, touch enabled) across all 7 pages on both `T3_Website_v2` and `T3_Website` with `vite --mode fixtures`.

- **Row 1 (`T3_Website_v2`, Home, overlap with 3D legend):** Fixed — 3D scene and legend sit above the hero text and buttons on both `390 x 844` and `412 x 915`.
- **Row 2 (`T3_Website_v2`, Home, role tabs < 44 px):** Fixed — role tab buttons are at least 44 px tall (`0` small buttons on Home).
- **Row 3 (`T3_Website_v2`, Header, "Install app" wrap & nav links < 44 px):** Fixed — "Install app" stays on one line and nav links are at least 44 px tall ("Reports" and "About" remain in the horizontal scroll strip).
- **Row 4 (`T3_Website_v2`, Explore, small targets & hover-only):** Fixed — `.ws-chip`, building list buttons, and `.ws-eye` are all at least 44 px; tap highlight is active.
- **Row 5 (`T3_Website_v2`, Reports, small buttons):** Fixed — report selector buttons and `.ws-chip` actions are at least 44 px tall (`0` small buttons on Reports).
- **Row 6 (`T3_Website`, Header, nav links < 44 px):** Fixed — nav links are at least 44 px tall.
- **Row 7 (`T3_Website`, Explore, small targets & hover-only):** Fixed — `.ws-chip`, building list buttons, and `.ws-eye` are all at least 44 px; tap highlight is active.
- **Row 8 (`T3_Website`, Reports, small buttons):** Fixed — report selector buttons and `.ws-chip` actions are at least 44 px tall (`0` small buttons on Reports).
- **Row 9 (`T3_Website`, Try it, small chips & mid-number filename wrap):** Fixed — `.ws-chip` buttons are at least 44 px tall (`0` small buttons on Try it), and `TryItRunner.tsx` inserts `<wbr />` only after underscores (`breakAtUnderscores`).

### New items noticed

- **Both prototypes, Explore (`/explore`), `390 x 844` & `412 x 915`:** Map zoom buttons (`.oc-zoom button`: "Zoom in", "Zoom out", "Show the whole image") are `36 x 36 px` (under 44 px), and the building count filter buttons (`.ws-countbtn`: "buildings found", "intact", "damaged", "destroyed") are `38 px` tall (under 44 px). ([recheck_v2_explore_390x844_zoom_counts.png](recheck_v2_explore_390x844_zoom_counts.png))
- **Both prototypes, All pages (header), `390 x 844` & `412 x 915`:** The `.a-name` ("Aftermap") home link is `43 px` tall (1 px under 44 px).
