"""
Tests for Phase 42 — Research Lifecycle Engine + Memory Decay + Archive Governance.

Validates:
- Lifecycle transitions work (NEW/ACTIVE/STALE/ARCHIVED/RESURRECTED)
- Stale detection works (>30d)
- Archive detection works (>90d)
- Resurrection detection works
- Notes are never deleted
- Archive is metadata-only
- Queue bounded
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
# Sample item helpers
# ---------------------------------------------------------------------------

def _make_item(
    title: str = "Test Item",
    age_hours: float = 48.0,
    wiki_links: list | None = None,
    tags: list | None = None,
    content_hash: str = "abc123",
    short_summary: str = "",
    category: str = "active_frontier",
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
# Helper: redirect lifecycle paths to temp dir
# ---------------------------------------------------------------------------

@contextmanager
def _temp_lifecycle(m):
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        lifecycle_dir = tmp_path / "outputs" / "research_lifecycle"
        scoring_dir = tmp_path / "outputs" / "research_scoring"
        with (
            patch.object(m, "LIFECYCLE_DIR", lifecycle_dir),
            patch.object(m, "LIFECYCLE_STATUS_FILE", lifecycle_dir / "lifecycle_status.json"),
            patch.object(m, "STALE_CANDIDATES_FILE", lifecycle_dir / "stale_candidates.json"),
            patch.object(m, "ARCHIVE_CANDIDATES_FILE", lifecycle_dir / "archive_candidates.json"),
            patch.object(m, "RESURRECTION_CANDIDATES_FILE", lifecycle_dir / "resurrection_candidates.json"),
            patch.object(m, "LIFECYCLE_HISTORY_FILE", lifecycle_dir / "lifecycle_history.json"),
            patch.object(m, "CALIBRATED_SCORES_FILE", scoring_dir / "calibrated_scores.json"),
        ):
            import hermes_research_scoring as base
            with (
                patch.object(base, "FRONTIER_INDEX_FILE", tmp_path / "frontier_index.json"),
                patch.object(base, "PROPOSAL_INDEX_FILE", tmp_path / "proposal_index.json"),
                patch.object(base, "EXTERNAL_INTAKE_STATUS", tmp_path / "intake_status.json"),
                patch.object(base, "EXTERNAL_BRIDGE_STATUS", tmp_path / "bridge_status.json"),
                patch.object(base, "COGNITION_FRONTIER_PRESSURE", tmp_path / "frontier_pressure.json"),
            ):
                yield lifecycle_dir, tmp_path


class TestLifecycleTransitions(unittest.TestCase):
    """Lifecycle transitions assign correct states."""

    def test_new_item_classified_as_new(self):
        import hermes_research_lifecycle as m

        item = _make_item(age_hours=24.0)  # 1 day
        enriched = m._enrich_item(item)
        self.assertEqual(enriched["lifecycle_state"], "NEW")

    def test_active_item_classified_as_active(self):
        import hermes_research_lifecycle as m

        item = _make_item(age_hours=10 * 24)  # 10 days
        enriched = m._enrich_item(item)
        self.assertEqual(enriched["lifecycle_state"], "ACTIVE")

    def test_stale_item_classified_as_stale(self):
        import hermes_research_lifecycle as m

        item = _make_item(age_hours=40 * 24)  # 40 days
        enriched = m._enrich_item(item)
        self.assertEqual(enriched["lifecycle_state"], "STALE")

    def test_archived_item_classified_as_archived(self):
        import hermes_research_lifecycle as m

        item = _make_item(age_hours=100 * 24)  # 100 days
        enriched = m._enrich_item(item)
        self.assertEqual(enriched["lifecycle_state"], "ARCHIVED")

    def test_lifecycle_boundary_new_to_active_at_7d(self):
        import hermes_research_lifecycle as m

        item_new = _make_item(age_hours=6 * 24)  # 6 days → NEW
        item_active = _make_item(age_hours=8 * 24)  # 8 days → ACTIVE
        self.assertEqual(m._enrich_item(item_new)["lifecycle_state"], "NEW")
        self.assertEqual(m._enrich_item(item_active)["lifecycle_state"], "ACTIVE")

    def test_lifecycle_boundary_active_to_stale_at_30d(self):
        import hermes_research_lifecycle as m

        item_active = _make_item(age_hours=29 * 24)  # 29 days → ACTIVE
        item_stale = _make_item(age_hours=31 * 24)   # 31 days → STALE
        self.assertEqual(m._enrich_item(item_active)["lifecycle_state"], "ACTIVE")
        self.assertEqual(m._enrich_item(item_stale)["lifecycle_state"], "STALE")

    def test_lifecycle_boundary_stale_to_archived_at_90d(self):
        import hermes_research_lifecycle as m

        item_stale = _make_item(age_hours=89 * 24)   # 89 days → STALE
        item_archived = _make_item(age_hours=91 * 24) # 91 days → ARCHIVED
        self.assertEqual(m._enrich_item(item_stale)["lifecycle_state"], "STALE")
        self.assertEqual(m._enrich_item(item_archived)["lifecycle_state"], "ARCHIVED")

    def test_enriched_item_has_required_fields(self):
        import hermes_research_lifecycle as m

        item = _make_item(title="Field Check")
        enriched = m._enrich_item(item)
        for field in ("id", "title", "lifecycle_state", "age_days", "decay",
                      "archive_by_metadata_only", "note_deletion_enabled"):
            self.assertIn(field, enriched, f"Missing field: {field}")

    def test_note_deletion_always_false(self):
        import hermes_research_lifecycle as m

        for age in [1, 10, 40, 100]:
            item = _make_item(age_hours=age * 24)
            enriched = m._enrich_item(item)
            self.assertFalse(enriched["note_deletion_enabled"])

    def test_archive_by_metadata_only_always_true(self):
        import hermes_research_lifecycle as m

        item = _make_item(age_hours=100 * 24)
        enriched = m._enrich_item(item)
        self.assertTrue(enriched["archive_by_metadata_only"])


class TestStaleDetection(unittest.TestCase):
    """Stale detection finds inactive items >30d."""

    def test_stale_candidates_returns_only_stale(self):
        import hermes_research_lifecycle as m

        items = [
            _make_item("New Item", age_hours=2 * 24),
            _make_item("Stale Item A", age_hours=40 * 24),
            _make_item("Stale Item B", age_hours=50 * 24),
        ]

        with _temp_lifecycle(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                m.run_research_lifecycle()
                result = m.get_stale_candidates()

        for c in result["candidates"]:
            self.assertEqual(c["lifecycle_state"], "STALE")

    def test_stale_candidates_sorted_by_age_descending(self):
        import hermes_research_lifecycle as m

        items = [
            _make_item("Stale A", age_hours=35 * 24),
            _make_item("Stale B", age_hours=60 * 24),
            _make_item("Stale C", age_hours=45 * 24),
        ]

        with _temp_lifecycle(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                m.run_research_lifecycle()
                result = m.get_stale_candidates()

        candidates = result["candidates"]
        for i in range(len(candidates) - 1):
            self.assertGreaterEqual(candidates[i]["age_days"], candidates[i + 1]["age_days"])

    def test_stale_candidates_bounded(self):
        import hermes_research_lifecycle as m

        items = [_make_item(f"Stale {i}", age_hours=(35 + i) * 24) for i in range(60)]

        with _temp_lifecycle(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                m.run_research_lifecycle()
                result = m.get_stale_candidates()

        self.assertLessEqual(result["stale_count"], m.MAX_STALE_CANDIDATES)

    def test_stale_candidates_writes_json_file(self):
        import hermes_research_lifecycle as m

        items = [_make_item("Stale Item", age_hours=40 * 24)]

        with _temp_lifecycle(m) as (lifecycle_dir, _):
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                m.run_research_lifecycle()
                m.get_stale_candidates()

            stale_file = lifecycle_dir / "stale_candidates.json"
            self.assertTrue(stale_file.exists())
            loaded = json.loads(stale_file.read_text(encoding="utf-8"))
            self.assertIn("candidates", loaded)
            self.assertEqual(loaded["authority"], "advisory_only")


class TestArchiveDetection(unittest.TestCase):
    """Archive detection finds inactive items >90d."""

    def test_archive_candidates_returns_only_archived(self):
        import hermes_research_lifecycle as m

        items = [
            _make_item("Active Item", age_hours=10 * 24),
            _make_item("Archived Item", age_hours=100 * 24),
        ]

        with _temp_lifecycle(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                m.run_research_lifecycle()
                result = m.get_archive_candidates()

        for c in result["candidates"]:
            self.assertEqual(c["lifecycle_state"], "ARCHIVED")

    def test_archive_governance_no_deletion(self):
        import hermes_research_lifecycle as m

        items = [_make_item("Old Item", age_hours=100 * 24)]

        with _temp_lifecycle(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                m.run_research_lifecycle()
                result = m.get_archive_candidates()

        self.assertFalse(result["governance"]["notes_deleted"])
        self.assertEqual(result["governance"]["archive_method"], "metadata_only")

    def test_archive_candidates_bounded(self):
        import hermes_research_lifecycle as m

        items = [_make_item(f"Old Item {i}", age_hours=(95 + i) * 24) for i in range(40)]

        with _temp_lifecycle(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                m.run_research_lifecycle()
                result = m.get_archive_candidates()

        self.assertLessEqual(result["archive_count"], m.MAX_ARCHIVE_CANDIDATES)

    def test_archive_candidates_advisory_only(self):
        import hermes_research_lifecycle as m

        with _temp_lifecycle(m) as _:
            result = m.get_archive_candidates()

        self.assertEqual(result["authority"], "advisory_only")

    def test_archive_candidate_metadata_field(self):
        import hermes_research_lifecycle as m

        items = [_make_item("Very Old Note", age_hours=100 * 24)]

        with _temp_lifecycle(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                m.run_research_lifecycle()
                result = m.get_archive_candidates()

        for c in result["candidates"]:
            self.assertTrue(c["archive_by_metadata_only"])
            self.assertFalse(c["note_deletion_enabled"])


class TestResurrection(unittest.TestCase):
    """Resurrection detection finds stale/archived items referenced again."""

    def test_stale_item_with_revival_signal_is_resurrected(self):
        import hermes_research_lifecycle as m

        item = _make_item(
            title="Revisited Research",
            age_hours=40 * 24,
            short_summary="This note was resurrected and revisited by the operator.",
        )
        enriched = m._enrich_item(item)
        self.assertEqual(enriched["lifecycle_state"], "RESURRECTED")

    def test_stale_item_with_high_links_is_resurrected(self):
        import hermes_research_lifecycle as m

        item = _make_item(
            title="High Link Stale",
            age_hours=40 * 24,
            wiki_links=[
                "[[FRONTIER_EV_BLINDNESS]]",
                "[[FRONTIER_LIFECYCLE_TIMING]]",
                "[[ENTITY_EV_BLINDNESS]]",
            ],
        )
        enriched = m._enrich_item(item)
        self.assertEqual(enriched["lifecycle_state"], "RESURRECTED")

    def test_regular_stale_item_not_resurrected(self):
        import hermes_research_lifecycle as m

        item = _make_item(
            title="Ordinary Stale Note",
            age_hours=40 * 24,
        )
        enriched = m._enrich_item(item)
        # No revival signals or high links → stays STALE
        self.assertEqual(enriched["lifecycle_state"], "STALE")

    def test_resurrection_candidates_bounded(self):
        import hermes_research_lifecycle as m

        items = [
            _make_item(
                f"Resurrected {i}",
                age_hours=40 * 24,
                short_summary="resurrected reference",
            )
            for i in range(30)
        ]

        with _temp_lifecycle(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                m.run_research_lifecycle()
                result = m.get_resurrection_candidates()

        self.assertLessEqual(result["resurrection_count"], m.MAX_RESURRECTION_CANDIDATES)

    def test_resurrection_candidates_advisory(self):
        import hermes_research_lifecycle as m

        with _temp_lifecycle(m) as _:
            result = m.get_resurrection_candidates()

        self.assertEqual(result["authority"], "advisory_only")
        self.assertFalse(result["governance"]["auto_promotion_enabled"])


class TestRunResearchLifecycle(unittest.TestCase):
    """run_research_lifecycle() writes lifecycle_status.json with correct counts."""

    def test_lifecycle_run_writes_status_file(self):
        import hermes_research_lifecycle as m

        items = [
            _make_item("New Item", age_hours=2 * 24),
            _make_item("Active Item", age_hours=15 * 24),
            _make_item("Stale Item", age_hours=40 * 24),
            _make_item("Archive Item", age_hours=100 * 24),
        ]

        with _temp_lifecycle(m) as (lifecycle_dir, _):
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                m.run_research_lifecycle()

            status_file = lifecycle_dir / "lifecycle_status.json"
            self.assertTrue(status_file.exists())
            loaded = json.loads(status_file.read_text(encoding="utf-8"))
            self.assertEqual(loaded["authority"], "advisory_only")
            self.assertIn("new_count", loaded)
            self.assertIn("stale_count", loaded)
            self.assertIn("archived_count", loaded)

    def test_lifecycle_counts_are_consistent(self):
        import hermes_research_lifecycle as m

        items = [
            _make_item("New", age_hours=24),
            _make_item("Active", age_hours=15 * 24),
            _make_item("Stale", age_hours=40 * 24),
            _make_item("Archived", age_hours=100 * 24),
        ]

        with _temp_lifecycle(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                result = m.run_research_lifecycle()

        total_in_states = (
            result["new_count"] + result["active_count"] +
            result["stale_count"] + result["archived_count"] +
            result["resurrected_count"]
        )
        self.assertEqual(total_in_states, result["total_items"])

    def test_lifecycle_governance_block(self):
        import hermes_research_lifecycle as m

        with _temp_lifecycle(m) as _:
            result = m.run_research_lifecycle()

        self.assertFalse(result["governance"]["notes_deleted"])
        self.assertEqual(result["governance"]["archive_method"], "metadata_only")
        self.assertFalse(result["governance"]["autonomous_mutation_enabled"])

    def test_lifecycle_appends_to_history(self):
        import hermes_research_lifecycle as m

        with _temp_lifecycle(m) as (lifecycle_dir, _):
            with patch("hermes_research_scoring._load_items_from_index", return_value=[]):
                m.run_research_lifecycle()
                m.run_research_lifecycle()

            history = json.loads((lifecycle_dir / "lifecycle_history.json").read_text(encoding="utf-8"))
            self.assertEqual(history["total_runs"], 2)
            self.assertEqual(len(history["entries"]), 2)

    def test_history_capped_at_max_entries(self):
        import hermes_research_lifecycle as m

        with _temp_lifecycle(m) as _:
            for i in range(m.MAX_LIFECYCLE_HISTORY + 10):
                m._append_lifecycle_history({"generated_at": f"2026-05-20T{i%24:02d}:00:00Z", "counts": {}})

            history = _read_lifecycle_history(m)
            self.assertLessEqual(len(history["entries"]), m.MAX_LIFECYCLE_HISTORY)


def _read_lifecycle_history(m) -> dict:
    """Helper: read history file from module's current LIFECYCLE_HISTORY_FILE path."""
    path = m.LIFECYCLE_HISTORY_FILE
    if not path.exists():
        return {"entries": [], "total_runs": 0}
    return json.loads(path.read_text(encoding="utf-8"))


class TestMemoryDecay(unittest.TestCase):
    """Memory decay scores erode as items age."""

    def test_new_item_has_high_freshness_remaining(self):
        import hermes_research_lifecycle as m

        item = _make_item(age_hours=12.0)  # 0.5 days
        decay = m._memory_decay_score(item)
        self.assertGreater(decay["freshness_remaining"], 20.0)

    def test_dormant_item_has_zero_freshness(self):
        import hermes_research_lifecycle as m

        item = _make_item(age_hours=100 * 24)  # 100 days
        decay = m._memory_decay_score(item)
        self.assertEqual(decay["freshness_remaining"], 0.0)

    def test_frontier_links_slow_pressure_decay(self):
        import hermes_research_lifecycle as m

        item_no_links = _make_item(age_hours=20 * 24)
        item_with_links = _make_item(
            age_hours=20 * 24,
            wiki_links=["[[FRONTIER_EV_BLINDNESS]]", "[[FRONTIER_LIFECYCLE_TIMING]]"],
        )
        decay_no = m._memory_decay_score(item_no_links)
        decay_with = m._memory_decay_score(item_with_links)

        self.assertGreaterEqual(decay_with["pressure_remaining"], decay_no["pressure_remaining"])

    def test_decay_output_has_all_fields(self):
        import hermes_research_lifecycle as m

        item = _make_item()
        decay = m._memory_decay_score(item)
        for field in ("freshness_remaining", "pressure_remaining", "proposal_remaining",
                      "frontier_remaining", "total_remaining", "total_decay_penalty", "age_days"):
            self.assertIn(field, decay, f"Missing decay field: {field}")

    def test_decay_values_are_non_negative(self):
        import hermes_research_lifecycle as m

        item = _make_item(age_hours=500 * 24)  # very old
        decay = m._memory_decay_score(item)
        for key in ("freshness_remaining", "pressure_remaining", "proposal_remaining",
                    "frontier_remaining", "total_remaining", "total_decay_penalty"):
            self.assertGreaterEqual(decay[key], 0.0, f"Decay field {key} is negative")


class TestLifecycleDigest(unittest.TestCase):
    """Lifecycle digest format."""

    def test_digest_contains_lifecycle_sections(self):
        import hermes_research_lifecycle as m

        mock_lifecycle = {
            "generated_at": "2026-05-20T00:00:00Z",
            "total_items": 10,
            "new_count": 2,
            "active_count": 5,
            "stale_count": 2,
            "archived_count": 1,
            "resurrected_count": 0,
        }
        digest = m.format_lifecycle_digest(mock_lifecycle)
        self.assertIn("Hermes Research Lifecycle Digest", digest)
        self.assertIn("New", digest)
        self.assertIn("Stale", digest)
        self.assertIn("Archived", digest)
        self.assertIn("NOT deleted", digest)


class TestSafetyIsolation(unittest.TestCase):
    """No runtime repo scan, no replay, no notes deleted, no secrets."""

    def test_no_protected_runtime_repo_reference(self):
        import hermes_research_lifecycle

        source = inspect.getsource(hermes_research_lifecycle)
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
        import hermes_research_lifecycle

        source = inspect.getsource(hermes_research_lifecycle)
        replay_forbidden = ["run_replay", "execute_replay", "subprocess.run", "os.system"]
        for token in replay_forbidden:
            self.assertNotIn(token, source, f"Must not contain: {token}")

    def test_all_safety_flags_false(self):
        import hermes_research_lifecycle as m

        safety = m._safety_block()
        for key, value in safety.items():
            self.assertFalse(value, f"Safety flag {key} must be False")

    def test_no_note_deletion_in_source(self):
        import hermes_research_lifecycle

        source = inspect.getsource(hermes_research_lifecycle)
        deletion_forbidden = ["unlink()", "rmdir()", "shutil.rmtree", "os.remove", ".delete("]
        for token in deletion_forbidden:
            self.assertNotIn(token, source, f"Must not contain deletion: {token}")

    def test_lifecycle_status_advisory_only(self):
        import hermes_research_lifecycle as m

        with _temp_lifecycle(m) as _:
            result = m.research_lifecycle_status()

        self.assertEqual(result["authority"], "advisory_only")
        self.assertFalse(result["safety"]["autonomous_trading_enabled"])
        self.assertFalse(result["safety"]["replay_trading_runtime_executed"])

    def test_no_secrets_in_lifecycle_output(self):
        import hermes_research_lifecycle as m

        items = [_make_item("Safe Item")]

        with _temp_lifecycle(m) as _:
            with patch("hermes_research_scoring._load_items_from_index", return_value=items):
                result = m.run_research_lifecycle()

        result_str = json.dumps(result)
        forbidden = ["BOT_TOKEN", "API_KEY", "PRIVATE_KEY", "password123"]
        for val in forbidden:
            self.assertNotIn(val.lower(), result_str.lower())

        self.assertFalse(result["safety"]["secrets_exposed"])


if __name__ == "__main__":
    unittest.main()
