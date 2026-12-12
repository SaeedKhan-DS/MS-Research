# SVR vs LightGBM — common-set comparison (20261209T162928)

| Model | MAE | RMSE | WAPE (%) | MAPE (%) | n (common) |
|---|---:|---:|---:|---:|---:|
| LightGBM P50 | 51.829 | 70.708 | 3.164 | 3.402 | 2,611 |
| SVR RBF | 90.938 | 122.040 | 5.551 | 6.044 | 2,611 |
| Persistence | 56.175 | 76.496 | 3.429 | 3.664 | 2,611 |
| Seasonal Naive 24h | 107.712 | 148.538 | 6.575 | 6.830 | 2,611 |
| Seasonal Naive 168h | 209.415 | 274.154 | 12.783 | 12.465 | 2,611 |

On 2,611 common timestamps the lower-error model is: **LightGBM P50**. SVR RBF: MAE 90.938, RMSE 122.040; LightGBM P50: MAE 51.829, RMSE 70.708. SVR improvement over LightGBM: MAE -75.46 %, RMSE -72.60 % (positive = SVR better). Block-bootstrap 95 % interval of the paired difference SVR − LightGBM: MAE [+23.255, +55.731] (excludes 0), RMSE [+29.734, +72.667] (excludes 0); descriptive, single test period.
