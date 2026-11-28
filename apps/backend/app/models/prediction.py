"""Database table for saved predictions (inputs + result + timestamp)."""
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    weight_kg: Mapped[float] = mapped_column(Float)
    age_months: Mapped[float] = mapped_column(Float)
    breed: Mapped[str] = mapped_column(String(50))
    gender: Mapped[str] = mapped_column(String(20))
    region: Mapped[str] = mapped_column(String(80))
    days_before_eid: Mapped[int] = mapped_column(Integer)
    demand_index: Mapped[float] = mapped_column(Float)
    rainfall_index: Mapped[float] = mapped_column(Float)
    livestock_supply: Mapped[float] = mapped_column(Float)
    purchasing_power: Mapped[float] = mapped_column(Float)
    predicted_price: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, index=True)
