"""Tests for Phase 52A: Novel Synthesis Observatory (hermes_synthesis_observatory.py).

Tests cover:
- Explanation builder works from synthesis candidates
- All required explanation fields present
- matched_entities/frontiers/contradictions/pressure_matches populated
- reason_summary is non-empty and descriptive
- lineage_chain has correct layers in correct order
- display block has Frontier / source_graph / reason_chain / confidence
- Reason graph has nodes and edges
- Synthesis lineage index built correctly
- No truth promotion in any output
- No protected runtime repo scan
- No replay execution
- Telegram digest formats cleanly
- All outputs are DRAFT/unverified/weak_signal
- Status function works
- All output files written
"""

import json
import tempfile
import unittest
from pathlib import Path


SAMPLE_SYNTHESIS_CANDIDATE = {
    "synthesis_id": "SYNTHESIS-abc123def456",
    "title": "Novel Synthesis: REPLAY_STARVATION_QUEUE_TIMING",
    "hypothesis": "lifecycle + blogs + replay -> replay starvation + queue timing frontier",
    "shared_themes": ["replay", "starvation", "queue", "timing"],
    "source_count": 4,
    "source_types": [
        "bridge_synthesis",
        "contradiction",
        "discovery_candidate",
        "pressure_note",
    ],
    "contributing_sources": [
        {
            "source_type": "discovery_candidate",
            "title": "Mock Blogs Discovery: Replay Starvation",
            "path": "/mock/vault/DISCOVERY-MOCK-REPLAY-abc.md",
            "priority": "P0",
            "category": "lifecycle",
        },
        {
            "source_type": "bridge_synthesis",
            "title": "Discovery Bridge - Queue Priority Observability",
            "path": "/mock/vault/BRIDGE-DISCOVERY-QUEUE-def.md",
            "priority": "P0",
            "category": "bridge",
        },
        {
            "source_type": "contradiction",
            "title": "Replay Starvation Contradiction",
            "path": "/mock/vault/12_CONTRADICTIONS/CONTRADICTION-REPLAY.md",
            "priority": "P1",
            "category": "contradiction",
        },
        {
            "source_type": "pressure_note",
            "title": "Frontier Pressure: Queue Priority",
            "path": "/mock/vault/19_FRONTIER_PRESSURE/PRESSURE-QUEUE.md",
            "priority": "P1",
            "category": "pressure_note",
        },
    ],
    "truth_status": "unverified",
    "confidence": "weak_signal",
    "operator_review": "required",
    "no_truth_promotion": True,
    "emergent_only": True,
    "status": "DRAFT",
    "generated_at": "2026-05-21T11:00:00+00:00",
}

SAMPLE_SYNTHESIS_WITH_ENTITY = {
    "synthesis_id": "SYNTHESIS-zzz999",
    "title": "Novel Synthesis: INVENTORY_PRESSURE_DRIFT",
    "hypothesis": "inventory + pressure -> drift frontier",
    "shared_themes": ["inventory", "pressure", "drift"],
    "source_count": 3,
    "source_types": ["discovery_candidate", "entity", "frontier"],
    "contributing_sources": [
        {
            "source_type": "discovery_candidate",
            "title": "Mock Discovery: Inventory Pressure",
            "path": "/mock/vault/DISCOVERY-MOCK-INVENTORY.md",
            "priority": "P1",
            "category": "inventory",
        },
        {
            "source_type": "entity",
            "title": "Entity: EV Blindness",
            "path": "/mock/vault/17_CANONICAL_ENTITIES/ENTITY_EV_BLINDNESS.md",
            "priority": "P1",
            "category": "entity",
        },
        {
            "source_type": "frontier",
            "title": "FRONTIER_INVENTORY_PRESSURE",
            "path": "/mock/vault/05_ACTIVE_FRONTIERS/FRONTIER_INVENTORY.md",
            "priority": "P1",
            "category": "frontier",
        },
    ],
    "truth_status": "unverified",
    "confidence": "weak_signal",
    "operator_review": "required",
    "no_truth_promotion": True,
    "emergent_only": True,
    "status": "DRAFT",
    "generated_at": "2026-05-21T11:00:00+00:00",
}


class TestSynthesisObservatoryRuntime(unittest.TestCase):
    """Phase 52A Observatory runtime tests."""

    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.output_dir = self.tmp / "outputs" / "novel_synthesis_observatory"
        self.synthesis_output_dir = self.tmp / "outputs" / "novel_synthesis"
        self.synthesis_output_dir.mkdir(parents=True, exist_ok=True)

        # Write synthesis candidates JSON
        candidates_data = {
            "generated_at": "2026-05-21T11:00:00+00:00",
            "synthesis_count": 2,
            "total_sources_merged": 7,
            "source_type_counts": {
                "discovery_candidate": 2,
                "bridge_synthesis": 1,
                "contradiction": 1,
                "pressure_note": 1,
                "entity": 1,
                "frontier": 1,
            },
            "synthesis_candidates": [
                SAMPLE_SYNTHESIS_CANDIDATE,
                SAMPLE_SYNTHESIS_WITH_ENTITY,
            ],
            "governance": {
                "truth_status": "unverified",
                "confidence": "weak_signal",
                "no_truth_promotion": True,
            },
        }
        self._write_json(
            self.synthesis_output_dir / "latest_synthesis_candidates.json",
            candidates_data,
        )

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def _write_json(self, path: Path, data: dict) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def _read_json(self, path: Path) -> dict:
        if not path.exists():
            return {}
        return json.loads(path.read_text(encoding="utf-8"))

    # -----------------------------------------------------------------------
    # Import and API tests
    # -----------------------------------------------------------------------

    def test_module_imports_cleanly(self) -> None:
        """Module imports without errors."""
        import hermes_synthesis_observatory as hso  # noqa: F401
        self.assertTrue(True)

    def test_public_api_present(self) -> None:
        """Required public functions are present."""
        import hermes_synthesis_observatory as hso
        self.assertTrue(callable(hso.observatory_status))
        self.assertTrue(callable(hso.build_frontier_explanations))
        self.assertTrue(callable(hso.format_observatory_telegram_digest))

    def test_module_compiles_cleanly(self) -> None:
        """Module compiles without syntax errors."""
        import ast
        import hermes_synthesis_observatory as hso
        source = Path(hso.__file__).read_text(encoding="utf-8")
        try:
            ast.parse(source)
        except SyntaxError as exc:
            self.fail(f"Syntax error: {exc}")

    # -----------------------------------------------------------------------
    # Explanation builder tests
    # -----------------------------------------------------------------------

    def test_build_frontier_explanation_returns_dict(self) -> None:
        """_build_frontier_explanation returns a dict."""
        import hermes_synthesis_observatory as hso
        result = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertIsInstance(result, dict)

    def test_explanation_has_required_fields(self) -> None:
        """Explanation record has all required fields."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        required_fields = [
            "synthesis_id", "frontier_title", "hypothesis", "source_nodes",
            "source_count", "source_types", "matched_entities", "matched_frontiers",
            "matched_contradictions", "pressure_matches", "shared_themes",
            "reason_summary", "lineage_chain", "display", "confidence",
            "truth_status", "operator_review", "no_truth_promotion", "status",
        ]
        for field in required_fields:
            self.assertIn(field, exp, f"Missing field: {field}")

    def test_explanation_source_count_matches(self) -> None:
        """Explanation source_count matches the synthesis candidate."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertEqual(exp["source_count"], SAMPLE_SYNTHESIS_CANDIDATE["source_count"])

    def test_explanation_matched_contradictions_populated(self) -> None:
        """matched_contradictions is populated from contributing_sources."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertIsInstance(exp["matched_contradictions"], list)
        self.assertGreater(len(exp["matched_contradictions"]), 0)
        for item in exp["matched_contradictions"]:
            self.assertIn("title", item)

    def test_explanation_pressure_matches_populated(self) -> None:
        """pressure_matches is populated from contributing_sources."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertIsInstance(exp["pressure_matches"], list)
        self.assertGreater(len(exp["pressure_matches"]), 0)
        for item in exp["pressure_matches"]:
            self.assertIn("title", item)

    def test_explanation_matched_entities_from_entity_sources(self) -> None:
        """matched_entities picks up entity source types correctly."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_WITH_ENTITY)
        self.assertGreater(len(exp["matched_entities"]), 0)
        for item in exp["matched_entities"]:
            self.assertIn("title", item)

    def test_explanation_matched_frontiers_from_frontier_sources(self) -> None:
        """matched_frontiers picks up frontier source types correctly."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_WITH_ENTITY)
        self.assertGreater(len(exp["matched_frontiers"]), 0)
        for item in exp["matched_frontiers"]:
            self.assertIn("title", item)

    def test_explanation_empty_entity_when_no_entities(self) -> None:
        """matched_entities is empty when no entity sources present."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertEqual(exp["matched_entities"], [])

    # -----------------------------------------------------------------------
    # Reason summary tests
    # -----------------------------------------------------------------------

    def test_reason_summary_is_non_empty(self) -> None:
        """reason_summary is non-empty string."""
        import hermes_synthesis_observatory as hso
        summary = hso._build_reason_summary(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertIsInstance(summary, str)
        self.assertGreater(len(summary), 0)

    def test_reason_summary_mentions_source_count(self) -> None:
        """reason_summary mentions the source count."""
        import hermes_synthesis_observatory as hso
        summary = hso._build_reason_summary(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertIn("4", summary)  # source_count == 4

    def test_reason_summary_mentions_pressure_matches(self) -> None:
        """reason_summary mentions pressure matches when present."""
        import hermes_synthesis_observatory as hso
        summary = hso._build_reason_summary(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertIn("pressure", summary.lower())

    def test_reason_summary_mentions_contradictions(self) -> None:
        """reason_summary mentions contradiction overlaps when present."""
        import hermes_synthesis_observatory as hso
        summary = hso._build_reason_summary(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertIn("contradiction", summary.lower())

    def test_reason_summary_mentions_shared_themes(self) -> None:
        """reason_summary mentions shared themes."""
        import hermes_synthesis_observatory as hso
        summary = hso._build_reason_summary(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertIn("theme", summary.lower())

    # -----------------------------------------------------------------------
    # Lineage chain tests
    # -----------------------------------------------------------------------

    def test_lineage_chain_is_ordered_list(self) -> None:
        """lineage_chain is a non-empty ordered list of steps."""
        import hermes_synthesis_observatory as hso
        chain = hso._build_lineage_chain(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertIsInstance(chain, list)
        self.assertGreater(len(chain), 0)

    def test_lineage_chain_steps_are_ordered(self) -> None:
        """Lineage chain steps are numbered in ascending order."""
        import hermes_synthesis_observatory as hso
        chain = hso._build_lineage_chain(SAMPLE_SYNTHESIS_CANDIDATE)
        step_numbers = [step["step"] for step in chain]
        self.assertEqual(step_numbers, sorted(step_numbers))

    def test_lineage_chain_has_multi_source_merge_layer(self) -> None:
        """Lineage chain contains a multi_source_merge layer."""
        import hermes_synthesis_observatory as hso
        chain = hso._build_lineage_chain(SAMPLE_SYNTHESIS_CANDIDATE)
        layers = [step["layer"] for step in chain]
        self.assertIn("multi_source_merge", layers)

    def test_lineage_chain_has_emergent_synthesis_layer(self) -> None:
        """Lineage chain contains an emergent_synthesis layer."""
        import hermes_synthesis_observatory as hso
        chain = hso._build_lineage_chain(SAMPLE_SYNTHESIS_CANDIDATE)
        layers = [step["layer"] for step in chain]
        self.assertIn("emergent_synthesis", layers)

    def test_lineage_chain_has_emergent_frontier_layer(self) -> None:
        """Lineage chain contains an emergent_frontier layer."""
        import hermes_synthesis_observatory as hso
        chain = hso._build_lineage_chain(SAMPLE_SYNTHESIS_CANDIDATE)
        layers = [step["layer"] for step in chain]
        self.assertIn("emergent_frontier", layers)

    def test_lineage_chain_has_external_signal_layer(self) -> None:
        """Lineage chain has external_signal_ingestion when discovery/bridge present."""
        import hermes_synthesis_observatory as hso
        chain = hso._build_lineage_chain(SAMPLE_SYNTHESIS_CANDIDATE)
        layers = [step["layer"] for step in chain]
        self.assertIn("external_signal_ingestion", layers)

    def test_lineage_chain_emergent_frontier_is_draft(self) -> None:
        """Emergent frontier step in lineage chain has status=DRAFT."""
        import hermes_synthesis_observatory as hso
        chain = hso._build_lineage_chain(SAMPLE_SYNTHESIS_CANDIDATE)
        for step in chain:
            if step["layer"] == "emergent_frontier":
                self.assertEqual(step["status"], "DRAFT")
                self.assertEqual(step["truth_status"], "unverified")
                self.assertEqual(step["operator_review"], "required")
                break

    # -----------------------------------------------------------------------
    # Display block tests
    # -----------------------------------------------------------------------

    def test_display_block_has_required_keys(self) -> None:
        """Display block has frontier / source_graph / reason_chain / confidence."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        display = exp["display"]
        self.assertIn("frontier", display)
        self.assertIn("source_graph", display)
        self.assertIn("reason_chain", display)
        self.assertIn("confidence", display)

    def test_display_source_graph_non_empty(self) -> None:
        """Display source_graph contains at least one entry."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertGreater(len(exp["display"]["source_graph"]), 0)

    def test_display_reason_chain_non_empty(self) -> None:
        """Display reason_chain contains at least one entry."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertGreater(len(exp["display"]["reason_chain"]), 0)

    def test_display_confidence_is_weak_signal(self) -> None:
        """Display confidence is weak_signal."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertEqual(exp["display"]["confidence"], "weak_signal")

    # -----------------------------------------------------------------------
    # Reason graph tests
    # -----------------------------------------------------------------------

    def test_reason_graph_has_nodes_and_edges(self) -> None:
        """_build_frontier_reason_graph produces nodes and edges."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        graph = hso._build_frontier_reason_graph([exp])
        self.assertIn("nodes", graph)
        self.assertIn("edges", graph)
        self.assertGreater(graph["node_count"], 0)
        self.assertGreater(graph["edge_count"], 0)

    def test_reason_graph_has_synthesis_node(self) -> None:
        """Reason graph contains a synthesis node for each explanation."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        graph = hso._build_frontier_reason_graph([exp])
        synth_nodes = [n for n in graph["nodes"] if n["type"] == "synthesis"]
        self.assertGreater(len(synth_nodes), 0)

    def test_reason_graph_has_theme_nodes(self) -> None:
        """Reason graph contains theme nodes for shared themes."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        graph = hso._build_frontier_reason_graph([exp])
        theme_nodes = [n for n in graph["nodes"] if n["type"] == "theme"]
        self.assertGreater(len(theme_nodes), 0)

    def test_reason_graph_safety(self) -> None:
        """Reason graph safety dict is correct."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        graph = hso._build_frontier_reason_graph([exp])
        safety = graph["safety"]
        self.assertFalse(safety["protected_runtime_repo_scanned"])
        self.assertFalse(safety["autonomous_trading_enabled"])
        self.assertFalse(safety["replay_trading_runtime_executed"])

    def test_reason_graph_no_duplicate_node_ids(self) -> None:
        """Reason graph has no duplicate node IDs."""
        import hermes_synthesis_observatory as hso
        exps = [
            hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE),
            hso._build_frontier_explanation(SAMPLE_SYNTHESIS_WITH_ENTITY),
        ]
        graph = hso._build_frontier_reason_graph(exps)
        node_ids = [n["id"] for n in graph["nodes"]]
        self.assertEqual(len(node_ids), len(set(node_ids)), "Duplicate node IDs found")

    # -----------------------------------------------------------------------
    # Synthesis lineage tests
    # -----------------------------------------------------------------------

    def test_synthesis_lineage_builds_correctly(self) -> None:
        """_build_synthesis_lineage returns correct structure."""
        import hermes_synthesis_observatory as hso
        candidates = [SAMPLE_SYNTHESIS_CANDIDATE, SAMPLE_SYNTHESIS_WITH_ENTITY]
        exps = [hso._build_frontier_explanation(c) for c in candidates]
        lineage = hso._build_synthesis_lineage(candidates, exps)
        self.assertEqual(lineage["synthesis_count"], 2)
        self.assertEqual(len(lineage["lineage_entries"]), 2)

    def test_synthesis_lineage_governance(self) -> None:
        """Lineage has correct governance block."""
        import hermes_synthesis_observatory as hso
        candidates = [SAMPLE_SYNTHESIS_CANDIDATE]
        exps = [hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)]
        lineage = hso._build_synthesis_lineage(candidates, exps)
        gov = lineage["governance"]
        self.assertEqual(gov["truth_status"], "unverified")
        self.assertTrue(gov["no_truth_promotion"])

    def test_lineage_entry_has_reason_summary(self) -> None:
        """Lineage entries include reason_summary."""
        import hermes_synthesis_observatory as hso
        candidates = [SAMPLE_SYNTHESIS_CANDIDATE]
        exps = [hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)]
        lineage = hso._build_synthesis_lineage(candidates, exps)
        entry = lineage["lineage_entries"][0]
        self.assertIn("reason_summary", entry)
        self.assertGreater(len(entry["reason_summary"]), 0)

    # -----------------------------------------------------------------------
    # Governance / safety tests
    # -----------------------------------------------------------------------

    def test_explanation_truth_status_unverified(self) -> None:
        """Explanation truth_status is always unverified."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertEqual(exp["truth_status"], "unverified")

    def test_explanation_confidence_weak_signal(self) -> None:
        """Explanation confidence is always weak_signal."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertEqual(exp["confidence"], "weak_signal")

    def test_explanation_operator_review_required(self) -> None:
        """Explanation operator_review is always required."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertEqual(exp["operator_review"], "required")

    def test_explanation_no_truth_promotion(self) -> None:
        """Explanation no_truth_promotion is always True."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertTrue(exp["no_truth_promotion"])

    def test_explanation_status_is_draft(self) -> None:
        """Explanation status is DRAFT."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        self.assertEqual(exp["status"], "DRAFT")

    def test_safety_dict_no_protected_repo_scan(self) -> None:
        """Safety dict confirms no protected runtime repo scan."""
        import hermes_synthesis_observatory as hso
        safety = hso._safety()
        self.assertFalse(safety["protected_runtime_repo_scanned"])

    def test_safety_dict_no_replay_execution(self) -> None:
        """Safety dict confirms no replay execution."""
        import hermes_synthesis_observatory as hso
        safety = hso._safety()
        self.assertFalse(safety["replay_trading_runtime_executed"])
        self.assertFalse(safety["autonomous_replay_execution_enabled"])

    def test_safety_dict_no_trading(self) -> None:
        """Safety dict confirms no autonomous trading."""
        import hermes_synthesis_observatory as hso
        safety = hso._safety()
        self.assertFalse(safety["autonomous_trading_enabled"])
        self.assertFalse(safety["trading_runtime_modified"])

    def test_no_protected_repo_reference_in_explanations(self) -> None:
        """Explanations do not reference the protected runtime repo."""
        import hermes_synthesis_observatory as hso
        protected = "Polymarket-Adaptive-Quant-Engine"
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        exp_str = json.dumps(exp)
        self.assertNotIn(protected, exp_str)

    # -----------------------------------------------------------------------
    # build_frontier_explanations (full pipeline) tests
    # -----------------------------------------------------------------------

    def test_build_frontier_explanations_writes_all_files(self) -> None:
        """build_frontier_explanations writes all 4 required output files."""
        import hermes_synthesis_observatory as hso
        old_candidates = hso.SYNTHESIS_CANDIDATES_FILE
        try:
            hso.SYNTHESIS_CANDIDATES_FILE = (
                self.synthesis_output_dir / "latest_synthesis_candidates.json"
            )
            hso.build_frontier_explanations(output_dir=self.output_dir)
        finally:
            hso.SYNTHESIS_CANDIDATES_FILE = old_candidates

        self.assertTrue((self.output_dir / "frontier_explanations.json").exists())
        self.assertTrue((self.output_dir / "synthesis_lineage.json").exists())
        self.assertTrue((self.output_dir / "frontier_reason_graph.json").exists())
        self.assertTrue((self.output_dir / "explanation_status.json").exists())

    def test_build_frontier_explanations_count(self) -> None:
        """build_frontier_explanations processes all synthesis candidates."""
        import hermes_synthesis_observatory as hso
        old_candidates = hso.SYNTHESIS_CANDIDATES_FILE
        try:
            hso.SYNTHESIS_CANDIDATES_FILE = (
                self.synthesis_output_dir / "latest_synthesis_candidates.json"
            )
            result = hso.build_frontier_explanations(output_dir=self.output_dir)
        finally:
            hso.SYNTHESIS_CANDIDATES_FILE = old_candidates

        self.assertEqual(result["explanation_count"], 2)

    def test_build_frontier_explanations_max_cap(self) -> None:
        """build_frontier_explanations respects max_explanations cap."""
        import hermes_synthesis_observatory as hso
        old_candidates = hso.SYNTHESIS_CANDIDATES_FILE
        try:
            hso.SYNTHESIS_CANDIDATES_FILE = (
                self.synthesis_output_dir / "latest_synthesis_candidates.json"
            )
            result = hso.build_frontier_explanations(
                output_dir=self.output_dir,
                max_explanations=1,
            )
        finally:
            hso.SYNTHESIS_CANDIDATES_FILE = old_candidates

        self.assertEqual(result["explanation_count"], 1)

    def test_build_frontier_explanations_safety(self) -> None:
        """build_frontier_explanations result safety flags are correct."""
        import hermes_synthesis_observatory as hso
        old_candidates = hso.SYNTHESIS_CANDIDATES_FILE
        try:
            hso.SYNTHESIS_CANDIDATES_FILE = (
                self.synthesis_output_dir / "latest_synthesis_candidates.json"
            )
            result = hso.build_frontier_explanations(output_dir=self.output_dir)
        finally:
            hso.SYNTHESIS_CANDIDATES_FILE = old_candidates

        safety = result["safety"]
        self.assertFalse(safety["protected_runtime_repo_scanned"])
        self.assertFalse(safety["autonomous_trading_enabled"])
        self.assertFalse(safety["autonomous_replay_execution_enabled"])
        self.assertFalse(safety["autonomous_truth_mutation_enabled"])
        self.assertFalse(safety["replay_trading_runtime_executed"])
        self.assertFalse(safety["runtime_behavior_changed"])

    def test_build_frontier_explanations_governance_correct(self) -> None:
        """frontier_explanations.json has correct governance block."""
        import hermes_synthesis_observatory as hso
        old_candidates = hso.SYNTHESIS_CANDIDATES_FILE
        try:
            hso.SYNTHESIS_CANDIDATES_FILE = (
                self.synthesis_output_dir / "latest_synthesis_candidates.json"
            )
            hso.build_frontier_explanations(output_dir=self.output_dir)
        finally:
            hso.SYNTHESIS_CANDIDATES_FILE = old_candidates

        data = self._read_json(self.output_dir / "frontier_explanations.json")
        gov = data.get("governance", {})
        self.assertEqual(gov.get("truth_status"), "unverified")
        self.assertEqual(gov.get("confidence"), "weak_signal")
        self.assertTrue(gov.get("no_truth_promotion"))

    def test_build_frontier_explanations_empty_source(self) -> None:
        """build_frontier_explanations handles missing synthesis candidates file."""
        import hermes_synthesis_observatory as hso
        old_candidates = hso.SYNTHESIS_CANDIDATES_FILE
        try:
            hso.SYNTHESIS_CANDIDATES_FILE = self.tmp / "nonexistent.json"
            result = hso.build_frontier_explanations(output_dir=self.output_dir)
        finally:
            hso.SYNTHESIS_CANDIDATES_FILE = old_candidates

        self.assertEqual(result["explanation_count"], 0)

    # -----------------------------------------------------------------------
    # observatory_status tests
    # -----------------------------------------------------------------------

    def test_observatory_status_returns_ready(self) -> None:
        """observatory_status returns status=READY."""
        import hermes_synthesis_observatory as hso
        status = hso.observatory_status(output_dir=self.output_dir)
        self.assertEqual(status["status"], "READY")

    def test_observatory_status_writes_json(self) -> None:
        """observatory_status writes explanation_status.json."""
        import hermes_synthesis_observatory as hso
        hso.observatory_status(output_dir=self.output_dir)
        self.assertTrue((self.output_dir / "explanation_status.json").exists())

    def test_observatory_status_governance(self) -> None:
        """observatory_status governance block has required fields."""
        import hermes_synthesis_observatory as hso
        status = hso.observatory_status(output_dir=self.output_dir)
        gov = status["governance"]
        self.assertEqual(gov["truth_status"], "unverified")
        self.assertTrue(gov["no_truth_promotion"])

    # -----------------------------------------------------------------------
    # Telegram digest tests
    # -----------------------------------------------------------------------

    def test_telegram_digest_formats_cleanly(self) -> None:
        """format_observatory_telegram_digest returns correct structure."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        digest = hso.format_observatory_telegram_digest([exp])
        self.assertIsInstance(digest, str)
        self.assertGreater(len(digest), 0)
        self.assertIn("Frontier Observatory", digest)
        self.assertIn("Frontier:", digest)
        self.assertIn("Sources:", digest)
        self.assertIn("Reason:", digest)
        self.assertIn("Operator review required", digest)
        self.assertIn("Advisory only", digest)
        self.assertIn("No trading", digest)
        self.assertIn("No replay execution", digest)
        self.assertIn("truth_status: unverified", digest)
        self.assertIn("confidence: weak_signal", digest)

    def test_telegram_digest_shows_source_names(self) -> None:
        """Telegram digest shows contributing source titles."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        digest = hso.format_observatory_telegram_digest([exp])
        self.assertIn("Replay Starvation", digest)

    def test_telegram_digest_shows_reason(self) -> None:
        """Telegram digest shows reason information."""
        import hermes_synthesis_observatory as hso
        exp = hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE)
        digest = hso.format_observatory_telegram_digest([exp])
        self.assertIn("Reason:", digest)

    def test_telegram_digest_empty_list(self) -> None:
        """format_observatory_telegram_digest handles empty explanation list."""
        import hermes_synthesis_observatory as hso
        digest = hso.format_observatory_telegram_digest([])
        self.assertIsInstance(digest, str)
        self.assertIn("Observatory", digest)

    def test_telegram_digest_multiple_frontiers(self) -> None:
        """Telegram digest shows up to top_n frontiers."""
        import hermes_synthesis_observatory as hso
        exps = [
            hso._build_frontier_explanation(SAMPLE_SYNTHESIS_CANDIDATE),
            hso._build_frontier_explanation(SAMPLE_SYNTHESIS_WITH_ENTITY),
        ]
        digest = hso.format_observatory_telegram_digest(exps, top_n=2)
        self.assertIn("Frontier:", digest)


if __name__ == "__main__":
    unittest.main(verbosity=2)
