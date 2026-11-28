"""Model artifact: the JSON file exported from the notebook.

It holds everything needed to reproduce the notebook's prediction WITHOUT retraining:
raw feature order, categorical encoding, the polynomial exponents, the normalization
parameters and the trained theta.
See docs/model-export.md for how to export it.
"""
import json
import math
from pathlib import Path
from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from app.core.features import ALL_FEATURES, CATEGORICAL_FEATURES


class ArtifactError(Exception):
    """The artifact is missing, unreadable, or inconsistent."""


class OneHotEncoder(BaseModel):
    type: Literal["one_hot"]
    categories: list[str]  # column order == this order
    drop_first: bool = False


class OrdinalEncoder(BaseModel):
    type: Literal["ordinal"]
    mapping: dict[str, float]


Encoder = Annotated[Union[OneHotEncoder, OrdinalEncoder], Field(discriminator="type")]


class Scaling(BaseModel):
    """StandardScaler fitted on the training POLYNOMIAL columns: (x - mean) / std."""
    mean: list[float]
    std: list[float]


class Polynomial(BaseModel):
    degree: int = Field(ge=1)
    # Same as sklearn's `PolynomialFeatures(include_bias=False).powers_`:
    # one row per polynomial column (in the notebook's column order),
    # one exponent per encoded input feature.
    powers: list[list[int]]


class ModelArtifact(BaseModel):
    """Mirrors the notebook pipeline:
    raw inputs -> encode -> polynomial columns -> (x-mean)/std -> append bias=1 -> X·theta
    theta has len(powers) + 1 values: the bias is the LAST one (as in add_bias()).
    """

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal[1]
    name: str = "polynomial-regression"
    trained_at: str | None = None
    raw_features: list[str]  # API feature names, in the notebook's column order
    categorical_encoders: dict[str, Encoder] = {}
    polynomial: Polynomial
    scaling: Scaling
    theta: list[float]
    metadata: dict = {}  # free-form info (metrics, seed...), not used for inference

    # ---- derived -------------------------------------------------------
    def encoded_feature_names(self) -> list[str]:
        """Order of the input columns, before the polynomial expansion."""
        names: list[str] = []
        for f in self.raw_features:
            enc = self.categorical_encoders.get(f)
            if isinstance(enc, OneHotEncoder):
                cats = enc.categories[1:] if enc.drop_first else enc.categories
                names.extend(f"{f}={c}" for c in cats)
            else:
                names.append(f)
        return names

    def supported_values(self) -> dict[str, list[str]]:
        """Categories the model was trained on (the form may offer more)."""
        out: dict[str, list[str]] = {}
        for f, enc in self.categorical_encoders.items():
            known = set(enc.categories) if isinstance(enc, OneHotEncoder) else set(enc.mapping)
            out[f] = [v for v in CATEGORICAL_FEATURES[f] if v in known]  # API order
        return out

    # ---- consistency checks ----------------------------------------------
    @model_validator(mode="after")
    def _check(self) -> "ModelArtifact":
        if len(set(self.raw_features)) != len(self.raw_features):
            raise ValueError("raw_features contains duplicates")
        unknown = [f for f in self.raw_features if f not in ALL_FEATURES]
        if unknown:
            raise ValueError(f"raw_features not supported by the API: {unknown}. Supported: {list(ALL_FEATURES)}")

        for f in self.raw_features:
            if f in CATEGORICAL_FEATURES and f not in self.categorical_encoders:
                raise ValueError(f"categorical feature '{f}' needs an entry in categorical_encoders")
        for f, enc in self.categorical_encoders.items():
            if f not in self.raw_features or f not in CATEGORICAL_FEATURES:
                raise ValueError(f"encoder given for '{f}', which is not a categorical raw feature")
            known = set(enc.categories) if isinstance(enc, OneHotEncoder) else set(enc.mapping)
            if not known:
                raise ValueError(f"encoder for '{f}' is empty")
            # The model may be trained on SOME categories only; they just have to be valid API values.
            invalid = [v for v in known if v not in CATEGORICAL_FEATURES[f]]
            if invalid:
                raise ValueError(f"encoder for '{f}' has values unknown to the API: {invalid}")

        n = len(self.encoded_feature_names())
        powers = self.polynomial.powers
        for row in powers:
            if len(row) != n:
                raise ValueError(f"each powers row needs {n} exponents (one per input feature), got {len(row)}")
            if min(row, default=0) < 0 or not 1 <= sum(row) <= self.polynomial.degree:
                raise ValueError(f"invalid powers row {row} for degree {self.polynomial.degree}")
        k = len(powers)
        if len(self.scaling.mean) != k or len(self.scaling.std) != k:
            raise ValueError(f"scaling mean/std must have {k} values (one per polynomial column)")
        if any(s == 0 or not math.isfinite(s) for s in self.scaling.std):
            raise ValueError("scaling.std must be non-zero and finite")
        if len(self.theta) != k + 1:
            raise ValueError(f"theta must have {k + 1} values ({k} polynomial columns + bias last), got {len(self.theta)}")
        if not all(math.isfinite(x) for x in self.theta):
            raise ValueError("theta contains NaN or infinity")
        return self


def load_artifact(path: str | Path) -> ModelArtifact:
    p = Path(path)
    if not p.is_file():
        raise ArtifactError(f"Model artifact not found at '{p}'. Export it from the notebook (docs/model-export.md).")
    try:
        return ModelArtifact.model_validate(json.loads(p.read_text(encoding="utf-8")))
    except json.JSONDecodeError as exc:
        raise ArtifactError(f"Model artifact is not valid JSON: {exc}") from exc
    except ValidationError as exc:
        msgs = "; ".join(e["msg"] for e in exc.errors())
        raise ArtifactError(f"Model artifact is invalid: {msgs}") from exc
