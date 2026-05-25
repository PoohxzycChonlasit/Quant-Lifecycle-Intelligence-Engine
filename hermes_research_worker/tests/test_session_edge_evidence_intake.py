"""Tests for Phase 63H session edge evidence intake schema."""
from __future__ import annotations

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


class TestSessionEdgeEvidenceIntake(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.out = self.tmp / "out"
        (self.vault / "82_SESSION_EDGE_REVIEW").mkdir(parents=True, exist_ok=True)
        (self.vault / "83_SESSION_EDGE_EVIDENCE_COLLECTOR").mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_schema_writes_docs_outputs_and_required_fields(self) -> None:
        import session_edge_evidence_intake as intake

        result = intake.build_session_edge_intake_schema(vault_dir=self.vault, output_dir=self.out)

        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["contradiction_id"], "CM-20260525-CA5703")
        self.assertEqual(result["schema_mode"], "SCHEMA_ONLY")
        self.assertEqual(result["field_count"], len(intake.INTAKE_SCHEMA_FIELDS))
        field_names = {field["field"] for field in result["schema_fields"]}
        self.assertEqual(field_names, set(intake.INTAKE_SCHEMA_FIELDS))
        self.assertIn("session_window", field_names)
        self.assertIn("executable_pnl", field_names)
        self.assertIn("evidence_quality", field_names)
        self.assertFalse(result["safety"]["replay_executed"])
        self.assertFalse(result["safety"]["runtime_read"])
        self.assertFalse(result["safety"]["contradiction_resolved"])
        self.assertTrue((self.out / "session_edge_intake_schema.json").exists())
        self.assertTrue((self.out / "session_edge_intake_status.json").exists())
        for doc in intake.INTAKE_DOCS:
            self.assertTrue((self.vault / "84_SESSION_EDGE_INTAKE" / doc).exists())

    def test_status_check_is_read_only(self) -> None:
        import session_edge_evidence_intake as intake

        result = intake.session_edge_intake_status_check(output_dir=self.out)

        self.assertEqual(result["status"], "NOT_RUN")
        self.assertFalse(self.out.exists())

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--session-edge-intake-schema", result.stdout)
        self.assertIn("--session-edge-intake-status", result.stdout)


if __name__ == "__main__":
    unittest.main()
