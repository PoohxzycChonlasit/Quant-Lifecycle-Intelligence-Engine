"""Tests for Phase 63A contradiction-informed governance routing."""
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


class TestContradictionGovernanceRouter(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.out = self.tmp / "router"
        self.graph_out = self.tmp / "graph"

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def _write_contradiction(self, cid: str, state: str, severity: str, conflict_type: str) -> None:
        path = self.vault / "76_CONTRADICTION_MEMORY" / state / f"{cid}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "\n".join([
                f"# {cid}",
                "",
                f"contradiction_id: {cid}",
                "claim_a: A",
                "claim_b: B",
                "source_a: obsidian_quant_research_os/57_DECISION_MEMORY/DM-1.md",
                "source_b: obsidian_quant_research_os/06_EVIDENCE/e.md",
                f"conflict_type: {conflict_type}",
                f"severity: {severity}",
                f"state: {state}",
                f"operator_review_required: {'true' if state == 'OPEN' else 'false'}",
                "created_at: 2026-05-25T00:00:00Z",
                "updated_at: 2026-05-25T00:00:00Z",
                "no_truth_promotion: true",
                "auto_resolution: false",
            ]),
            encoding="utf-8",
        )

    def test_open_high_and_critical_contradictions_raise_pressure_and_blocks(self) -> None:
        import contradiction_governance_router as cgr

        self._write_contradiction("CM-EXEC", "OPEN", "HIGH", "EXECUTABILITY")
        self._write_contradiction("CM-GOV", "OPEN", "CRITICAL", "GOVERNANCE")
        self._write_contradiction("CM-RES", "RESOLVED", "HIGH", "EXECUTABILITY")

        result = cgr.build_contradiction_governance_status(
            vault_dir=self.vault,
            output_dir=self.out,
            graph_output_dir=self.graph_out,
        )

        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["open_high_count"], 1)
        self.assertEqual(result["open_critical_count"], 1)
        self.assertEqual(result["resolved_count"], 1)
        self.assertEqual(result["governance_pressure"], "CRITICAL")
        self.assertTrue(result["runtime_promotion_blocked"])
        self.assertTrue(result["truth_promotion_blocked"])
        self.assertIn("CM-EXEC", result["runtime_promotion_blockers"])
        self.assertIn("CM-GOV", result["truth_promotion_blockers"])
        self.assertFalse(result["safety"]["truth_promoted"])
        self.assertFalse(result["safety"]["runtime_modified"])
        self.assertTrue((self.out / "contradiction_governance_status.json").exists())
        self.assertTrue((self.out / "contradiction_governance_routing.json").exists())
        self.assertTrue((self.vault / "81_CONTRADICTION_GOVERNANCE_ROUTER" / "ROUTING_POLICY.md").exists())
        self.assertTrue((self.vault / "81_CONTRADICTION_GOVERNANCE_ROUTER" / "PROMOTION_BLOCK_POLICY.md").exists())

    def test_resolved_contradictions_reduce_pressure_and_do_not_block(self) -> None:
        import contradiction_governance_router as cgr

        self._write_contradiction("CM-RES", "RESOLVED", "CRITICAL", "EXECUTABILITY")
        result = cgr.build_contradiction_governance_status(vault_dir=self.vault, output_dir=self.out)

        self.assertEqual(result["governance_pressure"], "NORMAL")
        self.assertEqual(result["pressure_delta"], 0)
        self.assertFalse(result["runtime_promotion_blocked"])
        self.assertFalse(result["truth_promotion_blocked"])
        self.assertIn("No contradiction governance blocks", result["operator_action"])

    def test_read_only_checks_and_cli_flags(self) -> None:
        import contradiction_governance_router as cgr

        status = cgr.contradiction_governance_status_check(output_dir=self.out)
        routing = cgr.contradiction_governance_routing_check(output_dir=self.out)
        self.assertEqual(status["status"], "NOT_RUN")
        self.assertEqual(routing["status"], "NOT_RUN")
        self.assertFalse(self.out.exists())

        help_result = _run_cli("--help")
        self.assertEqual(help_result.returncode, 0)
        self.assertIn("--contradiction-governance-status", help_result.stdout)
        self.assertIn("--contradiction-governance-routing", help_result.stdout)


if __name__ == "__main__":
    unittest.main()
