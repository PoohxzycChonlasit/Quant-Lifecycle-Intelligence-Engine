"""Tests for Phase 62G contradiction resolution decision notes."""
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


class TestContradictionResolutionNotes(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.memory_out = self.tmp / "memory"
        self.graph_out = self.tmp / "graph"
        self.queue_out = self.tmp / "queue"
        self.resolution_out = self.tmp / "resolution"

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def _write_reviewing(self, cid: str = "CM-RESNOTE") -> None:
        path = self.vault / "76_CONTRADICTION_MEMORY" / "REVIEWING" / f"{cid}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "\n".join([
                f"# {cid}",
                "",
                f"contradiction_id: {cid}",
                "claim_a: A",
                "claim_b: B",
                "source_a: obsidian_quant_research_os/57_DECISION_MEMORY/ACCEPTED/DM-1.md; [[FRONTIER_LIFECYCLE_TIMING]]",
                "source_b: obsidian_quant_research_os/06_MICROSTRUCTURE/evidence.md",
                "conflict_type: EXECUTABILITY",
                "severity: HIGH",
                "state: REVIEWING",
                "operator_review_required: true",
                "created_at: 2026-05-25T00:00:00Z",
                "updated_at: 2026-05-25T00:00:00Z",
                "no_truth_promotion: true",
                "auto_resolution: false",
                "",
                "## Review Audit Trail",
                "- 2026-05-25T00:01:00Z | OPEN -> REVIEWING | reason: operator_started_review | no_truth_promotion: true | auto_resolution: false",
            ]),
            encoding="utf-8",
        )

    def test_module_imports_and_status_empty(self) -> None:
        import contradiction_resolution_notes as crn
        status = crn.contradiction_resolution_status_check(output_dir=self.resolution_out)
        self.assertEqual(status["status"], "NOT_RUN")
        self.assertFalse(self.resolution_out.exists())

    def test_terminal_transition_creates_resolution_note_with_lineage(self) -> None:
        import contradiction_memory as cm
        self._write_reviewing()
        result = cm.transition_contradiction_state(
            "CM-RESNOTE",
            "RESOLVED",
            reason="Operator reconciled evidence.",
            vault_dir=self.vault,
            output_dir=self.memory_out,
            review_queue_output_dir=self.queue_out,
            graph_output_dir=self.graph_out,
            resolution_output_dir=self.resolution_out,
        )

        note_path = Path(result["resolution_note"]["note_path"])
        self.assertTrue(note_path.exists())
        text = note_path.read_text(encoding="utf-8")
        self.assertIn("contradiction_id: CM-RESNOTE", text)
        self.assertIn("previous_state: REVIEWING", text)
        self.assertIn("new_state: RESOLVED", text)
        self.assertIn("operator_reason: Operator reconciled evidence.", text)
        self.assertIn("linked_decisions:", text)
        self.assertIn("linked_evidence:", text)
        self.assertIn("linked_frontiers:", text)
        self.assertIn("resolution_summary:", text)
        self.assertIn("No truth promotion", text)
        self.assertIn("OPEN -> REVIEWING", (self.vault / "76_CONTRADICTION_MEMORY" / "RESOLVED" / "CM-RESNOTE.md").read_text(encoding="utf-8"))
        self.assertFalse(result["resolution_note"]["safety"]["truth_promoted"])

    def test_reviewing_to_invalidated_and_archived_create_notes(self) -> None:
        import contradiction_memory as cm
        for cid, state in (("CM-INV", "INVALIDATED"), ("CM-ARCH", "ARCHIVED")):
            self._write_reviewing(cid)
            result = cm.transition_contradiction_state(
                cid,
                state,
                reason=f"Operator marked {state.lower()}.",
                vault_dir=self.vault,
                output_dir=self.memory_out,
                resolution_output_dir=self.resolution_out,
            )
            self.assertEqual(result["resolution_note"]["new_state"], state)
        import contradiction_resolution_notes as crn
        status = crn.build_contradiction_resolution_status(vault_dir=self.vault, output_dir=self.resolution_out)
        self.assertEqual(status["resolution_note_count"], 2)

    def test_docs_and_outputs_created(self) -> None:
        import contradiction_resolution_notes as crn
        status = crn.build_contradiction_resolution_status(vault_dir=self.vault, output_dir=self.resolution_out)
        self.assertEqual(status["status"], "READY")
        self.assertTrue((self.resolution_out / "contradiction_resolution_status.json").exists())
        self.assertTrue((self.resolution_out / "contradiction_resolution_summary.json").exists())
        for doc in crn.RESOLUTION_DOCS:
            self.assertTrue((self.vault / "79_CONTRADICTION_RESOLUTION" / doc).exists())
        self.assertFalse(status["safety"]["auto_resolved"])

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--contradiction-resolution-status", result.stdout)
        self.assertIn("--contradiction-resolution-summary", result.stdout)


if __name__ == "__main__":
    unittest.main()
