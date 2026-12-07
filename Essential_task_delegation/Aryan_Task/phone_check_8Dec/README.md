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
