"""The MLflow copy of the eval results must say what the committed files and the docs say."""

import json

import pytest

from eval import mlflow_import, summary
from eval.mlflow_import import COST, PLUMBING, RESULTS, import_results, section, to_record

AGENT = RESULTS / "2026-11-01_agent_live_test_gpt-6-luna_n60_r3.json"
KEYLESS = RESULTS / "2026-10-30_baseline_keyless_dev_fake-keyless_n40_r1.json"


def test_metrics_match_the_published_summary():
    for run in summary.build()["runs"]:
        record = to_record(RESULTS / run["file"])
        assert record.experiment == "eval-test-live"
        for key, stat in run["metrics"].items():
            assert record.metrics.get(section(key)) == stat["mean"]
            assert record.metrics.get(f"std/{key}") == stat["std"]
        cost = run["cost_per_question_usd"]
        assert record.metrics[section(COST)] == pytest.approx(cost["mean"] * 1000, abs=1e-5)
        assert record.metrics[f"std/{COST}"] == pytest.approx(cost["std"] * 1000, abs=1e-5)


def test_only_live_runs_reach_the_live_experiments():
    for path in RESULTS.glob("*.json"):
        record = to_record(path)
        assert (record.experiment == PLUMBING) == (record.params["mode"] != "live")


def test_a_single_keyless_run_has_no_std_and_no_cost():
    record = to_record(KEYLESS)
    assert "PLUMBING ONLY" in record.tags["mlflow.note.content"]
    assert not [k for k in record.metrics if k.startswith("std/") or "usd" in k]


def test_import_is_repeatable_and_replaces_a_changed_file(tmp_path, monkeypatch):
    pytest.importorskip("mlflow", reason="optional group: uv run --group mlflow poe test")
    from mlflow import MlflowClient

    monkeypatch.setenv("MLFLOW_DISABLE_TELEMETRY", "true")
    results, store = tmp_path / "results", tmp_path / "store"
    results.mkdir()
    copy = results / AGENT.name
    copy.write_bytes(AGENT.read_bytes())
    assert import_results(results, store) == (1, 0)
    assert import_results(results, store) == (0, 1)

    monkeypatch.setattr(mlflow_import, "PRICES_AS_OF", "another day")
    assert import_results(results, store) == (1, 0)

    client = MlflowClient(tracking_uri=f"sqlite:///{(store / 'mlflow.db').as_posix()}")
    experiment = client.get_experiment_by_name("eval-test-live")
    (run,) = client.search_runs([experiment.experiment_id])
    assert run.data.params["prices_as_of"] == "another day"
    assert run.data.metrics["quality/ex_lenient"] == to_record(AGENT).metrics["quality/ex_lenient"]
    saved = client.download_artifacts(run.info.run_id, AGENT.name, str(tmp_path))
    with open(saved, encoding="utf-8") as f:
        assert json.load(f)["meta"]["system"] == "agent"
