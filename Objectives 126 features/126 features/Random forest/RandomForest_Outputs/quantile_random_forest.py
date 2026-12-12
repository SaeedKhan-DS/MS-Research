"""Quantile Regression Forest (Meinshausen, 2006, JMLR 7:983-999) on top of scikit-learn's RandomForestRegressor.

Method
------
A standard random forest (bootstrap samples, squared-error splits, random feature subsets) is fitted to the
training data (X_i, Y_i), i = 1..n, with T trees.  For a query point x, tree t sends x to one leaf R_t(x).
The forest assigns every TRAINING observation i the weight

    w_i(x) = (1/T) * sum_t  1{X_i in R_t(x)} / #{j : X_j in R_t(x)}        (sum_i w_i(x) = 1)

(all n training observations are counted in each leaf, not only the in-bag ones - Meinshausen's definition).
The conditional distribution function is estimated by   F(y | x) = sum_i w_i(x) 1{Y_i <= y}   and the
conditional quantile is                                  Q_tau(x) = inf{ y : F(y | x) >= tau }.

All requested quantiles come from the SAME fitted forest and the SAME weights, so quantile crossing
(Q_0.1 > Q_0.5 > ...) is impossible by construction.

Missing predictor values are handled natively by scikit-learn's tree splitter (>= 1.4): no imputation.
"""
import numpy as np
import joblib
import scipy.sparse as sparse
import sklearn
from sklearn.ensemble import RandomForestRegressor

_TOL = 1e-12          # floating-point tolerance when testing F(y|x) >= tau


class QuantileRandomForest:
    def __init__(self, n_estimators=300, min_samples_leaf=5, max_features=0.5, bootstrap=True, max_depth=None,
                 random_state=42, n_jobs=-1):
        self.params = dict(n_estimators=int(n_estimators), min_samples_leaf=min_samples_leaf, max_features=max_features,
                           bootstrap=bool(bootstrap), max_depth=max_depth, random_state=random_state)
        self.n_jobs = n_jobs

    # ------------------------------------------------------------------ fitting
    def fit(self, X, y):
        y = np.asarray(y, dtype="float64")
        if not np.isfinite(y).all():
            raise ValueError("QuantileRandomForest.fit: training targets must be finite (targets are never imputed).")
        self.feature_names_ = [str(c) for c in X.columns] if hasattr(X, "columns") else None
        self.rf_ = RandomForestRegressor(n_jobs=self.n_jobs, **self.params).fit(X, y)
        self.y_ = y
        self._offsets = np.concatenate([[0], np.cumsum([e.tree_.node_count for e in self.rf_.estimators_])]).astype(np.int64)
        self.train_leaves_ = (self.rf_.apply(X).astype(np.int64) + self._offsets[:-1][None, :]).astype(np.int32)
        self._build_index()
        return self

    def _build_index(self):
        """Sparse matrix M (all leaves of all trees x n_train): M[leaf, i] = 1 / (T * #train obs in leaf) if X_i in leaf.
        Columns are ordered by increasing y so that a cumulative sum over columns is the weighted empirical CDF."""
        n, T = self.train_leaves_.shape
        total = int(self._offsets[-1])
        self._order = np.argsort(self.y_, kind="stable")
        rank = np.empty(n, dtype=np.int64); rank[self._order] = np.arange(n)
        self._y_sorted = self.y_[self._order]
        rows = self.train_leaves_.astype(np.int64).ravel()                    # element (i, t) at position i*T + t
        counts = np.bincount(rows, minlength=total)
        self._M = sparse.csr_matrix((1.0 / (counts[rows] * T), (rows, np.repeat(rank, T))), shape=(total, n))
        self._T, self._n_train = T, n

    # ------------------------------------------------------------------ prediction
    def _query_matrix(self, X):
        leaves = (self.rf_.apply(X).astype(np.int64) + self._offsets[:-1][None, :])
        m, T = leaves.shape
        return sparse.csr_matrix((np.ones(m * T), leaves.ravel(), np.arange(0, m * T + 1, T)), shape=(m, int(self._offsets[-1])))

    def weights_sum(self, X):
        """sum_i w_i(x) for every row (must equal 1 up to rounding)."""
        return np.asarray((self._query_matrix(X) @ self._M).sum(axis=1)).ravel()

    def predict_weights(self, X):
        """Dense (m, n_train) weight matrix in ORIGINAL training-row order (small inputs / testing only)."""
        W = (self._query_matrix(X) @ self._M).toarray(); out = np.empty_like(W); out[:, self._order] = W; return out

    def predict_quantiles(self, X, taus, chunk=500):
        """Return an (m, len(taus)) array of conditional quantiles Q_tau(x) = inf{y : F(y|x) >= tau}."""
        taus = np.atleast_1d(np.asarray(taus, dtype="float64"))
        if ((taus <= 0) | (taus >= 1)).any():
            raise ValueError("quantile levels must lie strictly in (0, 1)")
        Z = self._query_matrix(X); m = Z.shape[0]; out = np.empty((m, len(taus)))
        for a in range(0, m, chunk):
            cdf = np.cumsum((Z[a:a + chunk] @ self._M).toarray(), axis=1)             # F(y_(k) | x) at the sorted training targets
            for j, tau in enumerate(taus):
                idx = np.argmax(cdf >= tau - _TOL, axis=1)
                if not (cdf[np.arange(len(idx)), idx] >= tau - _TOL).all():
                    raise RuntimeError("weighted CDF did not reach tau (weights do not sum to 1)")
                out[a:a + chunk, j] = self._y_sorted[idx]
        return out

    def predict_mean(self, X):
        return self.rf_.predict(X)

    # ------------------------------------------------------------------ diagnostics
    def feature_importance(self):
        """Impurity-decrease (MDI, squared-error) importance and split counts of the underlying forest."""
        nf = self.rf_.n_features_in_
        splits = np.zeros(nf, dtype=np.int64)
        for e in self.rf_.estimators_:
            f = e.tree_.feature; splits += np.bincount(f[f >= 0], minlength=nf)
        return np.asarray(self.rf_.feature_importances_, dtype=float), splits

    # ------------------------------------------------------------------ persistence (plain containers; no custom-class pickle)
    def save(self, path):
        joblib.dump(dict(format="quantile_random_forest/1", rf=self.rf_, y=self.y_, train_leaves=self.train_leaves_, offsets=self._offsets,
                         params=self.params, feature_names=self.feature_names_, sklearn_version=sklearn.__version__), path, compress=3)

    @classmethod
    def load(cls, path, n_jobs=-1):
        d = joblib.load(path)
        assert d["format"] == "quantile_random_forest/1", "unknown model file format"
        self = cls(n_jobs=n_jobs); self.params = d["params"]; self.rf_ = d["rf"]; self.y_ = d["y"]; self.train_leaves_ = d["train_leaves"]
        self._offsets = d["offsets"]; self.feature_names_ = d["feature_names"]; self._build_index()
        return self
