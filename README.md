# Pipeline Pulse

Pipeline Pulse turns structured pipeline events into a compact reliability report. It is built for batch workflows where teams need to know which runs are late, failed, retried too often, or missing a terminal event.

The project is intentionally small and local-first. It works well as a pre-commit demo, a CI check, or a prototype for a richer observability service.

## What It Answers

- Which pipeline runs failed?
- Which runs breached an SLA?
- Which runs retried more than expected?
- Which started but never emitted a `success` or `failed` event?

## Quick Start

```bash
python -m pipeline_pulse.cli examples/events.jsonl --sla-minutes 60 --retry-limit 2
```

## Event Format

```json
{"run_id":"raw-to-curated-001","pipeline":"raw_to_curated","event":"started","timestamp":"2024-06-01T08:00:00"}
{"run_id":"raw-to-curated-001","pipeline":"raw_to_curated","event":"success","timestamp":"2024-06-01T08:23:00"}
```

## Run Tests

```bash
python -m unittest discover -s tests
```

