"""All database queries live here, so routes stay thin."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.prediction import Prediction


def create(db: Session, features: dict, predicted_price: float) -> Prediction:
    row = Prediction(**features, predicted_price=predicted_price)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def list_newest_first(db: Session, limit: int, offset: int) -> tuple[list[Prediction], int]:
    total = db.scalar(select(func.count()).select_from(Prediction)) or 0
    stmt = select(Prediction).order_by(Prediction.created_at.desc(), Prediction.id.desc()).limit(limit).offset(offset)
    return list(db.scalars(stmt)), total


def get(db: Session, prediction_id: int) -> Prediction | None:
    return db.get(Prediction, prediction_id)
