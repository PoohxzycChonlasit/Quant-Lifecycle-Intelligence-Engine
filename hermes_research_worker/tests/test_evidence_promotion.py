"""Tests for hermes_evidence_promotion v2 (FACT Promotion Patch — changes A–E).

Coverage:
  - Module import and public API surface
  - Change A: SOURCE_FILES expansion (HERMES_EVOLUTION_MAP.md)
  - Change B: sub-bullet evidence context capture in _extract_candidate_lines()
  - Change C: _has_operational_support() with expanded detection patterns
  - Change D: _open_contradictions_for_entity() reads vault contradiction directories
  - Change E: _approved_od_for_entity() validates OD files; FACT gate uses file-based check
  - Integration: HERMES entity at FACT_CANDIDATE without OD file
  - Integration: HERMES entity at FACT stage with valid OD file
  - Regression: all 13 original claims still extracted
  - Safety: FACTS.md never touched; no runtime access
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


# ---------------------------------------------------------------------------
# Helper: build a minimal fake vault tree in a temp directory
# ---------------------------------------------------------------------------

def _make_vault(tmp: Path) -> Path:
    """Create a minimal fake vault structure for testing."""
    vault = tmp / "obsidian_vault"
    (vault / "02_HYPOTHESES").mkdir(parents=True)
    (vault / "03_NON_EDGE").mkdir(parents=True)
    (vault / "90_MASTER_INDEX").mkdir(parents=True)
    (vault / "08_AI_WORKFLOW").mkdir(parents=True)
    (vault / "11_EVIDENCE_PROMOTION").mkdir(parents=True)
    (vault / "76_CONTRADICTION_MEMORY" / "OPEN").mkdir(parents=True)
    (vault / "12_CONTRADICTIONS").mkdir(parents=True)
    (vault / "57_DECISION_MEMORY" / "OPERATOR_DECISIONS").mkdir(parents=True)
    return vault


def _write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


# ---------------------------------------------------------------------------
# Import helpers — module is loaded from hermes_research_worker directory
# ---------------------------------------------------------------------------

def _import_ep():
    """Import hermes_evidence_promotion, injecting the test vault path if needed."""
    import hermes_evidence_promotion as ep
    return ep


# ---------------------------------------------------------------------------
# Test classes
# ---------------------------------------------------------------------------

class TestModuleImport(unittest.TestCase):
    """Change: module imports cleanly after all v2 changes."""

    def test_module_imports_cleanly(self) -> None:
        ep = _import_ep()
        self.assertIsNotNone(ep)

    def test_public_api_present(self) -> None:
        ep = _import_ep()
        for name in (
            "collect_claims",
            "score_claim",
            "run_evidence_analysis",
            "write_promotion_outputs",
            "summarize_claims",
            "_has_operational_support",
            "_open_contradictions_for_entity",
            "_approved_od_for_entity",
            "_extract_candidate_lines",
        ):
            self.assertTrue(callable(getattr(ep, name, None)), f"Missing callable: {name}")

    def test_stages_unchanged(self) -> None:
        ep = _import_ep()
        expected = (
            "IDEA", "HYPOTHESIS", "WEAK_SIGNAL", "PARTIAL_CONFIRMATION",
            "REPLAY_VALIDATED", "OOS_VALIDATED", "FACT_CANDIDATE", "FACT",
        )
        self.assertEqual(ep.STAGES, expected)


class TestChangeA_SourceFiles(unittest.TestCase):
    """Change A: SOURCE_FILES includes HERMES_EVOLUTION_MAP.md."""

    def test_hermes_evolution_in_source_files(self) -> None:
        ep = _import_ep()
        self.assertIn("hermes_evolution", ep.SOURCE_FILES)

    def test_source_files_has_four_entries(self) -> None:
        ep = _import_ep()
        self.assertEqual(len(ep.SOURCE_FILES), 4)

    def test_hermes_evolution_path_points_to_correct_file(self) -> None:
        ep = _import_ep()
        path = ep.SOURCE_FILES["hermes_evolution"]
        self.assertTrue(str(path).endswith("HERMES_EVOLUTION_MAP.md"))


class TestChangeB_SubBulletExtraction(unittest.TestCase):
    """Change B: _extract_candidate_lines() captures sub-bullet evidence context."""

    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = _make_vault(self.tmp)

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def _extract_from_text(self, text: str) -> list[tuple[str, str, Path]]:
        """Patch SOURCE_FILES to a single temp file and run extraction."""
        ep = _import_ep()
        fpath = self.vault / "02_HYPOTHESES" / "TEST.md"
        _write(fpath, text)
        orig = dict(ep.SOURCE_FILES)
        ep.SOURCE_FILES.clear()
        ep.SOURCE_FILES["test"] = fpath
        try:
            return ep._extract_candidate_lines()
        finally:
            ep.SOURCE_FILES.clear()
            ep.SOURCE_FILES.update(orig)

    def test_parent_bullet_extracted(self) -> None:
        results = self._extract_from_text(
            "- HYPOTHESIS: Something is true. Evidence needed.\n"
        )
        self.assertEqual(len(results), 1)
        claim, context, _ = results[0]
        self.assertIn("Something is true", claim)

    def test_sub_bullet_captured_in_context(self) -> None:
        results = self._extract_from_text(
            "- HYPOTHESIS: Hermes preserves state.\n"
            "  - **Update**: Confirmed operational. Phase 4 shows no runtime change.\n"
        )
        self.assertEqual(len(results), 1)
        claim, context, _ = results[0]
        self.assertIn("Hermes preserves state", claim)
        self.assertIn("Confirmed operational", context)

    def test_claim_text_does_not_include_sub_bullet(self) -> None:
        """claim field must stay clean — sub-bullet goes only to context."""
        results = self._extract_from_text(
            "- HYPOTHESIS: Parent claim only.\n"
            "  - Sub-bullet evidence here.\n"
        )
        claim, context, _ = results[0]
        self.assertNotIn("Sub-bullet", claim)
        self.assertIn("Sub-bullet", context)

    def test_non_indented_line_after_hypothesis_not_captured(self) -> None:
        results = self._extract_from_text(
            "- HYPOTHESIS: Parent claim.\n"
            "Non-indented line follows.\n"
        )
        _, context, _ = results[0]
        self.assertNotIn("Non-indented", context)

    def test_returns_three_tuple(self) -> None:
        results = self._extract_from_text("- HYPOTHESIS: Test claim.\n")
        self.assertEqual(len(results[0]), 3)


class TestChangeC_OperationalSupport(unittest.TestCase):
    """Change C: _has_operational_support() detects operational patterns."""

    def setUp(self) -> None:
        self.ep = _import_ep()

    # Traditional patterns preserved
    def test_replay_validated_detected(self) -> None:
        self.assertTrue(self.ep._has_operational_support("claim replay_validated"))

    def test_backtest_result_detected(self) -> None:
        self.assertTrue(self.ep._has_operational_support("backtest result: pass"))

    # New operational patterns
    def test_confirmed_operational_detected(self) -> None:
        self.assertTrue(self.ep._has_operational_support("x", "Confirmed operational."))

    def test_phase_n_shows_detected(self) -> None:
        self.assertTrue(self.ep._has_operational_support("x", "Phase 4 shows research state preservation"))

    def test_phases_plural_detected(self) -> None:
        self.assertTrue(self.ep._has_operational_support("x", "Phases 4-25A all operational"))

    def test_without_runtime_modification_detected(self) -> None:
        self.assertTrue(self.ep._has_operational_support("x", "all without any runtime modification"))

    def test_status_operational_detected(self) -> None:
        self.assertTrue(self.ep._has_operational_support("x", "status: operational"))

    def test_plain_hypothesis_not_detected(self) -> None:
        self.assertFalse(self.ep._has_operational_support(
            "Hermes can help preserve research state without affecting runtime. Evidence needed."
        ))

    def test_evidence_context_extends_detection(self) -> None:
        """Claim alone is plain, but context provides operational evidence."""
        claim = "Hermes can help preserve research state without affecting runtime. Evidence needed."
        context = "**Update 2026-05-19**: Confirmed operational. Hermes Phase 4-25A shows state preservation."
        self.assertTrue(self.ep._has_operational_support(claim, context))


class TestChangeD_ContradictionCheck(unittest.TestCase):
    """Change D: _open_contradictions_for_entity() reads vault contradiction directories."""

    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = _make_vault(self.tmp)
        self.ep = _import_ep()
        self._orig_dirs = list(self.ep._CONTRADICTION_DIRS)

    def tearDown(self) -> None:
        self.ep._CONTRADICTION_DIRS.clear()
        self.ep._CONTRADICTION_DIRS.extend(self._orig_dirs)
        self._tmpdir.cleanup()

    def _patch_dirs(self, dirs: list[Path]) -> None:
        self.ep._CONTRADICTION_DIRS.clear()
        self.ep._CONTRADICTION_DIRS.extend(dirs)

    def test_returns_zero_when_dirs_missing(self) -> None:
        self._patch_dirs([self.tmp / "nonexistent"])
        self.assertEqual(self.ep._open_contradictions_for_entity("HERMES"), 0)

    def test_returns_zero_for_unknown_entity(self) -> None:
        self._patch_dirs([self.vault / "76_CONTRADICTION_MEMORY" / "OPEN"])
        self.assertEqual(self.ep._open_contradictions_for_entity("NEEDS_ENTITY_REVIEW"), 0)
        self.assertEqual(self.ep._open_contradictions_for_entity(""), 0)

    def test_returns_zero_when_no_contradiction_records(self) -> None:
        open_dir = self.vault / "76_CONTRADICTION_MEMORY" / "OPEN"
        self._patch_dirs([open_dir])
        # Write an index doc (no contradiction_id:) mentioning HERMES
        _write(open_dir / "INDEX.md", "# Index\nHERMES monitoring notes here.")
        self.assertEqual(self.ep._open_contradictions_for_entity("HERMES"), 0)

    def test_counts_structured_record_with_entity(self) -> None:
        open_dir = self.vault / "76_CONTRADICTION_MEMORY" / "OPEN"
        self._patch_dirs([open_dir])
        _write(open_dir / "CM-TEST.md",
               "contradiction_id: CM-TEST\nclaim_a: HERMES does X\nclaim_b: HERMES does Y")
        self.assertEqual(self.ep._open_contradictions_for_entity("HERMES"), 1)

    def test_ignores_index_file_without_contradiction_id(self) -> None:
        open_dir = self.vault / "76_CONTRADICTION_MEMORY" / "OPEN"
        self._patch_dirs([open_dir])
        # Index file: mentions HERMES but has no contradiction_id field
        _write(open_dir / "CONTRADICTION_INDEX.md",
               "# Index\nHermes monitors for contradictions. Hermes runtime.")
        self.assertEqual(self.ep._open_contradictions_for_entity("HERMES"), 0)

    def test_does_not_count_unrelated_entity(self) -> None:
        open_dir = self.vault / "76_CONTRADICTION_MEMORY" / "OPEN"
        self._patch_dirs([open_dir])
        _write(open_dir / "CM-SESSION.md",
               "contradiction_id: CM-SESSION\nclaim_a: 09h10h shows edge\nclaim_b: session weak")
        self.assertEqual(self.ep._open_contradictions_for_entity("HERMES"), 0)

    def test_counts_only_matching_entity(self) -> None:
        open_dir = self.vault / "76_CONTRADICTION_MEMORY" / "OPEN"
        self._patch_dirs([open_dir])
        _write(open_dir / "CM-HERMES.md",
               "contradiction_id: CM-H\nclaim_a: HERMES writes to runtime\nclaim_b: HERMES does not write")
        _write(open_dir / "CM-SESSION.md",
               "contradiction_id: CM-S\nclaim_a: session strong\nclaim_b: session weak")
        self.assertEqual(self.ep._open_contradictions_for_entity("HERMES"), 1)
        self.assertEqual(self.ep._open_contradictions_for_entity("SESSION"), 1)
        self.assertEqual(self.ep._open_contradictions_for_entity("MODELS"), 0)


class TestChangeE_ODApprovalGate(unittest.TestCase):
    """Change E: _approved_od_for_entity() validates OD files in OPERATOR_DECISIONS/."""

    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.vault = _make_vault(self.tmp)
        self.od_dir = self.vault / "57_DECISION_MEMORY" / "OPERATOR_DECISIONS"
        self.ep = _import_ep()
        self._orig_dir = self.ep._OPERATOR_DECISIONS_DIR
        self.ep._OPERATOR_DECISIONS_DIR = self.od_dir

    def tearDown(self) -> None:
        self.ep._OPERATOR_DECISIONS_DIR = self._orig_dir
        self._tmpdir.cleanup()

    def _valid_od(self, entity: str = "HERMES") -> str:
        return (
            f"od_id: OD-20260604-TEST\n"
            f"author: operator\n"
            f"APPROVED_BY_OPERATOR: YES\n"
            f"APPROVED_BY: operator\n"
            f"APPROVAL_DATE: 2026-06-04\n"
            f"APPROVAL_SCOPE: fact-promotion-only\n"
            f"DECISION_STATE: APPROVE_FACT\n"
            f"claim_entity: {entity}\n"
            f"open_contradictions: 0\n"
        )

    def test_returns_false_when_dir_missing(self) -> None:
        self.ep._OPERATOR_DECISIONS_DIR = self.tmp / "nonexistent"
        self.assertFalse(self.ep._approved_od_for_entity("HERMES"))

    def test_returns_false_when_no_od_files(self) -> None:
        self.assertFalse(self.ep._approved_od_for_entity("HERMES"))

    def test_returns_false_for_dm_prefixed_file(self) -> None:
        _write(self.od_dir / "DM-TEST.md", self._valid_od())
        self.assertFalse(self.ep._approved_od_for_entity("HERMES"))

    def test_returns_true_for_valid_od_file(self) -> None:
        _write(self.od_dir / "OD-TEST.md", self._valid_od())
        self.assertTrue(self.ep._approved_od_for_entity("HERMES"))

    def test_returns_false_when_author_not_operator(self) -> None:
        content = self._valid_od().replace("author: operator", "author: hermes")
        _write(self.od_dir / "OD-TEST.md", content)
        self.assertFalse(self.ep._approved_od_for_entity("HERMES"))

    def test_returns_false_when_approved_by_operator_missing(self) -> None:
        content = self._valid_od().replace("APPROVED_BY_OPERATOR: YES", "APPROVED_BY_OPERATOR: NO")
        _write(self.od_dir / "OD-TEST.md", content)
        self.assertFalse(self.ep._approved_od_for_entity("HERMES"))

    def test_returns_false_when_scope_wrong(self) -> None:
        content = self._valid_od().replace("fact-promotion-only", "replay-plan-only")
        _write(self.od_dir / "OD-TEST.md", content)
        self.assertFalse(self.ep._approved_od_for_entity("HERMES"))

    def test_returns_false_when_decision_state_not_approve_fact(self) -> None:
        content = self._valid_od().replace("DECISION_STATE: APPROVE_FACT", "DECISION_STATE: REJECT")
        _write(self.od_dir / "OD-TEST.md", content)
        self.assertFalse(self.ep._approved_od_for_entity("HERMES"))

    def test_returns_false_when_open_contradictions_nonzero(self) -> None:
        content = self._valid_od().replace("open_contradictions: 0", "open_contradictions: 1")
        _write(self.od_dir / "OD-TEST.md", content)
        self.assertFalse(self.ep._approved_od_for_entity("HERMES"))

    def test_returns_false_when_entity_mismatch(self) -> None:
        _write(self.od_dir / "OD-TEST.md", self._valid_od("MODELS"))
        self.assertFalse(self.ep._approved_od_for_entity("HERMES"))

    def test_returns_true_only_for_matching_entity(self) -> None:
        _write(self.od_dir / "OD-TEST.md", self._valid_od("HERMES"))
        self.assertTrue(self.ep._approved_od_for_entity("HERMES"))
        self.assertFalse(self.ep._approved_od_for_entity("MODELS"))


class TestIntegration_HermesFactCandidate(unittest.TestCase):
    """Integration: HERMES advances to FACT_CANDIDATE using real vault evidence.

    OD-file tests use a temp directory patched onto _OPERATOR_DECISIONS_DIR to
    avoid writing into the real vault and prevent test-ordering interference.
    """

    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.tmp_od = self.tmp / "OPERATOR_DECISIONS"
        self.tmp_od.mkdir(parents=True)
        self.ep = _import_ep()
        self._orig_od_dir = self.ep._OPERATOR_DECISIONS_DIR
        # Redirect OD dir to temp for all tests in this class
        self.ep._OPERATOR_DECISIONS_DIR = self.tmp_od

    def tearDown(self) -> None:
        self.ep._OPERATOR_DECISIONS_DIR = self._orig_od_dir
        self._tmpdir.cleanup()

    _OD_CONTENT = (
        "od_id: OD-TEST-INTEGRATION\n"
        "author: operator\n"
        "APPROVED_BY_OPERATOR: YES\n"
        "APPROVED_BY: operator\n"
        "APPROVAL_DATE: 2026-06-04\n"
        "APPROVAL_SCOPE: fact-promotion-only\n"
        "DECISION_STATE: APPROVE_FACT\n"
        "claim_entity: HERMES\n"
        "open_contradictions: 0\n"
    )

    def test_hermes_at_fact_candidate_without_od_file(self) -> None:
        # tmp_od is empty → HERMES must be FACT_CANDIDATE
        claims = self.ep.collect_claims()
        hermes = [c for c in claims if c.entity == "HERMES"]
        self.assertEqual(len(hermes), 1)
        self.assertEqual(hermes[0].maturity_stage, "FACT_CANDIDATE")
        self.assertGreaterEqual(hermes[0].promotion_score, 80)
        self.assertEqual(hermes[0].contradiction_count, 0)
        self.assertTrue(hermes[0].replay_support)

    def test_hermes_fact_stage_requires_od_file(self) -> None:
        """Without an OD file HERMES must stay at FACT_CANDIDATE, not FACT."""
        # tmp_od is empty
        claims = self.ep.collect_claims()
        hermes = [c for c in claims if c.entity == "HERMES"]
        self.assertNotEqual(hermes[0].maturity_stage, "FACT")

    def test_hermes_fact_stage_with_valid_od_file(self) -> None:
        """With a valid OD file HERMES must advance to FACT."""
        od_file = self.tmp_od / "OD-TEST-INTEGRATION.md"
        _write(od_file, self._OD_CONTENT)
        claims = self.ep.collect_claims()
        hermes = [c for c in claims if c.entity == "HERMES"]
        self.assertEqual(hermes[0].maturity_stage, "FACT")
        self.assertEqual(hermes[0].promotion_score, 100)

    def test_fact_stage_clears_after_od_file_removed(self) -> None:
        """Removing OD file causes HERMES to return to FACT_CANDIDATE."""
        od_file = self.tmp_od / "OD-TEST-INTEGRATION.md"
        _write(od_file, self._OD_CONTENT)
        # Verify FACT
        claims = self.ep.collect_claims()
        hermes = [c for c in claims if c.entity == "HERMES"]
        self.assertEqual(hermes[0].maturity_stage, "FACT")
        # Remove and verify regression to FACT_CANDIDATE
        od_file.unlink()
        claims = self.ep.collect_claims()
        hermes = [c for c in claims if c.entity == "HERMES"]
        self.assertEqual(hermes[0].maturity_stage, "FACT_CANDIDATE")


class TestRegression_OriginalClaims(unittest.TestCase):
    """Regression: all 13 original WEAK_SIGNAL claims still extracted after patch."""

    def test_total_claim_count_is_thirteen(self) -> None:
        ep = _import_ep()
        claims = ep.collect_claims()
        self.assertEqual(len(claims), 13)

    def test_twelve_claims_remain_at_weak_signal(self) -> None:
        ep = _import_ep()
        claims = ep.collect_claims()
        weak = [c for c in claims if c.maturity_stage == "WEAK_SIGNAL"]
        self.assertEqual(len(weak), 12)

    def test_only_hermes_advanced_to_fact_candidate(self) -> None:
        ep = _import_ep()
        claims = ep.collect_claims()
        fc = [c for c in claims if c.maturity_stage == "FACT_CANDIDATE"]
        self.assertEqual(len(fc), 1)
        self.assertEqual(fc[0].entity, "HERMES")

    def test_no_facts_without_od_file(self) -> None:
        ep = _import_ep()
        r = ep.run_evidence_analysis(write_outputs=False)
        self.assertEqual(r["facts"], 0)

    def test_promotion_summary_counts_correct(self) -> None:
        ep = _import_ep()
        r = ep.run_evidence_analysis(write_outputs=False)
        self.assertEqual(r["weak_signals"], 12)
        self.assertEqual(r["fact_candidates"], 1)
        self.assertEqual(r["facts"], 0)

    def test_models_entity_claims_still_at_weak_signal(self) -> None:
        ep = _import_ep()
        claims = ep.collect_claims()
        models = [c for c in claims if c.entity == "MODELS"]
        self.assertGreater(len(models), 0)
        for c in models:
            self.assertEqual(c.maturity_stage, "WEAK_SIGNAL")

    def test_playbook_entity_claims_at_weak_signal(self) -> None:
        ep = _import_ep()
        claims = ep.collect_claims()
        playbook = [c for c in claims if c.entity == "PLAYBOOK"]
        for c in playbook:
            self.assertEqual(c.maturity_stage, "WEAK_SIGNAL")


class TestSafety(unittest.TestCase):
    """Safety: FACTS.md is never written; no runtime access."""

    def test_facts_md_not_written_by_run_evidence_analysis(self) -> None:
        """run_evidence_analysis must not write to FACTS.md under any circumstance."""
        ep = _import_ep()
        facts_path = ep.OBSIDIAN_VAULT / "01_FACTS" / "FACTS.md"
        if facts_path.exists():
            mtime_before = facts_path.stat().st_mtime
        else:
            mtime_before = None
        ep.run_evidence_analysis(write_outputs=False)
        if mtime_before is not None:
            self.assertEqual(facts_path.stat().st_mtime, mtime_before)

    def test_score_claim_does_not_write_facts_md(self) -> None:
        ep = _import_ep()
        from hermes_paths import OBSIDIAN_VAULT
        facts_path = OBSIDIAN_VAULT / "01_FACTS" / "FACTS.md"
        if facts_path.exists():
            mtime_before = facts_path.stat().st_mtime
        else:
            mtime_before = None
        ep.score_claim("HERMES test claim", OBSIDIAN_VAULT / "02_HYPOTHESES" / "HYPOTHESES.md")
        if mtime_before is not None:
            self.assertEqual(facts_path.stat().st_mtime, mtime_before)

    def test_approved_od_for_entity_is_read_only(self) -> None:
        """_approved_od_for_entity must never raise; always returns bool."""
        ep = _import_ep()
        result = ep._approved_od_for_entity("HERMES")
        self.assertIsInstance(result, bool)

    def test_operator_decisions_dir_not_written_by_engine(self) -> None:
        """Engine must not create files in OPERATOR_DECISIONS/ during normal run."""
        ep = _import_ep()
        od_dir = ep._OPERATOR_DECISIONS_DIR
        files_before = set(od_dir.iterdir()) if od_dir.exists() else set()
        ep.run_evidence_analysis(write_outputs=False)
        files_after = set(od_dir.iterdir()) if od_dir.exists() else set()
        self.assertEqual(files_before, files_after)


if __name__ == "__main__":
    unittest.main()
