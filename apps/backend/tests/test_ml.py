import copy

import pytest

from app.core.features import BREEDS
from app.ml.artifact import ArtifactError, ModelArtifact, load_artifact
from app.ml.polynomial_model import PolynomialRegressionModel
from tests.conftest import VALID, make_artifact


def test_degree2_column_order_matches_sklearn_powers():
    # sklearn PolynomialFeatures(degree=2, include_bias=False).powers_ for 2 features:
    # x1, x2, x1^2, x1*x2, x2^2
    art = {
        "schema_version": 1,
        "raw_features": ["weight_kg", "age_months"],
        "polynomial": {"degree": 2, "powers": [[1, 0], [0, 1], [2, 0], [1, 1], [0, 2]]},
        "scaling": {"mean": [0, 0, 0, 0, 0], "std": [1, 1, 1, 1, 1]},
        "theta": [1, 2, 3, 4, 5, 6],  # bias last
    }
    model = PolynomialRegressionModel(ModelArtifact.model_validate(art))
    # w=50, a=10 -> columns 50, 10, 2500, 500, 100
    assert model.predict({"weight_kg": 50, "age_months": 10}) == 50 + 20 + 7500 + 2000 + 500 + 6


def test_scaling_is_applied_to_polynomial_columns():
    art = {
        "schema_version": 1,
        "raw_features": ["weight_kg"],
        "polynomial": {"degree": 2, "powers": [[1], [2]]},
        "scaling": {"mean": [40, 1600], "std": [10, 100]},
        "theta": [2, 3, 10],
    }
    model = PolynomialRegressionModel(ModelArtifact.model_validate(art))
    # w=50 -> cols 50, 2500 -> z = 1, 9 -> 2*1 + 3*9 + 10
    assert model.predict({"weight_kg": 50}) == 39


def test_one_hot_columns_follow_declared_order():
    art = {
        "schema_version": 1,
        "raw_features": ["breed"],
        "categorical_encoders": {"breed": {"type": "one_hot", "categories": list(BREEDS)}},
        "polynomial": {"degree": 1, "powers": [[1 if i == j else 0 for j in range(6)] for i in range(6)]},
        "scaling": {"mean": [0] * 6, "std": [1] * 6},
        "theta": [1, 2, 3, 4, 5, 6, 0],
    }
    model = PolynomialRegressionModel(ModelArtifact.model_validate(art))
    assert list(model.encode({"breed": "Timahdite"})) == [0, 1, 0, 0, 0, 0]
    assert model.predict({"breed": "Timahdite"}) == 2


def test_valid_test_artifact_predicts_bias_at_mean():
    model = PolynomialRegressionModel(ModelArtifact.model_validate(make_artifact()))
    assert model.predict(VALID) == pytest.approx(1000.0)


@pytest.mark.parametrize("mutate", [
    lambda a: a["theta"].pop(),                      # theta must be n_poly + 1
    lambda a: a["raw_features"].append("colour"),
    lambda a: a["categorical_encoders"].pop("breed"),
    lambda a: a["scaling"]["std"].__setitem__(0, 0),
    lambda a: a["polynomial"]["powers"][1].pop(),
    lambda a: a["polynomial"]["powers"].append([0] * 10),  # bias row is not allowed in powers
    lambda a: a["categorical_encoders"]["breed"]["mapping"].update({"Inconnue": 9}),  # not an API value
    lambda a: a["categorical_encoders"]["breed"]["mapping"].clear(),
])
def test_inconsistent_artifacts_are_rejected(mutate):
    art = copy.deepcopy(make_artifact())
    mutate(art)
    with pytest.raises(Exception):
        ModelArtifact.model_validate(art)


def test_missing_and_broken_files(tmp_path):
    with pytest.raises(ArtifactError):
        load_artifact(tmp_path / "nope.json")
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    with pytest.raises(ArtifactError):
        load_artifact(bad)
