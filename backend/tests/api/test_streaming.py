"""The answer stream when the reader leaves or a node crashes (keyless, no database)."""

import json
import time

from backend.tests.agent.conftest import (
    ANALYST,
    ORDERS_SQL,
    ScriptedLLM,
    StubExecutor,
    make_agent,
)
from sql_analyst.agent.schemas import AnswerDraft, ChartSpec, SQLDraft
from sql_analyst.api.streaming import ask_events


class MemoryStore:
    def __init__(self):
        self.records = []

    def save(self, record):
        self.records.append(record)


def _llm():
    return ScriptedLLM(
        {
            SQLDraft: [SQLDraft(decision="answer", sql=ORDERS_SQL)],
            AnswerDraft: [
                AnswerDraft(
                    template="There were {{r0.orders}} orders.",
                    chart=ChartSpec(type="kpi", y="orders"),
                )
            ],
        }
    )


def test_a_dropped_stream_still_finishes_and_stores_the_run():
    store = MemoryStore()
    agent = make_agent(_llm(), StubExecutor((["orders"], [[5]])), run_store=store)
    stream = ask_events(agent, "How many orders are there?", ANALYST)
    assert next(stream).startswith("event: step")
    stream.close()  # what the server does when the visitor closes the page

    deadline = time.monotonic() + 10
    while not store.records and time.monotonic() < deadline:
        time.sleep(0.01)
    (record,) = store.records
    assert record["status"] == "answered" and record["usage"]["llm_calls"] == 2


def test_a_crash_ends_the_stream_with_a_generic_error_and_stores_the_run():
    store = MemoryStore()
    agent = make_agent(_llm(), StubExecutor(RuntimeError("secret detail")), run_store=store)
    last = list(ask_events(agent, "How many orders are there?", ANALYST))[-1]
    assert last.startswith("event: error")
    assert json.loads(last.split("data: ")[1])["code"] == "internal_error"
    assert "secret detail" not in last
    assert [r["status"] for r in store.records] == ["error"]
