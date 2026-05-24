"""Tests for Phase 61D: Manual Memory Review Planner."""
from __future__ import annotations

import json
import unittest
from pathlib import Path


# ---------------------------------------------------------------------------
# Helper — write a minimal JSON registry file
# ---------------------------------------------------------------------------

def _write_registry(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


# ---------------------------------------------------------------------------
# ClassifyReviewCandidate
# ---------------------------------------------------------------------------

class TestClassifyReviewCandidate(unittest.TestCase):
    def _call(self, stem, inbound):
        from manual_memory_review_planner import classify_review_candidate
        return classify_review_candidate(stem, inbound)

    def test_inbound_exactly_4_is_protected(self):
        cls, reason = self._call("SOME_NOTE", 4)
        self.assertEqual(cls, "PROTECTED")
        self.assertIn("4", reason)

    def test_inbound_above_threshold_is_protected(self):
        cls, _ = self._call("SOME_NOTE", 20)
        self.assertEqual(cls, "PROTECTED")

    def test_inbound_1_is_needs_operator(self):
        cls, reason = self._call("SOME_NOTE", 1)
        self.assertEqual(cls, "NEEDS_OPERATOR")
        self.assertIn("1", reason)

    def test_inbound_3_is_needs_operator(self):
        cls, _ = self._call("SOME_NOTE", 3)
        self.assertEqual(cls, "NEEDS_OPERATOR")

    def test_inbound_0_no_suffix_is_safe_review(self):
        cls, reason = self._call("REPLAY_RESULT_INDEX", 0)
        self.assertEqual(cls, "SAFE_REVIEW")
        self.assertIn("0 active inbound", reason)

    def test_governance_suffix_model_at_0_is_needs_operator(self):
        cls, reason = self._call("SESSION_END_REVIEW_MODEL", 0)
        self.assertEqual(cls, "NEEDS_OPERATOR")
        self.assertIn("governance", reason.lower())

    def test_governance_suffix_policy_at_0_is_needs_operator(self):
        cls, _ = self._call("REPLAY_INTELLIGENCE_POLICY", 0)
        self.assertEqual(cls, "NEEDS_OPERATOR")

    def test_governance_suffix_template_at_0_is_needs_operator(self):
        cls, _ = self._call("SESSION_GUIDANCE_TEMPLATE", 0)
        self.assertEqual(cls, "NEEDS_OPERATOR")

    def test_governance_suffix_routing_at_0_is_needs_operator(self):
        cls, _ = self._call("OPERATOR_ATTENTION_ROUTING", 0)
        self.assertEqual(cls, "NEEDS_OPERATOR")

    def test_governance_suffix_schema_at_0_is_needs_operator(self):
        cls, _ = self._call("DATA_SCHEMA", 0)
        self.assertEqual(cls, "NEEDS_OPERATOR")

    def test_governance_suffix_standard_at_0_is_needs_operator(self):
        cls, _ = self._call("REPLAY_STANDARD", 0)
        self.assertEqual(cls, "NEEDS_OPERATOR")

    def test_governance_suffix_requirements_at_0_is_needs_operator(self):
        cls, _ = self._call("WEAK_SIGNAL_REPLAY_REQUIREMENTS", 0)
        self.assertEqual(cls, "NEEDS_OPERATOR")

    def test_governance_suffix_guidance_at_0_is_needs_operator(self):
        cls, _ = self._call("SESSION_START_GUIDANCE", 0)
        # stem ends with _GUIDANCE → NEEDS_OPERATOR
        self.assertEqual(cls, "NEEDS_OPERATOR")

    def test_governance_suffix_guidance_end_is_needs_operator(self):
        cls, _ = self._call("SESSION_START_GUIDANCE_EXAMPLE", 0)
        # EXAMPLE is the suffix, not GUIDANCE — should be SAFE_REVIEW
        self.assertEqual(cls, "SAFE_REVIEW")

    def test_governance_suffix_case_insensitive(self):
        cls, _ = self._call("MY_note_model", 0)
        self.assertEqual(cls, "NEEDS_OPERATOR")

    def test_inbound_0_no_governance_safe_review_reason(self):
        _, reason = self._call("PLAIN_NOTE", 0)
        self.assertIn("governance", reason.lower())


# ---------------------------------------------------------------------------
# LoadIsolatedSourcePaths
# ---------------------------------------------------------------------------

class TestLoadIsolatedSourcePaths(unittest.TestCase):
    def _call(self, paths):
        from manual_memory_review_planner import load_isolated_source_paths
        return load_isolated_source_paths(registry_paths=tuple(paths))

    def test_empty_when_no_files(self, tmp_path=None):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            result = self._call([Path(d) / "nonexistent.json"])
        self.assertEqual(result, frozenset())

    def test_loads_source_path_values(self, tmp_path=None):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "reg.json"
            _write_registry(p, {
                "STEM-A": {"source_path": "50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses/STEM-A.md"},
                "STEM-B": {"source_path": "50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses/STEM-B.md"},
            })
            result = self._call([p])
        self.assertIn("50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses/STEM-A.md", result)
        self.assertIn("50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses/STEM-B.md", result)

    def test_loads_dict_keys(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "reg.json"
            _write_registry(p, {"STEM-KEY-1": {}, "STEM-KEY-2": {}})
            result = self._call([p])
        self.assertIn("STEM-KEY-1", result)
        self.assertIn("STEM-KEY-2", result)

    def test_malformed_json_ignored(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.json"
            p.write_text("{not valid json}", encoding="utf-8")
            result = self._call([p])
        self.assertEqual(result, frozenset())

    def test_non_dict_json_ignored(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "list.json"
            p.write_text('["a", "b"]', encoding="utf-8")
            result = self._call([p])
        self.assertEqual(result, frozenset())

    def test_multiple_registries_merged(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p1 = Path(d) / "reg1.json"
            p2 = Path(d) / "reg2.json"
            _write_registry(p1, {"STEM-X": {}})
            _write_registry(p2, {"STEM-Y": {}})
            result = self._call([p1, p2])
        self.assertIn("STEM-X", result)
        self.assertIn("STEM-Y", result)

    def test_backslash_normalized_to_forward(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "reg.json"
            _write_registry(p, {
                "STEM-A": {"source_path": r"04_REPLAY\STEM-A.md"},
            })
            result = self._call([p])
        self.assertIn("04_REPLAY/STEM-A.md", result)

    def test_returns_frozenset(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "reg.json"
            _write_registry(p, {"K": {}})
            result = self._call([p])
        self.assertIsInstance(result, frozenset)


# ---------------------------------------------------------------------------
# ScanInboundLinks
# ---------------------------------------------------------------------------

class TestScanInboundLinks(unittest.TestCase):
    def _call(self, vault, candidate_stems, isolated):
        from manual_memory_review_planner import scan_inbound_links
        return scan_inbound_links(vault, frozenset(candidate_stems), frozenset(isolated))

    def test_real_link_counted(self, tmp_path=None):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            # Linking note in 01_SIGNALS
            (vault / "01_SIGNALS").mkdir()
            (vault / "01_SIGNALS" / "linker.md").write_text(
                "See [[TARGET_NOTE]] for details.", encoding="utf-8"
            )
            # Candidate
            (vault / "10_REPORTS").mkdir()
            (vault / "10_REPORTS" / "TARGET_NOTE.md").write_text("", encoding="utf-8")

            result = self._call(vault, ["TARGET_NOTE"], [])
        self.assertIn("01_SIGNALS/linker.md", result["TARGET_NOTE"])

    def test_links_from_candidate_folder_skipped(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            (vault / "10_REPORTS").mkdir()
            # Self-linker inside CANDIDATE_FOLDERS
            (vault / "10_REPORTS" / "self_linker.md").write_text(
                "[[TARGET_NOTE]]", encoding="utf-8"
            )
            (vault / "10_REPORTS" / "TARGET_NOTE.md").write_text("", encoding="utf-8")

            result = self._call(vault, ["TARGET_NOTE"], [])
        self.assertEqual(result["TARGET_NOTE"], [])

    def test_links_from_isolated_rel_path_skipped(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            (vault / "01_SIGNALS").mkdir()
            (vault / "01_SIGNALS" / "isolated_linker.md").write_text(
                "[[TARGET_NOTE]]", encoding="utf-8"
            )
            (vault / "10_REPORTS").mkdir()
            (vault / "10_REPORTS" / "TARGET_NOTE.md").write_text("", encoding="utf-8")

            result = self._call(vault, ["TARGET_NOTE"], ["01_SIGNALS/isolated_linker.md"])
        self.assertEqual(result["TARGET_NOTE"], [])

    def test_links_from_isolated_stem_skipped(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            (vault / "01_SIGNALS").mkdir()
            (vault / "01_SIGNALS" / "isolated_linker.md").write_text(
                "[[TARGET_NOTE]]", encoding="utf-8"
            )
            (vault / "10_REPORTS").mkdir()
            (vault / "10_REPORTS" / "TARGET_NOTE.md").write_text("", encoding="utf-8")

            # Isolated by stem
            result = self._call(vault, ["TARGET_NOTE"], ["isolated_linker"])
        self.assertEqual(result["TARGET_NOTE"], [])

    def test_multiple_linkers_all_counted(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            (vault / "01_SIGNALS").mkdir()
            for i in range(3):
                (vault / "01_SIGNALS" / f"linker{i}.md").write_text(
                    "[[TARGET_NOTE]]", encoding="utf-8"
                )
            (vault / "10_REPORTS").mkdir()
            (vault / "10_REPORTS" / "TARGET_NOTE.md").write_text("", encoding="utf-8")

            result = self._call(vault, ["TARGET_NOTE"], [])
        self.assertEqual(len(result["TARGET_NOTE"]), 3)

    def test_link_with_alias_pipe_stripped(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            (vault / "01_SIGNALS").mkdir()
            # Wikilink with alias: [[TARGET_NOTE|display text]]
            (vault / "01_SIGNALS" / "linker.md").write_text(
                "[[TARGET_NOTE|display text]]", encoding="utf-8"
            )
            (vault / "10_REPORTS").mkdir()
            (vault / "10_REPORTS" / "TARGET_NOTE.md").write_text("", encoding="utf-8")

            result = self._call(vault, ["TARGET_NOTE"], [])
        self.assertIn("01_SIGNALS/linker.md", result["TARGET_NOTE"])

    def test_04_replay_links_skipped(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            (vault / "04_REPLAY").mkdir()
            (vault / "04_REPLAY" / "replay_linker.md").write_text(
                "[[TARGET_NOTE]]", encoding="utf-8"
            )
            (vault / "10_REPORTS").mkdir()
            (vault / "10_REPORTS" / "TARGET_NOTE.md").write_text("", encoding="utf-8")

            result = self._call(vault, ["TARGET_NOTE"], [])
        self.assertEqual(result["TARGET_NOTE"], [])

    def test_20_session_intelligence_links_skipped(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            (vault / "20_SESSION_INTELLIGENCE").mkdir()
            (vault / "20_SESSION_INTELLIGENCE" / "session_linker.md").write_text(
                "[[TARGET_NOTE]]", encoding="utf-8"
            )
            (vault / "10_REPORTS").mkdir()
            (vault / "10_REPORTS" / "TARGET_NOTE.md").write_text("", encoding="utf-8")

            result = self._call(vault, ["TARGET_NOTE"], [])
        self.assertEqual(result["TARGET_NOTE"], [])


# ---------------------------------------------------------------------------
# ScanReviewCandidates
# ---------------------------------------------------------------------------

class TestScanReviewCandidates(unittest.TestCase):
    def _call(self, vault, registry_paths=()):
        from manual_memory_review_planner import scan_review_candidates
        return scan_review_candidates(
            vault_dir=vault,
            registry_paths=tuple(registry_paths),
        )

    def _build_vault(self, tmp):
        """Vault with notes in all 3 CANDIDATE_FOLDERS plus one outside."""
        vault = Path(tmp)
        for folder in ("04_REPLAY", "10_REPORTS", "20_SESSION_INTELLIGENCE"):
            (vault / folder).mkdir(parents=True)
        (vault / "01_SIGNALS").mkdir()

        (vault / "04_REPLAY" / "REPLAY_RESULT_INDEX.md").write_text("", encoding="utf-8")
        (vault / "10_REPORTS" / "REPORT_PLAIN.md").write_text("", encoding="utf-8")
        (vault / "20_SESSION_INTELLIGENCE" / "SI_NOTE.md").write_text("", encoding="utf-8")
        # Note outside candidate folders — should NOT appear in results
        (vault / "01_SIGNALS" / "SIGNAL_NOTE.md").write_text("", encoding="utf-8")
        return vault

    def test_only_candidate_folder_notes_returned(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = self._build_vault(d)
            records = self._call(vault)
        stems = {r["stem"] for r in records}
        self.assertIn("REPLAY_RESULT_INDEX", stems)
        self.assertIn("REPORT_PLAIN", stems)
        self.assertIn("SI_NOTE", stems)
        self.assertNotIn("SIGNAL_NOTE", stems)

    def test_record_has_required_keys(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = self._build_vault(d)
            records = self._call(vault)
        required = {
            "stem", "folder", "source_path", "classification", "reason",
            "inbound_count", "inbound_sources", "outbound_count",
            "size_bytes", "machine_generated",
        }
        for r in records:
            self.assertEqual(required, set(r.keys()), msg=f"Missing keys in {r['stem']}")

    def test_empty_vault_returns_empty(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            records = self._call(Path(d))
        self.assertEqual(records, [])

    def test_no_inbound_no_governance_is_safe_review(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            (vault / "04_REPLAY").mkdir()
            (vault / "04_REPLAY" / "PLAIN_NOTE.md").write_text("", encoding="utf-8")
            records = self._call(vault)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["classification"], "SAFE_REVIEW")

    def test_governance_suffix_at_0_inbound_is_needs_operator(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            (vault / "10_REPORTS").mkdir()
            (vault / "10_REPORTS" / "REPORT_ROUTING.md").write_text("", encoding="utf-8")
            records = self._call(vault)
        self.assertEqual(records[0]["classification"], "NEEDS_OPERATOR")

    def test_protected_with_many_inbound(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            (vault / "10_REPORTS").mkdir()
            (vault / "10_REPORTS" / "ANCHORED_NOTE.md").write_text("", encoding="utf-8")
            # 4 non-candidate-folder notes linking to it
            (vault / "01_SIGNALS").mkdir()
            for i in range(4):
                (vault / "01_SIGNALS" / f"linker{i}.md").write_text(
                    "[[ANCHORED_NOTE]]", encoding="utf-8"
                )
            records = self._call(vault)
        self.assertEqual(records[0]["classification"], "PROTECTED")
        self.assertEqual(records[0]["inbound_count"], 4)

    def test_machine_generated_flag_set(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            (vault / "04_REPLAY").mkdir()
            (vault / "04_REPLAY" / "GEN_NOTE.md").write_text(
                "Generated: 2026-05-24\n# Note body", encoding="utf-8"
            )
            records = self._call(vault)
        self.assertTrue(records[0]["machine_generated"])

    def test_machine_generated_false_for_manual(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            (vault / "04_REPLAY").mkdir()
            (vault / "04_REPLAY" / "MANUAL_NOTE.md").write_text(
                "# Manual note with no generated tag", encoding="utf-8"
            )
            records = self._call(vault)
        self.assertFalse(records[0]["machine_generated"])

    def test_source_path_uses_forward_slash(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            (vault / "04_REPLAY").mkdir()
            (vault / "04_REPLAY" / "SOME_NOTE.md").write_text("", encoding="utf-8")
            records = self._call(vault)
        self.assertIn("/", records[0]["source_path"])
        self.assertNotIn("\\", records[0]["source_path"])

    def test_inbound_sources_capped_at_5(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d)
            (vault / "10_REPORTS").mkdir()
            (vault / "10_REPORTS" / "POPULAR_NOTE.md").write_text("", encoding="utf-8")
            (vault / "01_SIGNALS").mkdir()
            for i in range(10):
                (vault / "01_SIGNALS" / f"linker{i}.md").write_text(
                    "[[POPULAR_NOTE]]", encoding="utf-8"
                )
            records = self._call(vault)
        self.assertEqual(len(records[0]["inbound_sources"]), 5)
        self.assertEqual(records[0]["inbound_count"], 10)


# ---------------------------------------------------------------------------
# BuildManualMemoryReviewStatus
# ---------------------------------------------------------------------------

class TestBuildManualMemoryReviewStatus(unittest.TestCase):
    def _call(self, vault, out_dir, registry_paths=()):
        from manual_memory_review_planner import build_manual_memory_review_status
        return build_manual_memory_review_status(
            vault_dir=vault,
            output_dir=out_dir,
            registry_paths=tuple(registry_paths),
        )

    def _minimal_vault(self, base: Path) -> Path:
        vault = base / "vault"
        vault.mkdir()
        (vault / "04_REPLAY").mkdir()
        (vault / "04_REPLAY" / "PLAIN_NOTE.md").write_text("", encoding="utf-8")
        (vault / "10_REPORTS").mkdir()
        (vault / "10_REPORTS" / "REPORT_NOTE.md").write_text("", encoding="utf-8")
        (vault / "20_SESSION_INTELLIGENCE").mkdir()
        (vault / "20_SESSION_INTELLIGENCE" / "SI_NOTE.md").write_text("", encoding="utf-8")
        return vault

    def test_writes_review_status_json(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = self._minimal_vault(base)
            out = base / "out"
            self._call(vault, out)
            self.assertTrue((out / "review_status.json").exists())

    def test_writes_review_plan_json(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = self._minimal_vault(base)
            out = base / "out"
            self._call(vault, out)
            self.assertTrue((out / "review_plan.json").exists())

    def test_no_registry_file_created(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = self._minimal_vault(base)
            out = base / "out"
            self._call(vault, out)
            files = list(out.glob("*.json"))
            names = {f.name for f in files}
            self.assertNotIn("registry.json", names)
            self.assertNotIn("manual_review_registry.json", names)
            self.assertEqual(names, {"review_status.json", "review_plan.json"})

    def test_candidate_counts_sum_correctly(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = self._minimal_vault(base)
            out = base / "out"
            status = self._call(vault, out)
            total = status["total_candidates"]
            s = status["safe_review_count"]
            n = status["needs_operator_count"]
            p = status["protected_count"]
            self.assertEqual(s + n + p, total)

    def test_vault_mutated_false(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = self._minimal_vault(base)
            out = base / "out"
            status = self._call(vault, out)
            self.assertFalse(status["vault_mutated"])

    def test_safety_flags_all_false(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = self._minimal_vault(base)
            out = base / "out"
            status = self._call(vault, out)
            safety = status["safety"]
            for k, v in safety.items():
                self.assertFalse(v, msg=f"safety.{k} should be False")

    def test_three_projections_in_plan(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = self._minimal_vault(base)
            out = base / "out"
            self._call(vault, out)
            plan = json.loads((out / "review_plan.json").read_text(encoding="utf-8"))
            proj = plan["projections"]
            self.assertIn("safe_only", proj)
            self.assertIn("safe_plus_needs_operator", proj)
            self.assertIn("all_candidates", proj)

    def test_gap_to_600_in_status(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = self._minimal_vault(base)
            out = base / "out"
            status = self._call(vault, out)
            self.assertIn("gap_to_600", status)
            self.assertGreaterEqual(status["gap_to_600"], 0)

    def test_plan_has_advisory_field(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = self._minimal_vault(base)
            out = base / "out"
            self._call(vault, out)
            plan = json.loads((out / "review_plan.json").read_text(encoding="utf-8"))
            self.assertIn("advisory", plan)
            self.assertIn("operator", plan["advisory"].lower())

    def test_plan_has_safe_review_notes(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = self._minimal_vault(base)
            out = base / "out"
            self._call(vault, out)
            plan = json.loads((out / "review_plan.json").read_text(encoding="utf-8"))
            self.assertIn("safe_review_notes", plan)
            self.assertIsInstance(plan["safe_review_notes"], list)

    def test_plan_has_needs_operator_notes(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = self._minimal_vault(base)
            out = base / "out"
            self._call(vault, out)
            plan = json.loads((out / "review_plan.json").read_text(encoding="utf-8"))
            self.assertIn("needs_operator_notes", plan)

    def test_active_now_equals_vault_minus_isolated(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = self._minimal_vault(base)
            out = base / "out"
            status = self._call(vault, out)
            total = status["total_vault_notes"]
            isolated = status["total_isolated"]
            active = status["active_now"]
            self.assertEqual(active, max(0, total - isolated))


# ---------------------------------------------------------------------------
# ReadOnlyChecks
# ---------------------------------------------------------------------------

class TestReadOnlyChecks(unittest.TestCase):
    def test_status_check_not_run_before_build(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            from manual_memory_review_planner import manual_review_status_check
            result = manual_review_status_check(output_dir=Path(d))
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertFalse(result["vault_mutated"])

    def test_plan_check_not_run_before_build(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            from manual_memory_review_planner import manual_review_plan_check
            result = manual_review_plan_check(output_dir=Path(d))
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertFalse(result["vault_mutated"])

    def test_status_check_ready_after_build(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = base / "vault"
            vault.mkdir()
            (vault / "04_REPLAY").mkdir()
            (vault / "04_REPLAY" / "NOTE.md").write_text("", encoding="utf-8")
            out = base / "out"

            from manual_memory_review_planner import (
                build_manual_memory_review_status,
                manual_review_status_check,
            )
            build_manual_memory_review_status(vault_dir=vault, output_dir=out, registry_paths=())
            result = manual_review_status_check(output_dir=out)

        self.assertEqual(result["status"], "READY")
        self.assertFalse(result["vault_mutated"])

    def test_plan_check_ready_after_build(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = base / "vault"
            vault.mkdir()
            (vault / "04_REPLAY").mkdir()
            (vault / "04_REPLAY" / "NOTE.md").write_text("", encoding="utf-8")
            out = base / "out"

            from manual_memory_review_planner import (
                build_manual_memory_review_status,
                manual_review_plan_check,
            )
            build_manual_memory_review_status(vault_dir=vault, output_dir=out, registry_paths=())
            result = manual_review_plan_check(output_dir=out)

        self.assertEqual(result["status"], "READY")
        self.assertFalse(result["vault_mutated"])

    def test_status_check_returns_projections(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = base / "vault"
            vault.mkdir()
            (vault / "04_REPLAY").mkdir()
            (vault / "04_REPLAY" / "NOTE.md").write_text("", encoding="utf-8")
            out = base / "out"

            from manual_memory_review_planner import (
                build_manual_memory_review_status,
                manual_review_status_check,
            )
            build_manual_memory_review_status(vault_dir=vault, output_dir=out, registry_paths=())
            result = manual_review_status_check(output_dir=out)

        self.assertIn("projected_if_safe_only", result)
        self.assertIn("projected_if_safe_plus_needs", result)

    def test_plan_check_returns_notes_lists(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            vault = base / "vault"
            vault.mkdir()
            (vault / "04_REPLAY").mkdir()
            (vault / "04_REPLAY" / "NOTE.md").write_text("", encoding="utf-8")
            out = base / "out"

            from manual_memory_review_planner import (
                build_manual_memory_review_status,
                manual_review_plan_check,
            )
            build_manual_memory_review_status(vault_dir=vault, output_dir=out, registry_paths=())
            result = manual_review_plan_check(output_dir=out)

        self.assertIn("safe_review_notes", result)
        self.assertIn("needs_operator_notes", result)


if __name__ == "__main__":
    unittest.main()
