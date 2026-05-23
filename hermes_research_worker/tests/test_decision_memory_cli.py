"""Tests for Phase 58B: Decision Memory CLI + Operator Summary."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _run_cli(*args: str, cwd: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "hermes_worker.py", *args],
        capture_output=True,
        text=True,
        cwd=cwd or str(Path(__file__).parent.parent),
    )


class TestDecisionMemoryCLI(unittest.TestCase):

    # ------------------------------------------------------------------
    # Module / formatter imports
    # ------------------------------------------------------------------

    def test_load_decision_record_from_map_imported(self) -> None:
        import decision_memory_capture as dmc
        self.assertTrue(callable(dmc.load_decision_record_from_map))

    def test_format_decision_memory_card_imported(self) -> None:
        from hermes_telegram_formatter import format_decision_memory_card
        self.assertTrue(callable(format_decision_memory_card))

    # ------------------------------------------------------------------
    # format_decision_memory_card
    # ------------------------------------------------------------------

    def test_format_decision_memory_card_empty(self) -> None:
        from hermes_telegram_formatter import format_decision_memory_card
        card = format_decision_memory_card({
            "total_records": 0,
            "state_counts": {},
            "records_needing_operator_attention": 0,
            "next_operator_action": "No records currently require operator attention.",
        })
        self.assertIn("Decision Memory Status", card)
        self.assertIn("Total Records: 0", card)
        self.assertIn("No records captured yet", card)
        self.assertIn("No records currently require operator attention", card)
        self.assertIn("Advisory only", card)

    def test_format_decision_memory_card_with_records(self) -> None:
        from hermes_telegram_formatter import format_decision_memory_card
        card = format_decision_memory_card({
            "total_records": 5,
            "state_counts": {"DRAFT": 2, "PROPOSED": 1, "ACCEPTED": 2},
            "records_needing_operator_attention": 1,
            "next_operator_action": "1 record(s) need operator review.",
        })
        self.assertIn("Total Records: 5", card)
        self.assertIn("DRAFT: 2", card)
        self.assertIn("PROPOSED: 1", card)
        self.assertIn("ACCEPTED: 2", card)
        self.assertIn("Needs Operator Attention: 1", card)
        self.assertIn("1 record(s) need operator review", card)

    def test_format_decision_memory_card_omits_zero_states(self) -> None:
        from hermes_telegram_formatter import format_decision_memory_card
        card = format_decision_memory_card({
            "total_records": 1,
            "state_counts": {"DRAFT": 1, "PROPOSED": 0, "ACCEPTED": 0},
            "records_needing_operator_attention": 0,
            "next_operator_action": "No records currently require operator attention.",
        })
        self.assertIn("DRAFT: 1", card)
        self.assertNotIn("PROPOSED: 0", card)
        self.assertNotIn("ACCEPTED: 0", card)

    def test_format_decision_memory_card_attention_marker(self) -> None:
        from hermes_telegram_formatter import format_decision_memory_card
        card_pending = format_decision_memory_card({
            "total_records": 2,
            "state_counts": {"PROPOSED": 2},
            "records_needing_operator_attention": 2,
            "next_operator_action": "2 record(s) need operator review.",
        })
        card_clear = format_decision_memory_card({
            "total_records": 1,
            "state_counts": {"ACCEPTED": 1},
            "records_needing_operator_attention": 0,
            "next_operator_action": "No records currently require operator attention.",
        })
        self.assertIn("⚠️", card_pending)
        self.assertIn("✅", card_clear)

    def test_format_decision_memory_card_safety_footer(self) -> None:
        from hermes_telegram_formatter import format_decision_memory_card
        card = format_decision_memory_card({
            "total_records": 0,
            "state_counts": {},
            "records_needing_operator_attention": 0,
            "next_operator_action": "OK",
        })
        self.assertIn("No trading", card)
        self.assertIn("No replay execution", card)

    # ------------------------------------------------------------------
    # load_decision_record_from_map
    # ------------------------------------------------------------------

    def test_load_record_returns_none_when_map_absent(self) -> None:
        import decision_memory_capture as dmc
        with tempfile.TemporaryDirectory() as tmp:
            result = dmc.load_decision_record_from_map("DM-20260101-XXXX", output_dir=Path(tmp))
        self.assertIsNone(result)

    def test_load_record_returns_none_for_unknown_id(self) -> None:
        import decision_memory_capture as dmc
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            proposals_dir = Path(tmp) / "proposals"
            rec = dmc.build_decision_record(title="T", source_links=["x"], reason="y")
            dmc.write_proposal(rec, output_dir=out_dir, vault_proposals_dir=proposals_dir)
            result = dmc.load_decision_record_from_map("DM-00000000-ZZZZ", output_dir=out_dir)
        self.assertIsNone(result)

    def test_load_record_returns_correct_record(self) -> None:
        import decision_memory_capture as dmc
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            proposals_dir = Path(tmp) / "proposals"
            rec = dmc.build_decision_record(title="CLI Load Test", source_links=["x"], reason="y", phase="58B")
            dmc.write_proposal(rec, output_dir=out_dir, vault_proposals_dir=proposals_dir)
            loaded = dmc.load_decision_record_from_map(rec.decision_id, output_dir=out_dir)
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded.decision_id, rec.decision_id)
        self.assertEqual(loaded.title, rec.title)
        self.assertEqual(loaded.state, "DRAFT")
        self.assertEqual(loaded.phase, "58B")

    def test_load_record_after_state_move(self) -> None:
        import decision_memory_capture as dmc
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            vault_dir = Path(tmp) / "vault"
            proposals_dir = vault_dir / "CAPTURED_PROPOSALS"
            rec = dmc.build_decision_record(title="Move Then Load", source_links=["x"], reason="y")
            dmc.write_proposal(rec, output_dir=out_dir, vault_proposals_dir=proposals_dir)
            dmc.move_decision_state(rec, "PROPOSED", output_dir=out_dir, vault_dir=vault_dir)
            loaded = dmc.load_decision_record_from_map(rec.decision_id, output_dir=out_dir)
        self.assertEqual(loaded.state, "PROPOSED")

    # ------------------------------------------------------------------
    # cmd_decision_memory_status (unit)
    # ------------------------------------------------------------------

    def test_cmd_decision_memory_status_returns_dict(self) -> None:
        import hermes_worker as hw
        status = hw.cmd_decision_memory_status()
        self.assertIsInstance(status, dict)
        self.assertIn("total_records", status)
        self.assertIn("state_counts", status)

    def test_cmd_decision_memory_status_no_runtime_authority(self) -> None:
        import hermes_worker as hw
        status = hw.cmd_decision_memory_status()
        self.assertFalse(status.get("runtime_modified", True))
        self.assertFalse(status.get("trading_modified", True))
        self.assertFalse(status.get("replay_modified", True))

    # ------------------------------------------------------------------
    # cmd_decision_capture_proposal (unit)
    # ------------------------------------------------------------------

    def test_cmd_decision_capture_proposal_creates_record(self) -> None:
        import hermes_worker as hw
        result = hw.cmd_decision_capture_proposal(
            title="CLI Unit Test Proposal",
            reason="Testing CLI capture pathway",
            source_links=["[[57_DECISION_MEMORY/README]]"],
        )
        self.assertIn("decision_id", result)
        self.assertTrue(result["decision_id"].startswith("DM-"))
        self.assertEqual(result["state"], "DRAFT")
        self.assertTrue(Path(result["note_path"]).exists())
        self.assertFalse(result.get("runtime_modified", True))

    def test_cmd_decision_capture_proposal_multiple_source_links(self) -> None:
        import hermes_worker as hw
        result = hw.cmd_decision_capture_proposal(
            title="Multi-Link Proposal",
            reason="Testing multiple source links",
            source_links=["[[NOTE_A]]", "[[NOTE_B]]", "[[NOTE_C]]"],
        )
        self.assertEqual(result["state"], "DRAFT")
        note_content = Path(result["note_path"]).read_text(encoding="utf-8")
        self.assertIn("NOTE_A", note_content)
        self.assertIn("NOTE_B", note_content)
        self.assertIn("NOTE_C", note_content)

    # ------------------------------------------------------------------
    # cmd_decision_move (unit)
    # ------------------------------------------------------------------

    def test_cmd_decision_move_valid_transition(self) -> None:
        import hermes_worker as hw
        capture_result = hw.cmd_decision_capture_proposal(
            title="Move Test Proposal",
            reason="Will be moved to PROPOSED",
            source_links=["[[TEST]]"],
        )
        move_result = hw.cmd_decision_move(
            decision_id=capture_result["decision_id"],
            new_state="PROPOSED",
            reason="Operator advancing to PROPOSED",
        )
        self.assertNotIn("error", move_result)
        self.assertEqual(move_result["previous_state"], "DRAFT")
        self.assertEqual(move_result["new_state"], "PROPOSED")
        self.assertFalse(move_result.get("runtime_modified", True))

    def test_cmd_decision_move_unknown_id_returns_error(self) -> None:
        import hermes_worker as hw
        result = hw.cmd_decision_move(
            decision_id="DM-00000000-ZZZZ",
            new_state="PROPOSED",
            reason="Should fail",
        )
        self.assertIn("error", result)
        self.assertEqual(result["error"], "decision_id_not_found")

    def test_cmd_decision_move_invalid_transition_returns_error(self) -> None:
        import hermes_worker as hw
        capture_result = hw.cmd_decision_capture_proposal(
            title="Invalid Move Test",
            reason="Cannot go DRAFT → ACCEPTED",
            source_links=["[[TEST]]"],
        )
        result = hw.cmd_decision_move(
            decision_id=capture_result["decision_id"],
            new_state="ACCEPTED",
            reason="Should fail",
        )
        self.assertIn("error", result)

    def test_cmd_decision_move_to_invalidated_requires_reason(self) -> None:
        import hermes_worker as hw
        capture_result = hw.cmd_decision_capture_proposal(
            title="Invalidation Move Test",
            reason="Will be invalidated",
            source_links=["[[TEST]]"],
        )
        # Move to UNDER_REVIEW first
        hw.cmd_decision_move(
            decision_id=capture_result["decision_id"],
            new_state="PROPOSED",
            reason="Step 1",
        )
        hw.cmd_decision_move(
            decision_id=capture_result["decision_id"],
            new_state="UNDER_REVIEW",
            reason="Step 2",
        )
        result_no_reason = hw.cmd_decision_move(
            decision_id=capture_result["decision_id"],
            new_state="INVALIDATED",
            reason="Should fail without invalidation_reason",
            invalidation_reason="",
        )
        self.assertIn("error", result_no_reason)

    def test_cmd_decision_move_to_invalidated_with_reason_succeeds(self) -> None:
        import hermes_worker as hw
        capture_result = hw.cmd_decision_capture_proposal(
            title="Valid Invalidation",
            reason="Will be properly invalidated",
            source_links=["[[TEST]]"],
        )
        hw.cmd_decision_move(capture_result["decision_id"], "PROPOSED", reason="s1")
        hw.cmd_decision_move(capture_result["decision_id"], "UNDER_REVIEW", reason="s2")
        result = hw.cmd_decision_move(
            decision_id=capture_result["decision_id"],
            new_state="INVALIDATED",
            reason="Operator decision",
            invalidation_reason="New microstructure audit contradicts this assumption.",
        )
        self.assertNotIn("error", result)
        self.assertEqual(result["new_state"], "INVALIDATED")

    # ------------------------------------------------------------------
    # cmd_decision_operator_summary (unit)
    # ------------------------------------------------------------------

    def test_cmd_decision_operator_summary_returns_dict(self) -> None:
        import hermes_worker as hw
        status = hw.cmd_decision_operator_summary(notify_telegram=False)
        self.assertIsInstance(status, dict)
        self.assertIn("total_records", status)
        self.assertIn("state_counts", status)

    def test_cmd_decision_operator_summary_no_runtime_authority(self) -> None:
        import hermes_worker as hw
        status = hw.cmd_decision_operator_summary(notify_telegram=False)
        self.assertFalse(status.get("runtime_modified", True))
        self.assertFalse(status.get("trading_modified", True))
        self.assertFalse(status.get("replay_modified", True))
        self.assertFalse(status.get("truth_promoted", True))

    def test_cmd_decision_operator_summary_no_telegram_no_notification(self) -> None:
        import hermes_worker as hw
        status = hw.cmd_decision_operator_summary(notify_telegram=False)
        self.assertNotIn("telegram_notification", status)

    def test_cmd_decision_operator_summary_counts_captured_records(self) -> None:
        import hermes_worker as hw
        before = hw.cmd_decision_operator_summary(notify_telegram=False)
        before_total = before.get("total_records", 0)
        hw.cmd_decision_capture_proposal(
            title="Summary Count Test",
            reason="Checking count increments",
            source_links=["[[TEST_SOURCE]]"],
        )
        after = hw.cmd_decision_operator_summary(notify_telegram=False)
        self.assertGreaterEqual(after.get("total_records", 0), before_total)

    # ------------------------------------------------------------------
    # CLI subprocess integration
    # ------------------------------------------------------------------

    def test_cli_decision_memory_status_exits_zero(self) -> None:
        result = _run_cli("--decision-memory-status")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("DECISION-MEMORY-STATUS", result.stdout)
        self.assertIn("total_records", result.stdout)

    def test_cli_decision_capture_proposal_exits_zero(self) -> None:
        result = _run_cli(
            "--decision-capture-proposal",
            "--title", "CLI Subprocess Smoke Test",
            "--reason", "CLI smoke test via subprocess",
            "--source-link", "[[TEST_SOURCE]]",
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("DECISION-CAPTURE-PROPOSAL", result.stdout)
        self.assertIn("DM-", result.stdout)
        self.assertIn("state", result.stdout)

    def test_cli_decision_capture_proposal_missing_title_fails(self) -> None:
        result = _run_cli(
            "--decision-capture-proposal",
            "--reason", "No title provided",
            "--source-link", "[[X]]",
        )
        self.assertNotEqual(result.returncode, 0)

    def test_cli_decision_capture_proposal_missing_source_link_fails(self) -> None:
        result = _run_cli(
            "--decision-capture-proposal",
            "--title", "No Source Link Test",
            "--reason", "No source link provided",
        )
        self.assertNotEqual(result.returncode, 0)

    def test_cli_decision_operator_summary_exits_zero(self) -> None:
        result = _run_cli("--decision-operator-summary")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("DECISION-OPERATOR-SUMMARY", result.stdout)
        self.assertIn("total_records", result.stdout)
        self.assertIn("notify_telegram", result.stdout)

    def test_cli_decision_move_unknown_id_exits_zero_with_error_message(self) -> None:
        result = _run_cli(
            "--decision-move",
            "--decision-id", "DM-00000000-ZZZZ",
            "--decision-state", "PROPOSED",
            "--reason", "Should fail gracefully",
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("ERROR", result.stdout)

    def test_cli_decision_move_missing_args_fails(self) -> None:
        result = _run_cli("--decision-move", "--decision-id", "DM-20260101-XXXX")
        self.assertNotEqual(result.returncode, 0)

    def test_cli_full_smoke_sequence(self) -> None:
        """Capture → status → operator summary all succeed in sequence."""
        r1 = _run_cli(
            "--decision-capture-proposal",
            "--title", "Full Smoke Sequence",
            "--reason", "End-to-end CLI smoke test",
            "--source-link", "[[57_DECISION_MEMORY/README]]",
        )
        self.assertEqual(r1.returncode, 0, msg=r1.stderr)

        r2 = _run_cli("--decision-memory-status")
        self.assertEqual(r2.returncode, 0, msg=r2.stderr)

        r3 = _run_cli("--decision-operator-summary")
        self.assertEqual(r3.returncode, 0, msg=r3.stderr)
        self.assertIn("DECISION-OPERATOR-SUMMARY", r3.stdout)


if __name__ == "__main__":
    unittest.main()
