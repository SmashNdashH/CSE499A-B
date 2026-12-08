# Final tasks, 8 Dec 2026 (deadline day)

From Abrar. **Owner: Aryan.** Thanks for the phone check: all nine problems were real, and all five fixes are now in both prototypes (commit `440e48367`). Two short tasks today. Neither changes any code: you check and report, and Abrar decides what gets fixed.

## 1. Recheck your phone problems on the fixed build (due today, 15:00)

- **Why:** you found the problems, so you're the best person to confirm they're gone.
- **How:**
  1. `git pull`. In `Essential_task_delegation/T3_Website_v2` and in `T3_Website`: `npm ci`, then run the site the way you did on 8 Dec.
  2. Same sizes (390 × 844 and 412 × 915, touch on) and the same pages: Home, How it works, Explore, Results, Reports, Try it, About.
  3. For each of the nine rows in your [phone check README](phone_check_8Dec/README.md), check whether it is fixed.
- **What was changed, so you know where to look:**
  - Prototype 2's Home: on a phone the 3D scene and its counts now come first, the words below them.
  - Every chip, tab, menu link, report tab, building-list button and eye toggle should now be at least 44 px tall on touch screens.
  - "Install app" stays on one line.
  - Gallery file names on Try it wrap only after an underscore (`hurricane_harvey_` / `00000472`).
  - A tap on a building shows the same highlight as a mouse hover.
- **Send back:** a new section "Recheck, 8 Dec" at the end of your README: one line per original problem (fixed, or still there) with a screenshot for anything still there, plus anything new you notice. Push it to the same folder.

## 2. A real-phone test (due today, 17:00), only after Abrar's go

- **Why:** every phone test so far ran in Chrome's emulation. Nobody has used the site on a real phone, and the offline app is the part that matters most in the field.
- **Wait for Abrar's message before starting.** This test needs the site deployed to Vercel, which makes it public, and that is Abrar's decision. If he says no, skip this task.
- **How (once deployed):**
  1. On your own Android phone, in Chrome, open the deployed prototype 2 link Abrar sends you.
  2. Install the app ("Install app" in the header, or Chrome's menu, "Add to home screen").
  3. Open the installed app once while online, so it stores its files. Then switch on airplane mode.
  4. Offline, open Explore and Reports: do the map and the reports appear?
  5. Still offline, on Try it, run one gallery pair. Note the phone's model, how long "Run the model" takes, and whether a map appears.
- **Send back:** a section "Real phone, 8 Dec" in the same README: phone model, Android and Chrome version, each step worked or not, the run time, and one screenshot of the offline map.

## When Abrar sends a paper section

The rest of the paper is being written today. If Abrar sends you a section, check the parts in your area within an hour: the laptop and browser numbers in table 4, and anything the paper says about the website or the app. Send one line per problem (where, what it says, what it should say, the file that shows it), or "no problems found". Don't edit the paper's files.
