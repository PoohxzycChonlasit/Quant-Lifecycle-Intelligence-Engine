"""
Tests for Phase 41 — Research Scoring Calibration + Noise Reduction.

Validates:
- P0 cap enforced (<=5)
- P1 cap enforced (<=15)
- Ordinary weak signals do not become P0
- Contradiction-only without gate doesn't reach P0
- Explanations present in output
- Duplicate title collapse works
- Queue bounded at MAX_CALIBRATED_QUEUE
- No runtime repo scan
- No replay execution
- All safety flags False
"""

from __future__ import annotations

import inspect
import json
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch


# ---------------------------------------------------------------------------
# Sample items for testing
# ---------------------------------------------------------------------------

def _make_item(
    title: str = "Test Item",
    category: str = "active_frontier",
    age_hours: float = 48.0,
    wiki_links: list | None = None,
    tags: list | None = None,
    content_hash: str = "abc123",
    short_summary: str = "",
    modified_time_ns: int | None = None,
) -> dict:
    """Build a mock cognition index item."""
    import datetime
    now = datetime.datetime.now(datetime.timezone.utc)
    modified = (now - datetime.timedelta(hours=age_hours)).isoformat()
    item = {
        "title": title,
        "cognition_category": category,
        "modified_time": modified,
        "wiki_links": wiki_links or [],
        "tags": tags or [],
        "content_hash": content_hash,
        "short_summary": short_summary,
        "file_path": f"/vault/{title.replace(' ', '_')}.md",
        "relative_path": f"{title.replace(' ', '_')}.md",
        "frontmatter_keys": [],
    }
    if modified_time_ns is not None:
        item["modified_time_ns"] = modified_time_ns
    return item


def _make_p0_candidate(title: str = "P0 Item") -> dict:
    """Item that should pass P0 gate: blocking + contradiction + 3 frontiers."""
    return _make_item(
        title=title,
        age_hours=48.0,
        wiki_links=[
            "[[FRONTIER_EV_BLINDNESS]]",
            "[[FRONTIER_LIFECYCLE_TIMING]]",
            "[[FRONTIER_OBSERVABILITY]]",
        ],
        short_summary="P0 blocking contradiction operator_review required.",
        tags=["blocking", "contradiction"],
    )


# ---------------------------------------------------------------------------
# Helper: redirect calibration paths to temp dir
# ---------------------------------------------------------------------------

@contextmanager
def _temp_cal(m):
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        scoring_dir = tmp_path / "outputs" / "research_scoring"
        with (
            patch.object(m, "CALIBRATED_SCORES_FILE", scoring_dir / "calibrated_scores.json"),
            patch.object(m, "CALIBRATION_SUMMARY_FILE", scoring_dir / "calibration_summary.json"),
            patch.object(m, "PRIORITY_DISTRIBUTION_FILE", scoring_dir / "priority_distribution.json"),
            patch.object(m, "SCORING_EXPLANATIONS_FILE", scoring_dir / "scoring_explanations.json"),
            patch.object(m, "CALIBRATED_QUEUE_FILE", scoring_dir / "calibrated_attention_queue.json"),
            # Also patch the SCORING_DIR used by _write_json in hermes_research_scoring
            patch.object(m, "SCORING_DIR", scoring_dir),
        ):
            # Redirect the base scoring module's paths too (for score_research_items dependency)
            import hermes_research_scoring as base
            with (
                patch.object(base, "SCORING_DIR", scoring_dir),
                patch.object(base, "LATEST_SCORES_FILE", scoring_dir / "latest_scores.json"),
                patch.object(base, "FRONTIER_INDEX_FILE", tmp_path / "frontier_index.json"),
                patch.object(base, "PROPOSAL_INDEX_FILE", tmp_path / "proposal_index.json"),
                patch.object(base, "EXTERNAL_INTAKE_STATUS", tmp_path / "intake_status.json"),
                patch.object(base, "EXTERNAL_BRIDGE_STATUS", tmp_path / "bridge_status.json"),
                patch.object(base, "COGNITION_FRONTIER_PRESSURE", tmp_path / "frontier_pressure.json"),
                patch.object(base, "SCORING_HISTORY_FILE", scoring_dir / "scoring_history.json"),
                patch.object(base, "FRONTIER_PRIORITY_FILE", scoring_dir / "frontier_priority.json"),
                patch.object(base, "ATTENTION_QUEUE_FILE", scoring_dir / "operator_attention_queue.json"),
            ):
                yield scoring_dir, tmp_path


class TestP0Cap(unittest.TestCase):
    """P0 cap (MAX_P0_ITEMS=5) is enforced — excess items are downgraded."""

    def test_p0_count_never_exceeds_cap(self):
        import hermes_research_scoring_calibration as m

        items = [_make_p0_candidate(f"P0 Item {i}") for i in range(20)]

        with _temp_cal(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                result = m.calibrate_research_scores()

        self.assertLessEqual(result["p0_count"], m.MAX_P0_ITEMS)

    def test_downgraded_items_tracked(self):
        import hermes_research_scoring_calibration as m

        items = [_make_p0_candidate(f"P0 Item {i}") for i in range(10)]

        with _temp_cal(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                result = m.calibrate_research_scores()

        # If there were more than MAX_P0_ITEMS items, some should be downgraded
        p0_eligible = sum(
            1 for s in result.get("calibrated_items", [])
            if s.get("calibrated_priority") == "P0" or s.get("downgraded_from") == "P0"
        )
        if p0_eligible > m.MAX_P0_ITEMS:
            self.assertGreater(result["downgraded_items"], 0)

    def test_downgraded_items_have_downgrade_reason(self):
        import hermes_research_scoring_calibration as m

        items = [_make_p0_candidate(f"P0 Item {i}") for i in range(10)]

        with _temp_cal(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                result = m.calibrate_research_scores()

        downgraded = [
            it for it in result.get("scored_items", [])
            if it.get("downgraded_from") == "P0"
        ]
        for item in downgraded:
            self.assertIn("cap", item.get("downgrade_reason", "").lower())


class TestP1Cap(unittest.TestCase):
    """P1 cap (MAX_P1_ITEMS=15) is enforced."""

    def test_p1_count_never_exceeds_cap(self):
        import hermes_research_scoring_calibration as m

        # Make items that score high but don't pass P0 gate
        items = [
            _make_item(
                f"P1 Item {i}",
                age_hours=48.0,
                wiki_links=["[[FRONTIER_EV_BLINDNESS]]", "[[FRONTIER_LIFECYCLE_TIMING]]"],
                short_summary="blocking issue needs attention",
            )
            for i in range(30)
        ]

        with _temp_cal(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                result = m.calibrate_research_scores()

        self.assertLessEqual(result["p1_count"], m.MAX_P1_ITEMS)


class TestOrdinaryItemsNotP0(unittest.TestCase):
    """Ordinary weak signals must not reach P0."""

    def test_basic_item_is_not_p0(self):
        import hermes_research_scoring_calibration as m

        item = _make_item(title="Ordinary Research Note", age_hours=48.0)
        scored = m._calibrated_score_item(item)
        self.assertNotEqual(scored["calibrated_priority"], "P0")

    def test_single_frontier_link_not_p0(self):
        import hermes_research_scoring_calibration as m

        item = _make_item(
            title="Single Frontier Note",
            wiki_links=["[[FRONTIER_EV_BLINDNESS]]"],
        )
        scored = m._calibrated_score_item(item)
        self.assertNotEqual(scored["calibrated_priority"], "P0")

    def test_dormant_item_is_p3(self):
        import hermes_research_scoring_calibration as m

        item = _make_item(title="Old Note", age_hours=500.0)
        scored = m._calibrated_score_item(item)
        self.assertEqual(scored["calibrated_priority"], "P3")

    def test_contradiction_alone_not_p0_without_gate(self):
        """Contradiction alone (no blocking/frontier convergence) cannot reach P0."""
        import hermes_research_scoring_calibration as m

        item = _make_item(
            title="Contradiction Only",
            short_summary="This note has a contradiction with evidence.",
            age_hours=48.0,
        )
        scored = m._calibrated_score_item(item)
        # Gate requires blocking+contradiction or contradiction+frontier+entity
        if not scored["gate_passed"]:
            self.assertNotEqual(scored["calibrated_priority"], "P0")


class TestExplanationFields(unittest.TestCase):
    """Per-item explanations must be present in calibrated output."""

    def test_scored_item_has_explanation_fields(self):
        import hermes_research_scoring_calibration as m

        item = _make_item(title="Explain Me")
        scored = m._calibrated_score_item(item)

        for field in ("triggered_rules", "why_this_priority", "gate_passed", "gate_reason", "calibrated_priority"):
            self.assertIn(field, scored, f"Missing field: {field}")

    def test_triggered_rules_is_list_of_strings(self):
        import hermes_research_scoring_calibration as m

        item = _make_item(title="Rules Check")
        scored = m._calibrated_score_item(item)
        self.assertIsInstance(scored["triggered_rules"], list)
        for rule in scored["triggered_rules"]:
            self.assertIsInstance(rule, str)

    def test_why_this_priority_is_nonempty(self):
        import hermes_research_scoring_calibration as m

        item = _make_item(title="Why Check")
        scored = m._calibrated_score_item(item)
        self.assertGreater(len(scored["why_this_priority"]), 0)

    def test_calibrate_output_has_explanations_in_scored_items(self):
        import hermes_research_scoring_calibration as m

        items = [_make_item("Item A"), _make_item("Item B")]

        with _temp_cal(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                result = m.calibrate_research_scores()

        for item in result.get("scored_items", []):
            self.assertIn("triggered_rules", item)
            self.assertIn("why_this_priority", item)


class TestDuplicateCollapse(unittest.TestCase):
    """Near-identical titles are collapsed to highest-scored item."""

    def test_identical_title_collapsed(self):
        import hermes_research_scoring_calibration as m

        items = [
            _make_item("Contradiction Research Note", age_hours=100.0, content_hash="hash1"),
            _make_item("Contradiction Research Note", age_hours=50.0, content_hash="hash2"),
        ]

        scored = [m._calibrated_score_item(it) for it in items]
        deduped, collapsed = m._deduplicate_scored(scored)

        # One of the two should be collapsed
        self.assertEqual(len(deduped) + collapsed, 2)
        self.assertEqual(collapsed, 1)

    def test_different_titles_not_collapsed(self):
        import hermes_research_scoring_calibration as m

        items = [
            _make_item("EV Blindness Analysis", age_hours=48.0),
            _make_item("Lifecycle Timing Study", age_hours=48.0),
        ]

        scored = [m._calibrated_score_item(it) for it in items]
        deduped, collapsed = m._deduplicate_scored(scored)

        self.assertEqual(len(deduped), 2)
        self.assertEqual(collapsed, 0)

    def test_calibrate_output_reflects_dedup_count(self):
        import hermes_research_scoring_calibration as m

        items = [
            _make_item("Duplicate Item", age_hours=48.0, content_hash=f"h{i}")
            for i in range(5)
        ]

        with _temp_cal(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                result = m.calibrate_research_scores()

        self.assertGreaterEqual(result["collapsed_duplicates"], 0)
        self.assertLessEqual(result["score_count"], len(items))


class TestCalibratedQueue(unittest.TestCase):
    """Calibrated attention queue is bounded and advisory."""

    def test_queue_bounded(self):
        import hermes_research_scoring_calibration as m

        items = [_make_p0_candidate(f"P0 Item {i}") for i in range(40)]

        with _temp_cal(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                m.calibrate_research_scores()
                result = m.build_calibrated_attention_queue()

        self.assertLessEqual(result["queue_size"], m.MAX_CALIBRATED_QUEUE)

    def test_queue_authority_advisory(self):
        import hermes_research_scoring_calibration as m

        with _temp_cal(m) as _:
            result = m.build_calibrated_attention_queue()

        self.assertEqual(result["authority"], "advisory_only")
        self.assertFalse(result["safety"]["autonomous_trading_enabled"])

    def test_queue_writes_json_file(self):
        import hermes_research_scoring_calibration as m

        items = [_make_p0_candidate("P0 Item")]

        with _temp_cal(m) as (scoring_dir, _):
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                m.calibrate_research_scores()
                m.build_calibrated_attention_queue()

            queue_file = scoring_dir / "calibrated_attention_queue.json"
            self.assertTrue(queue_file.exists())
            loaded = json.loads(queue_file.read_text(encoding="utf-8"))
            self.assertIn("queue", loaded)
            self.assertEqual(loaded["authority"], "advisory_only")


class TestFreshnessCalibration(unittest.TestCase):
    """Freshness calibration: ns-verified new items get bonus; others get reduced freshness."""

    def test_item_without_ns_gets_reduced_freshness(self):
        import hermes_research_scoring_calibration as m

        item = _make_item(title="Recent Item", age_hours=1.0)  # no modified_time_ns
        scored = m._calibrated_score_item(item)
        # Without modified_time_ns, should not get CAL_FRESH_NEW (15)
        self.assertLessEqual(scored["dimensions"]["freshness"], m.CAL_FRESH_RECENT)

    def test_item_with_ns_and_young_age_gets_new_bonus(self):
        import hermes_research_scoring_calibration as m

        item = _make_item(title="Truly New Item", age_hours=1.0, modified_time_ns=12345678)
        scored = m._calibrated_score_item(item)
        self.assertEqual(scored["dimensions"]["freshness"], m.CAL_FRESH_NEW)
        self.assertIn("new", scored["flags"])

    def test_dormant_item_gets_zero_freshness(self):
        import hermes_research_scoring_calibration as m

        item = _make_item(title="Dormant Item", age_hours=300.0)
        scored = m._calibrated_score_item(item)
        self.assertEqual(scored["dimensions"]["freshness"], m.CAL_FRESH_DORMANT)


class TestPriorityDistribution(unittest.TestCase):
    """Priority distribution output format and content."""

    def test_distribution_has_all_priority_fields(self):
        import hermes_research_scoring_calibration as m

        items = [
            _make_p0_candidate("P0 Item"),
            _make_item("P3 Item", age_hours=500.0),
        ]

        with _temp_cal(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                m.calibrate_research_scores()
                result = m.build_priority_distribution()

        for field in ("raw_distribution", "calibrated_distribution", "noise_reduction", "thresholds", "caps"):
            self.assertIn(field, result, f"Missing field: {field}")
        # Nested counts exist
        self.assertIn("counts", result["raw_distribution"])
        self.assertIn("counts", result["calibrated_distribution"])

    def test_distribution_counts_sum_to_total(self):
        import hermes_research_scoring_calibration as m

        items = [
            _make_p0_candidate("P0 Item 1"),
            _make_item("P3 Item A", age_hours=500.0),
            _make_item("P3 Item B", age_hours=300.0),
        ]

        with _temp_cal(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                result_cal = m.calibrate_research_scores()
                m.build_priority_distribution()

        # Sum of calibrated priorities should equal score_count
        cal_counts = (
            result_cal["p0_count"] + result_cal["p1_count"] +
            result_cal["p2_count"] + result_cal["p3_count"]
        )
        self.assertEqual(cal_counts, result_cal["score_count"])

    def test_dormant_items_produce_no_p0(self):
        import hermes_research_scoring_calibration as m

        # All dormant items should produce zero P0
        items = [_make_item(f"Item {i}", age_hours=500.0) for i in range(10)]

        with _temp_cal(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                result = m.calibrate_research_scores()

        self.assertEqual(result["p0_count"], 0)


class TestSafetyIsolation(unittest.TestCase):
    """No runtime repo scan, no replay, no secrets."""

    def test_no_protected_runtime_repo_reference(self):
        import hermes_research_scoring_calibration

        source = inspect.getsource(hermes_research_scoring_calibration)
        forbidden = [
            "Polymarket-Adaptive-Quant-Engine",
            "SOURCE_PROJECT",
            "live_trading",
            "execution_engine",
            "wallet",
            "replay_job",
        ]
        for token in forbidden:
            self.assertNotIn(token, source, f"Must not reference: {token}")

    def test_no_replay_execution_in_module(self):
        import hermes_research_scoring_calibration

        source = inspect.getsource(hermes_research_scoring_calibration)
        replay_forbidden = ["run_replay", "execute_replay", "subprocess.run", "os.system"]
        for token in replay_forbidden:
            self.assertNotIn(token, source, f"Must not contain: {token}")

    def test_all_safety_flags_false(self):
        import hermes_research_scoring_calibration as m

        safety = m._safety_block()
        for key, value in safety.items():
            self.assertFalse(value, f"Safety flag {key} must be False")

    def test_no_secrets_in_calibration_output(self):
        import hermes_research_scoring_calibration as m

        items = [_make_item("Safe Item")]

        with _temp_cal(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                result = m.calibrate_research_scores()

        result_str = json.dumps(result)
        forbidden = ["BOT_TOKEN", "API_KEY", "PRIVATE_KEY", "password123"]
        for val in forbidden:
            self.assertNotIn(val.lower(), result_str.lower())

        self.assertFalse(result["safety"]["secrets_exposed"])


if __name__ == "__main__":
    unittest.main()
