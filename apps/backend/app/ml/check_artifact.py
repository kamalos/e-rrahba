"""Sanity-check an exported artifact:  uv run python -m app.ml.check_artifact <path>"""
import sys

from app.ml.artifact import ArtifactError, load_artifact
from app.ml.polynomial_model import PolynomialRegressionModel

SAMPLE = dict(
    weight_kg=40, age_months=12, breed="Sardi", gender="Mâle", region="Casablanca-Settat",
    days_before_eid=7, demand_index=60, rainfall_index=250, livestock_supply=50, purchasing_power=50,
)

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "../../data/model/model_artifact.json"
    try:
        art = load_artifact(path)
    except ArtifactError as exc:
        sys.exit(f"FAILED: {exc}")
    print(f"OK: {art.name} | degree {art.polynomial.degree} | {len(art.theta)} terms")
    print("Encoded features:", art.encoded_feature_names())
    print("Prediction for the sample input (compare with your notebook!):", PolynomialRegressionModel(art).predict(SAMPLE))
