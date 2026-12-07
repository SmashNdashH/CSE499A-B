# Task A3 plan: R9 fine-tuned on RescueNet with a split by area ("unseen ground")

**Owner:** Tamanna.

**Why:** A2 passed both bars, but A2-3 found that 449 of RescueNet's 450 test photos show ground that training or validation photos also show, 421 of them completely ([A2 README, section A2-3](TaskA2_FineTune_README.md)). So A2 shows adaptation to the drone camera and scale on seen ground. On 3 Dec Abrar asked for a split by area, so the drone result can say "unseen ground".

**Status:** **approved by Abrar (with 1-epoch smoke test added). Completed 3-6 Dec 2026: A3 PASSES both bars on unseen ground** (436 held-out north-west photos, 0 overlap with train or validation; TTA building IoU [0.5343](results/TaskA3-RescueNet-area/scores.csv) vs bar 0.47, destroyed IoU [0.4115](results/TaskA3-RescueNet-area/scores.csv) vs bar 0.23, mIoU 0.5246; vs R9 zero-shot 0.2401 / 0.1481 and A2 seen ground 0.6546 / 0.5400). See [TaskA3_AreaSplit_README.md](TaskA3_AreaSplit_README.md). **7 Dec: a second seed (7) misses the building bar ([0.3851](results/TaskA3s7-RescueNet-area/scores.csv)), because the epoch rule kept epoch 1 of 40, so the pass holds for one of two seeds** ([README, "A3 with seed 7"](TaskA3_AreaSplit_README.md#a3-with-seed-7-7-dec)). The pre-run expectation below stays untouched as written.

**Target:** the result by Fri 4 Dec night (the paper's numbers close on Sun 6 Dec).

## 1. The held-out area: the north-west end of Mexico Beach

- **Where the photos are:** all 4,494 RescueNet photos lie in one band about 4.8 km long along the coast at Mexico Beach, running north-west to south-east, plus a small cluster further south-east.
- **The rule:** each photo's centre (its EXIF GPS position) is measured along the band. The measure is metres from 29.9457° N, 85.4126° W (about the photos' mean position) in the direction of bearing 302°, north-west along the band.
- **Test:** every photo whose centre lies **at least 1,394 m north-west** of that point. That is **436 photos**: 347 from RescueNet's own train split, 43 from its validation split and 46 from its test split.
  - The boundary falls between two photos, at least 2 m from each, so rounding can't move a photo across it.
- **Why this end:**
  - An end of the band needs a gap on one side only.
  - The north-west end holds enough destroyed buildings for destroyed IoU to mean something: **174 of its 436 photos hold a destroyed building**, and it holds 29% of all destroyed pixels in RescueNet.
  - The south-east end holds far fewer, so it becomes validation (section 3).
  - To choose, I looked only at photo positions and the masks' pixel counts per value, never at any model's output.
- **The held-out area is the hardest-hit part of the town.** Its photos hold a destroyed building 40% of the time; the training zone's photos 19%. So it isn't a typical part of the town, and the README will say so.

| Zone | Photos | Holding a building with no / minor / major damage / total destruction | Share of RescueNet's destroyed pixels |
|---|---|---|---|
| Test (north-west end) | 436 | 102 / 118 / 76 / **174** | 29% |
| Train (between) | 3,513 | 1,514 / 1,317 / 937 / 672 | 67% |
| Validation (south-east end) | 425 | 246 / 238 / 140 / 44 | 3% |
| Dropped in the two gaps | 120 | 40 / 38 / 35 / 15 | 1% |

I counted these on my PC from each photo's header and its mask's pixel counts, read straight from RescueNet's figshare zips. Only the numbers were kept, and they are deleted after A3-0. A3-0 recomputes everything on Kaggle and stops if a zone's size differs from this table by more than 5 photos.

## 2. The gap: 0 test photos overlap any training or validation photo

- **The rule:** every training photo whose ground, grown by **10 m** on every side, meets any test photo's ground is dropped.
  - Each photo's ground is the turned rectangle A2-3 used: width and height × GSD, turned to the camera heading.
  - The test is exact, for turned rectangles. The 10 m margin covers GPS error of a few metres.
  - This drops 45 photos on the test side.
- **Abrar's check, with A2-3's own overlap code:**
  - 0 of the 436 test photos overlap any training or validation photo;
  - 0 of the 425 validation photos overlap any training photo.
  - A3-0 stops if either count isn't 0.
  - Counted on my PC with the same code, both are 0, and the nearest training or validation photo centre is 71 m from any test photo's centre.

## 3. Validation: from the training side only, with its own gap

- **Validation is the south-east end:** every photo whose centre lies at least 1,180 m south-east of the same point. That is 425 photos, including the small separate area further down the coast.
- It is cut off from training by the same 10 m gap, which drops 75 more photos.
- No validation photo is in the test area or its gap. So the epoch is chosen, like the test, on ground training didn't see.
- **Weak point:** validation holds few destroyed buildings (44 photos), so destroyed IoU on validation will be noisier than A2's.

## 4. The same recipe as A2, and the same epoch choice

- **The notebook is A2-1 word for word**, except:
  - it reads A3-0's zones (3,513 training photos, 425 validation);
  - its output and weights are named A3 (`a3_chosen.pth`, private);
  - there's no smoke test, because A2 measured 1.03 min per epoch on a T4 with the same code.
- **The recipe:** R9's, starting from R9's own weights; crop 128, 40 epochs, seed 42; validation every epoch at 0.5 m with 8-view TTA; time guard 2.5 h.
- **The epoch choice, fixed now:** the epoch with the highest min(building IoU ÷ 0.47, destroyed IoU ÷ 0.23) on validation; ties to the higher mIoU. Epoch 0 (R9 unchanged) is reference only.

## 5. The held-out area, scored once, with the same bars

- **A3-2 scores the chosen epoch once**, on the 436 held-out photos at 0.5 m with TTA, with E5's prediction code. These are A2-2's arrays and code for its 0.5 m rows.
  - A check proves it: A2 on the 46 held-out photos from RescueNet's own test split must reproduce A2-2's counts.
- **The bars are A1's:** building IoU **≥ 0.47** and destroyed IoU **≥ 0.23**.
- **Beside it, deciding nothing,** on the same 436 photos:
  - R9 unchanged, which never saw RescueNet;
  - A2 (epoch 38), which trained on this ground under RescueNet's own split.
  - The gap between A2 and A3 is what having seen the ground is worth.

## 6. My expectation, written before the run

- **A3 passes both bars on the held-out area,** with building IoU **0.55 to 0.72** and destroyed IoU **0.30 to 0.55**.
- **A3 scores below A2 on the same photos**, by 0.02 to 0.10 in building IoU.
- **Destroyed may hold up better than building IoU suggests:** the area is full of destroyed buildings, and destroyed pixels are easier to score where there are many.
- **R9 unchanged** stays near its A1 level (building IoU about 0.3, destroyed IoU about 0.1).

## 7. GPU hours (A3-0 and A3-2 use none)

- **A3-1:** about **0.75 GPU hours**. A2's full run took 45.5 min with 3,595 training and 449 validation photos; A3 has 3,513 and 425.
- The time guard stops training at 2.5 h.
- About 4 of my 5 GPU hours are left before the reset on Sat 5 Dec, 06:00.

## 8. Order of work

1. **A3-0, CPU:** builds and checks the split, then writes the arrays as the private dataset `rescuenet-area`. Notebook: [taska-a3-0-area-split.ipynb](taska-a3-0-area-split.ipynb).
2. **A3-1, GPU, once**, after Abrar's OK. Notebook: [taska-a3-1-finetune-r9-area.ipynb](taska-a3-1-finetune-r9-area.ipynb).
3. **A3-2, CPU, once:** the held-out area scored. Notebook: [taska-a3-2-test-area-once.ipynb](taska-a3-2-test-area-once.ipynb).
4. **README and three lines to Abrar:** the zones, the epoch, the held-out scores against the bars beside A2's and R9's, and the GPU hours.

**Data and licence:** as in A1 and A2. Numbers only: no photo, mask or picture in git or on the website. The weights stay in the private notebook output.
