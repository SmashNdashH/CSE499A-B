# L2 step 5b: the reinforcement-learning pilot again, the 3B (c) taught to count with no options (SMOKE TEST)

GRPO on 8 training counting questions (2 updates, 0.13 h on one T4); 8 answers per question, the reward fixed before the run. Both models in 4 bits; the fair questions with no options, as in L2 step 4d.

- **Before:** {'exact_pct': 11.11, 'nearest_option_right_pct': 27.78, 'mean_abs_error': 3.19, 'with_a_number_pct': 88.89}
- **After:** {'exact_pct': 11.11, 'nearest_option_right_pct': 27.78, 'mean_abs_error': 3.19, 'with_a_number_pct': 88.89}
- **Blind rule:** 27.78%
- **Test 1** (snapped, beats the blind rule beyond chance): {'only_after_right': 5, 'only_blind_right': 5, 'p': 1.0, 'passes': False}
- **Test 2** (mean error below C4's 3.78): True
- **Passes:** False
- **After against before, snapped:** {'only_after_right': 0, 'only_before_right': 0, 'p': 1.0}; mean error change {'observed': 0.0, 'low_2.5%': 0.0, 'high_97.5%': 0.0}
- **Training answers' mean reward:** first 200 questions 0.275, last 200 0.275

Files: `train_log.csv`, `before.csv`, `after.csv`, `summary.json`.
