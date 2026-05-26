"""Tests for executable_review_queue.py (Phase 65A)."""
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


class TestExecutableReviewQueue(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.out = self.tmp / "outputs"

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_module_api_present(self) -> None:
        import executable_review_queue as erq

        self.assertTrue(callable(erq.build_executable_review_queue))
        self.assertTrue(callable(erq.executable_review_status_check))

    def test_queue_contains_required_items_and_priority_order(self) -> None:
        import executable_review_queue as erq

        result = erq.build_executable_review_queue(vault_dir=self.vault, output_dir=self.out)

        self.assertEqual(result["status"], "READY")
        self.assertGreaterEqual(result["queue_count"], 5)
        self.assertEqual(result["top_priority"]["item_id"], "EXECUTABLE_PNL_BLOCKED")
        self.assertEqual(result["top_priority"]["priority"], "CRITICAL")
        self.assertIn("executable_pnl", result["priority_reason"])

        item_ids = {item["item_id"] for item in result["items"]}
        self.assertIn("DUST_CLUSTER_77_CLOSES", item_ids)
        self.assertIn("PATH_JOIN_0_77", item_ids)
        self.assertIn("MOS_UNKNOWN", item_ids)
        self.assertIn("RUNTIME_TRUTH_UNKNOWN", item_ids)

    def test_counts_and_safety_are_advisory_only(self) -> None:
        import executable_review_queue as erq

        result = erq.build_executable_review_queue(vault_dir=self.vault, output_dir=self.out)

        self.assertEqual(result["blocked_count"], 2)
        self.assertEqual(result["unlock_count"], 0)
        self.assertGreaterEqual(result["frontier_count"], 1)
        self.assertFalse(result["safety"]["runtime_mutated"])
        self.assertFalse(result["safety"]["replay_executed"])
        self.assertFalse(result["safety"]["bot_run"])
        self.assertFalse(result["safety"]["truth_promoted"])
        self.assertFalse(result["safety"]["executable_approved"])
        self.assertTrue(result["safety"]["operator_required"])

    def test_outputs_docs_and_status_check(self) -> None:
        import executable_review_queue as erq

        status_before = erq.executable_review_status_check(output_dir=self.out)
        self.assertEqual(status_before["status"], "NOT_RUN")
        self.assertFalse(self.out.exists())

        result = erq.build_executable_review_queue(vault_dir=self.vault, output_dir=self.out)

        self.assertTrue((self.out / "executable_review_queue.json").exists())
        self.assertTrue((self.out / "executable_review_status.json").exists())
        saved = json.loads((self.out / "executable_review_status.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["queue_count"], result["queue_count"])

        for doc in erq.REVIEW_QUEUE_DOCS:
            self.assertTrue((self.vault / "86_EXECUTABLE_REVIEW_QUEUE" / doc).exists())

        status_after = erq.executable_review_status_check(output_dir=self.out)
        self.assertEqual(status_after["status"], "READY")
        self.assertEqual(status_after["queue_count"], result["queue_count"])

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--executable-review-status", result.stdout)
        self.assertIn("--executable-review-queue", result.stdout)


if __name__ == "__main__":
    unittest.main()
