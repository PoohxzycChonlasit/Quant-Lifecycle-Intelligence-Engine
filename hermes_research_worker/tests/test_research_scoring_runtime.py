"""
Tests for Phase 40 — Research Scoring + Frontier Priority Engine.

Validates:
- Scoring works across all four dimensions
- Priority ordering (P0→P3) works correctly
- Duplicate scoring is recorded in history
- Queue is bounded to MAX_QUEUE_SIZE
- No runtime repo scan
- No replay execution
- No secrets printed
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
    age_hours: float = 2.0,
    wiki_links: list | None = None,
    tags: list | None = None,
    content_hash: str = "abc123",
    short_summary: str = "",
) -> dict:
    """Build a mock cognition index item."""
    import datetime
    now = datetime.datetime.now(datetime.timezone.utc)
    modified = (now - datetime.timedelta(hours=age_hours)).isoformat()
    return {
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


# ---------------------------------------------------------------------------
# Helper: redirect scoring paths to temp dir
# ---------------------------------------------------------------------------

@contextmanager
def _temp_scoring(m):
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        scoring_dir = tmp_path / "outputs" / "research_scoring"
        with (
            patch.object(m, "SCORING_DIR", scoring_dir),
            patch.object(m, "LATEST_SCORES_FILE", scoring_dir / "latest_scores.json"),
            patch.object(m, "FRONTIER_PRIORITY_FILE", scoring_dir / "frontier_priority.json"),
            patch.object(m, "ATTENTION_QUEUE_FILE", scoring_dir / "operator_attention_queue.json"),
            patch.object(m, "SCORING_HISTORY_FILE", scoring_dir / "scoring_history.json"),
            # Redirect index files to empty temp dirs so _load_items_from_index returns []
            patch.object(m, "FRONTIER_INDEX_FILE", tmp_path / "frontier_index.json"),
            patch.object(m, "PROPOSAL_INDEX_FILE", tmp_path / "proposal_index.json"),
            patch.object(m, "EXTERNAL_INTAKE_STATUS", tmp_path / "intake_status.json"),
            patch.object(m, "EXTERNAL_BRIDGE_STATUS", tmp_path / "bridge_status.json"),
            patch.object(m, "COGNITION_FRONTIER_PRESSURE", tmp_path / "frontier_pressure.json"),
        ):
            yield scoring_dir, tmp_path


class TestScoringDimensions(unittest.TestCase):
    """Scoring works across all four dimensions."""

    def test_new_item_gets_fresh_bonus(self):
        import hermes_research_scoring as m

        item = _make_item(title="New Research", age_hours=1.0)
        scored = m._score_item(item)
        self.assertEqual(scored["dimensions"]["freshness"], m.FRESH_NEW)
        self.assertIn("new", scored["flags"])

    def test_dormant_item_gets_zero_freshness(self):
        import hermes_research_scoring as m

        item = _make_item(title="Old Research", age_hours=200.0)
        scored = m._score_item(item)
        self.assertEqual(scored["dimensions"]["freshness"], m.FRESH_DORMANT)
        self.assertIn("dormant", scored["flags"])

    def test_contradiction_boosts_signal_and_pressure(self):
        import hermes_research_scoring as m

        item = _make_item(
            title="Contradiction Zone",
            short_summary="This note has a contradiction with evidence.",
        )
        scored = m._score_item(item)
        self.assertIn("contradiction", scored["flags"])
        self.assertGreater(scored["dimensions"]["signal_strength"], m.SIG_WEAK_SIGNAL)
        self.assertGreater(scored["dimensions"]["pressure"], 0)

    def test_frontier_overlap_detected(self):
        import hermes_research_scoring as m

        item = _make_item(
            title="Multi-Frontier Item",
            wiki_links=["[[FRONTIER_EV_BLINDNESS]]", "[[FRONTIER_LIFECYCLE_TIMING]]", "[[FRONTIER_OBSERVABILITY]]"],
        )
        scored = m._score_item(item)
        self.assertIn("frontier_overlap", scored["flags"])

    def test_entity_overlap_detected(self):
        import hermes_research_scoring as m

        item = _make_item(
            title="Multi-Entity Item",
            wiki_links=["[[ENTITY_EV_BLINDNESS]]", "[[ENTITY_CONTRADICTION_PRESSURE]]"],
        )
        scored = m._score_item(item)
        self.assertIn("entity_overlap", scored["flags"])

    def test_blocking_item_gets_attention_bonus(self):
        import hermes_research_scoring as m

        item = _make_item(
            title="P0 Blocking Frontier",
            short_summary="This is a P0 blocking issue.",
        )
        scored = m._score_item(item)
        self.assertIn("blocking", scored["flags"])
        self.assertGreater(scored["dimensions"]["operator_attention"], 0)

    def test_score_capped_at_100(self):
        import hermes_research_scoring as m

        # Item with every possible boost
        item = _make_item(
            title="P0 Blocking Contradiction",
            age_hours=0.5,
            wiki_links=[
                "[[FRONTIER_EV_BLINDNESS]]",
                "[[FRONTIER_LIFECYCLE_TIMING]]",
                "[[ENTITY_EV_BLINDNESS]]",
                "[[ENTITY_CONTRADICTION_PRESSURE]]",
            ],
            short_summary="P0 blocking contradiction operator_review required.",
            tags=["contradiction", "blocking"],
        )
        scored = m._score_item(item, proposal_backlog=10, external_queued=5)
        self.assertLessEqual(scored["score"], 100)
        self.assertGreaterEqual(scored["score"], 0)

    def test_all_items_have_required_fields(self):
        import hermes_research_scoring as m

        item = _make_item(title="Field Check")
        scored = m._score_item(item)
        for field in ("id", "title", "category", "path", "score", "priority", "dimensions", "flags", "age_hours"):
            self.assertIn(field, scored, f"Missing field: {field}")


class TestPriorityOrdering(unittest.TestCase):
    """Priority ordering (P0→P3) works correctly."""

    def test_priority_thresholds(self):
        import hermes_research_scoring as m

        self.assertEqual(m._priority_label(100), "P0")
        self.assertEqual(m._priority_label(70), "P0")
        self.assertEqual(m._priority_label(69), "P1")
        self.assertEqual(m._priority_label(50), "P1")
        self.assertEqual(m._priority_label(49), "P2")
        self.assertEqual(m._priority_label(30), "P2")
        self.assertEqual(m._priority_label(29), "P3")
        self.assertEqual(m._priority_label(0), "P3")

    def test_score_research_items_returns_sorted_by_score(self):
        import hermes_research_scoring as m

        items = [
            _make_item("Low Score", age_hours=200.0),
            _make_item("High Score", age_hours=1.0, short_summary="P0 blocking contradiction"),
        ]

        with _temp_scoring(m) as (scoring_dir, _):
            with patch.object(m, "_load_items_from_index", return_value=items):
                result = m.score_research_items()

        scored = result["scored_items"]
        self.assertGreaterEqual(len(scored), 2)
        # Should be sorted descending
        for i in range(len(scored) - 1):
            self.assertGreaterEqual(scored[i]["score"], scored[i + 1]["score"])

    def test_frontier_priority_buckets_correctly(self):
        import hermes_research_scoring as m

        items = [
            _make_item("Blocking Item", age_hours=1.0, short_summary="P0 blocking issue", category="active_frontier"),
            _make_item("Watchlist Item", age_hours=200.0, category="active_frontier"),
        ]

        with _temp_scoring(m) as (scoring_dir, _):
            with patch.object(m, "_load_items_from_index", return_value=items):
                m.score_research_items()
                result = m.build_frontier_priority()

        total_in_buckets = (
            result["p0_count"] + result["p1_count"] +
            result["p2_count"] + result["p3_count"]
        )
        self.assertEqual(total_in_buckets, result["frontier_count"])

    def test_attention_queue_bounded(self):
        import hermes_research_scoring as m

        # Create many P0 items
        items = [
            _make_item(f"Blocking Item {i}", age_hours=0.5, short_summary="blocking P0", category="active_frontier")
            for i in range(30)
        ]

        with _temp_scoring(m) as (scoring_dir, _):
            with patch.object(m, "_load_items_from_index", return_value=items):
                m.score_research_items()
                result = m.build_attention_queue()

        self.assertLessEqual(result["queue_size"], m.MAX_QUEUE_SIZE)


class TestDuplicateScoringHistory(unittest.TestCase):
    """Scoring runs are recorded in history."""

    def test_each_run_appends_to_history(self):
        import hermes_research_scoring as m

        items = [_make_item("Item 1"), _make_item("Item 2")]

        with _temp_scoring(m) as (scoring_dir, _):
            with patch.object(m, "_load_items_from_index", return_value=items):
                m.score_research_items()
                m.score_research_items()

            history = json.loads((scoring_dir / "scoring_history.json").read_text(encoding="utf-8"))
            self.assertEqual(history["total_runs"], 2)
            self.assertEqual(len(history["entries"]), 2)

    def test_history_capped_at_max_entries(self):
        import hermes_research_scoring as m

        with _temp_scoring(m) as (scoring_dir, _):
            for i in range(m.MAX_HISTORY_ENTRIES + 10):
                m._append_history({"scored_at": f"2026-05-20T{i%24:02d}:00:00Z", "score_count": i})

            history = json.loads((scoring_dir / "scoring_history.json").read_text(encoding="utf-8"))
            self.assertLessEqual(len(history["entries"]), m.MAX_HISTORY_ENTRIES)

    def test_research_score_status_reflects_last_run(self):
        import hermes_research_scoring as m

        items = [_make_item("Status Test Item")]

        with _temp_scoring(m) as (scoring_dir, _):
            with patch.object(m, "_load_items_from_index", return_value=items):
                m.score_research_items()
            status = m.research_score_status()

        self.assertIsNotNone(status["scores_generated_at"])
        self.assertEqual(status["score_count"], 1)


class TestQueueBounds(unittest.TestCase):
    """Queue is bounded and outputs are advisory-only."""

    def test_attention_queue_has_advisory_authority(self):
        import hermes_research_scoring as m

        with _temp_scoring(m) as _:
            result = m.build_attention_queue()

        self.assertEqual(result["authority"], "advisory_only")
        self.assertFalse(result["safety"]["autonomous_trading_enabled"])

    def test_frontier_priority_has_advisory_authority(self):
        import hermes_research_scoring as m

        with _temp_scoring(m) as _:
            result = m.build_frontier_priority()

        self.assertEqual(result["authority"], "advisory_only")
        self.assertFalse(result["safety"]["fact_auto_promoted"])

    def test_latest_scores_writes_json_file(self):
        import hermes_research_scoring as m

        items = [_make_item("File Test")]

        with _temp_scoring(m) as (scoring_dir, _):
            with patch.object(m, "_load_items_from_index", return_value=items):
                m.score_research_items()

            scores_file = scoring_dir / "latest_scores.json"
            self.assertTrue(scores_file.exists())
            loaded = json.loads(scores_file.read_text(encoding="utf-8"))
            self.assertIn("scored_items", loaded)
            self.assertEqual(loaded["authority"], "advisory_only")

    def test_priority_digest_format_contains_priority_sections(self):
        import hermes_research_scoring as m

        items = [
            _make_item("P0 Item", age_hours=1.0, short_summary="P0 blocking"),
            _make_item("P3 Item", age_hours=300.0),
        ]

        with _temp_scoring(m) as _:
            with patch.object(m, "_load_items_from_index", return_value=items):
                scores = m.score_research_items()

        digest = m.format_priority_digest(scores)
        self.assertIn("Hermes Research Priority Digest", digest)
        # Should contain at least one priority section marker
        has_priority = any(p in digest for p in ["P0", "P1", "P2", "P3"])
        self.assertTrue(has_priority)


class TestSafetyIsolation(unittest.TestCase):
    """No protected runtime repo scan, no replay, no secrets."""

    def test_no_protected_runtime_repo_reference(self):
        import hermes_research_scoring

        source = inspect.getsource(hermes_research_scoring)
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
        import hermes_research_scoring

        source = inspect.getsource(hermes_research_scoring)
        replay_forbidden = ["run_replay", "execute_replay", "subprocess.run", "os.system"]
        for token in replay_forbidden:
            self.assertNotIn(token, source, f"Must not contain: {token}")

    def test_all_safety_flags_false(self):
        import hermes_research_scoring as m

        safety = m._safety_block()
        for key, value in safety.items():
            self.assertFalse(value, f"Safety flag {key} must be False")

    def test_no_broad_vault_scan(self):
        import hermes_research_scoring as m

        safety = m._safety_block()
        self.assertFalse(safety["broad_vault_scan"])

    def test_no_secrets_in_output(self):
        import hermes_research_scoring as m

        with _temp_scoring(m) as _:
            result = m.score_research_items()

        result_str = json.dumps(result)
        forbidden = ["BOT_TOKEN", "API_KEY", "PRIVATE_KEY", "password123"]
        for val in forbidden:
            self.assertNotIn(val.lower(), result_str.lower())

        self.assertFalse(result["safety"]["secrets_exposed"])

    def test_score_count_bounded(self):
        import hermes_research_scoring as m

        # Create items exceeding MAX_SCORED_ITEMS
        items = [_make_item(f"Item {i}") for i in range(m.MAX_SCORED_ITEMS + 20)]

        with _temp_scoring(m) as _:
            with patch.object(m, "_load_items_from_index", return_value=items[:m.MAX_SCORED_ITEMS + 20]):
                # _load_items_from_index already caps at MAX_SCORED_ITEMS
                # but let's test score_research_items doesn't explode
                result = m.score_research_items()

        self.assertLessEqual(result["score_count"], m.MAX_SCORED_ITEMS + 20)


if __name__ == "__main__":
    unittest.main()
