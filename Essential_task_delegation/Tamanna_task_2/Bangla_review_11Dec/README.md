# Bangla review of the website, by a person (11 Dec)

**For:** Tamanna. **Time:** about 3 hours, in two sittings if you like. **Do it yourself, without any AI tool or machine translator.** The site's Bangla was machine-translated, and it carries a "machine-translated" note until a person who reads Bangla has checked it. Your review is that check.

## Why
The site (https://aftermap.vercel.app) switches between English and Bangla with the EN / বাংলা button at the top. Coordinators and visitors who read Bangla should get text that is correct, natural and says the same as the English. A wrong word about damage or safety can mislead.

## What you have
- `site_bangla_strings.csv`: open it in Excel or Google Sheets. It lists **336 pairs** of English and Bangla text from the site's code, one per row:
  - `file` and `line`: where it is (for whoever applies your fixes);
  - `english`: the original;
  - `bangla`: what the site shows now;
  - `YOUR_CORRECTED_BANGLA`: leave **empty if the Bangla is fine**; otherwise type the corrected Bangla;
  - `YOUR_NOTE`: one short line on what was wrong (meaning, grammar, too formal, unclear term, etc.).
- **The live site, in Bangla:** some longer paragraphs are written straight into the pages and are not in the sheet.

## What to do
1. **The sheet:** read each row and compare the meaning, not word for word. Fix only real problems: a wrong meaning, wrong grammar, an unnatural or unclear phrase, or an English term that should stay English (for example IoU, U-Net, SAM 3, GPU).
2. **The site:** open https://aftermap.vercel.app, press বাংলা, and read every page: Home, How it works, Explore, Try it, Results, Reports, About.
   - For text you find wrong that is not in the sheet, add a row at the bottom with `file` = the page name, `english` = the English text (switch EN to see it), and your corrected Bangla.
3. **Numbers stay as they are** (digits, %, px); only the words around them change.
4. **When unsure,** keep the current Bangla and write your doubt in `YOUR_NOTE`.

## What to send back
Save the filled sheet in this folder as `site_bangla_strings_tamanna.csv`, push it, and message Abrar.

## What happens next
Abrar applies your corrections to the site. If you found few problems, the "machine-translated" note comes off the Bangla pages, and the site can say it was checked by a Bangla reader.

## Result (21 Dec 2026)
- **Returned 18 Dec 20:45** as `site_bangla_strings_tamanna - site_bangla_strings.csv`, with no corrections and no notes (only 4 trailing spaces trimmed by Google Sheets).
- **Confirmed 21 Dec:** Tamanna told Abrar that everything was okay, meaning the 336 lines and the pages read in Bangla needed no fixes.
- **What follows:** the site's "machine-translated" note can come off the Bangla pages (it is a website change, so it waits for Abrar's go).
