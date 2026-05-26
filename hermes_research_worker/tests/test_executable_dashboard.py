"""Tests for executable_dashboard.py (Phase 65E)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "hermes_worker.py", *args],
        capture_output=True,
        text=True,
        cwd=str(Path(__file__).parent.parent),
    )


class TestExecutableDashboard(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.queue_out = self.tmp / "queue"
        self.gate_out = self.tmp / "gate"
        self.blocker_out = self.tmp / "blockers"
        self.unlock_out = self.tmp / "unlock"
        self.dashboard_out = self.tmp / "dashboard"

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_module_api_present(self) -> None:
        import executable_dashboard as dashboard

        self.assertTrue(callable(dashboard.build_executable_dashboard))
        self.assertTrue(callable(dashboard.format_executable_dashboard_card))

    def test_dashboard_aggregates_executable_cognition_stack(self) -> None:
        import executable_dashboard as dashboard

        result = dashboard.build_executable_dashboard(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            output_dir=self.dashboard_out,
        )

        self.assertEqual(result["status"], "READY")
        self.assertGreaterEqual(result["review_queue_count"], 5)
        self.assertEqual(result["gate_status"], "BLOCKED")
        self.assertEqual(result["blocker_count"], 5)
        self.assertEqual(result["unlock_state"], "LOCKED")
        self.assertEqual(result["executable_truth_state"], "LOCKED")
        self.assertEqual(result["top_blocker"]["blocker_id"], "EXECUTABLE_PNL_BLOCKED")
        self.assertEqual(result["top_unlock_requirement"]["requirement_id"], "EXECUTABLE_TRUTH_PROGRESS")
        self.assertIn("operator", result["operator_action"].lower())

    def test_dashboard_card_is_concise_and_operator_safe(self) -> None:
        import executable_dashboard as dashboard

        result = dashboard.build_executable_dashboard(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            output_dir=self.dashboard_out,
        )
        card = dashboard.format_executable_dashboard_card(result)

        self.assertIn("Executable Truth: LOCKED", card)
        self.assertIn("Gate: BLOCKED", card)
        self.assertIn("Top Blocker: EXECUTABLE_PNL_BLOCKED", card)
        self.assertIn("Action:", card)
        self.assertNotIn("approved", card.lower().replace("not approved", ""))

    def test_outputs_docs_and_safety(self) -> None:
        import executable_dashboard as dashboard

        result = dashboard.build_executable_dashboard(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            output_dir=self.dashboard_out,
        )

        self.assertTrue((self.dashboard_out / "executable_dashboard.json").exists())
        self.assertTrue((self.dashboard_out / "executable_dashboard_status.json").exists())
        saved = json.loads((self.dashboard_out / "executable_dashboard_status.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["executable_truth_state"], "LOCKED")

        for doc in dashboard.EXECUTABLE_DASHBOARD_DOCS:
            self.assertTrue((self.vault / "90_EXECUTABLE_DASHBOARD" / doc).exists())

        self.assertFalse(result["safety"]["runtime_mutated"])
        self.assertFalse(result["safety"]["replay_executed"])
        self.assertFalse(result["safety"]["bot_run"])
        self.assertFalse(result["safety"]["truth_promoted"])
        self.assertFalse(result["safety"]["executable_approved"])

    def test_cli_flag_is_exposed(self) -> None:
        result = _run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--executable-dashboard", result.stdout)


if __name__ == "__main__":
    unittest.main()
