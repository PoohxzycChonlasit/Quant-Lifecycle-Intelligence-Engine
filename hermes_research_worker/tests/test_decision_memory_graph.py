"""Tests for Phase 58C: Decision Memory Graph + Synthesis Integration."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


# ---------------------------------------------------------------------------
# Test helpers
# ---------------------------------------------------------------------------

def _run_cli(*args: str, cwd: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "hermes_worker.py", *args],
        capture_output=True,
        text=True,
        cwd=cwd or str(Path(__file__).parent.parent),
    )


def _build_test_env(
    tmp: Path,
    records: list[dict] | None = None,
) -> tuple[Path, Path]:
    """Create a minimal test environment with capture map + vault notes.

    Returns (output_dir, vault_dir).
    """
    import decision_memory_capture as dmc

    out_dir = tmp / "outputs" / "decision_memory"
    vault_dir = tmp / "vault" / "57_DECISION_MEMORY"
    proposals_dir = vault_dir / "CAPTURED_PROPOSALS"

    if records is None:
        records = [
            {
                "title": "Frontier Link Test",
                "source_links": ["[[FRONTIER_LIFECYCLE_TIMING]]", "[[FRONTIER_EV_BLINDNESS]]"],
                "reason": "Test frontier link extraction",
            },
            {
                "title": "Synthesis Link Test",
                "source_links": ["[[52_NOVEL_SYNTHESIS/NOVEL-test]]"],
                "reason": "Test synthesis link extraction",
            },
            {
                "title": "Reasoning Link Test",
                "source_links": ["[[56_QUANT_REASONING_LAYER/QR-test]]"],
                "reason": "Test reasoning link extraction",
            },
            {
                "title": "No Links Test",
                "source_links": ["plain text source without wikilinks"],
                "reason": "Test orphan detection",
            },
        ]

    for rec_data in records:
        rec = dmc.build_decision_record(
            title=rec_data["title"],
            source_links=rec_data["source_links"],
            reason=rec_data["reason"],
        )
        dmc.write_proposal(rec, output_dir=out_dir, vault_proposals_dir=proposals_dir)

    return out_dir, vault_dir


class TestDecisionMemoryGraph(unittest.TestCase):

    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    # ------------------------------------------------------------------
    # Import + API surface
    # ------------------------------------------------------------------

    def test_module_imports_cleanly(self) -> None:
        import decision_memory_graph as dmg  # noqa: F401
        self.assertTrue(True)

    def test_public_api_present(self) -> None:
        import decision_memory_graph as dmg
        for name in ("decision_graph_status", "build_decision_graph", "load_decision_advisory_context"):
            self.assertTrue(callable(getattr(dmg, name)), f"Missing: {name}")

    # ------------------------------------------------------------------
    # Telegram formatter
    # ------------------------------------------------------------------

    def test_format_decision_graph_card_imported(self) -> None:
        from hermes_telegram_formatter import format_decision_graph_card
        self.assertTrue(callable(format_decision_graph_card))

    def test_format_decision_graph_card_structure(self) -> None:
        from hermes_telegram_formatter import format_decision_graph_card
        result = {
            "total_records": 38,
            "linked_frontier_count": 12,
            "linked_reasoning_count": 4,
            "state_counts": {
                "ACCEPTED": 2,
                "REJECTED": 3,
                "INVALIDATED": 4,
                "PROPOSED": 5,
                "UNDER_REVIEW": 3,
            },
            "needs_operator_attention": 8,
            "top_linked_frontier": "FRONTIER_LIFECYCLE_TIMING",
        }
        card = format_decision_graph_card(result)
        self.assertIn("Decision Memory Graph", card)
        self.assertIn("Records: 38", card)
        self.assertIn("Linked frontiers: 12", card)
        self.assertIn("Linked reasoning chains: 4", card)
        self.assertIn("Accepted: 2", card)
        self.assertIn("Rejected: 3", card)
        self.assertIn("Invalidated: 4", card)
        self.assertIn("Needs review: 8", card)
        self.assertIn("[[FRONTIER_LIFECYCLE_TIMING]]", card)
        self.assertIn("Review UNDER_REVIEW decisions", card)
        self.assertIn("Advisory only", card)

    def test_format_decision_graph_card_no_frontier(self) -> None:
        from hermes_telegram_formatter import format_decision_graph_card
        card = format_decision_graph_card({
            "total_records": 0,
            "linked_frontier_count": 0,
            "linked_reasoning_count": 0,
            "state_counts": {},
            "needs_operator_attention": 0,
            "top_linked_frontier": "",
        })
        self.assertIn("None found", card)
        self.assertIn("No decisions currently need review", card)

    def test_format_decision_graph_card_authority_footer(self) -> None:
        from hermes_telegram_formatter import format_decision_graph_card
        card = format_decision_graph_card({
            "total_records": 0, "linked_frontier_count": 0,
            "linked_reasoning_count": 0, "state_counts": {},
            "needs_operator_attention": 0, "top_linked_frontier": "",
        })
        self.assertIn("No trading", card)
        self.assertIn("No replay execution", card)

    # ------------------------------------------------------------------
    # Link extraction helpers
    # ------------------------------------------------------------------

    def test_extract_wikilinks_basic(self) -> None:
        import decision_memory_graph as dmg
        text = "See [[FRONTIER_LIFECYCLE_TIMING]] and [[ENTITY_EV_BLINDNESS]]."
        links = dmg._extract_wikilinks(text)
        self.assertIn("FRONTIER_LIFECYCLE_TIMING", links)
        self.assertIn("ENTITY_EV_BLINDNESS", links)

    def test_extract_wikilinks_alias(self) -> None:
        import decision_memory_graph as dmg
        text = "See [[FRONTIER_LIFECYCLE_TIMING|Lifecycle Frontier]]."
        links = dmg._extract_wikilinks(text)
        self.assertEqual(links, ["FRONTIER_LIFECYCLE_TIMING"])

    def test_extract_wikilinks_empty(self) -> None:
        import decision_memory_graph as dmg
        self.assertEqual(dmg._extract_wikilinks("no links here"), [])

    def test_classify_link_frontier(self) -> None:
        import decision_memory_graph as dmg
        self.assertEqual(dmg._classify_link("FRONTIER_LIFECYCLE_TIMING"), "frontier")
        self.assertEqual(dmg._classify_link("FRONTIER_EV_BLINDNESS"), "frontier")

    def test_classify_link_proposal(self) -> None:
        import decision_memory_graph as dmg
        self.assertEqual(dmg._classify_link("GEN-20260101-TEST"), "proposal")
        self.assertEqual(dmg._classify_link("18_COGNITION_PROPOSALS/some-note"), "proposal")

    def test_classify_link_reasoning(self) -> None:
        import decision_memory_graph as dmg
        self.assertEqual(dmg._classify_link("QR-AVELLANEDA-STOIKOV"), "reasoning")
        self.assertEqual(dmg._classify_link("56_QUANT_REASONING_LAYER/chain"), "reasoning")

    def test_classify_link_synthesis(self) -> None:
        import decision_memory_graph as dmg
        self.assertEqual(dmg._classify_link("52_NOVEL_SYNTHESIS/NOVEL-test"), "synthesis")
        self.assertEqual(dmg._classify_link("NOVEL-BLINDNESS-DRIFT-test"), "synthesis")
        self.assertEqual(dmg._classify_link("EMERGENT-FRONTIER-test"), "synthesis")

    def test_classify_link_source_note(self) -> None:
        import decision_memory_graph as dmg
        self.assertEqual(dmg._classify_link("57_DECISION_MEMORY/README"), "source_note")
        self.assertEqual(dmg._classify_link("some_plain_note"), "source_note")

    # ------------------------------------------------------------------
    # decision_graph_status
    # ------------------------------------------------------------------

    def test_decision_graph_status_empty_output_dir(self) -> None:
        import decision_memory_graph as dmg
        out_dir = self.tmp / "empty_out"
        status = dmg.decision_graph_status(output_dir=out_dir)
        self.assertEqual(status["status"], "READY")
        self.assertEqual(status["capture_map_records"], 0)
        for name, info in status["outputs"].items():
            self.assertFalse(info["exists"], f"{name} should not exist yet")

    def test_decision_graph_status_after_build(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        status = dmg.decision_graph_status(output_dir=out_dir)
        for name, info in status["outputs"].items():
            self.assertTrue(info["exists"], f"{name} should exist after build")

    def test_decision_graph_status_safety(self) -> None:
        import decision_memory_graph as dmg
        out_dir = self.tmp / "s_out"
        status = dmg.decision_graph_status(output_dir=out_dir)
        self.assertFalse(status["safety"]["runtime_behavior_changed"])
        self.assertFalse(status["safety"]["truth_promoted"])
        self.assertFalse(status["safety"]["trading_runtime_modified"])

    # ------------------------------------------------------------------
    # build_decision_graph — outputs
    # ------------------------------------------------------------------

    def test_build_decision_graph_creates_all_outputs(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        result = dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        for key in ("decision_graph", "decision_frontier_links", "decision_reasoning_links",
                    "decision_synthesis_links", "decision_graph_status"):
            path = Path(result["outputs"][key])
            self.assertTrue(path.exists(), f"Output missing: {key}")

    def test_build_decision_graph_returns_correct_record_count(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        result = dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        self.assertEqual(result["total_records"], 4)

    def test_build_decision_graph_safety_flags(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        result = dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        self.assertFalse(result["safety"]["runtime_behavior_changed"])
        self.assertFalse(result["safety"]["truth_promoted"])
        self.assertFalse(result["safety"]["accepted_decisions_promote_truth"])
        self.assertFalse(result["safety"]["rejected_paths_auto_suppressed"])
        self.assertFalse(result["safety"]["trading_runtime_modified"])

    def test_build_decision_graph_empty_vault(self) -> None:
        import decision_memory_graph as dmg
        out_dir = self.tmp / "empty_out2"
        out_dir.mkdir(parents=True)
        vault_dir = self.tmp / "empty_vault"
        result = dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        self.assertEqual(result["total_records"], 0)
        self.assertEqual(result["linked_frontier_count"], 0)

    # ------------------------------------------------------------------
    # build_decision_graph — frontier link extraction
    # ------------------------------------------------------------------

    def test_build_decision_graph_detects_frontier_links(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        result = dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        self.assertGreater(result["linked_frontier_count"], 0)

    def test_build_decision_graph_frontier_index_correct(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        fl = json.loads((out_dir / "decision_frontier_links.json").read_text(encoding="utf-8"))
        frontiers = fl.get("frontiers", {})
        self.assertIn("FRONTIER_LIFECYCLE_TIMING", frontiers)
        self.assertIn("FRONTIER_EV_BLINDNESS", frontiers)
        for f, data in frontiers.items():
            self.assertGreater(data["reference_count"], 0)
            self.assertIsInstance(data["decisions"], list)

    def test_build_decision_graph_top_linked_frontier(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        result = dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        self.assertIn(result["top_linked_frontier"], (
            "FRONTIER_LIFECYCLE_TIMING", "FRONTIER_EV_BLINDNESS"
        ))

    # ------------------------------------------------------------------
    # build_decision_graph — synthesis / reasoning links
    # ------------------------------------------------------------------

    def test_build_decision_graph_detects_synthesis_links(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        result = dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        self.assertGreater(result["linked_synthesis_count"], 0)

    def test_build_decision_graph_synthesis_index_correct(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        sl = json.loads((out_dir / "decision_synthesis_links.json").read_text(encoding="utf-8"))
        self.assertGreater(sl.get("linked_synthesis_count", 0), 0)
        self.assertIn("advisory_note", sl)

    def test_synthesis_advisory_note_present(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        sl = json.loads((out_dir / "decision_synthesis_links.json").read_text(encoding="utf-8"))
        note = sl.get("advisory_note", "")
        self.assertIn("advisory context only", note)
        self.assertIn("not automatically suppressed", note)

    def test_build_decision_graph_detects_reasoning_links(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        result = dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        self.assertGreater(result["linked_reasoning_count"], 0)

    def test_reasoning_index_correct(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        rl = json.loads((out_dir / "decision_reasoning_links.json").read_text(encoding="utf-8"))
        self.assertGreater(rl.get("linked_reasoning_count", 0), 0)
        self.assertIn("advisory_note", rl)

    # ------------------------------------------------------------------
    # build_decision_graph — orphan detection
    # ------------------------------------------------------------------

    def test_build_decision_graph_orphan_detection(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        result = dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        # "No Links Test" record has no wikilinks → should be orphan
        self.assertGreater(result["orphan_records"], 0)
        self.assertEqual(result["linked_records"] + result["orphan_records"], result["total_records"])

    # ------------------------------------------------------------------
    # build_decision_graph — state-aware classification
    # ------------------------------------------------------------------

    def test_build_decision_graph_state_classification_in_nodes(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        graph = json.loads((out_dir / "decision_graph.json").read_text(encoding="utf-8"))
        for node in graph["nodes"]:
            self.assertIn("state_classification", node)
            self.assertIn(node["state_classification"], (
                "weak_signal", "pending_review", "active_attention",
                "durable_decision", "rejected_path", "invalidated_reasoning",
                "inactive_memory", "unknown",
            ))

    def test_build_decision_graph_draft_classification(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        graph = json.loads((out_dir / "decision_graph.json").read_text(encoding="utf-8"))
        draft_nodes = [n for n in graph["nodes"] if n["state"] == "DRAFT"]
        for n in draft_nodes:
            self.assertEqual(n["state_classification"], "weak_signal")

    # ------------------------------------------------------------------
    # DECISION_GRAPH_INDEX.md
    # ------------------------------------------------------------------

    def test_build_decision_graph_writes_obsidian_index(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        result = dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        self.assertIn("obsidian_index", result)
        index_path = Path(result["obsidian_index"])
        self.assertTrue(index_path.exists())

    def test_obsidian_index_contains_required_sections(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        result = dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        content = Path(result["obsidian_index"]).read_text(encoding="utf-8")
        for section in ("Decision Graph Index", "Summary", "State Breakdown", "Top Linked Frontiers",
                        "Advisory Notes", "Safety", "Synthesis / Reasoning Integration"):
            self.assertIn(section, content, f"Missing section: {section}")

    def test_obsidian_index_safety_confirmed(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        result = dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        content = Path(result["obsidian_index"]).read_text(encoding="utf-8")
        self.assertIn("Truth promoted: No", content)
        self.assertIn("Accepted decisions promote truth: No", content)
        self.assertIn("Rejected paths auto-suppressed: No", content)

    def test_obsidian_index_has_frontier_links(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        result = dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        content = Path(result["obsidian_index"]).read_text(encoding="utf-8")
        self.assertIn("[[FRONTIER_LIFECYCLE_TIMING]]", content)

    # ------------------------------------------------------------------
    # load_decision_advisory_context
    # ------------------------------------------------------------------

    def test_advisory_context_empty_vault(self) -> None:
        import decision_memory_graph as dmg
        out_dir = self.tmp / "adv_empty"
        ctx = dmg.load_decision_advisory_context(output_dir=out_dir)
        self.assertTrue(ctx["advisory_context_loaded"])
        self.assertTrue(ctx["advisory_only"])
        self.assertFalse(ctx["truth_promoted"])
        self.assertFalse(ctx["rejected_paths_auto_suppressed"])
        self.assertFalse(ctx["proposal_states_auto_changed"])
        self.assertEqual(ctx["accepted_count"], 0)

    def test_advisory_context_counts_correctly(self) -> None:
        import decision_memory_graph as dmg
        import decision_memory_capture as dmc
        out_dir = self.tmp / "adv_out"
        proposals_dir = self.tmp / "adv_vault" / "CAPTURED_PROPOSALS"
        vault_dir = self.tmp / "adv_vault"

        rec = dmc.build_decision_record(title="Adv Test", source_links=["x"], reason="y")
        dmc.write_proposal(rec, output_dir=out_dir, vault_proposals_dir=proposals_dir)
        # Move to PROPOSED → UNDER_REVIEW → ACCEPTED
        proposed, _ = dmc.move_decision_state(rec, "PROPOSED", output_dir=out_dir, vault_dir=vault_dir)
        under, _ = dmc.move_decision_state(proposed, "UNDER_REVIEW", output_dir=out_dir, vault_dir=vault_dir)
        dmc.move_decision_state(under, "ACCEPTED", output_dir=out_dir, vault_dir=vault_dir)

        ctx = dmg.load_decision_advisory_context(output_dir=out_dir)
        self.assertEqual(ctx["accepted_count"], 1)
        self.assertEqual(len(ctx["accepted_decisions"]), 1)
        self.assertEqual(ctx["accepted_decisions"][0]["title"], "Adv Test")
        # Safety: accepted does not promote truth
        self.assertFalse(ctx["truth_promoted"])

    def test_advisory_context_rejected_not_suppressed(self) -> None:
        import decision_memory_graph as dmg
        import decision_memory_capture as dmc
        out_dir = self.tmp / "adv_rej_out"
        proposals_dir = self.tmp / "adv_rej_vault" / "CAPTURED_PROPOSALS"
        vault_dir = self.tmp / "adv_rej_vault"

        rec = dmc.build_decision_record(title="Rejected Path", source_links=["x"], reason="y")
        dmc.write_proposal(rec, output_dir=out_dir, vault_proposals_dir=proposals_dir)
        dmc.move_decision_state(rec, "PROPOSED", output_dir=out_dir, vault_dir=vault_dir)
        proposed, _ = dmc.move_decision_state(rec, "PROPOSED", output_dir=out_dir, vault_dir=vault_dir)
        dmc.move_decision_state(proposed, "REJECTED", output_dir=out_dir, vault_dir=vault_dir)

        ctx = dmg.load_decision_advisory_context(output_dir=out_dir)
        self.assertFalse(ctx["rejected_paths_auto_suppressed"])
        self.assertEqual(ctx["rejected_count"], 1)

    def test_advisory_context_has_operator_guidance(self) -> None:
        import decision_memory_graph as dmg
        ctx = dmg.load_decision_advisory_context(output_dir=self.tmp / "adv_guid")
        self.assertIn("operator_guidance", ctx)
        self.assertIn("UNDER_REVIEW", ctx["operator_guidance"])

    # ------------------------------------------------------------------
    # decision_graph_status.json structure
    # ------------------------------------------------------------------

    def test_graph_status_json_structure(self) -> None:
        import decision_memory_graph as dmg
        out_dir, vault_dir = _build_test_env(self.tmp)
        dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)
        status_path = out_dir / "decision_graph_status.json"
        self.assertTrue(status_path.exists())
        data = json.loads(status_path.read_text(encoding="utf-8"))
        for field in ("total_records", "linked_frontier_count", "linked_reasoning_count",
                      "state_counts", "safety", "generated_at"):
            self.assertIn(field, data, f"Missing field: {field}")

    # ------------------------------------------------------------------
    # graph_intelligence _SCAN_DIRS integration
    # ------------------------------------------------------------------

    def test_graph_intelligence_includes_decision_memory_scan(self) -> None:
        import hermes_graph_intelligence as hgi
        note_types = [scan[2] for scan in hgi._SCAN_DIRS]
        self.assertIn("decision_memory", note_types)

    def test_graph_intelligence_decision_memory_path_correct(self) -> None:
        import hermes_graph_intelligence as hgi
        from hermes_paths import OBSIDIAN_VAULT
        expected_dir = OBSIDIAN_VAULT / "57_DECISION_MEMORY"
        dm_scans = [(d, p, t) for d, p, t in hgi._SCAN_DIRS if t == "decision_memory"]
        self.assertEqual(len(dm_scans), 1)
        self.assertEqual(dm_scans[0][0], expected_dir)
        self.assertEqual(dm_scans[0][1], "**/*.md")

    # ------------------------------------------------------------------
    # CLI integration — subprocess
    # ------------------------------------------------------------------

    def test_cli_decision_graph_status_exits_zero(self) -> None:
        result = _run_cli("--decision-graph-status")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("DECISION-GRAPH-STATUS", result.stdout)
        self.assertIn("status", result.stdout)

    def test_cli_decision_graph_exits_zero(self) -> None:
        result = _run_cli("--decision-graph")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("DECISION-GRAPH", result.stdout)
        self.assertIn("total_records", result.stdout)

    def test_cli_decision_graph_produces_outputs(self) -> None:
        from hermes_paths import HERMES
        result = _run_cli("--decision-graph")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        out_dir = HERMES / "outputs" / "decision_memory"
        for fname in ("decision_graph.json", "decision_frontier_links.json",
                      "decision_reasoning_links.json", "decision_synthesis_links.json",
                      "decision_graph_status.json"):
            self.assertTrue((out_dir / fname).exists(), f"Missing output: {fname}")

    def test_cli_decision_graph_obsidian_index_written(self) -> None:
        from hermes_paths import OBSIDIAN_VAULT
        result = _run_cli("--decision-graph")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        index = OBSIDIAN_VAULT / "57_DECISION_MEMORY" / "DECISION_GRAPH_INDEX.md"
        self.assertTrue(index.exists())

    def test_cli_worker_imports_graph_module_cleanly(self) -> None:
        result = _run_cli("--decision-graph-status")
        self.assertNotIn("ImportError", result.stderr)
        self.assertNotIn("ModuleNotFoundError", result.stderr)
        self.assertEqual(result.returncode, 0)

    # ------------------------------------------------------------------
    # cmd functions (unit — via hermes_worker import)
    # ------------------------------------------------------------------

    def test_cmd_decision_graph_status_returns_dict(self) -> None:
        import hermes_worker as hw
        status = hw.cmd_decision_graph_status()
        self.assertIsInstance(status, dict)
        self.assertEqual(status["status"], "READY")
        self.assertIn("capture_map_records", status)

    def test_cmd_decision_graph_returns_dict(self) -> None:
        import hermes_worker as hw
        result = hw.cmd_decision_graph(notify_telegram=False)
        self.assertIsInstance(result, dict)
        self.assertIn("total_records", result)
        self.assertIn("linked_frontier_count", result)
        self.assertFalse(result["safety"]["runtime_behavior_changed"])
        self.assertFalse(result["safety"]["truth_promoted"])

    def test_cmd_decision_graph_no_telegram_no_notification(self) -> None:
        import hermes_worker as hw
        result = hw.cmd_decision_graph(notify_telegram=False)
        self.assertNotIn("telegram_notification", result)

    # ------------------------------------------------------------------
    # End-to-end integration
    # ------------------------------------------------------------------

    def test_full_pipeline_capture_then_graph(self) -> None:
        """Create records → build graph → verify frontier and synthesis links."""
        import decision_memory_graph as dmg
        import decision_memory_capture as dmc

        out_dir = self.tmp / "pipeline_out"
        proposals_dir = self.tmp / "pipeline_vault" / "CAPTURED_PROPOSALS"
        vault_dir = self.tmp / "pipeline_vault"

        frontier_rec = dmc.build_decision_record(
            title="Pipeline Frontier Test",
            source_links=["[[FRONTIER_EV_BLINDNESS]]", "[[FRONTIER_LIFECYCLE_TIMING]]"],
            reason="E2E test: frontier links",
        )
        synthesis_rec = dmc.build_decision_record(
            title="Pipeline Synthesis Test",
            source_links=["[[52_NOVEL_SYNTHESIS/NOVEL-test]]", "[[EMERGENT-FRONTIER-test]]"],
            reason="E2E test: synthesis links",
        )
        reasoning_rec = dmc.build_decision_record(
            title="Pipeline Reasoning Test",
            source_links=["[[QR-MICROPRICE-ORDER-BOOK-IMBALANCE]]"],
            reason="E2E test: reasoning links",
        )
        for rec in (frontier_rec, synthesis_rec, reasoning_rec):
            dmc.write_proposal(rec, output_dir=out_dir, vault_proposals_dir=proposals_dir)

        result = dmg.build_decision_graph(output_dir=out_dir, vault_dir=vault_dir)

        self.assertEqual(result["total_records"], 3)
        self.assertGreater(result["linked_frontier_count"], 0)
        self.assertGreater(result["linked_synthesis_count"], 0)
        self.assertGreater(result["linked_reasoning_count"], 0)
        self.assertFalse(result["safety"]["truth_promoted"])
        self.assertFalse(result["safety"]["accepted_decisions_promote_truth"])
        self.assertFalse(result["safety"]["rejected_paths_auto_suppressed"])

        index_content = Path(result["obsidian_index"]).read_text(encoding="utf-8")
        self.assertIn("[[FRONTIER_EV_BLINDNESS]]", index_content)


if __name__ == "__main__":
    unittest.main()
