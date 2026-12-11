# D10. How much of our error is the labels'? A human relabelling study

Part of the D-track (11 Dec 2026, the supervisor's question: is the low score the dataset's fault?). No GPU. The reasoning behind it is in [`../../Research_Directions_Beyond_Finetuning.md`](../../Research_Directions_Beyond_Finetuning.md) §9b. Plan: [`../../Future_Work_Implementation_Plan.md`](../../Future_Work_Implementation_Plan.md), section D.

## What
- **The relabelling:** two people, separately and without seeing the dataset's label or any model's answer, grade about 200 buildings as intact, damaged, destroyed or "can't tell". Each building is shown as its before- and after-crop with its outline.
- **The sample:** stratified by event (xBD and the sharper sources, Turkey included) and by the dataset's class, from the 605 clean validation pairs. Validation, so the test pairs stay untouched.
- **Three measurements:**
  1. **Agreement between the two people** (Cohen's kappa): how ambiguous the photos are, per class.
  2. **Agreement of each person, and of their consensus, with the dataset's label:** an estimate of label noise, per class and per event.
  3. **Our final map's grade against the human consensus** where the consensus and the dataset disagree: how much of our "error" is the labels'.

## Why
- We can say what the dataset shapes (the merged "damaged" class, rare and tiny destroyed buildings, a shifted test set, copies; §9b) and what it doesn't (a perfect grader on our outlines reaches 0.604 against our 0.448).
- We can't yet separate label noise from genuine ambiguity. The buildings our graders disagree on are graded right only 58.5% of the time (A3), which mixes both.
- A label error rate is a strong claim, so we measure it before we make it.

## What it improves
- An honest ceiling for the paper, per class.
- A defensible answer to "is it the data?".
- If label noise is large: a cleaned validation subset to choose models on.

## How
1. **Sample** (CPU): a script picks the buildings and makes each pair of crops (the D1a crop rule: the building's box plus 96 px, at 224 px) plus a sheet without labels. Buildings come from SAM 3's outlines that overlap one true building by most of their pixels (`R16c-results/step9/step9/instances_val_step9.csv` and the validation masks).
2. **Instructions:** one page with the grade definitions from the xBD joint damage scale and EMS-98 (passages in `Offline_RAG_KR2/guideline_chunks.jsonl`), and "can't tell" allowed. Follow the A1 spot-check packet's form (`Aryan_Task/A1_wording_spotcheck_10Dec/`): by hand, no AI tools.
3. **Scoring** (CPU): kappa, per-class agreement with the dataset, and our map's agreement with the consensus, with intervals from 10,000 resamples of buildings.

## The rule, fixed before the labels come back
- **Ambiguity:** "the labels are noisy" is claimed only if the consensus disagrees with the dataset on more than 10% of buildings with a 95% interval above 5%.
- **"It's the labels, not us":** claimed only if our map agrees with the human consensus more often than with the dataset on the buildings where the two disagree.

Otherwise, report the numbers without the claim.

## Expectation
- The people agree well on intact and destroyed, and least on damaged, the class the dataset merged.
- Label noise is modest overall, but higher on the sharper, angled photos.

## Cost
About 2 to 3 hours per person for 200 buildings, plus half a day of CPU work. No GPU.

## Status
Planned 11 Dec 2026. Needs two people (Abrar's call: teammates, or the course's lab members).
