import json
import sys
import tempfile
import time
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def write_note(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class CognitionIndexRuntimeTests(unittest.TestCase):
    def test_first_full_index_build_extracts_note_metadata_and_valid_json_outputs(self):
        from hermes_cognition_index import build_cognition_index

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vault = root / "vault"
            output = root / "outputs"
            write_note(
                vault / "05_ACTIVE_FRONTIERS" / "FRONTIER_TEST.md",
                "---\ntags: [frontier, pressure]\nstatus: active\n---\n# Frontier Test\n"
                "Short frontier summary.\nLinks [[ENTITY_TEST]] and [doc](notes/ref.md).\n",
            )
            write_note(vault / "17_CANONICAL_ENTITIES" / "ENTITY_TEST.md", "# Entity Test\nCanonical entity note.\n")

            summary = build_cognition_index(vault_root=vault, output_dir=output)

            self.assertEqual(summary["total_markdown_files"], 2)
            self.assertEqual(summary["reindexed_files"], 2)
            self.assertEqual(summary["skipped_unchanged_files"], 0)
            self.assertFalse(summary["safety"]["protected_runtime_repo_scanned"])

            file_index = json.loads((output / "cognition_file_index.json").read_text(encoding="utf-8"))
            first = file_index["files"][0]
            self.assertIn("file_path", first)
            self.assertIn("frontmatter_keys", first)
            self.assertIn("wiki_links", first)
            self.assertIn("markdown_links", first)
            self.assertTrue(first["content_hash"])

            for name in [
                "cognition_file_index.json",
                "entity_link_index.json",
                "frontier_candidate_index.json",
                "proposal_candidate_index.json",
                "scan_summary.json",
            ]:
                json.loads((output / name).read_text(encoding="utf-8"))

    def test_unchanged_files_are_skipped_on_second_index_build(self):
        from hermes_cognition_index import build_cognition_index

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vault = root / "vault"
            output = root / "outputs"
            write_note(vault / "18_COGNITION_PROPOSALS" / "PROPOSAL_TEST.md", "# Proposal Test\nstatus: DRAFT\n")

            build_cognition_index(vault_root=vault, output_dir=output)
            second = build_cognition_index(vault_root=vault, output_dir=output)

            self.assertEqual(second["total_markdown_files"], 1)
            self.assertEqual(second["reindexed_files"], 0)
            self.assertEqual(second["skipped_unchanged_files"], 1)

    def test_changed_file_is_reindexed_incrementally(self):
        from hermes_cognition_index import build_cognition_index

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vault = root / "vault"
            output = root / "outputs"
            note = vault / "12_CONTRADICTIONS" / "CONTRADICTION_TEST.md"
            write_note(note, "# Contradiction Test\nFirst version.\n")

            build_cognition_index(vault_root=vault, output_dir=output)
            time.sleep(0.02)
            write_note(note, "# Contradiction Test\nChanged version with [[ENTITY_TEST]].\n")
            second = build_cognition_index(vault_root=vault, output_dir=output)

            self.assertEqual(second["reindexed_files"], 1)
            self.assertEqual(second["skipped_unchanged_files"], 0)
            file_index = json.loads((output / "cognition_file_index.json").read_text(encoding="utf-8"))
            self.assertIn("ENTITY_TEST", file_index["files"][0]["wiki_links"])

    def test_candidate_selection_returns_bounded_results(self):
        from hermes_cognition_index import build_cognition_index, select_cognition_candidates

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vault = root / "vault"
            output = root / "outputs"
            for index in range(5):
                write_note(
                    vault / "19_FRONTIER_PRESSURE" / f"PRESSURE_{index}.md",
                    f"# Pressure {index}\npriority: P{index}\n[[FRONTIER_TEST]]\n",
                )

            build_cognition_index(vault_root=vault, output_dir=output)
            candidates = select_cognition_candidates(output_dir=output, limit=2)

            self.assertLessEqual(len(candidates["frontiers"]), 2)
            self.assertLessEqual(len(candidates["pressure_notes"]), 2)
            self.assertGreaterEqual(candidates["candidate_counts"]["pressure_notes"], 2)

    def test_protected_runtime_repo_is_not_referenced_or_scanned(self):
        import hermes_cognition_index
        from hermes_cognition_index import build_cognition_index

        source = Path(hermes_cognition_index.__file__).read_text(encoding="utf-8")
        self.assertNotIn("Polymarket-Adaptive-Quant-Engine-v.1", source)
        self.assertNotIn("SOURCE_PROJECT", source)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vault = root / "vault"
            output = root / "outputs"
            write_note(vault / "17_CANONICAL_ENTITIES" / "ENTITY_TEST.md", "# Entity Test\n")

            summary = build_cognition_index(vault_root=vault, output_dir=output)

            self.assertFalse(summary["safety"]["protected_runtime_repo_scanned"])
            self.assertEqual(summary["vault_root"], str(vault))


if __name__ == "__main__":
    unittest.main()
