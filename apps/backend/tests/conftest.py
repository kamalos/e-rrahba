"""Test fixtures. The artifact below is TEST-ONLY (hand-made, tiny): it is never used by the real app."""
import json

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.features import BREEDS, GENDERS, REGIONS
from app.main import create_app

RAW = ["weight_kg", "age_months", "breed", "gender", "region", "days_before_eid",
       "demand_index", "rainfall_index", "livestock_supply", "purchasing_power"]
N = len(RAW)


def make_artifact() -> dict:
    """Degree 1, all ordinal codes: price = 1000 + 50 * (weight_kg - 40) / 10."""
    mean, std = [0.0] * N, [1.0] * N
    mean[0], std[0] = 40.0, 10.0
    theta = [0.0] * N + [1000.0]  # bias last
    theta[0] = 50.0
    return {
        "schema_version": 1,
        "name": "test-model",
        "raw_features": RAW,
        "categorical_encoders": {
            "breed": {"type": "ordinal", "mapping": {b: i for i, b in enumerate(BREEDS)}},
            "gender": {"type": "ordinal", "mapping": {g: i for i, g in enumerate(GENDERS)}},
            "region": {"type": "ordinal", "mapping": {r: i for i, r in enumerate(REGIONS)}},
        },
        "polynomial": {"degree": 1, "powers": [[1 if i == j else 0 for j in range(N)] for i in range(N)]},
        "scaling": {"mean": mean, "std": std},
        "theta": theta,
        "metadata": {"train_ranges": {"weight_kg": [20.0, 80.0], "demand_index": [0.0, 1.0]}},
    }


VALID = dict(weight_kg=40, age_months=12, breed="Sardi", gender="Mâle", region="Casablanca-Settat",
             days_before_eid=172, demand_index=0.15, rainfall_index=0.55, livestock_supply=156, purchasing_power=12.1)


def build_settings(tmp_path, with_model: bool) -> Settings:
    artifact = tmp_path / "model_artifact.json"
    if with_model:
        artifact.write_text(json.dumps(make_artifact()), encoding="utf-8")
    return Settings(
        database_url=f"sqlite:///{tmp_path / 'test.db'}",  # separate test DB
        model_artifact_path=str(artifact),
        allowed_origins="http://localhost:5173",
    )


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(build_settings(tmp_path, True))) as c:
        yield c


@pytest.fixture
def client_no_model(tmp_path):
    with TestClient(create_app(build_settings(tmp_path, False))) as c:
        yield c
