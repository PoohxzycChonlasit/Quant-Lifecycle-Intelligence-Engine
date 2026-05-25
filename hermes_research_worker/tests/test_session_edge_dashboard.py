"""Tests for Phase 63I session edge review dashboard."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "hermes_worker.py", *args],
        capture_output=True,
        text=True,
        cwd=str(Path(__file__).parent.parent),
    )


class TestSessionEdgeDashboard(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.out = self.tmp / "dashboard"
        self.review_out = self.tmp / "review"
        self.collector_out = self.tmp / "collector"
        self.intake_out = self.tmp / "intake"
        note = self.vault / "76_CONTRADICTION_MEMORY" / "REVIEWING" / "CM-20260525-CA5703.md"
        note.parent.mkdir(parents=True, exist_ok=True)
        note.write_text(
            "\n".join([
                "contradiction_id: CM-20260525-CA5703",
                "claim_a: 09h10h session shows positive asymmetry",
                "claim_b: Outside-session behavior structurally weak",
                "source_a: session research",
                "source_b: no_side_weakness_audit",
                "conflict_type: SESSION_EDGE",
                "severity: MEDIUM",
                "state: REVIEWING",
                "operator_review_required: true",
            ]),
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_dashboard_aggregates_review_collector_intake_and_governance(self) -> None:
        import session_edge_dashboard as sed

        result = sed.build_session_edge_dashboard(
            vault_dir=self.vault,
            output_dir=self.out,
            review_output_dir=self.review_out,
            collector_output_dir=self.collector_out,
            intake_output_dir=self.intake_out,
        )

        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["contradiction_id"], "CM-20260525-CA5703")
        self.assertEqual(result["contradiction_state"], "REVIEWING")
        self.assertEqual(result["evidence_requirement_count"], 8)
        self.assertEqual(result["collector_metric_count"], 10)
        self.assertEqual(result["intake_field_count"], 12)
        self.assertFalse(result["resolution_allowed"])
        self.assertEqual(result["recommended_next_action"], "collect_session_edge_evidence")
        self.assertEqual(result["review_status"], "REVIEWING")
        self.assertIn(result["governance_pressure"], {"WARNING", "NORMAL", "HIGH", "CRITICAL"})
        self.assertFalse(result["safety"]["truth_promoted"])
        self.assertFalse(result["safety"]["replay_executed"])
        self.assertTrue((self.out / "session_edge_dashboard.json").exists())
        self.assertTrue((self.out / "session_edge_dashboard_status.json").exists())
        for doc in sed.DASHBOARD_DOCS:
            self.assertTrue((self.vault / "85_SESSION_EDGE_DASHBOARD" / doc).exists())

    def test_telegram_card_contains_required_fields(self) -> None:
        from hermes_telegram_formatter import format_session_edge_dashboard_card

        card = format_session_edge_dashboard_card({
            "contradiction_state": "REVIEWING",
            "evidence_requirement_count": 8,
            "collector_metric_count": 10,
            "intake_field_count": 12,
            "resolution_allowed": False,
            "recommended_next_action": "collect_session_edge_evidence",
            "governance_pressure": "WARNING",
            "review_status": "REVIEWING",
        })

        self.assertIn("Session Edge Dashboard", card)
        self.assertIn("State: REVIEWING", card)
        self.assertIn("Evidence requirements: 8", card)
        self.assertIn("Collector metrics: 10", card)
        self.assertIn("Intake fields: 12", card)
        self.assertIn("Resolution allowed: NO", card)
        self.assertIn("Governance pressure: WARNING", card)
        self.assertIn("No truth promotion", card)

    def test_command_can_notify(self) -> None:
        import hermes_worker

        payload = {
            "status": "READY",
            "contradiction_id": "CM-20260525-CA5703",
            "contradiction_state": "REVIEWING",
            "evidence_requirement_count": 8,
            "collector_metric_count": 10,
            "intake_field_count": 12,
            "resolution_allowed": False,
            "recommended_next_action": "collect_session_edge_evidence",
            "governance_pressure": "WARNING",
            "review_status": "REVIEWING",
        }
        with (
            patch.object(hermes_worker, "build_session_edge_dashboard", return_value=payload),
            patch.object(hermes_worker, "anti_spam_decision", return_value={"should_send": True, "status": "SEND_ALLOWED"}),
            patch.object(hermes_worker, "send_telegram_notification", return_value={"ok": True, "notification_sent": True}) as send_mock,
        ):
            result = hermes_worker.cmd_session_edge_dashboard(notify_telegram=True)

        self.assertEqual(result["notification"]["notification_sent"], True)
        send_mock.assert_called_once()
        self.assertIn("Session Edge Dashboard", send_mock.call_args.args[0])

    def test_cli_flag_exposed(self) -> None:
        result = _run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--session-edge-dashboard", result.stdout)


if __name__ == "__main__":
    unittest.main()
