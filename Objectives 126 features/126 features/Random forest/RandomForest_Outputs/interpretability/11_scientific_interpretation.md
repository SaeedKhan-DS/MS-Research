
**Model explained:** original saved artefacts (hash-verified). Test P50 MAE 47.91; persistence 56.17.

**1. Is `lag_1` dominance supported by several methods?** MDI share 0.714. Shuffling it raises test MAE by 423.80; the next feature (`y__lag24`) raises it by 20.63. `lag_1` ranks first in 4 of 4 periods. The dominance of the fitted model's reliance on `lag_1` is consistent across periods.

**2. Persistence, redundancy or leakage?** `lag_1` alone: MAE difference from full +9.91 (95% block interval +6.51 to +13.87). All except `lag_1`: +49.43 (95% block interval +24.83 to +79.92). Linear reconstruction R² of `lag_1` from the other predictors: 0.976. Reliance in the frozen model (permutation) can be much larger than the loss after refitting without the feature: the first is what *this* model uses, the second is what *cannot be replaced*. Leakage audit: no verified leakage; see table 10.2 for items that could not be verified and for possible concerns.

**3. Incremental value beyond `lag_1`:**
- Calendar / cyclical: MAE reduction over lag_1 only +4.55 (interval +1.54 to +8.31); development average +24.73. **adds information (test and development agree)**
- Demand: daily lags: MAE reduction over lag_1 only +3.19 (interval -1.04 to +7.29); development average +16.63. **not established**
- Demand: derived (rolling/diff/ratio): MAE reduction over lag_1 only +5.52 (interval +2.50 to +8.88); development average +26.06. **adds information (test and development agree)**
- Demand: other lags: MAE reduction over lag_1 only -2.62 (interval -4.13 to -1.16); development average +2.85. **not established**
- Demand: weekly lags: MAE reduction over lag_1 only -1.03 (interval -4.21 to +1.49); development average +7.24. **not established**
- Other engineered: MAE reduction over lag_1 only -0.37 (interval -2.12 to +1.21); development average +5.19. **not established**
- Weather: MAE reduction over lag_1 only +4.06 (interval +1.94 to +6.35); development average +23.88. **adds information (test and development agree)**
- Weather x demand interaction: MAE reduction over lag_1 only -1.77 (interval -4.76 to +1.18); development average +9.62. **not established**
- lag_24: MAE reduction over lag_1 only +2.16 (interval -2.03 to +6.11); development average +14.35. **not established**
- rawa_temperature_2m__paper_ewmmean128: MAE reduction over lag_1 only +0.44 (interval -0.45 to +1.55); development average +0.41. **not established**

**4. Redundant rather than useless** (41 features with near-zero importance but information available elsewhere): y__slope24, y__lag96, y__lag72, wx_cdd__sum24, wx_temperature__diff3, y__momentum24, atto_temperature_2m__paper_lag128, y__diff3, y__pct168, y__diff168 ....

**5. Meaningful demand behaviour?** Short-term persistence, a daily cycle and temperature-driven load are physically plausible for 1-hour-ahead forecasting. Check which of these received support in item 3; plausibility is consistent with, but does not prove, a correct mechanism.

**6. Defensible:** how much *this fitted model* relies on each input or group over these periods; which sets can or cannot replace others at 1 h ahead on this data.
**Not defensible:** causal effects (e.g. "temperature causes x MW"); percentages of accuracy "due to" a feature; that low-importance features are useless; transfer to other horizons, seasons not in the test period (it covers only 2025-03 to 2025-06), or other utilities.
