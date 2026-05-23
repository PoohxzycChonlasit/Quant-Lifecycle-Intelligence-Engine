"""Tests for Phase 56: Quant Reasoning Layer."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class TestQuantReasoningRuntime(unittest.TestCase):
    """Phase 56 quant reasoning runtime tests."""

    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault_root = self.tmp / "obsidian_vault"
        self.output_dir = self.tmp / "outputs" / "quant_reasoning"
        self.graph_output_dir = self.tmp / "outputs" / "graph_intelligence"
        self._seed_source_dirs()

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def _seed_source_dirs(self) -> None:
        files = {
            "55_QUANT_LEARNING_OS/11_FORMULAS/avellaneda_stoikov.md": "# Avellaneda Stoikov\n[[Inventory]]",
            "55_QUANT_LEARNING_OS/11_FORMULAS/microprice.md": "# Microprice\n[[Order Book Imbalance]]",
            "55_QUANT_LEARNING_OS/11_FORMULAS/ou_mean_reversion.md": "# OU Mean Reversion\n[[Probability Drift]]",
            "55_QUANT_LEARNING_OS/11_FORMULAS/glft.md": "# GLFT\n[[Inventory Risk]]",
            "04_REPLAY/REPLAY_RESULT_INDEX.md": "# Replay Result Index\nReplay starvation and continuity.",
            "05_LIFECYCLE/LIFECYCLE_INTELLIGENCE.md": "# Lifecycle Intelligence\nTiming pressure.",
            "52_NOVEL_SYNTHESIS/NOVEL-SYNTH-BLINDNESS_CONTINUITY_DRIFT-test.md": "# Novel Synthesis",
            "53_EMERGENT_FRONTIERS/EMERGENT-FRONTIER-BLINDNESS_CONTINUITY_DRIFT-test.md": "# Emergent Frontier",
            "53_GRAPH_INTELLIGENCE/GRAPH_INTELLIGENCE_INDEX.md": "# Graph Intelligence Index",
        }
        for rel_path, content in files.items():
            path = self.vault_root / rel_path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")

    def _read_json(self, path: Path) -> dict:
        return json.loads(path.read_text(encoding="utf-8"))

    def test_module_imports_cleanly(self) -> None:
        import hermes_quant_reasoning as hqr  # noqa: F401
        self.assertTrue(True)

    def test_public_api_present(self) -> None:
        import hermes_quant_reasoning as hqr
        self.assertTrue(callable(hqr.quant_reasoning_status))
        self.assertTrue(callable(hqr.build_quant_reasoning))
        self.assertTrue(callable(hqr.format_quant_reasoning_telegram_digest))

    def test_status_creates_output_and_obsidian_dirs(self) -> None:
        import hermes_quant_reasoning as hqr

        status = hqr.quant_reasoning_status(
            vault_root=self.vault_root,
            output_dir=self.output_dir,
            graph_output_dir=self.graph_output_dir,
        )

        self.assertEqual(status["status"], "READY")
        self.assertTrue((self.vault_root / "56_QUANT_REASONING_LAYER").exists())
        self.assertTrue(self.output_dir.exists())
        self.assertTrue((self.output_dir / "quant_reasoning_status.json").exists())

    def test_build_writes_required_quant_reasoning_outputs(self) -> None:
        import hermes_quant_reasoning as hqr

        result = hqr.build_quant_reasoning(
            vault_root=self.vault_root,
            output_dir=self.output_dir,
            graph_output_dir=self.graph_output_dir,
        )

        self.assertEqual(result["reasoning_chain_count"], 4)
        for filename in [
            "quant_reasoning_map.json",
            "formula_to_frontier_links.json",
            "concept_to_replay_links.json",
            "quant_reasoning_status.json",
            "reasoning_graph.json",
        ]:
            self.assertTrue((self.output_dir / filename).exists(), filename)

    def test_build_writes_reasoning_notes_with_required_sections(self) -> None:
        import hermes_quant_reasoning as hqr

        hqr.build_quant_reasoning(
            vault_root=self.vault_root,
            output_dir=self.output_dir,
            graph_output_dir=self.graph_output_dir,
        )

        notes = sorted((self.vault_root / "56_QUANT_REASONING_LAYER").glob("*.md"))
        self.assertEqual(len(notes), 4)
        content = notes[0].read_text(encoding="utf-8")
        for heading in [
            "# Quant Reasoning Chain",
            "## Formula",
            "## Concept",
            "## Replay Link",
            "## Lifecycle Link",
            "## Frontier Link",
            "## Novel Synthesis Link",
            "## Why It Matters",
            "## Open Questions",
            "## Governance",
        ]:
            self.assertIn(heading, content)
        self.assertIn("truth_status: unverified", content)
        self.assertIn("confidence: educational", content)
        self.assertIn("operator_review: required", content)
        self.assertIn("no_trading: true", content)
        self.assertIn("no_replay_execution: true", content)

    def test_reasoning_chains_match_required_examples(self) -> None:
        import hermes_quant_reasoning as hqr

        result = hqr.build_quant_reasoning(
            vault_root=self.vault_root,
            output_dir=self.output_dir,
            graph_output_dir=self.graph_output_dir,
        )
        chains = {chain["formula"]: chain for chain in result["reasoning_chains"]}

        self.assertEqual(chains["Avellaneda Stoikov"]["concept"], "Inventory Skew")
        self.assertEqual(chains["Avellaneda Stoikov"]["replay_link"], "Replay Starvation")
        self.assertEqual(chains["Avellaneda Stoikov"]["lifecycle_link"], "Timing Pressure")
        self.assertEqual(chains["Avellaneda Stoikov"]["frontier_link"], "Lifecycle Timing")

        self.assertEqual(chains["Microprice"]["concept"], "Order Book Imbalance")
        self.assertEqual(chains["Microprice"]["replay_link"], "Fill Quality")
        self.assertEqual(chains["Microprice"]["frontier_link"], "Execution Timing Frontier")

        self.assertEqual(chains["OU Mean Reversion"]["concept"], "Probability Drift")
        self.assertEqual(chains["OU Mean Reversion"]["lifecycle_link"], "Cross Venue Fair Value")
        self.assertEqual(chains["OU Mean Reversion"]["frontier_link"], "Relative Value Frontier")

        self.assertEqual(chains["GLFT"]["concept"], "Inventory Risk")
        self.assertEqual(chains["GLFT"]["replay_link"], "Replay Continuity")
        self.assertEqual(chains["GLFT"]["lifecycle_link"], "Lifecycle Pressure")

    def test_graph_outputs_written_with_density(self) -> None:
        import hermes_quant_reasoning as hqr

        result = hqr.build_quant_reasoning(
            vault_root=self.vault_root,
            output_dir=self.output_dir,
            graph_output_dir=self.graph_output_dir,
        )

        self.assertTrue((self.graph_output_dir / "reasoning_clusters.json").exists())
        self.assertTrue((self.graph_output_dir / "reasoning_frontier_links.json").exists())
        graph = self._read_json(self.output_dir / "reasoning_graph.json")
        self.assertEqual(graph["formula_count"], 4)
        self.assertEqual(graph["concept_count"], 4)
        self.assertEqual(graph["frontier_links"], 4)
        self.assertEqual(graph["replay_links"], 4)
        self.assertEqual(result["reasoning_density"], 1.0)

    def test_output_governance_and_safety_are_advisory_only(self) -> None:
        import hermes_quant_reasoning as hqr

        result = hqr.build_quant_reasoning(
            vault_root=self.vault_root,
            output_dir=self.output_dir,
            graph_output_dir=self.graph_output_dir,
        )

        gov = result["governance"]
        self.assertEqual(gov["truth_status"], "unverified")
        self.assertEqual(gov["confidence"], "educational")
        self.assertEqual(gov["operator_review"], "required")
        self.assertTrue(gov["advisory_only"])
        self.assertTrue(gov["no_trading"])
        self.assertTrue(gov["no_replay_execution"])

        safety = result["safety"]
        self.assertFalse(safety["runtime_behavior_changed"])
        self.assertFalse(safety["trading_runtime_modified"])
        self.assertFalse(safety["replay_logic_modified"])
        self.assertFalse(safety["runtime_repo_modified"])
        self.assertFalse(safety["protected_runtime_repo_scanned"])
        self.assertFalse(safety["replay_trading_runtime_executed"])

    def test_telegram_digest_uses_required_card_shape(self) -> None:
        import hermes_quant_reasoning as hqr

        result = hqr.build_quant_reasoning(
            vault_root=self.vault_root,
            output_dir=self.output_dir,
            graph_output_dir=self.graph_output_dir,
        )
        digest = hqr.format_quant_reasoning_telegram_digest(result)

        self.assertIn("Quant Reasoning", digest)
        self.assertIn("Formula:", digest)
        self.assertIn("Avellaneda Stoikov", digest)
        self.assertIn("Concept:", digest)
        self.assertIn("Inventory Skew", digest)
        self.assertIn("Replay:", digest)
        self.assertIn("Replay Starvation", digest)
        self.assertIn("Lifecycle:", digest)
        self.assertIn("Timing Pressure", digest)
        self.assertIn("Frontier:", digest)
        self.assertIn("Lifecycle Timing", digest)
        self.assertIn("Advisory only", digest)
        self.assertIn("No trading", digest)
        self.assertIn("Operator review required", digest)

    def test_no_protected_runtime_repo_path_in_outputs(self) -> None:
        import hermes_quant_reasoning as hqr

        hqr.build_quant_reasoning(
            vault_root=self.vault_root,
            output_dir=self.output_dir,
            graph_output_dir=self.graph_output_dir,
        )

        protected = "Polymarket-Adaptive-Quant-Engine"
        for path in list(self.output_dir.glob("*.json")) + list((self.vault_root / "56_QUANT_REASONING_LAYER").glob("*.md")):
            self.assertNotIn(protected, path.read_text(encoding="utf-8"))

    def test_graph_intelligence_scan_scope_includes_quant_reasoning(self) -> None:
        import hermes_graph_intelligence as hgi

        scan_types = [entry[2] for entry in hgi._SCAN_DIRS]
        scan_paths = [str(entry[0]) for entry in hgi._SCAN_DIRS]
        self.assertIn("quant_reasoning", scan_types)
        self.assertTrue(any("56_QUANT_REASONING_LAYER" in path for path in scan_paths))

    def test_worker_help_exposes_quant_reasoning_flags(self) -> None:
        result = subprocess.run(
            [sys.executable, "hermes_worker.py", "--help"],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
            timeout=30,
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("--quant-reasoning", result.stdout)
        self.assertIn("--quant-reasoning-status", result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
