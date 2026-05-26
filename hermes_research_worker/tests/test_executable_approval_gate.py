"""Tests for executable_approval_gate.py (Phase 65B)."""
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


class TestExecutableApprovalGate(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.queue_out = self.tmp / "queue"
        self.gate_out = self.tmp / "gate"

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_module_api_present(self) -> None:
        import executable_approval_gate as gate

        self.assertTrue(callable(gate.build_executable_approval_gate))
        self.assertTrue(callable(gate.executable_approval_status_check))

    def test_gate_blocks_executable_approval_for_hard_blockers(self) -> None:
        import executable_approval_gate as gate

        result = gate.build_executable_approval_gate(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            output_dir=self.gate_out,
        )

        self.assertEqual(result["gate_status"], "BLOCKED")
        blocked_ids = {item["item_id"] for item in result["blocked_items"]}
        self.assertIn("EXECUTABLE_PNL_BLOCKED", blocked_ids)
        self.assertIn("DUST_CLUSTER_77_CLOSES", blocked_ids)
        self.assertIn("PATH_JOIN_0_77", blocked_ids)
        self.assertIn("MOS_UNKNOWN", blocked_ids)
        self.assertEqual(result["top_blocker"]["item_id"], "EXECUTABLE_PNL_BLOCKED")
        self.assertIn("operator", result["operator_action"].lower())

    def test_advisory_and_blocker_evidence_can_be_reviewed_without_approval(self) -> None:
        import executable_approval_gate as gate

        result = gate.build_executable_approval_gate(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            output_dir=self.gate_out,
        )

        review_ids = {item["item_id"] for item in result["approved_for_review_items"]}
        self.assertIn("EXECUTABLE_TRUTH_FRONTIER", review_ids)
        self.assertTrue(all(item["gate_state"] == "APPROVED_FOR_REVIEW" for item in result["approved_for_review_items"]))
        self.assertTrue(all(item["review_only"] for item in result["approved_for_review_items"]))
        self.assertFalse(result["safety"]["executable_approved"])
        self.assertFalse(result["safety"]["truth_promoted"])
        self.assertFalse(result["safety"]["runtime_mutated"])
        self.assertFalse(result["safety"]["replay_executed"])

    def test_outputs_docs_and_status_check(self) -> None:
        import executable_approval_gate as gate

        before = gate.executable_approval_status_check(output_dir=self.gate_out)
        self.assertEqual(before["status"], "NOT_RUN")
        self.assertFalse(self.gate_out.exists())

        result = gate.build_executable_approval_gate(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            output_dir=self.gate_out,
        )

        self.assertTrue((self.gate_out / "executable_approval_gate.json").exists())
        self.assertTrue((self.gate_out / "executable_approval_status.json").exists())
        saved = json.loads((self.gate_out / "executable_approval_status.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["gate_status"], result["gate_status"])

        for doc in gate.APPROVAL_GATE_DOCS:
            self.assertTrue((self.vault / "87_EXECUTABLE_APPROVAL_GATE" / doc).exists())

        after = gate.executable_approval_status_check(output_dir=self.gate_out)
        self.assertEqual(after["status"], "READY")
        self.assertEqual(after["gate_status"], "BLOCKED")

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--executable-approval-status", result.stdout)
        self.assertIn("--executable-approval-gate", result.stdout)


if __name__ == "__main__":
    unittest.main()
