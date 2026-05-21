"""Tests for Phase 51C controlled GitHub/RSS discovery adapters."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path


class ExternalDiscoveryRealProviderTests(unittest.TestCase):
    def test_github_provider_builds_safe_query_url_with_limit(self):
        from hermes_external_discovery import GitHubDiscoveryProvider

        provider = GitHubDiscoveryProvider(max_results=3, timeout_seconds=4)
        url = provider.build_search_url("market replay")

        self.assertIn("https://api.github.com/search/repositories", url)
        self.assertIn("q=market+replay", url)
        self.assertIn("per_page=3", url)
        self.assertEqual(provider.headers["User-Agent"], "Hermes-Research-Discovery/1.0")
        self.assertEqual(provider.timeout_seconds, 4)

    def test_github_provider_respects_max_results(self):
        from hermes_external_discovery import GitHubDiscoveryProvider

        def fake_fetch_json(url: str, headers: dict[str, str], timeout: int) -> dict:
            return {
                "items": [
                    {"full_name": "a/replay", "html_url": "https://github.com/a/replay", "description": "market replay"},
                    {"full_name": "b/replay", "html_url": "https://github.com/b/replay", "description": "execution replay"},
                    {"full_name": "c/replay", "html_url": "https://github.com/c/replay", "description": "analytics"},
                    {"full_name": "d/replay", "html_url": "https://github.com/d/replay", "description": "extra"},
                ]
            }

        provider = GitHubDiscoveryProvider(max_results=2, fetch_json=fake_fetch_json)
        results = provider.discover([{"query": "market replay", "priority": "P0", "category": "lifecycle"}])

        self.assertEqual(len(results[0].candidates), 2)
        self.assertEqual(results[0].network_status, "OK")
        self.assertEqual(results[0].candidates[0].discovery_provider, "GITHUB")

    def test_rss_provider_requires_approved_feed_list(self):
        from hermes_external_discovery import RSSDiscoveryProvider

        provider = RSSDiscoveryProvider(approved_feed_urls=[])
        results = provider.discover([{"query": "market replay", "priority": "P0", "category": "lifecycle"}])

        self.assertEqual(results[0].network_status, "NO_APPROVED_FEEDS")
        self.assertEqual(results[0].candidates, [])

    def test_rss_provider_respects_max_entries(self):
        from hermes_external_discovery import RSSDiscoveryProvider

        xml = """<?xml version="1.0"?>
        <rss><channel>
          <item><title>Replay One</title><link>https://example.test/1</link><description>market replay</description></item>
          <item><title>Replay Two</title><link>https://example.test/2</link><description>execution replay</description></item>
          <item><title>Replay Three</title><link>https://example.test/3</link><description>extra</description></item>
        </channel></rss>"""

        def fake_fetch_text(url: str, headers: dict[str, str], timeout: int) -> str:
            return xml

        provider = RSSDiscoveryProvider(
            approved_feed_urls=["https://example.test/rss.xml"],
            max_entries_per_feed=2,
            fetch_text=fake_fetch_text,
        )
        results = provider.discover([{"query": "market replay", "priority": "P0", "category": "lifecycle"}])

        self.assertEqual(len(results[0].candidates), 2)
        self.assertEqual(results[0].network_status, "OK")
        self.assertEqual(results[0].candidates[0].discovery_provider, "RSS")

    def test_network_errors_are_safe_network_unavailable(self):
        from hermes_external_discovery import GitHubDiscoveryProvider

        def failing_fetch_json(url: str, headers: dict[str, str], timeout: int) -> dict:
            raise OSError("network down with token secret SHOULD_NOT_PRINT")

        provider = GitHubDiscoveryProvider(fetch_json=failing_fetch_json)
        results = provider.discover([{"query": "market replay", "priority": "P0", "category": "lifecycle"}])

        self.assertEqual(results[0].network_status, "SAFE_NETWORK_UNAVAILABLE")
        self.assertEqual(results[0].candidates, [])
        self.assertNotIn("SHOULD_NOT_PRINT", results[0].error)

    def test_real_candidate_notes_are_draft_unverified_operator_review_required(self):
        from hermes_external_discovery import run_real_discovery
        from hermes_external_watchlist import watchlist_status

        def fake_fetch_json(url: str, headers: dict[str, str], timeout: int) -> dict:
            return {"items": [{"full_name": "a/replay", "html_url": "https://github.com/a/replay", "description": "market replay"}]}

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            watchlist_status(vault_root=root / "vault", output_dir=root / "outputs")
            summary = run_real_discovery(
                vault_root=root / "vault",
                output_dir=root / "outputs",
                provider_name="GITHUB",
                priority="P0",
                github_fetch_json=fake_fetch_json,
            )
            note = Path(summary["candidates"][0]["note_path"]).read_text(encoding="utf-8")

        self.assertIn("status: DRAFT", note)
        self.assertIn("truth_status: unverified", note)
        self.assertIn("trust_status: CANDIDATE_SOURCE", note)
        self.assertIn("confidence: weak_signal", note)
        self.assertIn("operator_review: required", note)
        self.assertIn("discovery_provider: GITHUB", note)
        self.assertIn("no_autonomous_truth_promotion: true", note)

    def test_noise_filter_applies_to_real_provider_candidates(self):
        from hermes_external_discovery import GitHubDiscoveryProvider

        def fake_fetch_json(url: str, headers: dict[str, str], timeout: int) -> dict:
            return {
                "items": [
                    {"full_name": "bad/pump", "html_url": "https://github.com/bad/pump", "description": "100x guaranteed profit"},
                    {"full_name": "good/replay", "html_url": "https://github.com/good/replay", "description": "market replay"},
                ]
            }

        provider = GitHubDiscoveryProvider(max_results=3, fetch_json=fake_fetch_json)
        results = provider.discover([{"query": "market replay", "priority": "P0", "category": "lifecycle"}])

        self.assertEqual(len(results[0].candidates), 1)
        self.assertEqual(results[0].blocked_by_noise_filter, 1)
        self.assertEqual(results[0].candidates[0].title, "good/replay")

    def test_no_x_or_youtube_provider_exists(self):
        import hermes_external_discovery

        self.assertFalse(hasattr(hermes_external_discovery, "XDiscoveryProvider"))
        self.assertFalse(hasattr(hermes_external_discovery, "TwitterDiscoveryProvider"))
        self.assertFalse(hasattr(hermes_external_discovery, "YouTubeDiscoveryProvider"))

    def test_no_protected_runtime_scan_or_secret_output(self):
        import hermes_external_discovery

        source = Path(hermes_external_discovery.__file__).read_text(encoding="utf-8")

        self.assertNotIn("Polymarket-Adaptive-Quant-Engine-v.1", source)
        self.assertNotIn("SOURCE_PROJECT", source)
        self.assertNotIn("Authorization", source)
        self.assertNotIn("GITHUB_TOKEN", source)
        self.assertNotIn("selenium", source.lower())
        self.assertNotIn("playwright", source.lower())

    def test_real_provider_status_output_marks_explicit_only(self):
        from hermes_external_discovery import real_provider_status

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            status = real_provider_status(vault_root=root / "vault", output_dir=root / "outputs")
            output = json.loads((root / "outputs" / "real_provider_status.json").read_text(encoding="utf-8"))

        self.assertEqual(status["github_provider"], "AVAILABLE_EXPLICIT_ONLY")
        self.assertEqual(status["rss_provider"], "AVAILABLE_EXPLICIT_ONLY")
        self.assertFalse(status["autonomous_real_provider_execution_enabled"])
        self.assertFalse(status["x_twitter_scraping_enabled"])
        self.assertFalse(status["youtube_scraping_enabled"])
        self.assertEqual(output["github_provider"], "AVAILABLE_EXPLICIT_ONLY")


if __name__ == "__main__":
    unittest.main()
