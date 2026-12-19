# Do the cited guidelines support the sentence? 45 report sentences, judged by a person (19 Dec)

**Time:** about 60 to 75 minutes. **Do it yourself, without any AI tool.** We need an independent human judgement.

## Why
Our offline system writes six reports per disaster scene, and its sentences cite guideline passages by ID, for example `[SPHERE-3-p1]` (the Sphere Handbook's standard on living space). A new checker tests whether each cited passage is actually about what its sentence says. Before the paper says the checker works, a person has to judge the same sentences without knowing what the checker decided.

## What you have
`citations_to_label.csv` (open it in Excel or Google Sheets): 45 sentences from the reports of 10 test scenes, in random order. Some were flagged by the checker and some were not; you can't tell which, and that is on purpose. For each row:
- `report_file`: the full report the sentence comes from (paths are from the repository root, `D:\CSE499AB_project`);
- `sentence`: the sentence, as written in the report; a line of IDs on its own is shown joined to the sentence before it;
- `cited_passage`: the ID of the one passage to judge in this row (a sentence that cites several passages can appear more than once, once per passage);
- `passage_text`: that passage's full text.

## What to do, for each row
1. Read the sentence. If it's unclear, open `report_file` and read the sentences around it.
2. Read `passage_text`.
3. Type one label in the `YOUR_LABEL` column:
   - **supports:** the passage is about what the sentence says, so citing it there makes sense. It doesn't have to prove every word. Example: a sentence about "Grade 5, destruction" citing the EMS-98 Grade 5 definition.
   - **does_not_support:** the passage is about something else. Example: a sentence about setting up shelters citing a passage about removing debris, or a sentence about medical staff citing a passage about the ethics of rescue teams.
   - **unsure:** you can't decide; say why in the note.
4. Write one short line in `YOUR_NOTE`: what made you choose that label.

Judge only the one passage named in the row, not the other IDs in the sentence. Please don't open the `results_v1/` folder; it shows which items were flagged.

## What to send back
The filled CSV, saved in this folder as `citations_to_label_<your name>.csv`, and a message to Abrar when it's done.

## What happens next
Abrar compares your labels with what the checker decided. The checker passes if at least 80% of the sentences it flagged are ones you marked does_not_support. The unflagged sentences show how many bad citations it misses.
