# Final data-readiness summary 

**Data:** 17,410 regular hourly rows (2023-07-06 08:00:00 → 2025-06-30 17:00:00); 1 missing timestamps in 1 gap(s); 0 target hours in gaps longer than 3 h (left missing).
**Target:** `Demand(MV)` — unit UNVERIFIED (header says 'MV'; probably MW/MWh — confirm with IESCO); demand vs delivered load not distinguishable.
**Horizon:** h = 1 h (configurable; assumption — proposal spans 1 h–7 days).

## Data quality
* Physically invalid values set to NaN (raw kept): 0 rows. Weather short-gap interpolations: 1 rows (flagged). Target never interpolated: True.
* Multi-diagnostic anomaly candidates retained & flagged: 10 hours; review table events: 67; of these, 67 are unresolved/suspected (no interruption logs), confirmed errors: 0.
* Heuristic SUSPECTED shedding hours: 196 (unconfirmed).

## Features
* Forecasting matrix: 760 features (statuses ['SAFE']), 16,399 rows complete for the core block + target; all passed alignment and future-perturbation tests.
* Held out as CONDITIONAL/diagnostic: 7 (e.g. target-time weather, unvalidated Holiday/Ramadan/Eid).
* Legacy pre-engineered columns audited: 615; UNSAFE (include the target/future): 8.

## Unresolved / unavailable
* Load-shedding ground truth, outage logs, delivered-vs-demanded load: **not in data**.
* Units of target and wind speed; time-zone/period-start convention; provenance of `Holiday` flag: **unverified**.
* Ramadan/Eid dates: not built.
* Cloud cover, dew point, pressure, apparent temperature: not in data. Weather forecasts (needed for target-time weather): not in data.

## Recommended next steps
1. Obtain IESCO interruption logs and confirm units/time convention. 2. Validate holiday and Hijri dates against NEPRA/NTDC and moon-sighting records, then set `holiday_validated` / `hijri_override_csv`. 3. Archive Open-Meteo *forecasts* if forecast weather is to be a predictor. 4. Run Phase 4 model evaluation on the folds in `recommended_expanding_window_folds.csv` with preprocessing fitted per training fold. 5. Judge feature value only through leakage-safe out-of-sample experiments.
