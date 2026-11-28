from fastapi import APIRouter, Depends

from app.api.deps import get_prediction_service
from app.schemas.prediction import HealthResponse
from app.services.prediction_service import PredictionService

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health(service: PredictionService = Depends(get_prediction_service)) -> HealthResponse:
    # The API itself is up; `model_loaded` tells whether predictions are possible.
    return HealthResponse(model_loaded=service.is_ready, model_name=service.model_name,
                          detail=service.load_error, supported_values=service.supported_values,
                          train_ranges=service.train_ranges)
