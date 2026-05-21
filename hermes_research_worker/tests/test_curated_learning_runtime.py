"""Tests for Phase 50 curated external learning runtime."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path


class CuratedLearningRuntimeTests(unittest.TestCase):
    def test_source_registration_creates_candidate_review_required_note(self):
        from hermes_curated_learning import add_curated_source, curated_learning_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = add_curated_source(
                vault_root=root / "vault",
                output_dir=root / "outputs",
                source_type="YOUTUBE",
                title="Moon Dev Polymarket",
            )
            note = Path(result["note_path"]).read_text(encoding="utf-8")
            status = curated_learning_status(vault_root=root / "vault", output_dir=root / "outputs")

        self.assertEqual(result["trust_status"], "CANDIDATE_SOURCE")
        self.assertTrue(result["review_required"])
        self.assertIn("trust_status: CANDIDATE_SOURCE", note)
        self.assertIn("review_required: true", note)
        self.assertIn("operator_review: required", note)
        self.assertEqual(status["source_count"], 1)

    def test_duplicate_prevention_reuses_existing_source(self):
        from hermes_curated_learning import add_curated_source

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = add_curated_source(vault_root=root / "vault", output_dir=root / "outputs", source_type="X", title="ColdMath")
            second = add_curated_source(vault_root=root / "vault", output_dir=root / "outputs", source_type="X", title="ColdMath")

        self.assertEqual(first["note_path"], second["note_path"])
        self.assertTrue(second["duplicate_skipped"])

    def test_curated_learning_digest_is_mobile_card_not_raw_dump(self):
        from hermes_curated_learning import add_curated_source, curated_learning_digest

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            add_curated_source(vault_root=root / "vault", output_dir=root / "outputs", source_type="YOUTUBE", title="Moon Dev Polymarket")
            add_curated_source(vault_root=root / "vault", output_dir=root / "outputs", source_type="X", title="ColdMath")
            digest = curated_learning_digest(vault_root=root / "vault", output_dir=root / "outputs")

        message = digest["telegram_preview"]
        self.assertIn("🌐 Curated Research", message)
        self.assertIn("📺 YouTube", message)
        self.assertIn("🐦 X", message)
        self.assertIn("Operator review required", message)
        self.assertNotIn("source_type=", message)
        self.assertNotIn("{", message)

    def test_generate_proposals_creates_draft_unverified_notes(self):
        from hermes_curated_learning import add_curated_source, curated_generate_proposals

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            add_curated_source(
                vault_root=root / "vault",
                output_dir=root / "outputs",
                source_type="POLYMARKET",
                title="Queue Priority Discussion",
                topic="queue priority",
            )
            result = curated_generate_proposals(vault_root=root / "vault", output_dir=root / "outputs")
            proposal_text = Path(result["proposals"][0]["path"]).read_text(encoding="utf-8")

        self.assertEqual(result["proposal_count"], 1)
        self.assertIn("status: DRAFT", proposal_text)
        self.assertIn("truth_status: unverified", proposal_text)
        self.assertIn("operator_review: required", proposal_text)
        self.assertIn("trust_status: CANDIDATE_SOURCE", proposal_text)

    def test_no_auto_trust_no_browsing_no_runtime_repo_scan(self):
        import hermes_curated_learning
        from hermes_curated_learning import add_curated_source

        source = Path(hermes_curated_learning.__file__).read_text(encoding="utf-8")
        self.assertNotIn("urllib.request", source)
        self.assertNotIn("requests.", source)
        self.assertNotIn("Polymarket-Adaptive-Quant-Engine-v.1", source)
        self.assertNotIn("SOURCE_PROJECT", source)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = add_curated_source(vault_root=root / "vault", output_dir=root / "outputs", source_type="GITHUB", title="Agent Workflow Repo")

        self.assertFalse(result["safety"]["autonomous_browsing_enabled"])
        self.assertFalse(result["safety"]["autonomous_source_expansion_enabled"])
        self.assertFalse(result["safety"]["protected_runtime_repo_scanned"])
        self.assertEqual(result["trust_status"], "CANDIDATE_SOURCE")

    def test_status_outputs_valid_json_and_required_folders(self):
        from hermes_curated_learning import curated_learning_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            status = curated_learning_status(vault_root=root / "vault", output_dir=root / "outputs")
            loaded = json.loads((root / "outputs" / "curated_learning_status.json").read_text(encoding="utf-8"))

        self.assertEqual(status["status"], "READY")
        self.assertEqual(loaded["status"], "READY")
        self.assertIn("CURATED_PLAYLISTS", status["folders"])
        self.assertIn("LEARNING_QUEUE", status["folders"])


if __name__ == "__main__":
    unittest.main()
