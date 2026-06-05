from __future__ import annotations

import argparse
import json

from .audit import audit_events, load_events


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Audit structured pipeline events.")
    parser.add_argument("events_file", help="JSONL file containing pipeline events")
    parser.add_argument("--sla-minutes", type=int, default=60)
    parser.add_argument("--retry-limit", type=int, default=2)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    report = audit_events(
        load_events(args.events_file),
        sla_minutes=args.sla_minutes,
        retry_limit=args.retry_limit,
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

