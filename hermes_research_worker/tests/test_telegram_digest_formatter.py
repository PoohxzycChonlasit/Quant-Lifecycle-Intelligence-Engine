"""Tests for Phase 48 beautiful Telegram digest formatting and anti-spam."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


class _Task:
    task_id = "TQ-REPLAY-000-WEAK-SIGNALS"
    title = "Collect replay evidence for weak signals"


def _research_state() -> dict:
    return {
        "phase": "Weak-signal replay collection",
        "maturity_score": 15,
        "weak_signal_count": 13,
        "fact_count": 0,
        "active_blockers": ["blocker one", "blocker two", "blocker three", "blocker four"],
        "next_best_actions": ["Collect replay evidence for 13 weak signals before promotion."],
    }


def _task_frontier() -> dict:
    return {
        "total_tasks": 19,
        "ready_tasks": [1] * 14,
        "blocked_tasks": [1] * 3,
        "highest_utility_task": _Task(),
        "next_operator_action": "Collect replay evidence for 13 weak signals.",
    }


class TelegramDigestFormatterTests(unittest.TestCase):
    def test_combined_research_card_has_sections_without_key_value_dump(self):
        from hermes_telegram_formatter import format_research_brief

        message = format_research_brief(_research_state(), _task_frontier())

        self.assertIn("Hermes Research Brief", message)
        self.assertIn("📍 Phase", message)
        self.assertIn("📊 State", message)
        self.assertIn("📌 Task Frontier", message)
        self.assertIn("🛡️ Authority", message)
        self.assertIn("Advisory only", message)
        for raw in ["phase=", "maturity_score=", "weak_signals=", "total_tasks=", "highest_utility_task="]:
            self.assertNotIn(raw, message)
        self.assertLessEqual(len(message.splitlines()), 18)

    def test_daily_digest_card_has_advisory_footer(self):
        from hermes_telegram_formatter import format_daily_digest_card

        message = format_daily_digest_card({
            "proposals_count": 2,
            "external_queued": 3,
            "contradiction_count": 1,
            "frontier_count": 5,
            "top_frontier": "FRONTIER_OBSERVABILITY",
            "operator_next_action": "Review queue priority observability.",
        })

        self.assertIn("Hermes Daily Cognition Digest", message)
        self.assertIn("🛡️ Authority", message)
        self.assertIn("No trading", message)
        self.assertNotIn("{", message)
        self.assertNotIn("proposals_count=", message)

    def test_duplicate_summary_suppression_and_rate_limit(self):
        from hermes_telegram_formatter import anti_spam_decision

        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "sent.json"
            first = anti_spam_decision("research-state", "same message", marker_path=marker, now=1000, rate_limit_seconds=60)
            second = anti_spam_decision("research-state", "same message", marker_path=marker, now=1010, rate_limit_seconds=60)
            third = anti_spam_decision("research-state", "changed message", marker_path=marker, now=1020, rate_limit_seconds=60)

        self.assertTrue(first["should_send"])
        self.assertEqual(second["status"], "SUPPRESSED_DUPLICATE")
        self.assertFalse(second["should_send"])
        self.assertEqual(third["status"], "SUPPRESSED_RATE_LIMIT")
        self.assertFalse(third["should_send"])

    def test_proposal_and_bridge_previews_are_cards(self):
        from hermes_telegram_formatter import format_external_bridge_card, format_proposal_cards

        proposal_msg = format_proposal_cards([{"title": "Queue Priority Observability Frontier", "confidence": "weak_signal"}])
        bridge_msg = format_external_bridge_card({
            "bridge_count": 1,
            "bridge_syntheses": [{
                "title": "Queue Priority Observability Frontier",
                "matched_frontiers": ["FRONTIER_OBSERVABILITY"],
                "matched_internal_entities": ["ENTITY_OBSERVABILITY_GAP"],
            }],
        })

        self.assertIn("Emergent Proposal", proposal_msg)
        self.assertIn("External Bridge", bridge_msg)
        self.assertIn("Advisory only", proposal_msg)
        self.assertIn("Operator review", bridge_msg)
        self.assertNotIn("truth_status=", proposal_msg)
        self.assertNotIn("bridge_count=", bridge_msg)

    def test_unconfigured_telegram_is_handled_without_secrets(self):
        import hermes_worker

        with (
            patch.object(hermes_worker, "anti_spam_decision", return_value={
                "should_send": True,
                "status": "SEND_ALLOWED",
                "secrets_printed": False,
            }),
            patch.object(hermes_worker, "send_telegram_notification", return_value={
                "ok": False,
                "status": "NOT_CONFIGURED",
                "notification_sent": False,
            }),
        ):
            result = hermes_worker.cmd_notify_summary("research-state")

        self.assertEqual(result["notification"]["status"], "NOT_CONFIGURED")
        self.assertFalse(result["notification"]["notification_sent"])
        self.assertTrue(result["secrets_printed"] is False)

    def test_preview_writer_outputs_safe_markdown(self):
        from hermes_telegram_formatter import write_telegram_preview

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "preview.md"
            result = write_telegram_preview("research-state", "🧠 Hermes Research Brief", preview_path=path)
            text = path.read_text(encoding="utf-8")

        self.assertTrue(result["preview_written"])
        self.assertIn("Hermes Research Brief", text)
        self.assertEqual(result["secrets_printed"], False)

    def test_preview_command_reconfigures_stdout_for_emoji(self):
        import hermes_worker

        class FakeStdout:
            encoding = "cp1252"

            def __init__(self):
                self.reconfigure_kwargs = None
                self.buffer = []

            def reconfigure(self, **kwargs):
                self.reconfigure_kwargs = kwargs

            def write(self, text):
                self.buffer.append(text)

            def flush(self):
                pass

        fake = FakeStdout()
        with (
            patch("sys.stdout", fake),
            patch.object(hermes_worker, "_telegram_preview_message", return_value="🧠 Hermes Research Brief"),
            patch.object(hermes_worker, "write_telegram_preview", return_value={
                "preview_written": True,
                "preview_path": "preview.md",
                "message": "🧠 Hermes Research Brief",
                "secrets_printed": False,
            }),
        ):
            hermes_worker.cmd_telegram_preview("research-state")

        self.assertEqual(fake.reconfigure_kwargs["encoding"], "utf-8")
        self.assertEqual(fake.reconfigure_kwargs["errors"], "replace")

    def test_marker_file_never_contains_message_body_or_secrets(self):
        from hermes_telegram_formatter import anti_spam_decision

        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "sent.json"
            anti_spam_decision("research-state", "token=123456:SECRET chat_id=999", marker_path=marker, now=1000)
            payload = json.loads(marker.read_text(encoding="utf-8"))

        self.assertNotIn("SECRET", json.dumps(payload))
        self.assertNotIn("chat_id", json.dumps(payload))


if __name__ == "__main__":
    unittest.main()
