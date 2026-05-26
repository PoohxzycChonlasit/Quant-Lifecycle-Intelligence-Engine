"""Tests for executable_operator_review.py (Phase 65F)."""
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


class TestExecutableOperatorReview(unittest.TestCase):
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

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_module_api_present(self) -> None:
        import executable_operator_review as review

        self.assertTrue(callable(review.build_executable_operator_review))
        self.assertTrue(callable(review.executable_operator_review_status_check))

    def test_default_decision_keeps_locked_dashboard_blocked(self) -> None:
        import executable_operator_review as review

        result = review.build_executable_operator_review(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            dashboard_output_dir=self.dashboard_out,
            output_dir=self.review_out,
        )

        self.assertEqual(result["review_status"], "READY")
        self.assertEqual(result["default_decision"], "KEEP_BLOCKED")
        self.assertEqual(result["dashboard_state"], "LOCKED")
        self.assertGreaterEqual(len(result["blocked_items"]), 1)
        self.assertEqual(result["ready_for_future_review_count"], 0)
        self.assertIn("EXECUTABLE_PNL_BLOCKED", {item["item_id"] for item in result["blocked_items"]})

    def test_review_decision_model_and_items_are_advisory_only(self) -> None:
        import executable_operator_review as review

        result = review.build_executable_operator_review(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            dashboard_output_dir=self.dashboard_out,
            output_dir=self.review_out,
        )

        self.assertEqual(set(result["decision_options"]), {
            "KEEP_BLOCKED",
            "NEEDS_MORE_EVIDENCE",
            "READY_FOR_FUTURE_REVIEW",
        })
        self.assertTrue(result["reviewable_items"])
        for item in result["reviewable_items"]:
            self.assertIn(item["decision"], result["decision_options"])
            self.assertNotEqual(item["decision"], "READY_FOR_FUTURE_REVIEW")
            self.assertFalse(item["executable_approved"])
            self.assertTrue(item["operator_required"])

    def test_outputs_docs_status_and_safety_state(self) -> None:
        import executable_operator_review as review

        before = review.executable_operator_review_status_check(output_dir=self.review_out)
        self.assertEqual(before["review_status"], "NOT_RUN")
        self.assertFalse(self.review_out.exists())

        result = review.build_executable_operator_review(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            dashboard_output_dir=self.dashboard_out,
            output_dir=self.review_out,
        )

        self.assertTrue((self.review_out / "executable_operator_review.json").exists())
        self.assertTrue((self.review_out / "executable_operator_review_status.json").exists())
        saved = json.loads((self.review_out / "executable_operator_review_status.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["default_decision"], result["default_decision"])

        for doc in review.EXECUTABLE_OPERATOR_REVIEW_DOCS:
            self.assertTrue((self.vault / "91_EXECUTABLE_OPERATOR_REVIEW" / doc).exists())

        safety = result["safety_state"]
        self.assertFalse(safety["runtime_mutated"])
        self.assertFalse(safety["replay_executed"])
        self.assertFalse(safety["bot_run"])
        self.assertFalse(safety["truth_promoted"])
        self.assertFalse(safety["executable_approved"])
        self.assertFalse(safety["auto_unlocked"])
        self.assertTrue(safety["operator_required"])

        after = review.executable_operator_review_status_check(output_dir=self.review_out)
        self.assertEqual(after["review_status"], "READY")
        self.assertEqual(after["default_decision"], "KEEP_BLOCKED")

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--executable-operator-review-status", result.stdout)
        self.assertIn("--executable-operator-review", result.stdout)


if __name__ == "__main__":
    unittest.main()
