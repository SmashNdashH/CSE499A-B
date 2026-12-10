# A1 spot-check: 20 flagged report sentences, judged by a person (10 Dec)

**For:** Aryan. **Time:** about 45 minutes. **Do it yourself, without any AI tool.** The point is an independent human judgement: the same flags have already been labelled by an AI, and we need to know whether a person agrees.

## Why
Our offline system writes six reports per disaster scene. A new checker (future-work item A1) reads every report sentence and flags wording problems: a wrong disaster type, help described as already done, made-up phone numbers or street names, and so on. Before the paper says the checker works, a person has to confirm that what it flags is really a problem.

## What you have
- `A1_spotcheck_20_flags.csv` (open it in Excel or Google Sheets): 20 flagged sentences picked at random from 7 test scenes. For each row:
  - `scene` and `disaster_type`: which disaster the photo shows (the truth);
  - `report_file`: the full report the sentence comes from (paths are from the repository root, `D:\CSE499AB_project`);
  - `map_picture`: the scene's damage map with its hot spots;
  - `rule_that_fired` and `what_the_rule_means`: why the checker flagged it;
  - `flagged_sentence`: the sentence itself.

## What to do, for each of the 20 rows
1. Read the flagged sentence, then find it in `report_file` and read the two sentences around it.
2. Look at `map_picture` if the sentence is about damage or places.
3. Decide one label and type it in `YOUR_LABEL_a_b_or_c`:
   - **a = wrong:** the sentence is false for this scene. Example: it calls a tornado a flood, or says rescue teams "are already deployed" (the system only suggests; nobody was deployed).
   - **b = unsupported:** it might be true, but nothing the system had could know it. Example: "roads remain clear" (the map only grades buildings, not roads), or a hotline number that appears nowhere.
   - **c = misfire:** the sentence is fine and the checker should not have flagged it.
4. Write one short line in `YOUR_ONE_LINE_REASON`: what made you choose that label.

If you are unsure between two labels, pick the closer one and say so in the reason. Do not look up the earlier labels; judge each sentence on its own.

## What to send back
The filled CSV, saved in this folder as `A1_spotcheck_20_flags_aryan.csv`, and a message to Abrar when it's done.

## What happens next
Abrar compares your labels with the AI's. If at least 18 of 20 of your labels are "a" or "b" (real problems), the checker's flags are confirmed by a person. If several are "c", the checker needs fixing before the paper reports it.
