import contextvars
import json
import logging
import re
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import get_settings

settings = get_settings()
SAFE_CORRELATION_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}")
correlation_id_context: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "faceattend_correlation_id", default=None
)


class StructuredJsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        timestamp = (
            datetime.fromtimestamp(record.created, tz=timezone.utc)
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z")
        )
        payload = {
            "timestamp": timestamp,
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "correlation_id": correlation_id_context.get(),
        }
        if record.exc_info:
            payload["exception_type"] = record.exc_info[0].__name__
        return json.dumps(payload, separators=(",", ":"), ensure_ascii=False)


handler = logging.StreamHandler()
handler.setFormatter(StructuredJsonFormatter())
logging.basicConfig(level=settings.log_level.upper(), handlers=[handler], force=True)
logger = logging.getLogger("faceattend.recognition")


def normalize_correlation_id(supplied: str | None) -> str:
    if supplied is not None and SAFE_CORRELATION_ID.fullmatch(supplied):
        return supplied
    return str(uuid4())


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
    correlation_id = normalize_correlation_id(request.headers.get("X-Correlation-ID"))
    request.state.correlation_id = correlation_id
    context_token = correlation_id_context.set(correlation_id)
    try:
        response = await call_next(request)
        response.headers["X-Correlation-ID"] = correlation_id
        return response
    finally:
        correlation_id_context.reset(context_token)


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
        "unhandled_service_error type=%s",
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
