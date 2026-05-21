"""Tests for Phase 51D approved RSS feed registry."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path


class RSSFeedRegistryTests(unittest.TestCase):
    def test_approved_feed_registry_exists_with_docs(self):
        from hermes_external_discovery import rss_feed_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            status = rss_feed_status(vault_root=root / "vault", output_dir=root / "outputs")
            watchlists = root / "vault" / "50_EXTERNAL_RESEARCH" / "WATCHLISTS"
            docs_exist = {
                name: (watchlists / name).exists()
                for name in [
                    "APPROVED_RSS_FEEDS.md",
                    "RSS_DISCOVERY_POLICY.md",
                    "RSS_SOURCE_REVIEW_MODEL.md",
                ]
            }
            output = json.loads((root / "outputs" / "rss_feed_status.json").read_text(encoding="utf-8"))

        self.assertEqual(status["status"], "READY")
        self.assertEqual(status["feed_count"], 0)
        self.assertTrue(docs_exist["APPROVED_RSS_FEEDS.md"])
        self.assertTrue(docs_exist["RSS_DISCOVERY_POLICY.md"])
        self.assertTrue(docs_exist["RSS_SOURCE_REVIEW_MODEL.md"])
        self.assertEqual(output["status"], "READY")

    def test_add_feed_defaults_to_candidate_unverified_review_required(self):
        from hermes_external_discovery import add_rss_feed

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = add_rss_feed(
                vault_root=root / "vault",
                output_dir=root / "outputs",
                name="arXiv Quant Finance",
                url="https://example.test/quant/rss",
                category="PAPERS",
            )
            registry = json.loads((root / "outputs" / "approved_rss_feeds.json").read_text(encoding="utf-8"))

        self.assertEqual(result["status"], "APPROVED_RSS_FEED")
        self.assertEqual(result["trust_status"], "CANDIDATE_SOURCE")
        self.assertEqual(result["truth_status"], "unverified")
        self.assertEqual(result["operator_review"], "required")
        self.assertEqual(registry["feeds"][0]["url"], "https://example.test/quant/rss")

    def test_duplicate_feed_skipped(self):
        from hermes_external_discovery import add_rss_feed, rss_feed_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = add_rss_feed(vault_root=root / "vault", output_dir=root / "outputs", name="Feed", url="https://example.test/rss", category="BLOGS")
            second = add_rss_feed(vault_root=root / "vault", output_dir=root / "outputs", name="Feed", url="https://example.test/rss", category="BLOGS")
            status = rss_feed_status(vault_root=root / "vault", output_dir=root / "outputs")

        self.assertFalse(first["duplicate_skipped"])
        self.assertTrue(second["duplicate_skipped"])
        self.assertEqual(status["feed_count"], 1)

    def test_unknown_feed_rejected(self):
        from hermes_external_discovery import is_approved_rss_feed_url, add_rss_feed

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            add_rss_feed(vault_root=root / "vault", output_dir=root / "outputs", name="Known", url="https://example.test/rss", category="BLOGS")
            known = is_approved_rss_feed_url("https://example.test/rss", output_dir=root / "outputs")
            unknown = is_approved_rss_feed_url("https://unknown.test/rss", output_dir=root / "outputs")

        self.assertTrue(known)
        self.assertFalse(unknown)

    def test_rss_discovery_uses_registry_only_and_enforces_max_entries(self):
        from hermes_external_discovery import add_rss_feed, run_rss_discovery

        xml = """<?xml version="1.0"?>
        <rss><channel>
          <item><title>Replay One</title><link>https://example.test/1</link><description>market replay</description></item>
          <item><title>Replay Two</title><link>https://example.test/2</link><description>execution replay</description></item>
          <item><title>Replay Three</title><link>https://example.test/3</link><description>extra</description></item>
        </channel></rss>"""
        seen_urls: list[str] = []

        def fake_fetch_text(url: str, headers: dict[str, str], timeout: int) -> str:
            seen_urls.append(url)
            return xml

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            add_rss_feed(vault_root=root / "vault", output_dir=root / "outputs", name="Known", url="https://example.test/rss", category="BLOGS")
            summary = run_rss_discovery(vault_root=root / "vault", output_dir=root / "outputs", rss_fetch_text=fake_fetch_text, max_entries_per_feed=2)

        self.assertEqual(seen_urls, ["https://example.test/rss"])
        self.assertEqual(summary["candidate_count"], 2)
        self.assertEqual(summary["provider"], "RSS")

    def test_network_failure_handled_safely(self):
        from hermes_external_discovery import add_rss_feed, run_rss_discovery

        def failing_fetch_text(url: str, headers: dict[str, str], timeout: int) -> str:
            raise OSError("network failure SECRET_VALUE")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            add_rss_feed(vault_root=root / "vault", output_dir=root / "outputs", name="Known", url="https://example.test/rss", category="BLOGS")
            summary = run_rss_discovery(vault_root=root / "vault", output_dir=root / "outputs", rss_fetch_text=failing_fetch_text)

        self.assertEqual(summary["status"], "SAFE_NETWORK_UNAVAILABLE")
        self.assertEqual(summary["candidate_count"], 0)
        self.assertNotIn("SECRET_VALUE", json.dumps(summary))

    def test_candidates_remain_unverified(self):
        from hermes_external_discovery import add_rss_feed, run_rss_discovery

        xml = """<?xml version="1.0"?>
        <rss><channel>
          <item><title>Queue Priority Note</title><link>https://example.test/1</link><description>fill quality</description></item>
        </channel></rss>"""

        def fake_fetch_text(url: str, headers: dict[str, str], timeout: int) -> str:
            return xml

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            add_rss_feed(vault_root=root / "vault", output_dir=root / "outputs", name="Known", url="https://example.test/rss", category="BLOGS")
            summary = run_rss_discovery(vault_root=root / "vault", output_dir=root / "outputs", rss_fetch_text=fake_fetch_text)
            note = Path(summary["candidates"][0]["note_path"]).read_text(encoding="utf-8")

        self.assertIn("status: DRAFT", note)
        self.assertIn("truth_status: unverified", note)
        self.assertIn("trust_status: CANDIDATE_SOURCE", note)
        self.assertIn("operator_review: required", note)
        self.assertIn("discovery_provider: RSS", note)

    def test_no_protected_runtime_scan_or_secrets(self):
        import hermes_external_discovery

        source = Path(hermes_external_discovery.__file__).read_text(encoding="utf-8")

        self.assertNotIn("Polymarket-Adaptive-Quant-Engine-v.1", source)
        self.assertNotIn("SOURCE_PROJECT", source)
        self.assertNotIn("GITHUB_TOKEN", source)
        self.assertNotIn("Authorization", source)


if __name__ == "__main__":
    unittest.main()
