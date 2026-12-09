"""Application factory: wires settings, database, ML service, CORS and routes."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import health, predictions
from app.core.config import Settings, get_settings
from app.core.database import Base, create_db_engine, create_session_factory
from app.models import prediction as _prediction_model  # noqa: F401  (registers the table)
from app.services.prediction_service import (
    ModelUnavailableError, PredictionError, PredictionService, UnsupportedInputError,
)


def init_state(app: FastAPI, settings: Settings):
    """Creates the DB tables, loads the model and stores both on `app.state`.

    Shared by the normal startup (lifespan, used with Uvicorn) and by the Appwrite
    function entrypoint (src/main.py), which has no ASGI lifespan. Returns the engine.
    """
    engine = create_db_engine(settings.database_url)
    Base.metadata.create_all(engine)  # simple init strategy: create missing tables
    app.state.session_factory = create_session_factory(engine)
    service = PredictionService(settings.model_artifact_path)
    service.load()
    app.state.prediction_service = service
    return engine


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        engine = init_state(app, settings)
        yield
        engine.dispose()

    app = FastAPI(title="Sheep Price Predictor API", version="0.1.0", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    @app.exception_handler(ModelUnavailableError)
    async def _model_unavailable(_: Request, exc: ModelUnavailableError):
        return JSONResponse(status_code=503, content={"detail": {"code": "model_unavailable", "message": str(exc)}})

    @app.exception_handler(UnsupportedInputError)
    async def _unsupported(_: Request, exc: UnsupportedInputError):
        return JSONResponse(status_code=422, content={"detail": {"code": "unsupported_value", "message": str(exc)}})

    @app.exception_handler(PredictionError)
    async def _prediction_error(_: Request, exc: PredictionError):
        return JSONResponse(status_code=500, content={"detail": {"code": "prediction_failed", "message": str(exc)}})

    app.include_router(health.router, prefix="/api")
    app.include_router(predictions.router, prefix="/api")
    return app


app = create_app()
