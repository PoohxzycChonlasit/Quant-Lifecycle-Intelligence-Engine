import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def candidate(title: str, category: str, links: list[str] | None = None, summary: str = "") -> dict:
    return {
        "title": title,
        "relative_path": f"{category}/{title.replace(' ', '_')}.md",
        "folder": category,
        "cognition_category": category.lower(),
        "short_summary": summary or title,
        "wiki_links": links or [],
        "tags": [],
        "modified_time_ns": 100,
    }


def write_candidate_index(index_dir: Path) -> None:
    frontier = candidate(
        "Frontier EV Blindness",
        "05_ACTIVE_FRONTIERS",
        ["ENTITY_EV_BLINDNESS", "ENTITY_REPLAY_STARVATION"],
        "High pressure replay_starvation and ev_blindness frontier.",
    )
    contradiction = candidate(
        "Pressure Contradiction Zones",
        "12_CONTRADICTIONS",
        ["PRESSURE_CONTRADICTION_ZONES"],
        "contradiction_pressure carry-forward concern.",
    )
    entity = candidate(
        "Entity Continuity Drift",
        "17_CANONICAL_ENTITIES",
        ["ENTITY_CONTINUITY_DRIFT", "ENTITY_CONTRADICTION_PRESSURE"],
        "continuity_drift linked canonical entity.",
    )
    proposal = candidate(
        "Generated Proposal Gap",
        "18_COGNITION_PROPOSALS/generated",
        ["FRONTIER_EV_BLINDNESS"],
        "generated proposal gap with proposal_backlog and frontier_stall.",
    )
    write_json(index_dir / "frontier_candidate_index.json", {
        "frontiers": [frontier],
        "contradictions": [contradiction],
        "canonical_entities": [entity],
        "pressure_notes": [frontier, contradiction],
        "recently_modified": [frontier, contradiction, entity, proposal],
        "candidate_counts": {},
    })
    write_json(index_dir / "proposal_candidate_index.json", {
        "proposals": [proposal],
        "generated_proposals": [proposal],
        "candidate_counts": {},
    })
    write_json(index_dir / "entity_link_index.json", {
        "wiki_link_index": {
            "ENTITY_EV_BLINDNESS": [frontier["relative_path"]],
            "ENTITY_REPLAY_STARVATION": [frontier["relative_path"]],
        },
        "tag_index": {},
    })
    write_json(index_dir / "scan_summary.json", {
        "total_files_indexed": 4,
        "skipped_unchanged_files": 0,
        "reindexed_files": 4,
    })


class FastIndexProposalGenerationTests(unittest.TestCase):
    def test_fast_generation_reads_candidate_index_and_writes_outputs(self):
        from hermes_proposal_generation import generate_fast_proposals

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            index_dir = root / "index"
            output_dir = root / "outputs"
            generated_dir = root / "generated"
            write_candidate_index(index_dir)

            result = generate_fast_proposals(
                index_dir=index_dir,
                output_dir=output_dir,
                generated_dir=generated_dir,
                proposal_root=root / "proposal_root",
                max_source_candidates=4,
                max_proposals=2,
            )

            self.assertEqual(result["status"], "OK")
            self.assertGreaterEqual(result["proposal_count"], 1)
            self.assertTrue((output_dir / "latest_fast_generated_proposals.json").exists())
            self.assertTrue((output_dir / "fast_generation_trace.json").exists())
            self.assertFalse(result["safety"]["broad_vault_scan_fallback_used"])

    def test_missing_index_is_handled_safely_without_broad_scan(self):
        from hermes_proposal_generation import generate_fast_proposals

        with tempfile.TemporaryDirectory() as tmp:
            result = generate_fast_proposals(
                index_dir=Path(tmp) / "missing",
                output_dir=Path(tmp) / "outputs",
                generated_dir=Path(tmp) / "generated",
                proposal_root=Path(tmp) / "proposal_root",
            )

            self.assertEqual(result["status"], "INDEX_MISSING")
            self.assertIn("hermes --cognition-index", result["next_action"])
            self.assertFalse(result["safety"]["broad_vault_scan_fallback_used"])

    def test_source_candidates_are_bounded(self):
        from hermes_proposal_generation import generate_fast_proposals

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            index_dir = root / "index"
            write_candidate_index(index_dir)

            result = generate_fast_proposals(
                index_dir=index_dir,
                output_dir=root / "outputs",
                generated_dir=root / "generated",
                proposal_root=root / "proposal_root",
                max_source_candidates=2,
                max_proposals=3,
            )

            self.assertLessEqual(result["source_candidate_count"], 2)
            trace = json.loads((root / "outputs" / "fast_generation_trace.json").read_text(encoding="utf-8"))
            self.assertLessEqual(len(trace["source_candidates"]), 2)

    def test_duplicate_proposals_are_skipped(self):
        from hermes_proposal_generation import generate_fast_proposals

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            index_dir = root / "index"
            proposal_root = root / "proposal_root"
            write_candidate_index(index_dir)
            write_json(proposal_root / "placeholder.json", {})
            proposal_root.mkdir(exist_ok=True)
            (proposal_root / "EXISTING.md").write_text("# Replay Continuity Stress Metric\n", encoding="utf-8")

            result = generate_fast_proposals(
                index_dir=index_dir,
                output_dir=root / "outputs",
                generated_dir=root / "generated",
                proposal_root=proposal_root,
                max_source_candidates=4,
                max_proposals=3,
            )

            self.assertNotIn("Replay Continuity Stress Metric", result["proposal_titles"])
            self.assertIn("Replay Continuity Stress Metric", result["skipped_duplicate_titles"])

    def test_fast_generated_proposals_remain_governed_draft_only(self):
        from hermes_proposal_generation import generate_fast_proposals

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            index_dir = root / "index"
            write_candidate_index(index_dir)

            result = generate_fast_proposals(
                index_dir=index_dir,
                output_dir=root / "outputs",
                generated_dir=root / "generated",
                proposal_root=root / "proposal_root",
                max_source_candidates=4,
                max_proposals=2,
            )

            for proposal in result["proposals"]:
                self.assertEqual(proposal["status"], "DRAFT")
                self.assertEqual(proposal["truth_status"], "unverified")
                self.assertEqual(proposal["confidence"], "weak_signal")
                self.assertEqual(proposal["operator_review"], "required")

    def test_fast_generation_does_not_reference_protected_runtime_repo(self):
        import hermes_proposal_generation

        source = Path(hermes_proposal_generation.__file__).read_text(encoding="utf-8")

        self.assertNotIn("Polymarket-Adaptive-Quant-Engine-v.1", source)
        self.assertNotIn("SOURCE_PROJECT", source)


if __name__ == "__main__":
    unittest.main()
