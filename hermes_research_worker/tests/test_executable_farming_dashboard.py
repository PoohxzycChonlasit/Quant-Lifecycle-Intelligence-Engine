"""Tests for executable_farming_dashboard.py (Phase 66D)."""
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


class TestExecutableFarmingDashboard(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.queue_out = self.tmp / "queue"
        self.gate_out = self.tmp / "gate"
        self.blocker_out = self.tmp / "blockers"
        self.unlock_out = self.tmp / "unlock"
        self.dashboard_out = self.tmp / "dashboard"
        self.review_out = self.tmp / "review"
        self.farming_out = self.tmp / "farming"
        self.registry_out = self.tmp / "registry"
        self.progress_out = self.tmp / "progress"
        self.farming_dashboard_out = self.tmp / "farming_dashboard"

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_module_api_present(self) -> None:
        import executable_farming_dashboard as dashboard

        self.assertTrue(callable(dashboard.build_executable_farming_dashboard))
        self.assertTrue(callable(dashboard.format_executable_farming_dashboard_card))

    def test_dashboard_aggregates_farming_state(self) -> None:
        import executable_farming_dashboard as dashboard

        result = dashboard.build_executable_farming_dashboard(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            executable_dashboard_output_dir=self.dashboard_out,
            review_output_dir=self.review_out,
            farming_output_dir=self.farming_out,
            registry_output_dir=self.registry_out,
            progress_output_dir=self.progress_out,
            output_dir=self.farming_dashboard_out,
        )

        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["farming_state"], "SEEDING")
        self.assertEqual(result["target_count"], 5)
        self.assertEqual(result["seeding_count"], 5)
        self.assertEqual(result["growing_count"], 0)
        self.assertEqual(result["ready_count"], 0)
        self.assertEqual(result["unlock_candidates"], 0)
        self.assertEqual(result["top_target"]["target_id"], "EXECUTABLE_PNL_DISCOVERY")
        self.assertEqual(result["top_progress_target"]["progress_id"], "EXECUTABLE_PNL_PROGRESS")
        self.assertEqual(result["executable_truth_state"], "LOCKED")
        self.assertIn("operator", result["operator_action"].lower())

    def test_card_and_safety_are_research_only(self) -> None:
        import executable_farming_dashboard as dashboard

        result = dashboard.build_executable_farming_dashboard(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            executable_dashboard_output_dir=self.dashboard_out,
            review_output_dir=self.review_out,
            farming_output_dir=self.farming_out,
            registry_output_dir=self.registry_out,
            progress_output_dir=self.progress_out,
            output_dir=self.farming_dashboard_out,
        )
        card = dashboard.format_executable_farming_dashboard_card(result)

        self.assertIn("Farming State: SEEDING", card)
        self.assertIn("Executable Truth: LOCKED", card)
        self.assertIn("Top Progress: EXECUTABLE_PNL_PROGRESS", card)
        self.assertFalse(result["safety"]["runtime_mutated"])
        self.assertFalse(result["safety"]["replay_executed"])
        self.assertFalse(result["safety"]["bot_run"])
        self.assertFalse(result["safety"]["truth_promoted"])
        self.assertFalse(result["safety"]["executable_approved"])
        self.assertFalse(result["safety"]["auto_unlocked"])

    def test_outputs_docs_and_cli_flag(self) -> None:
        import executable_farming_dashboard as dashboard

        result = dashboard.build_executable_farming_dashboard(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            executable_dashboard_output_dir=self.dashboard_out,
            review_output_dir=self.review_out,
            farming_output_dir=self.farming_out,
            registry_output_dir=self.registry_out,
            progress_output_dir=self.progress_out,
            output_dir=self.farming_dashboard_out,
        )

        self.assertTrue((self.farming_dashboard_out / "executable_farming_dashboard.json").exists())
        self.assertTrue((self.farming_dashboard_out / "executable_farming_dashboard_status.json").exists())
        saved = json.loads((self.farming_dashboard_out / "executable_farming_dashboard_status.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["farming_state"], result["farming_state"])

        for doc in dashboard.FARMING_DASHBOARD_DOCS:
            self.assertTrue((self.vault / "95_EXECUTABLE_FARMING_DASHBOARD" / doc).exists())

        cli = _run_cli("--help")
        self.assertEqual(cli.returncode, 0)
        self.assertIn("--executable-farming-dashboard", cli.stdout)


if __name__ == "__main__":
    unittest.main()
