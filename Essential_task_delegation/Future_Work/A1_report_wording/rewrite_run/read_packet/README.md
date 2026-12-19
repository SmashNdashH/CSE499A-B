# Did the rewrite fix the report, without breaking it? 20 report sections, read by a person (19 Dec)

**Time:** about 40 to 60 minutes. **Do it yourself, without any AI tool.**

## Why
Our offline system writes disaster reports with a language model. A checker now flags sentences the system can't back up (for example "roads appear inundated" when the damage map only grades buildings, or "shelters were established" when the system only suggests). When a sentence is flagged, the model is asked to rewrite the section; a sentence still flagged after that is removed. The checker now finds no flagged sentences in the final reports. A person has to judge whether the rewritten sections are actually right, and whether anything important got lost or changed.

## What you have
`sections_to_read.csv` (open it in Excel or Google Sheets): 20 report sections, picked at random from the 35 that were rewritten. For each row:
- `scene`, `report`, `section`: where it is; the full reports are in `Future_Work/A1_report_wording/rewrite_run/full_out/a1_rewrite_ten/run_<scene>/reports/offline/`;
- `flagged_in_first_draft`: the sentence or sentences the checker flagged in the first draft (separated by `||`);
- `final_section`: the section as it stands in the final report.

The facts the model had for each scene are at the top of that scene's `run_log.txt` ("C4's damage facts"). Remember: every count and percentage there is a share of the **buildings** (or damage patches), not of the photo's area.

## What to do, for each row
1. Read the flagged sentence(s), then the final section.
2. Type one label in the `YOUR_LABEL` column:
   - **fixed:** the problem in the flagged sentence is gone, and the section still says what it should;
   - **still_wrong:** the section still says something the system can't back up, or something false;
   - **lost_or_changed_meaning:** the rewrite dropped something important, or changed a fact. Example: a percentage of buildings written as a percentage of the area.
3. Write one short line in `YOUR_NOTE`: why.

## What to send back
The filled CSV, saved in this folder as `sections_to_read_<your name>.csv`, and a message to Abrar.

## What happens next
This is reported beside the result, not a pass/fail rule. It shows how often a rewrite is right in a way the automatic checks can't see.
