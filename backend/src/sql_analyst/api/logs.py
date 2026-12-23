"""JSON structured logs: one line per request, plus one per finished run (with its run_id).

Never logged: questions, answers, passwords, cookies, or tokens. An exception is logged as
its type and the line of our code that raised it, without its message: a message can quote
the question or a result value.
"""

import json
import logging
import sys
import time
import traceback
import uuid
from datetime import UTC, datetime
from pathlib import Path

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

_FIELDS = ("request_id", "method", "path", "status", "ms", "user_id", "run_id", "stream", "code")


_PACKAGE = Path(__file__).resolve().parents[1]


def where(error: BaseException) -> str | None:
    """The innermost frame inside this package, e.g. 'agent/nodes/sql.py:140 execute'."""
    for frame in reversed(traceback.extract_tb(error.__traceback__)):
        path = Path(frame.filename)
        if path.is_relative_to(_PACKAGE):
            return f"{path.relative_to(_PACKAGE).as_posix()}:{frame.lineno} {frame.name}"
    return None


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        line = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname.lower(),
            "logger": record.name,
            "msg": record.getMessage(),
        }
        line.update({k: getattr(record, k) for k in _FIELDS if hasattr(record, k)})
        if record.exc_info and (error := record.exc_info[1]):
            line["error"] = type(error).__name__
            line["at"] = where(error)
        return json.dumps(line, default=str)


def configure_logging(level: int = logging.INFO) -> None:
    logger = logging.getLogger("sql_analyst.api")
    if not any(isinstance(h.formatter, JsonFormatter) for h in logger.handlers):
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
    logger.setLevel(level)
    logger.propagate = False


class RequestLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("x-request-id") or uuid.uuid4().hex[:16]
        request.state.request_id = request_id
        started = time.perf_counter()
        log = logging.getLogger("sql_analyst.api")

        def fields(status: int) -> dict[str, object]:
            return {
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status": status,
                "ms": round((time.perf_counter() - started) * 1000, 1),
                "user_id": getattr(request.state, "user_id", None),
                "run_id": getattr(request.state, "run_id", None),
            }

        try:
            response = await call_next(request)
        except Exception:  # becomes a plain 500 further out; without this it had no log line
            log.exception("request failed", extra=fields(500))
            raise
        response.headers["X-Request-ID"] = request_id
        log.info("request", extra=fields(response.status_code))
        return response
