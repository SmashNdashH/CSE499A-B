# Final tasks, 7 to 8 Dec 2026

From Abrar. **Owner: Aryan.** Your app's part 1 (installable, works offline) is in. One check on the website before it is final (task 2 was dropped on 7 Dec). No new features from you this week: Abrar builds the new ones in both prototypes (the after-photo-only switch on Try it, the "look here first" paragraph, the marks for unsure buildings, Bangla, and the switches that call the local helper).

## 1. Phone check in Chrome's device mode (due Tue 8 Dec, 12:00)

- **Why:** phones are checked by emulation for now (Abrar's call), and nobody has looked at every page at phone size since the new home page.
- **How:**
  1. Pull. In `Essential_task_delegation/T3_Website_v2`: `npm ci`, then `npm run dev`.
  2. In Chrome, open the developer tools (F12) and the device toolbar (Ctrl+Shift+M). Check two sizes: 390 × 844 (iPhone 12 to 14) and 412 × 915 (Pixel 7).
  3. On every page (Home, How it works, Explore, Results, Reports, Try it, About), scroll from top to bottom. On Try it, run one gallery pair.
  4. Do the same for `T3_Website` (prototype 1).
- **Look for:**
  - text cut off, or one thing covering another;
  - anything wider than the screen (a sideways scroll bar);
  - buttons smaller than a fingertip (under about 44 px);
  - a legend or label too small or too faint to read;
  - anything that only works with a mouse (hover only).
- **Send back:** one line per problem (prototype, page, size, what's wrong) with a screenshot each, in a new folder `Aryan_Task/phone_check_8Dec/` with a README that lists them. Push it.
- **Don't fix anything yet.** Abrar picks which problems get fixed and who fixes them, so two people don't edit the same file.

## 2. Lighthouse scores: dropped (7 Dec)

Abrar ran Lighthouse himself on 7 Dec, so this task is cancelled. Nothing to send back.
