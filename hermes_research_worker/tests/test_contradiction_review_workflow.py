"""Tests for Phase 62F contradiction review workflow."""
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


class TestContradictionReviewWorkflow(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.memory_out = self.tmp / "memory"
        self.queue_out = self.tmp / "queue"
        self.graph_out = self.tmp / "graph"

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def _create_open(self, cid: str = "CM-20260525-TEST01") -> Path:
        path = self.vault / "76_CONTRADICTION_MEMORY" / "OPEN" / f"{cid}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "\n".join([
                f"# {cid}",
                "",
                f"contradiction_id: {cid}",
                "claim_a: A",
                "claim_b: B",
                "source_a: obsidian_quant_research_os/06_MICROSTRUCTURE/a.md",
                "source_b: obsidian_quant_research_os/06_MICROSTRUCTURE/b.md",
                "conflict_type: EXECUTABILITY",
                "severity: HIGH",
                "state: OPEN",
                "operator_review_required: true",
                "created_at: 2026-05-25T00:00:00Z",
                "updated_at: 2026-05-25T00:00:00Z",
                "no_truth_promotion: true",
                "auto_resolution: false",
                "",
                "## Safety",
                "- Advisory only.",
            ]),
            encoding="utf-8",
        )
        return path

    def test_mark_reviewing_moves_open_record_and_audits(self) -> None:
        import contradiction_memory as cm
        self._create_open("CM-REVIEW")

        result = cm.transition_contradiction_state(
            "CM-REVIEW",
            "REVIEWING",
            vault_dir=self.vault,
            output_dir=self.memory_out,
            review_queue_output_dir=self.queue_out,
            graph_output_dir=self.graph_out,
        )

        self.assertEqual(result["previous_state"], "OPEN")
        self.assertEqual(result["new_state"], "REVIEWING")
        self.assertFalse((self.vault / "76_CONTRADICTION_MEMORY" / "OPEN" / "CM-REVIEW.md").exists())
        new_path = self.vault / "76_CONTRADICTION_MEMORY" / "REVIEWING" / "CM-REVIEW.md"
        self.assertTrue(new_path.exists())
        text = new_path.read_text(encoding="utf-8")
        self.assertIn("state: REVIEWING", text)
        self.assertIn("## Review Audit Trail", text)
        self.assertIn("OPEN -> REVIEWING", text)
        self.assertFalse(result["safety"]["truth_promoted"])
        self.assertTrue((self.memory_out / "contradiction_status.json").exists())
        self.assertTrue((self.queue_out / "contradiction_review_status.json").exists())

    def test_terminal_transitions_require_reason(self) -> None:
        import contradiction_memory as cm
        self._create_open("CM-NOREASON")
        cm.transition_contradiction_state("CM-NOREASON", "REVIEWING", vault_dir=self.vault, output_dir=self.memory_out)

        with self.assertRaises(ValueError):
            cm.transition_contradiction_state("CM-NOREASON", "RESOLVED", vault_dir=self.vault, output_dir=self.memory_out)

    def test_resolved_from_reviewing_preserves_reason(self) -> None:
        import contradiction_memory as cm
        self._create_open("CM-RESOLVE")
        cm.transition_contradiction_state("CM-RESOLVE", "REVIEWING", vault_dir=self.vault, output_dir=self.memory_out)

        result = cm.transition_contradiction_state(
            "CM-RESOLVE",
            "RESOLVED",
            reason="Operator reconciled sources.",
            vault_dir=self.vault,
            output_dir=self.memory_out,
        )

        self.assertEqual(result["new_state"], "RESOLVED")
        path = self.vault / "76_CONTRADICTION_MEMORY" / "RESOLVED" / "CM-RESOLVE.md"
        self.assertTrue(path.exists())
        text = path.read_text(encoding="utf-8")
        self.assertIn("REVIEWING -> RESOLVED", text)
        self.assertIn("Operator reconciled sources.", text)
        self.assertIn("auto_resolution: false", text)

    def test_invalid_transition_rejected(self) -> None:
        import contradiction_memory as cm
        self._create_open("CM-BAD")
        with self.assertRaises(ValueError):
            cm.transition_contradiction_state("CM-BAD", "RESOLVED", reason="skip review", vault_dir=self.vault)

    def test_missing_id_rejected(self) -> None:
        import contradiction_memory as cm
        with self.assertRaises(FileNotFoundError):
            cm.transition_contradiction_state("CM-MISSING", "REVIEWING", vault_dir=self.vault)

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--contradiction-mark-reviewing", result.stdout)
        self.assertIn("--contradiction-mark-resolved", result.stdout)
        self.assertIn("--contradiction-mark-invalidated", result.stdout)
        self.assertIn("--contradiction-mark-archived", result.stdout)
        self.assertIn("--contradiction-id", result.stdout)


if __name__ == "__main__":
    unittest.main()
