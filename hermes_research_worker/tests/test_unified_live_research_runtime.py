"""Tests for Phase 47 unified live runtime + research loop integration."""

from __future__ import annotations

import inspect
import unittest
from pathlib import Path
from unittest.mock import patch


class UnifiedLiveResearchRuntimeTests(unittest.TestCase):
    def test_live_runtime_defaults_include_research_loop_at_900_seconds(self):
        import hermes_live_runtime as live

        signature = inspect.signature(live.run_live_runtime)

        self.assertIn("research_loop_enabled", signature.parameters)
        self.assertIn("research_cycle_interval", signature.parameters)
        self.assertTrue(signature.parameters["research_loop_enabled"].default)
        self.assertEqual(signature.parameters["research_cycle_interval"].default, 900)

    def test_disable_research_loop_prevents_launch(self):
        import hermes_live_runtime as live

        decision = live._research_loop_start_decision(
            research_loop_enabled=False,
            existing_status={"loop_state": "not_started", "stop_requested": False},
        )

        self.assertFalse(decision["start"])
        self.assertEqual(decision["reason"], "disabled")

    def test_duplicate_loop_prevention_uses_existing_running_status(self):
        import hermes_live_runtime as live

        decision = live._research_loop_start_decision(
            research_loop_enabled=True,
            existing_status={"loop_state": "running", "stop_requested": False},
        )

        self.assertFalse(decision["start"])
        self.assertEqual(decision["reason"], "already_running")

    def test_research_cycle_interval_and_telegram_are_passed_to_loop_thread(self):
        import hermes_live_runtime as live

        calls: list[dict] = []

        def fake_loop(*, telegram_enabled: bool, cycle_interval: int) -> None:
            calls.append({
                "telegram_enabled": telegram_enabled,
                "cycle_interval": cycle_interval,
            })

        with patch.object(live, "run_research_loop", side_effect=fake_loop), patch.object(live, "clear_loop_stop"):
            thread = live._make_research_loop_thread(
                telegram=True,
                cycle_interval=300,
            )
            thread.start()
            thread.join(timeout=3)

        self.assertEqual(calls, [{"telegram_enabled": True, "cycle_interval": 300}])

    def test_web_thread_receives_stop_event_for_graceful_shutdown(self):
        import threading
        import hermes_live_runtime as live

        calls: list[dict] = []
        stop_event = threading.Event()

        def fake_web_dashboard(*, port: int, stop_event: threading.Event | None = None) -> None:
            calls.append({"port": port, "stop_event": stop_event})

        with patch.object(live, "run_web_dashboard", side_effect=fake_web_dashboard):
            thread = live._make_web_thread(port=9999, stop_event=stop_event)
            thread.start()
            thread.join(timeout=3)

        self.assertEqual(calls, [{"port": 9999, "stop_event": stop_event}])

    def test_live_console_reconfigures_redirected_stream_to_utf8(self):
        import hermes_live_runtime as live

        class FakeStdout:
            encoding = "cp1252"

            def __init__(self):
                self.reconfigure_kwargs = None

            def reconfigure(self, **kwargs):
                self.reconfigure_kwargs = kwargs

        fake = FakeStdout()
        with patch("sys.stdout", fake):
            live._make_console()

        self.assertEqual(fake.reconfigure_kwargs["encoding"], "utf-8")
        self.assertEqual(fake.reconfigure_kwargs["errors"], "replace")

    def test_worker_cmd_live_passes_research_loop_options(self):
        import hermes_worker

        with patch.object(hermes_worker, "run_live_runtime") as run_live:
            hermes_worker.cmd_live(
                telegram=True,
                headless=True,
                research_cycle_interval=300,
                disable_research_loop=True,
            )

        kwargs = run_live.call_args.kwargs
        self.assertFalse(kwargs["research_loop_enabled"])
        self.assertEqual(kwargs["research_cycle_interval"], 300)
        self.assertTrue(kwargs["telegram"])

    def test_dashboard_api_includes_research_loop_status(self):
        import hermes_web_dashboard as dashboard

        fake_loop_status = {
            "loop_state": "running",
            "cycle_interval_seconds": 300,
            "cycle_count": 2,
            "last_cycle_at": "2026-05-20T00:00:00+00:00",
            "last_digest_at": "2026-05-20T00:10:00+00:00",
            "last_digest_hash": "abc123",
            "stop_requested": False,
        }

        with (
            patch.object(dashboard, "runtime_status", return_value={"loop_status": "running", "recent_events": []}),
            patch.object(dashboard, "build_cognition_status", return_value={}),
            patch.object(dashboard, "research_loop_status", return_value=fake_loop_status),
        ):
            status = dashboard._build_api_status()

        self.assertEqual(status["research_loop"]["loop_state"], "running")
        self.assertEqual(status["research_loop"]["cycle_interval_seconds"], 300)
        self.assertEqual(status["research_loop"]["last_digest_at"], "2026-05-20T00:10:00+00:00")

    def test_no_runtime_repo_scan_or_replay_execution_hooks_added(self):
        root = Path(__file__).resolve().parents[1]
        for name in ["hermes_live_runtime.py", "hermes_research_scheduler.py", "hermes_web_dashboard.py"]:
            source = (root / name).read_text(encoding="utf-8")
            self.assertNotIn("SOURCE_PROJECT", source)
            self.assertNotIn("run_replay", source)


if __name__ == "__main__":
    unittest.main()
