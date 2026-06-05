from __future__ import annotations

import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any


TERMINAL_EVENTS = {"success", "failed"}


@dataclass(frozen=True)
class PipelineEvent:
    run_id: str
    pipeline: str
    event: str
    timestamp: datetime


def parse_event(payload: dict[str, Any]) -> PipelineEvent:
    return PipelineEvent(
        run_id=payload["run_id"],
        pipeline=payload["pipeline"],
        event=payload["event"],
        timestamp=datetime.fromisoformat(payload["timestamp"]),
    )


def load_events(path: str | Path) -> list[PipelineEvent]:
    with Path(path).open(encoding="utf-8") as handle:
        return [parse_event(json.loads(line)) for line in handle if line.strip()]


def audit_events(
    events: list[PipelineEvent], sla_minutes: int = 60, retry_limit: int = 2
) -> dict[str, Any]:
    by_run: dict[str, list[PipelineEvent]] = defaultdict(list)
    for event in events:
        by_run[event.run_id].append(event)

    findings: list[dict[str, Any]] = []
    status_counter = Counter()

    for run_id, run_events in sorted(by_run.items()):
        ordered = sorted(run_events, key=lambda item: item.timestamp)
        pipeline = ordered[0].pipeline
        event_names = [item.event for item in ordered]
        terminal = next((item for item in reversed(ordered) if item.event in TERMINAL_EVENTS), None)
        retries = event_names.count("retry")

        if terminal is None:
            status_counter["open"] += 1
            findings.append(
                {
                    "run_id": run_id,
                    "pipeline": pipeline,
                    "severity": "high",
                    "issue": "missing_terminal_event",
                }
            )
        elif terminal.event == "failed":
            status_counter["failed"] += 1
            findings.append(
                {
                    "run_id": run_id,
                    "pipeline": pipeline,
                    "severity": "high",
                    "issue": "pipeline_failed",
                }
            )
        else:
            status_counter["success"] += 1

        duration_minutes = int((ordered[-1].timestamp - ordered[0].timestamp).total_seconds() // 60)
        if duration_minutes > sla_minutes:
            findings.append(
                {
                    "run_id": run_id,
                    "pipeline": pipeline,
                    "severity": "medium",
                    "issue": "sla_breach",
                    "duration_minutes": duration_minutes,
                }
            )

        if retries > retry_limit:
            findings.append(
                {
                    "run_id": run_id,
                    "pipeline": pipeline,
                    "severity": "medium",
                    "issue": "retry_storm",
                    "retry_count": retries,
                }
            )

    return {
        "runs": len(by_run),
        "status": dict(status_counter),
        "findings": findings,
    }

