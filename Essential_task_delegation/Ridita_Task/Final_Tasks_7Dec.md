# Final tasks, 7 to 8 Dec 2026

From Abrar. **Owner: Ridita.** Two small tasks before the paper and the website are final. Neither needs a GPU.

## 1. Check the paper's Layer 3 parts against your results (due Mon 7 Dec, 20:00)

- **Why:** the paper reports Layer 3 (generated before-photos) as a negative result. You ran it, so you are the best person to catch a wrong number or a claim that goes further than your results.
- **Read:** the paper, [others/CSE499B_Paper.pdf](../../others/CSE499B_Paper.pdf) (Abrar pushes it today):
  - the abstract's last sentence;
  - section 5, "What Didn't Work", item 3 (still a placeholder today, but it already carries the numbers);
  - table 5's Layer 3 rows.
- **Check every number** against its file:
  - [step3c-ip2p/rule_tests.csv](../Layer3_Task/results/step3c-ip2p/rule_tests.csv) (mIoU 0.3816, the three rule tests);
  - [step3c-scores/set_scores.csv](../Layer3_Task/results/step3c-scores/set_scores.csv) (the picture scores);
  - [Layer3_Task/README.md](../Layer3_Task/README.md) (pix2pix 0.4216, the edited ceiling 0.5334, the bar 0.5604, R9 0.5402, the copied after-photo 0.4046).
- **Check the words too.** Does any sentence claim more than you found? For example, "diffusion can't make before-photos" is more than "this fine-tune failed this rule".
- **Send back** a list, one line per problem: the place (section and sentence, or table row), what it says, what it should say, and the file that shows it. "No problems found" is a fine answer.
- **Don't edit** the paper's files (its `.tex` sources aren't on GitHub). Send the list to Abrar. When section 5's final text is in, Abrar tells you; read that once more.

## 2. Check the website's Bangla (due within a day of getting the file)

- **Why:** the site gets a full Bangla version, and its summary card gets nine more languages (marked as machine-translated). The Bangla has to read naturally to a Bangladeshi field officer, not like a machine translation.
- **What you get:** one file from Abrar with every English line and its Bangla draft side by side.
- **What to do:**
  - fix grammar and wording; keep it plain and short, the way an officer would say it;
  - keep numbers, units, published model names (SAM 3, Qwen2.5-VL, U-Net) and file names exactly as they are; the site no longer uses our run codes (since 7 Dec it says "the hybrid map", "the before-and-after U-Net", "the after-only U-Net"), so translate those plain names;
  - keep the meaning: a model's estimate stays an estimate ("the model estimates", never "found"), and "needs a look" stays a request to check, never an order;
  - mark any line you're unsure about with `?` and a short note.
- **Send back:** the same file with your changes, and how many lines you changed.
