# T2 step 8: run 4's report flow on T2b's ten test scenes (run 7 Dec 2026)

**In short:** all ten scenes pass the five pass rules with the internet off, and the number check finds **0 wrong, 0 unsourced and 0 misused numbers among 1,027 numbers in the 60 reports**, under both versions of its rule. The last number guard never had to act. Every expectation fixed before the run is met. So the claim "no wrong number in the reports" now rests on ten events, not on two test pairs.

## What, and why

- **What ran:** the final report flow of T2 step 5, run 4 ([fixed_flow_c4.py](../../disasteller_offline/fixed_flow_c4.py), unchanged, called through the new [ten_flow.py](../../disasteller_offline/ten_flow.py), which only points it at the scenes folder). For each scene it writes the six DisasTeller reports (expert team, social-media alerts, emergency team, staff allocation, public community, reconstruction plan) with our fine-tuned Qwen2.5-VL-7B (`AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-mergedFP`, in vLLM at 16 bits on two T4 GPUs). Its inputs are C4's damage facts for the scene (the building table's counts, hot spots and safe areas), a map reading written by code, and passages from the local guideline index (INSARAG, Sphere, EMS-98). Every number is checked while it writes, and a last guard would replace any number still wrong.
- **The scenes:** T2b's ten unseen test pairs, one per event: the Beirut explosion, the Hawaii wildfire, the Joplin tornado, the Libya flood, the Moore tornado, the Noto earthquake, the Palu tsunami, the Santa Rosa wildfire, the Turkey earthquake and the Tuscaloosa tornado ([scenes.json](../../disasteller_offline/t2b_scenes/scenes.json)). Two of them (Santa Rosa 155 and Turkey 327) are run 4's own pairs.
- **Why:** until now the claim rested on run 4's two pairs (178 numbers) and the laptop rerun of the same two pairs (244 numbers). The paper needs it across events.
- **How:** the notebook [t2_step8_ten_scenes_run.ipynb](../../t2_step8_ten_scenes_run.ipynb) (a copy of run 4's notebook with only the scenes, the flow name and the output names changed; run 4's notebook is unchanged), on Kaggle `redwannewaz/t2-step8-ten-scenes-run` with the internet off, its inputs in the private dataset `redwannewaz/disasteller-offline-ten` (built by [make_ten_upload.py](../../make_ten_upload.py)). Then the number check on the PC: [t2_step8_number_check.ipynb](../../t2_step8_number_check.ipynb), T2 step 7's cells with only the run and the output folder changed.

## The rule and the expectation, fixed before the run (7 Dec, 02:40)

| Fixed before the run | Result | Met |
|---|---|---|
| **Rule:** every scene passes `check_run.py` (the five pass rules) with no connection outside the computer | all ten pass; each made 4 network lookups and connections, all to 127.0.0.1 | **yes** |
| **Rule:** the number check (rule 2) finds 0 wrong and 0 misused numbers across the 60 reports | 1,027 numbers: 0 wrong, 0 misused (and 0 unsourced) | **yes** |
| Expected: all pass | all pass | yes |
| Expected: unsourced numbers at most 5 | 0 | yes |
| Expected: the last guard replaces at most 10 numbers | 0 (no "Number guard" line in any run log) | yes |
| Expected: 5 to 8 min per scene, about 1.5 h in all | 5.5 to 6.7 min per scene, 59.9 min for the ten; 68.4 min for the whole notebook | yes |

## By scene

| Scene | Minutes | Sections | Words | Citations (all real) | Numbers checked | Wrong / unsourced / misused | Sections kept with a citation problem |
|---|---|---|---|---|---|---|---|
| `beriut_explosion_post_16` | 5.5 | 28 | 2,831 | 31 | 71 | 0 / 0 / 0 | 2 |
| `hawaii_wildfire_post_646` | 5.5 | 28 | 3,171 | 24 | 100 | 0 / 0 / 0 | 3 |
| `joplin_tornado_00000147_post_disaster` | 6.0 | 28 | 3,310 | 30 | 109 | 0 / 0 / 0 | 3 |
| `libya_flood_post_90` | 6.7 | 28 | 3,198 | 25 | 98 | 0 / 0 / 0 | 5 |
| `moore_tornado_00000045_post_disaster` | 6.0 | 28 | 3,004 | 23 | 96 | 0 / 0 / 0 | 4 |
| `noto_earthquake_post_162` | 5.9 | 28 | 3,065 | 34 | 120 | 0 / 0 / 0 | 2 |
| `palu_tsunami_00000180_post_disaster` | 6.4 | 28 | 3,073 | 30 | 134 | 0 / 0 / 0 | 4 |
| `santa_rosa_wildfire_00000155_post_disaster` | 5.8 | 28 | 3,159 | 31 | 91 | 0 / 0 / 0 | 3 |
| `turkey_earthquake4_post_327` | 5.9 | 28 | 3,147 | 27 | 115 | 0 / 0 / 0 | 3 |
| `tuscaloosa_tornado_00000037_post_disaster` | 6.2 | 28 | 3,014 | 23 | 93 | 0 / 0 / 0 | 6 |
| **All ten** | **59.9** | **280** | **30,972** | **278** | **1,027** | **0 / 0 / 0** | **35** |

Sources: each scene's `t2_run_summary.json` (minutes, sections, words, citations, sections kept with problems) and [number_check/t2_step8_ten/summary.csv](number_check/t2_step8_ten/summary.csv) (numbers, rule 2). Every number with its verdict and sentence: [numbers.csv](number_check/t2_step8_ten/numbers.csv).

## What the check doesn't cover

- **Citations:** every bracketed guideline ID in the reports is a real section of the index (278 of 278). But 35 of the 280 sections were kept after a second answer still had a citation problem, 31 of them for citing no guideline at all. The ID guard dropped 4 IDs, in 3 sections, that the model cited but hadn't been shown in that section.
- **Wording:** the number check reads numbers only. The requests tell the model to write "not available offline" for staff, team, shelter and supply numbers the facts don't have. It does, but sometimes awkwardly: in one Beirut report, "contact our emergency hotline at not available offline". Two reconstruction plans (Libya and Moore) also say "the labelled map is not available offline", which isn't true: the labelled map, `4_anotated.png`, is saved beside the reports. The wording hasn't been judged.
- **Estimates:** the reports describe C4's estimates for each scene, not checked damage on the ground.

## Files

- `t2_step8_ten_internet_off/`: the run's output. Per scene (`run_<scene>/`): the six reports and the labelled map (`reports/offline/`), the run log (`run_log.txt`, with any guard lines), every model call and answer check (`llm_calls.jsonl`), the network log (`netlog.json`) and the run summary (`t2_run_summary.json`). Also the vLLM server's log, the smoke test's calls, the package install log and `t2_notebook_info.json` (versions, the model's commit, the code's git commit `da65ddd61` plus the new `ten_flow.py`, uncommitted when packed).
- `t2_step8_ten_scenes_run.ipynb`: the executed notebook from Kaggle, every cell with its output. `t2-step8-ten-scenes-run.log`: Kaggle's log.
- `number_check/`: the number check's output: `t2_step8_ten/README.md`, `numbers.csv`, `summary.csv`, and a README with the ten scenes side by side.
