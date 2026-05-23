"""
test_memory_decay_engine.py — Phase 59C: Memory Decay Engine tests.

Covers: decay score computation, state assignment, link counting,
note scoring, full build, read-only checks, output structure, safety flags.
"""

import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import memory_decay_engine as mde


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _write_note(path: Path, content: str = "# Test\n\ncontent") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _age_note(path: Path, days: float) -> None:
    """Set mtime of a note to `days` days ago."""
    ts = time.time() - days * 86400
    os.utime(path, (ts, ts))


def _build_minimal_vault(tmp: Path) -> Path:
    """Build a minimal test vault with notes across decay tiers."""
    vault = tmp / "vault"

    # ACTIVE tier: recent frontier note (0 days old, frontier links)
    f_dir = vault / "05_ACTIVE_FRONTIERS"
    _write_note(
        f_dir / "FRONTIER_TEST_ACTIVE.md",
        "# Active Frontier\n\n[[FRONTIER_OTHER]] [[DM-20260523-1234_Test]]\n\n"
        "Some content here linking to [[QR-TEST]] [[FRONTIER_MORE]]",
    )

    # COOLING tier: 20-day-old synthesis note with some links
    s_dir = vault / "52_NOVEL_SYNTHESIS"
    n = s_dir / "NOVEL-SYNTH-COOLING.md"
    _write_note(n, "# Cooling Synthesis\n\n[[QR-TEST]] [[FRONTIER_CONTINUITY]]\n\ncontent")
    _age_note(n, 20)

    # STALE tier: 50-day-old proposal note with no links
    p_dir = vault / "18_COGNITION_PROPOSALS"
    stale = p_dir / "GEN-STALE-PROPOSAL.md"
    _write_note(stale, "# Old Proposal\n\nNo links here. Just text.")
    _age_note(stale, 50)

    # Decision note: operator-reviewed, 3 days old
    dm_dir = vault / "57_DECISION_MEMORY" / "ACCEPTED"
    _write_note(
        dm_dir / "DM-20260523-AAAA_Test_Decision.md",
        "# Test Decision\n\nauthor: operator\n"
        "operator_review_status: REVIEWED\n\n"
        "## Operator Notes\n\nReviewed and accepted.\n\n"
        "[[FRONTIER_TEST]] [[QR-CHAIN-001]]",
    )
    _age_note(dm_dir / "DM-20260523-AAAA_Test_Decision.md", 3)

    return vault


# ---------------------------------------------------------------------------
# Test: state assignment
# ---------------------------------------------------------------------------

class TestDecayStateAssignment(unittest.TestCase):

    def test_active_at_high_score(self):
        self.assertEqual(mde.assign_decay_state(85.0), "ACTIVE")

    def test_active_at_threshold(self):
        self.assertEqual(mde.assign_decay_state(70.0), "ACTIVE")

    def test_cooling_just_below_active(self):
        self.assertEqual(mde.assign_decay_state(69.9), "COOLING")

    def test_cooling_at_threshold(self):
        self.assertEqual(mde.assign_decay_state(40.0), "COOLING")

    def test_stale_just_below_cooling(self):
        self.assertEqual(mde.assign_decay_state(39.9), "STALE")

    def test_stale_at_threshold(self):
        self.assertEqual(mde.assign_decay_state(15.0), "STALE")

    def test_archived_below_stale(self):
        self.assertEqual(mde.assign_decay_state(14.9), "ARCHIVED")

    def test_archived_at_zero(self):
        self.assertEqual(mde.assign_decay_state(0.0), "ARCHIVED")

    def test_all_states_covered(self):
        scores = [0, 10, 15, 25, 40, 55, 70, 90, 100]
        states = {mde.assign_decay_state(s) for s in scores}
        self.assertEqual(states, {"ACTIVE", "COOLING", "STALE", "ARCHIVED"})


# ---------------------------------------------------------------------------
# Test: wikilink counting
# ---------------------------------------------------------------------------

class TestWikilinkCounting(unittest.TestCase):

    def test_empty_content(self):
        self.assertEqual(mde.count_wikilinks(""), 0)

    def test_single_link(self):
        self.assertEqual(mde.count_wikilinks("[[NOTE_A]]"), 1)

    def test_multiple_links(self):
        self.assertEqual(mde.count_wikilinks("[[A]] and [[B]] and [[C]]"), 3)

    def test_link_with_alias(self):
        self.assertEqual(mde.count_wikilinks("[[NOTE_A|Alias Text]]"), 1)

    def test_link_with_header(self):
        self.assertEqual(mde.count_wikilinks("[[NOTE_A#Section]]"), 1)

    def test_no_double_bracket_no_match(self):
        self.assertEqual(mde.count_wikilinks("[single bracket]"), 0)

    def test_duplicate_links_counted_separately(self):
        self.assertEqual(mde.count_wikilinks("[[A]] [[A]] [[A]]"), 3)


class TestFrontierLinkCounting(unittest.TestCase):

    def test_empty(self):
        self.assertEqual(mde.count_frontier_links(""), 0)

    def test_frontier_link_detected(self):
        self.assertEqual(mde.count_frontier_links("[[FRONTIER_TEST_ABC]]"), 1)

    def test_non_frontier_not_counted(self):
        self.assertEqual(mde.count_frontier_links("[[NOTE_A]] [[DM-TEST]]"), 0)

    def test_multiple_frontiers(self):
        content = "[[FRONTIER_A]] text [[FRONTIER_B]] more [[FRONTIER_C]]"
        self.assertEqual(mde.count_frontier_links(content), 3)

    def test_frontier_with_suffix(self):
        self.assertEqual(mde.count_frontier_links("[[FRONTIER_EV_BLINDNESS-abc123]]"), 1)


class TestDecisionLinkCounting(unittest.TestCase):

    def test_empty(self):
        self.assertEqual(mde.count_decision_links(""), 0)

    def test_dm_link_detected(self):
        self.assertEqual(mde.count_decision_links("[[DM-20260523-ABCD_Title]]"), 1)

    def test_multiple_dm_links(self):
        content = "[[DM-20260523-AAAA_A]] and [[DM-20260523-BBBB_B]]"
        self.assertEqual(mde.count_decision_links(content), 2)

    def test_non_dm_not_counted(self):
        self.assertEqual(mde.count_decision_links("[[FRONTIER_A]] [[QR-TEST]]"), 0)


class TestContradictionCounting(unittest.TestCase):

    def test_empty(self):
        self.assertEqual(mde.count_contradiction_refs(""), 0)

    def test_contra_link(self):
        self.assertEqual(mde.count_contradiction_refs("[[CONTRA-TEST-001]]"), 1)

    def test_contradiction_word(self):
        self.assertEqual(mde.count_contradiction_refs("This is a contradiction"), 1)

    def test_multiple_refs(self):
        content = "[[CONTRA-A]] and [[CONTRA-B]] and another contradiction"
        self.assertEqual(mde.count_contradiction_refs(content), 3)


class TestOperatorTouchCounting(unittest.TestCase):

    def test_empty(self):
        self.assertEqual(mde.count_operator_touches(""), 0)

    def test_reviewed_marker(self):
        self.assertEqual(mde.count_operator_touches("operator_review_status: REVIEWED"), 1)

    def test_operator_notes_section(self):
        self.assertEqual(mde.count_operator_touches("## Operator Notes\n\nContent"), 1)

    def test_author_operator(self):
        self.assertEqual(mde.count_operator_touches("author: operator"), 1)

    def test_all_three_markers(self):
        content = "author: operator\noperator_review_status: REVIEWED\n## Operator Notes\n"
        self.assertEqual(mde.count_operator_touches(content), 3)

    def test_partial_markers(self):
        content = "operator_review_status: PENDING\n"
        self.assertEqual(mde.count_operator_touches(content), 0)


# ---------------------------------------------------------------------------
# Test: decay score computation
# ---------------------------------------------------------------------------

class TestDecayScoreComputation(unittest.TestCase):

    def _score(self, **kwargs) -> float:
        defaults = dict(
            last_review_days=0,
            link_frequency=0,
            frontier_links=0,
            decision_links=0,
            attention_pressure="COLD",
            contradiction_count=0,
            operator_touch_count=0,
            review_age=1.0,
        )
        defaults.update(kwargs)
        return mde.compute_decay_score(**defaults)

    def test_base_score_no_factors(self):
        # With review_age=1.0 (not penalized), 0 days, no links, COLD attention
        score = self._score()
        # base=60, no age penalty, no link bonus, no attention, no penalty
        self.assertAlmostEqual(score, 60.0)

    def test_age_decay(self):
        score_new = self._score(last_review_days=0)
        score_old = self._score(last_review_days=40)
        self.assertLess(score_old, score_new)

    def test_age_decay_capped(self):
        score_80d = self._score(last_review_days=80)
        score_200d = self._score(last_review_days=200)
        # Both should cap at max age decay
        self.assertAlmostEqual(score_80d, score_200d)

    def test_max_age_decay_value(self):
        # 80+ days: penalty = MAX_AGE_DECAY = 40
        score = self._score(last_review_days=100)
        self.assertAlmostEqual(score, mde.BASE_SCORE - mde.MAX_AGE_DECAY)

    def test_link_bonus_increases_score(self):
        score_no_links = self._score(link_frequency=0)
        score_links = self._score(link_frequency=5)
        self.assertGreater(score_links, score_no_links)

    def test_link_bonus_capped(self):
        score_8_links = self._score(link_frequency=8)
        score_20_links = self._score(link_frequency=20)
        # Both capped at MAX_LINK_BONUS
        self.assertAlmostEqual(score_8_links, score_20_links)

    def test_frontier_link_bonus(self):
        score_no = self._score(frontier_links=0)
        score_yes = self._score(frontier_links=2)
        self.assertGreater(score_yes, score_no)

    def test_decision_link_bonus(self):
        score_no = self._score(decision_links=0)
        score_yes = self._score(decision_links=2)
        self.assertGreater(score_yes, score_no)

    def test_attention_active_bonus(self):
        score_cold = self._score(attention_pressure="COLD")
        score_active = self._score(attention_pressure="ACTIVE")
        self.assertGreater(score_active, score_cold)

    def test_attention_tier_ordering(self):
        tiers = ["ACTIVE", "HOT", "WARM", "COLD"]
        scores = [self._score(attention_pressure=t) for t in tiers]
        for i in range(len(scores) - 1):
            self.assertGreaterEqual(scores[i], scores[i + 1])

    def test_contradiction_penalty(self):
        score_no = self._score(contradiction_count=0)
        score_yes = self._score(contradiction_count=3)
        self.assertLess(score_yes, score_no)

    def test_contradiction_penalty_capped(self):
        score_4 = self._score(contradiction_count=4)
        score_20 = self._score(contradiction_count=20)
        self.assertAlmostEqual(score_4, score_20)

    def test_never_revisited_penalty(self):
        score_revisited = self._score(review_age=5.0)
        score_onceshot = self._score(review_age=0.0)
        self.assertLess(score_onceshot, score_revisited)

    def test_operator_touch_bonus(self):
        score_no = self._score(operator_touch_count=0)
        score_yes = self._score(operator_touch_count=2)
        self.assertGreater(score_yes, score_no)

    def test_score_clamped_zero(self):
        # Maximally bad: old, no links, contradictions, never revisited
        score = self._score(
            last_review_days=200,
            contradiction_count=10,
            review_age=0.0,
            attention_pressure="ARCHIVED",
        )
        self.assertGreaterEqual(score, 0.0)

    def test_score_clamped_hundred(self):
        # Maximally good: brand new, many links, all bonuses
        score = self._score(
            last_review_days=0,
            link_frequency=20,
            frontier_links=5,
            decision_links=5,
            attention_pressure="ACTIVE",
            operator_touch_count=5,
            review_age=10.0,
        )
        self.assertLessEqual(score, 100.0)

    def test_score_is_float(self):
        score = self._score()
        self.assertIsInstance(score, float)


# ---------------------------------------------------------------------------
# Test: folder attention tier
# ---------------------------------------------------------------------------

class TestFolderAttentionTier(unittest.TestCase):

    def test_empty_folder_is_cold(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "empty"
            folder.mkdir()
            self.assertEqual(mde._folder_attention_tier(folder), "COLD")

    def test_fresh_note_is_active(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "folder"
            (folder).mkdir()
            (folder / "note.md").write_text("# Test")
            tier = mde._folder_attention_tier(folder)
            self.assertEqual(tier, "ACTIVE")

    def test_old_note_is_archived(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "folder"
            folder.mkdir()
            note = folder / "note.md"
            note.write_text("# Old")
            _age_note(note, 120)
            tier = mde._folder_attention_tier(folder)
            self.assertEqual(tier, "ARCHIVED")

    def test_hot_note(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "folder"
            folder.mkdir()
            note = folder / "note.md"
            note.write_text("# Hot")
            _age_note(note, 4)
            tier = mde._folder_attention_tier(folder)
            self.assertEqual(tier, "HOT")


# ---------------------------------------------------------------------------
# Test: score_note
# ---------------------------------------------------------------------------

class TestScoreNote(unittest.TestCase):

    def test_returns_required_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp) / "TEST_NOTE.md"
            note.write_text("# Test\n\n[[LINK_A]] [[FRONTIER_B]]")
            record = mde.score_note(note, "ACTIVE")
            required = {
                "note_path", "note_name", "decay_score", "memory_state",
                "last_review_days", "review_age_days", "link_frequency",
                "frontier_links", "decision_links", "contradiction_count",
                "operator_touch_count", "folder_tier",
            }
            self.assertEqual(required, set(record.keys()))

    def test_note_name_is_stem(self):
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp) / "MY_NOTE.md"
            note.write_text("# Test")
            record = mde.score_note(note, "WARM")
            self.assertEqual(record["note_name"], "MY_NOTE")

    def test_folder_tier_stored(self):
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp) / "note.md"
            note.write_text("# Test")
            record = mde.score_note(note, "HOT")
            self.assertEqual(record["folder_tier"], "HOT")

    def test_link_frequency_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp) / "note.md"
            note.write_text("# Test\n\n[[A]] [[B]] [[C]]")
            record = mde.score_note(note, "COLD")
            self.assertEqual(record["link_frequency"], 3)

    def test_frontier_links_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp) / "note.md"
            note.write_text("# Test\n\n[[FRONTIER_A]] [[FRONTIER_B]]")
            record = mde.score_note(note, "COLD")
            self.assertEqual(record["frontier_links"], 2)

    def test_decay_score_in_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp) / "note.md"
            note.write_text("# Test")
            record = mde.score_note(note, "ACTIVE")
            self.assertGreaterEqual(record["decay_score"], 0.0)
            self.assertLessEqual(record["decay_score"], 100.0)

    def test_memory_state_is_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp) / "note.md"
            note.write_text("# Test")
            record = mde.score_note(note, "WARM")
            self.assertIn(record["memory_state"], mde.MEMORY_STATES)

    def test_old_note_has_higher_review_days(self):
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp) / "note.md"
            note.write_text("# Test")
            _age_note(note, 30)
            record = mde.score_note(note, "COLD")
            self.assertGreater(record["last_review_days"], 25)

    def test_operator_review_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp) / "note.md"
            note.write_text("author: operator\noperator_review_status: REVIEWED\n## Operator Notes\n\nok")
            record = mde.score_note(note, "ACTIVE")
            self.assertEqual(record["operator_touch_count"], 3)


# ---------------------------------------------------------------------------
# Test: build_memory_decay_status (integration)
# ---------------------------------------------------------------------------

class TestBuildMemoryDecayStatus(unittest.TestCase):

    def test_writes_four_output_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            mde.build_memory_decay_status(out_dir, vault)
            for fname in ("memory_decay_status.json", "stale_memory_report.json",
                          "archive_candidates.json", "attention_decay_pressure.json"):
                self.assertTrue((out_dir / fname).exists(), f"Missing {fname}")

    def test_result_has_required_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            result = mde.build_memory_decay_status(out_dir, vault)
            for key in ("generated_at", "overall_health", "total_scored_notes",
                        "avg_decay_score", "state_counts", "stale_pct",
                        "archive_candidate_count", "folder_summaries"):
                self.assertIn(key, result)

    def test_safety_flags_all_false(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            result = mde.build_memory_decay_status(out_dir, vault)
            for key, val in result["safety"].items():
                self.assertFalse(val, f"safety.{key} should be False")

    def test_all_outputs_valid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            mde.build_memory_decay_status(out_dir, vault)
            for fname in ("memory_decay_status.json", "stale_memory_report.json",
                          "archive_candidates.json", "attention_decay_pressure.json"):
                data = json.loads((out_dir / fname).read_text(encoding="utf-8"))
                self.assertIsInstance(data, dict)

    def test_total_scored_notes_positive(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            result = mde.build_memory_decay_status(out_dir, vault)
            self.assertGreater(result["total_scored_notes"], 0)

    def test_state_counts_sum_to_total(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            result = mde.build_memory_decay_status(out_dir, vault)
            total = result["total_scored_notes"]
            count_sum = sum(result["state_counts"].values())
            self.assertEqual(total, count_sum)

    def test_overall_health_is_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            result = mde.build_memory_decay_status(out_dir, vault)
            self.assertIn(result["overall_health"], ("OK", "WARNING", "CRITICAL"))

    def test_empty_vault_produces_valid_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = tmp_path / "vault"
            vault.mkdir()
            out_dir = tmp_path / "decay"
            result = mde.build_memory_decay_status(out_dir, vault)
            self.assertEqual(result["total_scored_notes"], 0)
            self.assertEqual(result["overall_health"], "OK")

    def test_stale_pct_in_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            result = mde.build_memory_decay_status(out_dir, vault)
            self.assertGreaterEqual(result["stale_pct"], 0.0)
            self.assertLessEqual(result["stale_pct"], 100.0)

    def test_folder_summaries_include_layer(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            result = mde.build_memory_decay_status(out_dir, vault)
            for fs in result["folder_summaries"]:
                self.assertIn("layer", fs)
                self.assertIn("folder_tier", fs)
                self.assertIn("avg_decay_score", fs)

    def test_archive_candidates_json_has_advisory(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            mde.build_memory_decay_status(out_dir, vault)
            data = json.loads((out_dir / "archive_candidates.json").read_text(encoding="utf-8"))
            self.assertIn("advisory", data)

    def test_stale_notes_sorted_by_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            mde.build_memory_decay_status(out_dir, vault)
            data = json.loads((out_dir / "stale_memory_report.json").read_text(encoding="utf-8"))
            scores = [n["decay_score"] for n in data["stale_notes"]]
            self.assertEqual(scores, sorted(scores))

    def test_attention_decay_pressure_has_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            mde.build_memory_decay_status(out_dir, vault)
            data = json.loads((out_dir / "attention_decay_pressure.json").read_text(encoding="utf-8"))
            for key in ("active_count", "cooling_count", "stale_count", "archived_count"):
                self.assertIn(key, data)

    def test_stale_old_note_classified_correctly(self):
        # A 50-day-old note with no links should be STALE or ARCHIVED
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = tmp_path / "vault"
            proposal_dir = vault / "18_COGNITION_PROPOSALS"
            stale = proposal_dir / "GEN-STALE.md"
            _write_note(stale, "# Old Proposal\n\nNo links here at all.")
            _age_note(stale, 50)
            out_dir = tmp_path / "decay"
            result = mde.build_memory_decay_status(out_dir, vault)
            stale_count = result["state_counts"].get("STALE", 0) + result["state_counts"].get("ARCHIVED", 0)
            self.assertGreater(stale_count, 0)


# ---------------------------------------------------------------------------
# Test: read-only status checks
# ---------------------------------------------------------------------------

class TestMemoryDecayStatusCheck(unittest.TestCase):

    def test_not_run_when_no_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "decay"
            result = mde.memory_decay_status_check(out_dir)
            self.assertEqual(result["status"], "NOT_RUN")

    def test_ready_after_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            mde.build_memory_decay_status(out_dir, vault)
            result = mde.memory_decay_status_check(out_dir)
            self.assertEqual(result["status"], "READY")

    def test_check_does_not_modify_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            mde.build_memory_decay_status(out_dir, vault)
            mtime_before = (out_dir / "memory_decay_status.json").stat().st_mtime
            mde.memory_decay_status_check(out_dir)
            mtime_after = (out_dir / "memory_decay_status.json").stat().st_mtime
            self.assertEqual(mtime_before, mtime_after)

    def test_error_on_corrupt_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "decay"
            out_dir.mkdir()
            (out_dir / "memory_decay_status.json").write_text("NOT JSON")
            result = mde.memory_decay_status_check(out_dir)
            self.assertEqual(result["status"], "ERROR")

    def test_stale_report_check_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "decay"
            result = mde.stale_report_check(out_dir)
            self.assertEqual(result["status"], "NOT_RUN")

    def test_stale_report_check_ready(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            mde.build_memory_decay_status(out_dir, vault)
            result = mde.stale_report_check(out_dir)
            self.assertEqual(result["status"], "READY")
            self.assertIn("stale_count", result)
            self.assertIn("stale_pct", result)

    def test_archive_candidates_check_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "decay"
            result = mde.archive_candidates_check(out_dir)
            self.assertEqual(result["status"], "NOT_RUN")

    def test_archive_candidates_check_ready(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            mde.build_memory_decay_status(out_dir, vault)
            result = mde.archive_candidates_check(out_dir)
            self.assertEqual(result["status"], "READY")
            self.assertIn("archive_candidate_count", result)

    def test_memory_pressure_check_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "decay"
            result = mde.memory_pressure_check(out_dir)
            self.assertEqual(result["status"], "NOT_RUN")

    def test_memory_pressure_check_ready(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            mde.build_memory_decay_status(out_dir, vault)
            result = mde.memory_pressure_check(out_dir)
            self.assertEqual(result["status"], "READY")
            self.assertIn("avg_decay_score", result)


# ---------------------------------------------------------------------------
# Test: output structure and safety
# ---------------------------------------------------------------------------

class TestOutputStructure(unittest.TestCase):

    def test_status_has_generated_at_iso(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            result = mde.build_memory_decay_status(out_dir, vault)
            self.assertIn("T", result["generated_at"])

    def test_stale_report_has_stale_notes_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            mde.build_memory_decay_status(out_dir, vault)
            data = json.loads((out_dir / "stale_memory_report.json").read_text(encoding="utf-8"))
            self.assertIn("stale_notes", data)
            self.assertIsInstance(data["stale_notes"], list)

    def test_archive_candidates_list_capped_at_30(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = tmp_path / "vault"
            # Create 40 stale notes
            p_dir = vault / "18_COGNITION_PROPOSALS"
            for i in range(40):
                note = p_dir / f"GEN-STALE-{i:03d}.md"
                _write_note(note, "# Old")
                _age_note(note, 200)
            out_dir = tmp_path / "decay"
            mde.build_memory_decay_status(out_dir, vault)
            data = json.loads((out_dir / "archive_candidates.json").read_text(encoding="utf-8"))
            self.assertLessEqual(len(data["candidates"]), 30)

    def test_safety_vault_notes_moved_false(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            result = mde.build_memory_decay_status(out_dir, vault)
            self.assertFalse(result["safety"]["vault_notes_moved"])

    def test_no_vault_mutations(self):
        # Verify no .md files are written to the vault during scoring
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            # Count vault files before
            before = {str(f) for f in vault.rglob("*.md")}
            out_dir = tmp_path / "decay"
            mde.build_memory_decay_status(out_dir, vault)
            # Count vault files after
            after = {str(f) for f in vault.rglob("*.md")}
            self.assertEqual(before, after, "Vault files changed — unexpected mutation")


# ---------------------------------------------------------------------------
# Test: MEMORY_STATES and constants
# ---------------------------------------------------------------------------

class TestConstants(unittest.TestCase):

    def test_memory_states_complete(self):
        self.assertEqual(mde.MEMORY_STATES, ("ACTIVE", "COOLING", "STALE", "ARCHIVED"))

    def test_state_thresholds_descending(self):
        thresholds = [
            mde.STATE_THRESHOLDS["ACTIVE"],
            mde.STATE_THRESHOLDS["COOLING"],
            mde.STATE_THRESHOLDS["STALE"],
            mde.STATE_THRESHOLDS["ARCHIVED"],
        ]
        for i in range(len(thresholds) - 1):
            self.assertGreater(thresholds[i], thresholds[i + 1])

    def test_base_score_in_range(self):
        self.assertGreater(mde.BASE_SCORE, 0)
        self.assertLess(mde.BASE_SCORE, 100)

    def test_max_age_decay_less_than_base(self):
        # Can't decay past 0 with just age
        self.assertLess(mde.MAX_AGE_DECAY, mde.BASE_SCORE)

    def test_attention_bonuses_ordering(self):
        bonuses = mde.ATTENTION_BONUSES
        self.assertGreater(bonuses["ACTIVE"], bonuses["HOT"])
        self.assertGreater(bonuses["HOT"], bonuses["WARM"])
        self.assertGreater(bonuses["WARM"], bonuses["COLD"])


# ---------------------------------------------------------------------------
# Test: idempotency
# ---------------------------------------------------------------------------

class TestIdempotency(unittest.TestCase):

    def test_two_builds_same_health(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vault = _build_minimal_vault(tmp_path)
            out_dir = tmp_path / "decay"
            r1 = mde.build_memory_decay_status(out_dir, vault)
            r2 = mde.build_memory_decay_status(out_dir, vault)
            self.assertEqual(r1["overall_health"], r2["overall_health"])
            self.assertEqual(r1["total_scored_notes"], r2["total_scored_notes"])


if __name__ == "__main__":
    unittest.main()
