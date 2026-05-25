"""
Tests for memory_debt_observatory.py (Phase 61A).
"""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from memory_debt_observatory import (
    ALWAYS_ACTIVE,
    DEBT_CRITICAL,
    DEBT_HIGH,
    DEBT_WARN,
    TIER_ACTIVE,
    TIER_COLD,
    TIER_HOT,
    TIER_HOT_MIN,
    TIER_WARM,
    TIER_WARM_MIN,
    assign_debt_health,
    build_folder_records,
    build_memory_debt_status,
    classify_folder,
    compute_debt_concentration,
    count_folder_notes,
    identify_archive_candidates,
    memory_archive_plan_check,
    memory_debt_status_check,
    memory_hotspots_check,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_vault(tmp: Path, folders: dict[str, int]) -> Path:
    """Create a temp vault with the given {folder_name: note_count} mapping."""
    vault = tmp / "vault"
    for folder, count in folders.items():
        d = vault / folder
        d.mkdir(parents=True)
        for i in range(count):
            (d / f"note_{i:04}.md").write_text(f"# Note {i}\n", encoding="utf-8")
    return vault


# ---------------------------------------------------------------------------
# TestClassifyFolder
# ---------------------------------------------------------------------------

class TestClassifyFolder(unittest.TestCase):
    def test_always_active_folder_returns_active(self):
        for name in ALWAYS_ACTIVE:
            self.assertEqual(classify_folder(name, 999), TIER_ACTIVE, msg=name)

    def test_hot_folder_at_threshold(self):
        self.assertEqual(classify_folder("99_ARCHIVE", TIER_HOT_MIN), TIER_HOT)

    def test_hot_folder_above_threshold(self):
        self.assertEqual(classify_folder("69_COMPRESSION_EXECUTOR", 340), TIER_HOT)

    def test_warm_folder_at_min(self):
        self.assertEqual(classify_folder("50_EXTERNAL_RESEARCH", TIER_WARM_MIN), TIER_WARM)

    def test_warm_folder_just_below_hot(self):
        self.assertEqual(classify_folder("ANY", TIER_HOT_MIN - 1), TIER_WARM)

    def test_cold_folder_at_one(self):
        self.assertEqual(classify_folder("ANY", 1), TIER_COLD)

    def test_cold_folder_at_zero(self):
        self.assertEqual(classify_folder("ANY", 0), TIER_COLD)

    def test_cold_folder_just_below_warm(self):
        self.assertEqual(classify_folder("ANY", TIER_WARM_MIN - 1), TIER_COLD)

    def test_active_overrides_high_count(self):
        # Even with 500 notes, ALWAYS_ACTIVE folders stay ACTIVE
        name = next(iter(ALWAYS_ACTIVE))
        self.assertEqual(classify_folder(name, 500), TIER_ACTIVE)


# ---------------------------------------------------------------------------
# TestAssignDebtHealth
# ---------------------------------------------------------------------------

class TestAssignDebtHealth(unittest.TestCase):
    def test_below_warn_is_normal(self):
        self.assertEqual(assign_debt_health(DEBT_WARN - 1), "NORMAL")

    def test_at_warn_is_warning(self):
        self.assertEqual(assign_debt_health(DEBT_WARN), "WARNING")

    def test_between_warn_high_is_warning(self):
        self.assertEqual(assign_debt_health((DEBT_WARN + DEBT_HIGH) // 2), "WARNING")

    def test_at_high_is_high(self):
        self.assertEqual(assign_debt_health(DEBT_HIGH), "HIGH")

    def test_between_high_critical_is_high(self):
        self.assertEqual(assign_debt_health((DEBT_HIGH + DEBT_CRITICAL) // 2), "HIGH")

    def test_at_critical_is_critical(self):
        self.assertEqual(assign_debt_health(DEBT_CRITICAL), "CRITICAL")

    def test_above_critical_is_critical(self):
        self.assertEqual(assign_debt_health(DEBT_CRITICAL + 200), "CRITICAL")

    def test_zero_is_normal(self):
        self.assertEqual(assign_debt_health(0), "NORMAL")


# ---------------------------------------------------------------------------
# TestCountFolderNotes
# ---------------------------------------------------------------------------

class TestCountFolderNotes(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_empty_vault_returns_empty(self):
        vault = self.tmp / "vault"
        vault.mkdir()
        result = count_folder_notes(vault)
        self.assertEqual(result, [])

    def test_counts_are_sorted_descending(self):
        vault = _make_vault(self.tmp, {"BIG": 20, "SMALL": 3, "MED": 10})
        result = count_folder_notes(vault)
        counts = [c for _, c in result]
        self.assertEqual(counts, sorted(counts, reverse=True))

    def test_counts_md_files_only(self):
        vault = self.tmp / "vault"
        d = vault / "FOLDER"
        d.mkdir(parents=True)
        (d / "note.md").write_text("# md", encoding="utf-8")
        (d / "data.json").write_text("{}", encoding="utf-8")
        (d / "image.png").write_text("", encoding="utf-8")
        result = count_folder_notes(vault)
        self.assertEqual(result[0][1], 1)

    def test_counts_nested_md_files(self):
        vault = self.tmp / "vault"
        sub = vault / "FOLDER" / "sub"
        sub.mkdir(parents=True)
        (vault / "FOLDER" / "top.md").write_text("#", encoding="utf-8")
        (sub / "nested.md").write_text("#", encoding="utf-8")
        result = count_folder_notes(vault)
        self.assertEqual(result[0][1], 2)

    def test_hidden_folders_excluded(self):
        vault = self.tmp / "vault"
        (vault / ".obsidian").mkdir(parents=True)
        (vault / ".obsidian" / "config.md").write_text("#", encoding="utf-8")
        (vault / "VISIBLE").mkdir()
        (vault / "VISIBLE" / "note.md").write_text("#", encoding="utf-8")
        result = count_folder_notes(vault)
        names = [n for n, _ in result]
        self.assertNotIn(".obsidian", names)
        self.assertIn("VISIBLE", names)


# ---------------------------------------------------------------------------
# TestBuildFolderRecords
# ---------------------------------------------------------------------------

class TestBuildFolderRecords(unittest.TestCase):
    def test_rank_starts_at_one(self):
        counts = [("FOLDER_A", 100), ("FOLDER_B", 50)]
        records = build_folder_records(counts, 150)
        self.assertEqual(records[0]["rank"], 1)
        self.assertEqual(records[1]["rank"], 2)

    def test_debt_share_sums_to_one(self):
        counts = [("A", 60), ("B", 40)]
        records = build_folder_records(counts, 100)
        total = sum(r["debt_share"] for r in records)
        self.assertAlmostEqual(total, 1.0, places=3)

    def test_debt_share_pct_matches_share(self):
        counts = [("A", 50), ("B", 50)]
        records = build_folder_records(counts, 100)
        for r in records:
            self.assertAlmostEqual(r["debt_share_pct"], r["debt_share"] * 100, places=1)

    def test_tier_assigned_correctly(self):
        counts = [("69_COMPRESSION_EXECUTOR", 340), ("05_ACTIVE_FRONTIERS", 5),
                  ("50_EXTERNAL_RESEARCH", 105), ("06_MICROSTRUCTURE", 40), ("TINY", 3)]
        records = build_folder_records(counts, 493)
        by_folder = {r["folder"]: r["tier"] for r in records}
        self.assertEqual(by_folder["69_COMPRESSION_EXECUTOR"], TIER_HOT)
        self.assertEqual(by_folder["05_ACTIVE_FRONTIERS"], TIER_ACTIVE)
        self.assertEqual(by_folder["50_EXTERNAL_RESEARCH"], TIER_HOT)
        self.assertEqual(by_folder["06_MICROSTRUCTURE"], TIER_WARM)
        self.assertEqual(by_folder["TINY"], TIER_COLD)

    def test_empty_input(self):
        records = build_folder_records([], 0)
        self.assertEqual(records, [])


# ---------------------------------------------------------------------------
# TestComputeDebtConcentration
# ---------------------------------------------------------------------------

class TestComputeDebtConcentration(unittest.TestCase):
    def _records(self, counts: list[int]) -> list[dict]:
        folder_counts = [(f"F{i:02}", c) for i, c in enumerate(counts)]
        total = sum(counts)
        return build_folder_records(folder_counts, total)

    def test_top_5_share_correct(self):
        records = self._records([100, 80, 60, 40, 20, 10, 5])
        total = sum([100, 80, 60, 40, 20, 10, 5])
        result = compute_debt_concentration(records, total)
        expected_pct = round((100 + 80 + 60 + 40 + 20) / total * 100, 1)
        self.assertAlmostEqual(result["top_5_share_pct"], expected_pct, places=0)

    def test_tier_counts_populated(self):
        counts = [("HOT_A", 60), ("HOT_B", 55), ("WARM_C", 15), ("05_ACTIVE_FRONTIERS", 5), ("COLD_D", 2)]
        total = sum(c for _, c in counts)
        records = build_folder_records(counts, total)
        result = compute_debt_concentration(records, total)
        self.assertEqual(result["tier_folder_counts"][TIER_HOT], 2)
        self.assertEqual(result["tier_folder_counts"][TIER_WARM], 1)
        self.assertEqual(result["tier_folder_counts"][TIER_COLD], 1)
        self.assertEqual(result["tier_folder_counts"][TIER_ACTIVE], 1)

    def test_tier_note_totals_match_counts(self):
        counts = [("HOT_A", 60), ("WARM_B", 15)]
        total = 75
        records = build_folder_records(counts, total)
        result = compute_debt_concentration(records, total)
        self.assertEqual(result["tier_note_totals"][TIER_HOT], 60)
        self.assertEqual(result["tier_note_totals"][TIER_WARM], 15)

    def test_fewer_than_top_n_folders(self):
        records = self._records([50, 30])
        result = compute_debt_concentration(records, 80, top_n=5)
        self.assertEqual(result["top_5_note_count"], 80)


# ---------------------------------------------------------------------------
# TestIdentifyArchiveCandidates
# ---------------------------------------------------------------------------

class TestIdentifyArchiveCandidates(unittest.TestCase):
    def _records(self, spec: list[tuple[str, int]]) -> list[dict]:
        total = sum(c for _, c in spec)
        return build_folder_records(spec, max(total, 1))

    def test_active_folders_never_candidates(self):
        records = self._records([("05_ACTIVE_FRONTIERS", 100), ("HOT_ONE", 60)])
        candidates = identify_archive_candidates(records)
        names = [c["folder"] for c in candidates]
        self.assertNotIn("05_ACTIVE_FRONTIERS", names)

    def test_hot_folders_listed_first(self):
        records = self._records([("HOT_A", 60), ("WARM_B", 20), ("COLD_C", 3)])
        candidates = identify_archive_candidates(records)
        self.assertEqual(candidates[0]["tier"], TIER_HOT)

    def test_hot_action_is_archive_or_compress(self):
        records = self._records([("HOT_X", 100)])
        candidates = identify_archive_candidates(records)
        self.assertEqual(candidates[0]["recommended_action"], "archive_or_compress")

    def test_warm_action_is_review_and_prune(self):
        records = self._records([("WARM_X", 15)])
        candidates = identify_archive_candidates(records)
        self.assertEqual(candidates[0]["recommended_action"], "review_and_prune")

    def test_cold_action_is_low_priority_review(self):
        records = self._records([("COLD_X", 3)])
        candidates = identify_archive_candidates(records)
        self.assertEqual(candidates[0]["recommended_action"], "low_priority_review")

    def test_all_candidates_have_advisory_true(self):
        records = self._records([("HOT_A", 60), ("WARM_B", 15)])
        for cand in identify_archive_candidates(records):
            self.assertTrue(cand["advisory"])

    def test_max_candidates_respected(self):
        spec = [(f"FOLDER_{i:02}", 60) for i in range(30)]
        records = self._records(spec)
        candidates = identify_archive_candidates(records, max_candidates=5)
        self.assertLessEqual(len(candidates), 5)

    def test_within_tier_sorted_by_note_count_desc(self):
        records = self._records([("HOT_SMALL", 51), ("HOT_BIG", 200), ("HOT_MED", 100)])
        candidates = identify_archive_candidates(records)
        hot = [c for c in candidates if c["tier"] == TIER_HOT]
        counts = [c["note_count"] for c in hot]
        self.assertEqual(counts, sorted(counts, reverse=True))


# ---------------------------------------------------------------------------
# TestBuildMemoryDebtStatus
# ---------------------------------------------------------------------------

class TestBuildMemoryDebtStatus(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_writes_three_json_files(self):
        vault = _make_vault(self.tmp, {"FOLDER_A": 5, "FOLDER_B": 3})
        out_dir = self.tmp / "out"
        build_memory_debt_status(vault_dir=vault, output_dir=out_dir)
        self.assertTrue((out_dir / "memory_debt_status.json").exists())
        self.assertTrue((out_dir / "memory_hotspots.json").exists())
        self.assertTrue((out_dir / "memory_archive_plan.json").exists())

    def test_status_total_notes_correct(self):
        vault = _make_vault(self.tmp, {"A": 10, "B": 5})
        out_dir = self.tmp / "out"
        result = build_memory_debt_status(vault_dir=vault, output_dir=out_dir)
        self.assertEqual(result["total_notes"], 15)

    def test_debt_health_critical_above_threshold(self):
        # Create 810 notes split across folders
        folders = {f"FOLDER_{i:03}": 81 for i in range(10)}  # 810 total
        vault = _make_vault(self.tmp, folders)
        out_dir = self.tmp / "out"
        result = build_memory_debt_status(vault_dir=vault, output_dir=out_dir)
        self.assertEqual(result["debt_health"], "CRITICAL")

    def test_debt_health_normal_below_threshold(self):
        vault = _make_vault(self.tmp, {"FOLDER_A": 10, "FOLDER_B": 5})
        out_dir = self.tmp / "out"
        result = build_memory_debt_status(vault_dir=vault, output_dir=out_dir)
        self.assertEqual(result["debt_health"], "NORMAL")

    def test_hot_folder_count_correct(self):
        vault = _make_vault(self.tmp, {"BIG": 60, "SMALL": 5})
        out_dir = self.tmp / "out"
        result = build_memory_debt_status(vault_dir=vault, output_dir=out_dir)
        self.assertEqual(result["hot_folder_count"], 1)

    def test_safety_all_false(self):
        vault = _make_vault(self.tmp, {"A": 2})
        out_dir = self.tmp / "out"
        result = build_memory_debt_status(vault_dir=vault, output_dir=out_dir)
        for v in result["safety"].values():
            self.assertFalse(v)

    def test_archive_candidate_count_excludes_active(self):
        vault = _make_vault(self.tmp, {"05_ACTIVE_FRONTIERS": 100, "BIG_OTHER": 100})
        out_dir = self.tmp / "out"
        result = build_memory_debt_status(vault_dir=vault, output_dir=out_dir)
        # Only BIG_OTHER should be a candidate
        self.assertEqual(result["archive_candidate_count"], 1)

    def test_empty_vault_produces_valid_output(self):
        vault = self.tmp / "empty_vault"
        vault.mkdir()
        out_dir = self.tmp / "out"
        result = build_memory_debt_status(vault_dir=vault, output_dir=out_dir)
        self.assertEqual(result["total_notes"], 0)
        self.assertEqual(result["debt_health"], "NORMAL")

    def test_hotspots_json_contains_all_folders(self):
        vault = _make_vault(self.tmp, {"A": 5, "B": 3, "C": 1})
        out_dir = self.tmp / "out"
        build_memory_debt_status(vault_dir=vault, output_dir=out_dir)
        data = json.loads((out_dir / "memory_hotspots.json").read_text())
        self.assertEqual(len(data["folders"]), 3)

    def test_archive_plan_json_advisory_flag(self):
        vault = _make_vault(self.tmp, {"BIG": 100})
        out_dir = self.tmp / "out"
        build_memory_debt_status(vault_dir=vault, output_dir=out_dir)
        data = json.loads((out_dir / "memory_archive_plan.json").read_text())
        self.assertIn("Advisory", data["advisory"])


# ---------------------------------------------------------------------------
# TestReadOnlyChecks
# ---------------------------------------------------------------------------

class TestReadOnlyChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_status_check_not_run(self):
        result = memory_debt_status_check(output_dir=self.tmp)
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertFalse(result["vault_mutated"])

    def test_hotspots_check_not_run(self):
        result = memory_hotspots_check(output_dir=self.tmp)
        self.assertEqual(result["status"], "NOT_RUN")

    def test_archive_plan_check_not_run(self):
        result = memory_archive_plan_check(output_dir=self.tmp)
        self.assertEqual(result["status"], "NOT_RUN")

    def test_status_check_ready_after_build(self):
        vault = _make_vault(self.tmp, {"A": 5})
        out_dir = self.tmp / "out"
        build_memory_debt_status(vault_dir=vault, output_dir=out_dir)
        result = memory_debt_status_check(output_dir=out_dir)
        self.assertEqual(result["status"], "READY")

    def test_hotspots_check_ready_after_build(self):
        vault = _make_vault(self.tmp, {"A": 5})
        out_dir = self.tmp / "out"
        build_memory_debt_status(vault_dir=vault, output_dir=out_dir)
        result = memory_hotspots_check(output_dir=out_dir)
        self.assertEqual(result["status"], "READY")

    def test_archive_plan_check_ready_after_build(self):
        vault = _make_vault(self.tmp, {"A": 5})
        out_dir = self.tmp / "out"
        build_memory_debt_status(vault_dir=vault, output_dir=out_dir)
        result = memory_archive_plan_check(output_dir=out_dir)
        self.assertEqual(result["status"], "READY")

    def test_vault_mutated_always_false_in_checks(self):
        r1 = memory_debt_status_check(output_dir=self.tmp)
        r2 = memory_hotspots_check(output_dir=self.tmp)
        r3 = memory_archive_plan_check(output_dir=self.tmp)
        self.assertFalse(r1.get("vault_mutated", True))
        self.assertFalse(r2.get("vault_mutated", True))
        self.assertFalse(r3.get("vault_mutated", True))

    def test_checks_do_not_write_to_output_dir(self):
        before = set(self.tmp.iterdir())
        memory_debt_status_check(output_dir=self.tmp)
        memory_hotspots_check(output_dir=self.tmp)
        memory_archive_plan_check(output_dir=self.tmp)
        after = set(self.tmp.iterdir())
        self.assertEqual(before, after)

    def test_status_check_returns_correct_fields(self):
        vault = _make_vault(self.tmp, {"BIG": 60, "SMALL": 3})
        out_dir = self.tmp / "out"
        build_memory_debt_status(vault_dir=vault, output_dir=out_dir)
        result = memory_debt_status_check(output_dir=out_dir)
        self.assertIn("debt_health", result)
        self.assertIn("total_notes", result)
        self.assertIn("hot_folder_count", result)
        self.assertIn("archive_candidate_count", result)

    def test_top_folders_in_hotspots_check(self):
        vault = _make_vault(self.tmp, {"FOLDER_A": 30, "FOLDER_B": 20, "FOLDER_C": 5})
        out_dir = self.tmp / "out"
        build_memory_debt_status(vault_dir=vault, output_dir=out_dir)
        result = memory_hotspots_check(output_dir=out_dir)
        self.assertLessEqual(len(result["top_folders"]), 10)
        self.assertEqual(result["top_folders"][0]["folder"], "FOLDER_A")


class TestRegistryAwareActiveMetrics(unittest.TestCase):
    def test_registered_and_archived_paths_are_excluded_from_active_health(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            vault = tmp / "vault"
            active = vault / "01_ACTIVE"
            active.mkdir(parents=True)
            for i in range(DEBT_WARN - 1):
                (active / f"active_{i:03}.md").write_text("# active\n", encoding="utf-8")

            archived = vault / "69_COMPRESSION_EXECUTOR" / "ARCHIVED_DUPLICATES" / "bridge_syntheses"
            archived.mkdir(parents=True)
            (archived / "ARCHIVED_DUP.md").write_text("# archived\n", encoding="utf-8")

            secondary = vault / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "bridge_syntheses"
            secondary.mkdir(parents=True)
            (secondary / "BRIDGE-DISCOVERY-TEST-aabbccdd.md").write_text("# registered\n", encoding="utf-8")

            outputs = tmp / "outputs"
            reg_dir = outputs / "secondary_memory_debt_reducer"
            reg_dir.mkdir(parents=True)
            reg_dir.joinpath("secondary_reduction_registry.json").write_text(json.dumps({
                "50_EXTERNAL_RESEARCH\\INGESTION_QUEUE\\bridge_syntheses\\BRIDGE-DISCOVERY-TEST-aabbccdd.md": {
                    "source_path": "50_EXTERNAL_RESEARCH\\INGESTION_QUEUE\\bridge_syntheses\\BRIDGE-DISCOVERY-TEST-aabbccdd.md"
                }
            }), encoding="utf-8")

            status = build_memory_debt_status(vault_dir=vault, output_dir=outputs / "memory_debt_observatory")
            self.assertEqual(status["raw_note_count"], DEBT_WARN + 1)
            self.assertEqual(status["isolated_note_count"], 2)
            self.assertEqual(status["active_note_count"], DEBT_WARN - 1)
            self.assertEqual(status["total_notes"], DEBT_WARN - 1)
            self.assertEqual(status["debt_health"], "NORMAL")


if __name__ == "__main__":
    unittest.main()
