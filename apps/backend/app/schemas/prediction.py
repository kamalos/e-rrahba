"""Request/response schemas (Pydantic). Field names are snake_case in the API."""
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.features import BREEDS, GENDERS, REGIONS


class PredictionCreate(BaseModel):
    """Exactly the features of the frontend form. Ranges match the frontend validation."""

    model_config = ConfigDict(extra="forbid")

    weight_kg: float = Field(ge=10, le=150, description="Weight in kg")
    age_months: float = Field(ge=3, le=60, description="Age in months")
    breed: Literal[*BREEDS]  # type: ignore[valid-type]
    gender: Literal[*GENDERS]  # type: ignore[valid-type]
    region: Literal[*REGIONS]  # type: ignore[valid-type]
    days_before_eid: int = Field(ge=0, le=365)
    demand_index: float = Field(ge=0, allow_inf_nan=False, description="Cultural demand index (dataset scale)")
    rainfall_index: float = Field(ge=0, allow_inf_nan=False, description="Rainfall index (dataset scale)")
    livestock_supply: float = Field(ge=0, allow_inf_nan=False, description="Estimated livestock supply (dataset scale)")
    purchasing_power: float = Field(ge=0, allow_inf_nan=False, description="Purchasing power index (dataset scale)")


class PredictionRead(PredictionCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    predicted_price: float = Field(description="Predicted price in Moroccan dirhams (DH)")
    created_at: datetime

    @field_validator("created_at")
    @classmethod
    def _assume_utc(cls, v: datetime) -> datetime:
        # SQLite returns naive datetimes; we always store UTC.
        return v if v.tzinfo else v.replace(tzinfo=timezone.utc)


class PredictionPage(BaseModel):
    items: list[PredictionRead]
    total: int
    limit: int
    offset: int


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    model_loaded: bool
    model_name: str | None = None
    detail: str | None = Field(default=None, description="Why the model is not loaded, if it is not")
    train_ranges: dict[str, list[float]] | None = Field(
        default=None, description="[min, max] of each numeric feature in the training data (from the artifact)"
    )
    supported_values: dict[str, list[str]] | None = Field(
        default=None, description="Categories (breed, gender, region) the loaded model was trained on"
    )
