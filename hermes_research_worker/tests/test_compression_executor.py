import json
import tempfile
import unittest
from pathlib import Path


class TestCompressionExecutor(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tmpdir.name)
        self.vault = self.root / "vault"
        self.outputs = self.root / "outputs"
        self.bridge_dir = self.vault / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "bridge_syntheses"
        self.bridge_dir.mkdir(parents=True)
        for stem in ["REP", "DUP1", "DUP2"]:
            (self.bridge_dir / f"{stem}.md").write_text(stem, encoding="utf-8")
        clusters = {
            "clusters": [
                {
                    "cluster_key": "CLUSTER_A",
                    "size": 3,
                    "folder": "bridge_syntheses",
                    "notes": ["REP", "DUP1", "DUP2"],
                }
            ]
        }
        path = self.outputs / "external_compression" / "external_duplicate_clusters.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(clusters), encoding="utf-8")

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_plan_preserves_one_representative(self):
        import compression_executor as ce
        result = ce.build_compression_plan(vault_root=self.vault, outputs_root=self.outputs)
        self.assertEqual(result["cluster_count"], 1)
        self.assertEqual(result["move_candidate_count"], 2)
        item = result["clusters"][0]
        self.assertEqual(item["representative"], "REP")
        self.assertEqual(item["move_candidates"], ["DUP1", "DUP2"])
        self.assertTrue((self.outputs / "compression_plan" / "compression_executor_plan.json").exists())

    def test_dry_run_does_not_move_files(self):
        import compression_executor as ce
        result = ce.dry_run_compression(vault_root=self.vault, outputs_root=self.outputs)
        self.assertEqual(result["would_move_count"], 2)
        self.assertEqual(result["moved_count"], 0)
        self.assertTrue((self.bridge_dir / "DUP1.md").exists())
        self.assertTrue((self.bridge_dir / "DUP2.md").exists())

    def test_apply_requires_operator_approval(self):
        import compression_executor as ce
        result = ce.apply_compression(vault_root=self.vault, outputs_root=self.outputs, operator_approved=False)
        self.assertEqual(result["status"], "BLOCKED_NEEDS_OPERATOR_APPROVAL")
        self.assertEqual(result["moved_count"], 0)
        self.assertTrue((self.bridge_dir / "DUP1.md").exists())

    def test_apply_moves_duplicates_without_deleting(self):
        import compression_executor as ce
        result = ce.apply_compression(vault_root=self.vault, outputs_root=self.outputs, operator_approved=True)
        self.assertEqual(result["status"], "APPLIED")
        self.assertEqual(result["moved_count"], 2)
        self.assertTrue((self.bridge_dir / "REP.md").exists())
        self.assertFalse((self.bridge_dir / "DUP1.md").exists())
        archive = self.vault / "69_COMPRESSION_EXECUTOR" / "ARCHIVED_DUPLICATES" / "bridge_syntheses"
        self.assertTrue((archive / "DUP1.md").exists())
        self.assertTrue((archive / "DUP2.md").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
