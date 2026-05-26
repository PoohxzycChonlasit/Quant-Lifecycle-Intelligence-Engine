"""Tests for executable_evidence_farming.py (Phase 66A)."""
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


class TestExecutableEvidenceFarming(unittest.TestCase):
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

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_module_api_present(self) -> None:
        import executable_evidence_farming as farming

        self.assertTrue(callable(farming.build_executable_farming_observatory))
        self.assertTrue(callable(farming.executable_farming_status_check))

    def test_initial_farming_state_is_seeding(self) -> None:
        import executable_evidence_farming as farming

        result = farming.build_executable_farming_observatory(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            dashboard_output_dir=self.dashboard_out,
            review_output_dir=self.review_out,
            output_dir=self.farming_out,
        )

        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["farming_state"], "SEEDING")
        self.assertEqual(result["target_count"], 5)
        self.assertEqual(result["unlock_candidates"], [])
        self.assertEqual(result["unlock_candidate_count"], 0)
        self.assertEqual(result["top_target"]["target_id"], "EXECUTABLE_PNL_DISCOVERY")
        self.assertIn("operator", result["operator_action"].lower())

    def test_tracks_required_targets_and_blockers(self) -> None:
        import executable_evidence_farming as farming

        result = farming.build_executable_farming_observatory(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            dashboard_output_dir=self.dashboard_out,
            review_output_dir=self.review_out,
            output_dir=self.farming_out,
        )

        target_ids = {target["target_id"] for target in result["targets"]}
        self.assertEqual(target_ids, {
            "PATH_JOIN_PROGRESS",
            "MOS_DISCOVERY",
            "DUST_REDUCTION",
            "RUNTIME_TRUTH_DISCOVERY",
            "EXECUTABLE_PNL_DISCOVERY",
        })
        blockers = {target["blocked_by"] for target in result["targets"]}
        self.assertIn("EXECUTABLE_PNL_BLOCKED", blockers)
        self.assertIn("DUST_CLUSTER_77_CLOSES", blockers)
        self.assertIn("PATH_JOIN_0_77", blockers)
        self.assertIn("MOS_UNKNOWN", blockers)
        self.assertIn("RUNTIME_TRUTH_UNKNOWN", blockers)
        self.assertTrue(all(target["state"] == "SEEDING" for target in result["targets"]))

    def test_outputs_docs_status_and_safety(self) -> None:
        import executable_evidence_farming as farming

        before = farming.executable_farming_status_check(output_dir=self.farming_out)
        self.assertEqual(before["status"], "NOT_RUN")
        self.assertFalse(self.farming_out.exists())

        result = farming.build_executable_farming_observatory(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            dashboard_output_dir=self.dashboard_out,
            review_output_dir=self.review_out,
            output_dir=self.farming_out,
        )

        self.assertTrue((self.farming_out / "executable_evidence_farming.json").exists())
        self.assertTrue((self.farming_out / "executable_farming_status.json").exists())
        saved = json.loads((self.farming_out / "executable_farming_status.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["farming_state"], result["farming_state"])

        for doc in farming.EXECUTABLE_FARMING_DOCS:
            self.assertTrue((self.vault / "92_EXECUTABLE_EVIDENCE_FARMING" / doc).exists())

        safety = result["safety"]
        self.assertFalse(safety["runtime_mutated"])
        self.assertFalse(safety["replay_executed"])
        self.assertFalse(safety["bot_run"])
        self.assertFalse(safety["truth_promoted"])
        self.assertFalse(safety["executable_approved"])
        self.assertFalse(safety["auto_unlocked"])
        self.assertTrue(safety["operator_required"])

        after = farming.executable_farming_status_check(output_dir=self.farming_out)
        self.assertEqual(after["status"], "READY")
        self.assertEqual(after["farming_state"], "SEEDING")
        self.assertEqual(after["target_count"], 5)

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--executable-farming-status", result.stdout)
        self.assertIn("--executable-farming-observatory", result.stdout)


if __name__ == "__main__":
    unittest.main()
