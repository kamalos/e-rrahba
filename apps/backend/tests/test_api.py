from fastapi.testclient import TestClient

from app.main import create_app
from tests.conftest import VALID, build_settings


def test_health_with_model(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["model_loaded"] is True and body["model_name"] == "test-model" and body["detail"] is None
    assert "Sardi" in body["supported_values"]["breed"]
    assert body["train_ranges"]["weight_kg"] == [20.0, 80.0]


def test_health_without_model(client_no_model):
    body = client_no_model.get("/api/health").json()
    assert body["model_loaded"] is False
    assert "not found" in body["detail"]


def test_validation_errors(client):
    assert client.post("/api/predictions", json={**VALID, "weight_kg": 5}).status_code == 422
    assert client.post("/api/predictions", json={**VALID, "livestock_supply": -1}).status_code == 422
    assert client.post("/api/predictions", json={**VALID, "livestock_supply": 156.5}).status_code == 201  # dataset scale ok
    assert client.post("/api/predictions", json={**VALID, "breed": "Unknown"}).status_code == 422
    assert client.post("/api/predictions", json={**VALID, "extra": 1}).status_code == 422
    missing = {k: v for k, v in VALID.items() if k != "region"}
    assert client.post("/api/predictions", json=missing).status_code == 422


def test_successful_prediction_uses_scaling_and_bias_last(client):
    r = client.post("/api/predictions", json=VALID)
    assert r.status_code == 201
    body = r.json()
    assert body["predicted_price"] == 1000.0  # weight at the mean -> only the bias
    assert body["id"] == 1 and body["created_at"]
    # weight 50 -> z = 1 -> 1000 + 50
    assert client.post("/api/predictions", json={**VALID, "weight_kg": 50}).json()["predicted_price"] == 1050.0


def test_model_unavailable_returns_503_and_saves_nothing(client_no_model):
    r = client_no_model.post("/api/predictions", json=VALID)
    assert r.status_code == 503
    assert r.json()["detail"]["code"] == "model_unavailable"
    assert client_no_model.get("/api/predictions").json()["total"] == 0


def test_history_saved_newest_first_with_pagination(client):
    for w in (30, 40, 50):
        client.post("/api/predictions", json={**VALID, "weight_kg": w})
    page = client.get("/api/predictions").json()
    assert page["total"] == 3
    assert [i["weight_kg"] for i in page["items"]] == [50, 40, 30]
    page2 = client.get("/api/predictions", params={"limit": 2, "offset": 2}).json()
    assert [i["weight_kg"] for i in page2["items"]] == [30]
    assert client.get("/api/predictions", params={"limit": 0}).status_code == 422


def test_get_one_and_invalid_id(client):
    created = client.post("/api/predictions", json=VALID).json()
    got = client.get(f"/api/predictions/{created['id']}")
    assert got.status_code == 200 and got.json() == created
    missing = client.get("/api/predictions/999")
    assert missing.status_code == 404
    assert missing.json()["detail"]["code"] == "prediction_not_found"
    assert client.get("/api/predictions/abc").status_code == 422


def test_history_persists_after_restart(tmp_path):
    settings = build_settings(tmp_path, True)
    with TestClient(create_app(settings)) as c:
        c.post("/api/predictions", json=VALID)
    with TestClient(create_app(settings)) as c2:  # "restart"
        assert c2.get("/api/predictions").json()["total"] == 1


def test_cors_allows_configured_origin(client):
    r = client.options("/api/predictions", headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"})
    assert r.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_partial_category_coverage_returns_422_for_unsupported_value(tmp_path):
    import json
    from tests.conftest import make_artifact
    art = make_artifact()
    art["categorical_encoders"]["breed"]["mapping"].pop("Autre")      # model never saw "Autre"
    settings = build_settings(tmp_path, False)
    (tmp_path / "model_artifact.json").write_text(json.dumps(art), encoding="utf-8")
    with TestClient(create_app(settings)) as c:
        assert "Autre" not in c.get("/api/health").json()["supported_values"]["breed"]
        assert c.post("/api/predictions", json=VALID).status_code == 201
        r = c.post("/api/predictions", json={**VALID, "breed": "Autre"})
        assert r.status_code == 422 and r.json()["detail"]["code"] == "unsupported_value"
        assert c.get("/api/predictions").json()["total"] == 1
