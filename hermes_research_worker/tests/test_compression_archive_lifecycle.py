"""Tests for compression_archive_lifecycle.py (Phase 61B)."""
import json
import unittest
from pathlib import Path
import tempfile

from compression_archive_lifecycle import (
    ATYPE_BRIDGE,
    ATYPE_DISCOVERY,
    ATYPE_UNKNOWN,
    ARCHIVE_REGISTRY_FILE,
    ARCHIVE_STATUS_FILE,
    ARCHIVE_PLAN_FILE,
    assign_debt_health,
    extract_cluster_key,
    classify_archive_candidate,
    scan_archive_candidates,
    count_total_vault_notes,
    build_archive_plan,
    apply_archive_registry,
    build_compression_archive_status,
    compression_archive_status_check,
    compression_archive_plan_check,
    compression_archive_registry_check,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_vault(tmp: Path, structure: dict[str, list[str]]) -> Path:
    """Create temp vault: structure = {rel_path: [stem, ...]}."""
    vault = tmp / "vault"
    vault.mkdir()
    for rel_dir, stems in structure.items():
        d = vault / rel_dir
        d.mkdir(parents=True, exist_ok=True)
        for stem in stems:
            (d / f"{stem}.md").write_text(f"# {stem}", encoding="utf-8")
    return vault


def _make_archived_dup_vault(tmp: Path) -> tuple[Path, int]:
    """Vault with a realistic ARCHIVED_DUPLICATES structure."""
    bridge_stems = [
        f"BRIDGE-BTC-MOMENTUM-abc123-{i}" for i in range(5)
    ]
    disco_stems = [
        f"DISCOVERY-ETH-MEAN_REVERSION-def456-{i}" for i in range(3)
    ]
    vault = _make_vault(tmp, {
        "69_COMPRESSION_EXECUTOR/ARCHIVED_DUPLICATES/bridge_syntheses": bridge_stems,
        "69_COMPRESSION_EXECUTOR/ARCHIVED_DUPLICATES/discovery_candidates": disco_stems,
        "00_DASHBOARD": ["MAIN"],
        "05_ACTIVE_FRONTIERS": ["FRONTIER_BTC"],
    })
    return vault, len(bridge_stems) + len(disco_stems)


# ---------------------------------------------------------------------------
# TestExtractClusterKey
# ---------------------------------------------------------------------------

class TestExtractClusterKey(unittest.TestCase):

    def test_bridge_with_hash(self):
        stem = "BRIDGE-BTC-MOMENTUM-abc123def"
        self.assertEqual(extract_cluster_key(stem), "MOMENTUM")

    def test_discovery_with_hash(self):
        stem = "DISCOVERY-ETH-MEAN_REVERSION-1a2b3c4d"
        self.assertEqual(extract_cluster_key(stem), "MEAN_REVERSION")

    def test_bridge_with_numeric_suffix(self):
        stem = "BRIDGE-BTC-TREND-aabbccdd-2"
        self.assertEqual(extract_cluster_key(stem), "TREND")

    def test_discovery_with_numeric_suffix(self):
        stem = "DISCOVERY-SOL-BREAKOUT-112233445566-1"
        self.assertEqual(extract_cluster_key(stem), "BREAKOUT")

    def test_multi_word_cluster(self):
        stem = "BRIDGE-AAPL-MEAN-REVERSION-abc1234567"
        self.assertEqual(extract_cluster_key(stem), "MEAN-REVERSION")

    def test_fallback_strips_last_token(self):
        # Does not match _CLUSTER_RE — fallback path splits on last '-'
        stem = "RANDOM-NOTE-hashXYZ"
        result = extract_cluster_key(stem)
        self.assertEqual(result, "RANDOM-NOTE")

    def test_no_dash_passthrough(self):
        stem = "PLAIN_NOTE"
        self.assertEqual(extract_cluster_key(stem), "PLAIN_NOTE")

    def test_short_hash_below_six_chars(self):
        # Hash is only 5 chars — should fall to fallback
        stem = "BRIDGE-BTC-X-abc12"
        result = extract_cluster_key(stem)
        # fallback splits on last '-': "BRIDGE-BTC-X"
        self.assertEqual(result, "BRIDGE-BTC-X")

    def test_exactly_six_char_hash(self):
        stem = "BRIDGE-BTC-KLINE-abcdef"
        self.assertEqual(extract_cluster_key(stem), "KLINE")

    def test_twelve_char_hash(self):
        stem = "DISCOVERY-ETH-SIGNAL-abcdef012345"
        self.assertEqual(extract_cluster_key(stem), "SIGNAL")


# ---------------------------------------------------------------------------
# TestClassifyArchiveCandidate
# ---------------------------------------------------------------------------

class TestClassifyArchiveCandidate(unittest.TestCase):

    def test_bridge_syntheses(self):
        self.assertEqual(classify_archive_candidate("bridge_syntheses"), ATYPE_BRIDGE)

    def test_discovery_candidates(self):
        self.assertEqual(classify_archive_candidate("discovery_candidates"), ATYPE_DISCOVERY)

    def test_unknown_subdir(self):
        self.assertEqual(classify_archive_candidate("other_folder"), ATYPE_UNKNOWN)

    def test_empty_string(self):
        self.assertEqual(classify_archive_candidate(""), ATYPE_UNKNOWN)

    def test_partial_match_not_accepted(self):
        self.assertEqual(classify_archive_candidate("bridge"), ATYPE_UNKNOWN)


# ---------------------------------------------------------------------------
# TestAssignDebtHealth
# ---------------------------------------------------------------------------

class TestAssignDebtHealth(unittest.TestCase):

    def test_normal(self):
        self.assertEqual(assign_debt_health(0), "NORMAL")
        self.assertEqual(assign_debt_health(399), "NORMAL")

    def test_warning(self):
        self.assertEqual(assign_debt_health(400), "WARNING")
        self.assertEqual(assign_debt_health(599), "WARNING")

    def test_high(self):
        self.assertEqual(assign_debt_health(600), "HIGH")
        self.assertEqual(assign_debt_health(799), "HIGH")

    def test_critical(self):
        self.assertEqual(assign_debt_health(800), "CRITICAL")
        self.assertEqual(assign_debt_health(935), "CRITICAL")


# ---------------------------------------------------------------------------
# TestScanArchiveCandidates
# ---------------------------------------------------------------------------

class TestScanArchiveCandidates(unittest.TestCase):

    def test_returns_empty_when_no_archive_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            vault.mkdir()
            result = scan_archive_candidates(vault)
            self.assertEqual(result, [])

    def test_scans_bridge_subdir(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, total = _make_archived_dup_vault(Path(tmp))
            result = scan_archive_candidates(vault)
            self.assertEqual(len(result), total)

    def test_bridge_type_assigned(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_archived_dup_vault(Path(tmp))
            result = scan_archive_candidates(vault)
            bridges = [r for r in result if r["subdir"] == "bridge_syntheses"]
            self.assertTrue(all(r["archive_type"] == ATYPE_BRIDGE for r in bridges))

    def test_discovery_type_assigned(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_archived_dup_vault(Path(tmp))
            result = scan_archive_candidates(vault)
            discos = [r for r in result if r["subdir"] == "discovery_candidates"]
            self.assertTrue(all(r["archive_type"] == ATYPE_DISCOVERY for r in discos))

    def test_record_has_required_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_archived_dup_vault(Path(tmp))
            result = scan_archive_candidates(vault)
            for rec in result:
                for key in ("stem", "subdir", "archive_type", "cluster_key", "source_path"):
                    self.assertIn(key, rec)

    def test_source_path_is_relative(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_archived_dup_vault(Path(tmp))
            result = scan_archive_candidates(vault)
            for rec in result:
                self.assertFalse(Path(rec["source_path"]).is_absolute())

    def test_non_md_files_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            d = vault / "69_COMPRESSION_EXECUTOR/ARCHIVED_DUPLICATES/bridge_syntheses"
            d.mkdir(parents=True)
            (d / "NOTE.md").write_text("# note", encoding="utf-8")
            (d / "NOTE.txt").write_text("text", encoding="utf-8")
            result = scan_archive_candidates(vault)
            self.assertEqual(len(result), 1)

    def test_unknown_subdir_classified_unknown(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            d = vault / "69_COMPRESSION_EXECUTOR/ARCHIVED_DUPLICATES/other_stuff"
            d.mkdir(parents=True)
            (d / "X.md").write_text("# X", encoding="utf-8")
            result = scan_archive_candidates(vault)
            self.assertEqual(result[0]["archive_type"], ATYPE_UNKNOWN)

    def test_custom_rel_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            custom = "CUSTOM/ARC"
            d = vault / custom / "bridge_syntheses"
            d.mkdir(parents=True)
            (d / "NOTE.md").write_text("# note", encoding="utf-8")
            result = scan_archive_candidates(vault, archived_duplicates_rel=custom)
            self.assertEqual(len(result), 1)


# ---------------------------------------------------------------------------
# TestCountTotalVaultNotes
# ---------------------------------------------------------------------------

class TestCountTotalVaultNotes(unittest.TestCase):

    def test_empty_vault(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            vault.mkdir()
            self.assertEqual(count_total_vault_notes(vault), 0)

    def test_counts_nested_md(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = _make_vault(Path(tmp), {
                "folderA": ["A1", "A2"],
                "folderB": ["B1"],
            })
            self.assertEqual(count_total_vault_notes(vault), 3)

    def test_nonexistent_vault(self):
        self.assertEqual(count_total_vault_notes(Path("/nonexistent/xyz")), 0)


# ---------------------------------------------------------------------------
# TestBuildArchivePlan
# ---------------------------------------------------------------------------

class TestBuildArchivePlan(unittest.TestCase):

    def _candidates(self, stems):
        return [{"stem": s, "subdir": "bridge_syntheses",
                 "archive_type": ATYPE_BRIDGE, "cluster_key": s,
                 "source_path": f"path/{s}.md"} for s in stems]

    def test_all_pending_when_registry_empty(self):
        cands = self._candidates(["A", "B", "C"])
        plan = build_archive_plan(cands, {})
        self.assertEqual(len(plan), 3)

    def test_already_registered_excluded(self):
        cands = self._candidates(["A", "B", "C"])
        registry = {"A": {}, "B": {}}
        plan = build_archive_plan(cands, registry)
        self.assertEqual(len(plan), 1)
        self.assertEqual(plan[0]["stem"], "C")

    def test_all_registered_returns_empty(self):
        cands = self._candidates(["A", "B"])
        registry = {"A": {}, "B": {}}
        self.assertEqual(build_archive_plan(cands, registry), [])

    def test_empty_candidates_returns_empty(self):
        self.assertEqual(build_archive_plan([], {"A": {}}), [])


# ---------------------------------------------------------------------------
# TestApplyArchiveRegistry
# ---------------------------------------------------------------------------

class TestApplyArchiveRegistry(unittest.TestCase):

    def _plan(self, stems):
        return [{"stem": s, "subdir": "bridge_syntheses",
                 "archive_type": ATYPE_BRIDGE, "cluster_key": s,
                 "source_path": f"path/{s}.md"} for s in stems]

    def test_dry_run_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            result = apply_archive_registry(self._plan(["A"]), out, operator_approved=False)
            self.assertEqual(result["status"], "DRY_RUN")
            self.assertEqual(result["newly_registered"], 0)
            self.assertFalse((out / ARCHIVE_REGISTRY_FILE).exists())

    def test_dry_run_safety_flags_all_false(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = apply_archive_registry(self._plan(["A"]), Path(tmp), operator_approved=False)
            for v in result["safety"].values():
                self.assertFalse(v)

    def test_apply_registers_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            result = apply_archive_registry(self._plan(["A", "B"]), out, operator_approved=True)
            self.assertEqual(result["status"], "APPLIED")
            self.assertEqual(result["newly_registered"], 2)
            registry = json.loads((out / ARCHIVE_REGISTRY_FILE).read_text())
            self.assertIn("A", registry)
            self.assertIn("B", registry)

    def test_apply_append_only_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            apply_archive_registry(self._plan(["A"]), out, operator_approved=True)
            # Apply again with overlapping plan
            result = apply_archive_registry(self._plan(["A", "B"]), out, operator_approved=True)
            self.assertEqual(result["newly_registered"], 1)
            registry = json.loads((out / ARCHIVE_REGISTRY_FILE).read_text())
            self.assertEqual(len(registry), 2)

    def test_apply_records_operator_approved(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            apply_archive_registry(self._plan(["X"]), out, operator_approved=True)
            registry = json.loads((out / ARCHIVE_REGISTRY_FILE).read_text())
            self.assertTrue(registry["X"]["operator_approved"])

    def test_apply_records_all_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            plan = [{"stem": "S1", "subdir": "bridge_syntheses",
                     "archive_type": ATYPE_BRIDGE, "cluster_key": "CK",
                     "source_path": "path/S1.md"}]
            apply_archive_registry(plan, out, operator_approved=True)
            registry = json.loads((out / ARCHIVE_REGISTRY_FILE).read_text())
            entry = registry["S1"]
            self.assertEqual(entry["archive_type"], ATYPE_BRIDGE)
            self.assertEqual(entry["cluster_key"], "CK")
            self.assertEqual(entry["source_path"], "path/S1.md")
            self.assertIn("registered_at", entry)

    def test_apply_safety_flags_all_false(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = apply_archive_registry(self._plan(["A"]), Path(tmp), operator_approved=True)
            for v in result["safety"].values():
                self.assertFalse(v)


# ---------------------------------------------------------------------------
# TestBuildCompressionArchiveStatus
# ---------------------------------------------------------------------------

class TestBuildCompressionArchiveStatus(unittest.TestCase):

    def test_dry_run_writes_plan_and_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, total = _make_archived_dup_vault(Path(tmp))
            out = Path(tmp) / "out"
            result = build_compression_archive_status(vault, out, operator_approved=False)
            self.assertTrue((out / ARCHIVE_PLAN_FILE).exists())
            self.assertTrue((out / ARCHIVE_STATUS_FILE).exists())

    def test_dry_run_does_not_populate_registry(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_archived_dup_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_compression_archive_status(vault, out, operator_approved=False)
            # Registry may exist but must be empty (or not exist)
            reg_path = out / ARCHIVE_REGISTRY_FILE
            if reg_path.exists():
                registry = json.loads(reg_path.read_text())
                self.assertEqual(registry, {})

    def test_apply_populates_registry(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, total = _make_archived_dup_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_compression_archive_status(vault, out, operator_approved=True)
            registry = json.loads((out / ARCHIVE_REGISTRY_FILE).read_text())
            self.assertEqual(len(registry), total)

    def test_pending_count_zero_after_apply(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_archived_dup_vault(Path(tmp))
            out = Path(tmp) / "out"
            result = build_compression_archive_status(vault, out, operator_approved=True)
            self.assertEqual(result["pending_count"], 0)

    def test_health_before_critical_with_large_vault(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Build vault with 800+ notes to trigger CRITICAL
            stems = [f"NOTE_{i}" for i in range(810)]
            vault = _make_vault(Path(tmp), {"misc": stems})
            # Add small archived_duplicates
            arc = vault / "69_COMPRESSION_EXECUTOR/ARCHIVED_DUPLICATES/bridge_syntheses"
            arc.mkdir(parents=True)
            (arc / "B1.md").write_text("# B1", encoding="utf-8")
            out = Path(tmp) / "out"
            result = build_compression_archive_status(vault, out)
            self.assertEqual(result["health_before_registration"], "CRITICAL")

    def test_total_vault_notes_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, total = _make_archived_dup_vault(Path(tmp))
            out = Path(tmp) / "out"
            result = build_compression_archive_status(vault, out)
            self.assertEqual(result["total_vault_notes"], result["total_archived"] + 2)  # 2 non-archive notes

    def test_type_counts_populated(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_archived_dup_vault(Path(tmp))
            out = Path(tmp) / "out"
            result = build_compression_archive_status(vault, out)
            self.assertIn(ATYPE_BRIDGE, result["archive_type_counts"])
            self.assertIn(ATYPE_DISCOVERY, result["archive_type_counts"])

    def test_safety_flags_always_false(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_archived_dup_vault(Path(tmp))
            out = Path(tmp) / "out"
            result = build_compression_archive_status(vault, out, operator_approved=True)
            for v in result["safety"].values():
                self.assertFalse(v)

    def test_empty_archived_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = _make_vault(Path(tmp), {"00_DASHBOARD": ["NOTE"]})
            out = Path(tmp) / "out"
            result = build_compression_archive_status(vault, out)
            self.assertEqual(result["total_archived"], 0)
            self.assertEqual(result["pending_count"], 0)

    def test_incremental_apply_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, total = _make_archived_dup_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_compression_archive_status(vault, out, operator_approved=True)
            result2 = build_compression_archive_status(vault, out, operator_approved=True)
            self.assertEqual(result2["total_registered"], total)
            self.assertEqual(result2["pending_count"], 0)


# ---------------------------------------------------------------------------
# TestReadOnlyChecks
# ---------------------------------------------------------------------------

class TestReadOnlyChecks(unittest.TestCase):

    def test_status_check_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = compression_archive_status_check(Path(tmp))
            self.assertEqual(result["status"], "NOT_RUN")
            self.assertFalse(result["vault_mutated"])

    def test_plan_check_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = compression_archive_plan_check(Path(tmp))
            self.assertEqual(result["status"], "NOT_RUN")
            self.assertFalse(result["vault_mutated"])

    def test_registry_check_not_applied(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = compression_archive_registry_check(Path(tmp))
            self.assertEqual(result["status"], "NOT_APPLIED")
            self.assertEqual(result["total_registered"], 0)
            self.assertFalse(result["vault_mutated"])

    def test_status_check_after_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, total = _make_archived_dup_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_compression_archive_status(vault, out)
            result = compression_archive_status_check(out)
            self.assertEqual(result["status"], "READY")
            self.assertEqual(result["total_archived"], total)
            self.assertFalse(result["vault_mutated"])

    def test_plan_check_after_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, total = _make_archived_dup_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_compression_archive_status(vault, out)
            result = compression_archive_plan_check(out)
            self.assertEqual(result["status"], "READY")
            self.assertEqual(result["total_candidates"], total)
            self.assertFalse(result["vault_mutated"])

    def test_registry_check_after_apply(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, total = _make_archived_dup_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_compression_archive_status(vault, out, operator_approved=True)
            result = compression_archive_registry_check(out)
            self.assertEqual(result["status"], "APPLIED")
            self.assertEqual(result["total_registered"], total)
            self.assertFalse(result["vault_mutated"])

    def test_registry_check_type_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_archived_dup_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_compression_archive_status(vault, out, operator_approved=True)
            result = compression_archive_registry_check(out)
            self.assertIn(ATYPE_BRIDGE, result["type_counts"])
            self.assertIn(ATYPE_DISCOVERY, result["type_counts"])

    def test_status_check_health_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_archived_dup_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_compression_archive_status(vault, out)
            result = compression_archive_status_check(out)
            self.assertIn(result["health_before"], ("NORMAL", "WARNING", "HIGH", "CRITICAL"))
            self.assertIn(result["health_after"], ("NORMAL", "WARNING", "HIGH", "CRITICAL"))

    def test_plan_check_top_pending_capped(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_archived_dup_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_compression_archive_status(vault, out)
            result = compression_archive_plan_check(out)
            self.assertLessEqual(len(result["top_pending"]), 10)


if __name__ == "__main__":
    unittest.main()
