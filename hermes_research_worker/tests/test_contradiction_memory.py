"""Tests for contradiction_memory.py (Phase 62A)."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from contradiction_memory import (
    CONTRADICTION_DOCS,
    VALID_STATES,
    build_contradiction_record,
    build_contradiction_status,
    contradiction_status_check,
    contradiction_summary_check,
    create_contradiction,
    render_contradiction_markdown,
)


class TestContradictionRecord(unittest.TestCase):
    def test_build_record_has_required_schema(self):
        record = build_contradiction_record(
            claim_a="Funding rates predict short-horizon drift.",
            claim_b="Funding rates have no usable short-horizon signal.",
            source_a="[[NOTE_A]]",
            source_b="[[NOTE_B]]",
            conflict_type="RESEARCH_CLAIM",
            severity="HIGH",
        )
        for key in (
            "contradiction_id", "claim_a", "claim_b", "source_a", "source_b",
            "conflict_type", "severity", "state", "operator_review_required",
        ):
            self.assertIn(key, record)
        self.assertEqual(record["state"], "OPEN")
        self.assertTrue(record["operator_review_required"])

    def test_empty_claim_rejected(self):
        with self.assertRaises(ValueError):
            build_contradiction_record("", "b", "a", "b", "RESEARCH_CLAIM", "LOW")

    def test_invalid_state_rejected(self):
        with self.assertRaises(ValueError):
            build_contradiction_record("a", "b", "a", "b", "RESEARCH_CLAIM", "LOW", state="CLOSED")

    def test_valid_states_complete(self):
        self.assertEqual(VALID_STATES, frozenset({"OPEN", "REVIEWING", "RESOLVED", "INVALIDATED", "ARCHIVED"}))

    def test_markdown_has_safety_rules(self):
        record = build_contradiction_record("a", "b", "src-a", "src-b", "DECISION", "MEDIUM")
        md = render_contradiction_markdown(record)
        self.assertIn("no_truth_promotion: true", md)
        self.assertIn("auto_resolution: false", md)
        self.assertIn("operator_review_required: true", md)


class TestContradictionPersistence(unittest.TestCase):
    def test_status_creates_policy_docs_and_outputs(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            result = build_contradiction_status(vault_dir=tmp / "vault", output_dir=tmp / "out")
            self.assertEqual(result["status"], "READY")
            self.assertEqual(result["total_contradictions"], 0)
            for doc in CONTRADICTION_DOCS:
                self.assertTrue((tmp / "vault" / "76_CONTRADICTION_MEMORY" / doc).exists())
            self.assertTrue((tmp / "out" / "contradiction_status.json").exists())
            self.assertTrue((tmp / "out" / "contradiction_summary.json").exists())

    def test_create_persists_open_record_and_preserves_advisory_safety(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            result = create_contradiction(
                claim_a="Hypothesis A",
                claim_b="Hypothesis B",
                source_a="[[A]]",
                source_b="[[B]]",
                conflict_type="FRONTIER_HYPOTHESIS",
                severity="CRITICAL",
                vault_dir=tmp / "vault",
                output_dir=tmp / "out",
            )
            self.assertEqual(result["state"], "OPEN")
            self.assertFalse(result["safety"]["runtime_modified"])
            self.assertFalse(result["safety"]["truth_promoted"])
            self.assertFalse(result["safety"]["auto_resolved"])
            note = Path(result["note_path"])
            self.assertTrue(note.exists())
            self.assertIn("Hypothesis A", note.read_text(encoding="utf-8"))

    def test_status_counts_existing_records_by_state_and_severity(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            create_contradiction("a", "b", "a", "b", "CLAIM", "HIGH", vault_dir=tmp / "vault", output_dir=tmp / "out")
            status = build_contradiction_status(vault_dir=tmp / "vault", output_dir=tmp / "out")
            self.assertEqual(status["total_contradictions"], 1)
            self.assertEqual(status["state_counts"]["OPEN"], 1)
            self.assertEqual(status["severity_counts"]["HIGH"], 1)
            summary = json.loads((tmp / "out" / "contradiction_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["open_count"], 1)

    def test_read_only_checks_do_not_create_files(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            self.assertEqual(contradiction_status_check(tmp / "out")["status"], "NOT_RUN")
            self.assertEqual(contradiction_summary_check(tmp / "out")["status"], "NOT_RUN")
            self.assertFalse((tmp / "out").exists())


if __name__ == "__main__":
    unittest.main()
