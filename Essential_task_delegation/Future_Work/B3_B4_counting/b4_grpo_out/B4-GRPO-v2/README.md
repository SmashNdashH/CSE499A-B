# L2 step 5b: the reinforcement-learning pilot again, the 3B (c) taught to count with no options

GRPO on 80 training counting questions (11 updates, 0.76 h on one T4); 8 answers per question, the reward fixed before the run. Both models in 4 bits; the fair questions with no options, as in L2 step 4d.

- **Before:** {'exact_pct': 22.58, 'nearest_option_right_pct': 35.56, 'mean_abs_error': 4.2, 'with_a_number_pct': 99.9}
- **After:** {'exact_pct': 23.08, 'nearest_option_right_pct': 33.07, 'mean_abs_error': 4.76, 'with_a_number_pct': 99.9}
- **Blind rule:** 40.91%
- **Test 1** (snapped, beats the blind rule beyond chance): {'only_after_right': 533, 'only_blind_right': 690, 'p': np.float64(7.948585672031027e-06), 'passes': False}
- **Test 2** (exact count accuracy > 22.6%): True
- **Passes:** False
- **After against before, snapped:** {'only_after_right': 49, 'only_before_right': 99, 'p': np.float64(4.829140790433126e-05)}; mean error change {'observed': 0.556, 'low_2.5%': 0.352, 'high_97.5%': 0.747}
- **Training answers' mean reward:** first 200 questions 0.843, last 200 0.843

Files: `train_log.csv`, `before.csv`, `after.csv`, `summary.json`.
