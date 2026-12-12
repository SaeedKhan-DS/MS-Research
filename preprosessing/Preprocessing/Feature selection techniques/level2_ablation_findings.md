# Level 2 — family ablation findings (1-hour-ahead; chronological validation, development period only)

* Validation folds: 3; usable validation rows per fold: [1141, 1480, 1480]; locked test untouched.
* Full eligible set: mean validation MAE 25.153; seasonal-naive-24 61.499; persistence 60.101.

* **robust_improvement**: autoregressive, trend_inertia
* **negligible_contribution**: cyclical, frequency_domain
* **unstable**: —
* **weak_or_mixed**: calendar, seasonal, smoothing, meteorological
* **removal_improves (not helpful)**: —
* **insufficient_evidence**: —

Interpretation limits: three folds cannot support significance tests; correlated families substitute for each other, so leave-one-family-out understates a family that duplicates information carried by another; benchmark comparisons use paired rows where both predictions exist.