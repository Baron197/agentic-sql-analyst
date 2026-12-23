"""Error log lines: enough to find the bug, without the message (no database)."""

import json
import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from sql_analyst.api.logs import JsonFormatter, RequestLogMiddleware
from sql_analyst.api.ratelimit import SlidingWindowLimiter


@pytest.fixture
def lines():
    """The JSON log lines written during the test."""
    out: list[dict] = []

    class Capture(logging.Handler):
        def emit(self, record):
            out.append(json.loads(JsonFormatter().format(record)))

    logger, handler = logging.getLogger("sql_analyst.api"), Capture()
    level = logger.level
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    yield out
    logger.removeHandler(handler)
    logger.setLevel(level)


def test_a_failed_request_is_logged_with_type_and_place_but_no_message(lines):
    app = FastAPI()
    app.add_middleware(RequestLogMiddleware)

    def broken_clock():
        raise ValueError("a question a visitor typed")

    @app.get("/boom")
    def boom():
        SlidingWindowLimiter(1, clock=broken_clock).allow("a")

    r = TestClient(app, raise_server_exceptions=False).get("/boom")
    assert r.status_code == 500
    (line,) = lines
    assert line["path"] == "/boom" and line["status"] == 500 and line["request_id"]
    assert line["error"] == "ValueError"
    assert line["at"].startswith("api/ratelimit.py:") and line["at"].endswith(" allow")
    assert "visitor typed" not in json.dumps(line)
