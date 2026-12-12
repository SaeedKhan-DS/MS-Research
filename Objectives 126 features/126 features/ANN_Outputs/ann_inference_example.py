# Stand-alone inference for the frozen ANN (needs only numpy, pandas, torch). Run from the folder that contains `models/`.
import json, numpy as np, pandas as pd, torch, torch.nn as nn
class QuantileMLP(nn.Module):
    def __init__(self, n_in, hidden, dropout, n_out):
        super().__init__(); L, d = [], n_in
        for h in hidden: L += [nn.Linear(d, h), nn.ReLU(), nn.Dropout(dropout)]; d = h
        L.append(nn.Linear(d, n_out)); self.net = nn.Sequential(*L)
    def forward(self, x): return self.net(x)
def load(model_dir="models"):
    a = json.load(open(f"{model_dir}/ann_architecture.json")); p = json.load(open(f"{model_dir}/feature_and_target_preprocessor.json"))
    m = QuantileMLP(a["n_in"], a["hidden"], a["dropout"], a["n_out"]); m.load_state_dict(torch.load(f"{model_dir}/ann_quantile_mlp_weights.pt", map_location="cpu", weights_only=True)); m.eval(); return m, p
def predict(df, model_dir="models", q_hat=0.0):
    m, p = load(model_dir); X = df[p["feature_names"]].to_numpy(float)
    Z = ((np.where(np.isnan(X), np.array(p["median"]), X) - np.array(p["mean"])) / np.array(p["scale"])).astype(np.float32)
    with torch.no_grad(): q = m(torch.from_numpy(Z)).numpy().astype(np.float64) * p["y_scale"] + p["y_mean"]
    q = np.sort(q, axis=1)                                  # monotone rearrangement, as in the notebook
    return pd.DataFrame({"P10": q[:, 0], "P50": q[:, 1], "P90": q[:, 2], "P10_conformal": q[:, 0] - q_hat, "P90_conformal": q[:, 2] + q_hat}, index=df.index)
# q_hat = conformal_adjustment_q_hat in frozen_model_and_calibration_config.json
