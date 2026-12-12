# GRU Quantile Regression for 1-Hour-Ahead Load Forecasting (IESCO) — run 20261209T135442
Results below are measured in this run. The GRU is **not** presumed better than LightGBM or the baselines; compare the reported numbers.

## 1. Research objective
Probabilistic one-hour-ahead forecasting (target = demand at forecast origin + 1 h) with three quantile GRUs (P10, P50, P90), split-conformal (CQR) calibration of the nominal 80 % interval, and a fair comparison with the LightGBM quantile model under the identical chronological protocol (*A Unified Explainable and Probabilistic Framework for Short-term Electricity Load Forecasting: A Case Study of IESCO*). No SHAP is run here; GRU weights are not interpreted as feature importance.

## 2. Dataset and feature information
Inputs from `/content/drive/My Drive/MS Research work/Final Year Research/Proposed forecasting work/Objective 2.1/Objective_2_1_Outputs`: `objective_2_1_selected_features_full_rows.parquet` (sha256 `6714e7f21b3479c5…`), `objective_2_1_modeling_eligibility.csv` (`32fe8a77df3b80af…`); all manifest/SHA-256/schema/alignment/target/partition checks: 32 passed, 0 WARN/NOT_PERFORMED (`tables/01_input_validation_checks.csv`). Rows: 17,410; selected predictors: 126 (Objective 2.1 consensus RETAIN set, original order; no new predictors). Rows with any missing predictor: 1,009. Persistence eligible: True (origin-demand predictor(s): ['y__lag1']).

## 3. GRU architecture
Input window (lookback **24 h**, 126 features) → 1 × GRU(64) each followed by Dropout(0.3) → Dense(32, ReLU) → Dense(1) (one model per quantile; pinball loss ρτ(e)=max(τe,(τ−1)e); Adam lr=0.001, clipnorm=1.0, batch 256, epoch cap 30, patience 5). Final epochs (selected by chronological hold-out early stopping, then refit on the full training block): P10=30, P50=30, P90=25.

## 4. Sequence generation and preprocessing
The window of a sample with origin *t* is the 24 consecutive hourly feature rows ending **at** *t* (origins *t−23h … t*); the label is the target of row *t* (= demand at *t+1 h*). Windows containing a gap in the origin grid are invalid. Rows before the training start may serve as feature context, but only training-block labels are used for fitting. Missing predictors: causal forward-fill (≤ 6 h) then training-block median; no backward fill, interpolation or missingness indicators. Standard scaling of predictors and target is fitted on the fold's training block only (unit-tested for future-independence). Mini-batches are shuffled within the training block; chronological partitions are never shuffled. Rows excluded for incomplete windows: final training 0, calibration 0, locked test 0.

## 5. Hyper-parameter tuning (Objective 2.1 folds 1–2 only)
Stage A selects the lookback with the base architecture, stage B the architecture at that lookback. Score = mean pinball loss (P10/P50/P90, original units) on the fold-validation blocks; ties → (lookback, layers, units, dropout) ascending; the locked test and the calibration block play no role.

| rank | stage | lookback | units | layers | dropout | mean_pinball | P10 | P50 | P90 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | B_architecture | 24 | 64 | 1 | 0.3000 | 14.0402 | 9.4261 | 21.6816 | 11.0130 |
| 2 | A_lookback | 24 | 64 | 1 | 0.1000 | 14.4771 | 10.6055 | 20.5527 | 12.2731 |
| 3 | A_lookback | 48 | 64 | 1 | 0.1000 | 14.9823 | 10.2222 | 22.2539 | 12.4709 |
| 4 | B_architecture | 24 | 64 | 2 | 0.1000 | 14.9941 | 9.4756 | 24.3995 | 11.1073 |
| 5 | A_lookback | 72 | 64 | 1 | 0.1000 | 15.3272 | 10.9268 | 23.0392 | 12.0157 |
| 6 | A_lookback | 168 | 64 | 1 | 0.1000 | 15.8821 | 12.2243 | 23.7667 | 11.6554 |
| 7 | B_architecture | 24 | 64 | 2 | 0.3000 | 15.9010 | 10.1404 | 26.4587 | 11.1038 |
| 8 | B_architecture | 24 | 32 | 1 | 0.1000 | 18.1922 | 12.4723 | 27.8723 | 14.2321 |
| 9 | B_architecture | 24 | 32 | 1 | 0.3000 | 18.2752 | 12.2269 | 28.5239 | 14.0747 |
| 10 | B_architecture | 24 | 32 | 2 | 0.3000 | 19.1174 | 12.8998 | 28.4170 | 16.0352 |
| 11 | B_architecture | 24 | 32 | 2 | 0.1000 | 20.4776 | 14.2082 | 29.0855 | 18.1391 |

**Selected:** lookback 24 h, {'units': 64, 'layers': 1, 'dropout': 0.3}; mean tuning pinball 14.040.

## 6. Training, calibration and test periods
| set | first_origin | last_origin | n_rows |
|---|---|---|---|
| tuning folds (2.1 folds [1, 2]) | 2023-08-03 07:00:00 | 2025-01-11 04:00:00 | 23132 |
| final training block | 2023-08-03 07:00:00 | 2025-01-11 03:00:00 | 12306 |
| calibration block | 2025-01-11 05:00:00 | 2025-03-13 20:00:00 | 1480 |
| locked test (eligible) | 2025-03-13 22:00:00 | 2025-06-30 16:00:00 | 2611 |
|   fold 1 train | 2023-08-03 07:00:00 | 2024-09-09 19:00:00 | 9685 |
|   fold 1 validation | 2024-09-09 21:00:00 | 2024-11-10 12:00:00 | 1141 |
|   fold 2 train | 2023-08-03 07:00:00 | 2024-11-10 11:00:00 | 10826 |
|   fold 2 validation | 2024-11-10 13:00:00 | 2025-01-11 04:00:00 | 1480 |

Conformal calibration uses the fold-3 validation block (n = 1480, k = 1185, q̂ = 29.236). Quantile crossing before ordering: calibration 156 rows, test 180 rows (corrected by row-wise sorting; raw and ordered values are saved).

## 7. Locked-test point forecasting (common set, n = 2611 of 2611 evaluated rows)
| model | n | MAE | RMSE | MAPE_pct | WAPE_pct | Bias | R2 |
|---|---|---|---|---|---|---|---|
| GRU_P50 | 2611 | 71.535 | 93.403 | 4.469 | 4.367 | 15.640 | 0.961 |
| persistence | 2611 | 56.175 | 76.496 | 3.664 | 3.429 | 0.514 | 0.974 |
| seasonal_naive_24 | 2611 | 107.712 | 148.538 | 6.830 | 6.575 | 11.350 | 0.903 |
| seasonal_naive_168 | 2611 | 209.415 | 274.154 | 12.465 | 12.783 | 85.059 | 0.668 |

MAPE excludes |actual| < 1.0 (counts in `tables/07_point_metrics.csv`); Bias = mean(actual − forecast); the unit of `Demand(MV)` is unverified upstream.

## 8. Probabilistic forecasting (nominal 80 % interval)
| method | n | observed_coverage | mean_width | width_over_range | winkler | frac_below | frac_above |
|---|---|---|---|---|---|---|---|
| uncalibrated_P10_P90 | 2611 | 0.6461 | 175.8323 | 0.0784 | 354.6205 | 0.2003 | 0.1536 |
| conformal_CQR_80 | 2611 | 0.7943 | 234.3052 | 0.1045 | 333.7017 | 0.1149 | 0.0908 |

Pinball loss and quantile reliability (ordered quantiles):

| quantile | tau | pinball_loss | observed_fraction_below | n |
|---|---|---|---|---|
| P10 | 0.1000 | 18.3990 | 0.2003 | 2611 |
| P50 | 0.5000 | 35.7676 | 0.4297 | 2611 |
| P90 | 0.9000 | 17.0630 | 0.8464 | 2611 |

Conformal calibration curve (locked test):

| nominal | observed_conformal | q_hat | k | n_cal |
|---|---|---|---|---|
| 0.5000 | 0.6201 | -4.2607 | 741 | 1480 |
| 0.6000 | 0.6756 | 4.9768 | 889 | 1480 |
| 0.7000 | 0.7445 | 16.2313 | 1037 | 1480 |
| 0.8000 | 0.7943 | 29.2364 | 1185 | 1480 |
| 0.9000 | 0.8702 | 53.0813 | 1333 | 1480 |

CRPS is not reported: three quantiles cannot estimate it accurately. CQR gives marginal coverage under exchangeability only; autocorrelation, seasonality and drift can violate this, so the observed coverage above (and by month in `tables/10_coverage_and_error_by_month.csv`) is the evidence.

## 9. Baseline comparison
persistence: MAE 56.175 (GRU P50 MAE is 27.3% higher); seasonal_naive_24: MAE 107.712 (GRU P50 MAE is 33.6% lower); seasonal_naive_168: MAE 209.415 (GRU P50 MAE is 65.8% lower). GRU P50: MAE 71.535, RMSE 93.403, WAPE 4.367%.

## 10. LightGBM comparison (validated predictions file `/content/drive/My Drive/MS Research work/Final Year Research/Proposed forecasting work/Objective 2/Lightgbm_Outputs/06_test_predictions.csv`; common set n = 2611)
Point metrics:

| model | n | MAE | RMSE | MAPE_pct | WAPE_pct | Bias | R2 |
|---|---|---|---|---|---|---|---|
| GRU_P50 | 2611 | 71.535 | 93.403 | 4.469 | 4.367 | 15.640 | 0.961 |
| LightGBM_P50 | 2611 | 51.829 | 70.708 | 3.402 | 3.164 | -11.564 | 0.978 |
| persistence | 2611 | 56.175 | 76.496 | 3.664 | 3.429 | 0.514 | 0.974 |
| seasonal_naive_24 | 2611 | 107.712 | 148.538 | 6.830 | 6.575 | 11.350 | 0.903 |
| seasonal_naive_168 | 2611 | 209.415 | 274.154 | 12.465 | 12.783 | 85.059 | 0.668 |

Interval metrics (nominal 80 %):

| method | n | observed_coverage | mean_width | width_over_range | winkler |
|---|---|---|---|---|---|
| GRU_uncalibrated_P10_P90 | 2611 | 0.6461 | 175.8323 | 0.0784 | 354.6205 |
| GRU_conformal_CQR_80 | 2611 | 0.7943 | 234.3052 | 0.1045 | 333.7017 |
| LightGBM_uncalibrated_P10_P90 | 2611 | 0.5856 | 104.4691 | 0.0466 | 275.9153 |
| LightGBM_conformal_CQR_80 | 2611 | 0.7491 | 142.3773 | 0.0635 | 252.4546 |

Pinball loss by quantile:

| model | quantile | pinball_loss | observed_fraction_below |
|---|---|---|---|
| GRU | P10 | 18.3990 | 0.2003 |
| GRU | P50 | 35.7676 | 0.4297 |
| GRU | P90 | 17.0630 | 0.8464 |
| LightGBM | P10 | 14.9006 | 0.2627 |
| LightGBM | P50 | 25.9144 | 0.5783 |
| LightGBM | P90 | 12.6909 | 0.8483 |

Paired differences (GRU − LightGBM; negative favours the GRU), moving-block bootstrap 95 % interval, descriptive only (one test period):

| metric | mean_difference_GRU_minus_LightGBM | ci95_low | ci95_high | share_of_hours_GRU_better |
|---|---|---|---|---|
| abs_error_P50 (MAE difference) | 19.7065 | 11.7672 | 27.3141 | 0.3623 |
| mean pinball P10/P50/P90 | 5.9079 | 3.8747 | 8.1697 | 0.3244 |
| Winkler, conformal 80% interval | 81.2472 | 59.6065 | 105.7629 | 0.1800 |

## 11. Error analysis
Worst 24 h window (GRU P50 MAE 186.351): 2025-06-20 22:00:00 → 2025-06-21 21:00:00. Highest-MAE hour of day: 0:00 (MAE 89.853); lowest: 12:00 (56.014). Worst weekday index (0 = Mon): 5. Monthly conformal coverage range: 0.754–0.857. Residual ACF at lag 1 / 24 / 168: 0.427 / 0.479 / 0.110. Figures: `figures/fig01 … fig16`; tables: `tables/10_*`.

Permutation importance (calibration block, P50, post-hoc; top 5): y__pct1 (7.861), y__lag24 (6.807), y__momentum24 (6.464), y__lag168 (6.019), y__lag1 (4.906). It measures predictive reliance of this model, not causation.

## 12. Limitations
* One locked-test period, no formal significance test; the bootstrap summary is descriptive and block-based.
* Only two tuning folds and a deliberately small search; staged (coordinate) search can miss interactions between lookback and architecture.
* LightGBM handles NaNs natively, the GRU needs imputation (causal forward-fill + training median); the two models therefore do not see identical information in rows with missing predictors. Early stopping (GRU) vs fixed trees (LightGBM) is a further, documented difference.
* The first L−1 hourly rows cannot form a window; incomplete-window rows are excluded and counted.
* The calibration block was also a validation block in Objective 2.1 feature selection (possible optimistic residuals). CQR assumes exchangeability; time-series dependence, seasonality and drift can break the marginal guarantee and there is no conditional coverage guarantee.
* Timestamp convention and the unit of `Demand(MV)` are unverified upstream; observed (not forecast) weather is used upstream; CRPS cannot be computed from three quantiles.
* GRU training is stochastic; despite fixed seeds and op determinism where supported, results can differ across hardware (GPU vs CPU), driver and TensorFlow versions.

## 13. Reproducibility
Seed 42; determinism: tf op determinism enabled; GPUs: none; packages: {"tensorflow": "2.21.0", "keras": "3.15.1", "sklearn": "1.6.1", "joblib": "1.6.0", "numpy": "2.4.6", "pandas": "2.2.3", "scipy": "1.16.3", "matplotlib": "3.10.0", "pyarrow": "23.0.1"}; Python 3.13.18. Models/scalers reload and reproduce calibration-block predictions (see `01_input_validation_checks.csv`, section *reproducibility*). Frozen configuration: `metadata/frozen_model_and_calibration_config.json`; run metadata: `metadata/run_metadata.json`; every output file with SHA-256: `metadata/output_manifest.csv`. fast_debug = False.

## 14. Outputs
`/content/drive/My Drive/MS Research work/Final Year Research/Proposed forecasting work/Objective 2/GRU_Outputs` with `models/` (three `.keras` quantile models, scalers, imputation parameters, feature list, architecture summary), `figures/`, `tables/`, `reports/`, `metadata/`. Reload example:

```python
import tensorflow as tf, joblib
m = tf.keras.models.load_model('models/gru_quantile_P50.keras', compile=False)   # input: (n, 24, 126) scaled windows
fs, ts = joblib.load('models/feature_scaler.joblib'), joblib.load('models/target_scaler.joblib')   # + models/imputation_parameters.joblib
```
