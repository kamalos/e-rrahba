from typing import Iterator

from fastapi import Request
from sqlalchemy.orm import Session

from app.services.prediction_service import PredictionService


def get_db(request: Request) -> Iterator[Session]:
    with request.app.state.session_factory() as session:
        yield session


def get_prediction_service(request: Request) -> PredictionService:
    return request.app.state.prediction_service
