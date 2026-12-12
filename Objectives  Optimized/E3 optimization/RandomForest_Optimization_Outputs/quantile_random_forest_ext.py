"""QRFExt - Meinshausen (2006) Quantile Regression Forest with extra forest options.

The conditional-quantile estimator is NOT changed: it is inherited verbatim from quantile_random_forest.QuantileRandomForest
(leaf weights w_i(x) over ALL training rows, F(y|x)=sum_i w_i(x) 1{Y_i<=y}, Q_tau(x)=inf{y: F(y|x)>=tau}).
Only the forest that generates the leaves is generalised:
  * forest="rf"  : RandomForestRegressor (bootstrap, best split)            -> identical to the baseline when options are default
  * forest="et"  : ExtraTreesRegressor (random split thresholds)            -> Extra-Trees quantile forest (E4)
  * min_samples_split, criterion, max_samples (bootstrap only) are exposed.
  * anchored=True: the forest is trained on Z = Y - a(x) where a(x)=demand at the forecast origin (known at forecast time).
        F_Y(y|x) = F_Z(y - a(x)|x) and a(x) is x-measurable, so  Q_tau(Y|x) = a(x) + Q_tau(Z|x)  exactly: the estimator of the
        conditional quantiles of DEMAND is unchanged in form; only the variable the leaves are grown on (the increment) differs.
"""
import numpy as np, joblib, sklearn
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor
from quantile_random_forest import QuantileRandomForest


class QRFExt(QuantileRandomForest):
    def __init__(self, forest="rf", n_estimators=300, min_samples_leaf=5, min_samples_split=2, max_features=0.7, max_depth=None,
                 bootstrap=True, max_samples=None, criterion="squared_error", anchored=False, random_state=42, n_jobs=-1):
        super().__init__(n_estimators=n_estimators, min_samples_leaf=min_samples_leaf, max_features=max_features, bootstrap=bootstrap,
                         max_depth=max_depth, random_state=random_state, n_jobs=n_jobs)
        self.params.update(min_samples_split=min_samples_split, criterion=criterion)
        if max_samples is not None and bootstrap: self.params["max_samples"] = float(max_samples)
        self.forest, self.anchored = str(forest), bool(anchored)

    def fit(self, X, y, anchor=None):
        y = np.asarray(y, dtype="float64")
        if self.anchored:
            if anchor is None: raise ValueError("anchored QRF needs the anchor (demand at the forecast origin) for every training row")
            y = y - np.asarray(anchor, dtype="float64")
        if not np.isfinite(y).all(): raise ValueError("QRFExt.fit: training targets (and anchors) must be finite.")
        self.feature_names_ = [str(c) for c in X.columns] if hasattr(X, "columns") else None
        Forest = ExtraTreesRegressor if self.forest == "et" else RandomForestRegressor
        self.rf_ = Forest(n_jobs=self.n_jobs, **self.params).fit(X, y)
        self.y_ = y
        self._offsets = np.concatenate([[0], np.cumsum([e.tree_.node_count for e in self.rf_.estimators_])]).astype(np.int64)
        self.train_leaves_ = (self.rf_.apply(X).astype(np.int64) + self._offsets[:-1][None, :]).astype(np.int32)
        self._build_index()
        return self

    def predict_quantiles(self, X, taus, anchor=None, chunk=500):
        q = super().predict_quantiles(X, taus, chunk=chunk)
        if self.anchored:
            if anchor is None: raise ValueError("anchored QRF needs the anchor for prediction")
            a = np.asarray(anchor, dtype="float64")
            if not np.isfinite(a).all(): raise ValueError("anchor (demand at origin) must be finite for every prediction row")
            q = q + a[:, None]
        return q

    def save(self, path):
        joblib.dump(dict(format="qrf_ext/1", rf=self.rf_, y=self.y_, train_leaves=self.train_leaves_, offsets=self._offsets, params=self.params,
                         forest=self.forest, anchored=self.anchored, feature_names=self.feature_names_, sklearn_version=sklearn.__version__), path, compress=3)

    @classmethod
    def load(cls, path, n_jobs=-1):
        d = joblib.load(path); assert d["format"] == "qrf_ext/1", "unknown model file format"
        self = cls(forest=d["forest"], anchored=d["anchored"], n_jobs=n_jobs); self.params = d["params"]; self.rf_ = d["rf"]; self.y_ = d["y"]
        self.train_leaves_ = d["train_leaves"]; self._offsets = d["offsets"]; self.feature_names_ = d["feature_names"]; self._build_index()
        return self
