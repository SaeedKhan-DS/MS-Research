# Final data-readiness report 
Generated 2026-10-22 09:58:28 | horizon h = 1 h | output folder: /content/drive/My Drive/MS Research work/Final Year Research/Proposed forecasting work/Objective 1/Version 2/Outputs_2

## Data
* 17,410 regular hourly rows (2023-07-06 08:00:00 → 2025-06-30 17:00:00); timestamp format used: `%m/%d/%Y %H:%M`; 1 missing timestamps in 1 gap(s); conflicting duplicate timestamps: 1 (policy `keep_first_flag`, reassignment `evidence_only`).
* Target `Demand(MV)`: unit UNVERIFIED ('MV' in the header; probably MW or MWh — confirm with IESCO); definition UNVERIFIED (unconstrained demand vs delivered/drawn load is not known). Never interpolated (default); 0 target hours lie in gaps longer than 3 h.
* Invalid values set to NaN (raw kept): 0; weather short-gap interpolations (flagged): 1.
* Statistical anomaly candidates retained & flagged: 10 hours; exploratory review events: 67 (cause unknown; **not** shedding; not predictors).

## Features
* Candidates after status filter: 780; removed as exact duplicates/constants: 76; **final matrix: 704 features** (statuses ['SAFE']). Held out as CONDITIONAL/diagnostic: 17.
* Highly correlated groups flagged for review (none removed): 38. Near-constant features flagged: 1.
* Row availability (advisory; no rows removed): eligible 16,399 of 17,410 (94.2%); the rest lack a target or core predictors because of: history_warmup=671, predictors_missing_after_gap_or_undefined_statistic=338, target_missing=2.
* Legacy pre-engineered columns in the supplied file: audited 615; UNSAFE (window includes the row time or the future): 14. They are not used as inputs.

## Tests executed in this run
* Future-perturbation test (real series, two cut points): worst normalised difference 5.73e-09 (tolerance 1e-07).
* Target alignment, lag alignment, unique names, no infinities, no diagnostic / abrupt-drop / target-time columns in the matrix, raw-data hash unchanged.

## Calendar status
* Ramadan, Eid al-Fitr and Eid al-Adha: sourced Pakistani table covering 2023-07-02 → 2025-06-30; **verified against official notifications: False** (features are CONDITIONAL and held out of the matrix).
* Holiday flag validated against an official calendar: False; dates needing review: 18 (see 07_calendar_validation_report.csv).
* Peak-hour windows are exploratory hypotheses, not verified IESCO peak hours.

## Not concluded / not available
* **Load shedding:** no verified interruption records. No shedding label exists; nothing about shedding, outages, or unconstrained-vs-delivered demand can be concluded. Needed: timestamped curtailment/interruption logs (feeder or grid station, MW, start/end, cause).
* Cloud cover, dew point, pressure, weather forecasts; target unit/time-zone convention; Holiday-flag provenance: unverified/absent.

## Next steps
1. Verify the events table and Holiday flag against official notifications, then set `calendar_validated` / `holiday_validated`. 2. Obtain interruption logs and confirm the target definition and unit. 3. Archive weather forecasts if forecast weather will be a predictor. 4. Model evaluation on `16_recommended_expanding_window_folds.csv`, fitting every learned preprocessing step on training data only. 5. Judge feature value only through leakage-safe out-of-sample experiments.
