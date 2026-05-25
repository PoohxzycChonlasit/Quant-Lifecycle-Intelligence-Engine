"""Tests for Phase 63B contradiction governance Telegram cards."""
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


def _governance_result() -> dict:
    return {
        "status": "READY",
        "governance_pressure": "WARNING",
        "unresolved_count": 3,
        "resolved_count": 1,
        "runtime_promotion_blocked": False,
        "runtime_promotion_blockers": [],
        "truth_promotion_blocked": True,
        "truth_promotion_blockers": ["CM-20260525-35D74C"],
        "operator_action": "Operator review required: keep truth-promotion advisory blocked.",
        "safety": {
            "advisory_only": True,
            "truth_promoted": False,
            "auto_resolved": False,
            "runtime_modified": False,
            "replay_modified": False,
            "trading_modified": False,
        },
    }


class TestContradictionGovernanceTelegram(unittest.TestCase):
    def test_format_contradiction_governance_card_content(self) -> None:
        from hermes_telegram_formatter import format_contradiction_governance_card

        card = format_contradiction_governance_card(_governance_result())

        self.assertIn("Governance Pressure: WARNING", card)
        self.assertIn("Unresolved: 3", card)
        self.assertIn("Resolved: 1", card)
        self.assertIn("Runtime Promotion Blocked: NO", card)
        self.assertIn("Truth Promotion Blocked: YES", card)
        self.assertIn("Blocker: CM-20260525-35D74C", card)
        self.assertIn("Type: GOVERNANCE", card)
        self.assertIn("operator review required", card.lower())
        self.assertIn("Advisory only", card)
        self.assertIn("No truth promotion", card)
        self.assertIn("No replay execution", card)

    def test_alert_command_no_notify_does_not_send(self) -> None:
        import hermes_worker

        with (
            patch.object(hermes_worker, "contradiction_governance_status_check", return_value=_governance_result()),
            patch.object(hermes_worker, "send_telegram_notification") as send_mock,
        ):
            result = hermes_worker.cmd_contradiction_governance_alert(notify_telegram=False)

        self.assertEqual(result["governance_pressure"], "WARNING")
        self.assertIn("alert_message", result)
        self.assertIsNone(result.get("notification"))
        send_mock.assert_not_called()

    def test_alert_command_notify_sends_formatter_card(self) -> None:
        import hermes_worker

        with (
            patch.object(hermes_worker, "contradiction_governance_status_check", return_value=_governance_result()),
            patch.object(hermes_worker, "anti_spam_decision", return_value={"should_send": True, "status": "SEND_ALLOWED"}),
            patch.object(hermes_worker, "send_telegram_notification", return_value={"ok": True, "notification_sent": True}) as send_mock,
        ):
            result = hermes_worker.cmd_contradiction_governance_alert(notify_telegram=True)

        self.assertEqual(result["notification"]["notification_sent"], True)
        send_mock.assert_called_once()
        sent_message = send_mock.call_args.args[0]
        self.assertIn("Governance Pressure: WARNING", sent_message)
        self.assertIn("CM-20260525-35D74C", sent_message)

    def test_cli_flag_exposed(self) -> None:
        result = _run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--contradiction-governance-alert", result.stdout)


if __name__ == "__main__":
    unittest.main()
