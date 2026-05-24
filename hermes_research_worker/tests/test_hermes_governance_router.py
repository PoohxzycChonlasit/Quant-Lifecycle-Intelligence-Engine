"""
tests/test_hermes_governance_router.py — Phase 59G tests.

Test vault uses mock engine output JSONs in a temp directory:
  decision_memory/decision_memory_status.json  → 2 pending → WARNING
  memory_decay/memory_decay_status.json        → OK → NORMAL
  ontology_pressure/ontology_pressure_status.json → CRITICAL
  compression/compression_status.json         → CRITICAL
  external_compression/external_dedup_status.json → CRITICAL
  graph_repair/graph_repair_status.json        → WARNING
"""

from __future__ import annotations

import json
import tempfile
import time
import unittest
from pathlib import Path

from hermes_governance_router import (
    GOVERNANCE_CHANNELS,
    PRIORITY_LEVELS,
    PRIORITY_RATE_LIMITS,
    SUPPRESSED_KINDS,
    compute_decision_memory_state,
    compute_executable_reality,
    governance_status_check,
    normalize_state,
    run_governance_check,
    should_suppress_kind,
    state_severity,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def _make_outputs(tmp: Path) -> Path:
    """Create mock engine output files in a temp 'outputs/' directory."""
    base = tmp / "outputs"

    (base / "decision_memory").mkdir(parents=True)
    (base / "decision_memory" / "decision_memory_status.json").write_text(
        json.dumps({
            "generated_at": "2026-05-24T00:00:00Z",
            "total_records": 10,
            "records_needing_operator_attention": 2,
            "pending_review": [],
            "state_counts": {"DRAFT": 2, "ARCHIVED": 8},
        }),
        encoding="utf-8",
    )

    (base / "memory_decay").mkdir(parents=True)
    (base / "memory_decay" / "memory_decay_status.json").write_text(
        json.dumps({
            "generated_at": "2026-05-24T00:00:00Z",
            "overall_health": "OK",
            "avg_decay_score": 72.0,
            "stale_pct": 5.0,
        }),
        encoding="utf-8",
    )

    (base / "ontology_pressure").mkdir(parents=True)
    (base / "ontology_pressure" / "ontology_pressure_status.json").write_text(
        json.dumps({
            "generated_at": "2026-05-24T00:00:00Z",
            "overall_health": "CRITICAL",
            "pressure_states": {},
        }),
        encoding="utf-8",
    )

    (base / "compression").mkdir(parents=True)
    (base / "compression" / "compression_status.json").write_text(
        json.dumps({
            "generated_at": "2026-05-24T00:00:00Z",
            "compression_state": "CRITICAL",
            "total_notes_scanned": 454,
            "duplicate_pair_count": 200,
            "compression_candidate_count": 177,
            "external_repeat_count": 200,
            "cluster_density_avg": 0.0025,
            "safety": {"vault_mutated": False},
        }),
        encoding="utf-8",
    )

    (base / "external_compression").mkdir(parents=True)
    (base / "external_compression" / "external_dedup_status.json").write_text(
        json.dumps({
            "generated_at": "2026-05-24T00:00:00Z",
            "risk_state": "CRITICAL",
            "total_notes_scanned": 344,
            "cluster_count": 35,
            "dup_note_count": 294,
            "dup_note_ratio": 0.855,
            "max_cluster_size": 68,
            "repeated_ingestion_batch_count": 11,
            "url_duplicate_count": 1,
            "near_duplicate_pair_count": 50,
        }),
        encoding="utf-8",
    )

    (base / "graph_repair").mkdir(parents=True)
    (base / "graph_repair" / "graph_repair_status.json").write_text(
        json.dumps({
            "generated_at": "2026-05-24T00:00:00Z",
            "graph_health": "WARNING",
            "total_scanned": 205,
            "orphan_count": 97,
            "orphan_ratio": 0.473,
            "orphan_cluster_count": 1,
            "broken_entity_chain_count": 0,
            "isolated_frontier_count": 0,
            "governance_gap_count": 0,
            "bidirectional_density": 0.027,
        }),
        encoding="utf-8",
    )

    return base


# ---------------------------------------------------------------------------
# TestNormalizeState
# ---------------------------------------------------------------------------

class TestNormalizeState(unittest.TestCase):
    def test_ok_maps_to_normal(self):
        self.assertEqual(normalize_state("OK"), "NORMAL")

    def test_healthy_maps_to_normal(self):
        self.assertEqual(normalize_state("HEALTHY"), "NORMAL")

    def test_high_fragmentation_maps_to_high(self):
        self.assertEqual(normalize_state("HIGH_FRAGMENTATION"), "HIGH")

    def test_critical_unchanged(self):
        self.assertEqual(normalize_state("CRITICAL"), "CRITICAL")

    def test_warning_unchanged(self):
        self.assertEqual(normalize_state("WARNING"), "WARNING")

    def test_case_insensitive(self):
        self.assertEqual(normalize_state("critical"), "CRITICAL")
        self.assertEqual(normalize_state("Ok"), "NORMAL")

    def test_unknown_maps_to_unknown(self):
        self.assertEqual(normalize_state("NOT_RUN"), "UNKNOWN")
        self.assertEqual(normalize_state("ERROR"), "UNKNOWN")

    def test_empty_string_is_unknown(self):
        self.assertEqual(normalize_state(""), "UNKNOWN")


# ---------------------------------------------------------------------------
# TestStateSeverity
# ---------------------------------------------------------------------------

class TestStateSeverity(unittest.TestCase):
    def test_critical_is_highest(self):
        self.assertEqual(state_severity("CRITICAL"), 3)

    def test_high_is_two(self):
        self.assertEqual(state_severity("HIGH"), 2)

    def test_warning_is_one(self):
        self.assertEqual(state_severity("WARNING"), 1)

    def test_normal_is_zero(self):
        self.assertEqual(state_severity("NORMAL"), 0)

    def test_ok_is_zero(self):
        self.assertEqual(state_severity("OK"), 0)

    def test_high_fragmentation_is_two(self):
        self.assertEqual(state_severity("HIGH_FRAGMENTATION"), 2)


# ---------------------------------------------------------------------------
# TestComputeDecisionMemoryState
# ---------------------------------------------------------------------------

class TestComputeDecisionMemoryState(unittest.TestCase):
    def test_zero_attention_is_normal(self):
        self.assertEqual(
            compute_decision_memory_state({"records_needing_operator_attention": 0}),
            "NORMAL",
        )

    def test_one_is_warning(self):
        self.assertEqual(
            compute_decision_memory_state({"records_needing_operator_attention": 1}),
            "WARNING",
        )

    def test_two_is_warning(self):
        self.assertEqual(
            compute_decision_memory_state({"records_needing_operator_attention": 2}),
            "WARNING",
        )

    def test_three_is_high(self):
        self.assertEqual(
            compute_decision_memory_state({"records_needing_operator_attention": 3}),
            "HIGH",
        )

    def test_six_is_critical(self):
        self.assertEqual(
            compute_decision_memory_state({"records_needing_operator_attention": 6}),
            "CRITICAL",
        )

    def test_missing_key_is_normal(self):
        self.assertEqual(compute_decision_memory_state({}), "NORMAL")

    def test_none_value_is_normal(self):
        self.assertEqual(
            compute_decision_memory_state({"records_needing_operator_attention": None}),
            "NORMAL",
        )


# ---------------------------------------------------------------------------
# TestComputeExecutableReality
# ---------------------------------------------------------------------------

class TestComputeExecutableReality(unittest.TestCase):
    def test_all_normal_is_normal(self):
        states = {"a": "NORMAL", "b": "NORMAL", "c": "OK"}
        r = compute_executable_reality(states)
        self.assertEqual(r["overall_state"], "NORMAL")
        self.assertFalse(r["action_required"])

    def test_one_critical_is_critical(self):
        states = {"a": "CRITICAL", "b": "NORMAL"}
        r = compute_executable_reality(states)
        self.assertEqual(r["overall_state"], "CRITICAL")
        self.assertTrue(r["action_required"])

    def test_critical_and_warning_worst_case_wins(self):
        states = {"a": "CRITICAL", "b": "WARNING", "c": "NORMAL"}
        r = compute_executable_reality(states)
        self.assertEqual(r["overall_state"], "CRITICAL")

    def test_high_fragmentation_maps_to_high(self):
        states = {"a": "HIGH_FRAGMENTATION", "b": "NORMAL"}
        r = compute_executable_reality(states)
        self.assertEqual(r["overall_state"], "HIGH")
        self.assertTrue(r["action_required"])

    def test_critical_channels_list_populated(self):
        states = {"comp": "CRITICAL", "ext": "CRITICAL", "graph": "WARNING"}
        r = compute_executable_reality(states)
        self.assertIn("comp", r["critical_channels"])
        self.assertIn("ext", r["critical_channels"])
        self.assertNotIn("graph", r["critical_channels"])

    def test_warning_channels_list_populated(self):
        states = {"comp": "CRITICAL", "graph": "WARNING"}
        r = compute_executable_reality(states)
        self.assertIn("graph", r["warning_channels"])

    def test_channel_count_correct(self):
        states = {"a": "NORMAL", "b": "CRITICAL", "c": "WARNING"}
        r = compute_executable_reality(states)
        self.assertEqual(r["channel_count"], 3)

    def test_safety_block_present(self):
        r = compute_executable_reality({})
        safety = r.get("safety", {})
        for key in ("runtime_modified", "trading_modified", "vault_mutated"):
            self.assertFalse(safety.get(key), key)

    def test_empty_states_is_normal(self):
        r = compute_executable_reality({})
        self.assertEqual(r["overall_state"], "NORMAL")
        self.assertFalse(r["action_required"])


# ---------------------------------------------------------------------------
# TestShouldSuppressKind
# ---------------------------------------------------------------------------

class TestShouldSuppressKind(unittest.TestCase):
    def test_discovery_bridge_suppressed(self):
        self.assertTrue(should_suppress_kind("discovery-bridge"))

    def test_novel_synthesis_suppressed(self):
        self.assertTrue(should_suppress_kind("novel-synthesis"))

    def test_mock_discovery_suppressed(self):
        self.assertTrue(should_suppress_kind("mock-discovery"))

    def test_bridge_synthesis_suppressed(self):
        self.assertTrue(should_suppress_kind("bridge-synthesis"))

    def test_governance_channel_not_suppressed(self):
        self.assertFalse(should_suppress_kind("compression"))
        self.assertFalse(should_suppress_kind("graph-health"))
        self.assertFalse(should_suppress_kind("ontology-pressure"))

    def test_decision_memory_not_suppressed(self):
        self.assertFalse(should_suppress_kind("decision-memory"))


# ---------------------------------------------------------------------------
# TestRunGovernanceCheck
# ---------------------------------------------------------------------------

class TestRunGovernanceCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.base = _make_outputs(self.tmp)
        self.out_dir = self.tmp / "gov_out"

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run(self, now: float | None = None) -> dict:
        return run_governance_check(
            output_dir=self.out_dir,
            outputs_base=self.base,
            now=now,
        )

    def test_returns_dict(self):
        self.assertIsInstance(self._run(), dict)

    def test_channel_results_count(self):
        result = self._run()
        self.assertEqual(len(result["channel_results"]), len(GOVERNANCE_CHANNELS))

    def test_first_run_sends_critical_notifications(self):
        result = self._run()
        # compression, external-queue, ontology-pressure are CRITICAL on first run
        critical_sends = [
            r for r in result["channel_results"]
            if r["current_state"] == "CRITICAL" and r["should_send"]
        ]
        self.assertGreaterEqual(len(critical_sends), 1)

    def test_notifications_to_send_gte_1(self):
        result = self._run()
        self.assertGreaterEqual(result["notifications_to_send"], 1)

    def test_executable_reality_critical(self):
        result = self._run()
        reality = result["executable_reality"]
        self.assertEqual(reality["overall_state"], "CRITICAL")

    def test_safety_block_all_false(self):
        result = self._run()
        safety = result.get("safety", {})
        for key, val in safety.items():
            self.assertFalse(val, f"safety.{key}")

    def test_state_file_written(self):
        self._run()
        self.assertTrue((self.out_dir / "governance_router_state.json").exists())

    def test_notification_log_written(self):
        self._run()
        self.assertTrue((self.out_dir / "governance_notification_log.json").exists())

    def test_second_run_respects_rate_limit_for_critical(self):
        now1 = 1000.0
        self._run(now=now1)
        # 10 seconds later — CRITICAL rate limit is 300s
        result2 = self._run(now=now1 + 10)
        critical_channels = [
            r for r in result2["channel_results"] if r["current_state"] == "CRITICAL"
        ]
        for r in critical_channels:
            # Should be rate-limited on second run 10s later
            self.assertFalse(r["should_send"], f"{r['channel_id']} should be rate-limited")

    def test_critical_notifies_after_rate_limit_expires(self):
        now1 = 1000.0
        self._run(now=now1)
        # After CRITICAL rate limit (300s)
        result2 = self._run(now=now1 + PRIORITY_RATE_LIMITS["CRITICAL"] + 1)
        critical_channels = [
            r for r in result2["channel_results"] if r["current_state"] == "CRITICAL"
        ]
        sends = [r for r in critical_channels if r["should_send"]]
        self.assertGreaterEqual(len(sends), 1)

    def test_suppressed_kinds_in_result(self):
        result = self._run()
        self.assertIn("suppressed_kinds", result)
        self.assertIn("discovery-bridge", result["suppressed_kinds"])

    def test_warning_notifies_on_first_run(self):
        result = self._run()
        warning_channels = [
            r for r in result["channel_results"] if r["current_state"] == "WARNING"
        ]
        sends = [r for r in warning_channels if r["should_send"]]
        self.assertGreaterEqual(len(sends), 1)

    def test_normal_channel_not_sent(self):
        result = self._run()
        normal_channels = [
            r for r in result["channel_results"] if r["current_state"] == "NORMAL"
        ]
        sends = [r for r in normal_channels if r["should_send"]]
        self.assertEqual(len(sends), 0)


# ---------------------------------------------------------------------------
# TestGovernanceStatusCheck
# ---------------------------------------------------------------------------

class TestGovernanceStatusCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.base = _make_outputs(self.tmp)
        self.out_dir = self.tmp / "gov_out"

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_returns_dict(self):
        result = governance_status_check(
            output_dir=self.out_dir, outputs_base=self.base
        )
        self.assertIsInstance(result, dict)

    def test_status_is_ready(self):
        result = governance_status_check(
            output_dir=self.out_dir, outputs_base=self.base
        )
        self.assertEqual(result["status"], "READY")

    def test_channel_states_populated(self):
        result = governance_status_check(
            output_dir=self.out_dir, outputs_base=self.base
        )
        channel_ids = {c["id"] for c in GOVERNANCE_CHANNELS}
        for cid in channel_ids:
            self.assertIn(cid, result["channel_states"])

    def test_executable_reality_state_critical(self):
        result = governance_status_check(
            output_dir=self.out_dir, outputs_base=self.base
        )
        self.assertEqual(result["executable_reality_state"], "CRITICAL")

    def test_action_required_true(self):
        result = governance_status_check(
            output_dir=self.out_dir, outputs_base=self.base
        )
        self.assertTrue(result["action_required"])

    def test_suppressed_kinds_present(self):
        result = governance_status_check(
            output_dir=self.out_dir, outputs_base=self.base
        )
        self.assertIn("discovery-bridge", result["suppressed_kinds"])

    def test_does_not_write_state_file(self):
        governance_status_check(output_dir=self.out_dir, outputs_base=self.base)
        # status_check should NOT write the router state file
        self.assertFalse(
            (self.out_dir / "governance_router_state.json").exists()
        )

    def test_missing_output_files_returns_unknown(self):
        empty = self.tmp / "empty_outputs"
        empty.mkdir()
        result = governance_status_check(
            output_dir=self.out_dir, outputs_base=empty
        )
        for cid, state in result["channel_states"].items():
            self.assertEqual(state, "UNKNOWN", f"{cid} should be UNKNOWN")


# ---------------------------------------------------------------------------
# TestStateChangeTriggers
# ---------------------------------------------------------------------------

class TestStateChangeTriggers(unittest.TestCase):
    """Test notification trigger rules with crafted state transitions."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.base = _make_outputs(self.tmp)
        self.out_dir = self.tmp / "gov_out"

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run(self, now: float) -> dict:
        return run_governance_check(
            output_dir=self.out_dir, outputs_base=self.base, now=now
        )

    def test_critical_recovery_notifies(self):
        now1 = 1000.0
        r1 = self._run(now=now1)
        # Find a CRITICAL channel
        crit = [r for r in r1["channel_results"] if r["current_state"] == "CRITICAL"]
        if not crit:
            self.skipTest("No CRITICAL channel in fixture")

        # Change compression to WARNING (simulate recovery)
        comp_path = self.base / "compression" / "compression_status.json"
        data = json.loads(comp_path.read_text(encoding="utf-8"))
        data["compression_state"] = "WARNING"
        comp_path.write_text(json.dumps(data), encoding="utf-8")

        # Run again — should notify recovery
        r2 = self._run(now=now1 + 60)
        comp_result = next(
            (r for r in r2["channel_results"] if r["channel_id"] == "compression"), None
        )
        self.assertIsNotNone(comp_result)
        self.assertTrue(
            comp_result["should_send"],
            f"Expected recovery notification, got reason={comp_result['reason']}",
        )
        self.assertIn("RECOVERY", comp_result["reason"])

    def test_normal_to_critical_escalation_notifies(self):
        # Start with all normal
        norm_path = self.base / "compression" / "compression_status.json"
        data = json.loads(norm_path.read_text(encoding="utf-8"))
        data["compression_state"] = "NORMAL"
        norm_path.write_text(json.dumps(data), encoding="utf-8")

        r1 = self._run(now=1000.0)
        # Compression was NORMAL so should NOT have sent
        comp_r1 = next(
            r for r in r1["channel_results"] if r["channel_id"] == "compression"
        )
        self.assertFalse(comp_r1["should_send"])

        # Escalate to CRITICAL
        data["compression_state"] = "CRITICAL"
        norm_path.write_text(json.dumps(data), encoding="utf-8")

        r2 = self._run(now=1001.0)
        comp_r2 = next(
            r for r in r2["channel_results"] if r["channel_id"] == "compression"
        )
        self.assertTrue(comp_r2["should_send"])
        self.assertEqual(comp_r2["reason"], "STATE_CHANGE_TO_CRITICAL")

    def test_warning_no_change_suppressed(self):
        # Set graph_health to WARNING and run twice
        graph_path = self.base / "graph_repair" / "graph_repair_status.json"
        data = json.loads(graph_path.read_text(encoding="utf-8"))
        data["graph_health"] = "WARNING"
        graph_path.write_text(json.dumps(data), encoding="utf-8")

        now1 = 1000.0
        r1 = self._run(now=now1)
        graph_r1 = next(
            r for r in r1["channel_results"] if r["channel_id"] == "graph-health"
        )
        # First run: should send (state change from UNKNOWN → WARNING)
        self.assertTrue(graph_r1["should_send"])

        # Second run, 1s later — same WARNING state
        r2 = self._run(now=now1 + 1)
        graph_r2 = next(
            r for r in r2["channel_results"] if r["channel_id"] == "graph-health"
        )
        self.assertFalse(graph_r2["should_send"])
        self.assertEqual(graph_r2["reason"], "WARNING_NO_CHANGE")


# ---------------------------------------------------------------------------
# TestConstants
# ---------------------------------------------------------------------------

class TestConstants(unittest.TestCase):
    def test_priority_levels(self):
        self.assertEqual(PRIORITY_LEVELS, ("CRITICAL", "HIGH", "WARNING", "INFO"))

    def test_suppressed_kinds_contains_discovery_bridge(self):
        self.assertIn("discovery-bridge", SUPPRESSED_KINDS)

    def test_suppressed_kinds_contains_novel_synthesis(self):
        self.assertIn("novel-synthesis", SUPPRESSED_KINDS)

    def test_suppressed_kinds_contains_mock_discovery(self):
        self.assertIn("mock-discovery", SUPPRESSED_KINDS)

    def test_priority_rate_limits_critical_lt_high(self):
        self.assertLess(
            PRIORITY_RATE_LIMITS["CRITICAL"], PRIORITY_RATE_LIMITS["HIGH"]
        )

    def test_priority_rate_limits_high_lt_warning(self):
        self.assertLess(
            PRIORITY_RATE_LIMITS["HIGH"], PRIORITY_RATE_LIMITS["WARNING"]
        )

    def test_governance_channels_has_six(self):
        self.assertEqual(len(GOVERNANCE_CHANNELS), 6)

    def test_governance_channels_have_required_fields(self):
        for ch in GOVERNANCE_CHANNELS:
            self.assertIn("id", ch)
            self.assertIn("name", ch)
            self.assertIn("output_path", ch)

    def test_all_expected_channels_present(self):
        ids = {c["id"] for c in GOVERNANCE_CHANNELS}
        for expected in (
            "decision-memory", "memory-decay", "ontology-pressure",
            "compression", "external-queue", "graph-health",
        ):
            self.assertIn(expected, ids)


if __name__ == "__main__":
    unittest.main()
