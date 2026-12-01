# L2 step 5b: the reinforcement-learning pilot again, the 3B (c) taught to count with no options

GRPO on 935 training counting questions (187 updates, 9.00 h on one T4); 8 answers per question, the reward fixed before the run. Both models in 4 bits; the fair questions with no options, as in L2 step 4d.

- **Before:** {'exact_pct': 22.58, 'nearest_option_right_pct': 35.56, 'mean_abs_error': 4.2, 'with_a_number_pct': 99.9}
- **After:** {'exact_pct': 13.74, 'nearest_option_right_pct': 34.17, 'mean_abs_error': 3.54, 'with_a_number_pct': 99.9}
- **Blind rule:** 40.91%
- **Test 1** (snapped, beats the blind rule beyond chance): {'only_after_right': 400, 'only_blind_right': 535, 'p': np.float64(1.1364707629235922e-05), 'passes': False}
- **Test 2** (mean error below C4's 3.78): True
- **Passes:** False
- **After against before, snapped:** {'only_after_right': 211, 'only_before_right': 239, 'p': np.float64(0.2030400832435889)}; mean error change {'observed': -0.661, 'low_2.5%': -0.858, 'high_97.5%': -0.488}
- **Training answers' mean reward:** first 200 questions 0.4584, last 200 0.5027

Files: `train_log.csv`, `before.csv`, `after.csv`, `summary.json`.
