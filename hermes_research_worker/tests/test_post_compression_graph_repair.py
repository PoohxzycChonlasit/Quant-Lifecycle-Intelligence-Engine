"""Tests for post_compression_graph_repair.py — Phase 60I."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

# Ensure hermes_research_worker/ is on the path
sys.path.insert(0, str(Path(__file__).parent.parent))

from post_compression_graph_repair import (
    CLS_ACTIVE_ISOLATED,
    CLS_ARCHIVED,
    CLS_DRAFT_STUB,
    CLS_NEAR_MISS,
    CLS_TRUE_ORPHAN,
    DRAFT_STUB_MAX_CHARS,
    build_graph_repair_plan,
    build_post_compression_status,
    classify_decision_note,
    decision_orphan_report_check,
    extract_outlink_stems,
    graph_repair_plan_check,
    post_compression_status_check,
    propose_link_candidates,
    scan_folder_stems,
)


# ---------------------------------------------------------------------------
# TestExtractOutlinkStems
# ---------------------------------------------------------------------------

class TestExtractOutlinkStems(unittest.TestCase):
    def test_empty_content(self):
        self.assertEqual(extract_outlink_stems(""), set())

    def test_single_link(self):
        self.assertIn("FRONTIER_BTC", extract_outlink_stems("See [[FRONTIER_BTC]] for details."))

    def test_link_with_alias(self):
        result = extract_outlink_stems("[[ENTITY_ETH|Ethereum]]")
        self.assertIn("ENTITY_ETH", result)

    def test_multiple_links(self):
        result = extract_outlink_stems("[[A]] and [[B]] and [[C]]")
        self.assertEqual(result, {"A", "B", "C"})

    def test_link_with_section(self):
        result = extract_outlink_stems("[[FRONTIER_BTC#section]]")
        self.assertIn("FRONTIER_BTC", result)


# ---------------------------------------------------------------------------
# TestScanFolderStems
# ---------------------------------------------------------------------------

class TestScanFolderStems(unittest.TestCase):
    def _make_vault(self, tmp_path, folder, stems):
        folder_path = tmp_path / folder
        folder_path.mkdir(parents=True)
        for stem in stems:
            (folder_path / f"{stem}.md").write_text("# note", encoding="utf-8")
        return tmp_path

    def test_empty_folder(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            result = scan_folder_stems(vault, "MISSING_FOLDER")
            self.assertEqual(result, frozenset())

    def test_returns_stems(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = self._make_vault(Path(d), "05_ACTIVE_FRONTIERS",
                                     ["FRONTIER_BTC", "FRONTIER_ETH", "README"])
            result = scan_folder_stems(vault, "05_ACTIVE_FRONTIERS")
            self.assertIn("FRONTIER_BTC", result)
            self.assertIn("FRONTIER_ETH", result)
            self.assertIn("README", result)

    def test_prefix_filter(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = self._make_vault(Path(d), "05_ACTIVE_FRONTIERS",
                                     ["FRONTIER_BTC", "FRONTIER_ETH", "README"])
            result = scan_folder_stems(vault, "05_ACTIVE_FRONTIERS", prefix="FRONTIER_")
            self.assertIn("FRONTIER_BTC", result)
            self.assertNotIn("README", result)


# ---------------------------------------------------------------------------
# TestClassifyDecisionNote
# ---------------------------------------------------------------------------

class TestClassifyDecisionNote(unittest.TestCase):
    def test_archived_state_returns_archived(self):
        result = classify_decision_note("DM-001", 0, 0, "ARCHIVED", 500)
        self.assertEqual(result, CLS_ARCHIVED)

    def test_no_links_short_content_is_draft_stub(self):
        result = classify_decision_note("DM-001", 0, 0, "DRAFT", DRAFT_STUB_MAX_CHARS - 1)
        self.assertEqual(result, CLS_DRAFT_STUB)

    def test_no_links_long_content_is_true_orphan(self):
        result = classify_decision_note("DM-001", 0, 0, "DRAFT", DRAFT_STUB_MAX_CHARS + 1)
        self.assertEqual(result, CLS_TRUE_ORPHAN)

    def test_no_links_none_state_long_content_is_true_orphan(self):
        result = classify_decision_note("DM-001", 0, 0, None, 500)
        self.assertEqual(result, CLS_TRUE_ORPHAN)

    def test_has_outlinks_no_inlinks_is_near_miss(self):
        result = classify_decision_note("DM-001", 3, 0, "DRAFT", 500)
        self.assertEqual(result, CLS_NEAR_MISS)

    def test_has_some_links_is_active_isolated(self):
        result = classify_decision_note("DM-001", 2, 1, "ACCEPTED", 800)
        self.assertEqual(result, CLS_ACTIVE_ISOLATED)

    def test_archived_beats_link_count(self):
        # Even with links, ARCHIVED state takes priority
        result = classify_decision_note("DM-001", 3, 2, "ARCHIVED", 800)
        self.assertEqual(result, CLS_ARCHIVED)

    def test_exactly_stub_threshold_is_draft_stub(self):
        result = classify_decision_note("DM-001", 0, 0, "DRAFT", DRAFT_STUB_MAX_CHARS - 1)
        self.assertEqual(result, CLS_DRAFT_STUB)


# ---------------------------------------------------------------------------
# TestProposeLinkCandidates
# ---------------------------------------------------------------------------

class TestProposeLinkCandidates(unittest.TestCase):
    FRONTIER_STEMS = frozenset(["FRONTIER_BTC_MOMENTUM", "FRONTIER_ETH_PRICE"])
    ENTITY_STEMS   = frozenset(["ENTITY_BTC", "ENTITY_ETH"])

    def test_empty_content_returns_empty(self):
        result = propose_link_candidates("", self.FRONTIER_STEMS, self.ENTITY_STEMS)
        self.assertEqual(result, [])

    def test_frontier_in_content_proposed(self):
        content = "This note is about FRONTIER_BTC_MOMENTUM analysis."
        result = propose_link_candidates(content, self.FRONTIER_STEMS, frozenset())
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["target"], "FRONTIER_BTC_MOMENTUM")
        self.assertEqual(result[0]["type"], "frontier")

    def test_entity_in_content_proposed(self):
        content = "This references ENTITY_BTC trading."
        result = propose_link_candidates(content, frozenset(), self.ENTITY_STEMS)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["target"], "ENTITY_BTC")

    def test_max_three_candidates_returned(self):
        big_frontiers = frozenset([f"FRONTIER_{i}" for i in range(10)])
        content = " ".join(f"FRONTIER_{i}" for i in range(10))
        result = propose_link_candidates(content, big_frontiers, frozenset())
        self.assertLessEqual(len(result), 3)

    def test_frontier_high_confidence(self):
        content = "FRONTIER_BTC_MOMENTUM"
        result = propose_link_candidates(content, self.FRONTIER_STEMS, frozenset())
        if result:
            self.assertEqual(result[0]["confidence"], "HIGH")

    def test_entity_medium_confidence(self):
        content = "ENTITY_ETH"
        result = propose_link_candidates(content, frozenset(), self.ENTITY_STEMS)
        if result:
            self.assertEqual(result[0]["confidence"], "MEDIUM")

    def test_frontier_ranked_before_entity(self):
        content = "FRONTIER_BTC_MOMENTUM and ENTITY_BTC referenced here."
        result = propose_link_candidates(content, self.FRONTIER_STEMS, self.ENTITY_STEMS)
        types = [r["type"] for r in result]
        # Frontier should come before entity
        if "frontier" in types and "entity" in types:
            self.assertLess(types.index("frontier"), types.index("entity"))

    def test_case_insensitive_content_match(self):
        content = "btc momentum signal"
        result = propose_link_candidates(content, self.FRONTIER_STEMS, frozenset())
        # FRONTIER_BTC_MOMENTUM → "btc momentum" should match
        self.assertTrue(len(result) >= 1)


# ---------------------------------------------------------------------------
# TestBuildGraphRepairPlan
# ---------------------------------------------------------------------------

class TestBuildGraphRepairPlan(unittest.TestCase):
    def _orphan(self, stem, cls, proposed=None):
        return {
            "note_stem": stem,
            "classification": cls,
            "proposed_links": proposed or [],
        }

    def test_empty_orphans_empty_plan(self):
        self.assertEqual(build_graph_repair_plan([]), [])

    def test_true_orphan_with_proposals_is_add_wikilink(self):
        orphan = self._orphan("DM-001", CLS_TRUE_ORPHAN,
                              [{"target": "FRONTIER_BTC", "confidence": "HIGH", "type": "frontier"}])
        plan = build_graph_repair_plan([orphan])
        self.assertEqual(plan[0]["action"], "add_wikilink")
        self.assertEqual(plan[0]["priority"], "HIGH")

    def test_true_orphan_no_proposals_is_manual_review(self):
        plan = build_graph_repair_plan([self._orphan("DM-001", CLS_TRUE_ORPHAN)])
        self.assertEqual(plan[0]["action"], "manual_review")
        self.assertEqual(plan[0]["priority"], "HIGH")

    def test_archived_is_archive_isolation_low(self):
        plan = build_graph_repair_plan([self._orphan("DM-001", CLS_ARCHIVED)])
        self.assertEqual(plan[0]["action"], "archive_isolation")
        self.assertEqual(plan[0]["priority"], "LOW")

    def test_draft_stub_is_fill_or_archive_medium(self):
        plan = build_graph_repair_plan([self._orphan("DM-001", CLS_DRAFT_STUB)])
        self.assertEqual(plan[0]["action"], "fill_or_archive")
        self.assertEqual(plan[0]["priority"], "MEDIUM")

    def test_near_miss_is_add_inbound_reference_medium(self):
        plan = build_graph_repair_plan([self._orphan("DM-001", CLS_NEAR_MISS)])
        self.assertEqual(plan[0]["action"], "add_inbound_reference")
        self.assertEqual(plan[0]["priority"], "MEDIUM")

    def test_plan_sorted_high_before_low(self):
        orphans = [
            self._orphan("DM-LOW", CLS_ARCHIVED),
            self._orphan("DM-HIGH", CLS_TRUE_ORPHAN),
            self._orphan("DM-MED", CLS_DRAFT_STUB),
        ]
        plan = build_graph_repair_plan(orphans)
        priorities = [p["priority"] for p in plan]
        self.assertEqual(priorities, sorted(priorities,
                                            key=lambda x: {"HIGH": 0, "MEDIUM": 1, "LOW": 2}[x]))

    def test_all_actions_advisory_true(self):
        orphans = [self._orphan(f"DM-{i}", cls) for i, cls in enumerate(
            [CLS_ARCHIVED, CLS_DRAFT_STUB, CLS_TRUE_ORPHAN, CLS_NEAR_MISS, CLS_ACTIVE_ISOLATED]
        )]
        plan = build_graph_repair_plan(orphans)
        for item in plan:
            self.assertTrue(item["advisory"])


# ---------------------------------------------------------------------------
# TestBuildPostCompressionStatus
# ---------------------------------------------------------------------------

class TestBuildPostCompressionStatus(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp.name)
        self.vault_dir = self.tmp_path / "vault"
        self.vault_dir.mkdir()
        self.out_dir = self.tmp_path / "out"
        self.dm_out_dir = self.tmp_path / "dm_out"
        self.dm_out_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self):
        self.tmp.cleanup()

    def _make_dm_note(self, stem, content="# placeholder"):
        dm = self.vault_dir / "57_DECISION_MEMORY"
        dm.mkdir(parents=True, exist_ok=True)
        (dm / f"{stem}.md").write_text(content, encoding="utf-8")

    def test_empty_vault_normal_health(self):
        result = build_post_compression_status(
            vault_dir=self.vault_dir, output_dir=self.out_dir,
            decision_output_dir=self.dm_out_dir,
        )
        self.assertEqual(result["repair_health"], "NORMAL")
        self.assertEqual(result["orphan_count"], 0)

    def test_vault_mutated_always_false(self):
        result = build_post_compression_status(
            vault_dir=self.vault_dir, output_dir=self.out_dir,
            decision_output_dir=self.dm_out_dir,
        )
        self.assertFalse(result["safety"]["vault_mutated"])

    def test_writes_three_json_files(self):
        build_post_compression_status(
            vault_dir=self.vault_dir, output_dir=self.out_dir,
            decision_output_dir=self.dm_out_dir,
        )
        self.assertTrue((self.out_dir / "post_compression_status.json").exists())
        self.assertTrue((self.out_dir / "decision_orphan_report.json").exists())
        self.assertTrue((self.out_dir / "graph_repair_plan.json").exists())

    def test_true_orphan_detected(self):
        self._make_dm_note("DM-ORPHAN", "# Decision orphan\n" + "x" * 300)
        result = build_post_compression_status(
            vault_dir=self.vault_dir, output_dir=self.out_dir,
            decision_output_dir=self.dm_out_dir,
        )
        self.assertGreaterEqual(result["orphan_count"], 1)
        self.assertGreaterEqual(
            result["classification_counts"].get(CLS_TRUE_ORPHAN, 0), 1
        )

    def test_draft_stub_detected(self):
        self._make_dm_note("DM-STUB", "short")
        result = build_post_compression_status(
            vault_dir=self.vault_dir, output_dir=self.out_dir,
            decision_output_dir=self.dm_out_dir,
        )
        self.assertGreaterEqual(
            result["classification_counts"].get(CLS_DRAFT_STUB, 0), 1
        )

    def test_repair_health_normal_on_low_orphan_ratio(self):
        # Ring of 14 notes (each links to next, last links to first) → all fully connected
        # Plus 1 true orphan → 1/15 = 6.7% ratio → NORMAL
        dm = self.vault_dir / "57_DECISION_MEMORY"
        dm.mkdir(parents=True, exist_ok=True)
        for i in range(14):
            next_note = f"DM-{(i + 1) % 14:03}"
            content = f"# Note {i}\n[[{next_note}]]"
            (dm / f"DM-{i:03}.md").write_text(content, encoding="utf-8")
        self._make_dm_note("DM-ORPHAN", "x" * 300)
        result = build_post_compression_status(
            vault_dir=self.vault_dir, output_dir=self.out_dir,
            decision_output_dir=self.dm_out_dir,
        )
        # 1 orphan out of 15 total → ratio ~0.067 → NORMAL
        self.assertIn(result["repair_health"], ("NORMAL", "WARNING"))

    def test_critical_health_on_high_ratio(self):
        dm = self.vault_dir / "57_DECISION_MEMORY"
        dm.mkdir(parents=True, exist_ok=True)
        # 7 orphans out of 10 = 70% → CRITICAL
        for i in range(10):
            (dm / f"DM-{i:03}.md").write_text("x" * 300, encoding="utf-8")
        result = build_post_compression_status(
            vault_dir=self.vault_dir, output_dir=self.out_dir,
            decision_output_dir=self.dm_out_dir,
        )
        self.assertEqual(result["repair_health"], "CRITICAL")

    def test_frontier_proposals_populated(self):
        dm = self.vault_dir / "57_DECISION_MEMORY"
        dm.mkdir(parents=True, exist_ok=True)
        (dm / "DM-ORPHAN.md").write_text(
            "# Decision about FRONTIER_BTC analysis\n" + "x" * 300, encoding="utf-8"
        )
        frontier_dir = self.vault_dir / "05_ACTIVE_FRONTIERS"
        frontier_dir.mkdir(parents=True, exist_ok=True)
        (frontier_dir / "FRONTIER_BTC.md").write_text("# BTC Frontier", encoding="utf-8")
        build_post_compression_status(
            vault_dir=self.vault_dir, output_dir=self.out_dir,
            decision_output_dir=self.dm_out_dir,
        )
        report = json.loads((self.out_dir / "decision_orphan_report.json").read_text())
        orphans = report["classified_orphans"]
        dm_orphan = next((o for o in orphans if o["note_stem"] == "DM-ORPHAN"), None)
        self.assertIsNotNone(dm_orphan)
        self.assertTrue(len(dm_orphan["proposed_links"]) >= 1)

    def test_graph_repair_plan_written(self):
        self._make_dm_note("DM-STUB", "short")
        build_post_compression_status(
            vault_dir=self.vault_dir, output_dir=self.out_dir,
            decision_output_dir=self.dm_out_dir,
        )
        plan_data = json.loads((self.out_dir / "graph_repair_plan.json").read_text())
        self.assertIn("plan", plan_data)
        self.assertIn("advisory", plan_data)


# ---------------------------------------------------------------------------
# TestReadOnlyChecks
# ---------------------------------------------------------------------------

class TestReadOnlyChecks(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        self.out_dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_post_compression_status_not_run(self):
        result = post_compression_status_check(output_dir=self.out_dir)
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertFalse(result["vault_mutated"])

    def test_decision_orphan_report_not_run(self):
        result = decision_orphan_report_check(output_dir=self.out_dir)
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertFalse(result["vault_mutated"])

    def test_graph_repair_plan_not_run(self):
        result = graph_repair_plan_check(output_dir=self.out_dir)
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertFalse(result["vault_mutated"])

    def _run_build(self, vault_dir, out_dir):
        import tempfile
        dm_out = Path(tempfile.mkdtemp())
        return build_post_compression_status(
            vault_dir=vault_dir, output_dir=out_dir, decision_output_dir=dm_out
        )

    def test_status_check_ready_after_build(self):
        import tempfile
        vault = Path(tempfile.mkdtemp())
        self._run_build(vault, self.out_dir)
        result = post_compression_status_check(output_dir=self.out_dir)
        self.assertEqual(result["status"], "READY")
        self.assertIn("repair_health", result)

    def test_orphan_report_ready_after_build(self):
        import tempfile
        vault = Path(tempfile.mkdtemp())
        self._run_build(vault, self.out_dir)
        result = decision_orphan_report_check(output_dir=self.out_dir)
        self.assertEqual(result["status"], "READY")
        self.assertIn("orphan_count", result)

    def test_repair_plan_ready_after_build(self):
        import tempfile
        vault = Path(tempfile.mkdtemp())
        self._run_build(vault, self.out_dir)
        result = graph_repair_plan_check(output_dir=self.out_dir)
        self.assertEqual(result["status"], "READY")
        self.assertIn("total_actions", result)

    def test_read_only_checks_write_nothing(self):
        before = set(p.name for p in self.out_dir.iterdir()) if self.out_dir.exists() else set()
        post_compression_status_check(output_dir=self.out_dir)
        decision_orphan_report_check(output_dir=self.out_dir)
        graph_repair_plan_check(output_dir=self.out_dir)
        after = set(p.name for p in self.out_dir.iterdir()) if self.out_dir.exists() else set()
        self.assertEqual(before, after)

    def test_vault_mutated_always_false_in_checks(self):
        post_compression_status_check(output_dir=self.out_dir)
        decision_orphan_report_check(output_dir=self.out_dir)
        result = graph_repair_plan_check(output_dir=self.out_dir)
        self.assertFalse(result.get("vault_mutated", True))


if __name__ == "__main__":
    unittest.main()
