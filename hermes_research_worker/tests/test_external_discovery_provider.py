"""Tests for Phase 51B mock external discovery provider."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path


class ExternalDiscoveryProviderTests(unittest.TestCase):
    def test_provider_status_reports_mock_only_no_network(self):
        from hermes_external_discovery import discovery_provider_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            status = discovery_provider_status(vault_root=root / "vault", output_dir=root / "outputs")
            output = json.loads((root / "outputs" / "provider_status.json").read_text(encoding="utf-8"))

        self.assertEqual(status["status"], "READY")
        self.assertEqual(status["active_provider"], "MOCK")
        self.assertIn("YOUTUBE", status["supported_source_types"])
        self.assertIn("GITHUB", status["supported_source_types"])
        self.assertFalse(status["real_web_requests_enabled"])
        self.assertEqual(output["active_provider"], "MOCK")

    def test_mock_discovery_returns_deterministic_candidates(self):
        from hermes_external_discovery import run_mock_discovery
        from hermes_external_watchlist import watchlist_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            watchlist_status(vault_root=root / "vault", output_dir=root / "outputs")
            first = run_mock_discovery(vault_root=root / "vault", output_dir=root / "outputs")
            second = run_mock_discovery(vault_root=root / "vault", output_dir=root / "outputs")

        self.assertGreater(first["candidate_count"], 0)
        self.assertEqual(first["candidates"][0]["title"], second["candidates"][0]["title"])
        self.assertEqual(first["candidates"][0]["discovery_provider"], "MOCK")

    def test_priority_filter_limits_candidates_to_requested_priority(self):
        from hermes_external_discovery import run_mock_discovery
        from hermes_external_watchlist import watchlist_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            watchlist_status(vault_root=root / "vault", output_dir=root / "outputs")
            summary = run_mock_discovery(vault_root=root / "vault", output_dir=root / "outputs", priority="P0")

        self.assertGreater(summary["candidate_count"], 0)
        self.assertTrue(all(item["priority"] == "P0" for item in summary["candidates"]))
        self.assertEqual(summary["priority_filter"], "P0")

    def test_noise_filter_blocks_noisy_candidates(self):
        from hermes_external_discovery import run_mock_discovery
        from hermes_external_watchlist import add_watchlist_query, watchlist_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            watchlist_status(vault_root=root / "vault", output_dir=root / "outputs")
            add_watchlist_query(
                vault_root=root / "vault",
                output_dir=root / "outputs",
                priority="P0",
                category="lifecycle",
                query="100x guaranteed profit replay",
            )
            summary = run_mock_discovery(vault_root=root / "vault", output_dir=root / "outputs", priority="P0")

        self.assertGreater(summary["blocked_by_noise_filter"], 0)
        self.assertFalse(any("100x" in item["query"] for item in summary["candidates"]))

    def test_candidate_notes_are_draft_unverified_operator_review_required(self):
        from hermes_external_discovery import run_mock_discovery
        from hermes_external_watchlist import watchlist_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            watchlist_status(vault_root=root / "vault", output_dir=root / "outputs")
            summary = run_mock_discovery(vault_root=root / "vault", output_dir=root / "outputs", priority="P0")
            note = Path(summary["candidates"][0]["note_path"]).read_text(encoding="utf-8")

        self.assertIn("status: DRAFT", note)
        self.assertIn("truth_status: unverified", note)
        self.assertIn("trust_status: CANDIDATE_SOURCE", note)
        self.assertIn("confidence: weak_signal", note)
        self.assertIn("operator_review: required", note)
        self.assertIn("discovery_provider: MOCK", note)
        self.assertIn("no_autonomous_browsing: true", note)

    def test_digest_formats_cleanly_for_telegram(self):
        from hermes_external_discovery import format_discovery_digest, run_mock_discovery
        from hermes_external_watchlist import watchlist_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            watchlist_status(vault_root=root / "vault", output_dir=root / "outputs")
            summary = run_mock_discovery(vault_root=root / "vault", output_dir=root / "outputs", priority="P0")
            message = format_discovery_digest(summary)

        self.assertIn("Watchlist Discovery", message)
        self.assertIn("P0 candidates:", message)
        self.assertIn("Blocked by noise filter:", message)
        self.assertIn("Operator review required", message)
        self.assertNotIn("query=", message)
        self.assertNotIn("{", message)

    def test_no_protected_runtime_or_unapproved_provider_references(self):
        import hermes_external_discovery

        source = Path(hermes_external_discovery.__file__).read_text(encoding="utf-8")

        self.assertNotIn("Polymarket-Adaptive-Quant-Engine-v.1", source)
        self.assertNotIn("SOURCE_PROJECT", source)
        self.assertNotIn("XDiscoveryProvider", source)
        self.assertNotIn("TwitterDiscoveryProvider", source)
        self.assertNotIn("YouTubeDiscoveryProvider", source)


if __name__ == "__main__":
    unittest.main()
