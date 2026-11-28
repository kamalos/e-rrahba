from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_prediction_service
from app.repositories import prediction_repository as repo
from app.schemas.prediction import PredictionCreate, PredictionPage, PredictionRead
from app.services.prediction_service import PredictionService

router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.post("", response_model=PredictionRead, status_code=status.HTTP_201_CREATED)
def create_prediction(
    payload: PredictionCreate,
    db: Session = Depends(get_db),
    service: PredictionService = Depends(get_prediction_service),
) -> PredictionRead:
    # Domain errors (model unavailable / invalid output) become HTTP errors in main.py.
    price = service.predict(payload)
    row = repo.create(db, payload.model_dump(), price)
    return PredictionRead.model_validate(row)


@router.get("", response_model=PredictionPage)
def list_predictions(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> PredictionPage:
    rows, total = repo.list_newest_first(db, limit, offset)
    return PredictionPage(items=[PredictionRead.model_validate(r) for r in rows], total=total, limit=limit, offset=offset)


@router.get("/{prediction_id}", response_model=PredictionRead)
def get_prediction(prediction_id: int, db: Session = Depends(get_db)) -> PredictionRead:
    row = repo.get(db, prediction_id)
    if row is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "prediction_not_found", "message": f"Prediction {prediction_id} does not exist."},
        )
    return PredictionRead.model_validate(row)
