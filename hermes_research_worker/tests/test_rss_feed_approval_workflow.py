"""Tests for Phase 51E RSS feed candidate approval workflow."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path


class RSSFeedApprovalWorkflowTests(unittest.TestCase):
    def test_candidate_registry_exists_and_docs_created(self):
        from hermes_external_discovery import rss_feed_candidates

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = rss_feed_candidates(vault_root=root / "vault", output_dir=root / "outputs")
            watchlists = root / "vault" / "50_EXTERNAL_RESEARCH" / "WATCHLISTS"
            output = json.loads((root / "outputs" / "rss_feed_candidates.json").read_text(encoding="utf-8"))
            docs_exist = {
                name: (watchlists / name).exists()
                for name in [
                    "RSS_FEED_CANDIDATES.md",
                    "RSS_FEED_APPROVAL_WORKFLOW.md",
                    "RSS_FEED_REJECTION_RULES.md",
                ]
            }

        self.assertGreater(result["candidate_count"], 0)
        self.assertEqual(output["candidate_count"], result["candidate_count"])
        self.assertTrue(docs_exist["RSS_FEED_CANDIDATES.md"])
        self.assertTrue(docs_exist["RSS_FEED_APPROVAL_WORKFLOW.md"])
        self.assertTrue(docs_exist["RSS_FEED_REJECTION_RULES.md"])

    def test_candidates_not_approved_by_default(self):
        from hermes_external_discovery import rss_feed_candidates, rss_feed_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            candidates = rss_feed_candidates(vault_root=root / "vault", output_dir=root / "outputs")
            status = rss_feed_status(vault_root=root / "vault", output_dir=root / "outputs")

        self.assertTrue(all(item["status"] == "CANDIDATE_FEED" for item in candidates["candidates"]))
        self.assertTrue(all(item["review_status"] == "NEEDS_OPERATOR_REVIEW" for item in candidates["candidates"]))
        self.assertEqual(status["feed_count"], 0)

    def test_approve_command_moves_explicit_candidate_to_approved_registry(self):
        from hermes_external_discovery import add_rss_feed_candidate, approve_rss_feed, rss_feed_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            add_rss_feed_candidate(
                vault_root=root / "vault",
                output_dir=root / "outputs",
                name="Example Quant Feed",
                url="https://example.test/rss.xml",
                category="PAPERS",
            )
            approval = approve_rss_feed(vault_root=root / "vault", output_dir=root / "outputs", name="Example Quant Feed")
            status = rss_feed_status(vault_root=root / "vault", output_dir=root / "outputs")

        self.assertEqual(approval["status"], "APPROVED_RSS_FEED")
        self.assertEqual(status["feed_count"], 1)
        self.assertEqual(status["category_distribution"]["PAPERS"], 1)
        self.assertFalse(approval["autonomous_approval_enabled"])

    def test_reject_command_stores_reason(self):
        from hermes_external_discovery import add_rss_feed_candidate, reject_rss_feed

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            add_rss_feed_candidate(
                vault_root=root / "vault",
                output_dir=root / "outputs",
                name="Dubious Feed",
                url="https://example.test/rss.xml",
                category="BLOGS",
            )
            rejection = reject_rss_feed(
                vault_root=root / "vault",
                output_dir=root / "outputs",
                name="Dubious Feed",
                reason="Unclear source ownership.",
            )
            output = json.loads((root / "outputs" / "rss_feed_approval_status.json").read_text(encoding="utf-8"))

        self.assertEqual(rejection["status"], "REJECTED_RSS_FEED")
        self.assertEqual(rejection["reason"], "Unclear source ownership.")
        self.assertEqual(output["rejected_feeds"][0]["reason"], "Unclear source ownership.")

    def test_duplicate_approval_skipped(self):
        from hermes_external_discovery import add_rss_feed_candidate, approve_rss_feed, rss_feed_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            add_rss_feed_candidate(
                vault_root=root / "vault",
                output_dir=root / "outputs",
                name="Example Quant Feed",
                url="https://example.test/rss.xml",
                category="PAPERS",
            )
            first = approve_rss_feed(vault_root=root / "vault", output_dir=root / "outputs", name="Example Quant Feed")
            second = approve_rss_feed(vault_root=root / "vault", output_dir=root / "outputs", name="Example Quant Feed")
            status = rss_feed_status(vault_root=root / "vault", output_dir=root / "outputs")

        self.assertFalse(first["duplicate_skipped"])
        self.assertTrue(second["duplicate_skipped"])
        self.assertEqual(status["feed_count"], 1)

    def test_no_network_call_during_candidate_listing(self):
        import hermes_external_discovery
        from hermes_external_discovery import rss_feed_candidates

        calls = {"count": 0}

        def forbidden_fetch(*args, **kwargs):
            calls["count"] += 1
            raise AssertionError("candidate listing must not fetch")

        original_fetch = hermes_external_discovery._default_fetch_text
        hermes_external_discovery._default_fetch_text = forbidden_fetch
        try:
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                rss_feed_candidates(vault_root=root / "vault", output_dir=root / "outputs")
        finally:
            hermes_external_discovery._default_fetch_text = original_fetch

        self.assertEqual(calls["count"], 0)

    def test_no_protected_runtime_repo_scan(self):
        import hermes_external_discovery

        source = Path(hermes_external_discovery.__file__).read_text(encoding="utf-8")

        self.assertNotIn("Polymarket-Adaptive-Quant-Engine-v.1", source)
        self.assertNotIn("SOURCE_PROJECT", source)


if __name__ == "__main__":
    unittest.main()
