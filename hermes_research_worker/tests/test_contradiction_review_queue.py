"""Tests for contradiction_review_queue.py (Phase 62D)."""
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


class TestContradictionReviewQueue(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.graph_out = self.tmp / "graph"
        self.queue_out = self.tmp / "queue"

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def _write_contradiction(
        self,
        cid: str,
        *,
        severity: str,
        conflict_type: str,
        state: str = "OPEN",
        source_a: str = "plain source",
        source_b: str = "plain other",
        body: str = "",
    ) -> None:
        target = self.vault / "76_CONTRADICTION_MEMORY" / state / f"{cid}.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            "\n".join([
                f"# {cid}",
                "",
                f"contradiction_id: {cid}",
                f"claim_a: {cid} claim A",
                f"claim_b: {cid} claim B",
                f"source_a: {source_a}",
                f"source_b: {source_b}",
                f"conflict_type: {conflict_type}",
                f"severity: {severity}",
                f"state: {state}",
                "operator_review_required: true",
                "no_truth_promotion: true",
                "auto_resolution: false",
                "",
                body,
            ]),
            encoding="utf-8",
        )

    def test_module_imports_and_api_present(self) -> None:
        import contradiction_review_queue as crq
        self.assertTrue(callable(crq.build_contradiction_review_queue))
        self.assertTrue(callable(crq.contradiction_review_status_check))

    def test_priority_model_orders_open_contradictions(self) -> None:
        import contradiction_review_queue as crq
        self._write_contradiction("CM-LOW", severity="LOW", conflict_type="GOVERNANCE")
        self._write_contradiction(
            "CM-HIGH",
            severity="HIGH",
            conflict_type="EXECUTABILITY",
            source_a="obsidian_quant_research_os/57_DECISION_MEMORY/ACCEPTED/DM-1.md; [[FRONTIER_RUNTIME_EVIDENCE]]",
            source_b="obsidian_quant_research_os/06_MICROSTRUCTURE/executable_reality_monitor.md",
        )
        result = crq.build_contradiction_review_queue(
            vault_dir=self.vault,
            graph_output_dir=self.graph_out,
            output_dir=self.queue_out,
        )
        self.assertEqual(result["queue_count"], 2)
        self.assertEqual(result["top_priority_contradiction"]["contradiction_id"], "CM-HIGH")
        reasons = result["top_priority_contradiction"]["priority_reasons"]
        self.assertIn("severity:HIGH", reasons)
        self.assertIn("decision_linked", reasons)
        self.assertIn("executable_runtime_evidence", reasons)

    def test_critical_severity_remains_above_high_linked_item(self) -> None:
        import contradiction_review_queue as crq
        self._write_contradiction("CM-CRIT", severity="CRITICAL", conflict_type="GOVERNANCE")
        self._write_contradiction(
            "CM-HIGH-LINKED",
            severity="HIGH",
            conflict_type="EXECUTABILITY",
            source_a="obsidian_quant_research_os/57_DECISION_MEMORY/ACCEPTED/DM-1.md; [[FRONTIER_A]]; [[FRONTIER_B]]",
            source_b="obsidian_quant_research_os/56_QUANT_REASONING_LAYER/QR-X.md; obsidian_quant_research_os/52_NOVEL_SYNTHESIS/NOVEL-X.md",
        )
        result = crq.build_contradiction_review_queue(
            vault_dir=self.vault,
            graph_output_dir=self.graph_out,
            output_dir=self.queue_out,
        )
        self.assertEqual(result["top_priority_contradiction"]["contradiction_id"], "CM-CRIT")

    def test_non_open_contradictions_excluded(self) -> None:
        import contradiction_review_queue as crq
        self._write_contradiction("CM-OPEN", severity="MEDIUM", conflict_type="SESSION_EDGE")
        self._write_contradiction("CM-RESOLVED", severity="CRITICAL", conflict_type="EXECUTABILITY", state="RESOLVED")
        result = crq.build_contradiction_review_queue(
            vault_dir=self.vault,
            graph_output_dir=self.graph_out,
            output_dir=self.queue_out,
        )
        self.assertEqual(result["queue_count"], 1)
        self.assertEqual(result["top_priority_contradiction"]["contradiction_id"], "CM-OPEN")

    def test_outputs_docs_and_safety(self) -> None:
        import contradiction_review_queue as crq
        self._write_contradiction("CM-ONE", severity="MEDIUM", conflict_type="COGNITION_LOAD")
        result = crq.build_contradiction_review_queue(
            vault_dir=self.vault,
            graph_output_dir=self.graph_out,
            output_dir=self.queue_out,
        )
        self.assertTrue((self.queue_out / "contradiction_review_queue.json").exists())
        self.assertTrue((self.queue_out / "contradiction_review_status.json").exists())
        queue = json.loads((self.queue_out / "contradiction_review_queue.json").read_text(encoding="utf-8"))
        self.assertEqual(queue["items"][0]["state"], "OPEN")
        for doc in crq.REVIEW_QUEUE_DOCS:
            self.assertTrue((self.vault / "78_CONTRADICTION_REVIEW_QUEUE" / doc).exists())
        self.assertFalse(result["safety"]["truth_promoted"])
        self.assertFalse(result["safety"]["auto_resolved"])
        self.assertFalse(result["safety"]["runtime_repo_modified"])

    def test_status_check_is_read_only(self) -> None:
        import contradiction_review_queue as crq
        status = crq.contradiction_review_status_check(output_dir=self.queue_out)
        self.assertEqual(status["status"], "NOT_RUN")
        self.assertFalse(self.queue_out.exists())

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--contradiction-review-queue", result.stdout)
        self.assertIn("--contradiction-review-status", result.stdout)


if __name__ == "__main__":
    unittest.main()
