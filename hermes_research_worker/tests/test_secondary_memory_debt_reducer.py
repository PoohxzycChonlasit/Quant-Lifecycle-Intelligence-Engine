"""Tests for secondary_memory_debt_reducer.py (Phase 61C)."""
import json
import tempfile
import unittest
from pathlib import Path

from secondary_memory_debt_reducer import (
    RTYPE_INGESTION_ARTIFACT,
    RTYPE_INTAKE_TEST,
    PROTECTED_SOURCE_SUBDIRS,
    SECONDARY_REGISTRY_FILE,
    SECONDARY_STATUS_FILE,
    SECONDARY_PLAN_FILE,
    assign_debt_health,
    is_bridge_discovery_artifact,
    is_intake_test_artifact,
    is_protected_source_subdir,
    classify_reduction_candidate,
    load_prior_registry_stems,
    scan_reduction_candidates,
    count_total_vault_notes,
    build_reduction_plan,
    apply_reduction_registry,
    build_secondary_memory_status,
    secondary_memory_status_check,
    secondary_memory_plan_check,
    secondary_memory_registry_check,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_vault(tmp: Path, structure: dict[str, list[str]]) -> Path:
    """Create temp vault with structure = {rel_dir: [stems]}."""
    vault = tmp / "vault"
    vault.mkdir()
    for rel_dir, stems in structure.items():
        d = vault / rel_dir
        d.mkdir(parents=True, exist_ok=True)
        for stem in stems:
            (d / f"{stem}.md").write_text(f"# {stem}", encoding="utf-8")
    return vault


def _iq(subdir: str = "bridge_syntheses") -> str:
    return f"50_EXTERNAL_RESEARCH/INGESTION_QUEUE/{subdir}"


def _make_iq_vault(tmp: Path) -> tuple[Path, int]:
    """Vault with realistic INGESTION_QUEUE artifacts plus protected notes."""
    bridge_stems = [f"BRIDGE-BTC-MOMENTUM-abc{i:03d}def456" for i in range(5)]
    disco_stems  = [f"DISCOVERY-ETH-MEAN-123abc{i:03d}456" for i in range(3)]
    intake_stems = [
        "INTAKE-BRIDGE_AFTER_TEST-fc65684f1915",
        "INTAKE-MANUAL_TEST_SIGNAL-5cb75459c722",
        "INTAKE-MANUAL_URL_TEST-902c6bc5fcd4",
    ]
    # INTAKE notes go directly in INGESTION_QUEUE root (not in a subdir)
    vault = _make_vault(tmp, {
        "50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses":     bridge_stems,
        "50_EXTERNAL_RESEARCH/INGESTION_QUEUE/discovery_candidates": disco_stems,
        "50_EXTERNAL_RESEARCH/INGESTION_QUEUE":                      intake_stems,
        "50_EXTERNAL_RESEARCH/GITHUB":      ["GH-AVELLANEDA_STOIKOV-abc123"],
        "50_EXTERNAL_RESEARCH/POLYMARKET":  ["PM-ELECTION-2026-abc"],
        "50_EXTERNAL_RESEARCH/YOUTUBE":     ["YT-MICROSTRUCTURE-101-abc"],
        "55_QUANT_LEARNING_OS":             ["LEARNING_INTRO"],
        "56_QUANT_REASONING_LAYER":         ["REASONING_BASE"],
        "57_DECISION_MEMORY":               ["DECISION_BTC_LONG"],
        "00_DASHBOARD":                     ["MAIN"],
    })
    total_candidates = len(bridge_stems) + len(disco_stems) + len(intake_stems)
    return vault, total_candidates


# ---------------------------------------------------------------------------
# TestAssignDebtHealth
# ---------------------------------------------------------------------------

class TestAssignDebtHealth(unittest.TestCase):

    def test_normal(self):
        self.assertEqual(assign_debt_health(0), "NORMAL")
        self.assertEqual(assign_debt_health(399), "NORMAL")

    def test_warning(self):
        self.assertEqual(assign_debt_health(400), "WARNING")
        self.assertEqual(assign_debt_health(557), "WARNING")
        self.assertEqual(assign_debt_health(599), "WARNING")

    def test_high(self):
        self.assertEqual(assign_debt_health(600), "HIGH")
        self.assertEqual(assign_debt_health(679), "HIGH")
        self.assertEqual(assign_debt_health(799), "HIGH")

    def test_critical(self):
        self.assertEqual(assign_debt_health(800), "CRITICAL")
        self.assertEqual(assign_debt_health(1013), "CRITICAL")


# ---------------------------------------------------------------------------
# TestStemPatterns
# ---------------------------------------------------------------------------

class TestIsBridgeDiscoveryArtifact(unittest.TestCase):

    def test_bridge_prefix(self):
        self.assertTrue(is_bridge_discovery_artifact("BRIDGE-BTC-MOMENTUM-abc123def"))

    def test_discovery_prefix(self):
        self.assertTrue(is_bridge_discovery_artifact("DISCOVERY-ETH-MEAN-abc123"))

    def test_case_insensitive(self):
        self.assertTrue(is_bridge_discovery_artifact("bridge-btc-X-abc123"))
        self.assertTrue(is_bridge_discovery_artifact("discovery-eth-Y-abc"))

    def test_github_note_not_matched(self):
        self.assertFalse(is_bridge_discovery_artifact("GH-AUTHOR-REPO-abc123"))

    def test_intake_not_matched(self):
        self.assertFalse(is_bridge_discovery_artifact("INTAKE-MANUAL_TEST_SIGNAL-abc123"))

    def test_plain_note_not_matched(self):
        self.assertFalse(is_bridge_discovery_artifact("DECISION_BTC_LONG"))


class TestIsIntakeTestArtifact(unittest.TestCase):

    def test_bridge_after_test(self):
        # INTAKE-BRIDGE_AFTER_TEST-fc65684f1915
        self.assertTrue(is_intake_test_artifact("INTAKE-BRIDGE_AFTER_TEST-fc65684f1915"))

    def test_manual_test_signal(self):
        # INTAKE-MANUAL_TEST_SIGNAL-5cb75459c722
        self.assertTrue(is_intake_test_artifact("INTAKE-MANUAL_TEST_SIGNAL-5cb75459c722"))

    def test_manual_url_test(self):
        # INTAKE-MANUAL_URL_TEST-902c6bc5fcd4
        self.assertTrue(is_intake_test_artifact("INTAKE-MANUAL_URL_TEST-902c6bc5fcd4"))

    def test_real_intake_not_matched(self):
        self.assertFalse(is_intake_test_artifact("INTAKE-ORDERBOOK_IMBALANCE-abc123"))

    def test_non_intake_not_matched(self):
        self.assertFalse(is_intake_test_artifact("DECISION_TEST_PROPOSAL"))


# ---------------------------------------------------------------------------
# TestIsProtectedSourceSubdir
# ---------------------------------------------------------------------------

class TestIsProtectedSourceSubdir(unittest.TestCase):

    def test_github_protected(self):
        self.assertTrue(is_protected_source_subdir(Path("GITHUB/GH-NOTE.md")))

    def test_polymarket_protected(self):
        self.assertTrue(is_protected_source_subdir(Path("POLYMARKET/PM-NOTE.md")))

    def test_youtube_protected(self):
        self.assertTrue(is_protected_source_subdir(Path("YOUTUBE/YT-NOTE.md")))

    def test_blogs_protected(self):
        self.assertTrue(is_protected_source_subdir(Path("BLOGS/BLOG-NOTE.md")))

    def test_watchlists_protected(self):
        self.assertTrue(is_protected_source_subdir(Path("WATCHLISTS/LIST-NOTE.md")))

    def test_x_threads_protected(self):
        self.assertTrue(is_protected_source_subdir(Path("X_THREADS/THREAD-NOTE.md")))

    def test_learning_queue_protected(self):
        self.assertTrue(is_protected_source_subdir(Path("LEARNING_QUEUE/ITEM.md")))

    def test_bridge_syntheses_not_protected(self):
        self.assertFalse(is_protected_source_subdir(Path("bridge_syntheses/BRIDGE-X.md")))

    def test_direct_file_not_protected(self):
        # File directly in INGESTION_QUEUE (no subdir) — not in a protected subdir
        self.assertFalse(is_protected_source_subdir(Path("INTAKE-NOTE.md")))


# ---------------------------------------------------------------------------
# TestClassifyReductionCandidate
# ---------------------------------------------------------------------------

class TestClassifyReductionCandidate(unittest.TestCase):

    def test_bridge_in_bridge_syntheses_eligible(self):
        eligible, rtype = classify_reduction_candidate(
            "BRIDGE-BTC-MOMENTUM-abc123def",
            Path("bridge_syntheses/BRIDGE-BTC-MOMENTUM-abc123def.md"),
        )
        self.assertTrue(eligible)
        self.assertEqual(rtype, RTYPE_INGESTION_ARTIFACT)

    def test_discovery_in_discovery_candidates_eligible(self):
        eligible, rtype = classify_reduction_candidate(
            "DISCOVERY-MOCK-P0-INVENTORY_PRESSURE-abc123",
            Path("discovery_candidates/DISCOVERY-MOCK-P0-INVENTORY_PRESSURE-abc123.md"),
        )
        self.assertTrue(eligible)
        self.assertEqual(rtype, RTYPE_INGESTION_ARTIFACT)

    def test_intake_test_eligible(self):
        eligible, rtype = classify_reduction_candidate(
            "INTAKE-MANUAL_TEST_SIGNAL-5cb75459c722",
            Path("INTAKE-MANUAL_TEST_SIGNAL-5cb75459c722.md"),
        )
        self.assertTrue(eligible)
        self.assertEqual(rtype, RTYPE_INTAKE_TEST)

    def test_bridge_in_github_not_eligible(self):
        # Path beats stem pattern — GITHUB is protected
        eligible, _ = classify_reduction_candidate(
            "BRIDGE-BTC-X-abc123def",
            Path("GITHUB/BRIDGE-BTC-X-abc123def.md"),
        )
        self.assertFalse(eligible)

    def test_real_github_note_not_eligible(self):
        eligible, _ = classify_reduction_candidate(
            "GH-AVELLANEDA_STOIKOV-abc123",
            Path("GITHUB/GH-AVELLANEDA_STOIKOV-abc123.md"),
        )
        self.assertFalse(eligible)

    def test_polymarket_not_eligible(self):
        eligible, _ = classify_reduction_candidate(
            "PM-ELECTION-2026",
            Path("POLYMARKET/PM-ELECTION-2026.md"),
        )
        self.assertFalse(eligible)

    def test_youtube_not_eligible(self):
        eligible, _ = classify_reduction_candidate(
            "YT-MICROSTRUCTURE-101",
            Path("YOUTUBE/YT-MICROSTRUCTURE-101.md"),
        )
        self.assertFalse(eligible)

    def test_real_intake_not_eligible(self):
        eligible, _ = classify_reduction_candidate(
            "INTAKE-ORDERBOOK_SIGNAL-abc123",
            Path("INTAKE-ORDERBOOK_SIGNAL-abc123.md"),
        )
        self.assertFalse(eligible)


# ---------------------------------------------------------------------------
# TestProtectedFolderScanExclusion
# ---------------------------------------------------------------------------

class TestProtectedFolderScanExclusion(unittest.TestCase):
    """scan_reduction_candidates must not return notes from protected folders."""

    def test_quant_learning_os_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = _make_vault(Path(tmp), {
                "55_QUANT_LEARNING_OS": ["BRIDGE-BTC-X-abc123def456"],
                _iq("bridge_syntheses"): ["BRIDGE-ETH-Y-abc123def456"],
            })
            result = scan_reduction_candidates(vault)
            stems = [r["stem"] for r in result]
            self.assertNotIn("BRIDGE-BTC-X-abc123def456", stems)
            self.assertIn("BRIDGE-ETH-Y-abc123def456", stems)

    def test_quant_reasoning_layer_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = _make_vault(Path(tmp), {
                "56_QUANT_REASONING_LAYER": ["DISCOVERY-X-Y-abc123def"],
                _iq("bridge_syntheses"):   ["BRIDGE-Z-W-abc123def456"],
            })
            result = scan_reduction_candidates(vault)
            stems = [r["stem"] for r in result]
            self.assertNotIn("DISCOVERY-X-Y-abc123def", stems)

    def test_decision_memory_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = _make_vault(Path(tmp), {
                "57_DECISION_MEMORY": ["DECISION_BTC_LONG"],
                _iq("bridge_syntheses"): ["BRIDGE-BTC-X-abc123def456"],
            })
            result = scan_reduction_candidates(vault)
            stems = [r["stem"] for r in result]
            self.assertNotIn("DECISION_BTC_LONG", stems)

    def test_github_in_external_research_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = _make_vault(Path(tmp), {
                "50_EXTERNAL_RESEARCH/GITHUB": ["GH-REPO-abc123"],
                _iq("bridge_syntheses"):       ["BRIDGE-X-Y-abc123def456"],
            })
            result = scan_reduction_candidates(vault)
            stems = [r["stem"] for r in result]
            self.assertNotIn("GH-REPO-abc123", stems)
            self.assertIn("BRIDGE-X-Y-abc123def456", stems)

    def test_polymarket_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = _make_vault(Path(tmp), {
                "50_EXTERNAL_RESEARCH/POLYMARKET": ["PM-ELECTION-abc"],
                _iq("bridge_syntheses"):           ["BRIDGE-X-Z-abc123def456"],
            })
            result = scan_reduction_candidates(vault)
            stems = [r["stem"] for r in result]
            self.assertNotIn("PM-ELECTION-abc", stems)

    def test_youtube_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = _make_vault(Path(tmp), {
                "50_EXTERNAL_RESEARCH/YOUTUBE": ["YT-MICROSTRUCTURE-abc"],
                _iq("bridge_syntheses"):        ["BRIDGE-A-B-abc123def456"],
            })
            result = scan_reduction_candidates(vault)
            stems = [r["stem"] for r in result]
            self.assertNotIn("YT-MICROSTRUCTURE-abc", stems)


# ---------------------------------------------------------------------------
# TestScanReductionCandidates
# ---------------------------------------------------------------------------

class TestScanReductionCandidates(unittest.TestCase):

    def test_empty_ingestion_queue(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = _make_vault(Path(tmp), {"00_DASHBOARD": ["NOTE"]})
            self.assertEqual(scan_reduction_candidates(vault), [])

    def test_no_ingestion_queue_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            vault.mkdir()
            self.assertEqual(scan_reduction_candidates(vault), [])

    def test_scans_bridge_and_discovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, total = _make_iq_vault(Path(tmp))
            result = scan_reduction_candidates(vault)
            self.assertEqual(len(result), total)

    def test_record_has_required_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_iq_vault(Path(tmp))
            result = scan_reduction_candidates(vault)
            for rec in result:
                for k in ("stem", "source_path", "reduction_type", "subdir"):
                    self.assertIn(k, rec)

    def test_source_path_is_relative(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_iq_vault(Path(tmp))
            result = scan_reduction_candidates(vault)
            for rec in result:
                self.assertFalse(Path(rec["source_path"]).is_absolute())

    def test_bridge_type_assigned(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_iq_vault(Path(tmp))
            result = scan_reduction_candidates(vault)
            bridges = [r for r in result if r["stem"].startswith("BRIDGE-")]
            self.assertTrue(all(r["reduction_type"] == RTYPE_INGESTION_ARTIFACT for r in bridges))

    def test_intake_test_type_assigned(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_iq_vault(Path(tmp))
            result = scan_reduction_candidates(vault)
            intakes = [r for r in result if r["stem"].startswith("INTAKE-")]
            self.assertTrue(all(r["reduction_type"] == RTYPE_INTAKE_TEST for r in intakes))

    def test_non_md_files_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            d = vault / "50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses"
            d.mkdir(parents=True)
            (d / "BRIDGE-BTC-X-abc123def.md").write_text("# note", encoding="utf-8")
            (d / "BRIDGE-BTC-X-abc123def.txt").write_text("text", encoding="utf-8")
            result = scan_reduction_candidates(vault)
            self.assertEqual(len(result), 1)


# ---------------------------------------------------------------------------
# TestLoadPriorRegistryStems
# ---------------------------------------------------------------------------

class TestLoadPriorRegistryStems(unittest.TestCase):

    def test_empty_paths_return_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            stems = load_prior_registry_stems(
                Path(tmp) / "nonexistent_a.json",
                Path(tmp) / "nonexistent_b.json",
            )
            self.assertEqual(len(stems), 0)

    def test_loads_from_both_registries(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / "reg_a.json"
            b = Path(tmp) / "reg_b.json"
            a.write_text(json.dumps({"STEM_A": {}, "STEM_B": {}}), encoding="utf-8")
            b.write_text(json.dumps({"STEM_C": {}}), encoding="utf-8")
            stems = load_prior_registry_stems(a, b)
            self.assertIn("STEM_A", stems)
            self.assertIn("STEM_B", stems)
            self.assertIn("STEM_C", stems)

    def test_malformed_json_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / "bad.json"
            b = Path(tmp) / "good.json"
            a.write_text("not json", encoding="utf-8")
            b.write_text(json.dumps({"STEM_OK": {}}), encoding="utf-8")
            stems = load_prior_registry_stems(a, b)
            self.assertIn("STEM_OK", stems)


# ---------------------------------------------------------------------------
# TestBuildReductionPlan
# ---------------------------------------------------------------------------

class TestBuildReductionPlan(unittest.TestCase):

    def _cands(self, items):
        """items = [(stem, source_path)]"""
        return [{"stem": s, "source_path": p, "reduction_type": RTYPE_INGESTION_ARTIFACT,
                 "subdir": "bridge_syntheses"} for s, p in items]

    def test_all_pending_when_empty_registry(self):
        cands = self._cands([("A", "path/A.md"), ("B", "path/B.md")])
        plan = build_reduction_plan(cands, {})
        self.assertEqual(len(plan), 2)

    def test_already_registered_by_source_path_excluded(self):
        cands = self._cands([("A", "path/A.md"), ("B", "path/B.md")])
        registry = {"path/A.md": {}}
        plan = build_reduction_plan(cands, registry)
        self.assertEqual(len(plan), 1)
        self.assertEqual(plan[0]["stem"], "B")

    def test_prior_stem_excluded(self):
        cands = self._cands([("STEM_X", "path/STEM_X.md")])
        plan = build_reduction_plan(cands, {}, prior_stems=frozenset({"STEM_X"}))
        self.assertEqual(len(plan), 0)

    def test_prior_stem_does_not_block_different_stem(self):
        cands = self._cands([("STEM_Y", "path/STEM_Y.md")])
        plan = build_reduction_plan(cands, {}, prior_stems=frozenset({"STEM_X"}))
        self.assertEqual(len(plan), 1)

    def test_empty_candidates(self):
        self.assertEqual(build_reduction_plan([], {}), [])


# ---------------------------------------------------------------------------
# TestApplyReductionRegistry
# ---------------------------------------------------------------------------

class TestApplyReductionRegistry(unittest.TestCase):

    def _plan(self, items):
        return [{"stem": s, "source_path": p, "reduction_type": RTYPE_INGESTION_ARTIFACT,
                 "subdir": "bridge_syntheses"} for s, p in items]

    def test_dry_run_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = apply_reduction_registry(
                self._plan([("A", "path/A.md")]), Path(tmp), operator_approved=False
            )
            self.assertEqual(result["status"], "DRY_RUN")
            self.assertEqual(result["newly_registered"], 0)
            self.assertFalse((Path(tmp) / SECONDARY_REGISTRY_FILE).exists())

    def test_dry_run_safety_all_false(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = apply_reduction_registry(
                self._plan([("A", "path/A.md")]), Path(tmp), operator_approved=False
            )
            for v in result["safety"].values():
                self.assertFalse(v)

    def test_apply_registers_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = apply_reduction_registry(
                self._plan([("A", "path/A.md"), ("B", "path/B.md")]),
                Path(tmp), operator_approved=True,
            )
            self.assertEqual(result["status"], "APPLIED")
            self.assertEqual(result["newly_registered"], 2)
            reg = json.loads((Path(tmp) / SECONDARY_REGISTRY_FILE).read_text())
            self.assertIn("path/A.md", reg)
            self.assertIn("path/B.md", reg)

    def test_apply_keyed_by_source_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            apply_reduction_registry(
                self._plan([("STEM", "path/STEM.md")]), Path(tmp), operator_approved=True,
            )
            reg = json.loads((Path(tmp) / SECONDARY_REGISTRY_FILE).read_text())
            # Key is source_path, not stem
            self.assertIn("path/STEM.md", reg)
            self.assertEqual(reg["path/STEM.md"]["stem"], "STEM")

    def test_append_only_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            apply_reduction_registry(
                self._plan([("A", "path/A.md")]), Path(tmp), operator_approved=True,
            )
            result = apply_reduction_registry(
                self._plan([("A", "path/A.md"), ("B", "path/B.md")]),
                Path(tmp), operator_approved=True,
            )
            self.assertEqual(result["newly_registered"], 1)
            reg = json.loads((Path(tmp) / SECONDARY_REGISTRY_FILE).read_text())
            self.assertEqual(len(reg), 2)

    def test_apply_records_operator_approved(self):
        with tempfile.TemporaryDirectory() as tmp:
            apply_reduction_registry(
                self._plan([("X", "path/X.md")]), Path(tmp), operator_approved=True,
            )
            reg = json.loads((Path(tmp) / SECONDARY_REGISTRY_FILE).read_text())
            self.assertTrue(reg["path/X.md"]["operator_approved"])

    def test_apply_safety_all_false(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = apply_reduction_registry(
                self._plan([("A", "path/A.md")]), Path(tmp), operator_approved=True,
            )
            for v in result["safety"].values():
                self.assertFalse(v)


# ---------------------------------------------------------------------------
# TestBuildSecondaryMemoryStatus
# ---------------------------------------------------------------------------

class TestBuildSecondaryMemoryStatus(unittest.TestCase):

    def test_dry_run_writes_plan_and_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_iq_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_secondary_memory_status(vault, out, operator_approved=False)
            self.assertTrue((out / SECONDARY_PLAN_FILE).exists())
            self.assertTrue((out / SECONDARY_STATUS_FILE).exists())

    def test_dry_run_does_not_populate_registry(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_iq_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_secondary_memory_status(vault, out, operator_approved=False)
            reg_path = out / SECONDARY_REGISTRY_FILE
            if reg_path.exists():
                reg = json.loads(reg_path.read_text())
                self.assertEqual(reg, {})

    def test_apply_populates_registry(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, total = _make_iq_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_secondary_memory_status(vault, out, operator_approved=True)
            reg = json.loads((out / SECONDARY_REGISTRY_FILE).read_text())
            self.assertEqual(len(reg), total)

    def test_pending_count_zero_after_apply(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_iq_vault(Path(tmp))
            out = Path(tmp) / "out"
            result = build_secondary_memory_status(vault, out, operator_approved=True)
            self.assertEqual(result["pending_count"], 0)

    def test_health_projected_warning_not_normal_at_557(self):
        # 679 active - 122 = 557 → WARNING, not NORMAL
        self.assertEqual(assign_debt_health(557), "WARNING")

    def test_type_counts_populated(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_iq_vault(Path(tmp))
            out = Path(tmp) / "out"
            result = build_secondary_memory_status(vault, out)
            self.assertIn(RTYPE_INGESTION_ARTIFACT, result["reduction_type_counts"])
            self.assertIn(RTYPE_INTAKE_TEST, result["reduction_type_counts"])

    def test_safety_flags_always_false(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_iq_vault(Path(tmp))
            out = Path(tmp) / "out"
            result = build_secondary_memory_status(vault, out, operator_approved=True)
            for v in result["safety"].values():
                self.assertFalse(v)

    def test_incremental_apply_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, total = _make_iq_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_secondary_memory_status(vault, out, operator_approved=True)
            result2 = build_secondary_memory_status(vault, out, operator_approved=True)
            self.assertEqual(result2["total_registered"], total)
            self.assertEqual(result2["pending_count"], 0)

    def test_no_ingestion_queue_returns_zero_candidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = _make_vault(Path(tmp), {"00_DASHBOARD": ["NOTE"]})
            out = Path(tmp) / "out"
            result = build_secondary_memory_status(vault, out)
            self.assertEqual(result["total_candidates"], 0)

    def test_prior_stem_dedup_respected(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, total = _make_iq_vault(Path(tmp))
            out = Path(tmp) / "out"
            # Simulate a prior registry containing one of the BRIDGE stems
            bridge_stems = [f"BRIDGE-BTC-MOMENTUM-abc{i:03d}def456" for i in range(5)]
            prior_reg = {bridge_stems[0]: {"registered_at": "2026-01-01T00:00:00Z"}}
            (out / "fake_prior.json").parent.mkdir(parents=True, exist_ok=True)
            import json
            prior_path = out / "fake_prior.json"
            prior_path.write_text(json.dumps(prior_reg), encoding="utf-8")
            # Call with custom prior paths
            from secondary_memory_debt_reducer import (
                scan_reduction_candidates, build_reduction_plan,
                load_prior_registry_stems,
            )
            cands = scan_reduction_candidates(vault)
            prior = load_prior_registry_stems(prior_path, prior_path)
            plan = build_reduction_plan(cands, {}, prior)
            self.assertLess(len(plan), total)


# ---------------------------------------------------------------------------
# TestReadOnlyChecks
# ---------------------------------------------------------------------------

class TestReadOnlyChecks(unittest.TestCase):

    def test_status_check_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = secondary_memory_status_check(Path(tmp))
            self.assertEqual(result["status"], "NOT_RUN")
            self.assertFalse(result["vault_mutated"])

    def test_plan_check_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = secondary_memory_plan_check(Path(tmp))
            self.assertEqual(result["status"], "NOT_RUN")
            self.assertFalse(result["vault_mutated"])

    def test_registry_check_not_applied(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = secondary_memory_registry_check(Path(tmp))
            self.assertEqual(result["status"], "NOT_APPLIED")
            self.assertEqual(result["total_registered"], 0)
            self.assertFalse(result["vault_mutated"])

    def test_status_check_after_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, total = _make_iq_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_secondary_memory_status(vault, out)
            result = secondary_memory_status_check(out)
            self.assertEqual(result["status"], "READY")
            self.assertEqual(result["total_candidates"], total)
            self.assertFalse(result["vault_mutated"])

    def test_plan_check_after_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, total = _make_iq_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_secondary_memory_status(vault, out)
            result = secondary_memory_plan_check(out)
            self.assertEqual(result["status"], "READY")
            self.assertEqual(result["total_candidates"], total)
            self.assertFalse(result["vault_mutated"])

    def test_registry_check_after_apply(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, total = _make_iq_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_secondary_memory_status(vault, out, operator_approved=True)
            result = secondary_memory_registry_check(out)
            self.assertEqual(result["status"], "APPLIED")
            self.assertEqual(result["total_registered"], total)
            self.assertFalse(result["vault_mutated"])

    def test_registry_check_type_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_iq_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_secondary_memory_status(vault, out, operator_approved=True)
            result = secondary_memory_registry_check(out)
            self.assertIn(RTYPE_INGESTION_ARTIFACT, result["type_counts"])
            self.assertIn(RTYPE_INTAKE_TEST, result["type_counts"])

    def test_plan_check_top_pending_capped(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_iq_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_secondary_memory_status(vault, out)
            result = secondary_memory_plan_check(out)
            self.assertLessEqual(len(result["top_pending"]), 10)

    def test_status_check_health_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, _ = _make_iq_vault(Path(tmp))
            out = Path(tmp) / "out"
            build_secondary_memory_status(vault, out)
            result = secondary_memory_status_check(out)
            valid = {"NORMAL", "WARNING", "HIGH", "CRITICAL"}
            self.assertIn(result["health_before"], valid)
            self.assertIn(result["health_projected"], valid)


if __name__ == "__main__":
    unittest.main()
