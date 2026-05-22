"""Tests for Phase 53A: Semantic Note Refactor + Graph Intelligence."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path


# ---------------------------------------------------------------------------
# Sample notes for testing
# ---------------------------------------------------------------------------

SAMPLE_BRIDGE_NOTE = """# Discovery Bridge - DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS

source_discovery_candidate: C:\\quant\\test\\DISCOVERY-MOCK-P0-MARKET_REPLAY.md
discovery_provider: MOCK
external_truth_status: unverified
trust_status: CANDIDATE_SOURCE
matched_entities: ENTITY_EV_BLINDNESS, ENTITY_LIFECYCLE_FRACTURE, ENTITY_OBSERVABILITY_GAP, ENTITY_REPLAY_STARVATION
matched_frontiers: DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS, FRONTIER_CONTINUITY_GAPS, FRONTIER_EV_BLINDNESS, FRONTIER_LIFECYCLE_TIMING
matched_contradictions: BRIDGE-DISCOVERY-CONTINUITY_DRIFT_TO_CONTRADICTION_PRESSURE-abc123
synthesis_candidate: Discovery Bridge - FRONTIER_CONTINUITY_GAPS
confidence: weak_signal
operator_review: required

## Why It Might Matter
Discovery weak signal may connect an external source candidate to an internal cognition frontier.

## Matched Records
- Discovery Bridge - FRONTIER_CONTINUITY_GAPS (frontier)
- Entity Cluster Summary (entity)

## Prohibited Actions
- No autonomous trading
- No autonomous replay execution
"""

SAMPLE_DISCOVERY_NOTE = """# Mock Blogs Discovery: Avellaneda Stoikov

created_at: 2026-05-22T16:35:31.370313+00:00
status: DRAFT
trust_status: CANDIDATE_SOURCE
truth_status: unverified
confidence: weak_signal
operator_review: required
discovery_provider: MOCK
source_type: BLOGS
priority: P0
category: inventory
query: avellaneda stoikov
provider_url: mock://P0/AVELLANEDA_STOIKOV

## Discovery Candidate

Mock/local discovery candidate generated from an approved watchlist query.

## Governance

- Operator review required.
- No auto trust.
"""

SAMPLE_NOVEL_SYNTH_NOTE = """# Novel Synthesis: ARCHITECTURE_BLINDNESS_CLUSTER

synthesis_id: SYNTHESIS-b32acd13541e
status: DRAFT
truth_status: unverified
confidence: weak_signal
operator_review: required
source_count: 6
source_types: bridge_synthesis, contradiction, discovery_candidate, entity, frontier, pressure_note
no_truth_promotion: True
emergent_only: True
generated_at: 2026-05-21T11:31:01.520639+00:00

## Emergent Hypothesis

fracture + summary + replay -> architecture + blindness + cluster frontier

## Shared Themes

- architecture
- blindness
- cluster
- continuity

## Contributing Sources

- [bridge_synthesis] Discovery Bridge - FRONTIER_CONTINUITY_GAPS
- [entity] Entity Cluster Summary
- [contradiction] Replay Starvation To Contradiction
- [discovery_candidate] Mock Blogs Discovery: Observability Gap
- [pressure_note] Queue Priority Observability Frontier
- [frontier] Queue Priority Observability Frontier

## Synthesis Rationale

Independent cognition streams converge on shared themes.

## Prohibited Actions

- No autonomous trading
- No autonomous replay execution
"""

SAMPLE_FRONTIER_NOTE = """# Emergent Frontier: Novel Synthesis: ARCHITECTURE_BLINDNESS_CLUSTER

status: DRAFT
truth_status: unverified
confidence: weak_signal
operator_review: required
source_count: 6
synthesis_id: SYNTHESIS-b32acd13541e
no_truth_promotion: True
emergent_only: True
generated_at: 2026-05-21T11:31:01.520639+00:00

## Emergent Hypothesis

fracture + summary + replay -> architecture + blindness + cluster frontier

## Shared Themes

- architecture
- blindness
- cluster
- continuity

## Contributing Sources

- [bridge_synthesis] Discovery Bridge - FRONTIER_CONTINUITY_GAPS
- [entity] Entity Cluster Summary
- [contradiction] Replay Starvation To Contradiction

## Why It Might Matter

Multiple independent cognition sources converge on shared themes.
"""


class TestNormalizeBridgeTitle(unittest.TestCase):
    def test_strips_single_recursive_level(self):
        from hermes_semantic_note_refactor import normalize_bridge_title

        result = normalize_bridge_title(
            "Discovery Bridge - DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS"
        )
        # FRONTIER_ prefix stripped for clean human readability
        self.assertEqual(result, "Bridge: Continuity Gaps")

    def test_strips_multiple_recursive_levels(self):
        from hermes_semantic_note_refactor import normalize_bridge_title

        result = normalize_bridge_title(
            "Discovery Bridge - DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS"
        )
        self.assertEqual(result, "Bridge: Continuity Gaps")

    def test_already_clean_frontier(self):
        from hermes_semantic_note_refactor import normalize_bridge_title

        result = normalize_bridge_title(
            "Discovery Bridge - FRONTIER_EV_BLINDNESS"
        )
        self.assertEqual(result, "Bridge: Ev Blindness")

    def test_non_bridge_title_unchanged(self):
        from hermes_semantic_note_refactor import normalize_bridge_title

        result = normalize_bridge_title("Queue Priority Observability Frontier")
        self.assertEqual(result, "Queue Priority Observability Frontier")

    def test_observability_fallback(self):
        from hermes_semantic_note_refactor import normalize_bridge_title

        result = normalize_bridge_title(
            "Discovery Bridge - DISCOVERY_BRIDGE_OBSERVABILITY_DISC"
        )
        self.assertIn("Observability", result)


class TestNormalizeFrontierList(unittest.TestCase):
    def test_extracts_real_frontiers_only(self):
        from hermes_semantic_note_refactor import normalize_frontier_list

        raw = (
            "DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS, "
            "DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS, "
            "FRONTIER_CONTINUITY_GAPS, "
            "FRONTIER_EV_BLINDNESS, "
            "FRONTIER_LIFECYCLE_TIMING"
        )
        result = normalize_frontier_list(raw)
        self.assertEqual(result, ["FRONTIER_CONTINUITY_GAPS", "FRONTIER_EV_BLINDNESS", "FRONTIER_LIFECYCLE_TIMING"])
        for f in result:
            self.assertTrue(f.startswith("FRONTIER_"), f"Not a real frontier: {f}")

    def test_empty_returns_empty(self):
        from hermes_semantic_note_refactor import normalize_frontier_list

        self.assertEqual(normalize_frontier_list(""), [])

    def test_deduplicates(self):
        from hermes_semantic_note_refactor import normalize_frontier_list

        raw = "FRONTIER_CONTINUITY_GAPS, FRONTIER_CONTINUITY_GAPS, FRONTIER_EV_BLINDNESS"
        result = normalize_frontier_list(raw)
        self.assertEqual(result.count("FRONTIER_CONTINUITY_GAPS"), 1)


class TestRefactorBridgeNote(unittest.TestCase):
    def test_produces_all_required_sections(self):
        from hermes_semantic_note_refactor import _refactor_bridge_note

        path = Path("BRIDGE-DISCOVERY-TEST-abc123.md")
        new_text, wikilinks = _refactor_bridge_note(path, SAMPLE_BRIDGE_NOTE)

        self.assertIn("## Summary", new_text)
        self.assertIn("## Linked Entities", new_text)
        self.assertIn("## Linked Frontiers", new_text)
        self.assertIn("## Linked Contradictions", new_text)
        self.assertIn("## Why It Matters", new_text)
        self.assertIn("## Evidence", new_text)
        self.assertIn("## Open Questions", new_text)
        self.assertIn("## Governance", new_text)

    def test_wikilinks_added(self):
        from hermes_semantic_note_refactor import _refactor_bridge_note

        path = Path("BRIDGE-DISCOVERY-TEST-abc123.md")
        new_text, wikilinks = _refactor_bridge_note(path, SAMPLE_BRIDGE_NOTE)

        self.assertGreater(wikilinks, 0, "Expected wikilinks to be added")
        self.assertIn("[[ENTITY_", new_text)
        self.assertIn("[[FRONTIER_", new_text)

    def test_clean_title_for_recursive_bridge(self):
        from hermes_semantic_note_refactor import _refactor_bridge_note

        path = Path("BRIDGE-DISCOVERY-DISC-abc123.md")
        new_text, _ = _refactor_bridge_note(path, SAMPLE_BRIDGE_NOTE)

        first_line = new_text.splitlines()[0]
        self.assertTrue(first_line.startswith("# "), "Note must start with # Title")
        # Should not contain recursive DISCOVERY_BRIDGE_ chains in title
        self.assertNotIn("DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_", first_line)

    def test_governance_section_present(self):
        from hermes_semantic_note_refactor import _refactor_bridge_note

        path = Path("BRIDGE-TEST.md")
        new_text, _ = _refactor_bridge_note(path, SAMPLE_BRIDGE_NOTE)

        self.assertIn("truth_status: unverified", new_text)
        self.assertIn("operator_review: required", new_text)
        self.assertIn("no_trading: true", new_text)
        self.assertIn("no_replay_execution: true", new_text)

    def test_source_data_preserved_in_evidence(self):
        from hermes_semantic_note_refactor import _refactor_bridge_note

        path = Path("BRIDGE-TEST.md")
        new_text, _ = _refactor_bridge_note(path, SAMPLE_BRIDGE_NOTE)

        self.assertIn("## Evidence", new_text)
        self.assertIn("MOCK", new_text)


class TestRefactorDiscoveryNote(unittest.TestCase):
    def test_all_sections_present(self):
        from hermes_semantic_note_refactor import _refactor_discovery_note

        path = Path("DISCOVERY-MOCK-P0-AVELLANEDA_STOIKOV-abc.md")
        new_text, wikilinks = _refactor_discovery_note(path, SAMPLE_DISCOVERY_NOTE)

        self.assertIn("## Summary", new_text)
        self.assertIn("## Linked Entities", new_text)
        self.assertIn("## Linked Frontiers", new_text)
        self.assertIn("## Why It Matters", new_text)
        self.assertIn("## Evidence", new_text)
        self.assertIn("## Governance", new_text)

    def test_evidence_contains_provider_details(self):
        from hermes_semantic_note_refactor import _refactor_discovery_note

        path = Path("DISCOVERY-MOCK-P0.md")
        new_text, _ = _refactor_discovery_note(path, SAMPLE_DISCOVERY_NOTE)

        self.assertIn("MOCK", new_text)
        self.assertIn("avellaneda stoikov", new_text)
        self.assertIn("P0", new_text)


class TestRefactorNovelSynthesisNote(unittest.TestCase):
    def test_all_sections_present(self):
        from hermes_semantic_note_refactor import _refactor_novel_synthesis_note

        path = Path("NOVEL-SYNTH-ARCHITECTURE_BLINDNESS_CLUSTER-abc.md")
        new_text, wikilinks = _refactor_novel_synthesis_note(path, SAMPLE_NOVEL_SYNTH_NOTE)

        self.assertIn("## Summary", new_text)
        self.assertIn("## Linked Entities", new_text)
        self.assertIn("## Linked Frontiers", new_text)
        self.assertIn("## Evidence", new_text)
        self.assertIn("## Governance", new_text)

    def test_contributing_sources_in_evidence(self):
        from hermes_semantic_note_refactor import _refactor_novel_synthesis_note

        path = Path("NOVEL-SYNTH.md")
        new_text, _ = _refactor_novel_synthesis_note(path, SAMPLE_NOVEL_SYNTH_NOTE)

        self.assertIn("SYNTHESIS-b32acd13541e", new_text)
        self.assertIn("bridge_synthesis", new_text)


class TestRefactorEmergentFrontierNote(unittest.TestCase):
    def test_all_sections_present(self):
        from hermes_semantic_note_refactor import _refactor_emergent_frontier_note

        path = Path("EMERGENT-FRONTIER-ARCH-abc.md")
        new_text, _ = _refactor_emergent_frontier_note(path, SAMPLE_FRONTIER_NOTE)

        self.assertIn("## Summary", new_text)
        self.assertIn("## Linked Entities", new_text)
        self.assertIn("## Why It Matters", new_text)
        self.assertIn("## Governance", new_text)

    def test_synthesis_id_preserved(self):
        from hermes_semantic_note_refactor import _refactor_emergent_frontier_note

        path = Path("EMERGENT-FRONTIER.md")
        new_text, _ = _refactor_emergent_frontier_note(path, SAMPLE_FRONTIER_NOTE)

        self.assertIn("SYNTHESIS-b32acd13541e", new_text)


class TestRunSemanticNoteRefactor(unittest.TestCase):
    def test_dry_run_does_not_write(self):
        from hermes_semantic_note_refactor import run_semantic_note_refactor

        with tempfile.TemporaryDirectory() as tmp:
            bridge_dir = Path(tmp) / "bridge_syntheses"
            bridge_dir.mkdir()
            test_note = bridge_dir / "BRIDGE-DISCOVERY-TEST-abc123.md"
            test_note.write_text(SAMPLE_BRIDGE_NOTE, encoding="utf-8")
            original_mtime = test_note.stat().st_mtime

            import hermes_semantic_note_refactor as mod
            orig_bridge = mod.BRIDGE_SYNTHESES_DIR
            orig_disc = mod.DISCOVERY_CANDIDATES_DIR
            orig_novel = mod.NOVEL_SYNTHESIS_DIR
            orig_frontier = mod.EMERGENT_FRONTIERS_DIR

            mod.BRIDGE_SYNTHESES_DIR = bridge_dir
            mod.DISCOVERY_CANDIDATES_DIR = Path(tmp) / "discovery_candidates"
            mod.NOVEL_SYNTHESIS_DIR = Path(tmp) / "novel_synthesis"
            mod.EMERGENT_FRONTIERS_DIR = Path(tmp) / "emergent_frontiers"

            try:
                result = run_semantic_note_refactor(dry_run=True)
                new_mtime = test_note.stat().st_mtime
                self.assertEqual(original_mtime, new_mtime, "Dry run should not modify files")
                self.assertEqual(result["dry_run"], True)
            finally:
                mod.BRIDGE_SYNTHESES_DIR = orig_bridge
                mod.DISCOVERY_CANDIDATES_DIR = orig_disc
                mod.NOVEL_SYNTHESIS_DIR = orig_novel
                mod.EMERGENT_FRONTIERS_DIR = orig_frontier

    def test_refactor_result_has_required_fields(self):
        from hermes_semantic_note_refactor import run_semantic_note_refactor

        with tempfile.TemporaryDirectory() as tmp:
            import hermes_semantic_note_refactor as mod
            orig_dirs = (
                mod.BRIDGE_SYNTHESES_DIR, mod.DISCOVERY_CANDIDATES_DIR,
                mod.NOVEL_SYNTHESIS_DIR, mod.EMERGENT_FRONTIERS_DIR,
                mod.OUTPUT_DIR,
            )
            mod.BRIDGE_SYNTHESES_DIR = Path(tmp) / "bridge_syntheses"
            mod.DISCOVERY_CANDIDATES_DIR = Path(tmp) / "discovery_candidates"
            mod.NOVEL_SYNTHESIS_DIR = Path(tmp) / "novel_synthesis"
            mod.EMERGENT_FRONTIERS_DIR = Path(tmp) / "emergent_frontiers"
            mod.OUTPUT_DIR = Path(tmp) / "outputs"

            try:
                result = run_semantic_note_refactor(dry_run=True)
            finally:
                (
                    mod.BRIDGE_SYNTHESES_DIR, mod.DISCOVERY_CANDIDATES_DIR,
                    mod.NOVEL_SYNTHESIS_DIR, mod.EMERGENT_FRONTIERS_DIR,
                    mod.OUTPUT_DIR,
                ) = orig_dirs

        self.assertIn("total_notes_found", result)
        self.assertIn("total_refactored", result)
        self.assertIn("total_wikilinks_added", result)
        self.assertIn("safety", result)
        self.assertFalse(result["safety"]["files_deleted"])
        self.assertFalse(result["safety"]["truth_promoted"])


class TestGraphIntelligence(unittest.TestCase):
    def test_wikilink_extraction(self):
        from hermes_graph_intelligence import _extract_wikilinks

        text = "Some text [[ENTITY_REPLAY_STARVATION]] and [[FRONTIER_CONTINUITY_GAPS]] here."
        links = _extract_wikilinks(text)
        self.assertIn("ENTITY_REPLAY_STARVATION", links)
        self.assertIn("FRONTIER_CONTINUITY_GAPS", links)

    def test_link_classification(self):
        from hermes_graph_intelligence import _classify_link

        self.assertEqual(_classify_link("ENTITY_EV_BLINDNESS"), "entity")
        self.assertEqual(_classify_link("FRONTIER_CONTINUITY_GAPS"), "frontier")
        self.assertEqual(_classify_link("CONTRADICTION_XYZ"), "contradiction")
        self.assertEqual(_classify_link("GEN-SYNTHESIS-123"), "proposal")
        self.assertEqual(_classify_link("some_other_note"), "note")

    def test_orphan_report_structure(self):
        from hermes_graph_intelligence import _NoteRecord, _build_orphan_report
        from pathlib import Path

        notes = [
            _NoteRecord("NOTE_A", Path("NOTE_A.md"), "bridge_synthesis", ["ENTITY_X"]),
            _NoteRecord("NOTE_B", Path("NOTE_B.md"), "discovery_candidate", []),
            _NoteRecord("NOTE_C", Path("NOTE_C.md"), "novel_synthesis", []),
        ]
        report = _build_orphan_report(notes)
        self.assertEqual(report["orphan_count"], 2)
        self.assertEqual(report["linked_count"], 1)
        self.assertAlmostEqual(report["orphan_rate"], 2 / 3, places=3)

    def test_entity_index_structure(self):
        from hermes_graph_intelligence import _NoteRecord, _build_entity_index
        from pathlib import Path

        notes = [
            _NoteRecord("NOTE_A", Path("NOTE_A.md"), "bridge_synthesis", ["ENTITY_EV_BLINDNESS", "FRONTIER_CONTINUITY_GAPS"]),
            _NoteRecord("NOTE_B", Path("NOTE_B.md"), "novel_synthesis", ["ENTITY_EV_BLINDNESS"]),
        ]
        index = _build_entity_index(notes)
        self.assertIn("ENTITY_EV_BLINDNESS", index["entities"])
        self.assertEqual(index["entities"]["ENTITY_EV_BLINDNESS"]["reference_count"], 2)
        self.assertIn("FRONTIER_CONTINUITY_GAPS", index["frontiers"])


class TestTelegramFormatters(unittest.TestCase):
    def test_novel_synthesis_card_reads_humanly(self):
        from hermes_telegram_formatter import format_novel_synthesis_card

        result = {
            "total_sources_merged": 199,
            "frontier_count": 2,
            "proposal_count": 1,
            "top_syntheses": [
                {
                    "shared_themes": ["continuity", "lifecycle", "fracture"],
                    "hypothesis": "replay + fracture -> lifecycle continuity frontier",
                    "source_count": 4,
                    "source_types": ["bridge_synthesis", "entity", "frontier", "contradiction"],
                }
            ],
            "source_types_merged": ["bridge_synthesis", "entity", "frontier", "contradiction"],
        }
        msg = format_novel_synthesis_card(result)

        self.assertIn("199", msg)
        self.assertIn("Novel Synthesis", msg)
        self.assertIn("No trading", msg)
        self.assertNotIn("total_sources_merged=", msg)
        self.assertNotIn("frontier_count=", msg)
        # Should contain human-readable theme names
        self.assertIn("Top themes", msg)

    def test_discovery_bridge_intelligence_card_readable(self):
        from hermes_telegram_formatter import format_discovery_bridge_intelligence_card

        result = {
            "candidates_bridged": 5,
            "proposals_created_count": 1,
            "bridge_syntheses": [
                {
                    "title": "Bridge: Continuity Gaps",
                    "priority": "P0",
                    "discovery_provider": "GITHUB",
                    "matched_frontiers": ["FRONTIER_CONTINUITY_GAPS", "FRONTIER_EV_BLINDNESS"],
                },
                {
                    "title": "Bridge: Lifecycle Timing",
                    "priority": "P0",
                    "discovery_provider": "MOCK",
                    "matched_frontiers": ["FRONTIER_LIFECYCLE_TIMING"],
                },
            ],
        }
        msg = format_discovery_bridge_intelligence_card(result)

        self.assertIn("Discovery Bridge", msg)
        self.assertIn("Bridged 5", msg)
        self.assertIn("No trading", msg)
        self.assertNotIn("candidates_bridged=", msg)

    def test_attention_queue_card_format(self):
        from hermes_telegram_formatter import format_attention_queue_card

        data = {
            "attention_queue": [
                {"title": "Replay starvation investigation", "score": 95},
                {"title": "Lifecycle timing audit", "score": 87},
            ]
        }
        msg = format_attention_queue_card(data)
        self.assertIn("Attention Queue", msg)
        self.assertIn("Replay starvation", msg)
        self.assertIn("No trading", msg)


class TestDeliveryAudit(unittest.TestCase):
    def test_build_delivery_audit_empty(self):
        from hermes_telegram_delivery_audit import build_delivery_audit, DELIVERY_AUDIT_PATH, SUMMARY_MARKER
        import hermes_telegram_delivery_audit as mod

        with tempfile.TemporaryDirectory() as tmp:
            orig_path = mod.DELIVERY_AUDIT_PATH
            orig_marker = mod.SUMMARY_MARKER
            mod.DELIVERY_AUDIT_PATH = Path(tmp) / "telegram_delivery_audit.json"
            mod.SUMMARY_MARKER = Path(tmp) / "sent_summary_markers.json"
            # also patch _read_json to use this path
            import hermes_telegram_formatter as fmt
            orig_fmt_marker = fmt.SUMMARY_MARKER
            fmt.SUMMARY_MARKER = mod.SUMMARY_MARKER

            try:
                result = build_delivery_audit()
            finally:
                mod.DELIVERY_AUDIT_PATH = orig_path
                mod.SUMMARY_MARKER = orig_marker
                fmt.SUMMARY_MARKER = orig_fmt_marker

        self.assertIn("total_events", result)
        self.assertIn("sent_count", result)
        self.assertEqual(result["total_events"], 0)
        self.assertEqual(result["sent_count"], 0)
        self.assertFalse(result["safety"]["secrets_exposed"])

    def test_format_delivery_audit_telegram(self):
        from hermes_telegram_delivery_audit import format_delivery_audit_telegram

        result = {
            "total_events": 10,
            "sent_count": 4,
            "suppressed_total": 5,
            "suppressed_duplicate": 3,
            "suppressed_rate_limit": 2,
            "skipped_total": 1,
            "skipped_no_signal": 1,
            "skipped_disabled": 0,
            "failed_count": 0,
            "delivery_rate": 0.4,
            "per_kind_anti_spam_state": [],
            "recent_events": [],
        }
        msg = format_delivery_audit_telegram(result)
        self.assertIn("Delivery Audit", msg)
        self.assertIn("4", msg)
        self.assertIn("No trading", msg)


if __name__ == "__main__":
    unittest.main()
