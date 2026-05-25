"""Tests for contradiction_graph.py (Phase 62C)."""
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


class TestContradictionGraph(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = self.tmp / "vault"
        self.out = self.tmp / "out"

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def _write_contradiction(
        self,
        cid: str = "CM-20260525-TEST01",
        *,
        state: str = "OPEN",
        source_a: str = "obsidian_quant_research_os/57_DECISION_MEMORY/ACCEPTED/DM-1.md; [[FRONTIER_LIFECYCLE_TIMING]]",
        source_b: str = "obsidian_quant_research_os/56_QUANT_REASONING_LAYER/QR-TEST.md; obsidian_quant_research_os/52_NOVEL_SYNTHESIS/NOVEL-TEST.md",
        include_body_links: bool = True,
    ) -> Path:
        target = self.vault / "76_CONTRADICTION_MEMORY" / state / f"{cid}.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            "\n".join([
                f"# {cid}",
                "",
                f"contradiction_id: {cid}",
                "claim_a: Claim A",
                "claim_b: Claim B",
                f"source_a: {source_a}",
                f"source_b: {source_b}",
                "conflict_type: EXECUTABILITY",
                "severity: HIGH",
                f"state: {state}",
                "operator_review_required: true",
                "no_truth_promotion: true",
                "auto_resolution: false",
                "",
                "## Body",
                (
                    "See [[53_EMERGENT_FRONTIERS/EMERGENT-TEST]] and [[18_COGNITION_PROPOSALS/GEN-TEST]]."
                    if include_body_links else
                    "No graph links here."
                ),
            ]),
            encoding="utf-8",
        )
        return target

    def test_module_imports_and_public_api_present(self) -> None:
        import contradiction_graph as cg
        for name in ("build_contradiction_graph", "contradiction_graph_status",
                     "contradiction_links_check", "contradiction_summary_graph_check"):
            self.assertTrue(callable(getattr(cg, name)), f"Missing {name}")

    def test_classifies_cross_platform_targets(self) -> None:
        import contradiction_graph as cg
        cases = {
            r"obsidian_quant_research_os\57_DECISION_MEMORY\ACCEPTED\DM-1.md": "decision_memory",
            "obsidian_quant_research_os/53_EMERGENT_FRONTIERS/EMERGENT-1.md": "frontier",
            "FRONTIER_LIFECYCLE_TIMING": "frontier",
            "obsidian_quant_research_os/56_QUANT_REASONING_LAYER/QR-TEST.md": "quant_reasoning",
            "obsidian_quant_research_os/52_NOVEL_SYNTHESIS/NOVEL-TEST.md": "novel_synthesis",
            "obsidian_quant_research_os/06_MICROSTRUCTURE/evidence.md": "evidence_doc",
        }
        for target, expected in cases.items():
            self.assertEqual(cg.classify_target(target), expected)

    def test_build_writes_outputs_docs_and_preserves_open_state(self) -> None:
        import contradiction_graph as cg
        self._write_contradiction()
        result = cg.build_contradiction_graph(vault_dir=self.vault, output_dir=self.out)

        self.assertEqual(result["contradiction_count"], 1)
        self.assertEqual(result["open_count"], 1)
        self.assertEqual(result["orphan_count"], 0)
        self.assertGreaterEqual(result["decision_link_count"], 1)
        self.assertGreaterEqual(result["frontier_link_count"], 1)
        self.assertGreaterEqual(result["quant_reasoning_link_count"], 1)
        self.assertGreaterEqual(result["novel_synthesis_link_count"], 1)
        self.assertFalse(result["safety"]["truth_promoted"])
        self.assertFalse(result["safety"]["auto_resolved"])
        for key in ("contradiction_graph", "contradiction_links", "contradiction_graph_status"):
            self.assertTrue(Path(result["outputs"][key]).exists())
        for doc in cg.CONTRADICTION_GRAPH_DOCS:
            self.assertTrue((self.vault / "77_CONTRADICTION_GRAPH" / doc).exists())
        graph = json.loads((self.out / "contradiction_graph.json").read_text(encoding="utf-8"))
        self.assertEqual(graph["nodes"][0]["state"], "OPEN")

    def test_orphan_count_for_unlinked_contradiction(self) -> None:
        import contradiction_graph as cg
        self._write_contradiction(source_a="plain source", source_b="plain other", include_body_links=False)
        result = cg.build_contradiction_graph(vault_dir=self.vault, output_dir=self.out)
        self.assertEqual(result["orphan_count"], 1)
        self.assertEqual(result["total_link_count"], 0)

    def test_status_and_summary_are_read_only_checks(self) -> None:
        import contradiction_graph as cg
        status = cg.contradiction_graph_status(output_dir=self.out)
        links = cg.contradiction_links_check(output_dir=self.out)
        summary = cg.contradiction_summary_graph_check(output_dir=self.out)
        self.assertEqual(status["status"], "NOT_RUN")
        self.assertEqual(links["status"], "NOT_RUN")
        self.assertEqual(summary["status"], "NOT_RUN")
        self.assertFalse(self.out.exists())

    def test_cli_flags_are_exposed(self) -> None:
        result = _run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--contradiction-graph-status", result.stdout)
        self.assertIn("--contradiction-links", result.stdout)
        self.assertIn("--contradiction-summary-graph", result.stdout)


if __name__ == "__main__":
    unittest.main()
