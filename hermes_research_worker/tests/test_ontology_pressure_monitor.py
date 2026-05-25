"""
Tests for ontology_pressure_monitor.py — Phase 59D.

All tests use temporary directories. No live vault or outputs modified.
No runtime, replay, entity creation, or ontology expansion.
"""

from __future__ import annotations

import json
import time
import unittest
from pathlib import Path
import tempfile
import os


# ---------------------------------------------------------------------------
# Test helpers
# ---------------------------------------------------------------------------

def _build_minimal_vault(tmp: Path) -> dict:
    """Build a minimal vault structure for testing."""
    vault = tmp / "vault"

    # 17_CANONICAL_ENTITIES — 3 entities
    ent = vault / "17_CANONICAL_ENTITIES"
    ent.mkdir(parents=True)
    for name in ("ENTITY_EV_BLINDNESS", "ENTITY_CONTINUITY_DRIFT", "ENTITY_LIFECYCLE_FRACTURE"):
        (ent / f"{name}.md").write_text(f"# {name}\n\nContent.", encoding="utf-8")

    # 05_ACTIVE_FRONTIERS — 2 FRONTIER_ files
    front = vault / "05_ACTIVE_FRONTIERS"
    front.mkdir(parents=True)
    for name in ("FRONTIER_CONTINUITY_GAPS", "FRONTIER_EV_BLINDNESS"):
        (front / f"{name}.md").write_text(f"# {name}\n\nFrontier content.", encoding="utf-8")

    # 50_EXTERNAL_RESEARCH — 10 notes (below queue warn threshold)
    ext = vault / "50_EXTERNAL_RESEARCH"
    ext.mkdir(parents=True)
    for i in range(10):
        (ext / f"ext_{i:03d}.md").write_text(f"# External {i}\n", encoding="utf-8")

    # 57_DECISION_MEMORY — 5 DM records
    dm = vault / "57_DECISION_MEMORY" / "ACCEPTED"
    dm.mkdir(parents=True)
    for i in range(5):
        (dm / f"DM-TEST-{i:03d}.md").write_text(f"# DM {i}\n\nstate: ACCEPTED\n", encoding="utf-8")

    # 12_CONTRADICTIONS — 1 note
    contra = vault / "12_CONTRADICTIONS"
    contra.mkdir(parents=True)
    (contra / "CONTRA_001.md").write_text("# Contradiction 1\n", encoding="utf-8")

    # 18_COGNITION_PROPOSALS — 3 proposals
    prop = vault / "18_COGNITION_PROPOSALS"
    prop.mkdir(parents=True)
    for i in range(3):
        (prop / f"PROP_{i:03d}.md").write_text(f"# Proposal {i}\n", encoding="utf-8")

    # 19_FRONTIER_PRESSURE — 2 notes
    fp = vault / "19_FRONTIER_PRESSURE"
    fp.mkdir(parents=True)
    for i in range(2):
        (fp / f"FP_{i:03d}.md").write_text(f"# FP {i}\n", encoding="utf-8")

    return {"vault": vault, "entity_count": 3, "frontier_count": 2, "ext_queue_size": 10, "decision_volume": 5}


def _build_graph_summary(tmp: Path, orphan_ratio: float = 0.3) -> Path:
    """Write a minimal graph_link_summary.json for testing."""
    total = 100
    orphans = int(total * orphan_ratio)
    data = {
        "generated_at": "2026-05-23T00:00:00Z",
        "graph_density": 1.0 - orphan_ratio,
        "linked_notes": total - orphans,
        "orphan_notes": orphans,
        "total_notes_scanned": total,
        "total_entity_links": 200,
        "total_frontier_links": 150,
    }
    path = tmp / "graph_link_summary.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# TestPressureStateAssignment
# ---------------------------------------------------------------------------

class TestPressureStateAssignment(unittest.TestCase):
    def setUp(self):
        from ontology_pressure_monitor import assign_pressure_state
        self.assign = assign_pressure_state

    def test_normal_below_warn(self):
        self.assertEqual(self.assign(5, 10, 20, 30), "NORMAL")

    def test_warning_at_warn(self):
        self.assertEqual(self.assign(10, 10, 20, 30), "WARNING")

    def test_warning_just_below_high(self):
        self.assertEqual(self.assign(19.9, 10, 20, 30), "WARNING")

    def test_high_at_high_threshold(self):
        self.assertEqual(self.assign(20, 10, 20, 30), "HIGH")

    def test_high_just_below_critical(self):
        self.assertEqual(self.assign(29.9, 10, 20, 30), "HIGH")

    def test_critical_at_threshold(self):
        self.assertEqual(self.assign(30, 10, 20, 30), "CRITICAL")

    def test_critical_above(self):
        self.assertEqual(self.assign(100, 10, 20, 30), "CRITICAL")

    def test_zero_is_normal(self):
        self.assertEqual(self.assign(0, 10, 20, 30), "NORMAL")

    def test_float_values(self):
        self.assertEqual(self.assign(0.45, 0.40, 0.50, 0.60), "WARNING")

    def test_float_high(self):
        self.assertEqual(self.assign(0.55, 0.40, 0.50, 0.60), "HIGH")

    def test_float_critical(self):
        self.assertEqual(self.assign(0.65, 0.40, 0.50, 0.60), "CRITICAL")


# ---------------------------------------------------------------------------
# TestPressureSeverity
# ---------------------------------------------------------------------------

class TestPressureSeverity(unittest.TestCase):
    def setUp(self):
        from ontology_pressure_monitor import pressure_state_severity, max_pressure_state
        self.severity = pressure_state_severity
        self.max_state = max_pressure_state

    def test_normal_is_zero(self):
        self.assertEqual(self.severity("NORMAL"), 0)

    def test_warning_is_one(self):
        self.assertEqual(self.severity("WARNING"), 1)

    def test_high_is_two(self):
        self.assertEqual(self.severity("HIGH"), 2)

    def test_critical_is_three(self):
        self.assertEqual(self.severity("CRITICAL"), 3)

    def test_unknown_is_zero(self):
        self.assertEqual(self.severity("UNKNOWN"), 0)

    def test_max_normal_normal(self):
        self.assertEqual(self.max_state("NORMAL", "NORMAL"), "NORMAL")

    def test_max_picks_critical(self):
        self.assertEqual(self.max_state("NORMAL", "WARNING", "CRITICAL", "HIGH"), "CRITICAL")

    def test_max_picks_high(self):
        self.assertEqual(self.max_state("NORMAL", "HIGH", "WARNING"), "HIGH")

    def test_max_empty(self):
        self.assertEqual(self.max_state(), "NORMAL")

    def test_ordering_is_correct(self):
        states = ["NORMAL", "WARNING", "HIGH", "CRITICAL"]
        for i in range(len(states) - 1):
            self.assertLess(self.severity(states[i]), self.severity(states[i + 1]))


# ---------------------------------------------------------------------------
# TestVaultMetricCollection
# ---------------------------------------------------------------------------

class TestVaultMetricCollection(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        info = _build_minimal_vault(self.tmp)
        self.vault = info["vault"]
        self.expected = info

    def test_collect_returns_note_count(self):
        from ontology_pressure_monitor import collect_vault_metrics
        m = collect_vault_metrics(self.vault)
        self.assertGreater(m["note_count"], 0)

    def test_entity_count_correct(self):
        from ontology_pressure_monitor import collect_vault_metrics
        m = collect_vault_metrics(self.vault)
        self.assertEqual(m["entity_count"], self.expected["entity_count"])

    def test_entity_names_are_strings(self):
        from ontology_pressure_monitor import collect_vault_metrics
        m = collect_vault_metrics(self.vault)
        for name in m["entity_names"]:
            self.assertIsInstance(name, str)

    def test_frontier_count_correct(self):
        from ontology_pressure_monitor import collect_vault_metrics
        m = collect_vault_metrics(self.vault)
        self.assertEqual(m["frontier_count"], self.expected["frontier_count"])

    def test_external_queue_size_correct(self):
        from ontology_pressure_monitor import collect_vault_metrics
        m = collect_vault_metrics(self.vault)
        self.assertEqual(m["external_queue_size"], self.expected["ext_queue_size"])

    def test_decision_volume_correct(self):
        from ontology_pressure_monitor import collect_vault_metrics
        m = collect_vault_metrics(self.vault)
        self.assertEqual(m["decision_volume"], self.expected["decision_volume"])

    def test_contradiction_volume_positive(self):
        from ontology_pressure_monitor import collect_vault_metrics
        m = collect_vault_metrics(self.vault)
        self.assertGreaterEqual(m["contradiction_volume"], 1)

    def test_active_folder_count_positive(self):
        from ontology_pressure_monitor import collect_vault_metrics
        m = collect_vault_metrics(self.vault)
        self.assertGreater(m["active_folder_count"], 0)

    def test_queue_size_equals_ext_queue(self):
        from ontology_pressure_monitor import collect_vault_metrics
        m = collect_vault_metrics(self.vault)
        self.assertEqual(m["queue_size"], m["external_queue_size"])

    def test_missing_entity_folder_returns_zero(self):
        import shutil
        from ontology_pressure_monitor import collect_vault_metrics
        ent_path = self.vault / "17_CANONICAL_ENTITIES"
        shutil.rmtree(ent_path)
        m = collect_vault_metrics(self.vault)
        self.assertEqual(m["entity_count"], 0)
        self.assertEqual(m["entity_names"], [])

    def test_missing_frontier_folder_returns_zero(self):
        import shutil
        from ontology_pressure_monitor import collect_vault_metrics
        shutil.rmtree(self.vault / "05_ACTIVE_FRONTIERS")
        m = collect_vault_metrics(self.vault)
        self.assertEqual(m["frontier_count"], 0)

    def test_graph_metrics_unavailable_when_no_file(self):
        from ontology_pressure_monitor import collect_vault_metrics
        m = collect_vault_metrics(self.vault, graph_path=self.tmp / "nonexistent.json")
        self.assertIsNone(m["orphan_ratio"])
        self.assertIsNone(m["graph_density"])

    def test_graph_metrics_loaded_when_present(self):
        from ontology_pressure_monitor import collect_vault_metrics
        gpath = _build_graph_summary(self.tmp, orphan_ratio=0.3)
        m = collect_vault_metrics(self.vault, graph_path=gpath)
        self.assertIsNotNone(m["orphan_ratio"])
        self.assertAlmostEqual(m["orphan_ratio"], 0.3, places=1)


# ---------------------------------------------------------------------------
# TestPressureBreakdown
# ---------------------------------------------------------------------------

class TestPressureBreakdown(unittest.TestCase):
    def _make_metrics(self, **overrides):
        base = {
            "note_count": 100,
            "entity_count": 5,
            "frontier_count": 2,
            "external_queue_size": 50,
            "decision_volume": 20,
            "orphan_ratio": None,
        }
        base.update(overrides)
        return base

    def test_all_seven_dimensions_present(self):
        from ontology_pressure_monitor import compute_pressure_breakdown
        bd = compute_pressure_breakdown(self._make_metrics())
        expected_keys = {
            "ENTITY_CAPACITY", "ENTITY_MEMORY_DEBT", "ENTITY_PRESSURE",
            "FRONTIER_PRESSURE", "QUEUE_PRESSURE", "GRAPH_PRESSURE",
            "EXTERNAL_RESEARCH_PRESSURE",
        }
        self.assertEqual(set(bd.keys()), expected_keys)

    def test_each_dimension_has_state(self):
        from ontology_pressure_monitor import compute_pressure_breakdown, PRESSURE_STATES
        bd = compute_pressure_breakdown(self._make_metrics())
        for key, val in bd.items():
            self.assertIn(val["state"], PRESSURE_STATES, f"{key} state invalid")

    def test_each_dimension_has_value(self):
        from ontology_pressure_monitor import compute_pressure_breakdown
        bd = compute_pressure_breakdown(self._make_metrics())
        for key, val in bd.items():
            self.assertIn("value", val, f"{key} missing value")

    def test_each_dimension_has_thresholds(self):
        from ontology_pressure_monitor import compute_pressure_breakdown
        bd = compute_pressure_breakdown(self._make_metrics())
        for key, val in bd.items():
            self.assertIn("thresholds", val, f"{key} missing thresholds")

    def test_entity_capacity_low_is_normal(self):
        from ontology_pressure_monitor import compute_pressure_breakdown
        bd = compute_pressure_breakdown(self._make_metrics(entity_count=3))
        self.assertEqual(bd["ENTITY_CAPACITY"]["state"], "NORMAL")

    def test_entity_capacity_high_is_critical(self):
        from ontology_pressure_monitor import compute_pressure_breakdown
        bd = compute_pressure_breakdown(self._make_metrics(entity_count=60))
        self.assertEqual(bd["ENTITY_CAPACITY"]["state"], "CRITICAL")

    def test_memory_debt_low_is_normal(self):
        from ontology_pressure_monitor import compute_pressure_breakdown
        bd = compute_pressure_breakdown(self._make_metrics(note_count=100))
        self.assertEqual(bd["ENTITY_MEMORY_DEBT"]["state"], "NORMAL")

    def test_memory_debt_high_is_critical(self):
        from ontology_pressure_monitor import compute_pressure_breakdown
        bd = compute_pressure_breakdown(self._make_metrics(note_count=900))
        self.assertEqual(bd["ENTITY_MEMORY_DEBT"]["state"], "CRITICAL")

    def test_queue_pressure_high_triggers_warning(self):
        from ontology_pressure_monitor import compute_pressure_breakdown
        bd = compute_pressure_breakdown(self._make_metrics(external_queue_size=200))
        self.assertIn(bd["QUEUE_PRESSURE"]["state"], ("WARNING", "HIGH", "CRITICAL"))

    def test_graph_pressure_normal_when_no_orphan_ratio(self):
        from ontology_pressure_monitor import compute_pressure_breakdown
        bd = compute_pressure_breakdown(self._make_metrics(orphan_ratio=None))
        self.assertEqual(bd["GRAPH_PRESSURE"]["state"], "NORMAL")

    def test_graph_pressure_critical_with_high_orphan_ratio(self):
        from ontology_pressure_monitor import compute_pressure_breakdown
        bd = compute_pressure_breakdown(self._make_metrics(orphan_ratio=0.65))
        self.assertEqual(bd["GRAPH_PRESSURE"]["state"], "CRITICAL")

    def test_graph_pressure_warning_with_moderate_orphan_ratio(self):
        from ontology_pressure_monitor import compute_pressure_breakdown
        bd = compute_pressure_breakdown(self._make_metrics(orphan_ratio=0.42))
        self.assertEqual(bd["GRAPH_PRESSURE"]["state"], "WARNING")

    def test_external_research_pct_computed(self):
        from ontology_pressure_monitor import compute_pressure_breakdown
        bd = compute_pressure_breakdown(self._make_metrics(note_count=100, external_queue_size=30))
        self.assertEqual(bd["EXTERNAL_RESEARCH_PRESSURE"]["value"], 0.3)

    def test_capacity_pct_nonnegative(self):
        from ontology_pressure_monitor import compute_pressure_breakdown
        bd = compute_pressure_breakdown(self._make_metrics())
        for key, val in bd.items():
            self.assertGreaterEqual(val["capacity_pct"], 0, f"{key} pct negative")

    def test_entity_pressure_uses_decision_volume(self):
        from ontology_pressure_monitor import compute_pressure_breakdown
        bd_low = compute_pressure_breakdown(self._make_metrics(decision_volume=10))
        bd_high = compute_pressure_breakdown(self._make_metrics(decision_volume=110))
        self.assertLess(
            bd_low["ENTITY_PRESSURE"]["capacity_pct"],
            bd_high["ENTITY_PRESSURE"]["capacity_pct"],
        )


# ---------------------------------------------------------------------------
# TestBuildOntologyPressureStatus
# ---------------------------------------------------------------------------

class TestBuildOntologyPressureStatus(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        info = _build_minimal_vault(self.tmp)
        self.vault = info["vault"]
        self.out_dir = self.tmp / "outputs"

    def test_returns_dict_with_overall_health(self):
        from ontology_pressure_monitor import build_ontology_pressure_status, PRESSURE_STATES
        r = build_ontology_pressure_status(self.out_dir, self.vault)
        self.assertIn(r["overall_health"], PRESSURE_STATES)

    def test_writes_five_output_files(self):
        from ontology_pressure_monitor import build_ontology_pressure_status
        build_ontology_pressure_status(self.out_dir, self.vault)
        expected = [
            "ontology_pressure_status.json",
            "entity_capacity.json",
            "memory_debt.json",
            "pressure_breakdown.json",
            "growth_pressure.json",
        ]
        for fname in expected:
            self.assertTrue((self.out_dir / fname).exists(), f"Missing {fname}")

    def test_all_outputs_valid_json(self):
        from ontology_pressure_monitor import build_ontology_pressure_status
        build_ontology_pressure_status(self.out_dir, self.vault)
        for fpath in self.out_dir.glob("*.json"):
            try:
                json.loads(fpath.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                self.fail(f"Invalid JSON: {fpath.name}")

    def test_status_has_generated_at_iso(self):
        from ontology_pressure_monitor import build_ontology_pressure_status
        r = build_ontology_pressure_status(self.out_dir, self.vault)
        ts = r.get("generated_at", "")
        self.assertRegex(ts, r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")

    def test_safety_flags_all_false(self):
        from ontology_pressure_monitor import build_ontology_pressure_status
        r = build_ontology_pressure_status(self.out_dir, self.vault)
        for key, val in r["safety"].items():
            self.assertFalse(val, f"Safety flag {key} is True")

    def test_pressure_states_has_seven_keys(self):
        from ontology_pressure_monitor import build_ontology_pressure_status
        r = build_ontology_pressure_status(self.out_dir, self.vault)
        self.assertEqual(len(r["pressure_states"]), 7)

    def test_tracked_metrics_present(self):
        from ontology_pressure_monitor import build_ontology_pressure_status
        r = build_ontology_pressure_status(self.out_dir, self.vault)
        for key in ("note_count", "entity_count", "frontier_count", "queue_size", "decision_volume"):
            self.assertIn(key, r["tracked_metrics"])

    def test_entity_capacity_json_has_names(self):
        from ontology_pressure_monitor import build_ontology_pressure_status
        build_ontology_pressure_status(self.out_dir, self.vault)
        ec = json.loads((self.out_dir / "entity_capacity.json").read_text())
        self.assertIn("entity_names", ec)
        self.assertIsInstance(ec["entity_names"], list)

    def test_memory_debt_json_has_note_count(self):
        from ontology_pressure_monitor import build_ontology_pressure_status
        build_ontology_pressure_status(self.out_dir, self.vault)
        md = json.loads((self.out_dir / "memory_debt.json").read_text())
        self.assertIn("note_count", md)
        self.assertGreater(md["note_count"], 0)

    def test_pressure_breakdown_has_all_dimensions(self):
        from ontology_pressure_monitor import build_ontology_pressure_status
        build_ontology_pressure_status(self.out_dir, self.vault)
        pb = json.loads((self.out_dir / "pressure_breakdown.json").read_text())
        breakdown = pb.get("breakdown", {})
        self.assertEqual(len(breakdown), 7)

    def test_growth_pressure_json_has_label(self):
        from ontology_pressure_monitor import build_ontology_pressure_status, PRESSURE_STATES
        build_ontology_pressure_status(self.out_dir, self.vault)
        gp = json.loads((self.out_dir / "growth_pressure.json").read_text())
        self.assertIn(gp.get("growth_pressure_label"), PRESSURE_STATES)

    def test_no_vault_mutations(self):
        from ontology_pressure_monitor import build_ontology_pressure_status
        before = set(p.name for p in self.vault.rglob("*.md"))
        build_ontology_pressure_status(self.out_dir, self.vault)
        after = set(p.name for p in self.vault.rglob("*.md"))
        self.assertEqual(before, after)

    def test_overall_health_valid_state(self):
        from ontology_pressure_monitor import build_ontology_pressure_status, PRESSURE_STATES
        r = build_ontology_pressure_status(self.out_dir, self.vault)
        self.assertIn(r["overall_health"], PRESSURE_STATES)

    def test_overall_health_critical_on_large_queue(self):
        from ontology_pressure_monitor import build_ontology_pressure_status
        # Add 400 notes to external queue to trigger CRITICAL
        ext = self.vault / "50_EXTERNAL_RESEARCH"
        for i in range(400):
            (ext / f"mass_{i:04d}.md").write_text(f"# Mass {i}\n", encoding="utf-8")
        r = build_ontology_pressure_status(self.out_dir, self.vault)
        self.assertEqual(r["pressure_states"]["QUEUE_PRESSURE"], "CRITICAL")


# ---------------------------------------------------------------------------
# TestReadOnlyChecks
# ---------------------------------------------------------------------------

class TestReadOnlyChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.out_dir = self.tmp / "outputs"

    def test_ontology_pressure_check_not_run(self):
        from ontology_pressure_monitor import ontology_pressure_check
        r = ontology_pressure_check(self.out_dir)
        self.assertEqual(r["status"], "NOT_RUN")

    def test_entity_capacity_check_not_run(self):
        from ontology_pressure_monitor import entity_capacity_check
        r = entity_capacity_check(self.out_dir)
        self.assertEqual(r["status"], "NOT_RUN")

    def test_memory_debt_check_not_run(self):
        from ontology_pressure_monitor import memory_debt_check
        r = memory_debt_check(self.out_dir)
        self.assertEqual(r["status"], "NOT_RUN")

    def test_growth_pressure_check_not_run(self):
        from ontology_pressure_monitor import growth_pressure_check
        r = growth_pressure_check(self.out_dir)
        self.assertEqual(r["status"], "NOT_RUN")

    def test_checks_ready_after_build(self):
        from ontology_pressure_monitor import (
            build_ontology_pressure_status, ontology_pressure_check,
            entity_capacity_check, memory_debt_check, growth_pressure_check,
        )
        info = _build_minimal_vault(self.tmp)
        build_ontology_pressure_status(self.out_dir, info["vault"])
        self.assertEqual(ontology_pressure_check(self.out_dir)["status"], "READY")
        self.assertEqual(entity_capacity_check(self.out_dir)["status"], "READY")
        self.assertEqual(memory_debt_check(self.out_dir)["status"], "READY")
        self.assertEqual(growth_pressure_check(self.out_dir)["status"], "READY")

    def test_ontology_check_returns_pressure_states(self):
        from ontology_pressure_monitor import build_ontology_pressure_status, ontology_pressure_check
        info = _build_minimal_vault(self.tmp)
        build_ontology_pressure_status(self.out_dir, info["vault"])
        r = ontology_pressure_check(self.out_dir)
        self.assertIn("pressure_states", r)
        self.assertEqual(len(r["pressure_states"]), 7)

    def test_entity_capacity_check_returns_names(self):
        from ontology_pressure_monitor import build_ontology_pressure_status, entity_capacity_check
        info = _build_minimal_vault(self.tmp)
        build_ontology_pressure_status(self.out_dir, info["vault"])
        r = entity_capacity_check(self.out_dir)
        self.assertIn("entity_names", r)
        self.assertIsInstance(r["entity_names"], list)

    def test_memory_debt_check_returns_note_count(self):
        from ontology_pressure_monitor import build_ontology_pressure_status, memory_debt_check
        info = _build_minimal_vault(self.tmp)
        build_ontology_pressure_status(self.out_dir, info["vault"])
        r = memory_debt_check(self.out_dir)
        self.assertGreater(r["note_count"], 0)

    def test_growth_pressure_check_returns_label(self):
        from ontology_pressure_monitor import build_ontology_pressure_status, growth_pressure_check, PRESSURE_STATES
        info = _build_minimal_vault(self.tmp)
        build_ontology_pressure_status(self.out_dir, info["vault"])
        r = growth_pressure_check(self.out_dir)
        self.assertIn(r["growth_pressure_label"], PRESSURE_STATES)

    def test_error_on_corrupt_json(self):
        from ontology_pressure_monitor import ontology_pressure_check
        self.out_dir.mkdir(parents=True)
        (self.out_dir / "ontology_pressure_status.json").write_text("NOT JSON", encoding="utf-8")
        r = ontology_pressure_check(self.out_dir)
        self.assertEqual(r["status"], "ERROR")

    def test_checks_do_not_modify_output_file(self):
        from ontology_pressure_monitor import build_ontology_pressure_status, ontology_pressure_check
        info = _build_minimal_vault(self.tmp)
        build_ontology_pressure_status(self.out_dir, info["vault"])
        path = self.out_dir / "ontology_pressure_status.json"
        mtime_before = path.stat().st_mtime
        ontology_pressure_check(self.out_dir)
        mtime_after = path.stat().st_mtime
        self.assertEqual(mtime_before, mtime_after)


# ---------------------------------------------------------------------------
# TestIdempotency
# ---------------------------------------------------------------------------

class TestIdempotency(unittest.TestCase):
    def test_two_builds_same_health(self):
        from ontology_pressure_monitor import build_ontology_pressure_status
        tmp = Path(tempfile.mkdtemp())
        info = _build_minimal_vault(tmp)
        out_dir = tmp / "out"
        r1 = build_ontology_pressure_status(out_dir, info["vault"])
        r2 = build_ontology_pressure_status(out_dir, info["vault"])
        self.assertEqual(r1["overall_health"], r2["overall_health"])
        self.assertEqual(r1["pressure_states"], r2["pressure_states"])


# ---------------------------------------------------------------------------
# TestConstants
# ---------------------------------------------------------------------------

class TestConstants(unittest.TestCase):
    def test_pressure_states_complete(self):
        from ontology_pressure_monitor import PRESSURE_STATES
        self.assertEqual(set(PRESSURE_STATES), {"NORMAL", "WARNING", "HIGH", "CRITICAL"})

    def test_all_threshold_keys_present(self):
        from ontology_pressure_monitor import THRESHOLDS
        expected_keys = {
            "entity_capacity", "entity_memory_debt", "entity_pressure",
            "frontier_pressure", "queue_pressure",
            "graph_pressure_orphan", "external_research_pct",
        }
        self.assertEqual(set(THRESHOLDS.keys()), expected_keys)

    def test_each_threshold_has_three_values(self):
        from ontology_pressure_monitor import THRESHOLDS
        for key, val in THRESHOLDS.items():
            self.assertEqual(len(val), 3, f"{key} does not have 3 thresholds")

    def test_thresholds_ordered_ascending(self):
        from ontology_pressure_monitor import THRESHOLDS
        for key, (w, h, c) in THRESHOLDS.items():
            self.assertLess(w, h, f"{key} warn not < high")
            self.assertLess(h, c, f"{key} high not < critical")

    def test_output_dir_path_is_under_hermes(self):
        from ontology_pressure_monitor import ONTOLOGY_PRESSURE_DIR, HERMES
        self.assertTrue(str(ONTOLOGY_PRESSURE_DIR).startswith(str(HERMES)))

    def test_five_output_file_constants_defined(self):
        import ontology_pressure_monitor as m
        for attr in (
            "ONTOLOGY_STATUS_JSON", "ENTITY_CAPACITY_JSON", "MEMORY_DEBT_JSON",
            "PRESSURE_BREAKDOWN_JSON", "GROWTH_PRESSURE_JSON",
        ):
            self.assertTrue(hasattr(m, attr), f"Missing constant: {attr}")


# ---------------------------------------------------------------------------
# TestGraphMetrics
# ---------------------------------------------------------------------------

class TestGraphMetrics(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_unavailable_returns_none_values(self):
        from ontology_pressure_monitor import _read_graph_metrics
        r = _read_graph_metrics(self.tmp / "nonexistent.json")
        self.assertIsNone(r["graph_density"])
        self.assertIsNone(r["orphan_ratio"])

    def test_reads_orphan_ratio_correctly(self):
        from ontology_pressure_monitor import _read_graph_metrics
        path = _build_graph_summary(self.tmp, orphan_ratio=0.4)
        r = _read_graph_metrics(path)
        self.assertAlmostEqual(r["orphan_ratio"], 0.4, places=2)

    def test_reads_density_field(self):
        from ontology_pressure_monitor import _read_graph_metrics
        path = _build_graph_summary(self.tmp, orphan_ratio=0.3)
        r = _read_graph_metrics(path)
        self.assertIsNotNone(r["graph_density"])

    def test_corrupt_json_returns_none_values(self):
        from ontology_pressure_monitor import _read_graph_metrics
        bad = self.tmp / "bad.json"
        bad.write_text("NOT JSON", encoding="utf-8")
        r = _read_graph_metrics(bad)
        self.assertIsNone(r["orphan_ratio"])

    def test_source_set_when_file_present(self):
        from ontology_pressure_monitor import _read_graph_metrics
        path = _build_graph_summary(self.tmp)
        r = _read_graph_metrics(path)
        self.assertEqual(r["source"], "graph_link_summary.json")

    def test_source_unavailable_when_missing(self):
        from ontology_pressure_monitor import _read_graph_metrics
        r = _read_graph_metrics(self.tmp / "gone.json")
        self.assertEqual(r["source"], "unavailable")


# ---------------------------------------------------------------------------
# TestOutputStructure
# ---------------------------------------------------------------------------

class TestOutputStructure(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        info = _build_minimal_vault(self.tmp)
        self.vault = info["vault"]
        self.out_dir = self.tmp / "outputs"
        from ontology_pressure_monitor import build_ontology_pressure_status
        build_ontology_pressure_status(self.out_dir, self.vault)

    def test_entity_capacity_has_advisory(self):
        data = json.loads((self.out_dir / "entity_capacity.json").read_text())
        self.assertIn("advisory", data)

    def test_memory_debt_has_advisory(self):
        data = json.loads((self.out_dir / "memory_debt.json").read_text())
        self.assertIn("advisory", data)

    def test_pressure_breakdown_has_advisory(self):
        data = json.loads((self.out_dir / "pressure_breakdown.json").read_text())
        self.assertIn("advisory", data)

    def test_growth_pressure_has_advisory(self):
        data = json.loads((self.out_dir / "growth_pressure.json").read_text())
        self.assertIn("advisory", data)

    def test_entity_capacity_pressure_state_valid(self):
        from ontology_pressure_monitor import PRESSURE_STATES
        data = json.loads((self.out_dir / "entity_capacity.json").read_text())
        self.assertIn(data["pressure_state"], PRESSURE_STATES)

    def test_memory_debt_pressure_state_valid(self):
        from ontology_pressure_monitor import PRESSURE_STATES
        data = json.loads((self.out_dir / "memory_debt.json").read_text())
        self.assertIn(data["pressure_state"], PRESSURE_STATES)

    def test_safety_keys_all_false(self):
        data = json.loads((self.out_dir / "ontology_pressure_status.json").read_text())
        for k, v in data["safety"].items():
            self.assertFalse(v, f"Safety flag {k} unexpectedly True")


class TestRegistryAwareActiveMetrics(unittest.TestCase):
    def test_active_note_count_drives_memory_debt_pressure(self):
        from ontology_pressure_monitor import build_ontology_pressure_status

        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            vault = tmp / "vault"
            active = vault / "01_ACTIVE"
            active.mkdir(parents=True)
            for i in range(399):
                (active / f"active_{i:03}.md").write_text("# active\n", encoding="utf-8")

            archived = vault / "69_COMPRESSION_EXECUTOR" / "ARCHIVED_DUPLICATES" / "bridge_syntheses"
            archived.mkdir(parents=True)
            (archived / "ARCHIVED_DUP.md").write_text("# archived\n", encoding="utf-8")

            dm = vault / "57_DECISION_MEMORY" / "ARCHIVED"
            dm.mkdir(parents=True)
            (dm / "DM-TEST-ISOLATED.md").write_text("# isolated\n", encoding="utf-8")

            outputs = tmp / "outputs"
            iso_dir = outputs / "decision_orphan_isolation"
            iso_dir.mkdir(parents=True)
            iso_dir.joinpath("isolated_decisions.json").write_text(json.dumps({
                "DM-TEST-ISOLATED": {"operator_approved": True}
            }), encoding="utf-8")

            status = build_ontology_pressure_status(output_dir=outputs / "ontology_pressure", vault_dir=vault)
            metrics = status["tracked_metrics"]
            self.assertEqual(metrics["raw_note_count"], 401)
            self.assertEqual(metrics["isolated_note_count"], 2)
            self.assertEqual(metrics["active_note_count"], 399)
            self.assertEqual(metrics["note_count"], 399)
            self.assertEqual(status["pressure_states"]["ENTITY_MEMORY_DEBT"], "NORMAL")


if __name__ == "__main__":
    unittest.main()
