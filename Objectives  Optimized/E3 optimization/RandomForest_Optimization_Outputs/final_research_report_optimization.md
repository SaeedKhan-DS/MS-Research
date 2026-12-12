# Optimisation of the IESCO Quantile Regression Forest (1-hour-ahead) — run 20261203T052808
All numbers below were measured by this notebook run; nothing is typed by hand. Target: locked-test P50 MAE <= 40.

## 1. Result in one paragraph
Original QRF locked-test P50 MAE **47.913**; best validated configuration (**E6 = Optimized QRF (E3, anchored)**) **44.627** (+6.86 % change, RMSE 68.114 -> 65.515, WAPE 2.925 % -> 2.724 %). Target MAE <= 40: **NOT reached** (gap 4.63). Conformal 80 % coverage 0.7993 -> 0.7637; mean interval width 149.2 -> 123.7; Winkler 240.8 -> 232.9.

## 2. Final comparison (locked test, n = 2611; every model scored on the same rows)
| Model | MAE | RMSE | WAPE_pct | coverage_conformal | mean_width_conformal | winkler_conformal | pinball_P10 | pinball_P50 | pinball_P90 |
|---|---|---|---|---|---|---|---|---|---|
| Original QRF (E0) | 47.913 | 68.114 | 2.925 | 0.799 | 149.196 | 240.793 | 12.036 | 23.957 | 12.152 |
| Optimized QRF (E3, anchored) | 44.627 | 65.515 | 2.724 | 0.764 | 123.695 | 232.886 | 12.124 | 22.313 | 11.378 |
| Best Hybrid (E5b LightGBM(L1) residual; NOT adopted by dev rule) | 44.604 | 65.794 | 2.723 | 0.752 | 121.209 | 234.348 | 12.162 | 22.302 | 11.435 |

Paired moving-block bootstrap of the MAE difference (24 h blocks, 2000 reps):
| model_a | model_b | mean_MAE_difference_a_minus_b | ci95_low | ci95_high | b_better_with_95pct |
|---|---|---|---|---|---|
| Original QRF (E0) | Optimized QRF (E3, anchored) | 3.286 | 1.837 | 4.770 | True |
| Original QRF (E0) | Best Hybrid (E5b LightGBM(L1) residual; NOT adopted by dev rule) | 3.309 | 1.846 | 4.832 | True |
| Optimized QRF (E3, anchored) | Best Hybrid (E5b LightGBM(L1) residual; NOT adopted by dev rule) | 0.023 | -0.384 | 0.488 | False |

## 3. Decisions taken on development data only
E1: TPE-selected {"forest": "rf", "anchored": true, "max_depth": null, "min_samples_split": 8, "min_samples_leaf": 3, "max_features": 0.37551111824366074, "bootstrap": false, "criterion": "friedman_mse"}. E2: groups retained ['diff', 'cal']. E3: adopted 'RFE-40' (40 features). E4: not adopted. E5: best corrector E5b LightGBM(L1) residual, adopted by rule = False.

Development ladder (tuning folds 1-2, same validation observations; E1-E4 numbers are selection-optimistic because parameters/features were chosen on these folds):
| experiment | n_features | n_estimators | MAE_fold1 | MAE_fold2 | MAE | pinball_mean | raw_coverage | rel_gain_vs_E0_pct |
|---|---|---|---|---|---|---|---|---|
| E0 | 126 | 300 | 26.888 | 25.377 | 26.035 | 8.933 | 0.922 | 0.000 |
| E1 | 126 | 100 | 25.965 | 23.920 | 24.810 | 8.158 | 0.832 | 4.703 |
| E2 | 132 | 100 | 19.167 | 21.151 | 20.288 | 6.871 | 0.884 | 22.075 |
| E3 | 40 | 100 | 18.810 | 20.877 | 19.977 | 6.792 | 0.879 | 23.267 |
| E4 | 40 | 100 | 19.133 | 21.164 | 20.280 | 6.913 | 0.892 | 22.104 |

Residual study (out-of-fold, final training block): lag-1 residual autocorrelation 0.013, lag-24 -0.003, lag-168 -0.024; max |t| of mean residual by hour 5.73, by weekday 3.26; share under-predicted 0.495.

## 4. Probabilistic forecasting
| Model | coverage_raw | mean_width_raw | winkler_raw | coverage_conformal | mean_width_conformal | winkler_conformal | q_hat |
|---|---|---|---|---|---|---|---|
| Original QRF (E0) | 0.836 | 163.196 | 241.877 | 0.799 | 149.196 | 240.793 | -7.000 |
| Optimized QRF (E3, anchored) | 0.737 | 115.695 | 235.015 | 0.764 | 123.695 | 232.886 | 4.000 |
| Best Hybrid (E5b LightGBM(L1) residual; NOT adopted by dev rule) | 0.730 | 115.695 | 235.968 | 0.752 | 121.209 | 234.348 | 2.757 |
Monthly conformal coverage of the best model on the locked test ranges 0.702 - 0.829 (nominal 0.80): split-conformal gives marginal, not conditional, coverage and assumes exchangeability that autocorrelation and drift can violate.

## 5. Where the remaining error sits (bottleneck diagnostics, measured)
* Persistence MAE on the same rows: 56.175; best model / persistence = 0.794.
* The largest 10 % of hourly errors carry 35.3 % of the total absolute error of the best model.
* MAE in ramp hours (top decile of |demand - persistence|): 135.810 vs overall 44.627; at peak demand (top decile): 41.311.
* MAE by month on the locked test: 2025-03: 34.7, 2025-04: 43.7, 2025-05: 53.9, 2025-06: 41.8.
* Development -> calibration -> locked-test MAE of the optimised model: 19.98 -> 29.57 -> 44.63. A rise across blocks indicates seasonal drift and/or selection optimism rather than a model that is "almost" at target.
Interpretation is limited to these measurements. Candidate explanations to test next (NOT established here): the upstream weather inputs are observed, not forecast, values; no outage / load-shedding / switching indicators; holiday and religious-calendar effects were excluded upstream because their timing was unverified; hourly resolution hides within-hour ramps; no feeder- or grid-station-level disaggregation.

## 6. How the cited studies were used
* Meinshausen (2006): the estimator is unchanged (leaf weights over all training rows; verified against a brute-force implementation). The anchored variant keeps it exact because Q_tau(Y|x) = a(x) + Q_tau(Y - a(x)|x) for an x-measurable a(x).
* He et al. (2020, Applied Energy 262): verified relevant for combining QRF with TPE-based tuning (adopted for E1/E4). Its variational-mode decomposition and 24-step multi-model scheme were NOT adopted: decomposing the series at 1 h horizon needs a causal implementation to avoid look-ahead, and the horizon is one step. The anchored target is a deliberately simple level-removal analogue, not a replication.
* Zhang et al. (2018, Energy): relevance taken from the supplied description (QRF-based probabilistic forecasting with quantile determination); its method was not re-implemented; reliability is addressed here through split-conformal calibration and monthly coverage checks.
* Ogut, Meyers & Boyd (2024): verified relevant for smooth multiperiodic (Fourier) time features and trailing-window inputs; the paper uses linear regression for day-ahead horizons, so only the calendar-feature idea is transferred (group 'cal'), tested by ablation rather than assumed.

## 7. Limitations
Single locked-test period; development comparisons use two folds and are selection-optimistic; the calibration block was also a validation block during Objective 2.1 feature selection; permutation ranking in E3 uses a proxy mean-regression forest; the hybrid is trained on out-of-fold residuals from models fitted on less data than the final model; search budgets (trials/trees) are finite; the unit of Demand(MV) and the timestamp convention are unverified upstream; the original baseline cells and this study share one set of Objective 2.1 artifacts (hash-verified unchanged).

## 8. Outputs
`/content/drive/My Drive/MS Research work/Final Year Research/Proposed forecasting work/Objective 2/RandomForest_Optimization_Outputs` — see `output_manifest_optimization.csv`. Best model `models/best_optimized_qrf.joblib` (+ corrector file), frozen configuration `frozen_optimized_model_and_calibration_config.json`, code `quantile_random_forest_ext.py` (sha256 `617f31854ff19b20…`), comparison `FINAL_comparison_table_locked_test.csv`, figures `figures/FIG1-6`.
