import logging
from contextlib import asynccontextmanager
from uuid import UUID, uuid4

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import get_settings

settings = get_settings()
logging.basicConfig(
    level=settings.log_level.upper(),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("faceattend.recognition")


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info(
        "service_starting service=%s environment=%s",
        settings.service_name,
        settings.environment,
    )
    yield
    logger.info("service_stopping service=%s", settings.service_name)


app = FastAPI(
    title="FaceAttend Recognition Service",
    version="0.1.0",
    description="Recognition service foundation; model-backed recognition is disabled.",
    lifespan=lifespan,
)


@app.middleware("http")
async def correlation_id_middleware(request: Request, call_next):
    supplied = request.headers.get("X-Correlation-ID")
    try:
        parsed = UUID(supplied) if supplied is not None else None
        correlation_id = (
            str(parsed)
            if parsed is not None and str(parsed) == supplied.lower()
            else str(uuid4())
        )
    except ValueError:
        correlation_id = str(uuid4())

    request.state.correlation_id = correlation_id
    response = await call_next(request)
    response.headers["X-Correlation-ID"] = correlation_id
    return response


@app.get("/health/live", tags=["health"])
async def liveness():
    return {"status": "alive", "service": settings.service_name}


@app.get("/health/ready", tags=["health"])
async def readiness():
    return {
        "status": "ready",
        "service": settings.service_name,
        "recognition": {
            "enabled": False,
            "state": "disabled_pending_model_approval",
        },
    }


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception):
    logger.error(
        "unhandled_service_error correlation_id=%s type=%s",
        getattr(request.state, "correlation_id", "unknown"),
        type(exc).__name__,
    )
    return JSONResponse(
        status_code=500,
        content={
            "type": "about:blank",
            "title": "Internal Server Error",
            "status": 500,
            "detail": "The service could not complete the request.",
        },
    )
