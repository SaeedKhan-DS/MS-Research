# Level 4 — CatBoost and consensus findings (1-hour-ahead)

* CatBoost per-fold validation MAE: [27.75, 27.42, 31.29] (iterations [455, 681, 600]).
* Permutation classes: {'unstable': 305, 'negligible': 303, 'consistently_positive': 96}; native classes: {'low': 391, 'unstable': 175, 'consistently_high': 87, 'consistently_top': 51}.
* Consensus decisions: {'EXCLUDE_NO_EVIDENCE': 306, 'INSUFFICIENT_EVIDENCE': 191, 'RETAIN_COMPLEMENTARY': 82, 'CONDITIONAL': 47, 'RETAIN_STRONG': 44, 'EXCLUDE_REDUNDANT': 34}.
* **Retained: 126 features** (no preset count): {'RETAIN_COMPLEMENTARY': 82, 'RETAIN_STRONG': 44}.
* Retained for complementary value rather than top rank: 82.
* Importance is predictive association, not causality; permutation importance of correlated predictors is diluted (grouped and family permutations are reported).