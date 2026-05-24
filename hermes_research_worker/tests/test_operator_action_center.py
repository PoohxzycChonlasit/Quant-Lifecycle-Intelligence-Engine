"""Tests for operator_action_center.py — Phase 59H."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from operator_action_center import (
    ACTION_MAP,
    CHANNEL_NAMES,
    PRIORITY_ORDER,
    build_action_queue,
    build_escalation_actions,
    build_operator_actions,
    get_channel_action,
    operator_action_status_check,
    run_operator_action_center,
)


# ---------------------------------------------------------------------------
# TestConstants
# ---------------------------------------------------------------------------

class TestConstants(unittest.TestCase):
    def test_action_map_has_all_channels(self):
        expected = {
            "ontology-pressure", "compression", "external-queue",
            "graph-health", "decision-memory", "memory-decay",
            "executable-reality",
        }
        self.assertEqual(set(ACTION_MAP.keys()), expected)

    def test_each_channel_has_critical_high_warning(self):
        for cid, states in ACTION_MAP.items():
            with self.subTest(channel=cid):
                self.assertIn("CRITICAL", states)
                self.assertIn("HIGH", states)
                self.assertIn("WARNING", states)

    def test_each_action_has_required_fields(self):
        required = {"action", "detail", "priority", "runbook", "eta"}
        for cid, states in ACTION_MAP.items():
            for state, spec in states.items():
                with self.subTest(channel=cid, state=state):
                    self.assertTrue(required.issubset(spec.keys()))

    def test_priority_values_are_valid(self):
        valid = {"CRITICAL", "HIGH", "WARNING"}
        for cid, states in ACTION_MAP.items():
            for state, spec in states.items():
                with self.subTest(channel=cid, state=state):
                    self.assertIn(spec["priority"], valid)

    def test_priority_order_values_ordered(self):
        self.assertLess(PRIORITY_ORDER["CRITICAL"], PRIORITY_ORDER["HIGH"])
        self.assertLess(PRIORITY_ORDER["HIGH"], PRIORITY_ORDER["WARNING"])
        self.assertLess(PRIORITY_ORDER["WARNING"], PRIORITY_ORDER["INFO"])

    def test_channel_names_covers_action_map(self):
        for cid in ACTION_MAP:
            self.assertIn(cid, CHANNEL_NAMES)

    def test_executable_reality_critical_says_signal_mode(self):
        spec = ACTION_MAP["executable-reality"]["CRITICAL"]
        self.assertIn("SIGNAL_MODE", spec["action"])

    def test_ontology_pressure_critical_says_pause_bridge(self):
        spec = ACTION_MAP["ontology-pressure"]["CRITICAL"]
        self.assertIn("Pause", spec["action"])

    def test_external_queue_critical_says_halt_ingestion(self):
        spec = ACTION_MAP["external-queue"]["CRITICAL"]
        self.assertIn("Halt", spec["action"])

    def test_compression_critical_says_review_duplicates(self):
        spec = ACTION_MAP["compression"]["CRITICAL"]
        self.assertIn("duplicate", spec["action"].lower())


# ---------------------------------------------------------------------------
# TestGetChannelAction
# ---------------------------------------------------------------------------

class TestGetChannelAction(unittest.TestCase):
    def test_known_channel_critical(self):
        action = get_channel_action("ontology-pressure", "CRITICAL")
        self.assertIsNotNone(action)
        self.assertEqual(action["priority"], "CRITICAL")

    def test_known_channel_high(self):
        action = get_channel_action("compression", "HIGH")
        self.assertIsNotNone(action)
        self.assertEqual(action["priority"], "HIGH")

    def test_known_channel_warning(self):
        action = get_channel_action("graph-health", "WARNING")
        self.assertIsNotNone(action)
        self.assertEqual(action["priority"], "WARNING")

    def test_normal_state_returns_none(self):
        self.assertIsNone(get_channel_action("compression", "NORMAL"))

    def test_unknown_state_returns_none(self):
        self.assertIsNone(get_channel_action("compression", "UNKNOWN"))

    def test_unknown_channel_returns_none(self):
        self.assertIsNone(get_channel_action("nonexistent-channel", "CRITICAL"))

    def test_high_fragmentation_normalizes_to_high(self):
        action = get_channel_action("compression", "HIGH_FRAGMENTATION")
        self.assertIsNotNone(action)
        self.assertEqual(action["priority"], "HIGH")

    def test_ok_normalizes_to_normal(self):
        self.assertIsNone(get_channel_action("compression", "OK"))

    def test_decision_memory_warning(self):
        action = get_channel_action("decision-memory", "WARNING")
        self.assertIsNotNone(action)
        self.assertIn("review", action["action"].lower())

    def test_executable_reality_all_states(self):
        for state in ("CRITICAL", "HIGH", "WARNING"):
            with self.subTest(state=state):
                action = get_channel_action("executable-reality", state)
                self.assertIsNotNone(action)


# ---------------------------------------------------------------------------
# TestBuildOperatorActions
# ---------------------------------------------------------------------------

class TestBuildOperatorActions(unittest.TestCase):
    def _states(self, **kwargs):
        defaults = {
            "ontology-pressure": "NORMAL",
            "compression": "NORMAL",
            "external-queue": "NORMAL",
            "graph-health": "NORMAL",
            "decision-memory": "NORMAL",
            "memory-decay": "NORMAL",
            "executable-reality": "NORMAL",
        }
        defaults.update(kwargs)
        return defaults

    def test_all_normal_returns_empty(self):
        actions = build_operator_actions(self._states())
        self.assertEqual(actions, {})

    def test_critical_channel_produces_action(self):
        actions = build_operator_actions(
            self._states(**{"ontology-pressure": "CRITICAL"})
        )
        self.assertIn("ontology-pressure", actions)
        self.assertEqual(actions["ontology-pressure"]["priority"], "CRITICAL")

    def test_action_has_channel_name(self):
        actions = build_operator_actions(
            self._states(**{"compression": "HIGH"})
        )
        self.assertEqual(actions["compression"]["channel_name"], "Compression")

    def test_action_has_state_field(self):
        actions = build_operator_actions(
            self._states(**{"graph-health": "WARNING"})
        )
        self.assertEqual(actions["graph-health"]["state"], "WARNING")

    def test_unknown_state_excluded(self):
        actions = build_operator_actions(
            self._states(**{"memory-decay": "UNKNOWN"})
        )
        self.assertNotIn("memory-decay", actions)

    def test_multiple_critical_channels(self):
        actions = build_operator_actions(
            self._states(**{
                "ontology-pressure": "CRITICAL",
                "compression": "CRITICAL",
                "external-queue": "CRITICAL",
            })
        )
        self.assertEqual(len(actions), 3)

    def test_high_fragmentation_mapped(self):
        actions = build_operator_actions(
            self._states(**{"compression": "HIGH_FRAGMENTATION"})
        )
        self.assertIn("compression", actions)
        self.assertEqual(actions["compression"]["state"], "HIGH")

    def test_action_text_present(self):
        actions = build_operator_actions(
            self._states(**{"external-queue": "CRITICAL"})
        )
        self.assertTrue(len(actions["external-queue"]["action"]) > 5)

    def test_runbook_present(self):
        actions = build_operator_actions(
            self._states(**{"decision-memory": "WARNING"})
        )
        self.assertIn("RUNBOOKS.md", actions["decision-memory"]["runbook"])

    def test_eta_present(self):
        actions = build_operator_actions(
            self._states(**{"graph-health": "WARNING"})
        )
        self.assertTrue(len(actions["graph-health"]["eta"]) > 0)


# ---------------------------------------------------------------------------
# TestBuildActionQueue
# ---------------------------------------------------------------------------

class TestBuildActionQueue(unittest.TestCase):
    def _make_actions(self, specs):
        return {
            cid: {
                "channel_id": cid,
                "channel_name": CHANNEL_NAMES.get(cid, cid),
                "state": state,
                "action": f"Action for {cid}",
                "priority": prio,
                "runbook": f"RUNBOOKS.md#{cid}",
                "eta": "1 hr",
            }
            for cid, state, prio in specs
        }

    def test_empty_actions_returns_empty_queue(self):
        self.assertEqual(build_action_queue({}), [])

    def test_normal_priority_excluded(self):
        actions = self._make_actions([("ontology-pressure", "NORMAL", "INFO")])
        queue = build_action_queue(actions)
        self.assertEqual(queue, [])

    def test_critical_before_high_before_warning(self):
        actions = self._make_actions([
            ("compression", "WARNING", "WARNING"),
            ("graph-health", "HIGH", "HIGH"),
            ("ontology-pressure", "CRITICAL", "CRITICAL"),
        ])
        queue = build_action_queue(actions)
        priorities = [q["priority"] for q in queue]
        self.assertEqual(priorities[0], "CRITICAL")
        self.assertEqual(priorities[1], "HIGH")
        self.assertEqual(priorities[2], "WARNING")

    def test_queue_item_has_required_fields(self):
        actions = self._make_actions([("compression", "CRITICAL", "CRITICAL")])
        queue = build_action_queue(actions)
        self.assertEqual(len(queue), 1)
        item = queue[0]
        for field in ("channel_id", "channel_name", "state", "action", "priority", "runbook", "eta"):
            with self.subTest(field=field):
                self.assertIn(field, item)

    def test_multiple_critical_all_included(self):
        actions = self._make_actions([
            ("ontology-pressure", "CRITICAL", "CRITICAL"),
            ("compression", "CRITICAL", "CRITICAL"),
            ("external-queue", "CRITICAL", "CRITICAL"),
        ])
        queue = build_action_queue(actions)
        self.assertEqual(len(queue), 3)
        for item in queue:
            self.assertEqual(item["priority"], "CRITICAL")

    def test_mixed_returns_sorted(self):
        actions = self._make_actions([
            ("external-queue", "CRITICAL", "CRITICAL"),
            ("decision-memory", "WARNING", "WARNING"),
            ("graph-health", "HIGH", "HIGH"),
        ])
        queue = build_action_queue(actions)
        priorities = [q["priority"] for q in queue]
        self.assertEqual(priorities, sorted(priorities, key=lambda p: PRIORITY_ORDER[p]))


# ---------------------------------------------------------------------------
# TestBuildEscalationActions
# ---------------------------------------------------------------------------

class TestBuildEscalationActions(unittest.TestCase):
    def _make_actions(self, specs):
        return {
            cid: {
                "channel_id": cid,
                "channel_name": CHANNEL_NAMES.get(cid, cid),
                "state": state,
                "action": f"Action for {cid}",
                "priority": prio,
                "runbook": f"RUNBOOKS.md#{cid}",
                "eta": "1 hr",
            }
            for cid, state, prio in specs
        }

    def test_empty_actions_no_escalations(self):
        self.assertEqual(build_escalation_actions({}), [])

    def test_only_critical_escalated(self):
        actions = self._make_actions([
            ("compression", "CRITICAL", "CRITICAL"),
            ("graph-health", "WARNING", "WARNING"),
        ])
        esc = build_escalation_actions(actions)
        self.assertEqual(len(esc), 1)
        self.assertEqual(esc[0]["channel_id"], "compression")

    def test_escalation_has_escalation_required_true(self):
        actions = self._make_actions([("ontology-pressure", "CRITICAL", "CRITICAL")])
        esc = build_escalation_actions(actions)
        self.assertTrue(esc[0]["escalation_required"])

    def test_high_not_escalated(self):
        actions = self._make_actions([("external-queue", "HIGH", "HIGH")])
        esc = build_escalation_actions(actions)
        self.assertEqual(esc, [])

    def test_multiple_critical_all_escalated(self):
        actions = self._make_actions([
            ("ontology-pressure", "CRITICAL", "CRITICAL"),
            ("compression", "CRITICAL", "CRITICAL"),
            ("external-queue", "CRITICAL", "CRITICAL"),
        ])
        esc = build_escalation_actions(actions)
        self.assertEqual(len(esc), 3)

    def test_escalation_sorted_by_channel_id(self):
        actions = self._make_actions([
            ("ontology-pressure", "CRITICAL", "CRITICAL"),
            ("compression", "CRITICAL", "CRITICAL"),
        ])
        esc = build_escalation_actions(actions)
        ids = [e["channel_id"] for e in esc]
        self.assertEqual(ids, sorted(ids))


# ---------------------------------------------------------------------------
# TestRunOperatorActionCenter
# ---------------------------------------------------------------------------

class TestRunOperatorActionCenter(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._out = Path(self._tmp.name) / "operator_actions"
        self._base = Path(self._tmp.name) / "outputs"
        # Create minimal governance output files to produce CRITICAL states
        self._setup_outputs()

    def tearDown(self):
        self._tmp.cleanup()

    def _write_json(self, path: Path, data: dict) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(__import__("json").dumps(data), encoding="utf-8")

    def _setup_outputs(self):
        # Ontology pressure → CRITICAL
        self._write_json(
            self._base / "ontology_pressure" / "ontology_pressure_status.json",
            {"overall_health": "CRITICAL", "generated_at": "2026-05-24T10:00:00Z"},
        )
        # Compression → CRITICAL
        self._write_json(
            self._base / "compression" / "compression_status.json",
            {"compression_state": "CRITICAL", "generated_at": "2026-05-24T10:00:00Z"},
        )
        # External queue → CRITICAL
        self._write_json(
            self._base / "external_compression" / "external_dedup_status.json",
            {"risk_state": "CRITICAL", "generated_at": "2026-05-24T10:00:00Z"},
        )
        # Graph health → WARNING
        self._write_json(
            self._base / "graph_repair" / "graph_repair_status.json",
            {"graph_health": "WARNING", "generated_at": "2026-05-24T10:00:00Z"},
        )
        # Decision memory → WARNING (1 attention record)
        self._write_json(
            self._base / "decision_memory" / "decision_memory_status.json",
            {"records_needing_operator_attention": 1, "generated_at": "2026-05-24T10:00:00Z"},
        )
        # Memory decay → NORMAL
        self._write_json(
            self._base / "memory_decay" / "memory_decay_status.json",
            {"overall_health": "NORMAL", "generated_at": "2026-05-24T10:00:00Z"},
        )

    def test_returns_dict(self):
        result = run_operator_action_center(self._out, self._base)
        self.assertIsInstance(result, dict)

    def test_overall_state_is_critical(self):
        result = run_operator_action_center(self._out, self._base)
        self.assertEqual(result["overall_state"], "CRITICAL")

    def test_critical_actions_gte_3(self):
        result = run_operator_action_center(self._out, self._base)
        self.assertGreaterEqual(result["critical_actions"], 3)

    def test_action_queue_sorted_critical_first(self):
        result = run_operator_action_center(self._out, self._base)
        queue = result["action_queue"]
        self.assertTrue(len(queue) > 0)
        self.assertEqual(queue[0]["priority"], "CRITICAL")

    def test_action_queue_contains_ontology_pressure(self):
        result = run_operator_action_center(self._out, self._base)
        ids = [q["channel_id"] for q in result["action_queue"]]
        self.assertIn("ontology-pressure", ids)

    def test_escalation_actions_present(self):
        result = run_operator_action_center(self._out, self._base)
        self.assertTrue(len(result["escalation_actions"]) >= 3)
        for esc in result["escalation_actions"]:
            self.assertTrue(esc["escalation_required"])

    def test_safety_block_all_false(self):
        result = run_operator_action_center(self._out, self._base)
        safety = result["safety"]
        self.assertFalse(safety["runtime_modified"])
        self.assertFalse(safety["trading_modified"])
        self.assertFalse(safety["vault_mutated"])

    def test_operator_actions_json_written(self):
        run_operator_action_center(self._out, self._base)
        self.assertTrue((self._out / "operator_actions.json").exists())

    def test_action_queue_json_written(self):
        run_operator_action_center(self._out, self._base)
        self.assertTrue((self._out / "action_queue.json").exists())

    def test_escalation_actions_json_written(self):
        run_operator_action_center(self._out, self._base)
        self.assertTrue((self._out / "escalation_actions.json").exists())

    def test_action_queue_json_content(self):
        run_operator_action_center(self._out, self._base)
        data = json.loads((self._out / "action_queue.json").read_text(encoding="utf-8"))
        self.assertIn("action_queue", data)
        self.assertIn("total_actions", data)
        self.assertIn("critical_actions", data)

    def test_escalation_json_has_escalation_required(self):
        run_operator_action_center(self._out, self._base)
        data = json.loads(
            (self._out / "escalation_actions.json").read_text(encoding="utf-8")
        )
        self.assertIn("escalation_required", data)
        self.assertTrue(data["escalation_required"])

    def test_all_normal_no_escalation(self):
        base = Path(self._tmp.name) / "outputs_normal"
        for channel_path, field, value in [
            ("ontology_pressure/ontology_pressure_status.json", "overall_health", "NORMAL"),
            ("compression/compression_status.json", "compression_state", "NORMAL"),
            ("external_compression/external_dedup_status.json", "risk_state", "NORMAL"),
            ("graph_repair/graph_repair_status.json", "graph_health", "NORMAL"),
            ("memory_decay/memory_decay_status.json", "overall_health", "NORMAL"),
        ]:
            self._write_json(base / channel_path, {field: value})
        self._write_json(
            base / "decision_memory/decision_memory_status.json",
            {"records_needing_operator_attention": 0},
        )
        out = Path(self._tmp.name) / "operator_actions_normal"
        result = run_operator_action_center(out, base)
        self.assertEqual(result["total_actions"], 0)
        self.assertEqual(result["escalation_actions"], [])

    def test_missing_outputs_treated_as_unknown(self):
        empty_base = Path(self._tmp.name) / "outputs_empty"
        empty_out = Path(self._tmp.name) / "operator_actions_empty"
        result = run_operator_action_center(empty_out, empty_base)
        self.assertIsInstance(result, dict)
        self.assertEqual(result["escalation_actions"], [])

    def test_executable_reality_critical_action_present(self):
        result = run_operator_action_center(self._out, self._base)
        ids = [q["channel_id"] for q in result["action_queue"]]
        self.assertIn("executable-reality", ids)


# ---------------------------------------------------------------------------
# TestOperatorActionStatusCheck
# ---------------------------------------------------------------------------

class TestOperatorActionStatusCheck(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._out = Path(self._tmp.name) / "operator_actions"

    def tearDown(self):
        self._tmp.cleanup()

    def test_not_run_when_no_files(self):
        result = operator_action_status_check(self._out)
        self.assertEqual(result["status"], "NOT_RUN")

    def test_not_run_total_actions_zero(self):
        result = operator_action_status_check(self._out)
        self.assertEqual(result["total_actions"], 0)

    def test_not_run_action_queue_empty(self):
        result = operator_action_status_check(self._out)
        self.assertEqual(result["action_queue"], [])

    def test_not_run_safety_block_clean(self):
        result = operator_action_status_check(self._out)
        self.assertFalse(result["safety"]["runtime_modified"])

    def test_ready_when_queue_file_exists(self):
        self._out.mkdir(parents=True, exist_ok=True)
        (self._out / "action_queue.json").write_text(
            json.dumps({
                "generated_at": "2026-05-24T10:00:00Z",
                "total_actions": 3,
                "critical_actions": 2,
                "high_actions": 1,
                "warning_actions": 0,
                "action_queue": [
                    {
                        "channel_id": "ontology-pressure",
                        "channel_name": "Ontology Pressure",
                        "state": "CRITICAL",
                        "action": "Pause bridge generation",
                        "priority": "CRITICAL",
                        "runbook": "RUNBOOKS.md#ontology-pressure-critical",
                        "eta": "30 min",
                    }
                ],
            }),
            encoding="utf-8",
        )
        (self._out / "escalation_actions.json").write_text(
            json.dumps({"escalation_required": True, "escalation_count": 1, "escalation_actions": []}),
            encoding="utf-8",
        )
        result = operator_action_status_check(self._out)
        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["total_actions"], 3)
        self.assertEqual(result["critical_actions"], 2)
        self.assertTrue(result["escalation_required"])


if __name__ == "__main__":
    unittest.main()
