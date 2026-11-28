"""Manual polynomial regression inference (numpy only, no scikit-learn).

Same pipeline as the notebook:
  raw inputs -> encode -> polynomial columns -> (x - mean) / std -> append bias 1 -> X · theta
"""
from typing import Any, Mapping

import numpy as np

from app.ml.artifact import ModelArtifact, OneHotEncoder


class PolynomialRegressionModel:
    def __init__(self, artifact: ModelArtifact):
        self.artifact = artifact
        self._powers = np.asarray(artifact.polynomial.powers, dtype=float)  # (n_poly, n_inputs)
        self._mean = np.asarray(artifact.scaling.mean, dtype=float)
        self._std = np.asarray(artifact.scaling.std, dtype=float)
        self._theta = np.asarray(artifact.theta, dtype=float)  # bias is the last value

    # 1) encode raw values in the notebook's column order
    def encode(self, features: Mapping[str, Any]) -> np.ndarray:
        out: list[float] = []
        for f in self.artifact.raw_features:
            enc = self.artifact.categorical_encoders.get(f)
            value = features[f]
            if enc is None:
                out.append(float(value))
            elif isinstance(enc, OneHotEncoder):
                cats = enc.categories[1:] if enc.drop_first else enc.categories
                out.extend(1.0 if value == c else 0.0 for c in cats)
            else:
                out.append(float(enc.mapping[value]))
        return np.asarray(out, dtype=float)

    # 2) polynomial columns, in the order of `powers` (= PolynomialFeatures.powers_)
    def expand(self, x: np.ndarray) -> np.ndarray:
        return np.prod(np.power(x[None, :], self._powers), axis=1)

    # 3) normalization with the TRAIN mean/std of the polynomial columns
    def scale(self, p: np.ndarray) -> np.ndarray:
        return (p - self._mean) / self._std

    # 4) add the bias column (last) and apply theta
    def predict(self, features: Mapping[str, Any]) -> float:
        z = self.scale(self.expand(self.encode(features)))
        return float(np.append(z, 1.0) @ self._theta)
