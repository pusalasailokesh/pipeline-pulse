import unittest
from datetime import datetime

from pipeline_pulse.audit import PipelineEvent, audit_events


def event(run_id, pipeline, name, timestamp):
    return PipelineEvent(run_id, pipeline, name, datetime.fromisoformat(timestamp))


class PipelinePulseTest(unittest.TestCase):
    def test_reports_failure_retry_and_sla(self):
        report = audit_events(
            [
                event("r1", "daily_load", "started", "2024-01-01T08:00:00"),
                event("r1", "daily_load", "retry", "2024-01-01T08:10:00"),
                event("r1", "daily_load", "retry", "2024-01-01T08:20:00"),
                event("r1", "daily_load", "retry", "2024-01-01T08:30:00"),
                event("r1", "daily_load", "failed", "2024-01-01T09:30:00"),
            ],
            sla_minutes=60,
            retry_limit=2,
        )

        issues = {finding["issue"] for finding in report["findings"]}
        self.assertIn("pipeline_failed", issues)
        self.assertIn("retry_storm", issues)
        self.assertIn("sla_breach", issues)

    def test_reports_missing_terminal_event(self):
        report = audit_events([
            event("r2", "api_sync", "started", "2024-01-01T08:00:00"),
        ])

        self.assertEqual(report["status"]["open"], 1)
        self.assertEqual(report["findings"][0]["issue"], "missing_terminal_event")


if __name__ == "__main__":
    unittest.main()

