"""Tests for executable_farming_registry.py (Phase 66B)."""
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


class TestExecutableFarmingRegistry(unittest.TestCase):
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

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_module_api_present(self) -> None:
        import executable_farming_registry as registry

        self.assertTrue(callable(registry.build_executable_farming_registry))
        self.assertTrue(callable(registry.executable_farming_target_status_check))

    def test_registry_persists_five_seeded_targets(self) -> None:
        import executable_farming_registry as registry

        result = registry.build_executable_farming_registry(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            dashboard_output_dir=self.dashboard_out,
            review_output_dir=self.review_out,
            farming_output_dir=self.farming_out,
            output_dir=self.registry_out,
        )

        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["target_count"], 5)
        self.assertEqual(result["top_target"]["target_id"], "EXECUTABLE_PNL_DISCOVERY")
        self.assertEqual(result["top_target"]["state"], "SEEDING")
        self.assertEqual(result["seeding_count"], 5)
        self.assertEqual(result["ready_for_review_count"], 0)
        self.assertEqual(result["unlocked_count"], 0)

    def test_each_target_has_required_registry_fields(self) -> None:
        import executable_farming_registry as registry

        result = registry.build_executable_farming_registry(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            dashboard_output_dir=self.dashboard_out,
            review_output_dir=self.review_out,
            farming_output_dir=self.farming_out,
            output_dir=self.registry_out,
        )

        target_ids = {target["target_id"] for target in result["targets"]}
        self.assertEqual(target_ids, set(registry.TARGET_ORDER))
        for target in result["targets"]:
            self.assertIn(target["state"], registry.TARGET_STATES)
            self.assertIn(target["priority"], {"CRITICAL", "HIGH", "MEDIUM", "LOW"})
            self.assertTrue(target["blocking_relation"])
            self.assertTrue(target["unlock_condition"])
            self.assertIn("operator", target["operator_action"].lower())

    def test_outputs_docs_status_and_safety(self) -> None:
        import executable_farming_registry as registry

        before = registry.executable_farming_target_status_check(output_dir=self.registry_out)
        self.assertEqual(before["status"], "NOT_RUN")
        self.assertFalse(self.registry_out.exists())

        result = registry.build_executable_farming_registry(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            blocker_output_dir=self.blocker_out,
            unlock_output_dir=self.unlock_out,
            dashboard_output_dir=self.dashboard_out,
            review_output_dir=self.review_out,
            farming_output_dir=self.farming_out,
            output_dir=self.registry_out,
        )

        self.assertTrue((self.registry_out / "executable_farming_registry.json").exists())
        self.assertTrue((self.registry_out / "executable_farming_target_status.json").exists())
        saved = json.loads((self.registry_out / "executable_farming_target_status.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["target_count"], result["target_count"])

        for doc in registry.FARMING_REGISTRY_DOCS:
            self.assertTrue((self.vault / "93_EXECUTABLE_FARMING_REGISTRY" / doc).exists())

        safety = result["safety"]
        self.assertFalse(safety["runtime_mutated"])
        self.assertFalse(safety["replay_executed"])
        self.assertFalse(safety["bot_run"])
        self.assertFalse(safety["truth_promoted"])
        self.assertFalse(safety["executable_approved"])
        self.assertFalse(safety["auto_unlocked"])
        self.assertTrue(safety["operator_required"])

        after = registry.executable_farming_target_status_check(output_dir=self.registry_out)
        self.assertEqual(after["status"], "READY")
        self.assertEqual(after["target_count"], 5)
        self.assertEqual(after["top_target"]["target_id"], "EXECUTABLE_PNL_DISCOVERY")

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--executable-farming-registry", result.stdout)
        self.assertIn("--executable-farming-target-status", result.stdout)


if __name__ == "__main__":
    unittest.main()
