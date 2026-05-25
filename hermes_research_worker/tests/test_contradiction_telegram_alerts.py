"""Tests for Phase 62E contradiction review Telegram alerts."""
from __future__ import annotations

import subprocess
import sys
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


def _queue_result() -> dict:
    return {
        "status": "READY",
        "queue_count": 4,
        "top_priority_contradiction": {
            "contradiction_id": "CM-20260525-82B9C8",
            "severity": "HIGH",
            "conflict_type": "EXECUTABILITY",
            "claim_a": "Signal-mode paper results suggest edge",
            "claim_b": "Executable reality monitor shows no executable evidence yet",
            "priority_reasons": [
                "severity:HIGH",
                "graph_links:4",
                "evidence_docs:4",
                "executable_runtime_evidence",
            ],
            "evidence_doc_count": 4,
            "graph_link_count": 4,
            "operator_action": "Review evidence manually; do not resolve automatically.",
        },
        "safety": {
            "advisory_only": True,
            "truth_promoted": False,
            "auto_resolved": False,
            "runtime_modified": False,
            "replay_modified": False,
            "trading_modified": False,
        },
    }


class TestContradictionTelegramAlerts(unittest.TestCase):
    def test_format_contradiction_review_card_content(self) -> None:
        from hermes_telegram_formatter import format_contradiction_review_card

        card = format_contradiction_review_card(_queue_result())

        self.assertIn("Contradiction Review Alert", card)
        self.assertIn("CM-20260525-82B9C8", card)
        self.assertIn("Severity: HIGH", card)
        self.assertIn("Conflict: EXECUTABILITY", card)
        self.assertIn("Evidence docs: 4", card)
        self.assertIn("executable_runtime_evidence", card)
        self.assertIn("Review evidence manually", card)
        self.assertIn("Advisory only", card)
        self.assertIn("No truth promotion", card)
        self.assertIn("No replay execution", card)
        self.assertNotIn("{", card)

    def test_alert_command_no_notify_does_not_send(self) -> None:
        import hermes_worker

        with (
            patch.object(hermes_worker, "build_contradiction_review_queue", return_value=_queue_result()),
            patch.object(hermes_worker, "send_telegram_notification") as send_mock,
        ):
            result = hermes_worker.cmd_contradiction_review_alert(notify_telegram=False)

        self.assertEqual(result["top_priority_contradiction"]["contradiction_id"], "CM-20260525-82B9C8")
        self.assertIn("alert_message", result)
        self.assertIsNone(result.get("notification"))
        send_mock.assert_not_called()

    def test_alert_command_notify_uses_formatter_and_send(self) -> None:
        import hermes_worker

        with (
            patch.object(hermes_worker, "build_contradiction_review_queue", return_value=_queue_result()),
            patch.object(hermes_worker, "anti_spam_decision", return_value={"should_send": True, "status": "SEND_ALLOWED"}),
            patch.object(hermes_worker, "send_telegram_notification", return_value={"ok": True, "notification_sent": True}) as send_mock,
        ):
            result = hermes_worker.cmd_contradiction_review_alert(notify_telegram=True)

        self.assertEqual(result["notification"]["notification_sent"], True)
        send_mock.assert_called_once()
        sent_message = send_mock.call_args.args[0]
        self.assertIn("Contradiction Review Alert", sent_message)
        self.assertIn("CM-20260525-82B9C8", sent_message)

    def test_cli_flag_exposed(self) -> None:
        result = _run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--contradiction-review-alert", result.stdout)


if __name__ == "__main__":
    unittest.main()
