import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class ExternalIngestionRuntimeTests(unittest.TestCase):
    def test_source_registry_exists_after_structure_creation(self):
        from hermes_external_ingestion import create_external_research_structure

        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            result = create_external_research_structure(vault_root=vault)

            self.assertTrue((vault / "50_EXTERNAL_RESEARCH" / "SOURCE_REGISTRY.md").exists())
            self.assertIn("YOUTUBE", result["source_type_folders"])
            self.assertTrue(result["safety"]["autonomous_browsing_enabled"] is False)

    def test_ingest_text_creates_draft_external_research_note(self):
        from hermes_external_ingestion import ingest_external_text

        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            output = Path(tmp) / "outputs"
            result = ingest_external_text(
                source_type="BLOGS",
                title="Queue Priority Signal",
                text="Queue priority may affect prediction market fill quality.",
                vault_root=vault,
                output_dir=output,
            )
            note = Path(result["note_path"])
            note_text = note.read_text(encoding="utf-8")

            self.assertTrue(note.exists())
            self.assertIn("status: DRAFT", note_text)
            self.assertIn("truth_status: unverified", note_text)
            self.assertIn("source_scope: external", note_text)
            self.assertIn("operator_review: required", note_text)

    def test_url_draft_creates_queued_note_without_browsing(self):
        from hermes_external_ingestion import ingest_external_url_draft

        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            output = Path(tmp) / "outputs"
            result = ingest_external_url_draft(
                source_type="PAPERS",
                title="Candidate Paper",
                url="https://example.com/paper",
                vault_root=vault,
                output_dir=output,
            )

            self.assertEqual(result["status"], "QUEUED_DRAFT")
            self.assertFalse(result["autonomous_browsing_used"])
            self.assertIn("INGESTION_QUEUE", result["note_path"])
            self.assertIn("https://example.com/paper", Path(result["note_path"]).read_text(encoding="utf-8"))

    def test_hype_filtering_flags_suspicious_claims(self):
        from hermes_external_ingestion import classify_hype_risk

        result = classify_hype_risk("Guaranteed alpha with 100x profit and risk-free trading edge.")

        self.assertEqual(result["risk"], "HIGH")
        self.assertGreaterEqual(len(result["flags"]), 3)

    def test_digest_outputs_valid_json_and_masks_untrusted_status(self):
        from hermes_external_ingestion import build_external_research_digest, ingest_external_text

        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            output = Path(tmp) / "outputs"
            ingest_external_text(
                source_type="BLOGS",
                title="Digest Signal",
                text="Prediction market liquidity may change fill quality.",
                vault_root=vault,
                output_dir=output,
            )
            digest = build_external_research_digest(vault_root=vault, output_dir=output)
            payload = json.loads((output / "latest_external_digest.json").read_text(encoding="utf-8"))

            self.assertEqual(digest["draft_note_count"], 1)
            self.assertEqual(payload["authority"], "advisory_only")
            self.assertEqual(payload["truth_status"], "unverified")

    def test_no_protected_runtime_repo_scan_and_no_secrets_printed(self):
        import hermes_external_ingestion
        from hermes_external_ingestion import external_ingestion_status

        source = Path(hermes_external_ingestion.__file__).read_text(encoding="utf-8")
        self.assertNotIn("Polymarket-Adaptive-Quant-Engine-v.1", source)
        self.assertNotIn("SOURCE_PROJECT", source)

        with tempfile.TemporaryDirectory() as tmp:
            status = external_ingestion_status(vault_root=Path(tmp) / "vault", output_dir=Path(tmp) / "outputs")

            self.assertFalse(status["safety"]["protected_runtime_repo_scanned"])
            self.assertFalse(status["safety"]["secrets_exposed"])


if __name__ == "__main__":
    unittest.main()
