"""Tests for Phase 51A governed external watchlist registry."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path


class ExternalWatchlistRuntimeTests(unittest.TestCase):
    def test_status_creates_watchlist_docs_and_default_query_registry(self):
        from hermes_external_watchlist import watchlist_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            status = watchlist_status(vault_root=root / "vault", output_dir=root / "outputs")
            watchlists = root / "vault" / "50_EXTERNAL_RESEARCH" / "WATCHLISTS"
            output = json.loads((root / "outputs" / "watchlist_status.json").read_text(encoding="utf-8"))
            docs_exist = {
                name: (watchlists / name).exists()
                for name in [
                    "WATCHLIST_POLICY.md",
                    "APPROVED_SEARCH_QUERIES.md",
                    "QUERY_PRIORITY_MODEL.md",
                    "NOISE_FILTER_RULES.md",
                    "WATCHLIST_DISCOVERY_POLICY.md",
                ]
            }

        self.assertEqual(status["status"], "READY")
        self.assertGreaterEqual(status["query_count"], 30)
        self.assertTrue(docs_exist["WATCHLIST_POLICY.md"])
        self.assertTrue(docs_exist["APPROVED_SEARCH_QUERIES.md"])
        self.assertTrue(docs_exist["QUERY_PRIORITY_MODEL.md"])
        self.assertTrue(docs_exist["NOISE_FILTER_RULES.md"])
        self.assertTrue(docs_exist["WATCHLIST_DISCOVERY_POLICY.md"])
        self.assertEqual(output["status"], "READY")

    def test_add_query_defaults_to_approved_unverified_weak_signal(self):
        from hermes_external_watchlist import add_watchlist_query

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = add_watchlist_query(
                vault_root=root / "vault",
                output_dir=root / "outputs",
                priority="P0",
                category="lifecycle",
                query="market replay",
            )
            registry = json.loads((root / "outputs" / "approved_queries.json").read_text(encoding="utf-8"))

        self.assertEqual(result["status"], "APPROVED_QUERY")
        self.assertEqual(result["trust"], "UNVERIFIED")
        self.assertEqual(result["truth"], "unverified")
        self.assertEqual(result["confidence"], "weak_signal")
        self.assertEqual(result["operator_review"], "required")
        self.assertIn("market replay", [item["query"] for item in registry["queries"]])

    def test_duplicate_query_is_not_added_twice(self):
        from hermes_external_watchlist import add_watchlist_query, watchlist_summary

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = add_watchlist_query(
                vault_root=root / "vault",
                output_dir=root / "outputs",
                priority="P0",
                category="microstructure",
                query="queue latency fill experiment",
            )
            second = add_watchlist_query(
                vault_root=root / "vault",
                output_dir=root / "outputs",
                priority="P0",
                category="microstructure",
                query="queue latency fill experiment",
            )
            summary = watchlist_summary(vault_root=root / "vault", output_dir=root / "outputs")

        self.assertFalse(first["duplicate_skipped"])
        self.assertTrue(second["duplicate_skipped"])
        custom_query = [item for item in summary["queries"] if item["query"] == "queue latency fill experiment"]
        self.assertEqual(len(custom_query), 1)

    def test_noise_filter_blocks_hype_queries(self):
        from hermes_external_watchlist import is_noise_query, watchlist_noise_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            noise = watchlist_noise_status(vault_root=root / "vault", output_dir=root / "outputs")

        self.assertTrue(is_noise_query("100x guaranteed profit secret strategy"))
        self.assertTrue(is_noise_query("AI millionaire signal group"))
        self.assertFalse(is_noise_query("queue priority fill quality"))
        self.assertIn("100x", noise["blocked_terms"])
        self.assertFalse(noise["autonomous_browsing_enabled"])

    def test_priority_summary_has_taxonomy_distribution_and_safety_flags(self):
        from hermes_external_watchlist import watchlist_summary

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            summary = watchlist_summary(vault_root=root / "vault", output_dir=root / "outputs")
            priority_output = json.loads((root / "outputs" / "query_priority_summary.json").read_text(encoding="utf-8"))

        self.assertGreater(summary["priority_distribution"]["P0"], 0)
        self.assertGreater(summary["priority_distribution"]["P1"], 0)
        self.assertGreater(summary["priority_distribution"]["P2"], 0)
        self.assertFalse(summary["safety"]["autonomous_browsing_enabled"])
        self.assertFalse(summary["safety"]["autonomous_truth_mutation_enabled"])
        self.assertEqual(priority_output["priority_distribution"], summary["priority_distribution"])

    def test_no_browsing_dependencies_or_protected_runtime_reference(self):
        import hermes_external_watchlist

        source = Path(hermes_external_watchlist.__file__).read_text(encoding="utf-8")

        self.assertNotIn("urllib.request", source)
        self.assertNotIn("requests.", source)
        self.assertNotIn("Polymarket-Adaptive-Quant-Engine-v.1", source)
        self.assertNotIn("SOURCE_PROJECT", source)


if __name__ == "__main__":
    unittest.main()
