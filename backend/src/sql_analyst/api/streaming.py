"""Server-sent events for POST /api/ask/stream.

Event order: `step` (one per graph node, sent as soon as it finishes), `sql`, `rows`
(first 200), `answer`, `done`; or `error` instead of answer/done when the run fails.
"""

import json
import logging
import queue
import threading
from collections.abc import Iterator
from typing import Any

from fastapi.encoders import jsonable_encoder

from sql_analyst.agent.graph import Agent
from sql_analyst.agent.nodes.finalize import AgentResult
from sql_analyst.api.models import STREAM_ROWS, usage_of
from sql_analyst.observability import NodeEvent
from sql_analyst.safety.scope import UserScope

log = logging.getLogger("sql_analyst.api")


def sse(event: str, data: Any) -> str:
    payload = json.dumps(jsonable_encoder(data), ensure_ascii=False, separators=(",", ":"))
    return f"event: {event}\ndata: {payload}\n\n"


def run_to_end(
    agent: Agent, question: str, user: UserScope, session_id: str | None
) -> Iterator[NodeEvent | AgentResult]:
    """`agent.stream`, but the run finishes even if the reader goes away.

    The agent works in its own thread and this generator only reads from a queue. A visitor
    who closes the page mid-answer has already caused paid model calls; finishing the run
    stores it, so its cost counts toward the daily budget (D055).
    """
    items: queue.SimpleQueue[NodeEvent | AgentResult | Exception | None] = queue.SimpleQueue()

    def work() -> None:
        try:
            for item in agent.stream(question, user, session_id):
                items.put(item)
                if isinstance(item, AgentResult):  # logged here: the reader may be gone
                    log.info(
                        "ask finished",
                        extra={"run_id": item.run_id, "status": item.status, "stream": True},
                    )
        except Exception as e:  # logged here for the same reason, then passed to the reader
            log.exception("ask stream failed")
            items.put(e)
        finally:
            items.put(None)

    threading.Thread(target=work, name="ask-stream", daemon=True).start()
    while (item := items.get()) is not None:
        if isinstance(item, Exception):
            raise item
        yield item


def ask_events(
    agent: Agent, question: str, user: UserScope, session_id: str | None = None
) -> Iterator[str]:
    try:
        result: AgentResult | None = None
        for item in run_to_end(agent, question, user, session_id):
            if isinstance(item, NodeEvent):
                yield sse(
                    "step", {"node": item.node, "status": "done", "ms": item.ms, "note": item.note}
                )
            else:
                result = item
        assert result is not None
        if result.sql:
            yield sse("sql", {"sql": result.sql})
        if result.columns:
            yield sse(
                "rows",
                {
                    "columns": result.columns,
                    "rows": result.rows[:STREAM_ROWS],
                    "row_count": result.row_count,
                    "truncated": result.truncated,
                },
            )
        if result.status == "error":
            yield sse(
                "error", {"code": "agent_error", "message": result.answer, "run_id": result.run_id}
            )
            return
        yield sse(
            "answer",
            {
                "status": result.status,
                "text": result.answer,
                "assumptions": result.assumptions,
                "caveats": result.caveats,
                "chart": result.chart,
                "refusal_reason": result.refusal.reason if result.refusal else None,
                "suggestions": result.suggestions,
            },
        )
        yield sse("done", {"run_id": result.run_id, "usage": usage_of(result)})
    except Exception:  # the stream has started: report the failure as an event, not a 500
        yield sse(
            "error",
            {"code": "internal_error", "message": "Something went wrong. Please try again."},
        )
