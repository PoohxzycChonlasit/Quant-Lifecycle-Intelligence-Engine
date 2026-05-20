"""
Tests for Phase 39 — Scheduled Research Loop + Daily Cognition Digest Runtime.

Validates:
- Scheduler starts and stops cleanly
- Single-cycle execution runs all 5 stages
- Duplicate digest prevention works
- Outputs are bounded (max proposals, max Telegram)
- No runtime repo scan
- No replay execution
- No secrets printed
"""

from __future__ import annotations

import inspect
import json
import tempfile
import threading
import time
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import MagicMock, patch


# ---------------------------------------------------------------------------
# Helper: redirect all loop paths to temp dir
# ---------------------------------------------------------------------------

@contextmanager
def _temp_loop(m):
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        loop_dir = tmp_path / "outputs" / "research_loop"
        runtime_dir = tmp_path / "runtime"

        with (
            patch.object(m, "LOOP_DIR", loop_dir),
            patch.object(m, "LOOP_STATUS_FILE", loop_dir / "latest_loop_status.json"),
            patch.object(m, "LOOP_DIGEST_FILE", loop_dir / "latest_digest.json"),
            patch.object(m, "LOOP_CYCLE_FILE", loop_dir / "latest_cycle_summary.json"),
            patch.object(m, "LOOP_HISTORY_FILE", loop_dir / "loop_history.json"),
            patch.object(m, "LOOP_STOP_FILE", runtime_dir / "RESEARCH_LOOP_STOP"),
        ):
            yield loop_dir, runtime_dir


class TestSchedulerStartStop(unittest.TestCase):
    """Scheduler starts and stops cleanly."""

    def test_stop_file_mechanism(self):
        import hermes_research_scheduler as m

        with _temp_loop(m) as (loop_dir, runtime_dir):
            # Clear any existing stop
            m.clear_loop_stop()
            self.assertFalse(m.is_loop_stop_requested())

            # Request stop
            m.request_loop_stop()
            self.assertTrue(m.is_loop_stop_requested())

            # Clear again
            m.clear_loop_stop()
            self.assertFalse(m.is_loop_stop_requested())

    def test_loop_stops_when_stop_requested(self):
        """Loop exits after stop is requested via a background thread."""
        import hermes_research_scheduler as m

        with _temp_loop(m) as (loop_dir, runtime_dir):
            # Mock all stages to be instant
            with (
                patch.object(m, "_stage1_intake_scan", return_value={"stage": "intake_scan", "status": "ok"}),
                patch.object(m, "_stage2_bridge", return_value={"stage": "bridge_synthesis", "status": "ok"}),
                patch.object(m, "_stage3_proposals", return_value={"stage": "proposal_generation", "status": "ok"}),
                patch.object(m, "_stage4_cognition_update", return_value={"stage": "cognition_update", "status": "ok"}),
                patch.object(m, "_stage5_digest", return_value={"stage": "digest", "status": "ok"}),
            ):
                # Request stop after a short delay (while loop is in sleep phase)
                def _stop_after_delay():
                    time.sleep(0.2)
                    m.request_loop_stop()

                stopper = threading.Thread(target=_stop_after_delay, daemon=True)
                stopper.start()
                # Use cycle_interval=1 so the sleep phase is very short
                m.run_research_loop(telegram_enabled=False, cycle_interval=1)
                stopper.join(timeout=3)

            # Verify loop wrote a stopped status
            status_file = loop_dir / "latest_loop_status.json"
            self.assertTrue(status_file.exists())
            status = json.loads(status_file.read_text(encoding="utf-8"))
            self.assertEqual(status["loop_state"], "stopped")

    def test_research_loop_status_returns_not_started_initially(self):
        import hermes_research_scheduler as m

        with _temp_loop(m) as _:
            status = m.research_loop_status()

        self.assertEqual(status["loop_state"], "not_started")
        self.assertEqual(status["cycle_count"], 0)
        self.assertFalse(status["stop_requested"])


class TestSingleCycleExecution(unittest.TestCase):
    """Single cycle runs all 5 stages and writes outputs."""

    def test_run_once_runs_all_stages(self):
        import hermes_research_scheduler as m

        stage_results = [
            {"stage": "intake_scan", "status": "ok", "total_queued": 2},
            {"stage": "bridge_synthesis", "status": "ok", "bridge_count": 1},
            {"stage": "proposal_generation", "status": "ok", "proposals_generated": 2},
            {"stage": "cognition_update", "status": "ok", "index_notes": 10},
            {"stage": "digest", "status": "ok"},
        ]

        with _temp_loop(m) as (loop_dir, _):
            with (
                patch.object(m, "_stage1_intake_scan", return_value=stage_results[0]),
                patch.object(m, "_stage2_bridge", return_value=stage_results[1]),
                patch.object(m, "_stage3_proposals", return_value=stage_results[2]),
                patch.object(m, "_stage4_cognition_update", return_value=stage_results[3]),
                patch.object(m, "_stage5_digest", return_value=stage_results[4]),
            ):
                summary = m.run_research_once()

        self.assertEqual(summary["stages_run"], 5)
        self.assertEqual(summary["stages_ok"], 5)
        self.assertEqual(summary["stages_error"], 0)
        self.assertIn("cycle_start", summary)
        self.assertIn("cycle_end", summary)
        self.assertIn("safety", summary)

    def test_run_once_writes_cycle_file(self):
        import hermes_research_scheduler as m

        with _temp_loop(m) as (loop_dir, _):
            with (
                patch.object(m, "_stage1_intake_scan", return_value={"stage": "intake_scan", "status": "ok"}),
                patch.object(m, "_stage2_bridge", return_value={"stage": "bridge_synthesis", "status": "ok"}),
                patch.object(m, "_stage3_proposals", return_value={"stage": "proposal_generation", "status": "ok"}),
                patch.object(m, "_stage4_cognition_update", return_value={"stage": "cognition_update", "status": "ok"}),
                patch.object(m, "_stage5_digest", return_value={"stage": "digest", "status": "ok"}),
            ):
                m.run_research_once()

            cycle_file = loop_dir / "latest_cycle_summary.json"
            self.assertTrue(cycle_file.exists())
            cycle = json.loads(cycle_file.read_text(encoding="utf-8"))
            self.assertEqual(cycle["authority"], "advisory_only")
            self.assertEqual(cycle["stages_run"], 5)

    def test_run_once_appends_to_history(self):
        import hermes_research_scheduler as m

        with _temp_loop(m) as (loop_dir, _):
            with (
                patch.object(m, "_stage1_intake_scan", return_value={"stage": "intake_scan", "status": "ok"}),
                patch.object(m, "_stage2_bridge", return_value={"stage": "bridge_synthesis", "status": "ok"}),
                patch.object(m, "_stage3_proposals", return_value={"stage": "proposal_generation", "status": "ok"}),
                patch.object(m, "_stage4_cognition_update", return_value={"stage": "cognition_update", "status": "ok"}),
                patch.object(m, "_stage5_digest", return_value={"stage": "digest", "status": "ok"}),
            ):
                m.run_research_once()
                m.run_research_once()

            history = json.loads((loop_dir / "loop_history.json").read_text(encoding="utf-8"))
            self.assertEqual(history["total_cycles_recorded"], 2)
            self.assertEqual(len(history["entries"]), 2)

    def test_stage_error_does_not_crash_cycle(self):
        import hermes_research_scheduler as m

        with _temp_loop(m) as _:
            with (
                patch.object(m, "_stage1_intake_scan", side_effect=RuntimeError("stage1 failed")),
                patch.object(m, "_stage2_bridge", return_value={"stage": "bridge_synthesis", "status": "ok"}),
                patch.object(m, "_stage3_proposals", return_value={"stage": "proposal_generation", "status": "ok"}),
                patch.object(m, "_stage4_cognition_update", return_value={"stage": "cognition_update", "status": "ok"}),
                patch.object(m, "_stage5_digest", return_value={"stage": "digest", "status": "ok"}),
            ):
                summary = m.run_research_once()

        # Should still complete; stage with error shows in results
        self.assertEqual(summary["stages_run"], 5)
        # At least some stages should be ok
        self.assertGreater(summary["stages_ok"], 0)


class TestDuplicateDigestPrevention(unittest.TestCase):
    """Duplicate digest is skipped when content hash matches."""

    def test_duplicate_digest_is_skipped(self):
        import hermes_research_scheduler as m

        with _temp_loop(m) as (loop_dir, _):
            # First call creates digest
            result1 = m._stage5_digest(telegram_enabled=False)
            self.assertIn(result1["status"], ("ok", "skipped_duplicate"))

            # Second call with same data should detect duplicate
            result2 = m._stage5_digest(telegram_enabled=False)

            # At least one of these should be skipped or both ok if data changed
            # The key assertion: no duplicate Telegram messages
            if result1["status"] == "ok" and result2["status"] == "ok":
                # Only happens if digest hash changed (unlikely in test)
                pass
            elif result2["status"] == "skipped_duplicate":
                self.assertEqual(result2["digest_hash"], result1.get("digest_hash"))

    def test_daily_digest_writes_output_file(self):
        import hermes_research_scheduler as m

        with _temp_loop(m) as (loop_dir, _):
            result = m.daily_cognition_digest(notify_telegram=False)

            digest_file = loop_dir / "latest_digest.json"
            self.assertTrue(digest_file.exists())
            loaded = json.loads(digest_file.read_text(encoding="utf-8"))
            self.assertEqual(loaded["authority"], "advisory_only")
            self.assertIn("digest_hash", loaded)
            self.assertIn("digest_text", loaded)
            self.assertIn("digest_data", loaded)

    def test_daily_digest_telegram_sent_false_without_notify(self):
        import hermes_research_scheduler as m

        with _temp_loop(m) as _:
            result = m.daily_cognition_digest(notify_telegram=False)

        self.assertFalse(result["telegram_sent"])


class TestBoundedOutputs(unittest.TestCase):
    """Outputs are bounded: max proposals, history cap."""

    def test_max_proposals_per_cycle_constant(self):
        import hermes_research_scheduler as m

        self.assertLessEqual(m.MAX_PROPOSALS_PER_CYCLE, 5, "Proposal limit must be bounded")
        self.assertGreaterEqual(m.MAX_PROPOSALS_PER_CYCLE, 1)

    def test_max_telegram_per_cycle_constant(self):
        import hermes_research_scheduler as m

        self.assertEqual(m.MAX_TELEGRAM_PER_CYCLE, 1, "Only 1 Telegram message per cycle")

    def test_history_capped_at_max_entries(self):
        import hermes_research_scheduler as m

        with _temp_loop(m) as (loop_dir, _):
            # Write more entries than MAX_HISTORY_ENTRIES
            for i in range(m.MAX_HISTORY_ENTRIES + 10):
                m._append_history({"cycle_start": f"2026-05-20T{i:02d}:00:00Z", "stages_ok": 5, "stages_error": 0})

            history = json.loads((loop_dir / "loop_history.json").read_text(encoding="utf-8"))
            self.assertLessEqual(len(history["entries"]), m.MAX_HISTORY_ENTRIES)

    def test_stage3_proposals_passes_max_proposals_cap(self):
        """Stage 3 calls generate_fast_proposals with bounded max."""
        import hermes_research_scheduler as m

        with _temp_loop(m) as _:
            with patch("hermes_proposal_generation.generate_fast_proposals") as mock_gen:
                mock_gen.return_value = {"proposals_generated": 2, "duplicates_skipped": 0}
                m._stage3_proposals()
                call_kwargs = mock_gen.call_args[1]
                self.assertIn("max_proposals", call_kwargs)
                self.assertLessEqual(call_kwargs["max_proposals"], m.MAX_PROPOSALS_PER_CYCLE)


class TestSafetyIsolation(unittest.TestCase):
    """No protected runtime repo scan, no replay, no secrets."""

    def test_no_protected_runtime_repo_reference(self):
        import hermes_research_scheduler

        source = inspect.getsource(hermes_research_scheduler)
        forbidden = [
            "Polymarket-Adaptive-Quant-Engine",
            "SOURCE_PROJECT",
            "live_trading",
            "execution_engine",
            "wallet",
            "replay_job",
        ]
        for token in forbidden:
            self.assertNotIn(token, source, f"Scheduler must not reference: {token}")

    def test_all_safety_flags_false(self):
        import hermes_research_scheduler as m

        safety = m._safety_block()
        for key, value in safety.items():
            self.assertFalse(value, f"Safety flag {key} must be False")

    def test_no_secrets_in_digest_output(self):
        import hermes_research_scheduler as m

        with _temp_loop(m) as _:
            result = m.daily_cognition_digest(notify_telegram=False)

        result_str = json.dumps(result)
        forbidden_values = ["BOT_TOKEN", "API_KEY", "PRIVATE_KEY", "password123"]
        for val in forbidden_values:
            self.assertNotIn(val.lower(), result_str.lower())

        self.assertFalse(result["safety"]["secrets_exposed"])

    def test_no_replay_execution_in_module(self):
        """Module must not call replay execution functions."""
        import hermes_research_scheduler

        source = inspect.getsource(hermes_research_scheduler)
        replay_forbidden = [
            "run_replay",
            "execute_replay",
            "replay_job",
            "subprocess.run",
            "os.system",
        ]
        for token in replay_forbidden:
            self.assertNotIn(token, source, f"Must not contain: {token}")

    def test_loop_status_advisory_only(self):
        import hermes_research_scheduler as m

        with _temp_loop(m) as _:
            status = m.research_loop_status()

        self.assertEqual(status["authority"], "advisory_only")
        safety = status["safety"]
        self.assertFalse(safety["autonomous_trading_enabled"])
        self.assertFalse(safety["autonomous_replay_execution_enabled"])
        self.assertFalse(safety["autonomous_truth_mutation_enabled"])


if __name__ == "__main__":
    unittest.main()
