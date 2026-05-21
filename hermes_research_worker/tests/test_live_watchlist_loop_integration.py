"""Tests for Phase 51G watchlist discovery bridge integration."""

from __future__ import annotations

import inspect
import unittest
from pathlib import Path
from unittest.mock import patch


class LiveWatchlistLoopIntegrationTests(unittest.TestCase):
    def test_research_once_includes_mock_watchlist_stage_by_default(self):
        import hermes_research_scheduler as scheduler

        with (
            patch.object(scheduler, "_stage1_intake_scan", return_value={"stage": "intake_scan", "status": "ok"}),
            patch.object(scheduler, "_stage_curated_learning_review", return_value={"stage": "curated_learning_review", "status": "ok"}),
            patch.object(scheduler, "_stage_watchlist_discovery_bridge", return_value={
                "stage": "watchlist_discovery_bridge",
                "status": "ok",
                "provider": "MOCK",
                "candidates_discovered": 2,
                "candidates_bridged": 2,
                "proposals_created": 0,
                "real_provider_auto_execution_enabled": False,
            }),
            patch.object(scheduler, "_stage2_bridge", return_value={"stage": "bridge_synthesis", "status": "ok"}),
            patch.object(scheduler, "_stage3_proposals", return_value={"stage": "proposal_generation", "status": "ok"}),
            patch.object(scheduler, "_stage4_cognition_update", return_value={"stage": "cognition_update", "status": "ok"}),
            patch.object(scheduler, "_stage5_digest", return_value={"stage": "digest", "status": "ok"}),
            patch.object(scheduler, "_append_history"),
        ):
            summary = scheduler.run_research_once()

        stages = [item["stage"] for item in summary["stage_results"]]
        self.assertIn("curated_learning_review", stages)
        self.assertIn("watchlist_discovery_bridge", stages)
        watchlist = next(item for item in summary["stage_results"] if item["stage"] == "watchlist_discovery_bridge")
        self.assertEqual(watchlist["provider"], "MOCK")
        self.assertFalse(watchlist["real_provider_auto_execution_enabled"])

    def test_real_provider_is_not_run_automatically(self):
        import hermes_research_scheduler as scheduler

        with (
            patch("hermes_external_discovery.run_mock_discovery", return_value={"provider": "MOCK", "candidate_count": 1}),
            patch("hermes_external_discovery.run_real_discovery") as real_provider,
            patch("hermes_discovery_bridge.build_discovery_bridge", return_value={
                "candidates_bridged": 1,
                "proposals_created_count": 0,
                "duplicates_skipped": 0,
                "noise_blocked_from_proposals": 0,
            }),
        ):
            result = scheduler._stage_watchlist_discovery_bridge(provider="MOCK")

        self.assertEqual(result["provider"], "MOCK")
        real_provider.assert_not_called()
        self.assertFalse(result["real_provider_auto_execution_enabled"])

    def test_create_proposals_flag_is_respected(self):
        import hermes_research_scheduler as scheduler

        with (
            patch("hermes_external_discovery.run_mock_discovery", return_value={"provider": "MOCK", "candidate_count": 1}),
            patch("hermes_discovery_bridge.build_discovery_bridge", return_value={
                "candidates_bridged": 1,
                "proposals_created_count": 1,
                "duplicates_skipped": 0,
                "noise_blocked_from_proposals": 0,
            }) as bridge,
        ):
            result = scheduler._stage_watchlist_discovery_bridge(provider="MOCK", create_proposals=True)

        self.assertEqual(result["proposals_created"], 1)
        self.assertTrue(bridge.call_args.kwargs["create_proposals"])

    def test_live_runtime_signature_exposes_watchlist_loop_options(self):
        import hermes_live_runtime as live

        signature = inspect.signature(live.run_live_runtime)

        self.assertIn("watchlist_loop_enabled", signature.parameters)
        self.assertIn("watchlist_loop_provider", signature.parameters)
        self.assertIn("watchlist_loop_create_proposals", signature.parameters)
        self.assertTrue(signature.parameters["watchlist_loop_enabled"].default)
        self.assertEqual(signature.parameters["watchlist_loop_provider"].default, "MOCK")

    def test_worker_cmd_live_passes_watchlist_loop_options(self):
        import hermes_worker

        with patch.object(hermes_worker, "run_live_runtime") as run_live:
            hermes_worker.cmd_live(
                headless=True,
                enable_watchlist_loop=True,
                watchlist_loop_provider="MOCK",
                watchlist_loop_create_proposals=True,
            )

        kwargs = run_live.call_args.kwargs
        self.assertTrue(kwargs["watchlist_loop_enabled"])
        self.assertEqual(kwargs["watchlist_loop_provider"], "MOCK")
        self.assertTrue(kwargs["watchlist_loop_create_proposals"])

    def test_dashboard_exposes_watchlist_status(self):
        import hermes_web_dashboard as dashboard

        fake_loop_status = {
            "loop_state": "running",
            "watchlist_loop": {
                "enabled": True,
                "provider": "MOCK",
                "last_run_at": "2026-05-21T00:00:00+00:00",
                "candidates_discovered": 3,
                "candidates_bridged": 2,
                "proposals_created": 1,
            },
        }

        with (
            patch.object(dashboard, "runtime_status", return_value={"loop_status": "running", "recent_events": []}),
            patch.object(dashboard, "build_cognition_status", return_value={}),
            patch.object(dashboard, "research_loop_status", return_value=fake_loop_status),
        ):
            status = dashboard._build_api_status()

        self.assertEqual(status["research_loop"]["watchlist_loop"]["provider"], "MOCK")
        self.assertEqual(status["research_loop"]["watchlist_loop"]["candidates_bridged"], 2)

    def test_daily_digest_includes_watchlist_section(self):
        from hermes_telegram_formatter import format_daily_digest_card

        message = format_daily_digest_card({
            "proposals_count": 1,
            "external_queued": 2,
            "contradiction_count": 0,
            "frontier_count": 3,
            "watchlist_discovery": {
                "provider": "MOCK",
                "candidates": 4,
                "bridged": 3,
                "proposals": 1,
            },
        })

        self.assertIn("Watchlist Discovery", message)
        self.assertIn("Provider: MOCK", message)
        self.assertIn("Candidates: 4", message)
        self.assertIn("Bridged: 3", message)
        self.assertIn("Proposals: 1", message)
        self.assertIn("Advisory only", message)

    def test_no_runtime_repo_scan_or_replay_execution_hooks_added(self):
        root = Path(__file__).resolve().parents[1]
        for name in ["hermes_research_scheduler.py", "hermes_live_runtime.py", "hermes_web_dashboard.py"]:
            source = (root / name).read_text(encoding="utf-8")
            self.assertNotIn("SOURCE_PROJECT", source)
            self.assertNotIn("protected_runtime_repo = Path", source)
            self.assertNotIn("run_replay", source)


if __name__ == "__main__":
    unittest.main()
