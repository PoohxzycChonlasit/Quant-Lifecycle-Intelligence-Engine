"""Tests for executable_blocker_registry.py (Phase 65C)."""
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


class TestExecutableBlockerRegistry(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.queue_out = self.tmp / "queue"
        self.gate_out = self.tmp / "gate"
        self.registry_out = self.tmp / "registry"

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_module_api_present(self) -> None:
        import executable_blocker_registry as registry

        self.assertTrue(callable(registry.build_executable_blocker_registry))
        self.assertTrue(callable(registry.executable_blocker_status_check))

    def test_registry_contains_initial_blockers_with_required_fields(self) -> None:
        import executable_blocker_registry as registry

        result = registry.build_executable_blocker_registry(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            output_dir=self.registry_out,
        )

        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["blocker_count"], 5)
        self.assertEqual(result["active_count"], 5)
        self.assertEqual(result["top_blocker"]["blocker_id"], "EXECUTABLE_PNL_BLOCKED")

        blocker_ids = {item["blocker_id"] for item in result["blockers"]}
        self.assertEqual(blocker_ids, set(registry.INITIAL_BLOCKER_IDS))
        for item in result["blockers"]:
            self.assertIn(item["state"], registry.BLOCKER_STATES)
            self.assertIn(item["severity"], registry.SEVERITY_ORDER)
            self.assertTrue(item["source"])
            self.assertTrue(item["why_it_blocks"])
            self.assertTrue(item["unblock_condition"])
            self.assertIn("operator", item["operator_action"].lower())

    def test_registry_does_not_auto_unblock_or_approve(self) -> None:
        import executable_blocker_registry as registry

        result = registry.build_executable_blocker_registry(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            output_dir=self.registry_out,
        )

        self.assertTrue(all(item["state"] == "ACTIVE" for item in result["blockers"]))
        self.assertEqual(result["resolved_count"], 0)
        self.assertFalse(result["safety"]["runtime_mutated"])
        self.assertFalse(result["safety"]["replay_executed"])
        self.assertFalse(result["safety"]["bot_run"])
        self.assertFalse(result["safety"]["truth_promoted"])
        self.assertFalse(result["safety"]["executable_approved"])
        self.assertFalse(result["safety"]["auto_unblocked"])
        self.assertTrue(result["safety"]["operator_required"])

    def test_outputs_docs_and_status_check(self) -> None:
        import executable_blocker_registry as registry

        before = registry.executable_blocker_status_check(output_dir=self.registry_out)
        self.assertEqual(before["status"], "NOT_RUN")
        self.assertFalse(self.registry_out.exists())

        result = registry.build_executable_blocker_registry(
            vault_dir=self.vault,
            queue_output_dir=self.queue_out,
            gate_output_dir=self.gate_out,
            output_dir=self.registry_out,
        )

        self.assertTrue((self.registry_out / "executable_blocker_registry.json").exists())
        self.assertTrue((self.registry_out / "executable_blocker_status.json").exists())
        saved = json.loads((self.registry_out / "executable_blocker_status.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["blocker_count"], result["blocker_count"])

        for doc in registry.BLOCKER_REGISTRY_DOCS:
            self.assertTrue((self.vault / "88_EXECUTABLE_BLOCKERS" / doc).exists())

        after = registry.executable_blocker_status_check(output_dir=self.registry_out)
        self.assertEqual(after["status"], "READY")
        self.assertEqual(after["active_count"], 5)
        self.assertEqual(after["top_blocker"]["blocker_id"], "EXECUTABLE_PNL_BLOCKED")

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--executable-blocker-status", result.stdout)
        self.assertIn("--executable-blocker-registry", result.stdout)


if __name__ == "__main__":
    unittest.main()
