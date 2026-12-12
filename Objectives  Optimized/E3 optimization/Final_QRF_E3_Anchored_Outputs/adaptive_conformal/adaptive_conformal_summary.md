### Adaptive conformal results (locked test: 2611 hourly forecasts, 2025-03-13 23:00:00 → 2025-06-30 17:00:00; development stream 4101 rows)

#### Nominal 80 %
* Locked-test coverage: split CQR 76.4 % (block-bootstrap 95 % interval 73.2 %–79.1 %); selected adaptive `aci_sym_g0.025_W720` 80.1 % (78.9 %–81.2 %). All strategies: Split CQR 76.4 % | Rolling-window CQR 80.3 % | Symmetric ACI 80.1 % | Asymmetric ACI 80.4 % | EnbPI 80.5 %.
* Calibration: the selected adaptive strategy is closer to the nominal level (gap +0.1 vs -3.6 percentage points). Nominal lies inside its bootstrap interval and outside that of split CQR.
* Cost in width: +15.9 % width for +3.7 percentage points of coverage (4.3 % extra width per coverage point); mean width 123.7 → 143.4, 90th-percentile width 168.0 → 208.0. Winkler 232.9 → 232.1 (difference -0.8, not statistically distinguishable from split CQR (interval includes 0)).
* Stability: SD of rolling-168 h coverage 0.057 → 0.023; SD of rolling-720 h coverage 0.030 → 0.006.
* Tail balance (target 10.0 % per tail): split CQR lower/upper 12.1 %/11.5 %; selected adaptive 10.3 %/9.6 %.
* Clipping (selected strategy, test): alpha clipped on 0 steps, rank clamped on 0 steps, bounds swapped on 0 steps; offset changed in 82.9 % of hours, mean absolute hourly offset step 1.89.
* **Recommendation at 80 %: `aci_sym_g0.025_W720` is preferred by the development rule and the test points the same way (lower Winkler), but the test evidence is not conclusive; adopt it as a monitored candidate.**
#### Nominal 90 %
* Locked-test coverage: split CQR 84.4 % (block-bootstrap 95 % interval 81.6 %–86.7 %); selected adaptive `aci_sym_g0.01_W720` 90.3 % (88.9 %–91.7 %). All strategies: Split CQR 84.4 % | Rolling-window CQR 90.7 % | Symmetric ACI 90.3 % | Asymmetric ACI 90.4 % | EnbPI 90.7 %.
* Calibration: the selected adaptive strategy is closer to the nominal level (gap +0.3 vs -5.6 percentage points). Nominal lies inside its bootstrap interval and outside that of split CQR.
* Cost in width: +30.0 % width for +6.0 percentage points of coverage (5.0 % extra width per coverage point); mean width 155.7 → 202.5, 90th-percentile width 200.0 → 272.0. Winkler 311.4 → 299.8 (difference -11.6, significantly lower (paired block-bootstrap interval excludes 0)).
* Stability: SD of rolling-168 h coverage 0.050 → 0.027; SD of rolling-720 h coverage 0.024 → 0.007.
* Tail balance (target 5.0 % per tail): split CQR lower/upper 8.1 %/7.5 %; selected adaptive 5.2 %/4.5 %.
* Clipping (selected strategy, test): alpha clipped on 0 steps, rank clamped on 0 steps, bounds swapped on 0 steps; offset changed in 43.7 % of hours, mean absolute hourly offset step 1.04.
* **Recommendation at 90 %: adopt `aci_sym_g0.01_W720`.** It was selected and judged better than split CQR on development data only, and the single locked-test pass confirms a lower Winkler score and no worse calibration.

**EnbPI.** EnbPI (separate bootstrap-ensemble mean forecaster with its own centre; centre MAE on the locked test 44.51 vs frozen P50 MAE 44.63) reaches coverage 80.5 % at width 141.0 (Winkler 236.8) at the primary level. It is a separate benchmark, not a replacement, and was selected on the calibration block only.

**Point forecast.** The frozen P50 MAE on the locked test is 44.6267 and is asserted unchanged in 10.10.

**Reading these numbers.** Coverage, width and Winkler describe one finite, autocorrelated test period; none of the methods guarantees coverage in every hour, month or demand regime, and the ACI long-run guarantee does not survive clipping in its exact form. Differences smaller than the block-bootstrap uncertainty should not be interpreted.