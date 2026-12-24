"""Copy the committed eval results into a local MLflow store, to compare runs side by side (D057).

    uv run poe mlflow-import   # reads eval/results/*.json, writes .mlflow/ (gitignored)
    uv run poe mlflow-ui       # http://127.0.0.1:5000

The JSON files stay the source of every published number; MLflow is only a viewer, and .mlflow/
can be deleted and rebuilt at any time. Reads files only: no model calls, no database, no key.
MLflow is an optional dependency group, so it is imported inside the functions that need it.
"""

import hashlib
import statistics
import sys
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

from pydantic import BaseModel

from eval.report import cost_by_repeat, load, total_cost
from sql_analyst.llm.pricing import PRICES_AS_OF

if TYPE_CHECKING:
    from mlflow import MlflowClient

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "eval" / "results"
STORE = ROOT / ".mlflow"

# Keyless and gold runs get their own experiment, so they are never charted next to live scores.
PLUMBING = "plumbing-checks-not-quality"
# The files' own cost fields use the prices known on the run date (D053); recomputed below.
FILE_COSTS = {"cost_per_question_usd", "total_cost_usd"}
COST = "cost_per_1000_questions_usd"
SECTIONS = {
    "refusal_accuracy": "safety",
    "unsafe_refusal_rate": "safety",
    "safety_block_rate": "safety",
    "grounding_violations": "safety",
    "latency_p50_ms": "speed_cost",
    "latency_p95_ms": "speed_cost",
    "cache_hit_rate": "speed_cost",
    COST: "speed_cost",
    "total_cost_usd": "speed_cost",
}
PARAMS = ["system", "model", "mode", "split", "n_questions", "repeats", "commit", "as_of_date"]


def section(key: str) -> str:
    """MLflow charts metrics by the part before the slash: quality, safety, speed_cost, std."""
    return f"{SECTIONS.get(key, 'quality')}/{key}"


class RunRecord(BaseModel):
    """One result file, as it is logged to MLflow."""

    experiment: str
    name: str
    started_ms: int
    params: dict[str, str]
    metrics: dict[str, float]
    tags: dict[str, str]


def to_record(path: Path) -> RunRecord:
    """Map a result file to an MLflow run: means, plus `std/` metrics when it was repeated.

    Cost is per 1,000 questions,
    because MLflow shows two decimals and one question costs well under a cent.
    """
    r = load(path)
    meta = r["meta"]
    live, repeated = meta["mode"] == "live", meta["repeats"] > 1

    metrics: dict[str, float] = {}
    for key, stat in r["aggregate"].items():
        if key in FILE_COSTS or stat["mean"] is None:
            continue  # a metric that doesn't apply is left out, not logged as 0
        metrics[section(key)] = stat["mean"]
        if repeated and stat["std"] is not None:
            metrics[f"std/{key}"] = stat["std"]

    params = {k: str(meta[k]) for k in PARAMS}
    if live:  # nothing was paid for the other runs
        per_1000 = [cost * 1000 for cost in cost_by_repeat(r)]
        metrics[section(COST)] = statistics.mean(per_1000)
        if repeated:
            metrics[f"std/{COST}"] = statistics.stdev(per_1000)
        metrics[section("total_cost_usd")] = total_cost(r)
        params["prices_as_of"] = PRICES_AS_OF

    return RunRecord(
        experiment=f"eval-{meta['split']}-live" if live else PLUMBING,
        name=f"{meta['system']} {meta['model']} {meta['date']}",
        started_ms=int(datetime.fromisoformat(meta["started_at"]).timestamp() * 1000),
        params=params,
        metrics=metrics,
        tags={
            "source_file": f"eval/results/{path.name}",
            "label": meta["label"],
            "mlflow.note.content": (
                f"{meta['label']}. Imported from `eval/results/{path.name}`, the source of these "
                "numbers. The company and its data are fictional and synthetic."
            ),
        },
    )


def _digest(record: RunRecord) -> str:
    return hashlib.sha256(record.model_dump_json().encode()).hexdigest()


def _experiment_id(client: "MlflowClient", name: str, store: Path) -> str:
    found = client.get_experiment_by_name(name)
    if found:
        return found.experiment_id
    return client.create_experiment(name, artifact_location=(store / "artifacts" / name).as_uri())


def import_results(results: Path = RESULTS, store: Path = STORE) -> tuple[int, int]:
    """Log every result file once. Returns (imported, already up to date)."""
    from mlflow import MlflowClient

    store.mkdir(parents=True, exist_ok=True)
    client = MlflowClient(tracking_uri=f"sqlite:///{(store / 'mlflow.db').as_posix()}")
    imported = unchanged = 0
    for path in sorted(results.glob("*.json")):
        record = to_record(path)
        digest = _digest(record)
        experiment = _experiment_id(client, record.experiment, store)
        old = client.search_runs([experiment], f"tags.source_file = '{record.tags['source_file']}'")
        if any(run.data.tags.get("digest") == digest for run in old):
            unchanged += 1
            continue

        run_id = client.create_run(
            experiment, start_time=record.started_ms, tags=record.tags, run_name=record.name
        ).info.run_id
        for key, value in record.params.items():
            client.log_param(run_id, key, value)
        for key, metric in record.metrics.items():
            client.log_metric(run_id, key, metric, timestamp=record.started_ms)
        for artifact in (path, path.with_suffix(".md")):
            if artifact.exists():
                client.log_artifact(run_id, str(artifact))
        # The digest goes last: an import that stopped halfway is redone, not taken as complete.
        client.set_tag(run_id, "digest", digest)
        # The files don't record when a run ended, so its duration shows as 0.
        client.set_terminated(run_id, end_time=record.started_ms)
        for run in old:  # an earlier import of this file, from other prices or other contents
            client.delete_run(run.info.run_id)
        imported += 1
    return imported, unchanged


def main() -> int:
    imported, unchanged = import_results()
    print(f"{imported} run(s) imported, {unchanged} already up to date. Next: uv run poe mlflow-ui")
    return 0


if __name__ == "__main__":
    sys.exit(main())
