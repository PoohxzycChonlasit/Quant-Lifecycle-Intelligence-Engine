"""Tests for discovery_query_cooldown.py — Phase 60C."""
from __future__ import annotations

import json
import time
from pathlib import Path

import pytest

from discovery_query_cooldown import (
    BLOCKED_THRESHOLD,
    COOLDOWN_HOURS_BLOCKED,
    COOLDOWN_HOURS_COOLDOWN,
    COOLDOWN_THRESHOLD,
    WARNING_THRESHOLD,
    blocked_frontiers_check,
    build_cooldown_status,
    check_batch_cooldown,
    check_discovery_query,
    check_frontier_cooldown,
    check_query_cooldown,
    check_representative_cooldown,
    check_source_cooldown,
    compute_dimension_state,
    cooldown_actions_check,
    cooldown_frontiers_check,
    decide_cooldown_state,
    extract_frontier_key,
    frontier_saturation_check,
    record_discovery_submission,
)


# ─── TestExtractFrontierKey ───────────────────────────────────────────────────

class TestExtractFrontierKey:
    def test_empty_returns_empty(self):
        assert extract_frontier_key("") == ""

    def test_none_like_empty(self):
        assert extract_frontier_key("") == ""

    def test_spaces_become_hyphens(self):
        assert extract_frontier_key("btc momentum signal") == "BTC-MOMENTUM-SIGNAL"

    def test_underscores_become_hyphens(self):
        assert extract_frontier_key("btc_momentum_signal") == "BTC-MOMENTUM-SIGNAL"

    def test_lowercase_uppercased(self):
        assert extract_frontier_key("eth price discovery") == "ETH-PRICE-DISCOVERY"

    def test_already_normalized_passthrough(self):
        assert extract_frontier_key("BTC-MOMENTUM") == "BTC-MOMENTUM"

    def test_hash_suffix_stripped(self):
        assert extract_frontier_key("BTC-MOMENTUM-a1b2c3d4") == "BTC-MOMENTUM"

    def test_long_hash_suffix_stripped(self):
        assert extract_frontier_key("ETH-PRICE-1234567890abcdef") == "ETH-PRICE"

    def test_special_chars_stripped(self):
        assert extract_frontier_key("btc: momentum!") == "BTC-MOMENTUM"

    def test_leading_trailing_hyphens_stripped(self):
        result = extract_frontier_key("-btc-momentum-")
        assert not result.startswith("-")
        assert not result.endswith("-")

    def test_mixed_separators(self):
        assert extract_frontier_key("btc_momentum signal") == "BTC-MOMENTUM-SIGNAL"

    def test_numbers_preserved(self):
        assert extract_frontier_key("eth2026") == "ETH2026"


# ─── TestComputeDimensionState ────────────────────────────────────────────────

class TestComputeDimensionState:
    def test_zero_is_open(self):
        assert compute_dimension_state(0) == "OPEN"

    def test_negative_is_open(self):
        assert compute_dimension_state(-1) == "OPEN"

    def test_one_is_warning(self):
        assert compute_dimension_state(WARNING_THRESHOLD) == "WARNING"

    def test_two_is_cooldown(self):
        assert compute_dimension_state(COOLDOWN_THRESHOLD) == "COOLDOWN"

    def test_three_is_blocked(self):
        assert compute_dimension_state(BLOCKED_THRESHOLD) == "BLOCKED"

    def test_five_is_blocked(self):
        assert compute_dimension_state(5) == "BLOCKED"

    def test_ten_is_blocked(self):
        assert compute_dimension_state(10) == "BLOCKED"

    def test_threshold_constants_sane(self):
        assert WARNING_THRESHOLD < COOLDOWN_THRESHOLD < BLOCKED_THRESHOLD


# ─── TestCheckFrontierCooldown ────────────────────────────────────────────────

class TestCheckFrontierCooldown:
    def test_empty_key_passes(self):
        result = check_frontier_cooldown("", {})
        assert result["passed"] is True
        assert result["category"] == "OPEN"

    def test_missing_key_passes(self):
        registry = {"frontiers": {}}
        result = check_frontier_cooldown("BTC-MOMENTUM", registry)
        assert result["passed"] is True
        assert result["category"] == "OPEN"

    def test_open_state_passes(self):
        registry = {"frontiers": {"BTC-MOMENTUM": {"state": "OPEN", "total_submissions": 0}}}
        result = check_frontier_cooldown("BTC-MOMENTUM", registry)
        assert result["passed"] is True

    def test_warning_state_fails_with_warning_category(self):
        registry = {"frontiers": {"BTC-MOMENTUM": {"state": "WARNING", "total_submissions": 1}}}
        result = check_frontier_cooldown("BTC-MOMENTUM", registry)
        assert result["passed"] is False
        assert result["category"] == "WARNING"
        assert result["count"] == 1

    def test_cooldown_state_fails_with_cooldown_category(self):
        future_epoch = int(time.time()) + 86400
        registry = {"frontiers": {"BTC-MOMENTUM": {
            "state": "COOLDOWN", "total_submissions": 2,
            "cooldown_until_epoch": future_epoch,
            "cooldown_until_iso": "2026-05-25T10:00:00",
        }}}
        result = check_frontier_cooldown("BTC-MOMENTUM", registry)
        assert result["passed"] is False
        assert result["category"] == "COOLDOWN"

    def test_blocked_state_fails_with_blocked_category(self):
        future_epoch = int(time.time()) + 172800
        registry = {"frontiers": {"BTC-MOMENTUM": {
            "state": "BLOCKED", "total_submissions": 5,
            "cooldown_until_epoch": future_epoch,
            "cooldown_until_iso": "2026-05-26T10:00:00",
        }}}
        result = check_frontier_cooldown("BTC-MOMENTUM", registry)
        assert result["passed"] is False
        assert result["category"] == "BLOCKED"

    def test_expired_cooldown_passes(self):
        past_epoch = int(time.time()) - 1000
        registry = {"frontiers": {"BTC-MOMENTUM": {
            "state": "COOLDOWN", "total_submissions": 2,
            "cooldown_until_epoch": past_epoch,
        }}}
        result = check_frontier_cooldown("BTC-MOMENTUM", registry)
        assert result["passed"] is True
        assert result["category"] == "OPEN"
        assert "expired" in result["reason"]

    def test_check_name_is_frontier_cooldown(self):
        registry = {"frontiers": {}}
        result = check_frontier_cooldown("BTC-MOMENTUM", registry)
        assert result["check"] == "frontier_cooldown"


# ─── TestCheckQueryCooldown ───────────────────────────────────────────────────

class TestCheckQueryCooldown:
    def test_missing_passes(self):
        result = check_query_cooldown("BTC-MOMENTUM", {"queries": {}})
        assert result["passed"] is True

    def test_warning_state_fails(self):
        registry = {"queries": {"BTC-MOMENTUM": {"state": "WARNING", "total_submissions": 1}}}
        result = check_query_cooldown("BTC-MOMENTUM", registry)
        assert result["passed"] is False
        assert result["category"] == "WARNING"

    def test_check_name_is_query_cooldown(self):
        result = check_query_cooldown("BTC-MOMENTUM", {"queries": {}})
        assert result["check"] == "query_cooldown"

    def test_empty_key_passes(self):
        result = check_query_cooldown("", {})
        assert result["passed"] is True


# ─── TestCheckSourceCooldown ──────────────────────────────────────────────────

class TestCheckSourceCooldown:
    def test_missing_passes(self):
        result = check_source_cooldown("bridge:BTC-MOMENTUM", {"sources": {}})
        assert result["passed"] is True

    def test_blocked_fails(self):
        future = int(time.time()) + 86400
        registry = {"sources": {"bridge:BTC-MOMENTUM": {
            "state": "BLOCKED", "total_submissions": 3,
            "cooldown_until_epoch": future,
        }}}
        result = check_source_cooldown("bridge:BTC-MOMENTUM", registry)
        assert result["passed"] is False
        assert result["category"] == "BLOCKED"

    def test_check_name_is_source_cooldown(self):
        result = check_source_cooldown("", {})
        assert result["check"] == "source_cooldown"


# ─── TestCheckBatchCooldown ───────────────────────────────────────────────────

class TestCheckBatchCooldown:
    def test_missing_passes(self):
        result = check_batch_cooldown("BATCH-20260524", {"batches": {}})
        assert result["passed"] is True

    def test_cooldown_fails(self):
        future = int(time.time()) + 3600
        registry = {"batches": {"BATCH-20260524": {
            "state": "COOLDOWN", "total_submissions": 2,
            "cooldown_until_epoch": future,
        }}}
        result = check_batch_cooldown("BATCH-20260524", registry)
        assert result["passed"] is False
        assert result["category"] == "COOLDOWN"

    def test_check_name_is_batch_cooldown(self):
        result = check_batch_cooldown("", {})
        assert result["check"] == "batch_cooldown"


# ─── TestCheckRepresentativeCooldown ─────────────────────────────────────────

class TestCheckRepresentativeCooldown:
    def test_missing_passes(self):
        result = check_representative_cooldown("BTC-MOMENTUM", {"representatives": {}})
        assert result["passed"] is True

    def test_blocked_fails(self):
        future = int(time.time()) + 86400
        registry = {"representatives": {"BTC-MOMENTUM": {
            "state": "BLOCKED", "total_submissions": 4,
            "cooldown_until_epoch": future,
        }}}
        result = check_representative_cooldown("BTC-MOMENTUM", registry)
        assert result["passed"] is False
        assert result["category"] == "BLOCKED"

    def test_check_name_is_representative_cooldown(self):
        result = check_representative_cooldown("", {})
        assert result["check"] == "representative_cooldown"


# ─── TestDecideCooldownState ──────────────────────────────────────────────────

class TestDecideCooldownState:
    def test_all_open_returns_open(self):
        checks = [
            {"passed": True, "category": "OPEN"},
            {"passed": True, "category": "OPEN"},
        ]
        assert decide_cooldown_state(checks) == "OPEN"

    def test_empty_list_returns_open(self):
        assert decide_cooldown_state([]) == "OPEN"

    def test_one_warning_returns_warning(self):
        checks = [
            {"passed": True, "category": "OPEN"},
            {"passed": False, "category": "WARNING"},
        ]
        assert decide_cooldown_state(checks) == "WARNING"

    def test_one_cooldown_returns_cooldown(self):
        checks = [
            {"passed": False, "category": "COOLDOWN"},
            {"passed": True, "category": "OPEN"},
        ]
        assert decide_cooldown_state(checks) == "COOLDOWN"

    def test_one_blocked_returns_blocked(self):
        checks = [{"passed": False, "category": "BLOCKED"}]
        assert decide_cooldown_state(checks) == "BLOCKED"

    def test_blocked_beats_cooldown(self):
        checks = [
            {"passed": False, "category": "COOLDOWN"},
            {"passed": False, "category": "BLOCKED"},
        ]
        assert decide_cooldown_state(checks) == "BLOCKED"

    def test_cooldown_beats_warning(self):
        checks = [
            {"passed": False, "category": "WARNING"},
            {"passed": False, "category": "COOLDOWN"},
        ]
        assert decide_cooldown_state(checks) == "COOLDOWN"

    def test_blocked_beats_warning(self):
        checks = [
            {"passed": False, "category": "WARNING"},
            {"passed": False, "category": "BLOCKED"},
        ]
        assert decide_cooldown_state(checks) == "BLOCKED"


# ─── TestCheckDiscoveryQuery ──────────────────────────────────────────────────

class TestCheckDiscoveryQuery:
    def test_empty_registry_returns_open(self, tmp_path):
        result = check_discovery_query("BTC-MOMENTUM", registry_dir=tmp_path)
        assert result["decision"] == "OPEN"

    def test_vault_mutated_always_false(self, tmp_path):
        result = check_discovery_query("BTC-MOMENTUM", registry_dir=tmp_path)
        assert result["vault_mutated"] is False

    def test_frontier_key_normalized(self, tmp_path):
        result = check_discovery_query("btc momentum signal", registry_dir=tmp_path)
        assert result["frontier_key"] == "BTC-MOMENTUM-SIGNAL"

    def test_query_key_normalized(self, tmp_path):
        result = check_discovery_query(
            "BTC-MOMENTUM", query="btc price action", registry_dir=tmp_path
        )
        assert result["query_key"] == "BTC-PRICE-ACTION"

    def test_source_key_composed(self, tmp_path):
        result = check_discovery_query(
            "BTC-MOMENTUM", source_type="bridge", registry_dir=tmp_path
        )
        assert result["source_key"] == "bridge:BTC-MOMENTUM"

    def test_blocked_frontier_returns_blocked(self, tmp_path):
        registry = {
            "frontiers": {
                "BTC-MOMENTUM": {
                    "state": "BLOCKED",
                    "total_submissions": 5,
                    "cooldown_until_epoch": int(time.time()) + 86400,
                    "cooldown_until_iso": "2026-05-26T00:00:00",
                }
            },
            "queries": {}, "sources": {}, "batches": {}, "representatives": {},
        }
        (tmp_path / "query_cooldown_registry.json").write_text(
            json.dumps(registry), encoding="utf-8"
        )
        result = check_discovery_query("BTC-MOMENTUM", registry_dir=tmp_path)
        assert result["decision"] == "BLOCKED"

    def test_warning_frontier_returns_warning(self, tmp_path):
        registry = {
            "frontiers": {
                "BTC-MOMENTUM": {"state": "WARNING", "total_submissions": 1}
            },
            "queries": {}, "sources": {}, "batches": {}, "representatives": {},
        }
        (tmp_path / "query_cooldown_registry.json").write_text(
            json.dumps(registry), encoding="utf-8"
        )
        result = check_discovery_query("BTC-MOMENTUM", registry_dir=tmp_path)
        assert result["decision"] == "WARNING"

    def test_failed_checks_populated(self, tmp_path):
        registry = {
            "frontiers": {
                "BTC-MOMENTUM": {"state": "WARNING", "total_submissions": 1}
            },
            "queries": {}, "sources": {}, "batches": {}, "representatives": {},
        }
        (tmp_path / "query_cooldown_registry.json").write_text(
            json.dumps(registry), encoding="utf-8"
        )
        result = check_discovery_query("BTC-MOMENTUM", registry_dir=tmp_path)
        assert len(result["failed_checks"]) >= 1
        assert not result["failed_checks"][0]["passed"]

    def test_recommended_action_open(self, tmp_path):
        result = check_discovery_query("NEW-TOPIC", registry_dir=tmp_path)
        assert "Proceed" in result["recommended_action"]

    def test_recommended_action_blocked(self, tmp_path):
        registry = {
            "frontiers": {
                "BTC-MOMENTUM": {
                    "state": "BLOCKED", "total_submissions": 3,
                    "cooldown_until_epoch": int(time.time()) + 86400,
                }
            },
            "queries": {}, "sources": {}, "batches": {}, "representatives": {},
        }
        (tmp_path / "query_cooldown_registry.json").write_text(
            json.dumps(registry), encoding="utf-8"
        )
        result = check_discovery_query("BTC-MOMENTUM", registry_dir=tmp_path)
        assert "Do not submit" in result["recommended_action"]

    def test_no_side_effects(self, tmp_path):
        """check_discovery_query must not write any files."""
        before = list(tmp_path.iterdir())
        check_discovery_query("BTC-MOMENTUM", registry_dir=tmp_path)
        after = list(tmp_path.iterdir())
        assert before == after

    def test_empty_frontier_key_open(self, tmp_path):
        result = check_discovery_query("", registry_dir=tmp_path)
        assert result["decision"] == "OPEN"


# ─── TestRecordDiscoverySubmission ────────────────────────────────────────────

class TestRecordDiscoverySubmission:
    def _make_result(self, fk="BTC-MOMENTUM", qk="BTC-PRICE-ACTION",
                     sk="bridge:BTC-MOMENTUM", bk="", rk=""):
        return {
            "frontier_key": fk,
            "query_key": qk,
            "source_key": sk,
            "batch_key": bk,
            "representative_key": rk,
        }

    def test_apply_false_writes_nothing(self, tmp_path):
        result = self._make_result()
        record_discovery_submission(result, registry_dir=tmp_path, apply_escalation=False)
        assert not (tmp_path / "query_cooldown_registry.json").exists()

    def test_first_submission_creates_registry(self, tmp_path):
        result = self._make_result()
        record_discovery_submission(result, registry_dir=tmp_path)
        assert (tmp_path / "query_cooldown_registry.json").exists()

    def test_first_submission_frontier_is_warning(self, tmp_path):
        result = self._make_result()
        record_discovery_submission(result, registry_dir=tmp_path)
        reg = json.loads((tmp_path / "query_cooldown_registry.json").read_text())
        assert reg["frontiers"]["BTC-MOMENTUM"]["state"] == "WARNING"
        assert reg["frontiers"]["BTC-MOMENTUM"]["total_submissions"] == 1

    def test_second_submission_frontier_is_cooldown(self, tmp_path):
        result = self._make_result()
        record_discovery_submission(result, registry_dir=tmp_path)
        record_discovery_submission(result, registry_dir=tmp_path)
        reg = json.loads((tmp_path / "query_cooldown_registry.json").read_text())
        assert reg["frontiers"]["BTC-MOMENTUM"]["state"] == "COOLDOWN"
        assert reg["frontiers"]["BTC-MOMENTUM"]["total_submissions"] == 2

    def test_third_submission_frontier_is_blocked(self, tmp_path):
        result = self._make_result()
        for _ in range(3):
            record_discovery_submission(result, registry_dir=tmp_path)
        reg = json.loads((tmp_path / "query_cooldown_registry.json").read_text())
        assert reg["frontiers"]["BTC-MOMENTUM"]["state"] == "BLOCKED"
        assert reg["frontiers"]["BTC-MOMENTUM"]["total_submissions"] == 3

    def test_cooldown_timer_set_on_cooldown_state(self, tmp_path):
        result = self._make_result()
        for _ in range(2):
            record_discovery_submission(result, registry_dir=tmp_path)
        reg = json.loads((tmp_path / "query_cooldown_registry.json").read_text())
        entry = reg["frontiers"]["BTC-MOMENTUM"]
        assert "cooldown_until_epoch" in entry
        assert entry["cooldown_until_epoch"] > int(time.time())
        assert entry["cooldown_hours"] == COOLDOWN_HOURS_COOLDOWN

    def test_cooldown_timer_set_on_blocked_state(self, tmp_path):
        result = self._make_result()
        for _ in range(3):
            record_discovery_submission(result, registry_dir=tmp_path)
        reg = json.loads((tmp_path / "query_cooldown_registry.json").read_text())
        entry = reg["frontiers"]["BTC-MOMENTUM"]
        assert entry["cooldown_hours"] == COOLDOWN_HOURS_BLOCKED

    def test_all_dimensions_updated(self, tmp_path):
        result = self._make_result(
            fk="BTC-MOMENTUM", qk="BTC-PRICE-ACTION",
            sk="bridge:BTC-MOMENTUM", rk="BTC-REPRESENTATIVE"
        )
        record_discovery_submission(result, registry_dir=tmp_path)
        reg = json.loads((tmp_path / "query_cooldown_registry.json").read_text())
        assert "BTC-MOMENTUM" in reg["frontiers"]
        assert "BTC-PRICE-ACTION" in reg["queries"]
        assert "bridge:BTC-MOMENTUM" in reg["sources"]
        assert "BTC-REPRESENTATIVE" in reg["representatives"]

    def test_empty_keys_not_written(self, tmp_path):
        result = {"frontier_key": "", "query_key": "", "source_key": "",
                  "batch_key": "", "representative_key": ""}
        record_discovery_submission(result, registry_dir=tmp_path)
        reg = json.loads((tmp_path / "query_cooldown_registry.json").read_text())
        assert reg["frontiers"] == {}
        assert reg["queries"] == {}


# ─── TestBuildCooldownStatus ──────────────────────────────────────────────────

class TestBuildCooldownStatus:
    def test_empty_returns_normal_health(self, tmp_path):
        result = build_cooldown_status(gate_dir=tmp_path, registry_dir=tmp_path)
        assert result["gate_health"] == "NORMAL"
        assert result["total_frontiers"] == 0

    def test_vault_mutated_always_false(self, tmp_path):
        result = build_cooldown_status(gate_dir=tmp_path, registry_dir=tmp_path)
        assert result["vault_mutated"] is False

    def test_writes_registry_json(self, tmp_path):
        build_cooldown_status(gate_dir=tmp_path, registry_dir=tmp_path)
        assert (tmp_path / "query_cooldown_registry.json").exists()

    def test_writes_frontier_saturation_json(self, tmp_path):
        build_cooldown_status(gate_dir=tmp_path, registry_dir=tmp_path)
        assert (tmp_path / "frontier_saturation.json").exists()

    def test_writes_blocked_frontiers_json(self, tmp_path):
        build_cooldown_status(gate_dir=tmp_path, registry_dir=tmp_path)
        assert (tmp_path / "blocked_frontiers.json").exists()

    def test_writes_cooldown_actions_json(self, tmp_path):
        build_cooldown_status(gate_dir=tmp_path, registry_dir=tmp_path)
        assert (tmp_path / "cooldown_actions.json").exists()

    def test_bootstraps_from_gate_dedup_report(self, tmp_path):
        gate_dir = tmp_path / "gate"
        gate_dir.mkdir()
        registry_dir = tmp_path / "cooldown"
        registry_dir.mkdir()
        # Simulate dedup report with 3 notes for BTC-MOMENTUM
        report = {
            "cluster_key_index": {
                "BTC-MOMENTUM": ["/vault/note1.md", "/vault/note2.md", "/vault/note3.md"]
            }
        }
        (gate_dir / "dedup_gate_report.json").write_text(json.dumps(report), encoding="utf-8")
        result = build_cooldown_status(gate_dir=gate_dir, registry_dir=registry_dir)
        assert result["total_frontiers"] >= 1
        # BTC-MOMENTUM has 3 notes → BLOCKED
        reg = json.loads((registry_dir / "query_cooldown_registry.json").read_text())
        assert reg["frontiers"]["BTC-MOMENTUM"]["state"] == "BLOCKED"

    def test_bootstrap_skips_existing_keys(self, tmp_path):
        """Already-recorded frontiers are not overwritten by bootstrap."""
        gate_dir = tmp_path / "gate"
        gate_dir.mkdir()
        registry_dir = tmp_path / "cooldown"
        registry_dir.mkdir()
        # Pre-seed registry with WARNING for BTC-MOMENTUM
        pre_registry = {
            "frontiers": {
                "BTC-MOMENTUM": {"key": "BTC-MOMENTUM", "state": "WARNING", "total_submissions": 1}
            },
            "queries": {}, "sources": {}, "batches": {}, "representatives": {},
        }
        (registry_dir / "query_cooldown_registry.json").write_text(
            json.dumps(pre_registry), encoding="utf-8"
        )
        # Gate report has 5 notes for BTC-MOMENTUM
        report = {"cluster_key_index": {"BTC-MOMENTUM": ["a", "b", "c", "d", "e"]}}
        (gate_dir / "dedup_gate_report.json").write_text(json.dumps(report), encoding="utf-8")
        build_cooldown_status(gate_dir=gate_dir, registry_dir=registry_dir)
        reg = json.loads((registry_dir / "query_cooldown_registry.json").read_text())
        # State should remain WARNING (1 submission) not be overwritten to BLOCKED (5)
        assert reg["frontiers"]["BTC-MOMENTUM"]["state"] == "WARNING"
        assert reg["frontiers"]["BTC-MOMENTUM"]["total_submissions"] == 1

    def test_high_health_on_blocked_frontiers(self, tmp_path):
        gate_dir = tmp_path / "gate"
        gate_dir.mkdir()
        registry_dir = tmp_path / "cooldown"
        registry_dir.mkdir()
        report = {"cluster_key_index": {"TOPIC-A": ["a", "b", "c"]}}
        (gate_dir / "dedup_gate_report.json").write_text(json.dumps(report), encoding="utf-8")
        result = build_cooldown_status(gate_dir=gate_dir, registry_dir=registry_dir)
        assert result["gate_health"] == "HIGH"
        assert result["blocked_count"] >= 1

    def test_critical_health_on_five_plus_blocked(self, tmp_path):
        gate_dir = tmp_path / "gate"
        gate_dir.mkdir()
        registry_dir = tmp_path / "cooldown"
        registry_dir.mkdir()
        # 5 distinct blocked frontiers
        index = {f"TOPIC-{i}": ["a", "b", "c"] for i in range(5)}
        report = {"cluster_key_index": index}
        (gate_dir / "dedup_gate_report.json").write_text(json.dumps(report), encoding="utf-8")
        result = build_cooldown_status(gate_dir=gate_dir, registry_dir=registry_dir)
        assert result["gate_health"] == "CRITICAL"

    def test_warning_health_on_cooldown_only(self, tmp_path):
        gate_dir = tmp_path / "gate"
        gate_dir.mkdir()
        registry_dir = tmp_path / "cooldown"
        registry_dir.mkdir()
        # 2 notes → COOLDOWN
        report = {"cluster_key_index": {"TOPIC-A": ["a", "b"]}}
        (gate_dir / "dedup_gate_report.json").write_text(json.dumps(report), encoding="utf-8")
        result = build_cooldown_status(gate_dir=gate_dir, registry_dir=registry_dir)
        assert result["gate_health"] == "WARNING"


# ─── TestReadOnlyChecks ───────────────────────────────────────────────────────

class TestReadOnlyChecks:
    def test_cooldown_frontiers_not_run(self, tmp_path):
        result = cooldown_frontiers_check(registry_dir=tmp_path)
        assert result["status"] == "NOT_RUN"
        assert result["vault_mutated"] is False

    def test_frontier_saturation_not_run(self, tmp_path):
        result = frontier_saturation_check(registry_dir=tmp_path)
        assert result["status"] == "NOT_RUN"
        assert result["vault_mutated"] is False

    def test_blocked_frontiers_not_run(self, tmp_path):
        result = blocked_frontiers_check(registry_dir=tmp_path)
        assert result["status"] == "NOT_RUN"
        assert result["vault_mutated"] is False

    def test_cooldown_actions_not_run(self, tmp_path):
        result = cooldown_actions_check(registry_dir=tmp_path)
        assert result["status"] == "NOT_RUN"
        assert result["vault_mutated"] is False

    def test_cooldown_frontiers_ready_after_build(self, tmp_path):
        build_cooldown_status(gate_dir=tmp_path, registry_dir=tmp_path)
        result = cooldown_frontiers_check(registry_dir=tmp_path)
        assert result["status"] == "READY"
        assert "total_frontiers" in result

    def test_frontier_saturation_ready_after_build(self, tmp_path):
        build_cooldown_status(gate_dir=tmp_path, registry_dir=tmp_path)
        result = frontier_saturation_check(registry_dir=tmp_path)
        assert result["status"] == "READY"
        assert "saturated_count" in result
        assert result["vault_mutated"] is False

    def test_blocked_frontiers_ready_after_build(self, tmp_path):
        build_cooldown_status(gate_dir=tmp_path, registry_dir=tmp_path)
        result = blocked_frontiers_check(registry_dir=tmp_path)
        assert result["status"] == "READY"
        assert "total_blocked" in result
        assert result["vault_mutated"] is False

    def test_cooldown_actions_ready_after_build(self, tmp_path):
        build_cooldown_status(gate_dir=tmp_path, registry_dir=tmp_path)
        result = cooldown_actions_check(registry_dir=tmp_path)
        assert result["status"] == "READY"
        assert "total_actions" in result
        assert result["vault_mutated"] is False

    def test_blocked_frontiers_populated_correctly(self, tmp_path):
        gate_dir = tmp_path / "gate"
        gate_dir.mkdir()
        registry_dir = tmp_path / "cooldown"
        registry_dir.mkdir()
        report = {"cluster_key_index": {"BTC-MOMENTUM": ["a", "b", "c"]}}
        (gate_dir / "dedup_gate_report.json").write_text(json.dumps(report), encoding="utf-8")
        build_cooldown_status(gate_dir=gate_dir, registry_dir=registry_dir)
        result = blocked_frontiers_check(registry_dir=registry_dir)
        assert result["total_blocked"] == 1
        assert result["blocked"][0]["key"] == "BTC-MOMENTUM"

    def test_cooldown_actions_critical_for_blocked(self, tmp_path):
        gate_dir = tmp_path / "gate"
        gate_dir.mkdir()
        registry_dir = tmp_path / "cooldown"
        registry_dir.mkdir()
        report = {"cluster_key_index": {"BTC-MOMENTUM": ["a", "b", "c"]}}
        (gate_dir / "dedup_gate_report.json").write_text(json.dumps(report), encoding="utf-8")
        build_cooldown_status(gate_dir=gate_dir, registry_dir=registry_dir)
        result = cooldown_actions_check(registry_dir=registry_dir)
        assert result["critical_count"] == 1
        assert result["actions"][0]["priority"] == "CRITICAL"

    def test_frontier_saturation_counts_correct(self, tmp_path):
        gate_dir = tmp_path / "gate"
        gate_dir.mkdir()
        registry_dir = tmp_path / "cooldown"
        registry_dir.mkdir()
        # 1 BLOCKED (3 notes), 1 COOLDOWN (2 notes), 1 WARNING (1 note)
        report = {
            "cluster_key_index": {
                "TOPIC-BLOCKED": ["a", "b", "c"],
                "TOPIC-COOLDOWN": ["a", "b"],
                "TOPIC-WARNING": ["a"],
            }
        }
        (gate_dir / "dedup_gate_report.json").write_text(json.dumps(report), encoding="utf-8")
        build_cooldown_status(gate_dir=gate_dir, registry_dir=registry_dir)
        result = frontier_saturation_check(registry_dir=registry_dir)
        assert result["saturated_count"] == 1
        assert result["cooldown_count"] == 1
        assert result["warning_count"] == 1

    def test_read_only_checks_do_not_write(self, tmp_path):
        """Read-only functions must not create new files."""
        build_cooldown_status(gate_dir=tmp_path, registry_dir=tmp_path)
        before = set(f.name for f in tmp_path.iterdir())
        cooldown_frontiers_check(registry_dir=tmp_path)
        frontier_saturation_check(registry_dir=tmp_path)
        blocked_frontiers_check(registry_dir=tmp_path)
        cooldown_actions_check(registry_dir=tmp_path)
        after = set(f.name for f in tmp_path.iterdir())
        assert before == after
