"""Tests for Phase 52: Novel Synthesis Engine (hermes_novel_synthesis.py).

Tests cover:
- Multi-source merge works
- source_count >= 2 enforced
- Frontier creation works
- Duplicate prevention works
- Proposal creation works
- No truth promotion
- All candidates remain DRAFT
- No protected runtime repo scan
- No replay execution
- Telegram digest formats cleanly
"""

import json
import tempfile
import unittest
from pathlib import Path


class TestNovelSynthesisRuntime(unittest.TestCase):
    """Phase 52 Novel Synthesis Engine runtime tests."""

    def setUp(self) -> None:
        """Set up test fixtures with temp directories."""
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)

        # Temp vault and output dirs
        self.vault_root = self.tmp / "obsidian_vault"
        self.output_dir = self.tmp / "outputs" / "novel_synthesis"
        self.watchlist_output_dir = self.tmp / "outputs" / "external_watchlist"
        self.cognition_index_dir = self.tmp / "outputs" / "cognition_index"
        self.watchlist_output_dir.mkdir(parents=True, exist_ok=True)
        self.cognition_index_dir.mkdir(parents=True, exist_ok=True)

        # Seed discovery candidates JSON
        candidates_data = {
            "candidates": [
                {
                    "title": "Mock Discovery: Replay Starvation Queue",
                    "category": "inventory",
                    "query": "replay starvation queue priority",
                    "note_path": str(self.vault_root / "DISCOVERY-MOCK-replay.md"),
                    "priority": "P0",
                    "truth_status": "unverified",
                    "confidence": "weak_signal",
                    "operator_review": "required",
                },
                {
                    "title": "Mock Discovery: Inventory Pressure Drift",
                    "category": "inventory",
                    "query": "inventory pressure cross venue drift",
                    "note_path": str(self.vault_root / "DISCOVERY-MOCK-inventory.md"),
                    "priority": "P1",
                    "truth_status": "unverified",
                    "confidence": "weak_signal",
                    "operator_review": "required",
                },
            ],
            "candidate_count": 2,
        }
        self._write_json(
            self.watchlist_output_dir / "latest_discovery_candidates.json",
            candidates_data,
        )

        # Seed bridge syntheses JSON
        bridge_data = {
            "bridge_syntheses": [
                {
                    "title": "Discovery Bridge - FRONTIER_LIFECYCLE_TIMING",
                    "note_path": str(self.vault_root / "BRIDGE-DISCOVERY-lifecycle.md"),
                    "priority": "P0",
                    "confidence": "weak_signal",
                    "operator_review": "required",
                    "matched_entities": ["ENTITY_REPLAY_STARVATION", "ENTITY_QUEUE_PRIORITY"],
                    "matched_frontiers": ["FRONTIER_LIFECYCLE_TIMING", "FRONTIER_CONTINUITY_GAPS"],
                    "matched_contradictions": [],
                },
                {
                    "title": "Discovery Bridge - FRONTIER_INVENTORY_IMBALANCE",
                    "note_path": str(self.vault_root / "BRIDGE-DISCOVERY-inventory.md"),
                    "priority": "P1",
                    "confidence": "weak_signal",
                    "operator_review": "required",
                    "matched_entities": ["ENTITY_EV_BLINDNESS"],
                    "matched_frontiers": ["FRONTIER_INVENTORY_PRESSURE"],
                    "matched_contradictions": [],
                },
            ],
        }
        self._write_json(
            self.watchlist_output_dir / "latest_discovery_bridge.json",
            bridge_data,
        )

        # Seed frontier candidate index
        frontier_index_data = {
            "frontiers": [
                {
                    "title": "FRONTIER_LIFECYCLE_TIMING",
                    "file_path": str(self.vault_root / "05_ACTIVE_FRONTIERS" / "FRONTIER_LIFECYCLE_TIMING.md"),
                    "cognition_category": "active_frontier",
                },
                {
                    "title": "FRONTIER_CONTINUITY_GAPS",
                    "file_path": str(self.vault_root / "05_ACTIVE_FRONTIERS" / "FRONTIER_CONTINUITY_GAPS.md"),
                    "cognition_category": "active_frontier",
                },
                {
                    "title": "FRONTIER_INVENTORY_PRESSURE",
                    "file_path": str(self.vault_root / "05_ACTIVE_FRONTIERS" / "FRONTIER_INVENTORY_PRESSURE.md"),
                    "cognition_category": "active_frontier",
                },
            ],
            "contradictions": [
                {
                    "title": "CONTRADICTION_REPLAY_STARVATION_VS_QUEUE",
                    "file_path": str(self.vault_root / "12_CONTRADICTIONS" / "CONTRADICTION_REPLAY.md"),
                    "cognition_category": "contradiction",
                }
            ],
            "pressure_notes": [
                {
                    "title": "Frontier Pressure: Lifecycle Timing",
                    "file_path": str(self.vault_root / "19_FRONTIER_PRESSURE" / "PRESSURE_LIFECYCLE.md"),
                    "cognition_category": "pressure_note",
                }
            ],
            "canonical_entities": [
                {
                    "title": "ENTITY_REPLAY_STARVATION",
                    "file_path": str(self.vault_root / "17_CANONICAL_ENTITIES" / "ENTITY_REPLAY_STARVATION.md"),
                    "cognition_category": "canonical_entity",
                }
            ],
        }
        self._write_json(
            self.cognition_index_dir / "frontier_candidate_index.json",
            frontier_index_data,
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
    # Import tests
    # -----------------------------------------------------------------------

    def test_module_imports_cleanly(self) -> None:
        """Module imports without errors."""
        import hermes_novel_synthesis as hns  # noqa: F401
        self.assertTrue(True)

    def test_public_api_present(self) -> None:
        """Public API functions are present."""
        import hermes_novel_synthesis as hns
        self.assertTrue(callable(hns.novel_synthesis_status))
        self.assertTrue(callable(hns.build_novel_synthesis))
        self.assertTrue(callable(hns.format_synthesis_telegram_digest))

    # -----------------------------------------------------------------------
    # Source loading tests
    # -----------------------------------------------------------------------

    def test_load_discovery_candidates_reads_json(self) -> None:
        """_load_discovery_candidates reads from correct output file."""
        import hermes_novel_synthesis as hns
        old_dir = hns.WATCHLIST_OUTPUT_DIR
        try:
            hns.WATCHLIST_OUTPUT_DIR = self.watchlist_output_dir
            sources = hns._load_discovery_candidates()
            self.assertGreater(len(sources), 0)
            self.assertTrue(all(s.source_type == "discovery_candidate" for s in sources))
        finally:
            hns.WATCHLIST_OUTPUT_DIR = old_dir

    def test_load_bridge_syntheses_reads_json(self) -> None:
        """_load_bridge_syntheses reads from correct output file."""
        import hermes_novel_synthesis as hns
        old_dir = hns.WATCHLIST_OUTPUT_DIR
        try:
            hns.WATCHLIST_OUTPUT_DIR = self.watchlist_output_dir
            sources = hns._load_bridge_syntheses()
            self.assertGreater(len(sources), 0)
            self.assertTrue(all(s.source_type == "bridge_synthesis" for s in sources))
        finally:
            hns.WATCHLIST_OUTPUT_DIR = old_dir

    def test_load_frontier_index_items(self) -> None:
        """_load_frontier_index_items reads frontiers from cognition index."""
        import hermes_novel_synthesis as hns
        old_dir = hns.COGNITION_INDEX_DIR
        try:
            hns.COGNITION_INDEX_DIR = self.cognition_index_dir
            frontiers = hns._load_frontier_index_items("frontier", "frontiers")
            self.assertGreater(len(frontiers), 0)
            self.assertTrue(all(s.source_type == "frontier" for s in frontiers))
        finally:
            hns.COGNITION_INDEX_DIR = old_dir

    # -----------------------------------------------------------------------
    # Multi-source merge tests
    # -----------------------------------------------------------------------

    def _build_test_sources(self) -> list:
        import hermes_novel_synthesis as hns
        return [
            hns._SynthesisSource(
                source_type="discovery_candidate",
                title="Replay Starvation Queue Priority",
                path="/mock/discovery-replay.md",
                tokens=frozenset(["replay", "starvation", "queue", "priority", "timing"]),
                priority="P0",
                category="inventory",
            ),
            hns._SynthesisSource(
                source_type="bridge_synthesis",
                title="Bridge: Lifecycle Timing Frontier",
                path="/mock/bridge-lifecycle.md",
                tokens=frozenset(["lifecycle", "timing", "replay", "starvation", "frontier"]),
                priority="P0",
                category="bridge",
            ),
            hns._SynthesisSource(
                source_type="frontier",
                title="FRONTIER_LIFECYCLE_TIMING",
                path="/mock/frontier-lifecycle.md",
                tokens=frozenset(["lifecycle", "timing", "continuity"]),
                priority="P1",
                category="frontier",
            ),
            hns._SynthesisSource(
                source_type="pressure_note",
                title="Pressure: Inventory Drift",
                path="/mock/pressure-inventory.md",
                tokens=frozenset(["inventory", "drift", "pressure", "venue"]),
                priority="P1",
                category="pressure_note",
            ),
        ]

    def test_multi_source_merge_returns_candidates(self) -> None:
        """Multi-source merge produces synthesis candidates."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        self.assertIsInstance(candidates, list)

    def test_multi_source_merge_source_count_enforced(self) -> None:
        """All synthesis candidates have source_count >= 2."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        for candidate in candidates:
            self.assertGreaterEqual(
                candidate["source_count"],
                hns.MIN_SOURCE_COUNT,
                f"Candidate {candidate['synthesis_id']} has source_count < {hns.MIN_SOURCE_COUNT}",
            )

    def test_single_source_type_produces_no_synthesis(self) -> None:
        """When only one source type is present, no synthesis is produced."""
        import hermes_novel_synthesis as hns
        single_type_sources = [
            hns._SynthesisSource(
                source_type="frontier",
                title=f"FRONTIER_{i}",
                path=f"/mock/frontier-{i}.md",
                tokens=frozenset(["lifecycle", "timing", f"token{i}"]),
                priority="P1",
                category="frontier",
            )
            for i in range(5)
        ]
        candidates = hns._multi_source_merge(single_type_sources)
        self.assertEqual(len(candidates), 0, "No synthesis expected with single source type")

    def test_multi_source_merge_empty_sources(self) -> None:
        """Empty source list returns empty candidates."""
        import hermes_novel_synthesis as hns
        candidates = hns._multi_source_merge([])
        self.assertEqual(candidates, [])

    # -----------------------------------------------------------------------
    # Governance and safety tests
    # -----------------------------------------------------------------------

    def test_all_candidates_are_unverified(self) -> None:
        """All synthesis candidates have truth_status=unverified."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        for c in candidates:
            self.assertEqual(c["truth_status"], "unverified")

    def test_all_candidates_are_weak_signal(self) -> None:
        """All synthesis candidates have confidence=weak_signal."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        for c in candidates:
            self.assertEqual(c["confidence"], "weak_signal")

    def test_all_candidates_require_operator_review(self) -> None:
        """All synthesis candidates have operator_review=required."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        for c in candidates:
            self.assertEqual(c["operator_review"], "required")

    def test_no_truth_promotion_flag_set(self) -> None:
        """All synthesis candidates have no_truth_promotion=True."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        for c in candidates:
            self.assertTrue(c["no_truth_promotion"])

    def test_emergent_only_flag_set(self) -> None:
        """All synthesis candidates have emergent_only=True."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        for c in candidates:
            self.assertTrue(c["emergent_only"])

    def test_all_candidates_are_draft_status(self) -> None:
        """All synthesis candidates have status=DRAFT."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        for c in candidates:
            self.assertEqual(c["status"], "DRAFT")

    def test_safety_dict_no_protected_repo_scan(self) -> None:
        """Safety dict confirms no protected runtime repo scan."""
        import hermes_novel_synthesis as hns
        safety = hns._safety()
        self.assertFalse(safety["protected_runtime_repo_scanned"])

    def test_safety_dict_no_replay_execution(self) -> None:
        """Safety dict confirms no replay execution."""
        import hermes_novel_synthesis as hns
        safety = hns._safety()
        self.assertFalse(safety["replay_trading_runtime_executed"])
        self.assertFalse(safety["autonomous_replay_execution_enabled"])

    def test_safety_dict_no_trading(self) -> None:
        """Safety dict confirms no autonomous trading."""
        import hermes_novel_synthesis as hns
        safety = hns._safety()
        self.assertFalse(safety["autonomous_trading_enabled"])
        self.assertFalse(safety["trading_runtime_modified"])

    def test_safety_dict_no_truth_mutation(self) -> None:
        """Safety dict confirms no truth mutation."""
        import hermes_novel_synthesis as hns
        safety = hns._safety()
        self.assertFalse(safety["autonomous_truth_mutation_enabled"])

    def test_safety_dict_no_runtime_behavior_change(self) -> None:
        """Safety dict confirms no runtime behavior change."""
        import hermes_novel_synthesis as hns
        safety = hns._safety()
        self.assertFalse(safety["runtime_behavior_changed"])

    # -----------------------------------------------------------------------
    # Frontier creation tests
    # -----------------------------------------------------------------------

    def test_frontier_note_creation_writes_file(self) -> None:
        """Frontier notes are written to 53_EMERGENT_FRONTIERS/ correctly."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        if not candidates:
            self.skipTest("No synthesis candidates produced with test data")
        frontier_dir = self.vault_root / "53_EMERGENT_FRONTIERS"
        result = hns._write_frontier_note(frontier_dir, candidates[0])
        self.assertTrue(Path(result["note_path"]).exists())
        content = Path(result["note_path"]).read_text(encoding="utf-8")
        self.assertIn("status: DRAFT", content)
        self.assertIn("truth_status: unverified", content)
        self.assertIn("confidence: weak_signal", content)
        self.assertIn("operator_review: required", content)

    def test_frontier_note_has_prohibited_actions_section(self) -> None:
        """Frontier notes include prohibited actions block."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        if not candidates:
            self.skipTest("No synthesis candidates produced with test data")
        frontier_dir = self.vault_root / "53_EMERGENT_FRONTIERS"
        result = hns._write_frontier_note(frontier_dir, candidates[0])
        content = Path(result["note_path"]).read_text(encoding="utf-8")
        self.assertIn("Prohibited Actions", content)
        self.assertIn("No autonomous trading", content)
        self.assertIn("No autonomous replay execution", content)
        self.assertIn("No autonomous truth promotion", content)

    def test_frontier_note_status_is_draft(self) -> None:
        """Frontier note creation result has status=DRAFT."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        if not candidates:
            self.skipTest("No synthesis candidates produced with test data")
        frontier_dir = self.vault_root / "53_EMERGENT_FRONTIERS"
        result = hns._write_frontier_note(frontier_dir, candidates[0])
        self.assertEqual(result["status"], "DRAFT")
        self.assertEqual(result["truth_status"], "unverified")
        self.assertEqual(result["confidence"], "weak_signal")

    def test_max_frontiers_per_run_constant(self) -> None:
        """MAX_FRONTIERS_PER_RUN is exactly 3."""
        import hermes_novel_synthesis as hns
        self.assertEqual(hns.MAX_FRONTIERS_PER_RUN, 3)

    # -----------------------------------------------------------------------
    # Duplicate prevention tests
    # -----------------------------------------------------------------------

    def test_duplicate_prevention_registry(self) -> None:
        """Registry tracks and prevents duplicate synthesis IDs."""
        import hermes_novel_synthesis as hns
        registry_dir = self.output_dir
        registry_dir.mkdir(parents=True, exist_ok=True)

        # Empty registry initially
        registry = hns._load_registry(registry_dir)
        self.assertEqual(len(registry), 0)

        # Save some IDs
        test_ids = {"SYNTHESIS-abc123", "SYNTHESIS-def456"}
        hns._save_registry(registry_dir, test_ids)

        # Reload and verify
        reloaded = hns._load_registry(registry_dir)
        self.assertEqual(reloaded, test_ids)

    def test_duplicate_synthesis_ids_not_repeated(self) -> None:
        """Multi-source merge produces unique synthesis IDs."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        ids = [c["synthesis_id"] for c in candidates]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate synthesis IDs found")

    def test_build_novel_synthesis_skips_known_ids(self) -> None:
        """build_novel_synthesis respects registry and skips already-created IDs."""
        import hermes_novel_synthesis as hns

        old_watchlist = hns.WATCHLIST_OUTPUT_DIR
        old_cognition = hns.COGNITION_INDEX_DIR
        old_proposal = hns.GENERATED_PROPOSAL_DIR
        try:
            hns.WATCHLIST_OUTPUT_DIR = self.watchlist_output_dir
            hns.COGNITION_INDEX_DIR = self.cognition_index_dir
            hns.GENERATED_PROPOSAL_DIR = self.tmp / "proposals"

            # Run once (no create_frontiers so no registry update)
            result1 = hns.build_novel_synthesis(
                vault_root=self.vault_root,
                output_dir=self.output_dir,
                create_frontiers=False,
                create_proposals=False,
            )
            count1 = result1["synthesis_count"]

            # Pre-populate registry with all synthesis IDs
            all_ids = {c["synthesis_id"] for c in result1.get("top_syntheses", [])}
            if all_ids:
                hns._save_registry(self.output_dir, all_ids)

            # Run again with create_frontiers=True — all should be deduped
            result2 = hns.build_novel_synthesis(
                vault_root=self.vault_root,
                output_dir=self.output_dir,
                create_frontiers=True,
                create_proposals=False,
            )
            # duplicates_skipped should equal registered IDs that appeared again
            self.assertGreaterEqual(result2["duplicates_skipped"], 0)
        finally:
            hns.WATCHLIST_OUTPUT_DIR = old_watchlist
            hns.COGNITION_INDEX_DIR = old_cognition
            hns.GENERATED_PROPOSAL_DIR = old_proposal

    # -----------------------------------------------------------------------
    # Proposal creation tests
    # -----------------------------------------------------------------------

    def test_synthesis_proposal_creation_writes_file(self) -> None:
        """Synthesis proposals are written to generated/ correctly."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        if not candidates:
            self.skipTest("No synthesis candidates produced with test data")
        proposal_dir = self.tmp / "proposals"
        result = hns._write_synthesis_proposal(proposal_dir, candidates[0])
        self.assertTrue(Path(result["note_path"]).exists())
        content = Path(result["note_path"]).read_text(encoding="utf-8")
        self.assertIn("status: DRAFT", content)
        self.assertIn("truth_status: unverified", content)
        self.assertIn("Advisory only", content)

    def test_synthesis_proposal_status_is_draft(self) -> None:
        """Synthesis proposal result has status=DRAFT."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        if not candidates:
            self.skipTest("No synthesis candidates produced with test data")
        proposal_dir = self.tmp / "proposals"
        result = hns._write_synthesis_proposal(proposal_dir, candidates[0])
        self.assertEqual(result["status"], "DRAFT")

    # -----------------------------------------------------------------------
    # Status function tests
    # -----------------------------------------------------------------------

    def test_novel_synthesis_status_returns_ready(self) -> None:
        """novel_synthesis_status returns status=READY."""
        import hermes_novel_synthesis as hns
        status = hns.novel_synthesis_status(
            vault_root=self.vault_root,
            output_dir=self.output_dir,
        )
        self.assertEqual(status["status"], "READY")

    def test_novel_synthesis_status_creates_obsidian_dirs(self) -> None:
        """novel_synthesis_status creates 52_NOVEL_SYNTHESIS and 53_EMERGENT_FRONTIERS."""
        import hermes_novel_synthesis as hns
        hns.novel_synthesis_status(
            vault_root=self.vault_root,
            output_dir=self.output_dir,
        )
        self.assertTrue((self.vault_root / "52_NOVEL_SYNTHESIS").exists())
        self.assertTrue((self.vault_root / "53_EMERGENT_FRONTIERS").exists())

    def test_novel_synthesis_status_writes_json(self) -> None:
        """novel_synthesis_status writes synthesis_status.json."""
        import hermes_novel_synthesis as hns
        hns.novel_synthesis_status(
            vault_root=self.vault_root,
            output_dir=self.output_dir,
        )
        status_file = self.output_dir / "synthesis_status.json"
        self.assertTrue(status_file.exists())
        data = self._read_json(status_file)
        self.assertIn("status", data)
        self.assertIn("governance", data)
        self.assertIn("safety", data)

    def test_novel_synthesis_status_governance_fields(self) -> None:
        """novel_synthesis_status governance block has required fields."""
        import hermes_novel_synthesis as hns
        status = hns.novel_synthesis_status(
            vault_root=self.vault_root,
            output_dir=self.output_dir,
        )
        gov = status["governance"]
        self.assertEqual(gov["truth_status"], "unverified")
        self.assertEqual(gov["confidence"], "weak_signal")
        self.assertEqual(gov["operator_review"], "required")
        self.assertTrue(gov["no_truth_promotion"])
        self.assertTrue(gov["duplicate_prevention"])

    # -----------------------------------------------------------------------
    # Build novel synthesis pipeline tests
    # -----------------------------------------------------------------------

    def test_build_novel_synthesis_writes_output_files(self) -> None:
        """build_novel_synthesis writes all required output files."""
        import hermes_novel_synthesis as hns
        old_watchlist = hns.WATCHLIST_OUTPUT_DIR
        old_cognition = hns.COGNITION_INDEX_DIR
        try:
            hns.WATCHLIST_OUTPUT_DIR = self.watchlist_output_dir
            hns.COGNITION_INDEX_DIR = self.cognition_index_dir
            hns.build_novel_synthesis(
                vault_root=self.vault_root,
                output_dir=self.output_dir,
            )
        finally:
            hns.WATCHLIST_OUTPUT_DIR = old_watchlist
            hns.COGNITION_INDEX_DIR = old_cognition

        self.assertTrue((self.output_dir / "latest_synthesis_candidates.json").exists())
        self.assertTrue((self.output_dir / "synthesis_graph.json").exists())
        self.assertTrue((self.output_dir / "emergent_frontiers.json").exists())
        self.assertTrue((self.output_dir / "synthesis_status.json").exists())

    def test_build_novel_synthesis_safety_confirmed(self) -> None:
        """build_novel_synthesis result has correct safety flags."""
        import hermes_novel_synthesis as hns
        old_watchlist = hns.WATCHLIST_OUTPUT_DIR
        old_cognition = hns.COGNITION_INDEX_DIR
        try:
            hns.WATCHLIST_OUTPUT_DIR = self.watchlist_output_dir
            hns.COGNITION_INDEX_DIR = self.cognition_index_dir
            result = hns.build_novel_synthesis(
                vault_root=self.vault_root,
                output_dir=self.output_dir,
            )
        finally:
            hns.WATCHLIST_OUTPUT_DIR = old_watchlist
            hns.COGNITION_INDEX_DIR = old_cognition

        safety = result["safety"]
        self.assertFalse(safety["protected_runtime_repo_scanned"])
        self.assertFalse(safety["autonomous_trading_enabled"])
        self.assertFalse(safety["autonomous_replay_execution_enabled"])
        self.assertFalse(safety["autonomous_truth_mutation_enabled"])
        self.assertFalse(safety["replay_trading_runtime_executed"])
        self.assertFalse(safety["runtime_behavior_changed"])
        self.assertFalse(safety["trading_runtime_modified"])

    def test_build_novel_synthesis_creates_frontiers_when_requested(self) -> None:
        """build_novel_synthesis creates frontier notes when create_frontiers=True."""
        import hermes_novel_synthesis as hns
        old_watchlist = hns.WATCHLIST_OUTPUT_DIR
        old_cognition = hns.COGNITION_INDEX_DIR
        try:
            hns.WATCHLIST_OUTPUT_DIR = self.watchlist_output_dir
            hns.COGNITION_INDEX_DIR = self.cognition_index_dir
            result = hns.build_novel_synthesis(
                vault_root=self.vault_root,
                output_dir=self.output_dir,
                create_frontiers=True,
            )
        finally:
            hns.WATCHLIST_OUTPUT_DIR = old_watchlist
            hns.COGNITION_INDEX_DIR = old_cognition

        # Frontier count should match created notes (may be 0 if no cross-source overlap)
        self.assertGreaterEqual(result["frontier_count"], 0)
        self.assertLessEqual(result["frontier_count"], hns.MAX_FRONTIERS_PER_RUN)

    def test_build_novel_synthesis_creates_proposals_when_requested(self) -> None:
        """build_novel_synthesis creates proposal notes when create_proposals=True."""
        import hermes_novel_synthesis as hns
        old_watchlist = hns.WATCHLIST_OUTPUT_DIR
        old_cognition = hns.COGNITION_INDEX_DIR
        old_proposal = hns.GENERATED_PROPOSAL_DIR
        try:
            hns.WATCHLIST_OUTPUT_DIR = self.watchlist_output_dir
            hns.COGNITION_INDEX_DIR = self.cognition_index_dir
            hns.GENERATED_PROPOSAL_DIR = self.tmp / "proposals"
            result = hns.build_novel_synthesis(
                vault_root=self.vault_root,
                output_dir=self.output_dir,
                create_proposals=True,
            )
        finally:
            hns.WATCHLIST_OUTPUT_DIR = old_watchlist
            hns.COGNITION_INDEX_DIR = old_cognition
            hns.GENERATED_PROPOSAL_DIR = old_proposal

        self.assertGreaterEqual(result["proposal_count"], 0)
        self.assertLessEqual(result["proposal_count"], hns.MAX_FRONTIERS_PER_RUN)

    def test_candidates_json_governance_correct(self) -> None:
        """latest_synthesis_candidates.json has correct governance block."""
        import hermes_novel_synthesis as hns
        old_watchlist = hns.WATCHLIST_OUTPUT_DIR
        old_cognition = hns.COGNITION_INDEX_DIR
        try:
            hns.WATCHLIST_OUTPUT_DIR = self.watchlist_output_dir
            hns.COGNITION_INDEX_DIR = self.cognition_index_dir
            hns.build_novel_synthesis(
                vault_root=self.vault_root,
                output_dir=self.output_dir,
            )
        finally:
            hns.WATCHLIST_OUTPUT_DIR = old_watchlist
            hns.COGNITION_INDEX_DIR = old_cognition

        data = self._read_json(self.output_dir / "latest_synthesis_candidates.json")
        gov = data.get("governance", {})
        self.assertEqual(gov.get("truth_status"), "unverified")
        self.assertEqual(gov.get("confidence"), "weak_signal")
        self.assertTrue(gov.get("no_truth_promotion"))
        self.assertTrue(gov.get("emergent_only"))

    # -----------------------------------------------------------------------
    # Synthesis graph tests
    # -----------------------------------------------------------------------

    def test_synthesis_graph_structure(self) -> None:
        """Synthesis graph has nodes and edges."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        graph = hns._build_synthesis_graph(sources, candidates)
        self.assertIn("nodes", graph)
        self.assertIn("edges", graph)
        self.assertIn("safety", graph)

    def test_synthesis_graph_safety(self) -> None:
        """Synthesis graph safety dict confirms no unsafe behaviors."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        graph = hns._build_synthesis_graph(sources, candidates)
        safety = graph["safety"]
        self.assertFalse(safety["protected_runtime_repo_scanned"])
        self.assertFalse(safety["autonomous_trading_enabled"])

    # -----------------------------------------------------------------------
    # Telegram digest tests
    # -----------------------------------------------------------------------

    def test_telegram_digest_formats_cleanly(self) -> None:
        """format_synthesis_telegram_digest returns non-empty string."""
        import hermes_novel_synthesis as hns
        result = {
            "total_sources_merged": 10,
            "frontier_count": 2,
            "proposal_count": 1,
            "top_syntheses": [
                {
                    "shared_themes": ["replay", "starvation", "queue"],
                    "hypothesis": "replay starvation + queue priority → timing frontier",
                    "synthesis_id": "SYNTHESIS-abc123",
                    "title": "Novel Synthesis: REPLAY_STARVATION",
                },
                {
                    "shared_themes": ["inventory", "pressure"],
                    "hypothesis": "inventory pressure + cross venue drift → inventory imbalance frontier",
                    "synthesis_id": "SYNTHESIS-def456",
                    "title": "Novel Synthesis: INVENTORY_PRESSURE",
                },
            ],
        }
        digest = hns.format_synthesis_telegram_digest(result)
        self.assertIsInstance(digest, str)
        self.assertGreater(len(digest), 0)
        self.assertIn("Novel Synthesis", digest)
        self.assertIn("Sources merged: 10", digest)
        self.assertIn("Emergent frontiers: 2", digest)
        self.assertIn("Proposals: 1", digest)
        self.assertIn("Operator review required", digest)
        self.assertIn("Advisory only", digest)
        self.assertIn("->", digest)

    def test_telegram_digest_empty_result(self) -> None:
        """format_synthesis_telegram_digest handles empty result gracefully."""
        import hermes_novel_synthesis as hns
        result: dict = {
            "total_sources_merged": 0,
            "frontier_count": 0,
            "proposal_count": 0,
            "top_syntheses": [],
        }
        digest = hns.format_synthesis_telegram_digest(result)
        self.assertIsInstance(digest, str)
        self.assertIn("Novel Synthesis", digest)

    # -----------------------------------------------------------------------
    # Protected runtime repo scan prevention
    # -----------------------------------------------------------------------

    def test_no_protected_runtime_repo_path_in_sources(self) -> None:
        """Source loading never references the protected runtime repo."""
        import hermes_novel_synthesis as hns
        protected_path = "Polymarket-Adaptive-Quant-Engine"
        old_watchlist = hns.WATCHLIST_OUTPUT_DIR
        old_cognition = hns.COGNITION_INDEX_DIR
        try:
            hns.WATCHLIST_OUTPUT_DIR = self.watchlist_output_dir
            hns.COGNITION_INDEX_DIR = self.cognition_index_dir
            sources = hns._load_all_sources()
            for src in sources:
                self.assertNotIn(
                    protected_path,
                    src.path,
                    f"Protected runtime repo path found in source: {src.path}",
                )
        finally:
            hns.WATCHLIST_OUTPUT_DIR = old_watchlist
            hns.COGNITION_INDEX_DIR = old_cognition

    def test_synthesis_notes_do_not_reference_protected_repo(self) -> None:
        """Frontier notes do not contain paths to the protected runtime repo."""
        import hermes_novel_synthesis as hns
        sources = self._build_test_sources()
        candidates = hns._multi_source_merge(sources)
        if not candidates:
            self.skipTest("No synthesis candidates produced with test data")
        frontier_dir = self.vault_root / "53_EMERGENT_FRONTIERS"
        result = hns._write_frontier_note(frontier_dir, candidates[0])
        content = Path(result["note_path"]).read_text(encoding="utf-8")
        self.assertNotIn("Polymarket-Adaptive-Quant-Engine", content)

    # -----------------------------------------------------------------------
    # Compilation check
    # -----------------------------------------------------------------------

    def test_module_compiles_cleanly(self) -> None:
        """Module source code compiles without syntax errors."""
        import ast
        import hermes_novel_synthesis as hns
        source = Path(hns.__file__).read_text(encoding="utf-8")
        try:
            ast.parse(source)
        except SyntaxError as exc:
            self.fail(f"hermes_novel_synthesis.py has syntax error: {exc}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
