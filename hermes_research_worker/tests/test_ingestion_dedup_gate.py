"""Tests for ingestion_dedup_gate.py — Phase 60B."""

from __future__ import annotations

import json
import tempfile
import time
import unittest
from pathlib import Path

from ingestion_dedup_gate import (
    BLOCK_THRESHOLD,
    COOLDOWN_HOURS_DEFAULT,
    REPEATED_FRONTIER_THRESHOLD,
    WARN_THRESHOLD,
    blocked_ingestions_check,
    build_cluster_key_index,
    build_gate_status,
    check_cooldown,
    check_duplicate_cluster_key,
    check_gate,
    check_repeated_frontier,
    check_same_query_batch,
    check_same_representative,
    check_same_source,
    check_same_title,
    check_same_url,
    cooldown_status_check,
    decide_gate,
    extract_cluster_key,
    gate_status_check,
    record_gate_decision,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _write(path: Path, content: str = "# note") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _make_vault(tmp: str, subfolder: str, stems: list[str]) -> Path:
    vault = Path(tmp) / "vault"
    folder = vault / subfolder
    folder.mkdir(parents=True, exist_ok=True)
    for stem in stems:
        (folder / f"{stem}.md").write_text("# note", encoding="utf-8")
    return vault


# ---------------------------------------------------------------------------
# TestExtractClusterKey
# ---------------------------------------------------------------------------

class TestExtractClusterKey(unittest.TestCase):
    def test_strips_8_char_hash(self):
        self.assertEqual(extract_cluster_key("FOO-BAR-abcdef12"), "FOO-BAR")

    def test_strips_16_char_hash(self):
        self.assertEqual(extract_cluster_key("FOO-1234567890abcdef"), "FOO")

    def test_no_hash_unchanged(self):
        self.assertEqual(extract_cluster_key("MY-TOPIC"), "MY-TOPIC")

    def test_uppercases(self):
        self.assertEqual(extract_cluster_key("foo-bar"), "FOO-BAR")

    def test_strips_lowercase_hash(self):
        self.assertEqual(extract_cluster_key("TOPIC-deadbeef"), "TOPIC")

    def test_short_suffix_not_stripped(self):
        result = extract_cluster_key("TOPIC-abc123")
        self.assertIn("TOPIC", result)

    def test_empty_string(self):
        self.assertEqual(extract_cluster_key(""), "")


# ---------------------------------------------------------------------------
# TestBuildClusterKeyIndex
# ---------------------------------------------------------------------------

class TestBuildClusterKeyIndex(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self._tmp.cleanup()

    def test_empty_vault_returns_empty(self):
        vault = Path(self._tmp.name) / "vault"
        vault.mkdir()
        result = build_cluster_key_index(vault)
        self.assertEqual(result, {})

    def test_finds_notes_in_bridge_syntheses(self):
        vault = _make_vault(
            self._tmp.name,
            "INGESTION_QUEUE/bridge_syntheses",
            ["MY-TOPIC-abcdef12", "OTHER-abcdef12"],
        )
        result = build_cluster_key_index(vault)
        self.assertIn("MY-TOPIC", result)
        self.assertIn("OTHER", result)

    def test_groups_by_cluster_key(self):
        vault = _make_vault(
            self._tmp.name,
            "INGESTION_QUEUE/bridge_syntheses",
            ["FOO-aaaaaaaa", "FOO-bbbbbbbb", "BAR-cccccccc"],
        )
        result = build_cluster_key_index(vault)
        self.assertEqual(len(result["FOO"]), 2)
        self.assertEqual(len(result["BAR"]), 1)

    def test_excludes_non_md_files(self):
        folder = Path(self._tmp.name) / "vault" / "INGESTION_QUEUE" / "bridge_syntheses"
        folder.mkdir(parents=True)
        (folder / "NOTE.md").write_text("", encoding="utf-8")
        (folder / "image.png").write_text("", encoding="utf-8")
        vault = Path(self._tmp.name) / "vault"
        result = build_cluster_key_index(vault)
        # png should not be in index
        for paths in result.values():
            for p in paths:
                self.assertNotIn(".png", str(p))

    def test_missing_subfolders_skipped(self):
        vault = Path(self._tmp.name) / "vault"
        vault.mkdir()
        # No subfolders created — should not raise
        result = build_cluster_key_index(vault)
        self.assertEqual(result, {})


# ---------------------------------------------------------------------------
# TestCheckDuplicateClusterKey
# ---------------------------------------------------------------------------

class TestCheckDuplicateClusterKey(unittest.TestCase):
    def test_zero_notes_passes(self):
        r = check_duplicate_cluster_key("NEW-TOPIC", {})
        self.assertTrue(r["passed"])

    def test_one_note_warns(self):
        index = {"MY-TOPIC": [Path("a.md")]}
        r = check_duplicate_cluster_key("MY-TOPIC", index)
        self.assertFalse(r["passed"])
        self.assertEqual(r["category"], "WARNING")

    def test_two_notes_blocks(self):
        index = {"MY-TOPIC": [Path("a.md"), Path("b.md")]}
        r = check_duplicate_cluster_key("MY-TOPIC", index)
        self.assertFalse(r["passed"])
        self.assertEqual(r["category"], "BLOCK")

    def test_three_notes_blocks(self):
        index = {"X": [Path("a.md"), Path("b.md"), Path("c.md")]}
        r = check_duplicate_cluster_key("X", index)
        self.assertEqual(r["category"], "BLOCK")

    def test_existing_count_reported(self):
        index = {"X": [Path("a.md"), Path("b.md")]}
        r = check_duplicate_cluster_key("X", index)
        self.assertEqual(r["existing_count"], 2)

    def test_check_name(self):
        r = check_duplicate_cluster_key("X", {})
        self.assertEqual(r["check"], "duplicate_cluster_key")


# ---------------------------------------------------------------------------
# TestCheckRepeatedFrontier
# ---------------------------------------------------------------------------

class TestCheckRepeatedFrontier(unittest.TestCase):
    def test_below_threshold_passes(self):
        index = {"FRONTIER": [Path("a.md")] * (REPEATED_FRONTIER_THRESHOLD - 1)}
        r = check_repeated_frontier("FRONTIER", index)
        self.assertTrue(r["passed"])

    def test_at_threshold_blocks(self):
        index = {"FRONTIER": [Path(f"{i}.md") for i in range(REPEATED_FRONTIER_THRESHOLD)]}
        r = check_repeated_frontier("FRONTIER", index)
        self.assertFalse(r["passed"])
        self.assertEqual(r["category"], "BLOCK")

    def test_above_threshold_blocks(self):
        index = {"FRONTIER": [Path(f"{i}.md") for i in range(10)]}
        r = check_repeated_frontier("FRONTIER", index)
        self.assertEqual(r["category"], "BLOCK")

    def test_empty_index_passes(self):
        r = check_repeated_frontier("NEW", {})
        self.assertTrue(r["passed"])

    def test_custom_threshold(self):
        index = {"X": [Path("a.md"), Path("b.md")]}
        r = check_repeated_frontier("X", index, threshold=2)
        self.assertFalse(r["passed"])
        r2 = check_repeated_frontier("X", index, threshold=3)
        self.assertTrue(r2["passed"])


# ---------------------------------------------------------------------------
# TestCheckCooldown
# ---------------------------------------------------------------------------

class TestCheckCooldown(unittest.TestCase):
    def test_empty_state_passes(self):
        r = check_cooldown("KEY", {})
        self.assertTrue(r["passed"])

    def test_active_cooldown_fails(self):
        state = {"MY-KEY": {"until_epoch": time.time() + 7200, "until_iso": "future"}}
        r = check_cooldown("MY-KEY", state)
        self.assertFalse(r["passed"])
        self.assertEqual(r["category"], "COOLDOWN")

    def test_expired_cooldown_passes(self):
        state = {"OLD-KEY": {"until_epoch": time.time() - 100, "until_iso": "past"}}
        r = check_cooldown("OLD-KEY", state)
        self.assertTrue(r["passed"])

    def test_returns_cooldown_until(self):
        state = {"KEY": {"until_epoch": time.time() + 3600, "until_iso": "2099-01-01T00:00:00Z"}}
        r = check_cooldown("KEY", state)
        self.assertIn("cooldown_until", r)

    def test_hours_remaining_positive(self):
        state = {"KEY": {"until_epoch": time.time() + 3600, "until_iso": "future"}}
        r = check_cooldown("KEY", state)
        self.assertGreater(r.get("hours_remaining", 0), 0)

    def test_missing_key_passes(self):
        state = {"OTHER-KEY": {"until_epoch": time.time() + 3600}}
        r = check_cooldown("MY-KEY", state)
        self.assertTrue(r["passed"])


# ---------------------------------------------------------------------------
# TestCheckSameQueryBatch
# ---------------------------------------------------------------------------

class TestCheckSameQueryBatch(unittest.TestCase):
    def test_no_query_passes(self):
        r = check_same_query_batch(None, {})
        self.assertTrue(r["passed"])

    def test_empty_string_passes(self):
        r = check_same_query_batch("", {})
        self.assertTrue(r["passed"])

    def test_recent_query_in_cooldown(self):
        history = {"my_query": {"last_run_epoch": time.time() - 1800}}  # 30 min ago
        r = check_same_query_batch("my_query", history, cooldown_hours=24)
        self.assertFalse(r["passed"])
        self.assertEqual(r["category"], "COOLDOWN")

    def test_old_query_passes(self):
        history = {"my_query": {"last_run_epoch": time.time() - 86400 * 2}}  # 2 days ago
        r = check_same_query_batch("my_query", history, cooldown_hours=24)
        self.assertTrue(r["passed"])

    def test_unknown_query_passes(self):
        r = check_same_query_batch("new_query", {})
        self.assertTrue(r["passed"])

    def test_hours_remaining_reported(self):
        history = {"q": {"last_run_epoch": time.time() - 3600}}  # 1h ago
        r = check_same_query_batch("q", history, cooldown_hours=24)
        self.assertFalse(r["passed"])
        self.assertIn("hours_remaining", r)


# ---------------------------------------------------------------------------
# TestCheckSameSource
# ---------------------------------------------------------------------------

class TestCheckSameSource(unittest.TestCase):
    def test_no_existing_passes(self):
        r = check_same_source("TOPIC", "bridge", {})
        self.assertTrue(r["passed"])

    def test_same_source_warns(self):
        index = {"TOPIC": [Path("vault/INGESTION_QUEUE/bridge_syntheses/TOPIC-abc.md")]}
        r = check_same_source("TOPIC", "bridge", index)
        self.assertFalse(r["passed"])
        self.assertEqual(r["category"], "WARNING")

    def test_different_source_passes(self):
        index = {"TOPIC": [Path("vault/GITHUB/TOPIC-abc.md")]}
        r = check_same_source("TOPIC", "bridge", index)
        self.assertTrue(r["passed"])

    def test_case_insensitive_source_match(self):
        index = {"TOPIC": [Path("vault/INGESTION_QUEUE/bridge_syntheses/TOPIC-abc.md")]}
        r = check_same_source("TOPIC", "BRIDGE", index)
        # lowercase comparison, so "bridge" in path
        self.assertFalse(r["passed"])


# ---------------------------------------------------------------------------
# TestCheckSameTitle
# ---------------------------------------------------------------------------

class TestCheckSameTitle(unittest.TestCase):
    def test_no_title_passes(self):
        r = check_same_title(None, {})
        self.assertTrue(r["passed"])

    def test_empty_title_passes(self):
        r = check_same_title("", {})
        self.assertTrue(r["passed"])

    def test_matching_title_blocks(self):
        index = {"MY-TOPIC": [Path("a.md"), Path("b.md")]}
        r = check_same_title("my topic", index)
        self.assertFalse(r["passed"])
        self.assertEqual(r["category"], "BLOCK")

    def test_no_match_passes(self):
        index = {"OTHER-TOPIC": [Path("a.md")]}
        r = check_same_title("My New Topic", index)
        self.assertTrue(r["passed"])

    def test_title_normalised_before_check(self):
        index = {"AVELLANEDA-STOIKOV": [Path("a.md"), Path("b.md")]}
        r = check_same_title("avellaneda stoikov", index)
        self.assertFalse(r["passed"])


# ---------------------------------------------------------------------------
# TestCheckSameUrl
# ---------------------------------------------------------------------------

class TestCheckSameUrl(unittest.TestCase):
    def test_no_url_passes(self):
        r = check_same_url(None, set())
        self.assertTrue(r["passed"])

    def test_empty_url_passes(self):
        r = check_same_url("", set())
        self.assertTrue(r["passed"])

    def test_matching_url_blocks(self):
        url_set = {"https://example.com/paper"}
        r = check_same_url("https://example.com/paper", url_set)
        self.assertFalse(r["passed"])
        self.assertEqual(r["category"], "BLOCK")

    def test_different_url_passes(self):
        url_set = {"https://example.com/other"}
        r = check_same_url("https://example.com/new", url_set)
        self.assertTrue(r["passed"])

    def test_trailing_slash_ignored(self):
        url_set = {"https://example.com/paper/"}
        r = check_same_url("https://example.com/paper", url_set)
        self.assertFalse(r["passed"])

    def test_empty_url_set_passes(self):
        r = check_same_url("https://example.com", set())
        self.assertTrue(r["passed"])


# ---------------------------------------------------------------------------
# TestCheckSameRepresentative
# ---------------------------------------------------------------------------

class TestCheckSameRepresentative(unittest.TestCase):
    def test_not_in_registry_passes(self):
        r = check_same_representative("NEW-TOPIC", set())
        self.assertTrue(r["passed"])

    def test_in_registry_blocks(self):
        registry = {"MY-TOPIC", "OTHER-TOPIC"}
        r = check_same_representative("MY-TOPIC", registry)
        self.assertFalse(r["passed"])
        self.assertEqual(r["category"], "BLOCK")

    def test_empty_registry_passes(self):
        r = check_same_representative("ANY-KEY", set())
        self.assertTrue(r["passed"])

    def test_case_sensitive(self):
        registry = {"MY-TOPIC"}
        r = check_same_representative("my-topic", registry)
        # Not in registry — passes (registry uses uppercase keys)
        self.assertTrue(r["passed"])


# ---------------------------------------------------------------------------
# TestDecideGate
# ---------------------------------------------------------------------------

class TestDecideGate(unittest.TestCase):
    def _pass(self, name):
        return {"passed": True, "check": name}

    def _fail(self, name, cat):
        return {"passed": False, "check": name, "category": cat}

    def test_all_pass_is_allow(self):
        checks = [self._pass(f"check{i}") for i in range(8)]
        self.assertEqual(decide_gate(checks), "ALLOW")

    def test_block_check_fails_is_block(self):
        checks = [self._pass("a"), self._fail("dup", "BLOCK"), self._pass("b")]
        self.assertEqual(decide_gate(checks), "BLOCK")

    def test_cooldown_check_fails_is_cooldown(self):
        checks = [self._pass("a"), self._fail("cd", "COOLDOWN"), self._pass("b")]
        self.assertEqual(decide_gate(checks), "COOLDOWN")

    def test_warning_only_is_warning(self):
        checks = [self._pass("a"), self._fail("src", "WARNING"), self._pass("b")]
        self.assertEqual(decide_gate(checks), "WARNING")

    def test_block_overrides_warning(self):
        checks = [self._fail("w", "WARNING"), self._fail("b", "BLOCK")]
        self.assertEqual(decide_gate(checks), "BLOCK")

    def test_block_overrides_cooldown(self):
        checks = [self._fail("cd", "COOLDOWN"), self._fail("b", "BLOCK")]
        self.assertEqual(decide_gate(checks), "BLOCK")

    def test_cooldown_overrides_warning(self):
        checks = [self._fail("w", "WARNING"), self._fail("cd", "COOLDOWN")]
        self.assertEqual(decide_gate(checks), "COOLDOWN")

    def test_empty_checks_is_allow(self):
        self.assertEqual(decide_gate([]), "ALLOW")


# ---------------------------------------------------------------------------
# TestCheckGate (integration)
# ---------------------------------------------------------------------------

class TestCheckGate(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._vault = Path(self._tmp.name) / "vault"
        self._gate_dir = Path(self._tmp.name) / "gate"

    def tearDown(self):
        self._tmp.cleanup()

    def _add_note(self, subfolder: str, stem: str, content: str = "# note") -> None:
        folder = self._vault / subfolder
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{stem}.md").write_text(content, encoding="utf-8")

    def test_new_cluster_key_allows(self):
        result = check_gate(
            "BRAND-NEW-TOPIC",
            "bridge",
            vault_dir=self._vault,
            gate_state_dir=self._gate_dir,
        )
        self.assertEqual(result["decision"], "ALLOW")

    def test_existing_cluster_key_warns_on_first_duplicate(self):
        self._add_note("INGESTION_QUEUE/bridge_syntheses", "MY-TOPIC-abcdef12")
        result = check_gate(
            "MY-TOPIC",
            "bridge",
            vault_dir=self._vault,
            gate_state_dir=self._gate_dir,
        )
        self.assertIn(result["decision"], ("WARNING", "BLOCK"))

    def test_two_existing_blocks(self):
        self._add_note("INGESTION_QUEUE/bridge_syntheses", "MY-TOPIC-aaaaaaaa")
        self._add_note("INGESTION_QUEUE/bridge_syntheses", "MY-TOPIC-bbbbbbbb")
        result = check_gate(
            "MY-TOPIC",
            "bridge",
            vault_dir=self._vault,
            gate_state_dir=self._gate_dir,
        )
        self.assertEqual(result["decision"], "BLOCK")

    def test_decision_has_required_fields(self):
        result = check_gate(
            "TOPIC",
            "bridge",
            vault_dir=self._vault,
            gate_state_dir=self._gate_dir,
        )
        for field in ("decision", "cluster_key", "source_type", "reason",
                      "failed_checks", "passed_checks", "recommended_action", "safety"):
            with self.subTest(field=field):
                self.assertIn(field, result)

    def test_safety_block_clean(self):
        result = check_gate("X", "bridge", vault_dir=self._vault, gate_state_dir=self._gate_dir)
        self.assertFalse(result["safety"]["runtime_modified"])
        self.assertFalse(result["safety"]["vault_mutated"])

    def test_cluster_key_normalised(self):
        result = check_gate(
            "my-topic-abcdef12",
            "bridge",
            vault_dir=self._vault,
            gate_state_dir=self._gate_dir,
        )
        self.assertEqual(result["cluster_key"], "MY-TOPIC")

    def test_allow_has_no_failed_checks(self):
        result = check_gate(
            "COMPLETELY-NEW",
            "bridge",
            vault_dir=self._vault,
            gate_state_dir=self._gate_dir,
        )
        self.assertEqual(result["decision"], "ALLOW")
        self.assertEqual(result["failed_checks"], [])

    def test_repeated_frontier_blocks(self):
        for i in range(REPEATED_FRONTIER_THRESHOLD):
            self._add_note(
                "INGESTION_QUEUE/bridge_syntheses",
                f"FRONTIER-TOPIC-{chr(97+i)*8}",
            )
        result = check_gate(
            "FRONTIER-TOPIC",
            "bridge",
            vault_dir=self._vault,
            gate_state_dir=self._gate_dir,
        )
        self.assertEqual(result["decision"], "BLOCK")
        self.assertIn("repeated_frontier", result["failed_checks"])


# ---------------------------------------------------------------------------
# TestRecordGateDecision
# ---------------------------------------------------------------------------

class TestRecordGateDecision(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._gate_dir = Path(self._tmp.name) / "gate"

    def tearDown(self):
        self._tmp.cleanup()

    def _make_result(self, decision: str) -> dict:
        return {
            "decision": decision,
            "cluster_key": "TEST-KEY",
            "source_type": "bridge",
            "reason": f"Test {decision}",
            "failed_checks": ["duplicate_cluster_key"],
            "existing_note_count": 3,
        }

    def test_block_writes_to_log(self):
        record_gate_decision(self._make_result("BLOCK"), self._gate_dir)
        data = json.loads((self._gate_dir / "blocked_ingestions.json").read_text())
        self.assertEqual(data["total_entries"], 1)
        self.assertEqual(data["blocked"][0]["decision"], "BLOCK")

    def test_allow_does_not_write(self):
        record_gate_decision(self._make_result("ALLOW"), self._gate_dir)
        self.assertFalse((self._gate_dir / "blocked_ingestions.json").exists())

    def test_warning_does_not_write(self):
        record_gate_decision(self._make_result("WARNING"), self._gate_dir)
        self.assertFalse((self._gate_dir / "blocked_ingestions.json").exists())

    def test_block_sets_cooldown(self):
        record_gate_decision(self._make_result("BLOCK"), self._gate_dir)
        cooldown = json.loads((self._gate_dir / "cooldown_state.json").read_text())
        self.assertIn("TEST-KEY", cooldown)
        self.assertGreater(float(cooldown["TEST-KEY"]["until_epoch"]), time.time())

    def test_cooldown_writes_to_log_without_cooldown_state(self):
        record_gate_decision(
            self._make_result("COOLDOWN"), self._gate_dir, apply_cooldown=False
        )
        data = json.loads((self._gate_dir / "blocked_ingestions.json").read_text())
        self.assertEqual(data["total_entries"], 1)

    def test_multiple_blocks_accumulate(self):
        for i in range(3):
            result = {
                "decision": "BLOCK",
                "cluster_key": f"KEY-{i}",
                "source_type": "bridge",
                "reason": "duplicate",
                "failed_checks": ["duplicate_cluster_key"],
                "existing_note_count": 2,
            }
            record_gate_decision(result, self._gate_dir)
        data = json.loads((self._gate_dir / "blocked_ingestions.json").read_text())
        self.assertEqual(data["total_entries"], 3)


# ---------------------------------------------------------------------------
# TestBuildGateStatus
# ---------------------------------------------------------------------------

class TestBuildGateStatus(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._vault = Path(self._tmp.name) / "vault"
        self._gate_dir = Path(self._tmp.name) / "gate"

    def tearDown(self):
        self._tmp.cleanup()

    def _add_notes(self, subfolder: str, stems: list[str]) -> None:
        folder = self._vault / subfolder
        folder.mkdir(parents=True, exist_ok=True)
        for stem in stems:
            (folder / f"{stem}.md").write_text("", encoding="utf-8")

    def test_returns_dict(self):
        result = build_gate_status(self._vault, self._gate_dir)
        self.assertIsInstance(result, dict)

    def test_writes_gate_status_json(self):
        build_gate_status(self._vault, self._gate_dir)
        self.assertTrue((self._gate_dir / "ingestion_gate_status.json").exists())

    def test_writes_cooldown_state_json(self):
        build_gate_status(self._vault, self._gate_dir)
        self.assertTrue((self._gate_dir / "cooldown_state.json").exists())

    def test_writes_dedup_report_json(self):
        build_gate_status(self._vault, self._gate_dir)
        self.assertTrue((self._gate_dir / "dedup_gate_report.json").exists())

    def test_writes_blocked_ingestions_json_if_missing(self):
        build_gate_status(self._vault, self._gate_dir)
        self.assertTrue((self._gate_dir / "blocked_ingestions.json").exists())

    def test_empty_vault_normal_health(self):
        result = build_gate_status(self._vault, self._gate_dir)
        self.assertEqual(result["gate_health"], "NORMAL")

    def test_blocked_clusters_counted(self):
        self._add_notes(
            "INGESTION_QUEUE/bridge_syntheses",
            ["FOO-aaaaaaaa", "FOO-bbbbbbbb"],  # 2 notes → 1 blocked cluster
        )
        result = build_gate_status(self._vault, self._gate_dir)
        self.assertEqual(result["blocked_cluster_count"], 1)

    def test_warning_clusters_counted(self):
        self._add_notes(
            "INGESTION_QUEUE/bridge_syntheses",
            ["SINGLE-aaaaaaaa"],  # 1 note → 1 warning cluster
        )
        result = build_gate_status(self._vault, self._gate_dir)
        self.assertEqual(result["warning_cluster_count"], 1)

    def test_top_repeated_clusters_populated(self):
        self._add_notes(
            "INGESTION_QUEUE/bridge_syntheses",
            ["BIG-aaaaaaaa", "BIG-bbbbbbbb", "BIG-cccccccc"],
        )
        result = build_gate_status(self._vault, self._gate_dir)
        top = result["top_repeated_clusters"]
        self.assertTrue(len(top) >= 1)
        self.assertEqual(top[0][0], "BIG")
        self.assertEqual(top[0][1], 3)

    def test_representative_registry_written(self):
        self._add_notes("INGESTION_QUEUE/bridge_syntheses", ["TOPIC-aaaaaaaa"])
        build_gate_status(self._vault, self._gate_dir)
        cooldown = json.loads((self._gate_dir / "cooldown_state.json").read_text())
        self.assertIn("_representative_registry", cooldown)
        self.assertIn("TOPIC", cooldown["_representative_registry"])

    def test_safety_block_clean(self):
        result = build_gate_status(self._vault, self._gate_dir)
        self.assertFalse(result["safety"]["runtime_modified"])
        self.assertFalse(result["safety"]["vault_mutated"])

    def test_high_health_on_many_blocked_clusters(self):
        for i in range(15):
            self._add_notes(
                "INGESTION_QUEUE/bridge_syntheses",
                [f"TOPIC{i}-aaaaaaaa", f"TOPIC{i}-bbbbbbbb"],
            )
        result = build_gate_status(self._vault, self._gate_dir)
        self.assertIn(result["gate_health"], ("HIGH", "CRITICAL"))


# ---------------------------------------------------------------------------
# TestReadOnlyChecks
# ---------------------------------------------------------------------------

class TestReadOnlyChecks(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._gate_dir = Path(self._tmp.name) / "gate"

    def tearDown(self):
        self._tmp.cleanup()

    def test_gate_status_check_not_run(self):
        result = gate_status_check(self._gate_dir)
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertEqual(result["gate_health"], "UNKNOWN")

    def test_gate_status_check_ready_after_build(self):
        vault = Path(self._tmp.name) / "vault"
        vault.mkdir()
        build_gate_status(vault, self._gate_dir)
        result = gate_status_check(self._gate_dir)
        self.assertEqual(result["status"], "READY")

    def test_blocked_ingestions_not_run(self):
        result = blocked_ingestions_check(self._gate_dir)
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertEqual(result["total_entries"], 0)

    def test_blocked_ingestions_ready_after_record(self):
        record_gate_decision(
            {
                "decision": "BLOCK",
                "cluster_key": "K",
                "source_type": "bridge",
                "reason": "dup",
                "failed_checks": [],
                "existing_note_count": 2,
            },
            self._gate_dir,
        )
        result = blocked_ingestions_check(self._gate_dir)
        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["total_entries"], 1)

    def test_cooldown_status_not_run(self):
        result = cooldown_status_check(self._gate_dir)
        self.assertEqual(result["status"], "NOT_RUN")

    def test_cooldown_status_shows_active(self):
        self._gate_dir.mkdir(parents=True, exist_ok=True)
        cooldown_data = {
            "MY-KEY": {
                "until_epoch": time.time() + 7200,
                "until_iso": "future",
                "set_at": "2026-05-24T10:00:00Z",
                "hours": 24,
                "reason": "test",
            }
        }
        (self._gate_dir / "cooldown_state.json").write_text(
            json.dumps(cooldown_data), encoding="utf-8"
        )
        result = cooldown_status_check(self._gate_dir)
        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["active_cooldown_count"], 1)

    def test_cooldown_status_expired_counted(self):
        self._gate_dir.mkdir(parents=True, exist_ok=True)
        cooldown_data = {
            "OLD-KEY": {
                "until_epoch": time.time() - 100,
                "until_iso": "past",
                "set_at": "2026-05-23T10:00:00Z",
                "hours": 24,
                "reason": "test",
            }
        }
        (self._gate_dir / "cooldown_state.json").write_text(
            json.dumps(cooldown_data), encoding="utf-8"
        )
        result = cooldown_status_check(self._gate_dir)
        self.assertEqual(result["active_cooldown_count"], 0)
        self.assertEqual(result["expired_cooldown_count"], 1)


if __name__ == "__main__":
    unittest.main()
