"""
test_research_attention_engine.py — Phase 59A: Research Attention Engine tests.

Tests: tier assignment, pressure metrics, operator load, attention budget,
build_attention_status (full integration), attention_status_check (read-only),
output file structure, safety flags.
"""

import datetime
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import research_attention_engine as rae


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _write_md(path: Path, content: str = "# Test\n\ntest content") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _build_test_vault(tmp: Path) -> Path:
    """Build a minimal test vault with varied modification times."""
    vault = tmp / "vault"
    vault.mkdir()

    # ACTIVE: modified just now
    active_dir = vault / "05_ACTIVE_FRONTIERS"
    _write_md(active_dir / "FRONTIER_TEST_A.md")

    # HOT: modified 3 days ago
    hot_dir = vault / "57_DECISION_MEMORY" / "ACCEPTED"
    _write_md(hot_dir / "DM-TEST-0001_Test_Decision.md", "# Test\nstate: ACCEPTED\n")
    hot_note = hot_dir / "DM-TEST-0001_Test_Decision.md"
    past_3d = time.time() - (3 * 86400)
    os.utime(hot_note, (past_3d, past_3d))

    # WARM: modified 15 days ago
    warm_dir = vault / "18_COGNITION_PROPOSALS"
    _write_md(warm_dir / "GEN-TEST-0001.md")
    warm_note = warm_dir / "GEN-TEST-0001.md"
    past_15d = time.time() - (15 * 86400)
    os.utime(warm_note, (past_15d, past_15d))

    # COLD: modified 60 days ago
    cold_dir = vault / "50_EXTERNAL_RESEARCH"
    _write_md(cold_dir / "EXT-TEST-0001.md")
    cold_note = cold_dir / "EXT-TEST-0001.md"
    past_60d = time.time() - (60 * 86400)
    os.utime(cold_note, (past_60d, past_60d))

    # ARCHIVED (time): modified 120 days ago
    arch_dir = vault / "23_COGNITION_MEMORY"
    _write_md(arch_dir / "MEMORY-TEST-0001.md")
    arch_note = arch_dir / "MEMORY-TEST-0001.md"
    past_120d = time.time() - (120 * 86400)
    os.utime(arch_note, (past_120d, past_120d))

    # Contradiction note
    contra_dir = vault / "12_CONTRADICTIONS"
    _write_md(contra_dir / "CONTRA-TEST-001.md")

    # Captured proposals (for operator load)
    captured_dir = vault / "57_DECISION_MEMORY" / "CAPTURED_PROPOSALS"
    _write_md(captured_dir / "DM-TEST-PROP1.md", "# Proposal\nstate: PROPOSED\n")
    _write_md(captured_dir / "DM-TEST-REV1.md", "# Review\nstate: UNDER_REVIEW\n")

    return vault


# ---------------------------------------------------------------------------
# Test: tier assignment
# ---------------------------------------------------------------------------

class TestTierAssignment(unittest.TestCase):

    def test_active_tier(self):
        mtime = time.time() - (0.5 * 86400)  # 12 hours ago
        self.assertEqual(rae._assign_tier(mtime), "ACTIVE")

    def test_hot_tier(self):
        mtime = time.time() - (3 * 86400)  # 3 days ago
        self.assertEqual(rae._assign_tier(mtime), "HOT")

    def test_warm_tier(self):
        mtime = time.time() - (15 * 86400)  # 15 days ago
        self.assertEqual(rae._assign_tier(mtime), "WARM")

    def test_cold_tier(self):
        mtime = time.time() - (60 * 86400)  # 60 days ago
        self.assertEqual(rae._assign_tier(mtime), "COLD")

    def test_archived_tier(self):
        mtime = time.time() - (120 * 86400)  # 120 days ago
        self.assertEqual(rae._assign_tier(mtime), "ARCHIVED")

    def test_none_mtime_returns_cold(self):
        self.assertEqual(rae._assign_tier(None), "COLD")

    def test_boundary_active_to_hot(self):
        # Exactly 1 day ago is still ACTIVE (<=1 day)
        mtime = time.time() - (1 * 86400 - 10)  # just under 1 day
        self.assertEqual(rae._assign_tier(mtime), "ACTIVE")

    def test_boundary_hot_to_warm(self):
        # 7 days + 1 second = WARM
        mtime = time.time() - (7 * 86400 + 1)
        self.assertEqual(rae._assign_tier(mtime), "WARM")


# ---------------------------------------------------------------------------
# Test: pressure label
# ---------------------------------------------------------------------------

class TestPressureLabel(unittest.TestCase):

    def test_ok(self):
        self.assertEqual(rae._pressure_label(10, 50, 100), "OK")

    def test_warning(self):
        self.assertEqual(rae._pressure_label(60, 50, 100), "WARNING")

    def test_critical(self):
        self.assertEqual(rae._pressure_label(110, 50, 100), "CRITICAL")

    def test_at_warn_boundary(self):
        self.assertEqual(rae._pressure_label(50, 50, 100), "WARNING")

    def test_at_critical_boundary(self):
        self.assertEqual(rae._pressure_label(100, 50, 100), "CRITICAL")


# ---------------------------------------------------------------------------
# Test: folder stats
# ---------------------------------------------------------------------------

class TestFolderStats(unittest.TestCase):

    def test_missing_folder(self):
        stats = rae._folder_stats(Path("/nonexistent/folder"))
        self.assertFalse(stats["exists"])
        self.assertEqual(stats["note_count"], 0)
        self.assertIsNone(stats["newest_mtime"])

    def test_empty_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "empty"
            folder.mkdir()
            stats = rae._folder_stats(folder)
            self.assertTrue(stats["exists"])
            self.assertEqual(stats["note_count"], 0)
            self.assertIsNone(stats["newest_mtime"])

    def test_folder_with_notes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "notes"
            folder.mkdir()
            (folder / "note1.md").write_text("# Note 1")
            (folder / "note2.md").write_text("# Note 2")
            stats = rae._folder_stats(folder)
            self.assertTrue(stats["exists"])
            self.assertEqual(stats["note_count"], 2)
            self.assertIsNotNone(stats["newest_mtime"])

    def test_folder_nested_notes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "root"
            sub = folder / "sub"
            sub.mkdir(parents=True)
            (folder / "top.md").write_text("# Top")
            (sub / "nested.md").write_text("# Nested")
            stats = rae._folder_stats(folder)
            self.assertEqual(stats["note_count"], 2)


# ---------------------------------------------------------------------------
# Test: vault scan
# ---------------------------------------------------------------------------

class TestScanVault(unittest.TestCase):

    def test_scan_returns_all_tracked_folders(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            vault.mkdir()
            folder_data = rae._scan_vault(vault)
            self.assertEqual(set(folder_data.keys()), set(rae.TRACKED_FOLDERS.keys()))

    def test_scan_missing_folders_marked_not_exists(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            vault.mkdir()
            folder_data = rae._scan_vault(vault)
            for name, data in folder_data.items():
                self.assertFalse(data["exists"], f"{name} should not exist")
                self.assertEqual(data["note_count"], 0)

    def test_scan_detects_existing_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            (vault / "05_ACTIVE_FRONTIERS").mkdir(parents=True)
            (vault / "05_ACTIVE_FRONTIERS" / "FRONTIER_A.md").write_text("# A")
            folder_data = rae._scan_vault(vault)
            self.assertTrue(folder_data["05_ACTIVE_FRONTIERS"]["exists"])
            self.assertEqual(folder_data["05_ACTIVE_FRONTIERS"]["note_count"], 1)

    def test_scan_includes_layer_and_priority(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            vault.mkdir()
            folder_data = rae._scan_vault(vault)
            self.assertEqual(folder_data["05_ACTIVE_FRONTIERS"]["layer"], "frontier")
            self.assertEqual(folder_data["05_ACTIVE_FRONTIERS"]["priority"], "HIGH")


# ---------------------------------------------------------------------------
# Test: operator load
# ---------------------------------------------------------------------------

class TestOperatorLoad(unittest.TestCase):

    def test_empty_vault_zero_load(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            vault.mkdir()
            result = rae._compute_operator_load(vault)
            self.assertEqual(result["operator_load"], 0)
            self.assertEqual(result["operator_load_label"], "OK")

    def test_proposed_notes_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            captured = vault / "57_DECISION_MEMORY" / "CAPTURED_PROPOSALS"
            captured.mkdir(parents=True)
            (captured / "DM-001.md").write_text("# A\nstate: PROPOSED\n")
            (captured / "DM-002.md").write_text("# B\nstate: PROPOSED\n")
            result = rae._compute_operator_load(vault)
            self.assertEqual(result["proposed_count"], 2)
            self.assertEqual(result["operator_load"], 2)

    def test_under_review_notes_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            captured = vault / "57_DECISION_MEMORY" / "CAPTURED_PROPOSALS"
            captured.mkdir(parents=True)
            (captured / "DM-003.md").write_text("# C\nstate: UNDER_REVIEW\n")
            result = rae._compute_operator_load(vault)
            self.assertEqual(result["under_review_count"], 1)
            self.assertEqual(result["operator_load"], 1)

    def test_load_label_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            captured = vault / "57_DECISION_MEMORY" / "CAPTURED_PROPOSALS"
            captured.mkdir(parents=True)
            for i in range(4):
                (captured / f"DM-{i:03d}.md").write_text(f"# Prop {i}\nstate: PROPOSED\n")
            result = rae._compute_operator_load(vault)
            self.assertEqual(result["operator_load_label"], "WARNING")

    def test_load_label_critical(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            captured = vault / "57_DECISION_MEMORY" / "CAPTURED_PROPOSALS"
            captured.mkdir(parents=True)
            for i in range(9):
                (captured / f"DM-{i:03d}.md").write_text(f"# Prop {i}\nstate: PROPOSED\n")
            result = rae._compute_operator_load(vault)
            self.assertEqual(result["operator_load_label"], "CRITICAL")


# ---------------------------------------------------------------------------
# Test: pressure metrics
# ---------------------------------------------------------------------------

class TestPressureMetrics(unittest.TestCase):

    def test_empty_vault(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            vault.mkdir()
            folder_data = rae._scan_vault(vault)
            pressure = rae._compute_pressure_metrics(folder_data, vault)
            self.assertEqual(pressure["total_notes"], 0)
            self.assertEqual(pressure["frontier_count"], 0)
            self.assertEqual(pressure["contradiction_count"], 0)
            self.assertEqual(pressure["memory_pressure_label"], "OK")

    def test_frontier_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            active = vault / "05_ACTIVE_FRONTIERS"
            active.mkdir(parents=True)
            (active / "FRONTIER_A.md").write_text("# A")
            (active / "FRONTIER_B.md").write_text("# B")
            folder_data = rae._scan_vault(vault)
            pressure = rae._compute_pressure_metrics(folder_data, vault)
            self.assertEqual(pressure["frontier_count"], 2)

    def test_contradiction_count_excludes_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            contra = vault / "12_CONTRADICTIONS"
            contra.mkdir(parents=True)
            (contra / "CONTRADICTION_INDEX.md").write_text("# Index")
            (contra / "CONTRA-001.md").write_text("# Contra 1")
            folder_data = rae._scan_vault(vault)
            pressure = rae._compute_pressure_metrics(folder_data, vault)
            self.assertEqual(pressure["contradiction_count"], 1)  # excludes INDEX

    def test_stale_notes_include_cold_and_archived_tiers(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            # Create COLD folder (50_EXTERNAL_RESEARCH)
            ext = vault / "50_EXTERNAL_RESEARCH"
            ext.mkdir(parents=True)
            note = ext / "EXT-001.md"
            note.write_text("# Ext")
            past_60d = time.time() - (60 * 86400)
            os.utime(note, (past_60d, past_60d))

            folder_data = rae._scan_vault(vault)
            pressure = rae._compute_pressure_metrics(folder_data, vault)
            # The note should contribute to stale_notes
            self.assertGreater(pressure["stale_notes"], 0)


# ---------------------------------------------------------------------------
# Test: attention budget
# ---------------------------------------------------------------------------

class TestAttentionBudget(unittest.TestCase):

    def test_all_cold_folders(self):
        folder_data = {
            f"folder_{i}": {"note_count": 5, "tier": "COLD"}
            for i in range(5)
        }
        budget = rae._compute_attention_budget(folder_data)
        self.assertEqual(budget["active_folders"], 0)
        self.assertEqual(budget["active_budget_remaining"], rae.THRESHOLDS["max_hot_folders"])

    def test_active_folder_counts(self):
        folder_data = {
            "f_active": {"note_count": 3, "tier": "ACTIVE"},
            "f_hot": {"note_count": 2, "tier": "HOT"},
            "f_warm": {"note_count": 1, "tier": "WARM"},
        }
        budget = rae._compute_attention_budget(folder_data)
        self.assertEqual(budget["tier_folder_counts"]["ACTIVE"], 1)
        self.assertEqual(budget["tier_folder_counts"]["HOT"], 1)
        self.assertEqual(budget["active_folders"], 2)

    def test_tier_note_counts(self):
        folder_data = {
            "f1": {"note_count": 10, "tier": "ACTIVE"},
            "f2": {"note_count": 5, "tier": "HOT"},
            "f3": {"note_count": 3, "tier": "COLD"},
        }
        budget = rae._compute_attention_budget(folder_data)
        self.assertEqual(budget["tier_note_counts"]["ACTIVE"], 10)
        self.assertEqual(budget["tier_note_counts"]["HOT"], 5)
        self.assertEqual(budget["tier_note_counts"]["COLD"], 3)

    def test_budget_label_ok_when_empty(self):
        budget = rae._compute_attention_budget({})
        self.assertEqual(budget["budget_label"], "OK")


# ---------------------------------------------------------------------------
# Test: build_attention_status (integration)
# ---------------------------------------------------------------------------

class TestBuildAttentionStatus(unittest.TestCase):

    def test_writes_three_output_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            result = rae.build_attention_status(out_dir, vault)
            self.assertTrue((out_dir / "attention_status.json").exists())
            self.assertTrue((out_dir / "attention_budget.json").exists())
            self.assertTrue((out_dir / "memory_pressure.json").exists())

    def test_result_has_required_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            result = rae.build_attention_status(out_dir, vault)
            for key in ("generated_at", "overall_health", "folder_tiers", "pressure", "operator", "budget"):
                self.assertIn(key, result)

    def test_overall_health_is_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            result = rae.build_attention_status(out_dir, vault)
            self.assertIn(result["overall_health"], ("OK", "WARNING", "CRITICAL"))

    def test_safety_flags_false(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            result = rae.build_attention_status(out_dir, vault)
            safety = result["safety"]
            for key, val in safety.items():
                self.assertFalse(val, f"safety.{key} should be False")

    def test_output_files_valid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            rae.build_attention_status(out_dir, vault)
            for fname in ("attention_status.json", "attention_budget.json", "memory_pressure.json"):
                data = json.loads((out_dir / fname).read_text(encoding="utf-8"))
                self.assertIsInstance(data, dict)

    def test_attention_status_contains_folder_tiers(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            result = rae.build_attention_status(out_dir, vault)
            self.assertIsInstance(result["folder_tiers"], dict)

    def test_pressure_metrics_in_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            result = rae.build_attention_status(out_dir, vault)
            pressure = result["pressure"]
            self.assertIn("total_notes", pressure)
            self.assertIn("memory_pressure_label", pressure)
            self.assertIn("frontier_pressure_label", pressure)

    def test_operator_load_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            result = rae.build_attention_status(out_dir, vault)
            # Test vault has 1 PROPOSED + 1 UNDER_REVIEW
            self.assertEqual(result["operator"]["operator_load"], 2)

    def test_active_tier_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            result = rae.build_attention_status(out_dir, vault)
            # 05_ACTIVE_FRONTIERS has a just-created note → ACTIVE
            tier = result["folder_tiers"].get("05_ACTIVE_FRONTIERS", {}).get("tier", "")
            self.assertEqual(tier, "ACTIVE")

    def test_archived_tier_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            result = rae.build_attention_status(out_dir, vault)
            # 23_COGNITION_MEMORY has 120-day-old note → ARCHIVED
            tier = result["folder_tiers"].get("23_COGNITION_MEMORY", {}).get("tier", "")
            self.assertEqual(tier, "ARCHIVED")

    def test_budget_json_has_tier_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            rae.build_attention_status(out_dir, vault)
            budget = json.loads((out_dir / "attention_budget.json").read_text(encoding="utf-8"))
            self.assertIn("tier_folder_counts", budget)
            self.assertIn("active_folders", budget)
            self.assertIn("active_budget_remaining", budget)

    def test_memory_pressure_json_has_pressure_metrics(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            rae.build_attention_status(out_dir, vault)
            mp = json.loads((out_dir / "memory_pressure.json").read_text(encoding="utf-8"))
            self.assertIn("total_notes", mp)
            self.assertIn("operator_load", mp)
            self.assertIn("stale_memory_pct", mp)


# ---------------------------------------------------------------------------
# Test: attention_status_check (read-only)
# ---------------------------------------------------------------------------

class TestAttentionStatusCheck(unittest.TestCase):

    def test_not_run_when_no_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "governance"
            result = rae.attention_status_check(out_dir)
            self.assertEqual(result["status"], "NOT_RUN")
            self.assertEqual(result["overall_health"], "UNKNOWN")

    def test_ready_after_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            rae.build_attention_status(out_dir, vault)
            result = rae.attention_status_check(out_dir)
            self.assertEqual(result["status"], "READY")
            self.assertIn(result["overall_health"], ("OK", "WARNING", "CRITICAL"))

    def test_check_does_not_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            rae.build_attention_status(out_dir, vault)
            mtime_before = (out_dir / "attention_status.json").stat().st_mtime
            rae.attention_status_check(out_dir)
            mtime_after = (out_dir / "attention_status.json").stat().st_mtime
            self.assertEqual(mtime_before, mtime_after)

    def test_check_returns_tier_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            rae.build_attention_status(out_dir, vault)
            result = rae.attention_status_check(out_dir)
            self.assertIn("tier_folder_counts", result)

    def test_error_on_corrupt_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "governance"
            out_dir.mkdir()
            (out_dir / "attention_status.json").write_text("NOT JSON", encoding="utf-8")
            result = rae.attention_status_check(out_dir)
            self.assertEqual(result["status"], "ERROR")

    def test_check_returns_pressure_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            rae.build_attention_status(out_dir, vault)
            result = rae.attention_status_check(out_dir)
            self.assertIn("memory_pressure_label", result)
            self.assertIn("frontier_pressure_label", result)
            self.assertIn("operator_load_label", result)


# ---------------------------------------------------------------------------
# Test: output structure
# ---------------------------------------------------------------------------

class TestOutputStructure(unittest.TestCase):

    def test_attention_status_json_has_safety(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            rae.build_attention_status(out_dir, vault)
            status = json.loads((out_dir / "attention_status.json").read_text(encoding="utf-8"))
            self.assertIn("safety", status)
            safety = status["safety"]
            self.assertFalse(safety["runtime_behavior_changed"])
            self.assertFalse(safety["trading_runtime_modified"])
            self.assertFalse(safety["truth_promoted"])

    def test_attention_status_has_generated_at(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            result = rae.build_attention_status(out_dir, vault)
            self.assertIn("T", result["generated_at"])  # ISO format contains T

    def test_thresholds_in_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            result = rae.build_attention_status(out_dir, vault)
            self.assertIn("thresholds", result)
            self.assertIn("max_hot_folders", result["thresholds"])


# ---------------------------------------------------------------------------
# Test: overall health determination
# ---------------------------------------------------------------------------

class TestOverallHealth(unittest.TestCase):

    def test_ok_when_all_ok(self):
        # All pressure labels OK → overall OK
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = tmp_path / "vault"
            vault.mkdir()
            out_dir = tmp_path / "governance"
            result = rae.build_attention_status(out_dir, vault)
            # Empty vault → all pressure labels OK
            self.assertEqual(result["overall_health"], "OK")

    def test_critical_when_high_operator_load(self):
        # Critical operator load → overall CRITICAL
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = tmp_path / "vault"
            captured = vault / "57_DECISION_MEMORY" / "CAPTURED_PROPOSALS"
            captured.mkdir(parents=True)
            for i in range(10):  # 10 > critical threshold of 8
                (captured / f"DM-{i:03d}.md").write_text(f"# P{i}\nstate: PROPOSED\n")
            out_dir = tmp_path / "governance"
            result = rae.build_attention_status(out_dir, vault)
            self.assertEqual(result["overall_health"], "CRITICAL")


# ---------------------------------------------------------------------------
# Test: idempotency
# ---------------------------------------------------------------------------

class TestIdempotency(unittest.TestCase):

    def test_build_twice_same_health(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            r1 = rae.build_attention_status(out_dir, vault)
            r2 = rae.build_attention_status(out_dir, vault)
            self.assertEqual(r1["overall_health"], r2["overall_health"])

    def test_check_after_two_builds_returns_ready(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_test_vault(tmp_path)
            out_dir = tmp_path / "governance"
            rae.build_attention_status(out_dir, vault)
            rae.build_attention_status(out_dir, vault)
            result = rae.attention_status_check(out_dir)
            self.assertEqual(result["status"], "READY")


# ---------------------------------------------------------------------------
# Test: THRESHOLDS constants
# ---------------------------------------------------------------------------

class TestThresholds(unittest.TestCase):

    def test_all_threshold_keys_present(self):
        required = {
            "max_active_folders", "max_hot_folders",
            "memory_pressure_warn", "memory_pressure_critical",
            "frontier_capacity", "operator_load_warn", "operator_load_critical",
            "contradiction_capacity", "stale_memory_warn_pct", "stale_memory_critical_pct",
        }
        self.assertEqual(required, set(rae.THRESHOLDS.keys()))

    def test_warn_less_than_critical(self):
        self.assertLess(rae.THRESHOLDS["memory_pressure_warn"], rae.THRESHOLDS["memory_pressure_critical"])
        self.assertLess(rae.THRESHOLDS["operator_load_warn"], rae.THRESHOLDS["operator_load_critical"])
        self.assertLess(rae.THRESHOLDS["stale_memory_warn_pct"], rae.THRESHOLDS["stale_memory_critical_pct"])

    def test_attention_tiers_complete(self):
        self.assertEqual(rae.ATTENTION_TIERS, ("ACTIVE", "HOT", "WARM", "COLD", "ARCHIVED"))


if __name__ == "__main__":
    unittest.main()
