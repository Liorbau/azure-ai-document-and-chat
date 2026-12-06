"""Logs every request with an id, status and duration, and stamps that id on every log line."""

import logging
import time
import uuid
from collections.abc import Awaitable, Callable
from contextvars import ContextVar

from fastapi import Request, Response

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s request_id=%(request_id)s %(message)s"
REQUEST_ID_HEADER = "X-Request-ID"
NO_REQUEST = "-"
CRASHED_STATUS = 500

_current_request_id: ContextVar[str] = ContextVar("request_id", default=NO_REQUEST)
logger = logging.getLogger("chatbot.http")


def configure_logging() -> logging.Logger:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter(LOG_FORMAT))
    handler.addFilter(_stamp_request_id)
    chatbot_logger = logging.getLogger("chatbot")
    chatbot_logger.setLevel(logging.INFO)
    chatbot_logger.addHandler(handler)
    return chatbot_logger


async def log_request(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    request_id = request.headers.get(REQUEST_ID_HEADER) or uuid.uuid4().hex[:12]
    _current_request_id.set(request_id)
    started_at = time.monotonic()
    try:
        response = await call_next(request)
    except Exception:
        _log_finished(request, CRASHED_STATUS, started_at)
        raise
    _log_finished(request, response.status_code, started_at)
    response.headers[REQUEST_ID_HEADER] = request_id
    return response


def _log_finished(request: Request, status: int, started_at: float) -> int:
    logger.info(
        "method=%s path=%s status=%s duration_ms=%d",
        request.method,
        request.url.path,
        status,
        (time.monotonic() - started_at) * 1000,
    )
    return status


def _stamp_request_id(record: logging.LogRecord) -> bool:
    record.request_id = _current_request_id.get()
    return True
