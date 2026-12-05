# Layer 3: can a generated before-photo stand in for a missing one?

*Write-up of 4 Dec 2026, with step 2d's scores for step 3a's pictures added on 5 Dec. Done: steps 0 to 2c, step 2d (the pictures scored without R11), step 3's compressor check, and step 3a (an InstructPix2Pix-style diffusion model: training, its 645 pictures, their scoring by the rule and step 2d's scores). Step 3b, a second diffusion model on a rented GPU, stays on hold (Abrar, 1 Dec): it was to run only if step 3a passed.*

**The answer: no.**
- We trained two generators on our 5,798 training pairs. Neither one's before-photos let R11 beat R9.
  - pix2pix: R11 scores mIoU **0.4216** on the 605 clean validation pairs ([step 2b](results/step2b/README.md)).
  - An InstructPix2Pix-style diffusion model, fine-tuned for 10 epochs: R11 scores **0.3816**, even below `copy`, the after-photo itself (0.4046) ([step 3c](results/step3c-ip2p/README.md)).
  - R9, which reads no before-photo at all, scores 0.5402. The bar was 0.5604.
- Even a before-photo that is perfect except at the damaged and destroyed buildings isn't enough. In step 2c, such an edited picture, which is edited, not a real photo, gets R11 0.5334: below the bar, and no better than R9 ([step 2c](results/step2c/README.md)). To pass, a generator would have to draw what those buildings looked like before, and the after-photo doesn't show that.
- The compressor of a diffusion model is not what stands in the way. Real before-photos sent once through the compressor (VAE) of step 3a's model still give R11 0.5755, above the bar ([step 3.0](results/step3-vae/README.md)). Step 3a's own pictures are washed out and smeared instead: further from the real before-photos than the after-photos are, almost everywhere ([its generation](results/step3a-generate/README.md), [its picture scores](results/step3c-scores/README.md)).
- **So the system should stay as it is.** When the before-photo is missing, it runs R9 or says that no before-photo exists. It should never put a generated picture in R11's before-photo slot.

![Step 2a's sample sheet: 12 clean validation pairs. In each group of three: the after-photo, the generated picture (generated, not a photo) and the real before-photo](results/step2a/samples.jpg)

*Step 2a's [`samples.jpg`](results/step2a/samples.jpg). In each group of three, the middle picture, framed in red, is **generated, not a photo**. The generator mostly recolours the after-photo, for example Harvey's brown flood water into green grass. It doesn't rebuild collapsed buildings: Turkey's rubble stays rubble.*

## The question

When a disaster has no before-photo, can a picture generated from the after-photo stand in for it ([the brief](Layer3_Task_Brief.md), section 2)?
- R11, our best damage-map model, reads the before-photo and the after-photo together.
- R9 reads only the after-photo. It is the system's "no before-photo" option today.
- If a generated before-photo let R11 beat R9, the system would gain a "no before-photo" path. It would generate the missing photo, run R11, and say in every output that the before-photo was generated.

## The rule, fixed before any training

From [the brief](Layer3_Task_Brief.md), section 4, written on 17 Nov. R11 runs once over the 645 validation pairs, at full size, with 8-view TTA and E5 step 2's metric code, and the rule is read on the 605 clean ones. A generator passes if all three hold:
1. R11 with the generated before-photo reaches at least R9's mIoU plus half the gap between R9 and R11 with the real before-photo: 0.5402 + (0.5805 − 0.5402) / 2 = **0.5604**;
2. its mIoU minus R9's is above 0 in the middle 95% of 10,000 resamples of the pairs;
3. its mIoU minus `copy`'s is above 0 in the same way. `copy` means R11 given the after-photo copied into its before-photo slot, which is "no generator at all".

Reported beside the rule, deciding nothing: destroyed IoU, building IoU, building precision, Turkey and each event separately, how close the pictures are to the real before-photos (PSNR, SSIM, LPIPS), and step 2d's four scores of the pictures themselves.

## The result

**The rule's three tests,** on the 605 clean pairs (steps [1](results/step1/rule_tests.csv), [2b](results/step2b/rule_tests.csv), [2c](results/step2c/rule_tests.csv), [3.0](results/step3-vae/rule_tests.csv) and [3c](results/step3c-ip2p/rule_tests.csv)):

| R11's before-photo | mIoU | 1. Reaches 0.5604 | 2. Minus R9 (middle 95%) | 3. Minus `copy` (middle 95%) | Passes |
|---|---|---|---|---|---|
| the real one (the reference) | 0.5805 | yes | +0.0403 (0.0154 to 0.0632) | +0.1760 (0.1457 to 0.2087) | yes, as the reference |
| the real one, sent once through step 3a's VAE (step 3.0); rebuilt by the VAE, not a real photo | 0.5755 | yes | +0.0353 (+0.0108 to +0.0574) | +0.1709 (+0.1413 to +0.2030) | not judged: it is not a generator |
| edited (step 2c): the real one, except at the truly damaged and destroyed buildings; edited, not a real photo | 0.5334 | no | −0.0068 (−0.0282 to +0.0137) | +0.1289 (+0.1059 to +0.1516) | not judged: it is not a generator |
| **generated by pix2pix (step 2a)** | **0.4216** | **no** | **−0.1186 (−0.1328 to −0.1025)** | **+0.0170 (+0.0001 to +0.0359)** | **no** |
| **generated by the InstructPix2Pix-style model (step 3a)** | **0.3816** | **no** | **−0.1586 (−0.1773 to −0.1386)** | **−0.0230 (−0.0422 to −0.0009)** | **no** |
| `copy`: the after-photo | 0.4046 | no | −0.1356 (−0.1552 to −0.1146) | (itself) | no |
| `gray`: a flat picture | 0.2464 | no | −0.2938 (−0.3130 to −0.2743) | −0.1582 (−0.1729 to −0.1441) | no |

R9, with no before-photo, scores 0.5402. pix2pix covers about a tenth of the distance from `copy` to the real before-photo (0.0170 of 0.1760), and stays 0.1388 below the bar. The InstructPix2Pix-style model falls below `copy` itself, 0.1788 below the bar.

**Beside the rule,** on the same pairs, with 8-view TTA (steps [1](results/step1/scores.csv), [2b](results/step2b/scores.csv), [2c](results/step2c/scores.csv), [3.0](results/step3-vae/scores.csv) and [3c](results/step3c-ip2p/scores.csv)):

| Run | mIoU | Destroyed IoU | Building IoU | Building precision |
|---|---|---|---|---|
| R11, real before-photo | 0.5805 | 0.2692 | 0.7429 | 0.8347 |
| R11, the real one through the VAE (step 3.0) | 0.5755 | 0.2661 | 0.7347 | 0.8243 |
| R11, edited (step 2c) | 0.5334 | 0.1440 | 0.7308 | 0.8329 |
| R11, generated by pix2pix | 0.4216 | 0.1029 | 0.4343 | 0.6851 |
| R11, generated by step 3a | 0.3816 | 0.0927 | 0.3316 | 0.6530 |
| R11, `copy` | 0.4046 | 0.0431 | 0.5040 | 0.6781 |
| R11, `gray` | 0.2464 | 0.0020 | 0.0390 | 0.8844 |
| R9 | 0.5402 | 0.2874 | 0.5905 | 0.6686 |

- **Turkey:** R11 finds no destroyed buildings there with any before-photo, including the real one (destroyed IoU 0.0000; R9 0.2577). So no generator can help R11 on Turkey. Its Turkey mIoU is 0.2608 with pix2pix's pictures and 0.2221 with step 3a's, both below `copy`'s 0.2729 ([step 2b](results/step2b/README.md), [step 3c](results/step3c-ip2p/README.md)).
- **By event:** in the 12 events with at least 20 clean pairs, pix2pix's pictures beat `copy` in 9 and step 3a's in 5; neither reaches R9 in any.
- **With step 3a's pictures, R11 finds far fewer buildings:** intact IoU 0.3046, against 0.4674 with `copy` and 0.4082 with pix2pix's pictures.
- **How close the pictures are to the real before-photos,** means over the 605 clean pairs ([step 2a](results/step2a/similarity.csv), [step 3a](results/step3a-generate/similarity.csv)):

  | Picture | PSNR (higher is closer) | SSIM | LPIPS (lower is closer) |
  |---|---|---|---|
  | `copy`, the after-photo | 18.24 | 0.4588 | 0.4620 |
  | pix2pix | 19.23 | 0.4588 | 0.4586 |
  | Step 3a | 15.68 | 0.4030 | 0.5773 |

## The pictures themselves, scored without R11 (step 2d)

Abrar asked on 29 Nov how the pictures could be scored without our own model. Step 2d compares each picture with the real before-photo of its pair in four ways. It decides nothing ([step 2d](results/step2d/README.md)). On the 605 clean pairs:
- **pix2pix changes the colours mostly where nothing changed.** By L1, it gets 16% of the way from the after-photo to the real before-photo away from the damage, but only 6% at the damaged and destroyed buildings. A plain blur of the after-photo gets 5% there, as much as pix2pix.
- **By LPIPS, which compares how pictures look,** pix2pix is slightly worse than the after-photo itself at the damage (share recovered −0.044).
- **As a set, its pictures look less like real photos than the after-photos do:** KID 0.026 against 0.003. Yet they have the real photos' amount of fine detail, so it is a different texture, not more of it.
- **One of the four scores can't tell restoring from blurring:** at the damaged buildings, a blur changes the after-photo as much as the real before-photo does (an AUC of 0.615 against 0.616).
- **Step 3a's pictures, scored the same way, are worse than pix2pix's on every score** ([step 3c's picture scores](results/step3c-scores/README.md)):
  - by L1, away from the damage they are much further from the real before-photo than the after-photo is (share recovered −0.45), and at the damage about as far (−0.03);
  - by LPIPS, they are worse than the after-photo everywhere (−0.19 at the damage);
  - they change damaged buildings no more than intact ones: AUC 0.51, against 0.61 to 0.62 for the real photo, the blur and pix2pix;
  - as a set, they look less like real photos than pix2pix's pictures: KID 0.037 against 0.026;
  - they are not blurred: A4 gives them about three times the real photo's share of fine detail. They are washed out, with their shapes smeared.

## Each step

| Step | What it did | Result | README |
|---|---|---|---|
| 0. The pairs and the checks | Rebuilt the 6,443 pairs and the D4 split, and compared photos by content in all four combinations | 5,798 training and 645 validation pairs, 605 clean. Only E5's 40 leaked pairs share a photo; nothing new leaks. All seven checks passed | [step 0](results/step0/README.md) |
| 1. The baselines | R11 and R9 as in E5 step 2, with the real, `copy` and `gray` before-photos | E5 step 2 reproduced to the 4th decimal, so the bar stays 0.5604. A before-photo without information is worse than none: `copy` 0.4046 and `gray` 0.2464, both below R9 | [step 1](results/step1/README.md) |
| 2a. The pix2pix generator | Trained on the 5,798 training pairs only, 125 epochs in two Kaggle sessions (12.5 hours of training); then generated the 645 validation before-photos | All six checks passed. The pictures are closer than `copy` by PSNR, and about the same by SSIM and LPIPS | [step 2a](results/step2a/README.md) |
| 2b. The rule | Step 1's notebook again, with the generated pictures in R11's before-photo slot | R11 0.4216: fails tests 1 and 2, passes test 3 by the smallest margin. Real, `copy` and R9 reproduce step 1 to the pixel. All five checks passed | [step 2b](results/step2b/README.md) |
| 2c. The ceiling test (extra, deciding nothing) | Step 2b's notebook, with an edited before-photo (edited, not a real photo): the real one, except that the truly damaged and destroyed pixels come from the lined-up after-photo | R11 0.5334: 0.0270 below the bar, and no better than R9. Real, `copy` and R9 reproduce step 2b to the pixel. All nine checks passed | [step 2c](results/step2c/README.md) |
| 2d. The pictures scored without R11 (extra, deciding nothing) | Four scores of each picture against the real before-photo: closeness per region, change at the right buildings, realism as a set (KID) and fine detail | pix2pix recovers colour mostly away from the damage, and looks less photo-like than the after-photos. All seven checks passed | [step 2d](results/step2d/README.md) |
| 3.0. The compressor check (a stop rule for step 3) | R11 with the real before-photos after one round trip through the VAE of `timbrooks/instruct-pix2pix`. Below 0.5604, step 3 would have stopped | R11 0.5755, above the bar: the VAE costs only 0.0050, so step 3a could start. All nine checks passed | [step 3.0](results/step3-vae/README.md) |
| 3a. An InstructPix2Pix-style diffusion model | Fine-tuned from `timbrooks/instruct-pix2pix` on the 5,798 training pairs only, 512-px crops, one fixed instruction, 10 epochs (57,980 pairs) in two Kaggle sessions (772 minutes of training); then the 645 validation before-photos, 20 steps without guidance | Every check passed in every run. The pictures are washed out and smeared: PSNR 15.68 against `copy`'s 18.24 | [step 3a](results/step3a/README.md), [its generation](results/step3a-generate/README.md) |
| 3b. A second diffusion model, on a rented GPU | FLUX 3 Image Klein Base (released 15 Oct 2026) with a LoRA, planned for a rented 48 GB GPU (CraftX), with its own compressor check first | **On hold** (Abrar, 1 Dec): it was to run only if step 3a passed. Its script is built and tested on the PC | [plan, section 6](plan-picture-scores-and-step3.md) |
| 3c. The rule for step 3a | Step 2b's notebook, with step 3a's pictures in R11's before-photo slot | R11 0.3816: fails all three tests, even the one against `copy`. Real, `copy` and R9 reproduce step 2b to the pixel. All five checks passed | [step 3c](results/step3c-ip2p/README.md) |
| 3c, picture scores (extra, deciding nothing) | Step 2d's notebook, with step 3a's pictures as a fifth picture | Further from the real before-photo than `copy` almost everywhere; no more change at damaged than at intact buildings (AUC 0.51); less photo-like than pix2pix (KID 0.037). Step 2d's numbers came back exactly. All seven checks passed | [step 3c, picture scores](results/step3c-scores/README.md) |
| 4. SAM 3 on generated before-photos | A stretch | Not run | |
| 5. Once on the 2,007 test pairs | Only for a generator that passes on validation | Not run: no generator passed on validation | |

## What the system should do

**Stay as it is.** When a disaster has no before-photo:
- run R9, which reads only the after-photo, or say plainly that no before-photo exists;
- never fill R11's before-photo slot with a generated, copied or flat picture. With each of them, R11 scores below R9 (pix2pix 0.4216, `copy` 0.4046, step 3a's diffusion model 0.3816 and `gray` 0.2464, against 0.5402);
- add no "generated before-photo" path to the website, the reports or the building counts.

This is the outcome the brief describes as evidence for the current design (section 2): the system says "no before-photo" instead of guessing.

## Why it fails, and what this doesn't rule out

**Why, most likely:**
- An after-photo holds no information about what a destroyed building looked like. This was the reason written down before the run, and the samples show it: the generator restyles the rubble.
- Step 2c measured how much that matters ([step 2c](results/step2c/README.md)).
  - It gave R11 an edited before-photo, which is edited, not a real photo: the real before-photo everywhere except at the truly damaged and destroyed buildings, which show the after-photo.
  - R11 then scored 0.5334: 0.0270 below the bar, and no better than R9 (−0.0068, middle 95% −0.0282 to +0.0137).
  - So R11's lead over R9 comes from seeing those buildings as they were before the disaster. The whole loss is in the damaged and destroyed classes: IoU 0.3362 and 0.1440, against 0.3963 and 0.2692 with the real before-photo.
- pix2pix mostly changes colour, and mostly where nothing changed (step 2d). R11 even finds fewer buildings with its pictures than with `copy`: building IoU 0.4343 against 0.5040 ([step 2b](results/step2b/README.md)).
- It is not the diffusion model's compressor: the real before-photos, compressed and rebuilt by its VAE, still give R11 0.5755 (step 3.0). The diffusion model's own pictures lost the scene instead: washed-out colours, smeared buildings, water turned beige ([step 3a](results/step3a/README.md)). They change damaged buildings no more than intact ones (AUC 0.51; [step 3c's picture scores](results/step3c-scores/README.md)). With them R11 finds even fewer buildings than with the after-photo (building IoU 0.3316 against 0.5040).

**What it doesn't rule out:**
- **Two generators were tried:** pix2pix (125 epochs) and an InstructPix2Pix-style diffusion model (10 epochs). A newer and larger editing model (step 3b, FLUX 3 Image Klein) is built but on hold, and DiffusionSat, a diffusion model trained on satellite photos, was not tried (it needs several A100 GPUs).
- **The diffusion model's pictures were made one way only:** 20 Euler steps, no guidance, as fixed before the run. More steps or guidance might give more photo-like pictures; that was not tested, because the rule allows one judged run per generator.
- **pix2pix's length:** with the true time per epoch, the brief's rule would have allowed about 200 epochs. But its L1 loss had nearly stopped falling (0.1678 at epoch 100, 0.1649 at 125; [step 2a](results/step2a/README.md)).
- **The pairs weren't aligned first.** 52% of our pairs are shifted by more than 2 px between the two photos, which blurs an L1-trained output ([step 2a](results/step2a/README.md)).
- **The test pairs weren't used,** by the rule: they are only for a generator that passes on validation.

## How the work kept the brief's rules

- Each generator trained only on step 0's training pairs, checked by name, by path and by pixel hash ([step 2a](results/step2a/README.md), check 2; step 3a's check 2).
- No test pair was used, and nothing was tuned on them.
- The rule was fixed in the brief before any training. Each run's expectation was written in its notebook's first cell before the run, and is quoted in its README. Step 3's stop rule was fixed in the [plan](plan-picture-scores-and-step3.md) before its compressor check was built.
- One evaluation throughout: step 1 reproduced E5 step 2, and steps 2b, 2c, 3.0 and 3c reproduced step 1 to the pixel. Step 3c's picture scores gave step 2d's numbers again, exactly.
- Every generated picture is labelled "generated, not a photo", every edited picture of step 2c "edited, not a real photo", and every picture of step 3.0 "rebuilt by the VAE, not a real photo".
- Seed 42 everywhere, and the library versions are in each README.
- Step 3a's smoke test and session 1 were pushed to GitHub (executed notebooks and logs, no weights) before session 2 started, as Abrar asked on 1 Dec. Each generator was saved, and its pictures made, before a separate notebook scored them.
- **GPU time,** on Ridita's Kaggle account, counted from each notebook's configuration cell on: about 37.9 hours, against the brief's estimate of 30–50. Four smoke tests' times were not recorded (steps 2d, 3a's generation, 3c and 3c's picture scores); the others took 8 to 27 minutes each.
  - Step 0 ran on the CPU only.
  - Step 1: 23.6 + 51.9 min ([smoke test](results/step1/smoke-test/summary.json), [full run](results/step1/summary.json)).
  - Step 2a: 7.9 + 642.4 + 137.3 min ([smoke test](results/step2a/smoke-test/summary.json), [session 1](results/step2a/session-1/summary.json), [session 2](results/step2a/summary.json)).
  - Step 2b: 26.3 min (the smoke run's printout) + 49.0 min ([full run](results/step2b/summary.json)).
  - Step 2c: 27.2 + 47.8 min ([smoke test](results/step2c/smoke-test/summary.json), [full run](results/step2c/summary.json)).
  - Step 2d: 35.5 min for the full run ([summary](results/step2d/summary.json)); its smoke test's time was not recorded.
  - Step 3.0: 27.2 min (the smoke run's printout) + 122.5 min ([full run](results/step3-vae/summary.json)).
  - Step 3a: 12.0 + 635.9 + 160.2 min ([smoke test](results/step3a/smoke-test/summary.json), [session 1](results/step3a/session-1/summary.json), [session 2](results/step3a/summary.json)), then 176.3 min for its 645 pictures ([generation](results/step3a-generate/summary.json)).
  - Step 3c: 51.3 min for the full run ([summary](results/step3c-ip2p/summary.json)).
  - Step 3c's picture scores: 38.7 min for the full run ([summary](results/step3c-scores/summary.json)).

## Notebooks and results

| Step | Notebook, saved with its run's outputs | Results |
|---|---|---|
| 0 | [`layer3-step0-pairs-and-checks.ipynb`](layer3-step0-pairs-and-checks.ipynb) | [`results/step0/`](results/step0/) |
| 1 | [`layer3-step1-baselines.ipynb`](layer3-step1-baselines.ipynb) | [`results/step1/`](results/step1/) |
| 2a | [`layer3-step2a-pix2pix-train.ipynb`](layer3-step2a-pix2pix-train.ipynb) | [`results/step2a/`](results/step2a/) |
| 2b | [`layer3-step2b-pix2pix-scores.ipynb`](layer3-step2b-pix2pix-scores.ipynb) | [`results/step2b/`](results/step2b/) |
| 2c | [`layer3-step2c-ceiling-test.ipynb`](layer3-step2c-ceiling-test.ipynb) | [`results/step2c/`](results/step2c/) |
| 2d | [`layer3-step2d-picture-scores.ipynb`](layer3-step2d-picture-scores.ipynb) | [`results/step2d/`](results/step2d/) |
| 3.0 | [`layer3-step3-vae-check.ipynb`](layer3-step3-vae-check.ipynb) | [`results/step3-vae/`](results/step3-vae/) |
| 3a | [`layer3-step3a-ip2p-train.ipynb`](layer3-step3a-ip2p-train.ipynb) (the smoke test's and session 1's runs are in their results folders) | [`results/step3a/`](results/step3a/) |
| 3a, generation | [`layer3-step3a-ip2p-generate.ipynb`](layer3-step3a-ip2p-generate.ipynb) | [`results/step3a-generate/`](results/step3a-generate/) |
| 3c | [`layer3-step3c-r11-scores.ipynb`](layer3-step3c-r11-scores.ipynb) | [`results/step3c-ip2p/`](results/step3c-ip2p/) |
| 3c, picture scores | [`layer3-step3c-picture-scores.ipynb`](layer3-step3c-picture-scores.ipynb) | [`results/step3c-scores/`](results/step3c-scores/) |
| 3b (built, not run) | [`layer3_step3b_flux3_klein.py`](layer3_step3b_flux3_klein.py), [`layer3-step3b-compressor-check.ipynb`](layer3-step3b-compressor-check.ipynb) | |

The 645 pictures of each generator and its checkpoints stay on Kaggle, in the outputs of its notebooks ([step 2a](results/step2a/README.md), "Files"). Step 2c's edited pictures and step 3.0's VAE pictures were not kept: their notebooks make them again from the dataset.
