"""Prediction service: the only place that talks to the ML code.

The API calls `predict()`; it never does model maths itself.
The model is loaded ONCE at startup, never retrained per request.
"""
import logging
import math
from pathlib import Path

from app.ml.artifact import ArtifactError, load_artifact
from app.ml.polynomial_model import PolynomialRegressionModel
from app.schemas.prediction import PredictionCreate

log = logging.getLogger(__name__)


class ModelUnavailableError(Exception):
    """No valid trained model is loaded."""


class UnsupportedInputError(Exception):
    """A category the model was not trained on (e.g. a breed absent from the dataset)."""


class PredictionError(Exception):
    """The model ran but produced an unusable value."""


class PredictionService:
    def __init__(self, artifact_path: str | Path):
        self.artifact_path = Path(artifact_path)
        self._model: PolynomialRegressionModel | None = None
        self.load_error: str | None = None

    def load(self) -> None:
        try:
            self._model = PolynomialRegressionModel(load_artifact(self.artifact_path))
            self.load_error = None
        except ArtifactError as exc:
            self._model = None
            self.load_error = str(exc)
            log.warning("ML model not loaded: %s", exc)

    @property
    def is_ready(self) -> bool:
        return self._model is not None

    @property
    def model_name(self) -> str | None:
        return self._model.artifact.name if self._model else None

    @property
    def train_ranges(self) -> dict[str, list[float]] | None:
        """Training min/max per feature, if the artifact's metadata has them."""
        raw = self._model.artifact.metadata.get("train_ranges") if self._model else None
        if not isinstance(raw, dict):
            return None
        return {k: [float(v[0]), float(v[1])] for k, v in raw.items() if isinstance(v, list) and len(v) == 2}

    @property
    def supported_values(self) -> dict[str, list[str]] | None:
        return self._model.artifact.supported_values() if self._model else None

    def predict(self, features: PredictionCreate) -> float:
        if self._model is None:
            raise ModelUnavailableError(self.load_error or "The trained model is not available.")
        data = features.model_dump()
        for field, allowed in (self.supported_values or {}).items():
            if data[field] not in allowed:
                raise UnsupportedInputError(
                    f"Le modèle n'a pas été entraîné avec {field} = « {data[field]} ». Valeurs prises en charge : {', '.join(allowed)}."
                )
        price = self._model.predict(data)
        if not math.isfinite(price) or price <= 0:
            raise PredictionError(f"The model returned an invalid price ({price}) for these inputs.")
        return round(price, 2)
