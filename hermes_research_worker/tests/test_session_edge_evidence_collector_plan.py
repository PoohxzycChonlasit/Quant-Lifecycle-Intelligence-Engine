"""Tests for Phase 63G session edge evidence collector plan."""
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


class TestSessionEdgeEvidenceCollectorPlan(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.out = self.tmp / "out"
        review = self.vault / "82_SESSION_EDGE_REVIEW"
        review.mkdir(parents=True, exist_ok=True)
        (review / "EVIDENCE_REQUIREMENTS.md").write_text("# Evidence Requirements\n", encoding="utf-8")

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_build_collector_plan_writes_metrics_docs_and_outputs(self) -> None:
        import session_edge_evidence_collector_plan as secp

        result = secp.build_session_edge_collector_plan(vault_dir=self.vault, output_dir=self.out)

        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["contradiction_id"], "CM-20260525-CA5703")
        self.assertEqual(result["metric_count"], len(secp.PLAN_METRICS))
        metric_keys = {metric["metric_key"] for metric in result["metrics"]}
        self.assertEqual(metric_keys, set(secp.PLAN_METRICS))
        self.assertIn("09h10h_sample_count", metric_keys)
        self.assertIn("executable_pnl", metric_keys)
        self.assertIn("regime_split", metric_keys)
        self.assertEqual(result["collection_mode"], "PLAN_ONLY")
        self.assertFalse(result["safety"]["replay_executed"])
        self.assertFalse(result["safety"]["runtime_repo_mutated"])
        self.assertFalse(result["safety"]["contradiction_resolved"])
        self.assertTrue((self.out / "session_edge_collector_plan.json").exists())
        self.assertTrue((self.out / "session_edge_collector_status.json").exists())
        for doc in secp.COLLECTOR_DOCS:
            self.assertTrue((self.vault / "83_SESSION_EDGE_EVIDENCE_COLLECTOR" / doc).exists())

    def test_status_check_is_read_only(self) -> None:
        import session_edge_evidence_collector_plan as secp

        result = secp.session_edge_collector_status_check(output_dir=self.out)

        self.assertEqual(result["status"], "NOT_RUN")
        self.assertFalse(self.out.exists())

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--session-edge-collector-plan", result.stdout)
        self.assertIn("--session-edge-collector-status", result.stdout)


if __name__ == "__main__":
    unittest.main()
