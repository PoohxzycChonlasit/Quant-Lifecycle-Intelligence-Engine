"""
Tests for decision_orphan_isolator.py (Phase 60J).
"""
import json
import sys
import unittest
from pathlib import Path
import tempfile
import shutil

sys.path.insert(0, str(Path(__file__).parent.parent))
from decision_orphan_isolator import (
    REASON_ARCHIVED,
    REASON_TEST_STEM,
    REASON_STUB,
    _SCHEMA_STEMS,
    _TEST_PATTERNS,
    apply_isolation,
    build_isolation_apply,
    build_isolation_dry_run,
    build_isolation_plan,
    classify_isolation_eligibility,
    is_test_stem,
    isolation_plan_check,
    isolation_registry_check,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_orphan_report(tmp: Path, orphans: list[dict]) -> Path:
    report_dir = tmp / "post_compression_graph_repair"
    report_dir.mkdir(parents=True, exist_ok=True)
    data = {
        "total_decision_notes": len(orphans) + 5,
        "orphan_count": len(orphans),
        "classified_orphans": orphans,
    }
    (report_dir / "decision_orphan_report.json").write_text(
        json.dumps(data), encoding="utf-8"
    )
    return report_dir


def _orphan(stem: str, cls: str = "TRUE_ORPHAN", state: str = "DRAFT") -> dict:
    return {
        "note_stem": stem,
        "classification": cls,
        "capture_state": state,
        "outlink_count": 0,
        "inlink_count": 0,
    }


# ---------------------------------------------------------------------------
# TestIsTestStem
# ---------------------------------------------------------------------------

class TestIsTestStem(unittest.TestCase):
    def test_test_suffix_matches(self):
        self.assertTrue(is_test_stem("DM-20260523-4E99_Summary_Count_Test"))

    def test_test_proposal_matches(self):
        self.assertTrue(is_test_stem("DM-20260523-09EC_Move_Test_Proposal"))

    def test_cli_unit_test_matches(self):
        self.assertTrue(is_test_stem("DM-20260523-A4CD_CLI_Unit_Test_Proposal"))

    def test_cli_subprocess_matches(self):
        self.assertTrue(is_test_stem("DM-20260523-24A6_CLI_Subprocess_Smoke_Test"))

    def test_full_smoke_matches(self):
        self.assertTrue(is_test_stem("DM-20260523-B0BE_Full_Smoke_Sequence"))

    def test_move_test_matches(self):
        self.assertTrue(is_test_stem("DM-20260523-09EC_Move_Test_Proposal"))

    def test_invalid_move_matches(self):
        self.assertTrue(is_test_stem("DM-20260523-97F3_Invalid_Move_Test"))

    def test_invalidation_move_matches(self):
        self.assertTrue(is_test_stem("DM-20260523-5AA4_Invalidation_Move_Test"))

    def test_valid_invalidation_matches(self):
        self.assertTrue(is_test_stem("DM-20260523-7E3B_Valid_Invalidation"))

    def test_multi_link_proposal_matches(self):
        self.assertTrue(is_test_stem("DM-20260523-F65F_Multi-Link_Proposal"))

    def test_schema_stem_matches(self):
        self.assertTrue(is_test_stem("DECISION_CAPTURE_SCHEMA"))

    def test_lifecycle_stem_matches(self):
        self.assertTrue(is_test_stem("DECISION_LIFECYCLE"))

    def test_operator_review_template_matches(self):
        self.assertTrue(is_test_stem("OPERATOR_REVIEW_TEMPLATE"))

    def test_readme_matches(self):
        self.assertTrue(is_test_stem("README"))

    def test_synthetic_cli_matches(self):
        self.assertTrue(is_test_stem("DM-20260523-AA61_Synthetic_CLI_Smoke_Records_Invalidated"))

    def test_real_decision_no_match(self):
        self.assertFalse(is_test_stem("DM-20260523-234B_Quant_Reasoning_Layer_Adoption"))

    def test_real_decision_gbrain_no_match(self):
        self.assertFalse(is_test_stem("DM-20260523-4D79_gBrain_Shared_Memory_Architecture"))

    def test_real_decision_learning_no_match(self):
        self.assertFalse(is_test_stem("DM-20260523-5674_Quant_Learning_OS_Adoption"))

    def test_real_decision_truth_promotion_no_match(self):
        self.assertFalse(is_test_stem("DM-20260523-DF6D_Autonomous_Truth_Promotion_Rejected"))

    def test_empty_stem_no_match(self):
        self.assertFalse(is_test_stem(""))


# ---------------------------------------------------------------------------
# TestClassifyIsolationEligibility
# ---------------------------------------------------------------------------

class TestClassifyIsolationEligibility(unittest.TestCase):
    def test_archived_state_eligible(self):
        ok, reason = classify_isolation_eligibility(
            "DM-ARCHIVED", "ARCHIVED_STATE", "DRAFT"
        )
        self.assertTrue(ok)
        self.assertEqual(reason, REASON_ARCHIVED)

    def test_archived_capture_state_eligible(self):
        ok, reason = classify_isolation_eligibility(
            "DM-ANY", "TRUE_ORPHAN", "ARCHIVED"
        )
        self.assertTrue(ok)
        self.assertEqual(reason, REASON_ARCHIVED)

    def test_draft_stub_eligible(self):
        ok, reason = classify_isolation_eligibility(
            "DM-STUB", "DRAFT_STUB", "DRAFT"
        )
        self.assertTrue(ok)
        self.assertEqual(reason, REASON_STUB)

    def test_test_stem_true_orphan_eligible(self):
        ok, reason = classify_isolation_eligibility(
            "DM-20260523-4E99_Summary_Count_Test", "TRUE_ORPHAN", "DRAFT"
        )
        self.assertTrue(ok)
        self.assertEqual(reason, REASON_TEST_STEM)

    def test_schema_stem_eligible(self):
        ok, reason = classify_isolation_eligibility(
            "DECISION_CAPTURE_SCHEMA", "TRUE_ORPHAN", "DRAFT"
        )
        self.assertTrue(ok)
        self.assertEqual(reason, REASON_TEST_STEM)

    def test_real_decision_near_miss_protected(self):
        ok, reason = classify_isolation_eligibility(
            "DM-20260523-234B_Quant_Reasoning_Layer_Adoption", "NEAR_MISS", "DRAFT"
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "PROTECTED")

    def test_real_decision_true_orphan_protected(self):
        ok, reason = classify_isolation_eligibility(
            "DM-20260523-DF6D_Autonomous_Truth_Promotion_Rejected", "TRUE_ORPHAN", "DRAFT"
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "PROTECTED")

    def test_test_near_miss_eligible(self):
        # A NEAR_MISS that matches test pattern is still eligible
        ok, reason = classify_isolation_eligibility(
            "DM-20260523-AA61_Synthetic_CLI_Smoke_Records_Invalidated", "NEAR_MISS", "DRAFT"
        )
        self.assertTrue(ok)
        self.assertEqual(reason, REASON_TEST_STEM)


# ---------------------------------------------------------------------------
# TestBuildIsolationPlan
# ---------------------------------------------------------------------------

class TestBuildIsolationPlan(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _plan(self, orphans):
        report_dir = _make_orphan_report(self.tmp, orphans)
        return build_isolation_plan(orphan_report_dir=report_dir)

    def test_archived_orphan_goes_to_eligible(self):
        plan = self._plan([_orphan("DM-ARCHIVED-001", "ARCHIVED_STATE", "DRAFT")])
        self.assertEqual(plan["eligible_count"], 1)
        self.assertEqual(plan["protected_count"], 0)

    def test_test_stem_orphan_goes_to_eligible(self):
        plan = self._plan([_orphan("DM-001_Summary_Count_Test", "TRUE_ORPHAN", "DRAFT")])
        self.assertEqual(plan["eligible_count"], 1)
        self.assertEqual(plan["protected_count"], 0)

    def test_real_decision_goes_to_protected(self):
        plan = self._plan([_orphan("DM-001_Quant_Reasoning_Adoption", "NEAR_MISS", "DRAFT")])
        self.assertEqual(plan["eligible_count"], 0)
        self.assertEqual(plan["protected_count"], 1)

    def test_mixed_set(self):
        orphans = [
            _orphan("DM-ARCH-001", "ARCHIVED_STATE"),
            _orphan("DM-001_CLI_Unit_Test_Proposal", "TRUE_ORPHAN"),
            _orphan("DM-001_Real_Adoption_Decision", "NEAR_MISS"),
        ]
        plan = self._plan(orphans)
        self.assertEqual(plan["eligible_count"], 2)
        self.assertEqual(plan["protected_count"], 1)

    def test_empty_report_returns_zero_counts(self):
        plan = self._plan([])
        self.assertEqual(plan["eligible_count"], 0)
        self.assertEqual(plan["protected_count"], 0)

    def test_reason_counts_populated(self):
        orphans = [
            _orphan("DM-ARCH-001", "ARCHIVED_STATE"),
            _orphan("DM-ARCH-002", "ARCHIVED_STATE"),
            _orphan("DM-001_Move_Test_Proposal", "TRUE_ORPHAN"),
        ]
        plan = self._plan(orphans)
        self.assertEqual(plan["reason_counts"][REASON_ARCHIVED], 2)
        self.assertEqual(plan["reason_counts"][REASON_TEST_STEM], 1)

    def test_eligible_entries_have_required_keys(self):
        plan = self._plan([_orphan("DM-ARCH-001", "ARCHIVED_STATE")])
        entry = plan["eligible"][0]
        for key in ("note_stem", "classification", "isolation_reason", "capture_state"):
            self.assertIn(key, entry)

    def test_protected_entries_have_protection_reason(self):
        plan = self._plan([_orphan("DM-001_Real_Decision", "TRUE_ORPHAN")])
        entry = plan["protected"][0]
        self.assertEqual(entry["protection_reason"], "REAL_DECISION")

    def test_missing_report_returns_zero_counts(self):
        plan = build_isolation_plan(orphan_report_dir=self.tmp / "nonexistent")
        self.assertEqual(plan["eligible_count"], 0)
        self.assertEqual(plan["protected_count"], 0)

    def test_safety_flags_all_false(self):
        plan = self._plan([])
        safety = plan["safety"]
        self.assertFalse(safety["files_moved"])
        self.assertFalse(safety["files_deleted"])
        self.assertFalse(safety["vault_mutated"])


# ---------------------------------------------------------------------------
# TestApplyIsolation
# ---------------------------------------------------------------------------

class TestApplyIsolation(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _sample_plan(self):
        return {
            "eligible_count": 2,
            "protected_count": 1,
            "reason_counts": {REASON_ARCHIVED: 2},
            "eligible": [
                {"note_stem": "DM-ARCH-001", "isolation_reason": REASON_ARCHIVED,
                 "classification": "ARCHIVED_STATE", "capture_state": "DRAFT"},
                {"note_stem": "DM-ARCH-002", "isolation_reason": REASON_ARCHIVED,
                 "classification": "ARCHIVED_STATE", "capture_state": "ARCHIVED"},
            ],
            "protected": [
                {"note_stem": "DM-REAL-001", "protection_reason": "REAL_DECISION",
                 "classification": "NEAR_MISS", "capture_state": "DRAFT"},
            ],
        }

    def test_dry_run_without_approval_writes_nothing(self):
        plan = self._sample_plan()
        result = apply_isolation(plan, self.tmp, operator_approved=False)
        self.assertEqual(result["status"], "DRY_RUN")
        self.assertFalse((self.tmp / "isolated_decisions.json").exists())

    def test_dry_run_returns_zero_isolated_count(self):
        plan = self._sample_plan()
        result = apply_isolation(plan, self.tmp, operator_approved=False)
        self.assertEqual(result["isolated_count"], 0)

    def test_apply_with_approval_writes_registry(self):
        plan = self._sample_plan()
        apply_isolation(plan, self.tmp, operator_approved=True)
        self.assertTrue((self.tmp / "isolated_decisions.json").exists())

    def test_apply_registry_contains_eligible_stems(self):
        plan = self._sample_plan()
        apply_isolation(plan, self.tmp, operator_approved=True)
        registry = json.loads((self.tmp / "isolated_decisions.json").read_text())
        self.assertIn("DM-ARCH-001", registry)
        self.assertIn("DM-ARCH-002", registry)

    def test_apply_registry_does_not_contain_protected(self):
        plan = self._sample_plan()
        apply_isolation(plan, self.tmp, operator_approved=True)
        registry = json.loads((self.tmp / "isolated_decisions.json").read_text())
        self.assertNotIn("DM-REAL-001", registry)

    def test_apply_registry_is_append_only(self):
        plan = self._sample_plan()
        apply_isolation(plan, self.tmp, operator_approved=True)

        # Add one new entry to plan, re-apply
        plan2 = self._sample_plan()
        plan2["eligible"].append({
            "note_stem": "DM-ARCH-003",
            "isolation_reason": REASON_ARCHIVED,
            "classification": "ARCHIVED_STATE",
            "capture_state": "DRAFT",
        })
        plan2["eligible_count"] = 3
        apply_isolation(plan2, self.tmp, operator_approved=True)

        registry = json.loads((self.tmp / "isolated_decisions.json").read_text())
        self.assertIn("DM-ARCH-001", registry)
        self.assertIn("DM-ARCH-002", registry)
        self.assertIn("DM-ARCH-003", registry)

    def test_apply_does_not_overwrite_existing_entry(self):
        plan = self._sample_plan()
        apply_isolation(plan, self.tmp, operator_approved=True)
        ts1 = json.loads((self.tmp / "isolated_decisions.json").read_text())["DM-ARCH-001"]["isolated_at"]

        # Re-apply same plan
        apply_isolation(plan, self.tmp, operator_approved=True)
        ts2 = json.loads((self.tmp / "isolated_decisions.json").read_text())["DM-ARCH-001"]["isolated_at"]

        self.assertEqual(ts1, ts2)

    def test_apply_writes_isolation_summary(self):
        plan = self._sample_plan()
        apply_isolation(plan, self.tmp, operator_approved=True)
        self.assertTrue((self.tmp / "isolation_summary.json").exists())

    def test_apply_result_status_is_applied(self):
        plan = self._sample_plan()
        result = apply_isolation(plan, self.tmp, operator_approved=True)
        self.assertEqual(result["status"], "APPLIED")

    def test_apply_safety_all_false(self):
        plan = self._sample_plan()
        result = apply_isolation(plan, self.tmp, operator_approved=True)
        self.assertFalse(result["safety"]["vault_mutated"])
        self.assertFalse(result["safety"]["files_moved"])
        self.assertFalse(result["safety"]["files_deleted"])

    def test_newly_isolated_count_on_fresh_apply(self):
        plan = self._sample_plan()
        result = apply_isolation(plan, self.tmp, operator_approved=True)
        self.assertEqual(result["newly_isolated"], 2)

    def test_newly_isolated_zero_on_reapply(self):
        plan = self._sample_plan()
        apply_isolation(plan, self.tmp, operator_approved=True)
        result = apply_isolation(plan, self.tmp, operator_approved=True)
        self.assertEqual(result["newly_isolated"], 0)


# ---------------------------------------------------------------------------
# TestDryRunPipeline
# ---------------------------------------------------------------------------

class TestDryRunPipeline(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_dry_run_writes_plan_json(self):
        report_dir = _make_orphan_report(self.tmp, [
            _orphan("DM-ARCH-001", "ARCHIVED_STATE"),
        ])
        out_dir = self.tmp / "iso_out"
        build_isolation_dry_run(orphan_report_dir=report_dir, output_dir=out_dir)
        self.assertTrue((out_dir / "isolation_plan.json").exists())

    def test_dry_run_does_not_write_registry(self):
        report_dir = _make_orphan_report(self.tmp, [
            _orphan("DM-ARCH-001", "ARCHIVED_STATE"),
        ])
        out_dir = self.tmp / "iso_out"
        build_isolation_dry_run(orphan_report_dir=report_dir, output_dir=out_dir)
        self.assertFalse((out_dir / "isolated_decisions.json").exists())

    def test_dry_run_result_status(self):
        report_dir = _make_orphan_report(self.tmp, [])
        out_dir = self.tmp / "iso_out"
        result = build_isolation_dry_run(orphan_report_dir=report_dir, output_dir=out_dir)
        self.assertEqual(result["status"], "DRY_RUN")

    def test_dry_run_eligible_count_returned(self):
        report_dir = _make_orphan_report(self.tmp, [
            _orphan("DM-ARCH-001", "ARCHIVED_STATE"),
            _orphan("DM-001_CLI_Unit_Test", "TRUE_ORPHAN"),
            _orphan("DM-001_Real_Decision", "NEAR_MISS"),
        ])
        out_dir = self.tmp / "iso_out"
        result = build_isolation_dry_run(orphan_report_dir=report_dir, output_dir=out_dir)
        self.assertEqual(result["eligible_count"], 2)
        self.assertEqual(result["protected_count"], 1)


# ---------------------------------------------------------------------------
# TestBuildIsolationApply
# ---------------------------------------------------------------------------

class TestBuildIsolationApply(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_apply_without_approval_returns_dry_run(self):
        report_dir = _make_orphan_report(self.tmp, [_orphan("DM-ARCH-001", "ARCHIVED_STATE")])
        out_dir = self.tmp / "iso_out"
        result = build_isolation_apply(
            orphan_report_dir=report_dir, output_dir=out_dir, operator_approved=False
        )
        self.assertEqual(result["status"], "DRY_RUN")
        self.assertFalse((out_dir / "isolated_decisions.json").exists())

    def test_apply_with_approval_writes_registry(self):
        report_dir = _make_orphan_report(self.tmp, [_orphan("DM-ARCH-001", "ARCHIVED_STATE")])
        out_dir = self.tmp / "iso_out"
        result = build_isolation_apply(
            orphan_report_dir=report_dir, output_dir=out_dir, operator_approved=True
        )
        self.assertEqual(result["status"], "APPLIED")
        self.assertTrue((out_dir / "isolated_decisions.json").exists())


# ---------------------------------------------------------------------------
# TestReadOnlyChecks
# ---------------------------------------------------------------------------

class TestReadOnlyChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_isolation_plan_check_not_run(self):
        result = isolation_plan_check(output_dir=self.tmp)
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertFalse(result["vault_mutated"])

    def test_isolation_registry_check_not_applied(self):
        result = isolation_registry_check(output_dir=self.tmp)
        self.assertEqual(result["status"], "NOT_APPLIED")
        self.assertEqual(result["total_isolated"], 0)

    def test_plan_check_ready_after_dry_run(self):
        report_dir = _make_orphan_report(self.tmp, [_orphan("DM-ARCH-001", "ARCHIVED_STATE")])
        out_dir = self.tmp / "iso_out"
        build_isolation_dry_run(orphan_report_dir=report_dir, output_dir=out_dir)
        result = isolation_plan_check(output_dir=out_dir)
        self.assertEqual(result["status"], "READY")

    def test_registry_check_applied_after_apply(self):
        report_dir = _make_orphan_report(self.tmp, [_orphan("DM-ARCH-001", "ARCHIVED_STATE")])
        out_dir = self.tmp / "iso_out"
        build_isolation_apply(orphan_report_dir=report_dir, output_dir=out_dir, operator_approved=True)
        result = isolation_registry_check(output_dir=out_dir)
        self.assertEqual(result["status"], "APPLIED")
        self.assertEqual(result["total_isolated"], 1)

    def test_read_only_checks_never_write_to_report_dir(self):
        before = set(self.tmp.iterdir()) if self.tmp.exists() else set()
        isolation_plan_check(output_dir=self.tmp)
        isolation_registry_check(output_dir=self.tmp)
        after = set(self.tmp.iterdir()) if self.tmp.exists() else set()
        self.assertEqual(before, after)

    def test_vault_mutated_always_false_in_checks(self):
        r1 = isolation_plan_check(output_dir=self.tmp)
        r2 = isolation_registry_check(output_dir=self.tmp)
        self.assertFalse(r1["vault_mutated"])
        self.assertFalse(r2["vault_mutated"])


# ---------------------------------------------------------------------------
# Phase 60K: Integration tests for graph_repair_monitor + ontology_pressure_monitor
# ---------------------------------------------------------------------------

from graph_repair_monitor import load_isolation_registry, build_graph_repair_status
from ontology_pressure_monitor import (
    _read_isolation_count,
    _read_graph_metrics,
    collect_vault_metrics,
    compute_pressure_breakdown,
)


class TestLoadIsolationRegistry(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _write_registry(self, stems: list[str]) -> Path:
        p = self.tmp / "isolated_decisions.json"
        data = {s: {"isolation_reason": "ARCHIVED_STATE", "isolated_at": "2026-05-24T00:00:00Z"} for s in stems}
        p.write_text(json.dumps(data), encoding="utf-8")
        return p

    def test_empty_dir_returns_empty_frozenset(self):
        result = load_isolation_registry(self.tmp / "nonexistent.json")
        self.assertEqual(result, frozenset())

    def test_returns_stems_from_registry(self):
        p = self._write_registry(["DM-001", "DM-002", "DM-003"])
        result = load_isolation_registry(p)
        self.assertEqual(result, frozenset(["DM-001", "DM-002", "DM-003"]))

    def test_malformed_json_returns_empty(self):
        p = self.tmp / "bad.json"
        p.write_text("{not valid json}", encoding="utf-8")
        result = load_isolation_registry(p)
        self.assertEqual(result, frozenset())

    def test_non_dict_json_returns_empty(self):
        p = self.tmp / "list.json"
        p.write_text('["DM-001", "DM-002"]', encoding="utf-8")
        result = load_isolation_registry(p)
        self.assertEqual(result, frozenset())


class TestGraphRepairMonitorIsolation(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _write_registry(self, stems: list[str]) -> Path:
        p = self.tmp / "isolated_decisions.json"
        data = {s: {"isolation_reason": "ARCHIVED_STATE"} for s in stems}
        p.write_text(json.dumps(data), encoding="utf-8")
        return p

    def _make_vault(self, dm_stems: list[str]) -> Path:
        vault = self.tmp / "vault"
        dm = vault / "57_DECISION_MEMORY"
        dm.mkdir(parents=True)
        for stem in dm_stems:
            (dm / f"{stem}.md").write_text(f"# {stem}\n", encoding="utf-8")
        return vault

    def test_isolated_orphans_excluded_from_active_count(self):
        vault = self._make_vault(["DM-ARCH-001", "DM-ARCH-002", "DM-REAL-003"])
        registry = self._write_registry(["DM-ARCH-001", "DM-ARCH-002"])
        out_dir = self.tmp / "graph_out"
        result = build_graph_repair_status(output_dir=out_dir, vault_dir=vault,
                                           isolation_registry_path=registry)
        self.assertEqual(result["isolated_orphan_count"], 2)
        self.assertEqual(result["active_orphan_count"], result["raw_orphan_count"] - 2)

    def test_raw_orphan_count_preserved(self):
        vault = self._make_vault(["DM-ARCH-001", "DM-REAL-002"])
        registry = self._write_registry(["DM-ARCH-001"])
        out_dir = self.tmp / "graph_out"
        result = build_graph_repair_status(output_dir=out_dir, vault_dir=vault,
                                           isolation_registry_path=registry)
        self.assertGreaterEqual(result["raw_orphan_count"], result["active_orphan_count"])
        self.assertEqual(result["raw_orphan_count"] - result["isolated_orphan_count"],
                         result["active_orphan_count"])

    def test_no_registry_active_equals_raw(self):
        vault = self._make_vault(["DM-001", "DM-002"])
        out_dir = self.tmp / "graph_out"
        result = build_graph_repair_status(output_dir=out_dir, vault_dir=vault,
                                           isolation_registry_path=self.tmp / "nonexistent.json")
        self.assertEqual(result["isolated_orphan_count"], 0)
        self.assertEqual(result["active_orphan_count"], result["raw_orphan_count"])

    def test_active_orphan_ratio_lower_than_raw_when_isolated(self):
        vault = self._make_vault(["DM-ARCH-001", "DM-ARCH-002", "DM-ARCH-003", "DM-REAL-004"])
        registry = self._write_registry(["DM-ARCH-001", "DM-ARCH-002", "DM-ARCH-003"])
        out_dir = self.tmp / "graph_out"
        result = build_graph_repair_status(output_dir=out_dir, vault_dir=vault,
                                           isolation_registry_path=registry)
        self.assertLessEqual(result["active_orphan_ratio"], result["orphan_ratio"])

    def test_graph_health_uses_active_ratio(self):
        # Create enough orphans to be CRITICAL by raw count, but low by active count
        all_stems = [f"DM-ARCH-{i:03}" for i in range(20)] + ["DM-REAL-001"]
        vault = self._make_vault(all_stems)
        # Isolate all except the real one
        registry = self._write_registry([f"DM-ARCH-{i:03}" for i in range(20)])
        out_dir = self.tmp / "graph_out"
        result = build_graph_repair_status(output_dir=out_dir, vault_dir=vault,
                                           isolation_registry_path=registry)
        # active_orphan_count = 1, active_orphan_ratio = 1/21 ~ 4.8% → HEALTHY
        self.assertIn(result["graph_health"], ("HEALTHY", "WARNING"))

    def test_status_json_written(self):
        vault = self._make_vault(["DM-001"])
        out_dir = self.tmp / "graph_out"
        build_graph_repair_status(output_dir=out_dir, vault_dir=vault)
        self.assertTrue((out_dir / "graph_repair_status.json").exists())


class TestReadIsolationCount(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _write_registry(self, stems: list[str]) -> Path:
        p = self.tmp / "isolated_decisions.json"
        data = {s: {"isolation_reason": "ARCHIVED_STATE"} for s in stems}
        p.write_text(json.dumps(data), encoding="utf-8")
        return p

    def test_no_registry_returns_zero(self):
        self.assertEqual(_read_isolation_count(self.tmp / "nonexistent.json"), 0)

    def test_count_matches_registry_size(self):
        p = self._write_registry(["DM-001", "DM-002", "DM-003"])
        self.assertEqual(_read_isolation_count(p), 3)

    def test_empty_registry_returns_zero(self):
        p = self.tmp / "empty.json"
        p.write_text("{}", encoding="utf-8")
        self.assertEqual(_read_isolation_count(p), 0)

    def test_malformed_json_returns_zero(self):
        p = self.tmp / "bad.json"
        p.write_text("{bad", encoding="utf-8")
        self.assertEqual(_read_isolation_count(p), 0)


class TestOntologyPressureIsolation(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _write_graph_summary(self, orphan_notes: int, total: int) -> Path:
        p = self.tmp / "graph_link_summary.json"
        p.write_text(json.dumps({
            "orphan_notes": orphan_notes,
            "total_notes_scanned": total,
            "graph_density": 0.5,
            "total_entity_links": 10,
            "total_frontier_links": 5,
        }), encoding="utf-8")
        return p

    def _write_registry(self, count: int) -> Path:
        p = self.tmp / "isolated_decisions.json"
        data = {f"DM-{i:03}": {"isolation_reason": "ARCHIVED_STATE"} for i in range(count)}
        p.write_text(json.dumps(data), encoding="utf-8")
        return p

    def test_active_orphan_ratio_lower_than_raw(self):
        graph_path = self._write_graph_summary(orphan_notes=97, total=200)
        reg_path = self._write_registry(count=84)
        metrics = _read_graph_metrics(graph_path=graph_path, registry_path=reg_path)
        self.assertLess(metrics["active_orphan_ratio"], metrics["orphan_ratio"])

    def test_isolated_count_in_metrics(self):
        graph_path = self._write_graph_summary(orphan_notes=97, total=200)
        reg_path = self._write_registry(count=84)
        metrics = _read_graph_metrics(graph_path=graph_path, registry_path=reg_path)
        self.assertEqual(metrics["isolated_orphan_count"], 84)

    def test_no_registry_active_ratio_equals_raw(self):
        graph_path = self._write_graph_summary(orphan_notes=97, total=200)
        metrics = _read_graph_metrics(graph_path=graph_path,
                                      registry_path=self.tmp / "nonexistent.json")
        self.assertEqual(metrics["active_orphan_ratio"], metrics["orphan_ratio"])

    def test_active_orphan_ratio_not_negative(self):
        # isolated_count > orphan_notes — should floor at 0
        graph_path = self._write_graph_summary(orphan_notes=10, total=200)
        reg_path = self._write_registry(count=999)
        metrics = _read_graph_metrics(graph_path=graph_path, registry_path=reg_path)
        self.assertGreaterEqual(metrics["active_orphan_ratio"], 0.0)

    def test_graph_pressure_uses_active_ratio(self):
        # Raw ratio: 97/200 = 0.485 → HIGH (threshold 0.50 for HIGH, 0.40 for WARNING)
        # Active after 84 isolated: 13/200 = 0.065 → NORMAL
        graph_path = self._write_graph_summary(orphan_notes=97, total=200)
        reg_path = self._write_registry(count=84)
        metrics = {
            "note_count": 200,
            "entity_count": 5,
            "frontier_count": 3,
            "external_queue_size": 10,
            "decision_volume": 5,
            "orphan_ratio": 97 / 200,
            "active_orphan_ratio": 13 / 200,
            "isolated_orphan_count": 84,
        }
        breakdown = compute_pressure_breakdown(metrics)
        self.assertIn(breakdown["GRAPH_PRESSURE"]["state"], ("NORMAL", "WARNING"))

    def test_graph_pressure_fallback_to_raw_when_no_active(self):
        # active_orphan_ratio is None → falls back to raw
        metrics = {
            "note_count": 200,
            "entity_count": 5,
            "frontier_count": 3,
            "external_queue_size": 10,
            "decision_volume": 5,
            "orphan_ratio": 0.65,
            "active_orphan_ratio": None,
            "isolated_orphan_count": 0,
        }
        breakdown = compute_pressure_breakdown(metrics)
        self.assertEqual(breakdown["GRAPH_PRESSURE"]["state"], "CRITICAL")

    def test_unavailable_graph_summary_returns_none_active_ratio(self):
        metrics = _read_graph_metrics(graph_path=self.tmp / "nonexistent.json",
                                      registry_path=self.tmp / "nonexistent2.json")
        self.assertIsNone(metrics["active_orphan_ratio"])


if __name__ == "__main__":
    unittest.main()
