"""Tests for executable_farming_progress.py (Phase 66C)."""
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


class TestExecutableFarmingProgress(unittest.TestCase):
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

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_module_api_present(self) -> None:
        import executable_farming_progress as progress

        self.assertTrue(callable(progress.build_executable_farming_progress))
        self.assertTrue(callable(progress.executable_farming_progress_status_check))

    def test_initial_progress_state_is_seeding(self) -> None:
        import executable_farming_progress as progress

        result = progress.build_executable_farming_progress(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            dashboard_output_dir=self.dashboard_out,
            review_output_dir=self.review_out,
            farming_output_dir=self.farming_out,
            registry_output_dir=self.registry_out,
            output_dir=self.progress_out,
        )

        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["progress_state"], "SEEDING")
        self.assertEqual(result["target_count"], 5)
        self.assertEqual(result["growing_count"], 0)
        self.assertEqual(result["ready_count"], 0)
        self.assertEqual(result["top_progress_target"]["progress_id"], "EXECUTABLE_PNL_PROGRESS")
        self.assertIn("operator", result["operator_action"].lower())

    def test_progress_tracks_required_targets(self) -> None:
        import executable_farming_progress as progress

        result = progress.build_executable_farming_progress(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            dashboard_output_dir=self.dashboard_out,
            review_output_dir=self.review_out,
            farming_output_dir=self.farming_out,
            registry_output_dir=self.registry_out,
            output_dir=self.progress_out,
        )

        progress_ids = {target["progress_id"] for target in result["progress_targets"]}
        self.assertEqual(progress_ids, {
            "EXECUTABLE_PNL_PROGRESS",
            "PATH_JOIN_PROGRESS",
            "MOS_PROGRESS",
            "DUST_PROGRESS",
            "RUNTIME_TRUTH_PROGRESS",
        })
        self.assertTrue(all(target["state"] == "SEEDING" for target in result["progress_targets"]))
        self.assertTrue(all(target["linked_target_id"] for target in result["progress_targets"]))
        self.assertTrue(all(target["unlock_progress_rule"] for target in result["progress_targets"]))

    def test_outputs_docs_status_and_safety(self) -> None:
        import executable_farming_progress as progress

        before = progress.executable_farming_progress_status_check(output_dir=self.progress_out)
        self.assertEqual(before["status"], "NOT_RUN")
        self.assertFalse(self.progress_out.exists())

        result = progress.build_executable_farming_progress(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            dashboard_output_dir=self.dashboard_out,
            review_output_dir=self.review_out,
            farming_output_dir=self.farming_out,
            registry_output_dir=self.registry_out,
            output_dir=self.progress_out,
        )

        self.assertTrue((self.progress_out / "executable_farming_progress.json").exists())
        self.assertTrue((self.progress_out / "executable_farming_progress_status.json").exists())
        saved = json.loads((self.progress_out / "executable_farming_progress_status.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["progress_state"], result["progress_state"])

        for doc in progress.FARMING_PROGRESS_DOCS:
            self.assertTrue((self.vault / "94_EXECUTABLE_FARMING_PROGRESS" / doc).exists())

        safety = result["safety"]
        self.assertFalse(safety["runtime_mutated"])
        self.assertFalse(safety["replay_executed"])
        self.assertFalse(safety["bot_run"])
        self.assertFalse(safety["truth_promoted"])
        self.assertFalse(safety["executable_approved"])
        self.assertFalse(safety["auto_unlocked"])
        self.assertTrue(safety["operator_required"])

        after = progress.executable_farming_progress_status_check(output_dir=self.progress_out)
        self.assertEqual(after["status"], "READY")
        self.assertEqual(after["progress_state"], "SEEDING")
        self.assertEqual(after["target_count"], 5)

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--executable-farming-progress", result.stdout)
        self.assertIn("--executable-farming-progress-status", result.stdout)


if __name__ == "__main__":
    unittest.main()
