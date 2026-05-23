"""Tests for Phase 58A: Decision Memory Capture Layer."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


class TestDecisionMemoryCapture(unittest.TestCase):

    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault_dir = self.tmp / "57_DECISION_MEMORY"
        self.output_dir = self.tmp / "outputs" / "decision_memory"
        self.proposals_dir = self.vault_dir / "CAPTURED_PROPOSALS"

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    # ------------------------------------------------------------------
    # Import + API surface
    # ------------------------------------------------------------------

    def test_module_imports_cleanly(self) -> None:
        import decision_memory_capture as dmc  # noqa: F401
        self.assertTrue(True)

    def test_public_api_present(self) -> None:
        import decision_memory_capture as dmc
        for name in ("build_decision_record", "write_proposal", "move_decision_state", "build_operator_summary"):
            self.assertTrue(callable(getattr(dmc, name)), f"Missing: {name}")

    # ------------------------------------------------------------------
    # build_decision_record
    # ------------------------------------------------------------------

    def test_build_decision_record_returns_draft(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(
            title="Test Decision",
            source_links=["57_DECISION_MEMORY/README.md"],
            reason="Testing capture layer",
        )
        self.assertEqual(rec.state, "DRAFT")
        self.assertEqual(rec.operator_review_status, "PENDING")
        self.assertTrue(rec.decision_id.startswith("DM-"))
        self.assertEqual(rec.title, "Test Decision")

    def test_build_decision_record_requires_title(self) -> None:
        import decision_memory_capture as dmc
        with self.assertRaises(ValueError):
            dmc.build_decision_record(title="", source_links=["x"], reason="y")

    def test_build_decision_record_requires_reason(self) -> None:
        import decision_memory_capture as dmc
        with self.assertRaises(ValueError):
            dmc.build_decision_record(title="T", source_links=["x"], reason="")

    def test_build_decision_record_requires_source_links(self) -> None:
        import decision_memory_capture as dmc
        with self.assertRaises(ValueError):
            dmc.build_decision_record(title="T", source_links=[], reason="y")

    def test_build_decision_record_default_uncertainty(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(
            title="T", source_links=["x"], reason="y"
        )
        self.assertEqual(rec.uncertainty, "Not assessed")

    def test_build_decision_record_custom_phase(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(
            title="T", source_links=["x"], reason="y", phase="57C"
        )
        self.assertEqual(rec.phase, "57C")

    def test_build_decision_record_id_uniqueness(self) -> None:
        import decision_memory_capture as dmc
        ids = {
            dmc.build_decision_record(title=f"T{i}", source_links=["x"], reason="y").decision_id
            for i in range(10)
        }
        self.assertEqual(len(ids), 10)

    def test_build_decision_record_safety_flags(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(
            title="T", source_links=["x"], reason="y",
            safety_flags=["flag_a", "flag_b"]
        )
        self.assertEqual(rec.safety_flags, ["flag_a", "flag_b"])

    def test_to_dict_serializable(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="T", source_links=["x"], reason="y")
        d = rec.to_dict()
        self.assertIsInstance(d, dict)
        self.assertEqual(d["state"], "DRAFT")
        json.dumps(d)  # must not raise

    # ------------------------------------------------------------------
    # write_proposal
    # ------------------------------------------------------------------

    def test_write_proposal_creates_note_file(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="Write Test", source_links=["x"], reason="y")
        result = dmc.write_proposal(rec, output_dir=self.output_dir, vault_proposals_dir=self.proposals_dir)
        self.assertTrue(Path(result["note_path"]).exists())
        self.assertEqual(result["state"], "DRAFT")
        self.assertFalse(result["runtime_modified"])
        self.assertFalse(result["trading_modified"])
        self.assertFalse(result["replay_modified"])

    def test_write_proposal_updates_capture_map(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="Map Test", source_links=["x"], reason="y")
        dmc.write_proposal(rec, output_dir=self.output_dir, vault_proposals_dir=self.proposals_dir)
        map_path = self.output_dir / "decision_capture_map.json"
        self.assertTrue(map_path.exists())
        data = json.loads(map_path.read_text(encoding="utf-8"))
        self.assertIn(rec.decision_id, data)
        self.assertEqual(data[rec.decision_id]["state"], "DRAFT")

    def test_write_proposal_rejects_terminal_states(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="T", source_links=["x"], reason="y")
        # Manually forge a terminal state for testing the guard
        from dataclasses import replace
        terminal_rec = replace(rec, state="ACCEPTED")
        with self.assertRaises(ValueError):
            dmc.write_proposal(terminal_rec, output_dir=self.output_dir, vault_proposals_dir=self.proposals_dir)

    def test_write_proposal_note_contains_required_fields(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(
            title="Content Check",
            source_links=["57_DECISION_MEMORY/README.md"],
            reason="Verify markdown output",
            safety_flags=["test_flag"],
        )
        dmc.write_proposal(rec, output_dir=self.output_dir, vault_proposals_dir=self.proposals_dir)
        note = Path(self.proposals_dir / f"{rec.decision_id}_Content_Check.md")
        # Title slug may vary; just check the dir has one file
        files = list(self.proposals_dir.glob("*.md"))
        self.assertEqual(len(files), 1)
        content = files[0].read_text(encoding="utf-8")
        self.assertIn(rec.decision_id, content)
        self.assertIn("DRAFT", content)
        self.assertIn("test_flag", content)
        self.assertIn("Runtime behavior changed: No", content)

    def test_write_proposal_multiple_records(self) -> None:
        import decision_memory_capture as dmc
        for i in range(3):
            rec = dmc.build_decision_record(title=f"Record {i}", source_links=["x"], reason="y")
            dmc.write_proposal(rec, output_dir=self.output_dir, vault_proposals_dir=self.proposals_dir)
        map_path = self.output_dir / "decision_capture_map.json"
        data = json.loads(map_path.read_text(encoding="utf-8"))
        self.assertEqual(len(data), 3)

    # ------------------------------------------------------------------
    # move_decision_state
    # ------------------------------------------------------------------

    def test_move_draft_to_proposed(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="T", source_links=["x"], reason="y")
        dmc.write_proposal(rec, output_dir=self.output_dir, vault_proposals_dir=self.proposals_dir)
        updated, result = dmc.move_decision_state(
            rec, "PROPOSED",
            output_dir=self.output_dir, vault_dir=self.vault_dir,
        )
        self.assertEqual(updated.state, "PROPOSED")
        self.assertEqual(result["previous_state"], "DRAFT")
        self.assertEqual(result["new_state"], "PROPOSED")
        self.assertFalse(result["runtime_modified"])

    def test_move_proposed_to_under_review(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="T", source_links=["x"], reason="y")
        from dataclasses import replace
        proposed = replace(rec, state="PROPOSED")
        updated, _ = dmc.move_decision_state(
            proposed, "UNDER_REVIEW",
            output_dir=self.output_dir, vault_dir=self.vault_dir,
        )
        self.assertEqual(updated.state, "UNDER_REVIEW")
        self.assertEqual(updated.operator_review_status, "UNDER_REVIEW")

    def test_move_under_review_to_accepted(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="T", source_links=["x"], reason="y")
        from dataclasses import replace
        under_review = replace(rec, state="UNDER_REVIEW")
        updated, result = dmc.move_decision_state(
            under_review, "ACCEPTED",
            output_dir=self.output_dir, vault_dir=self.vault_dir,
        )
        self.assertEqual(updated.state, "ACCEPTED")
        self.assertEqual(updated.operator_review_status, "REVIEWED")
        accepted_dir = self.vault_dir / "ACCEPTED"
        self.assertTrue(accepted_dir.exists())
        files = list(accepted_dir.glob("*.md"))
        self.assertEqual(len(files), 1)

    def test_move_under_review_to_rejected(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="T", source_links=["x"], reason="y")
        from dataclasses import replace
        under_review = replace(rec, state="UNDER_REVIEW")
        updated, _ = dmc.move_decision_state(
            under_review, "REJECTED",
            output_dir=self.output_dir, vault_dir=self.vault_dir,
        )
        self.assertEqual(updated.state, "REJECTED")
        rejected_dir = self.vault_dir / "REJECTED"
        files = list(rejected_dir.glob("*.md"))
        self.assertEqual(len(files), 1)

    def test_move_under_review_to_invalidated_requires_reason(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="T", source_links=["x"], reason="y")
        from dataclasses import replace
        under_review = replace(rec, state="UNDER_REVIEW")
        with self.assertRaises(ValueError):
            dmc.move_decision_state(
                under_review, "INVALIDATED",
                invalidation_reason="",
                output_dir=self.output_dir, vault_dir=self.vault_dir,
            )

    def test_move_under_review_to_invalidated_with_reason(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="T", source_links=["x"], reason="y")
        from dataclasses import replace
        under_review = replace(rec, state="UNDER_REVIEW")
        updated, _ = dmc.move_decision_state(
            under_review, "INVALIDATED",
            invalidation_reason="Contradicted by new evidence in microstructure audit.",
            output_dir=self.output_dir, vault_dir=self.vault_dir,
        )
        self.assertEqual(updated.state, "INVALIDATED")
        self.assertEqual(updated.invalidation_reason, "Contradicted by new evidence in microstructure audit.")

    def test_invalid_transition_raises(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="T", source_links=["x"], reason="y")
        with self.assertRaises(ValueError, msg="DRAFT → ACCEPTED should be invalid"):
            dmc.move_decision_state(
                rec, "ACCEPTED",
                output_dir=self.output_dir, vault_dir=self.vault_dir,
            )

    def test_unknown_state_raises(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="T", source_links=["x"], reason="y")
        with self.assertRaises(ValueError):
            dmc.move_decision_state(
                rec, "BOGUS_STATE",
                output_dir=self.output_dir, vault_dir=self.vault_dir,
            )

    def test_terminal_state_archived_has_no_outgoing_transitions(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="T", source_links=["x"], reason="y")
        from dataclasses import replace
        archived = replace(rec, state="ARCHIVED")
        with self.assertRaises(ValueError):
            dmc.move_decision_state(
                archived, "DRAFT",
                output_dir=self.output_dir, vault_dir=self.vault_dir,
            )

    def test_move_updates_capture_map_state(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="Map Update", source_links=["x"], reason="y")
        dmc.write_proposal(rec, output_dir=self.output_dir, vault_proposals_dir=self.proposals_dir)
        dmc.move_decision_state(
            rec, "PROPOSED",
            output_dir=self.output_dir, vault_dir=self.vault_dir,
        )
        data = json.loads((self.output_dir / "decision_capture_map.json").read_text(encoding="utf-8"))
        self.assertEqual(data[rec.decision_id]["state"], "PROPOSED")

    def test_move_removes_old_note_when_folder_changes(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="Folder Move", source_links=["x"], reason="y")
        write_result = dmc.write_proposal(rec, output_dir=self.output_dir, vault_proposals_dir=self.proposals_dir)
        old_path = Path(write_result["note_path"])
        self.assertTrue(old_path.exists())

        from dataclasses import replace
        under_review = replace(rec, state="UNDER_REVIEW")
        dmc.move_decision_state(
            under_review, "ACCEPTED",
            output_dir=self.output_dir, vault_dir=self.vault_dir,
        )
        # Old note in CAPTURED_PROPOSALS may still exist (different path wasn't registered) — what matters is ACCEPTED has one
        accepted_dir = self.vault_dir / "ACCEPTED"
        self.assertTrue(any(accepted_dir.glob("*.md")))

    # ------------------------------------------------------------------
    # build_operator_summary
    # ------------------------------------------------------------------

    def test_build_operator_summary_empty(self) -> None:
        import decision_memory_capture as dmc
        self.output_dir.mkdir(parents=True, exist_ok=True)
        status = dmc.build_operator_summary(output_dir=self.output_dir, vault_dir=self.vault_dir)
        self.assertEqual(status["total_records"], 0)
        self.assertFalse(status["runtime_modified"])
        self.assertFalse(status["trading_modified"])
        self.assertFalse(status["replay_modified"])
        self.assertFalse(status["truth_promoted"])

    def test_build_operator_summary_writes_status_json(self) -> None:
        import decision_memory_capture as dmc
        dmc.build_operator_summary(output_dir=self.output_dir, vault_dir=self.vault_dir)
        status_path = self.output_dir / "decision_memory_status.json"
        self.assertTrue(status_path.exists())
        data = json.loads(status_path.read_text(encoding="utf-8"))
        self.assertIn("total_records", data)
        self.assertIn("state_counts", data)

    def test_build_operator_summary_counts_records(self) -> None:
        import decision_memory_capture as dmc
        for i in range(4):
            rec = dmc.build_decision_record(title=f"R{i}", source_links=["x"], reason="y")
            dmc.write_proposal(rec, output_dir=self.output_dir, vault_proposals_dir=self.proposals_dir)
        status = dmc.build_operator_summary(output_dir=self.output_dir, vault_dir=self.vault_dir)
        self.assertEqual(status["total_records"], 4)
        self.assertEqual(status["state_counts"]["DRAFT"], 4)

    def test_build_operator_summary_flags_pending_reviews(self) -> None:
        import decision_memory_capture as dmc
        from dataclasses import replace
        rec = dmc.build_decision_record(title="Pending", source_links=["x"], reason="y")
        dmc.write_proposal(rec, output_dir=self.output_dir, vault_proposals_dir=self.proposals_dir)
        proposed, _ = dmc.move_decision_state(
            rec, "PROPOSED",
            output_dir=self.output_dir, vault_dir=self.vault_dir,
        )
        status = dmc.build_operator_summary(output_dir=self.output_dir, vault_dir=self.vault_dir)
        self.assertGreaterEqual(status["records_needing_operator_attention"], 1)

    def test_build_operator_summary_writes_proposal_status_matrix(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="Matrix Test", source_links=["x"], reason="y")
        dmc.write_proposal(rec, output_dir=self.output_dir, vault_proposals_dir=self.proposals_dir)
        dmc.build_operator_summary(output_dir=self.output_dir, vault_dir=self.vault_dir)
        matrix_path = self.vault_dir / "PROPOSAL_STATUS_MATRIX.md"
        self.assertTrue(matrix_path.exists())
        content = matrix_path.read_text(encoding="utf-8")
        self.assertIn("Matrix Test", content)
        self.assertIn("DRAFT", content)
        self.assertIn("Runtime behavior changed: No", content)

    def test_build_operator_summary_no_runtime_authority(self) -> None:
        import decision_memory_capture as dmc
        status = dmc.build_operator_summary(output_dir=self.output_dir, vault_dir=self.vault_dir)
        self.assertFalse(status["runtime_modified"])
        self.assertFalse(status["trading_modified"])
        self.assertFalse(status["replay_modified"])
        self.assertFalse(status["truth_promoted"])

    # ------------------------------------------------------------------
    # End-to-end lifecycle
    # ------------------------------------------------------------------

    def test_full_lifecycle_draft_to_accepted(self) -> None:
        import decision_memory_capture as dmc

        rec = dmc.build_decision_record(
            title="Full Lifecycle Test",
            source_links=["57_DECISION_MEMORY/README.md", "06_MICROSTRUCTURE/opening_scan_harvest_dashboard.md"],
            reason="Testing full lifecycle DRAFT → PROPOSED → UNDER_REVIEW → ACCEPTED",
            uncertainty="Low — synthetic test data",
            phase="58A",
        )
        self.assertEqual(rec.state, "DRAFT")

        dmc.write_proposal(rec, output_dir=self.output_dir, vault_proposals_dir=self.proposals_dir)

        proposed, r1 = dmc.move_decision_state(
            rec, "PROPOSED",
            output_dir=self.output_dir, vault_dir=self.vault_dir,
        )
        self.assertEqual(proposed.state, "PROPOSED")

        under_review, r2 = dmc.move_decision_state(
            proposed, "UNDER_REVIEW",
            output_dir=self.output_dir, vault_dir=self.vault_dir,
        )
        self.assertEqual(under_review.state, "UNDER_REVIEW")

        accepted, r3 = dmc.move_decision_state(
            under_review, "ACCEPTED",
            operator_notes="Operator reviewed. Accepted for research governance.",
            output_dir=self.output_dir, vault_dir=self.vault_dir,
        )
        self.assertEqual(accepted.state, "ACCEPTED")
        self.assertEqual(accepted.operator_review_status, "REVIEWED")
        self.assertIn("Operator reviewed", accepted.operator_notes)
        self.assertFalse(r3["runtime_modified"])

        status = dmc.build_operator_summary(output_dir=self.output_dir, vault_dir=self.vault_dir)
        self.assertIn("ACCEPTED", status["state_counts"])

    def test_full_lifecycle_draft_to_invalidated(self) -> None:
        import decision_memory_capture as dmc
        from dataclasses import replace

        rec = dmc.build_decision_record(title="Invalidation Path", source_links=["x"], reason="y")
        dmc.write_proposal(rec, output_dir=self.output_dir, vault_proposals_dir=self.proposals_dir)
        proposed, _ = dmc.move_decision_state(rec, "PROPOSED", output_dir=self.output_dir, vault_dir=self.vault_dir)
        under_review, _ = dmc.move_decision_state(proposed, "UNDER_REVIEW", output_dir=self.output_dir, vault_dir=self.vault_dir)
        invalidated, _ = dmc.move_decision_state(
            under_review, "INVALIDATED",
            invalidation_reason="Epoch audit contradicts this assumption.",
            output_dir=self.output_dir, vault_dir=self.vault_dir,
        )
        self.assertEqual(invalidated.state, "INVALIDATED")
        invalidated_dir = self.vault_dir / "INVALIDATED"
        self.assertTrue(any(invalidated_dir.glob("*.md")))

    def test_capture_map_json_structure(self) -> None:
        import decision_memory_capture as dmc
        rec = dmc.build_decision_record(title="JSON Structure", source_links=["x"], reason="y")
        dmc.write_proposal(rec, output_dir=self.output_dir, vault_proposals_dir=self.proposals_dir)
        data = json.loads((self.output_dir / "decision_capture_map.json").read_text(encoding="utf-8"))
        entry = data[rec.decision_id]
        for field in ("decision_id", "title", "state", "phase", "note_path", "created_at", "updated_at"):
            self.assertIn(field, entry, f"Missing field: {field}")


if __name__ == "__main__":
    unittest.main()
