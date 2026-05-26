"""Tests for executable_unlock_pressure.py (Phase 66E)."""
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


class TestExecutableUnlockPressure(unittest.TestCase):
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
        self.pressure_out = self.tmp / "pressure"

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_module_api_present(self) -> None:
        import executable_unlock_pressure as pressure

        self.assertTrue(callable(pressure.build_executable_unlock_pressure))
        self.assertTrue(callable(pressure.executable_unlock_pressure_status_check))

    def test_initial_pressure_is_low_and_locked(self) -> None:
        import executable_unlock_pressure as pressure

        result = pressure.build_executable_unlock_pressure(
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
            farming_dashboard_output_dir=self.farming_dashboard_out,
            output_dir=self.pressure_out,
        )

        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["pressure_state"], "LOW")
        self.assertEqual(result["target_count"], 5)
        self.assertEqual(result["frontier_count"], 0)
        self.assertEqual(result["unlock_readiness"], "LOCKED")
        self.assertEqual(result["top_pressure_target"]["pressure_id"], "EXECUTABLE_PNL_PRESSURE")
        self.assertIn("operator", result["operator_action"].lower())

    def test_tracks_required_pressure_targets(self) -> None:
        import executable_unlock_pressure as pressure

        result = pressure.build_executable_unlock_pressure(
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
            farming_dashboard_output_dir=self.farming_dashboard_out,
            output_dir=self.pressure_out,
        )

        pressure_ids = {target["pressure_id"] for target in result["pressure_targets"]}
        self.assertEqual(pressure_ids, {
            "EXECUTABLE_PNL_PRESSURE",
            "PATH_JOIN_PRESSURE",
            "MOS_PRESSURE",
            "DUST_PRESSURE",
            "RUNTIME_TRUTH_PRESSURE",
        })
        self.assertTrue(all(target["state"] == "LOW" for target in result["pressure_targets"]))
        self.assertTrue(all(target["unlock_readiness"] == "LOCKED" for target in result["pressure_targets"]))

    def test_outputs_docs_status_and_safety(self) -> None:
        import executable_unlock_pressure as pressure

        before = pressure.executable_unlock_pressure_status_check(output_dir=self.pressure_out)
        self.assertEqual(before["status"], "NOT_RUN")
        self.assertFalse(self.pressure_out.exists())

        result = pressure.build_executable_unlock_pressure(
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
            farming_dashboard_output_dir=self.farming_dashboard_out,
            output_dir=self.pressure_out,
        )

        self.assertTrue((self.pressure_out / "executable_unlock_pressure.json").exists())
        self.assertTrue((self.pressure_out / "executable_unlock_pressure_status.json").exists())
        saved = json.loads((self.pressure_out / "executable_unlock_pressure_status.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["pressure_state"], result["pressure_state"])

        for doc in pressure.UNLOCK_PRESSURE_DOCS:
            self.assertTrue((self.vault / "96_EXECUTABLE_UNLOCK_PRESSURE" / doc).exists())

        safety = result["safety"]
        self.assertFalse(safety["runtime_mutated"])
        self.assertFalse(safety["replay_executed"])
        self.assertFalse(safety["bot_run"])
        self.assertFalse(safety["truth_promoted"])
        self.assertFalse(safety["executable_approved"])
        self.assertFalse(safety["auto_unlocked"])

        after = pressure.executable_unlock_pressure_status_check(output_dir=self.pressure_out)
        self.assertEqual(after["status"], "READY")
        self.assertEqual(after["pressure_state"], "LOW")

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--executable-unlock-pressure", result.stdout)
        self.assertIn("--executable-unlock-pressure-status", result.stdout)


if __name__ == "__main__":
    unittest.main()
