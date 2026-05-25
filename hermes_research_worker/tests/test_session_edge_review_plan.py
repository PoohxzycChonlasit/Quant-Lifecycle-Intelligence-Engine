"""Tests for Phase 63F session edge review plan."""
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


class TestSessionEdgeReviewPlan(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.out = self.tmp / "out"
        note = self.vault / "76_CONTRADICTION_MEMORY" / "REVIEWING" / "CM-20260525-CA5703.md"
        note.parent.mkdir(parents=True, exist_ok=True)
        note.write_text(
            "\n".join([
                "# CM-20260525-CA5703",
                "",
                "contradiction_id: CM-20260525-CA5703",
                "claim_a: 09h10h session shows positive asymmetry",
                "claim_b: Outside-session behavior structurally weak",
                "source_a: session research",
                "source_b: no_side_weakness_audit; session intelligence",
                "conflict_type: SESSION_EDGE",
                "severity: MEDIUM",
                "state: REVIEWING",
                "operator_review_required: true",
                "created_at: 2026-05-25T00:00:00Z",
                "updated_at: 2026-05-25T00:00:00Z",
                "no_truth_promotion: true",
                "auto_resolution: false",
            ]),
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_build_plan_keeps_contradiction_reviewing_and_lists_evidence_requirements(self) -> None:
        import session_edge_review_plan as serp

        result = serp.build_session_edge_review_plan(vault_dir=self.vault, output_dir=self.out)

        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["contradiction_id"], "CM-20260525-CA5703")
        self.assertEqual(result["contradiction_state"], "REVIEWING")
        self.assertFalse(result["resolution_allowed"])
        self.assertEqual(result["recommended_next_action"], "collect_session_edge_evidence")
        labels = {item["evidence_key"] for item in result["evidence_requirements"]}
        self.assertEqual(labels, set(serp.EVIDENCE_REQUIREMENTS))
        self.assertIn("09h10h_vs_outside_session_sample_size", labels)
        self.assertIn("paper_vs_executable_delta", labels)
        self.assertFalse(result["safety"]["truth_promoted"])
        self.assertFalse(result["safety"]["runtime_modified"])
        self.assertTrue((self.out / "session_edge_review_plan.json").exists())
        self.assertTrue((self.out / "session_edge_review_status.json").exists())
        for doc in serp.SESSION_EDGE_DOCS:
            self.assertTrue((self.vault / "82_SESSION_EDGE_REVIEW" / doc).exists())

    def test_status_check_is_read_only(self) -> None:
        import session_edge_review_plan as serp

        result = serp.session_edge_review_status_check(output_dir=self.out)

        self.assertEqual(result["status"], "NOT_RUN")
        self.assertFalse(self.out.exists())

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--session-edge-review-plan", result.stdout)
        self.assertIn("--session-edge-review-status", result.stdout)


if __name__ == "__main__":
    unittest.main()
