# Level 3 — Elastic Net findings (1-hour-ahead)

* Folds: 3; per-fold validation MAE: [21.27, 23.01, 30.87]; features selected per fold: [50, 70, 155] of 704.
* Hyper-parameters per fold (alpha, l1_ratio): [(0.00173, 1.0), (0.00126, 1.0), (0.00049, 1.0)].
* Features selected in all 3 folds: 42; in ≥2 folds: 66; in exactly 1: 101; final development refit selected 201.
* Sign-consistent among features selected in ≥2 folds: 66 of 66.
* Caveat: correlated features substitute for one another, so selection frequency of an individual feature understates its family's information; the accuracy-sparsity plot is based on inner (training-only) validation, not on the validation fold.
* Convergence warnings recorded: 0.