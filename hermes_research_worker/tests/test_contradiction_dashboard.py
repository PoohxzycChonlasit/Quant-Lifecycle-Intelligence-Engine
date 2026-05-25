"""Tests for Phase 62I contradiction dashboard summary."""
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


class TestContradictionDashboard(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.out = self.tmp / "dashboard"
        self.graph_out = self.tmp / "graph"
        self.queue_out = self.tmp / "queue"
        self.resolution_out = self.tmp / "resolution"

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def _write_contradiction(self, cid: str, state: str, severity: str, source_a: str, source_b: str) -> None:
        path = self.vault / "76_CONTRADICTION_MEMORY" / state / f"{cid}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "\n".join([
                f"# {cid}",
                "",
                f"contradiction_id: {cid}",
                "claim_a: A",
                "claim_b: B",
                f"source_a: {source_a}",
                f"source_b: {source_b}",
                "conflict_type: EXECUTABILITY",
                f"severity: {severity}",
                f"state: {state}",
                f"operator_review_required: {'true' if state == 'OPEN' else 'false'}",
                "created_at: 2026-05-25T00:00:00Z",
                "updated_at: 2026-05-25T00:00:00Z",
                "no_truth_promotion: true",
                "auto_resolution: false",
            ]),
            encoding="utf-8",
        )

    def _write_resolution_note(self) -> None:
        path = self.vault / "79_CONTRADICTION_RESOLUTION" / "CR-CM-RES-RESOLVED.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "\n".join([
                "# Contradiction Resolution Note - CM-RES",
                "",
                "contradiction_id: CM-RES",
                "previous_state: REVIEWING",
                "new_state: RESOLVED",
                "operator_reason: Operator clarified governance.",
                'linked_decisions: ["57_DECISION_MEMORY/DM-1.md"]',
                'linked_evidence: ["06_EVIDENCE/e.md"]',
                'linked_frontiers: ["FRONTIER_ALPHA"]',
                "review_timestamp: 2026-05-25T00:00:00Z",
                "resolution_summary: Operator clarified governance.",
            ]),
            encoding="utf-8",
        )

    def test_dashboard_builds_compact_operator_summary(self) -> None:
        import contradiction_dashboard as cd

        self._write_contradiction("CM-OPEN", "OPEN", "HIGH", "57_DECISION_MEMORY/DM-1.md", "06_EVIDENCE/e.md")
        self._write_contradiction("CM-REVIEW", "REVIEWING", "MEDIUM", "FRONTIER_ALPHA", "06_EVIDENCE/r.md")
        self._write_contradiction("CM-RES", "RESOLVED", "LOW", "06_EVIDENCE/a.md", "06_EVIDENCE/b.md")
        self._write_resolution_note()

        result = cd.build_contradiction_dashboard(
            vault_dir=self.vault,
            output_dir=self.out,
            graph_output_dir=self.graph_out,
            review_queue_output_dir=self.queue_out,
            resolution_output_dir=self.resolution_out,
        )

        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["total_contradictions"], 3)
        self.assertEqual(result["state_counts"]["OPEN"], 1)
        self.assertEqual(result["state_counts"]["REVIEWING"], 1)
        self.assertEqual(result["state_counts"]["RESOLVED"], 1)
        self.assertEqual(result["severity_counts"]["HIGH"], 1)
        self.assertEqual(result["queue_count"], 1)
        self.assertEqual(result["top_priority_open_contradiction"]["contradiction_id"], "CM-OPEN")
        self.assertEqual(result["resolution_note_count"], 1)
        self.assertGreaterEqual(result["decision_links"], 1)
        self.assertGreaterEqual(result["evidence_links"], 1)
        self.assertIn("Review", result["operator_action"])
        self.assertFalse(result["safety"]["truth_promoted"])
        self.assertTrue((self.out / "contradiction_dashboard.json").exists())
        self.assertTrue((self.vault / "80_CONTRADICTION_DASHBOARD" / "CONTRADICTION_DASHBOARD_POLICY.md").exists())
        self.assertTrue((self.vault / "80_CONTRADICTION_DASHBOARD" / "REVIEW_STATUS_MODEL.md").exists())

    def test_telegram_card_contains_compact_fields(self) -> None:
        from hermes_telegram_formatter import format_contradiction_dashboard_card

        card = format_contradiction_dashboard_card({
            "total_contradictions": 4,
            "state_counts": {"OPEN": 3, "REVIEWING": 0, "RESOLVED": 1, "INVALIDATED": 0, "ARCHIVED": 0},
            "severity_counts": {"HIGH": 1, "MEDIUM": 2, "LOW": 1},
            "queue_count": 3,
            "top_priority_open_contradiction": {"contradiction_id": "CM-TOP", "severity": "HIGH"},
            "resolution_note_count": 1,
            "frontier_links": 2,
            "decision_links": 1,
            "evidence_links": 5,
            "operator_action": "Review top OPEN contradiction manually.",
        })

        self.assertIn("Contradiction Dashboard", card)
        self.assertIn("Total: 4", card)
        self.assertIn("Open: 3", card)
        self.assertIn("Queue: 3", card)
        self.assertIn("Top: CM-TOP", card)
        self.assertIn("Resolution notes: 1", card)
        self.assertIn("Evidence links: 5", card)
        self.assertIn("No truth promotion", card)

    def test_dashboard_command_can_notify(self) -> None:
        import hermes_worker

        payload = {
            "status": "READY",
            "total_contradictions": 1,
            "state_counts": {"OPEN": 1},
            "severity_counts": {"HIGH": 1},
            "queue_count": 1,
            "top_priority_open_contradiction": {"contradiction_id": "CM-TOP"},
            "resolution_note_count": 0,
            "frontier_links": 0,
            "decision_links": 0,
            "evidence_links": 1,
            "operator_action": "Review top OPEN contradiction manually.",
        }
        with (
            patch.object(hermes_worker, "build_contradiction_dashboard", return_value=payload),
            patch.object(hermes_worker, "anti_spam_decision", return_value={"should_send": True, "status": "SEND_ALLOWED"}),
            patch.object(hermes_worker, "send_telegram_notification", return_value={"ok": True, "notification_sent": True}) as send_mock,
        ):
            result = hermes_worker.cmd_contradiction_dashboard(notify_telegram=True)

        self.assertEqual(result["notification"]["notification_sent"], True)
        send_mock.assert_called_once()
        self.assertIn("Contradiction Dashboard", send_mock.call_args.args[0])

    def test_cli_flag_exposed(self) -> None:
        result = _run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--contradiction-dashboard", result.stdout)


if __name__ == "__main__":
    unittest.main()
