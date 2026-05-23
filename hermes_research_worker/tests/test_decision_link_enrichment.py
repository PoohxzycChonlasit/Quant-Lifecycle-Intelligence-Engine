"""
tests/test_decision_link_enrichment.py — Phase 58D: Decision Link Enrichment tests.

Offline-only. No runtime. No trading. No truth promotion.
Tests use tempfile.TemporaryDirectory() for full isolation.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


# ---------------------------------------------------------------------------
# Test environment builder
# ---------------------------------------------------------------------------

def _build_test_env(tmp: Path) -> tuple[Path, Path]:
    """Create isolated test environment with decision notes and target vault notes.

    Returns (output_dir, vault_dir).
    """
    output_dir = tmp / "outputs" / "decision_memory"
    vault_dir = tmp / "vault"
    decision_dir = vault_dir / "57_DECISION_MEMORY" / "CAPTURED_PROPOSALS"
    output_dir.mkdir(parents=True, exist_ok=True)
    decision_dir.mkdir(parents=True, exist_ok=True)

    # --- Target notes ---

    frontier_dir = vault_dir / "53_EMERGENT_FRONTIERS"
    frontier_dir.mkdir(parents=True, exist_ok=True)
    (frontier_dir / "EMERGENT-FRONTIER-INVENTORY_TIMING_PRESSURE.md").write_text(
        "# Emergent Frontier: Inventory Timing Pressure\n\n"
        "## Linked Frontiers\n"
        "* [[FRONTIER_INVENTORY_TIMING]]\n"
        "* [[FRONTIER_LIFECYCLE_PRESSURE]]\n",
        encoding="utf-8",
    )

    qr_dir = vault_dir / "56_QUANT_REASONING_LAYER"
    qr_dir.mkdir(parents=True, exist_ok=True)
    (qr_dir / "QR-INVENTORY-SKEW-ANALYSIS.md").write_text(
        "# Quant Reasoning: Inventory Skew Analysis\n",
        encoding="utf-8",
    )

    synthesis_dir = vault_dir / "52_NOVEL_SYNTHESIS"
    synthesis_dir.mkdir(parents=True, exist_ok=True)
    (synthesis_dir / "NOVEL-SYNTH-LIFECYCLE_FRACTURE.md").write_text(
        "# Novel Synthesis: Lifecycle Fracture\n",
        encoding="utf-8",
    )

    proposal_dir = vault_dir / "18_COGNITION_PROPOSALS" / "generated"
    proposal_dir.mkdir(parents=True, exist_ok=True)
    (proposal_dir / "GEN-INVENTORY_LIFECYCLE_AUDIT.md").write_text(
        "# Proposal: Inventory Lifecycle Audit\n",
        encoding="utf-8",
    )

    # --- Decision notes ---

    # Note with matching research keywords and an existing wikilink (not orphan)
    note_match = decision_dir / "DM-TEST-AABB_Inventory_Analysis.md"
    note_match.write_text(
        "# Inventory Analysis\n\n"
        "decision_id: DM-TEST-AABB\n"
        "state: DRAFT\n"
        "phase: 58D-test\n"
        "\n"
        "## Source Links\n"
        "- [[QR-INVENTORY-SKEW-ANALYSIS]]\n"
        "\n"
        "## Reason\n"
        "Researching inventory skew lifecycle pressure timing.\n"
        "\n"
        "## Safety\n"
        "- Runtime behavior changed: No\n",
        encoding="utf-8",
    )

    # Note that is a pure orphan but has matching keywords — should get enriched
    note_orphan_match = decision_dir / "DM-TEST-BBCC_Lifecycle_Orphan.md"
    note_orphan_match.write_text(
        "# Lifecycle Orphan\n\n"
        "decision_id: DM-TEST-BBCC\n"
        "state: DRAFT\n"
        "phase: 58D-test\n"
        "\n"
        "## Reason\n"
        "Investigating lifecycle fracture inventory timing.\n"
        "\n"
        "## Safety\n"
        "- Runtime behavior changed: No\n",
        encoding="utf-8",
    )

    # Pure orphan with no matching keywords — stays orphan
    note_orphan_nomatch = decision_dir / "DM-TEST-CCDD_Generic_Orphan.md"
    note_orphan_nomatch.write_text(
        "# Generic Orphan\n\n"
        "decision_id: DM-TEST-CCDD\n"
        "state: DRAFT\n"
        "phase: 58D-test\n"
        "\n"
        "## Reason\n"
        "Something vague here.\n"
        "\n"
        "## Safety\n"
        "- Runtime behavior changed: No\n",
        encoding="utf-8",
    )

    capture_map = {
        "DM-TEST-AABB": {
            "decision_id": "DM-TEST-AABB",
            "title": "Inventory Analysis",
            "state": "DRAFT",
            "phase": "58D-test",
            "note_path": str(note_match),
            "created_at": "2026-05-23T00:00:00Z",
            "updated_at": "2026-05-23T00:00:00Z",
            "operator_review_status": "PENDING",
        },
        "DM-TEST-BBCC": {
            "decision_id": "DM-TEST-BBCC",
            "title": "Lifecycle Orphan",
            "state": "DRAFT",
            "phase": "58D-test",
            "note_path": str(note_orphan_match),
            "created_at": "2026-05-23T00:00:00Z",
            "updated_at": "2026-05-23T00:00:00Z",
            "operator_review_status": "PENDING",
        },
        "DM-TEST-CCDD": {
            "decision_id": "DM-TEST-CCDD",
            "title": "Generic Orphan",
            "state": "DRAFT",
            "phase": "58D-test",
            "note_path": str(note_orphan_nomatch),
            "created_at": "2026-05-23T00:00:00Z",
            "updated_at": "2026-05-23T00:00:00Z",
            "operator_review_status": "PENDING",
        },
    }
    (output_dir / "decision_capture_map.json").write_text(
        json.dumps(capture_map, indent=2), encoding="utf-8"
    )
    return output_dir, vault_dir


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestKeywords(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from decision_link_enrichment import _keywords
        self._keywords = _keywords

    def test_basic_extraction(self):
        kws = self._keywords("Inventory Skew Analysis")
        self.assertIn("inventory", kws)
        self.assertIn("skew", kws)
        self.assertIn("analysis", kws)

    def test_hex_suffix_filtered(self):
        kws = self._keywords("EMERGENT-FRONTIER-b2151443b13d")
        self.assertNotIn("b2151443b13d", kws)

    def test_stop_words_filtered(self):
        kws = self._keywords("test proposal decision memory")
        self.assertNotIn("test", kws)
        self.assertNotIn("proposal", kws)
        self.assertNotIn("decision", kws)
        self.assertNotIn("memory", kws)

    def test_short_tokens_filtered(self):
        kws = self._keywords("QR and gen ev")
        self.assertNotIn("qr", kws)
        self.assertNotIn("and", kws)
        self.assertNotIn("gen", kws)
        self.assertNotIn("ev", kws)

    def test_wikilink_extraction(self):
        kws = self._keywords("[[QR-INVENTORY-SKEW-PRESSURE]]")
        self.assertIn("inventory", kws)
        self.assertIn("skew", kws)
        self.assertIn("pressure", kws)

    def test_empty_string(self):
        kws = self._keywords("")
        self.assertEqual(kws, set())

    def test_underscores_and_dashes_split(self):
        kws = self._keywords("LIFECYCLE_FRACTURE-TIMING")
        self.assertIn("lifecycle", kws)
        self.assertIn("fracture", kws)
        self.assertIn("timing", kws)


class TestSectionText(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(Path(__file__).parent.parent))

    def test_extracts_reason_section(self):
        from decision_link_enrichment import _section_text
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp) / "note.md"
            note.write_text(
                "# Title\n\n## Reason\nInventory skew analysis.\n\n## Safety\nNo.\n",
                encoding="utf-8",
            )
            text = _section_text(str(note), "## Reason")
            self.assertIn("inventory", text.lower())
            self.assertNotIn("Safety", text)

    def test_extracts_source_links_section(self):
        from decision_link_enrichment import _section_text
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp) / "note.md"
            note.write_text(
                "# Title\n\n## Source Links\n- [[QR-INVENTORY-SKEW]]\n\n## Reason\nSome reason.\n",
                encoding="utf-8",
            )
            text = _section_text(str(note), "## Source Links")
            self.assertIn("QR-INVENTORY-SKEW", text)
            self.assertNotIn("Some reason", text)

    def test_returns_empty_when_section_missing(self):
        from decision_link_enrichment import _section_text
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp) / "note.md"
            note.write_text("# Title\n\n## Reason\nSome text.\n", encoding="utf-8")
            text = _section_text(str(note), "## Source Links")
            self.assertEqual(text.strip(), "")

    def test_does_not_include_linked_cognition(self):
        from decision_link_enrichment import _section_text
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp) / "note.md"
            note.write_text(
                "# Title\n\n## Reason\nInventory analysis.\n\n"
                "## Linked Cognition\n- Frontiers:\n  - [[FRONTIER_X]]\n",
                encoding="utf-8",
            )
            text = _section_text(str(note), "## Reason")
            self.assertNotIn("FRONTIER_X", text)


class TestBuildTargetIndex(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(Path(__file__).parent.parent))

    def test_returns_four_categories(self):
        from decision_link_enrichment import build_target_index
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            index = build_target_index(vault_dir)
            self.assertIn("frontier", index)
            self.assertIn("reasoning", index)
            self.assertIn("synthesis", index)
            self.assertIn("proposal", index)

    def test_frontier_targets_loaded(self):
        from decision_link_enrichment import build_target_index
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            index = build_target_index(vault_dir)
            self.assertEqual(len(index["frontier"]), 1)
            self.assertIn("inventory", index["frontier"][0]["keywords"])

    def test_frontier_entities_extracted(self):
        from decision_link_enrichment import build_target_index
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            index = build_target_index(vault_dir)
            entities = index["frontier"][0]["frontier_entities"]
            self.assertIn("FRONTIER_INVENTORY_TIMING", entities)
            self.assertIn("FRONTIER_LIFECYCLE_PRESSURE", entities)

    def test_reasoning_targets_loaded(self):
        from decision_link_enrichment import build_target_index
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            index = build_target_index(vault_dir)
            self.assertEqual(len(index["reasoning"]), 1)
            self.assertIn("inventory", index["reasoning"][0]["keywords"])

    def test_synthesis_targets_loaded(self):
        from decision_link_enrichment import build_target_index
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            index = build_target_index(vault_dir)
            self.assertEqual(len(index["synthesis"]), 1)
            self.assertIn("lifecycle", index["synthesis"][0]["keywords"])

    def test_proposal_targets_loaded(self):
        from decision_link_enrichment import build_target_index
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            index = build_target_index(vault_dir)
            self.assertEqual(len(index["proposal"]), 1)
            self.assertIn("inventory", index["proposal"][0]["keywords"])

    def test_empty_vault_returns_empty_lists(self):
        from decision_link_enrichment import build_target_index
        with tempfile.TemporaryDirectory() as tmp:
            index = build_target_index(Path(tmp) / "nonexistent")
            for key in ("frontier", "reasoning", "synthesis", "proposal"):
                self.assertEqual(index[key], [])


class TestMatchToTargets(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(Path(__file__).parent.parent))

    def _make_index(self, vault_dir: Path):
        from decision_link_enrichment import build_target_index
        return build_target_index(vault_dir)

    def test_match_reasoning(self):
        from decision_link_enrichment import _match_to_targets, _keywords
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            index = self._make_index(vault_dir)
            kws = _keywords("inventory skew analysis lifecycle")
            matches = _match_to_targets(kws, index)
            self.assertIn("[[QR-INVENTORY-SKEW-ANALYSIS]]", matches["reasoning"])

    def test_match_synthesis(self):
        from decision_link_enrichment import _match_to_targets, _keywords
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            index = self._make_index(vault_dir)
            kws = _keywords("lifecycle fracture research")
            matches = _match_to_targets(kws, index)
            self.assertIn("[[NOVEL-SYNTH-LIFECYCLE_FRACTURE]]", matches["synthesis"])

    def test_match_proposal(self):
        from decision_link_enrichment import _match_to_targets, _keywords
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            index = self._make_index(vault_dir)
            kws = _keywords("inventory lifecycle analysis audit")
            matches = _match_to_targets(kws, index)
            self.assertIn("[[GEN-INVENTORY_LIFECYCLE_AUDIT]]", matches["proposal"])

    def test_frontier_match_adds_entities_as_frontier_links(self):
        from decision_link_enrichment import _match_to_targets, _keywords
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            index = self._make_index(vault_dir)
            kws = _keywords("inventory timing pressure lifecycle")
            matches = _match_to_targets(kws, index)
            # FRONTIER_* entities go to frontier bucket
            self.assertIn("[[FRONTIER_INVENTORY_TIMING]]", matches["frontier"])
            self.assertIn("[[FRONTIER_LIFECYCLE_PRESSURE]]", matches["frontier"])
            # The EMERGENT- note itself goes to synthesis bucket
            self.assertIn("[[EMERGENT-FRONTIER-INVENTORY_TIMING_PRESSURE]]", matches["synthesis"])

    def test_no_match_returns_empty_lists(self):
        from decision_link_enrichment import _match_to_targets, _keywords
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            index = self._make_index(vault_dir)
            kws = _keywords("completely unrelated content here")
            matches = _match_to_targets(kws, index)
            for key in ("frontier", "reasoning", "synthesis", "proposal"):
                self.assertEqual(matches[key], [])

    def test_empty_keywords_returns_empty(self):
        from decision_link_enrichment import _match_to_targets
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            index = self._make_index(vault_dir)
            matches = _match_to_targets(set(), index)
            for key in ("frontier", "reasoning", "synthesis", "proposal"):
                self.assertEqual(matches[key], [])


class TestParseLinkedCognition(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(Path(__file__).parent.parent))

    def test_parse_empty_note(self):
        from decision_link_enrichment import _parse_linked_cognition
        result = _parse_linked_cognition("# Note\n\nNo section here.\n")
        for k in ("frontier", "reasoning", "synthesis", "proposal"):
            self.assertEqual(result[k], [])

    def test_parse_full_section(self):
        from decision_link_enrichment import _parse_linked_cognition
        text = (
            "# Note\n\n"
            "## Linked Cognition\n"
            "- Frontiers:\n"
            "  - [[FRONTIER_INVENTORY_TIMING]]\n"
            "- Quant Reasoning:\n"
            "  - [[QR-INVENTORY-SKEW-ANALYSIS]]\n"
            "- Novel Synthesis:\n"
            "  - [[NOVEL-SYNTH-LIFECYCLE_FRACTURE]]\n"
            "- Proposals:\n"
            "  - [[GEN-INVENTORY_LIFECYCLE_AUDIT]]\n"
        )
        result = _parse_linked_cognition(text)
        self.assertIn("[[FRONTIER_INVENTORY_TIMING]]", result["frontier"])
        self.assertIn("[[QR-INVENTORY-SKEW-ANALYSIS]]", result["reasoning"])
        self.assertIn("[[NOVEL-SYNTH-LIFECYCLE_FRACTURE]]", result["synthesis"])
        self.assertIn("[[GEN-INVENTORY_LIFECYCLE_AUDIT]]", result["proposal"])

    def test_parse_stops_at_next_heading(self):
        from decision_link_enrichment import _parse_linked_cognition
        text = (
            "## Linked Cognition\n"
            "- Frontiers:\n"
            "  - [[FRONTIER_X]]\n"
            "## Safety\n"
            "- Runtime: No\n"
        )
        result = _parse_linked_cognition(text)
        self.assertIn("[[FRONTIER_X]]", result["frontier"])
        self.assertEqual(result["reasoning"], [])

    def test_parse_ignores_non_wikilinks(self):
        from decision_link_enrichment import _parse_linked_cognition
        text = (
            "## Linked Cognition\n"
            "- Frontiers:\n"
            "  - plain text not a link\n"
            "  - [[FRONTIER_REAL]]\n"
        )
        result = _parse_linked_cognition(text)
        self.assertEqual(result["frontier"], ["[[FRONTIER_REAL]]"])


class TestBuildLinkedCognitionSection(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(Path(__file__).parent.parent))

    def test_builds_section_with_links(self):
        from decision_link_enrichment import _build_linked_cognition_section
        merged = {
            "frontier": ["[[FRONTIER_X]]"],
            "reasoning": ["[[QR-TEST]]"],
            "synthesis": [],
            "proposal": ["[[GEN-TEST]]"],
        }
        text = _build_linked_cognition_section(merged)
        self.assertIn("## Linked Cognition", text)
        self.assertIn("- Frontiers:", text)
        self.assertIn("  - [[FRONTIER_X]]", text)
        self.assertIn("- Quant Reasoning:", text)
        self.assertIn("  - [[QR-TEST]]", text)
        self.assertNotIn("- Novel Synthesis:", text)
        self.assertIn("- Proposals:", text)

    def test_empty_categories_omitted(self):
        from decision_link_enrichment import _build_linked_cognition_section
        merged = {"frontier": [], "reasoning": [], "synthesis": [], "proposal": []}
        text = _build_linked_cognition_section(merged)
        self.assertIn("## Linked Cognition", text)
        self.assertNotIn("- Frontiers:", text)
        self.assertNotIn("- Quant Reasoning:", text)

    def test_links_sorted(self):
        from decision_link_enrichment import _build_linked_cognition_section
        merged = {
            "frontier": ["[[FRONTIER_Z]]", "[[FRONTIER_A]]"],
            "reasoning": [],
            "synthesis": [],
            "proposal": [],
        }
        text = _build_linked_cognition_section(merged)
        idx_a = text.index("FRONTIER_A")
        idx_z = text.index("FRONTIER_Z")
        self.assertLess(idx_a, idx_z)


class TestUpdateNoteWithLinks(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(Path(__file__).parent.parent))

    def _make_note(self, tmp: Path, content: str) -> Path:
        p = tmp / "test_note.md"
        p.write_text(content, encoding="utf-8")
        return p

    def test_adds_section_when_not_present(self):
        from decision_link_enrichment import _update_note_with_links
        with tempfile.TemporaryDirectory() as tmp:
            note = self._make_note(
                Path(tmp),
                "# Test Note\n\n## Reason\nInventory analysis.\n",
            )
            matches = {
                "frontier": ["[[FRONTIER_X]]"],
                "reasoning": ["[[QR-TEST]]"],
                "synthesis": [],
                "proposal": [],
            }
            result = _update_note_with_links(note, matches)
            self.assertEqual(result["links_added"], 2)
            self.assertTrue(result["was_updated"])
            body = note.read_text(encoding="utf-8")
            self.assertIn("## Linked Cognition", body)
            self.assertIn("[[FRONTIER_X]]", body)
            self.assertIn("[[QR-TEST]]", body)

    def test_idempotent_second_run_no_change(self):
        from decision_link_enrichment import _update_note_with_links
        with tempfile.TemporaryDirectory() as tmp:
            note = self._make_note(Path(tmp), "# Test\n\n## Reason\nStuff.\n")
            matches = {
                "frontier": ["[[FRONTIER_X]]"],
                "reasoning": [],
                "synthesis": [],
                "proposal": [],
            }
            r1 = _update_note_with_links(note, matches)
            self.assertTrue(r1["was_updated"])
            r2 = _update_note_with_links(note, matches)
            self.assertEqual(r2["links_added"], 0)
            self.assertFalse(r2["was_updated"])

    def test_merges_new_links_with_existing(self):
        from decision_link_enrichment import _update_note_with_links
        with tempfile.TemporaryDirectory() as tmp:
            note = self._make_note(
                Path(tmp),
                "# Test\n\n"
                "## Linked Cognition\n"
                "- Frontiers:\n"
                "  - [[FRONTIER_OLD]]\n",
            )
            matches = {
                "frontier": ["[[FRONTIER_NEW]]"],
                "reasoning": [],
                "synthesis": [],
                "proposal": [],
            }
            result = _update_note_with_links(note, matches)
            self.assertTrue(result["was_updated"])
            body = note.read_text(encoding="utf-8")
            self.assertIn("[[FRONTIER_OLD]]", body)
            self.assertIn("[[FRONTIER_NEW]]", body)

    def test_preserves_note_content_before_section(self):
        from decision_link_enrichment import _update_note_with_links
        with tempfile.TemporaryDirectory() as tmp:
            original = (
                "# Important Note\n\n"
                "decision_id: DM-TEST-0001\nstate: DRAFT\n\n"
                "## Reason\nInventory skew.\n\n"
                "## Safety\n- Runtime: No\n"
            )
            note = self._make_note(Path(tmp), original)
            matches = {
                "frontier": [],
                "reasoning": ["[[QR-TEST]]"],
                "synthesis": [],
                "proposal": [],
            }
            _update_note_with_links(note, matches)
            body = note.read_text(encoding="utf-8")
            self.assertIn("decision_id: DM-TEST-0001", body)
            self.assertIn("## Reason", body)
            self.assertIn("Inventory skew.", body)
            self.assertIn("## Safety", body)
            self.assertIn("- Runtime: No", body)
            self.assertIn("[[QR-TEST]]", body)

    def test_missing_note_returns_error(self):
        from decision_link_enrichment import _update_note_with_links
        with tempfile.TemporaryDirectory() as tmp:
            result = _update_note_with_links(
                Path(tmp) / "nonexistent.md",
                {"frontier": ["[[X]]"], "reasoning": [], "synthesis": [], "proposal": []},
            )
            self.assertEqual(result["links_added"], 0)
            self.assertFalse(result["was_updated"])


class TestRunLinkEnrichment(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(Path(__file__).parent.parent))

    def test_returns_result_dict(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            result = run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            self.assertIn("total_decisions", result)
            self.assertIn("enriched_count", result)
            self.assertIn("links_added_total", result)
            self.assertIn("orphans_before", result)
            self.assertIn("orphans_after", result)
            self.assertIn("orphans_reduced", result)
            self.assertIn("safety", result)

    def test_enriches_matching_decision(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            result = run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            self.assertGreater(result["enriched_count"], 0)
            self.assertGreater(result["links_added_total"], 0)

    def test_reasoning_links_added(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            result = run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            self.assertGreater(result["reasoning_links_added"], 0)

    def test_synthesis_links_added(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            result = run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            self.assertGreater(result["synthesis_links_added"], 0)

    def test_orphan_reduction(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            result = run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            # DM-TEST-BBCC was an orphan with matching keywords → should be reduced
            self.assertGreater(result["orphans_before"], result["orphans_after"])
            self.assertGreater(result["orphans_reduced"], 0)

    def test_no_orphan_reduction_for_nomatch(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            result = run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            # DM-TEST-CCDD has no matching keywords → stays orphan
            self.assertGreaterEqual(result["orphans_after"], 1)

    def test_writes_enrichment_report_json(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            report_path = output_dir / "decision_link_enrichment_report.json"
            self.assertTrue(report_path.exists())
            data = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertIn("total_decisions", data)

    def test_writes_orphan_reduction_report_json(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            orphan_path = output_dir / "decision_orphan_reduction_report.json"
            self.assertTrue(orphan_path.exists())
            data = json.loads(orphan_path.read_text(encoding="utf-8"))
            self.assertIn("orphans_before", data)
            self.assertIn("orphans_after", data)

    def test_does_not_change_decision_state(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            # Read state before
            cap_map_before = json.loads(
                (output_dir / "decision_capture_map.json").read_text(encoding="utf-8")
            )
            run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            # Enrichment module doesn't write back to capture map
            cap_map_after = json.loads(
                (output_dir / "decision_capture_map.json").read_text(encoding="utf-8")
            )
            for did, entry in cap_map_before.items():
                self.assertEqual(
                    entry["state"],
                    cap_map_after[did]["state"],
                )

    def test_note_body_preserved_after_enrichment(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            # Read the enriched note
            cap_map = json.loads(
                (output_dir / "decision_capture_map.json").read_text(encoding="utf-8")
            )
            note_path = Path(cap_map["DM-TEST-AABB"]["note_path"])
            body = note_path.read_text(encoding="utf-8")
            self.assertIn("decision_id: DM-TEST-AABB", body)
            self.assertIn("## Reason", body)
            self.assertIn("## Safety", body)
            self.assertIn("Runtime behavior changed: No", body)

    def test_safety_flags_false(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            result = run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            safety = result["safety"]
            self.assertFalse(safety["truth_promoted"])
            self.assertFalse(safety["decision_states_changed"])
            self.assertFalse(safety["trading_runtime_modified"])
            self.assertFalse(safety["runtime_behavior_changed"])

    def test_empty_capture_map_returns_gracefully(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "outputs" / "decision_memory"
            output_dir.mkdir(parents=True, exist_ok=True)
            (output_dir / "decision_capture_map.json").write_text("{}", encoding="utf-8")
            result = run_link_enrichment(output_dir=output_dir, vault_dir=Path(tmp) / "vault")
            self.assertEqual(result["total_decisions"], 0)
            self.assertEqual(result["links_added_total"], 0)

    def test_dry_run_does_not_modify_notes(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            cap_map = json.loads(
                (output_dir / "decision_capture_map.json").read_text(encoding="utf-8")
            )
            before_content = {
                did: Path(entry["note_path"]).read_text(encoding="utf-8")
                for did, entry in cap_map.items()
            }
            run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir, dry_run=True)
            for did, entry in cap_map.items():
                after = Path(entry["note_path"]).read_text(encoding="utf-8")
                self.assertEqual(before_content[did], after)


class TestIdempotency(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(Path(__file__).parent.parent))

    def test_second_run_adds_zero_links(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            r1 = run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            r2 = run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            self.assertEqual(r2["links_added_total"], 0)
            self.assertEqual(r2["enriched_count"], 0)

    def test_note_content_identical_after_second_run(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            cap_map = json.loads(
                (output_dir / "decision_capture_map.json").read_text(encoding="utf-8")
            )
            after_run1 = {
                did: Path(entry["note_path"]).read_text(encoding="utf-8")
                for did, entry in cap_map.items()
            }
            run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            for did, entry in cap_map.items():
                after_run2 = Path(entry["note_path"]).read_text(encoding="utf-8")
                self.assertEqual(after_run1[did], after_run2)


class TestLinkEnrichmentStatus(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(Path(__file__).parent.parent))

    def test_status_not_run_before_enrichment(self):
        from decision_link_enrichment import link_enrichment_status
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "outputs" / "decision_memory"
            output_dir.mkdir(parents=True, exist_ok=True)
            status = link_enrichment_status(output_dir=output_dir)
            self.assertEqual(status["status"], "NOT_RUN")
            self.assertFalse(status["enrichment_report_exists"])

    def test_status_ready_after_enrichment(self):
        from decision_link_enrichment import link_enrichment_status, run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            status = link_enrichment_status(output_dir=output_dir)
            self.assertEqual(status["status"], "READY")
            self.assertTrue(status["enrichment_report_exists"])
            self.assertTrue(status["orphan_report_exists"])

    def test_status_safety_flags(self):
        from decision_link_enrichment import link_enrichment_status
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "out"
            output_dir.mkdir(parents=True)
            status = link_enrichment_status(output_dir=output_dir)
            self.assertEqual(status["runtime_modified"], "No")
            self.assertEqual(status["trading_modified"], "No")
            self.assertEqual(status["replay_modified"], "No")


class TestLinkedCognitionNodeClassification(unittest.TestCase):
    """Verify added wikilinks match graph module's _classify_link schema."""

    def setUp(self):
        sys.path.insert(0, str(Path(__file__).parent.parent))

    def test_frontier_entities_classified_as_frontier(self):
        from decision_memory_graph import _classify_link
        self.assertEqual(_classify_link("FRONTIER_INVENTORY_TIMING"), "frontier")
        self.assertEqual(_classify_link("FRONTIER_LIFECYCLE_PRESSURE"), "frontier")

    def test_qr_notes_classified_as_reasoning(self):
        from decision_memory_graph import _classify_link
        self.assertEqual(_classify_link("QR-INVENTORY-SKEW-ANALYSIS"), "reasoning")

    def test_novel_synth_classified_as_synthesis(self):
        from decision_memory_graph import _classify_link
        self.assertEqual(_classify_link("NOVEL-SYNTH-LIFECYCLE_FRACTURE"), "synthesis")

    def test_emergent_frontier_classified_as_synthesis(self):
        from decision_memory_graph import _classify_link
        self.assertEqual(
            _classify_link("EMERGENT-FRONTIER-INVENTORY_TIMING_PRESSURE"),
            "synthesis",
        )

    def test_gen_proposal_classified_as_proposal(self):
        from decision_memory_graph import _classify_link
        self.assertEqual(_classify_link("GEN-INVENTORY_LIFECYCLE_AUDIT"), "proposal")


class TestTelegramFormatter(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(Path(__file__).parent.parent))

    def test_format_link_enrichment_card_zero_links(self):
        from hermes_telegram_formatter import format_link_enrichment_card
        result = {
            "total_decisions": 56,
            "enriched_count": 0,
            "links_added_total": 0,
            "frontier_links_added": 0,
            "reasoning_links_added": 0,
            "synthesis_links_added": 0,
            "proposal_links_added": 0,
            "orphans_before": 18,
            "orphans_after": 18,
            "orphans_reduced": 0,
            "explanation": "0 links added. Test artifacts have no matching keywords.",
        }
        card = format_link_enrichment_card(result)
        self.assertIn("Decision Link Enrichment", card)
        self.assertIn("56", card)
        self.assertIn("18 -> 18", card)

    def test_format_link_enrichment_card_with_links(self):
        from hermes_telegram_formatter import format_link_enrichment_card
        result = {
            "total_decisions": 10,
            "enriched_count": 3,
            "links_added_total": 7,
            "frontier_links_added": 2,
            "reasoning_links_added": 3,
            "synthesis_links_added": 1,
            "proposal_links_added": 1,
            "orphans_before": 5,
            "orphans_after": 2,
            "orphans_reduced": 3,
            "explanation": "Enrichment complete. 7 total links added.",
        }
        card = format_link_enrichment_card(result)
        self.assertIn("7", card)
        self.assertIn("Frontiers: 2", card)
        self.assertIn("Reasoning: 3", card)
        self.assertIn("5 -> 2", card)

    def test_format_returns_string(self):
        from hermes_telegram_formatter import format_link_enrichment_card
        card = format_link_enrichment_card({})
        self.assertIsInstance(card, str)
        self.assertGreater(len(card), 10)


class TestTargetIndexSummary(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(Path(__file__).parent.parent))

    def test_target_summary_in_report(self):
        from decision_link_enrichment import run_link_enrichment
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))
            result = run_link_enrichment(output_dir=output_dir, vault_dir=vault_dir)
            summary = result["target_index_summary"]
            self.assertEqual(summary["frontier_targets"], 1)
            self.assertEqual(summary["reasoning_targets"], 1)
            self.assertEqual(summary["synthesis_targets"], 1)
            self.assertEqual(summary["proposal_targets"], 1)


class TestCLISubprocess(unittest.TestCase):
    """Subprocess tests for CLI integration."""

    _WORKER = str(
        Path(__file__).parent.parent / "hermes_worker.py"
    )

    def _run(self, *args):
        return subprocess.run(
            [sys.executable, self._WORKER, *args],
            capture_output=True, text=True, timeout=60,
        )

    def test_decision_link_enrich_status_exits_zero(self):
        proc = self._run("--decision-link-enrich-status")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("DECISION-LINK-ENRICH-STATUS", proc.stdout)

    def test_decision_link_enrich_exits_zero(self):
        proc = self._run("--decision-link-enrich")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("DECISION-LINK-ENRICH", proc.stdout)

    def test_decision_link_enrich_status_shows_ready_after_run(self):
        # Run enrichment first
        self._run("--decision-link-enrich")
        # Then check status
        proc = self._run("--decision-link-enrich-status")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("READY", proc.stdout)

    def test_decision_link_enrich_report_includes_explanation(self):
        proc = self._run("--decision-link-enrich")
        self.assertEqual(proc.returncode, 0)
        # explanation line should be printed
        self.assertIn("explanation", proc.stdout)


class TestCmdDecisionLinkEnrichStatus(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(Path(__file__).parent.parent))

    def test_cmd_returns_dict(self):
        from decision_link_enrichment import link_enrichment_status
        status = link_enrichment_status()
        self.assertIsInstance(status, dict)
        self.assertIn("status", status)
        self.assertIn("capture_map_records", status)

    def test_cmd_safety_no_modification(self):
        from decision_link_enrichment import link_enrichment_status
        status = link_enrichment_status()
        self.assertEqual(status["runtime_modified"], "No")
        self.assertEqual(status["trading_modified"], "No")
        self.assertEqual(status["replay_modified"], "No")


class TestEndToEndPipeline(unittest.TestCase):
    """End-to-end: enrich → build graph → verify graph counts increase."""

    def setUp(self):
        sys.path.insert(0, str(Path(__file__).parent.parent))

    def test_graph_counts_increase_after_enrichment(self):
        from decision_link_enrichment import run_link_enrichment
        from decision_memory_graph import build_decision_graph
        with tempfile.TemporaryDirectory() as tmp:
            output_dir, vault_dir = _build_test_env(Path(tmp))

            # Build graph before enrichment
            graph_before = build_decision_graph(
                output_dir=output_dir, vault_dir=vault_dir / "57_DECISION_MEMORY"
            )
            reasoning_before = graph_before["linked_reasoning_count"]
            synthesis_before = graph_before["linked_synthesis_count"]

            # Run enrichment
            enrich_result = run_link_enrichment(
                output_dir=output_dir, vault_dir=vault_dir
            )
            self.assertGreater(enrich_result["links_added_total"], 0)

            # Build graph after enrichment
            graph_after = build_decision_graph(
                output_dir=output_dir, vault_dir=vault_dir / "57_DECISION_MEMORY"
            )
            reasoning_after = graph_after["linked_reasoning_count"]
            synthesis_after = graph_after["linked_synthesis_count"]

            # Graph should show more links
            self.assertGreaterEqual(reasoning_after, reasoning_before)
            self.assertGreaterEqual(synthesis_after, synthesis_before)
            self.assertGreater(
                reasoning_after + synthesis_after,
                reasoning_before + synthesis_before,
            )


if __name__ == "__main__":
    unittest.main()
