"""
Tests for cognition_compression_engine.py — Phase 59E.

All tests use temporary directories. No live vault or outputs modified.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path
import tempfile


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _write(path: Path, content: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _build_compression_vault(tmp: Path) -> dict:
    """Build a vault with known duplicate pairs for testing."""
    vault = tmp / "vault"

    ext = vault / "50_EXTERNAL_RESEARCH"
    # Pair 1: Jaccard = 3/4 = 0.75
    _write(ext / "INVENTORY_RISK_MODEL.md", "# Inventory Risk Model")
    _write(ext / "INVENTORY_RISK_MODEL_V2.md", "# Inventory Risk Model V2")
    # Pair 2: Jaccard = 2/3 = 0.667
    _write(ext / "AVELLANEDA_STOIKOV.md", "# AS Model")
    _write(ext / "AVELLANEDA_STOIKOV_REVIEW.md", "# AS Review")
    # No duplicate:
    _write(ext / "MARKET_DATA_ANALYSIS.md", "# Market Data")

    synth = vault / "52_NOVEL_SYNTHESIS"
    # Pair 3: Jaccard = 2/3 = 0.667
    _write(synth / "SYNTHESIS_COMPRESSION.md", "# Synthesis Compression")
    _write(synth / "SYNTHESIS_COMPRESSION_V2.md", "# Synthesis Compression V2")
    _write(synth / "UNIQUE_SYNTHESIS_NOTE.md", "# Unique")

    return {
        "vault": vault,
        "expected_ext_pairs": 2,
        "expected_synth_pairs": 1,
        "expected_total_pairs": 3,
        "expected_candidates": 6,
    }


def _build_no_duplicate_vault(tmp: Path) -> Path:
    """Build a vault with no duplicate notes."""
    vault = tmp / "vault_nodups"
    ext = vault / "50_EXTERNAL_RESEARCH"
    _write(ext / "AVELLANEDA_STOIKOV.md", "# AS Model")
    _write(ext / "MARKET_MICROSTRUCTURE.md", "# Market Microstructure")
    _write(ext / "ORDER_BOOK_DYNAMICS.md", "# Order Book")
    return vault


# ---------------------------------------------------------------------------
# TestTokenizeTitle
# ---------------------------------------------------------------------------

class TestTokenizeTitle(unittest.TestCase):
    def setUp(self):
        from cognition_compression_engine import tokenize_title
        self.tokenize = tokenize_title

    def test_splits_on_underscore(self):
        tokens = self.tokenize("MARKET_MICROSTRUCTURE_BASICS")
        self.assertIn("MARKET", tokens)
        self.assertIn("MICROSTRUCTURE", tokens)
        self.assertIn("BASICS", tokens)

    def test_uppercases_result(self):
        tokens = self.tokenize("inventory_risk")
        self.assertIn("INVENTORY", tokens)
        self.assertIn("RISK", tokens)

    def test_filters_stopwords(self):
        tokens = self.tokenize("THEORY_OF_MARKETS")
        self.assertNotIn("OF", tokens)

    def test_filters_single_char(self):
        tokens = self.tokenize("MARKET_A_MODEL")
        self.assertNotIn("A", tokens)

    def test_returns_frozenset(self):
        result = self.tokenize("HELLO_WORLD")
        self.assertIsInstance(result, frozenset)

    def test_empty_string(self):
        tokens = self.tokenize("")
        self.assertIsInstance(tokens, frozenset)


# ---------------------------------------------------------------------------
# TestJaccardSimilarity
# ---------------------------------------------------------------------------

class TestJaccardSimilarity(unittest.TestCase):
    def setUp(self):
        from cognition_compression_engine import jaccard_similarity
        self.jaccard = jaccard_similarity

    def test_identical_sets(self):
        a = frozenset({"A", "B", "C"})
        self.assertAlmostEqual(self.jaccard(a, a), 1.0)

    def test_disjoint_sets(self):
        a = frozenset({"A", "B"})
        b = frozenset({"C", "D"})
        self.assertAlmostEqual(self.jaccard(a, b), 0.0)

    def test_partial_overlap(self):
        a = frozenset({"A", "B", "C"})
        b = frozenset({"A", "B", "D"})
        # intersection=2, union=4 → 0.5
        self.assertAlmostEqual(self.jaccard(a, b), 0.5)

    def test_subset(self):
        a = frozenset({"A", "B"})
        b = frozenset({"A", "B", "C"})
        # intersection=2, union=3 → 0.667
        self.assertAlmostEqual(self.jaccard(a, b), 2 / 3, places=3)

    def test_both_empty(self):
        self.assertAlmostEqual(self.jaccard(frozenset(), frozenset()), 1.0)

    def test_symmetry(self):
        a = frozenset({"X", "Y"})
        b = frozenset({"Y", "Z"})
        self.assertAlmostEqual(self.jaccard(a, b), self.jaccard(b, a))

    def test_known_075(self):
        # INVENTORY_RISK_MODEL vs INVENTORY_RISK_MODEL_V2 → 3/4 = 0.75
        from cognition_compression_engine import tokenize_title
        a = tokenize_title("INVENTORY_RISK_MODEL")
        b = tokenize_title("INVENTORY_RISK_MODEL_V2")
        self.assertGreaterEqual(self.jaccard(a, b), 0.60)


# ---------------------------------------------------------------------------
# TestAssignCompressionState
# ---------------------------------------------------------------------------

class TestAssignCompressionState(unittest.TestCase):
    def setUp(self):
        from cognition_compression_engine import assign_compression_state
        self.assign = assign_compression_state

    def test_normal_both_zero(self):
        self.assertEqual(self.assign(0, 0), "NORMAL")

    def test_normal_below_warn(self):
        self.assertEqual(self.assign(10, 15), "NORMAL")

    def test_warning_on_pairs(self):
        self.assertEqual(self.assign(20, 0), "WARNING")

    def test_warning_on_candidates(self):
        self.assertEqual(self.assign(0, 30), "WARNING")

    def test_high_on_pairs(self):
        self.assertEqual(self.assign(50, 0), "HIGH")

    def test_high_on_candidates(self):
        self.assertEqual(self.assign(0, 60), "HIGH")

    def test_critical_on_pairs(self):
        self.assertEqual(self.assign(100, 0), "CRITICAL")

    def test_critical_on_candidates(self):
        self.assertEqual(self.assign(0, 100), "CRITICAL")

    def test_takes_max(self):
        # candidates at HIGH, pairs at NORMAL → HIGH
        self.assertEqual(self.assign(5, 60), "HIGH")


# ---------------------------------------------------------------------------
# TestFindDuplicatePairs
# ---------------------------------------------------------------------------

class TestFindDuplicatePairs(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def _make_folder(self, names: list) -> Path:
        folder = self.tmp / "folder"
        folder.mkdir(parents=True, exist_ok=True)
        for name in names:
            (folder / f"{name}.md").write_text(f"# {name}", encoding="utf-8")
        return folder

    def test_returns_list(self):
        from cognition_compression_engine import find_duplicate_pairs
        folder = self._make_folder(["AVELLANEDA_STOIKOV", "AVELLANEDA_STOIKOV_REVIEW"])
        result = find_duplicate_pairs(folder)
        self.assertIsInstance(result, list)

    def test_detects_known_pair(self):
        from cognition_compression_engine import find_duplicate_pairs
        folder = self._make_folder(["INVENTORY_RISK_MODEL", "INVENTORY_RISK_MODEL_V2"])
        pairs = find_duplicate_pairs(folder)
        self.assertEqual(len(pairs), 1)
        self.assertGreaterEqual(pairs[0]["similarity"], 0.60)

    def test_no_pairs_on_dissimilar_names(self):
        from cognition_compression_engine import find_duplicate_pairs
        folder = self._make_folder(["ORDER_BOOK_DYNAMICS", "MEAN_REVERSION_SIGNALS"])
        pairs = find_duplicate_pairs(folder)
        self.assertEqual(len(pairs), 0)

    def test_pair_has_required_fields(self):
        from cognition_compression_engine import find_duplicate_pairs
        folder = self._make_folder(["AVELLANEDA_STOIKOV", "AVELLANEDA_STOIKOV_REVIEW"])
        pairs = find_duplicate_pairs(folder)
        if pairs:
            p = pairs[0]
            for key in ("note_a", "note_b", "similarity", "folder"):
                self.assertIn(key, p)

    def test_sorted_descending_similarity(self):
        from cognition_compression_engine import find_duplicate_pairs
        folder = self._make_folder([
            "INVENTORY_RISK_MODEL", "INVENTORY_RISK_MODEL_V2",
            "AVELLANEDA_STOIKOV", "AVELLANEDA_STOIKOV_REVIEW",
        ])
        pairs = find_duplicate_pairs(folder)
        sims = [p["similarity"] for p in pairs]
        self.assertEqual(sims, sorted(sims, reverse=True))

    def test_missing_folder_returns_empty(self):
        from cognition_compression_engine import find_duplicate_pairs
        result = find_duplicate_pairs(self.tmp / "nonexistent")
        self.assertEqual(result, [])

    def test_single_note_returns_empty(self):
        from cognition_compression_engine import find_duplicate_pairs
        folder = self._make_folder(["ONLY_ONE_NOTE"])
        result = find_duplicate_pairs(folder)
        self.assertEqual(result, [])

    def test_max_pairs_cap_respected(self):
        from cognition_compression_engine import find_duplicate_pairs, DUPLICATE_TITLE_THRESHOLD
        folder = self.tmp / "big"
        folder.mkdir()
        # Create many similar notes
        for i in range(20):
            (folder / f"AVELLANEDA_STOIKOV_VERSION_{i:02d}.md").write_text("x", encoding="utf-8")
        pairs = find_duplicate_pairs(folder, max_pairs=5)
        self.assertLessEqual(len(pairs), 5)


# ---------------------------------------------------------------------------
# TestComputeFolderDensity
# ---------------------------------------------------------------------------

class TestComputeFolderDensity(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_missing_folder_returns_not_exists(self):
        from cognition_compression_engine import compute_folder_density
        r = compute_folder_density(self.tmp / "missing")
        self.assertFalse(r["exists"])

    def test_single_note_density_zero(self):
        from cognition_compression_engine import compute_folder_density
        folder = self.tmp / "single"
        folder.mkdir()
        (folder / "NOTE_A.md").write_text("x", encoding="utf-8")
        r = compute_folder_density(folder)
        self.assertEqual(r["density_ratio"], 0.0)

    def test_density_nonnegative(self):
        from cognition_compression_engine import compute_folder_density
        folder = self.tmp / "pair"
        folder.mkdir()
        (folder / "INVENTORY_RISK_MODEL.md").write_text("x", encoding="utf-8")
        (folder / "INVENTORY_RISK_MODEL_V2.md").write_text("x", encoding="utf-8")
        r = compute_folder_density(folder)
        self.assertGreaterEqual(r["density_ratio"], 0.0)
        self.assertLessEqual(r["density_ratio"], 1.0)

    def test_has_note_count(self):
        from cognition_compression_engine import compute_folder_density
        folder = self.tmp / "dc"
        folder.mkdir()
        for name in ("A_B_C", "A_B_D", "X_Y_Z"):
            (folder / f"{name}.md").write_text("x", encoding="utf-8")
        r = compute_folder_density(folder)
        self.assertEqual(r["note_count"], 3)


# ---------------------------------------------------------------------------
# TestBuildCompressionStatus
# ---------------------------------------------------------------------------

class TestBuildCompressionStatus(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        info = _build_compression_vault(self.tmp)
        self.vault = info["vault"]
        self.expected = info
        self.out_dir = self.tmp / "outputs"

    def test_returns_compression_state(self):
        from cognition_compression_engine import build_compression_status, COMPRESSION_STATES
        r = build_compression_status(self.out_dir, self.vault)
        self.assertIn(r["compression_state"], COMPRESSION_STATES)

    def test_writes_four_output_files(self):
        from cognition_compression_engine import build_compression_status
        build_compression_status(self.out_dir, self.vault)
        for fname in ("compression_status.json", "duplicate_report.json",
                      "compression_candidates.json", "cluster_density.json"):
            self.assertTrue((self.out_dir / fname).exists(), f"Missing {fname}")

    def test_all_outputs_valid_json(self):
        from cognition_compression_engine import build_compression_status
        build_compression_status(self.out_dir, self.vault)
        for p in self.out_dir.glob("*.json"):
            try:
                json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                self.fail(f"Invalid JSON: {p.name}")

    def test_detects_expected_pairs(self):
        from cognition_compression_engine import build_compression_status
        r = build_compression_status(self.out_dir, self.vault)
        self.assertEqual(r["duplicate_pair_count"], self.expected["expected_total_pairs"])

    def test_detects_expected_candidates(self):
        from cognition_compression_engine import build_compression_status
        r = build_compression_status(self.out_dir, self.vault)
        self.assertEqual(
            r["compression_candidate_count"], self.expected["expected_candidates"]
        )

    def test_external_repeat_count_correct(self):
        from cognition_compression_engine import build_compression_status
        r = build_compression_status(self.out_dir, self.vault)
        self.assertEqual(r["external_repeat_count"], self.expected["expected_ext_pairs"])

    def test_safety_flags_all_false(self):
        from cognition_compression_engine import build_compression_status
        r = build_compression_status(self.out_dir, self.vault)
        for k, v in r["safety"].items():
            self.assertFalse(v, f"Safety flag {k} is True")

    def test_no_vault_mutations(self):
        from cognition_compression_engine import build_compression_status
        before = set(p.name for p in self.vault.rglob("*.md"))
        build_compression_status(self.out_dir, self.vault)
        after = set(p.name for p in self.vault.rglob("*.md"))
        self.assertEqual(before, after)

    def test_no_duplicates_vault_is_normal(self):
        from cognition_compression_engine import build_compression_status
        nodups = _build_no_duplicate_vault(self.tmp)
        r = build_compression_status(self.out_dir / "nodups", nodups)
        self.assertEqual(r["compression_state"], "NORMAL")
        self.assertEqual(r["duplicate_pair_count"], 0)

    def test_generated_at_iso(self):
        from cognition_compression_engine import build_compression_status
        r = build_compression_status(self.out_dir, self.vault)
        import re
        self.assertRegex(r["generated_at"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")

    def test_duplicate_report_json_has_pairs(self):
        from cognition_compression_engine import build_compression_status
        build_compression_status(self.out_dir, self.vault)
        dr = json.loads((self.out_dir / "duplicate_report.json").read_text())
        self.assertGreater(dr["pair_count"], 0)
        self.assertIn("pairs", dr)
        self.assertIn("advisory", dr)

    def test_candidates_json_has_advisory(self):
        from cognition_compression_engine import build_compression_status
        build_compression_status(self.out_dir, self.vault)
        c = json.loads((self.out_dir / "compression_candidates.json").read_text())
        self.assertIn("advisory", c)

    def test_cluster_density_json_has_folders(self):
        from cognition_compression_engine import build_compression_status
        build_compression_status(self.out_dir, self.vault)
        cd = json.loads((self.out_dir / "cluster_density.json").read_text())
        self.assertIn("folder_densities", cd)
        self.assertIsInstance(cd["folder_densities"], list)


# ---------------------------------------------------------------------------
# TestCompressionChecks
# ---------------------------------------------------------------------------

class TestCompressionChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.out_dir = self.tmp / "outputs"

    def test_status_check_not_run(self):
        from cognition_compression_engine import compression_status_check
        r = compression_status_check(self.out_dir)
        self.assertEqual(r["status"], "NOT_RUN")

    def test_duplicate_report_check_not_run(self):
        from cognition_compression_engine import duplicate_report_check
        r = duplicate_report_check(self.out_dir)
        self.assertEqual(r["status"], "NOT_RUN")

    def test_checks_ready_after_build(self):
        from cognition_compression_engine import (
            build_compression_status, compression_status_check, duplicate_report_check
        )
        info = _build_compression_vault(self.tmp)
        build_compression_status(self.out_dir, info["vault"])
        self.assertEqual(compression_status_check(self.out_dir)["status"], "READY")
        self.assertEqual(duplicate_report_check(self.out_dir)["status"], "READY")

    def test_status_check_returns_state(self):
        from cognition_compression_engine import build_compression_status, compression_status_check, COMPRESSION_STATES
        info = _build_compression_vault(self.tmp)
        build_compression_status(self.out_dir, info["vault"])
        r = compression_status_check(self.out_dir)
        self.assertIn(r["compression_state"], COMPRESSION_STATES)

    def test_duplicate_check_returns_pairs(self):
        from cognition_compression_engine import build_compression_status, duplicate_report_check
        info = _build_compression_vault(self.tmp)
        build_compression_status(self.out_dir, info["vault"])
        r = duplicate_report_check(self.out_dir)
        self.assertGreater(r["pair_count"], 0)

    def test_error_on_corrupt_status(self):
        from cognition_compression_engine import compression_status_check
        self.out_dir.mkdir(parents=True)
        (self.out_dir / "compression_status.json").write_text("NOT JSON", encoding="utf-8")
        r = compression_status_check(self.out_dir)
        self.assertEqual(r["status"], "ERROR")

    def test_check_does_not_modify_file(self):
        from cognition_compression_engine import build_compression_status, compression_status_check
        info = _build_compression_vault(self.tmp)
        build_compression_status(self.out_dir, info["vault"])
        path = self.out_dir / "compression_status.json"
        mtime = path.stat().st_mtime
        compression_status_check(self.out_dir)
        self.assertEqual(path.stat().st_mtime, mtime)


# ---------------------------------------------------------------------------
# TestConstants
# ---------------------------------------------------------------------------

class TestConstants(unittest.TestCase):
    def test_compression_states_complete(self):
        from cognition_compression_engine import COMPRESSION_STATES
        self.assertEqual(set(COMPRESSION_STATES), {"NORMAL", "WARNING", "HIGH", "CRITICAL"})

    def test_threshold_keys_present(self):
        from cognition_compression_engine import THRESHOLDS
        for key in ("duplicate_pair_warn", "duplicate_pair_high", "duplicate_pair_critical",
                    "candidate_warn", "candidate_high", "candidate_critical"):
            self.assertIn(key, THRESHOLDS)

    def test_duplicate_threshold_in_range(self):
        from cognition_compression_engine import DUPLICATE_TITLE_THRESHOLD
        self.assertGreater(DUPLICATE_TITLE_THRESHOLD, 0.0)
        self.assertLess(DUPLICATE_TITLE_THRESHOLD, 1.0)

    def test_output_dir_under_hermes(self):
        from cognition_compression_engine import COMPRESSION_DIR, HERMES
        self.assertTrue(str(COMPRESSION_DIR).startswith(str(HERMES)))

    def test_four_output_file_constants(self):
        import cognition_compression_engine as m
        for attr in ("COMPRESSION_STATUS_JSON", "DUPLICATE_REPORT_JSON",
                     "COMPRESSION_CANDIDATES_JSON", "CLUSTER_DENSITY_JSON"):
            self.assertTrue(hasattr(m, attr), f"Missing {attr}")


# ---------------------------------------------------------------------------
# TestIdempotency
# ---------------------------------------------------------------------------

class TestIdempotency(unittest.TestCase):
    def test_two_builds_same_state(self):
        from cognition_compression_engine import build_compression_status
        tmp = Path(tempfile.mkdtemp())
        info = _build_compression_vault(tmp)
        out_dir = tmp / "out"
        r1 = build_compression_status(out_dir, info["vault"])
        r2 = build_compression_status(out_dir, info["vault"])
        self.assertEqual(r1["compression_state"], r2["compression_state"])
        self.assertEqual(r1["duplicate_pair_count"], r2["duplicate_pair_count"])


class TestRegistryAwareActiveMetrics(unittest.TestCase):
    def test_registered_duplicate_paths_preserve_raw_but_clear_active_compression(self):
        from cognition_compression_engine import build_compression_status

        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            vault = tmp / "vault"
            folder = vault / "50_EXTERNAL_RESEARCH"
            _write(folder / "INVENTORY_RISK_MODEL.md", "# one")
            _write(folder / "INVENTORY_RISK_MODEL_V2.md", "# two")

            outputs = tmp / "outputs"
            reg_dir = outputs / "secondary_memory_debt_reducer"
            reg_dir.mkdir(parents=True)
            reg_dir.joinpath("secondary_reduction_registry.json").write_text(json.dumps({
                "50_EXTERNAL_RESEARCH\\INVENTORY_RISK_MODEL_V2.md": {
                    "source_path": "50_EXTERNAL_RESEARCH\\INVENTORY_RISK_MODEL_V2.md"
                }
            }), encoding="utf-8")

            status = build_compression_status(outputs / "compression", vault)
            self.assertEqual(status["raw_note_count"], 2)
            self.assertEqual(status["isolated_note_count"], 1)
            self.assertEqual(status["active_note_count"], 1)
            self.assertEqual(status["raw_duplicate_count"], 1)
            self.assertEqual(status["duplicate_pair_count"], 0)
            self.assertEqual(status["compression_state"], "NORMAL")


if __name__ == "__main__":
    unittest.main()
