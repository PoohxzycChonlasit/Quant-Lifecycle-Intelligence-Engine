"""Tests for executable_unlock_tracker.py (Phase 65D)."""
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


class TestExecutableUnlockTracker(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.queue_out = self.tmp / "queue"
        self.gate_out = self.tmp / "gate"
        self.blocker_out = self.tmp / "blockers"
        self.unlock_out = self.tmp / "unlock"

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_module_api_present(self) -> None:
        import executable_unlock_tracker as tracker

        self.assertTrue(callable(tracker.build_executable_unlock_tracker))
        self.assertTrue(callable(tracker.executable_unlock_status_check))

    def test_tracker_reports_locked_or_partial_initial_state(self) -> None:
        import executable_unlock_tracker as tracker

        result = tracker.build_executable_unlock_tracker(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            output_dir=self.unlock_out,
        )

        self.assertEqual(result["status"], "READY")
        self.assertIn(result["unlock_state"], {"LOCKED", "PARTIAL"})
        self.assertEqual(result["unlock_state"], "LOCKED")
        self.assertEqual(result["progress_count"], 4)
        self.assertGreaterEqual(result["blocked_count"], 1)
        self.assertEqual(result["ready_for_review_count"], 0)
        self.assertEqual(result["top_unlock_requirement"]["requirement_id"], "EXECUTABLE_TRUTH_PROGRESS")
        self.assertIn("operator", result["operator_action"].lower())

    def test_tracker_covers_required_progress_classes(self) -> None:
        import executable_unlock_tracker as tracker

        result = tracker.build_executable_unlock_tracker(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            output_dir=self.unlock_out,
        )

        classes = {item["progress_class"] for item in result["requirements"]}
        self.assertEqual(classes, {
            "PATH_JOIN_PROGRESS",
            "MOS_PROGRESS",
            "DUST_REDUCTION",
            "EXECUTABLE_TRUTH_PROGRESS",
        })
        for item in result["requirements"]:
            self.assertIn(item["state"], tracker.UNLOCK_STATES)
            self.assertTrue(item["source"])
            self.assertTrue(item["blocked_by"])
            self.assertTrue(item["unlock_condition"])
            self.assertIn("operator", item["operator_action"].lower())

    def test_no_auto_unlock_or_approval_safety(self) -> None:
        import executable_unlock_tracker as tracker

        result = tracker.build_executable_unlock_tracker(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            output_dir=self.unlock_out,
        )

        self.assertFalse(result["safety"]["runtime_mutated"])
        self.assertFalse(result["safety"]["replay_executed"])
        self.assertFalse(result["safety"]["bot_run"])
        self.assertFalse(result["safety"]["truth_promoted"])
        self.assertFalse(result["safety"]["executable_approved"])
        self.assertFalse(result["safety"]["auto_unlocked"])
        self.assertTrue(result["safety"]["operator_required"])
        self.assertFalse(any(item["state"] == "UNLOCKED" for item in result["requirements"]))

    def test_outputs_docs_and_status_check(self) -> None:
        import executable_unlock_tracker as tracker

        before = tracker.executable_unlock_status_check(output_dir=self.unlock_out)
        self.assertEqual(before["status"], "NOT_RUN")
        self.assertFalse(self.unlock_out.exists())

        result = tracker.build_executable_unlock_tracker(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            output_dir=self.unlock_out,
        )

        self.assertTrue((self.unlock_out / "executable_unlock_tracker.json").exists())
        self.assertTrue((self.unlock_out / "executable_unlock_status.json").exists())
        saved = json.loads((self.unlock_out / "executable_unlock_status.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["unlock_state"], result["unlock_state"])

        for doc in tracker.UNLOCK_TRACKER_DOCS:
            self.assertTrue((self.vault / "89_EXECUTABLE_UNLOCK" / doc).exists())

        after = tracker.executable_unlock_status_check(output_dir=self.unlock_out)
        self.assertEqual(after["status"], "READY")
        self.assertEqual(after["unlock_state"], "LOCKED")
        self.assertEqual(after["progress_count"], 4)

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--executable-unlock-status", result.stdout)
        self.assertIn("--executable-unlock-tracker", result.stdout)


if __name__ == "__main__":
    unittest.main()
