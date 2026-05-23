"""
Tests for graph_repair_monitor.py — Phase 59E.

All tests use temporary directories. No live vault or outputs modified.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path
import tempfile


# ---------------------------------------------------------------------------
# Test vault builder
# ---------------------------------------------------------------------------

def _write(path: Path, content: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _build_graph_vault(tmp: Path) -> dict:
    """
    Build a vault with a known link structure for graph repair tests.

    Structure:
      05_ACTIVE_FRONTIERS/
        FRONTIER_CONTINUITY.md  → [[ENTITY_CONTINUITY_DRIFT]]
        FRONTIER_EV_BLINDNESS.md  (no links — orphan, isolated)

      17_CANONICAL_ENTITIES/
        ENTITY_CONTINUITY_DRIFT.md  (no links — inlinked from synthesis)
        ENTITY_OBSERVABILITY.md     (no links — broken chain, orphan)

      52_NOVEL_SYNTHESIS/
        SYNTHESIS_GOOD.md  → [[FRONTIER_CONTINUITY]] [[ENTITY_CONTINUITY_DRIFT]] [[DM-001]]
        SYNTHESIS_ORPHAN.md   (no links — orphan, governance gap)
        SYNTHESIS_ORPHAN_2.md (no links — orphan, governance gap)

      57_DECISION_MEMORY/ACCEPTED/
        DM-001.md  (no links — has inlink from SYNTHESIS_GOOD)

    Expected results:
      Orphans (out=0, in=0): FRONTIER_EV_BLINDNESS, ENTITY_OBSERVABILITY,
                              SYNTHESIS_ORPHAN, SYNTHESIS_ORPHAN_2  → 4
      Orphan clusters: 52_NOVEL_SYNTHESIS has 2 orphans → 1 cluster
      Broken entity chains: ENTITY_OBSERVABILITY  → 1
      Isolated frontiers: FRONTIER_EV_BLINDNESS → 1
      Governance gaps: SYNTHESIS_ORPHAN, SYNTHESIS_ORPHAN_2  → 2
      Total scanned: 8 notes
      Orphan ratio: 4/8 = 0.5 → HIGH_FRAGMENTATION
    """
    vault = tmp / "vault"

    _write(
        vault / "05_ACTIVE_FRONTIERS" / "FRONTIER_CONTINUITY.md",
        "## Frontier\n\n[[ENTITY_CONTINUITY_DRIFT]]\n",
    )
    _write(
        vault / "05_ACTIVE_FRONTIERS" / "FRONTIER_EV_BLINDNESS.md",
        "## Frontier\n",
    )
    _write(
        vault / "17_CANONICAL_ENTITIES" / "ENTITY_CONTINUITY_DRIFT.md",
        "## Entity\n",
    )
    _write(
        vault / "17_CANONICAL_ENTITIES" / "ENTITY_OBSERVABILITY.md",
        "## Entity\n",
    )
    _write(
        vault / "52_NOVEL_SYNTHESIS" / "SYNTHESIS_GOOD.md",
        "## Synthesis\n\n[[FRONTIER_CONTINUITY]] [[ENTITY_CONTINUITY_DRIFT]] [[DM-001]]\n",
    )
    _write(
        vault / "52_NOVEL_SYNTHESIS" / "SYNTHESIS_ORPHAN.md",
        "## Synthesis orphan\n",
    )
    _write(
        vault / "52_NOVEL_SYNTHESIS" / "SYNTHESIS_ORPHAN_2.md",
        "## Synthesis orphan 2\n",
    )
    _write(
        vault / "57_DECISION_MEMORY" / "ACCEPTED" / "DM-001.md",
        "# Decision\n\nstate: ACCEPTED\n",
    )

    return {
        "vault": vault,
        "expected_orphan_count": 4,
        "expected_orphan_clusters": 1,
        "expected_broken_chains": 1,
        "expected_isolated_frontiers": 1,
        "expected_governance_gaps": 2,
        "expected_total_scanned": 8,
    }


def _build_healthy_vault(tmp: Path) -> Path:
    """Build a fully-linked healthy vault."""
    vault = tmp / "healthy"
    _write(
        vault / "05_ACTIVE_FRONTIERS" / "FRONTIER_CONTINUITY.md",
        "## Frontier\n\n[[ENTITY_CONTINUITY_DRIFT]] [[DM-001]]\n",
    )
    _write(
        vault / "17_CANONICAL_ENTITIES" / "ENTITY_CONTINUITY_DRIFT.md",
        "## Entity\n",
    )
    _write(
        vault / "52_NOVEL_SYNTHESIS" / "SYNTHESIS_GOOD.md",
        "## Synthesis\n\n[[FRONTIER_CONTINUITY]] [[ENTITY_CONTINUITY_DRIFT]] [[DM-001]]\n",
    )
    _write(
        vault / "57_DECISION_MEMORY" / "ACCEPTED" / "DM-001.md",
        "# Decision\n\nstate: ACCEPTED\n",
    )
    return vault


# ---------------------------------------------------------------------------
# TestExtractLinkStems
# ---------------------------------------------------------------------------

class TestExtractLinkStems(unittest.TestCase):
    def setUp(self):
        from graph_repair_monitor import extract_link_stems
        self.extract = extract_link_stems

    def test_single_link(self):
        stems = self.extract("See [[ENTITY_EV_BLINDNESS]] for details.")
        self.assertIn("ENTITY_EV_BLINDNESS", stems)

    def test_multiple_links(self):
        stems = self.extract("[[FRONTIER_A]] and [[DM-001]]")
        self.assertIn("FRONTIER_A", stems)
        self.assertIn("DM-001", stems)

    def test_link_with_alias(self):
        stems = self.extract("[[ENTITY_EV_BLINDNESS|EV Blindness]]")
        self.assertIn("ENTITY_EV_BLINDNESS", stems)

    def test_link_with_header(self):
        stems = self.extract("[[ENTITY_EV_BLINDNESS#Section]]")
        self.assertIn("ENTITY_EV_BLINDNESS", stems)

    def test_no_links(self):
        stems = self.extract("No wikilinks here.")
        self.assertEqual(stems, set())

    def test_normalizes_spaces(self):
        stems = self.extract("[[ENTITY EV BLINDNESS]]")
        self.assertIn("ENTITY_EV_BLINDNESS", stems)

    def test_empty_string(self):
        self.assertEqual(self.extract(""), set())


# ---------------------------------------------------------------------------
# TestBuildLinkGraph
# ---------------------------------------------------------------------------

class TestBuildLinkGraph(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        info = _build_graph_vault(self.tmp)
        self.vault = info["vault"]
        self.expected = info

    def test_returns_three_dicts(self):
        from graph_repair_monitor import build_link_graph
        result = build_link_graph(self.vault, ["05_ACTIVE_FRONTIERS", "17_CANONICAL_ENTITIES"])
        self.assertEqual(len(result), 3)

    def test_total_scanned_correct(self):
        from graph_repair_monitor import build_link_graph
        folders = [
            "05_ACTIVE_FRONTIERS", "17_CANONICAL_ENTITIES",
            "52_NOVEL_SYNTHESIS", "57_DECISION_MEMORY",
        ]
        outlinks, inlinks, stem_to_folder = build_link_graph(self.vault, folders)
        self.assertEqual(len(outlinks), self.expected["expected_total_scanned"])

    def test_outlinks_populated_for_synthesis_good(self):
        from graph_repair_monitor import build_link_graph
        folders = [
            "05_ACTIVE_FRONTIERS", "17_CANONICAL_ENTITIES",
            "52_NOVEL_SYNTHESIS", "57_DECISION_MEMORY",
        ]
        outlinks, _, _ = build_link_graph(self.vault, folders)
        self.assertIn("SYNTHESIS_GOOD", outlinks)
        self.assertGreater(len(outlinks["SYNTHESIS_GOOD"]), 0)

    def test_inlinks_entity_has_two_sources(self):
        from graph_repair_monitor import build_link_graph
        folders = [
            "05_ACTIVE_FRONTIERS", "17_CANONICAL_ENTITIES",
            "52_NOVEL_SYNTHESIS", "57_DECISION_MEMORY",
        ]
        _, inlinks, _ = build_link_graph(self.vault, folders)
        self.assertEqual(len(inlinks.get("ENTITY_CONTINUITY_DRIFT", set())), 2)

    def test_stem_to_folder_maps_correctly(self):
        from graph_repair_monitor import build_link_graph
        folders = ["05_ACTIVE_FRONTIERS", "52_NOVEL_SYNTHESIS"]
        _, _, stf = build_link_graph(self.vault, folders)
        self.assertEqual(stf.get("FRONTIER_CONTINUITY"), "05_ACTIVE_FRONTIERS")
        self.assertEqual(stf.get("SYNTHESIS_GOOD"), "52_NOVEL_SYNTHESIS")

    def test_empty_vault_returns_empty_maps(self):
        from graph_repair_monitor import build_link_graph
        empty_vault = self.tmp / "empty"
        empty_vault.mkdir()
        outlinks, inlinks, stf = build_link_graph(empty_vault, ["05_ACTIVE_FRONTIERS"])
        self.assertEqual(len(outlinks), 0)
        self.assertEqual(len(inlinks), 0)

    def test_missing_folder_skipped(self):
        from graph_repair_monitor import build_link_graph
        outlinks, _, _ = build_link_graph(self.vault, ["05_ACTIVE_FRONTIERS", "99_NONEXISTENT"])
        self.assertGreater(len(outlinks), 0)


# ---------------------------------------------------------------------------
# TestFindOrphanNotes
# ---------------------------------------------------------------------------

class TestFindOrphanNotes(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        info = _build_graph_vault(self.tmp)
        self.vault = info["vault"]
        self.expected = info

    def _get_graph(self):
        from graph_repair_monitor import build_link_graph, GRAPH_SCAN_FOLDERS
        return build_link_graph(self.vault, [f for f in GRAPH_SCAN_FOLDERS])

    def test_correct_orphan_count(self):
        from graph_repair_monitor import find_orphan_notes
        outlinks, inlinks, stf = self._get_graph()
        orphans = find_orphan_notes(outlinks, inlinks, stf)
        self.assertEqual(len(orphans), self.expected["expected_orphan_count"])

    def test_orphan_has_required_fields(self):
        from graph_repair_monitor import find_orphan_notes
        outlinks, inlinks, stf = self._get_graph()
        orphans = find_orphan_notes(outlinks, inlinks, stf)
        for o in orphans:
            for key in ("note_name", "folder", "outlink_count", "inlink_count"):
                self.assertIn(key, o)

    def test_orphan_has_zero_links(self):
        from graph_repair_monitor import find_orphan_notes
        outlinks, inlinks, stf = self._get_graph()
        orphans = find_orphan_notes(outlinks, inlinks, stf)
        for o in orphans:
            self.assertEqual(o["outlink_count"], 0)
            self.assertEqual(o["inlink_count"], 0)

    def test_synthesis_good_not_orphan(self):
        from graph_repair_monitor import find_orphan_notes
        outlinks, inlinks, stf = self._get_graph()
        orphans = find_orphan_notes(outlinks, inlinks, stf)
        orphan_names = {o["note_name"] for o in orphans}
        self.assertNotIn("SYNTHESIS_GOOD", orphan_names)

    def test_dm001_not_orphan(self):
        from graph_repair_monitor import find_orphan_notes
        outlinks, inlinks, stf = self._get_graph()
        orphans = find_orphan_notes(outlinks, inlinks, stf)
        orphan_names = {o["note_name"] for o in orphans}
        self.assertNotIn("DM-001", orphan_names)

    def test_returns_sorted_by_folder(self):
        from graph_repair_monitor import find_orphan_notes
        outlinks, inlinks, stf = self._get_graph()
        orphans = find_orphan_notes(outlinks, inlinks, stf)
        folders = [o["folder"] for o in orphans]
        self.assertEqual(folders, sorted(folders))


# ---------------------------------------------------------------------------
# TestFindOrphanClusters
# ---------------------------------------------------------------------------

class TestFindOrphanClusters(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        info = _build_graph_vault(self.tmp)
        self.vault = info["vault"]
        self.expected = info

    def _get_orphans(self):
        from graph_repair_monitor import build_link_graph, find_orphan_notes, GRAPH_SCAN_FOLDERS
        outlinks, inlinks, stf = build_link_graph(self.vault, GRAPH_SCAN_FOLDERS)
        return find_orphan_notes(outlinks, inlinks, stf)

    def test_correct_cluster_count(self):
        from graph_repair_monitor import find_orphan_clusters
        orphans = self._get_orphans()
        clusters = find_orphan_clusters(orphans)
        self.assertEqual(len(clusters), self.expected["expected_orphan_clusters"])

    def test_cluster_has_size_field(self):
        from graph_repair_monitor import find_orphan_clusters
        orphans = self._get_orphans()
        clusters = find_orphan_clusters(orphans)
        for c in clusters:
            self.assertIn("size", c)
            self.assertGreaterEqual(c["size"], 2)

    def test_cluster_has_notes_list(self):
        from graph_repair_monitor import find_orphan_clusters
        orphans = self._get_orphans()
        clusters = find_orphan_clusters(orphans)
        for c in clusters:
            self.assertIn("notes", c)
            self.assertIsInstance(c["notes"], list)

    def test_single_orphan_not_cluster(self):
        from graph_repair_monitor import find_orphan_clusters
        orphans = [{"note_name": "ONLY_ONE", "folder": "05_ACTIVE_FRONTIERS",
                    "outlink_count": 0, "inlink_count": 0}]
        clusters = find_orphan_clusters(orphans)
        self.assertEqual(len(clusters), 0)

    def test_synthesis_folder_in_cluster(self):
        from graph_repair_monitor import find_orphan_clusters
        orphans = self._get_orphans()
        clusters = find_orphan_clusters(orphans)
        folders = {c["folder"] for c in clusters}
        self.assertIn("52_NOVEL_SYNTHESIS", folders)


# ---------------------------------------------------------------------------
# TestBrokenEntityChains
# ---------------------------------------------------------------------------

class TestBrokenEntityChains(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        info = _build_graph_vault(self.tmp)
        self.vault = info["vault"]
        self.expected = info

    def _get_graph(self):
        from graph_repair_monitor import build_link_graph, GRAPH_SCAN_FOLDERS
        return build_link_graph(self.vault, GRAPH_SCAN_FOLDERS)

    def test_correct_broken_count(self):
        from graph_repair_monitor import find_broken_entity_chains
        _, inlinks, stf = self._get_graph()
        broken = find_broken_entity_chains(self.vault, inlinks, stf)
        self.assertEqual(len(broken), self.expected["expected_broken_chains"])

    def test_broken_chain_has_entity_field(self):
        from graph_repair_monitor import find_broken_entity_chains
        _, inlinks, stf = self._get_graph()
        broken = find_broken_entity_chains(self.vault, inlinks, stf)
        for b in broken:
            self.assertIn("entity", b)
            self.assertIn("status", b)

    def test_continuity_drift_not_broken(self):
        from graph_repair_monitor import find_broken_entity_chains
        _, inlinks, stf = self._get_graph()
        broken = find_broken_entity_chains(self.vault, inlinks, stf)
        broken_names = {b["entity"] for b in broken}
        self.assertNotIn("ENTITY_CONTINUITY_DRIFT", broken_names)

    def test_observability_is_broken(self):
        from graph_repair_monitor import find_broken_entity_chains
        _, inlinks, stf = self._get_graph()
        broken = find_broken_entity_chains(self.vault, inlinks, stf)
        broken_names = {b["entity"] for b in broken}
        self.assertIn("ENTITY_OBSERVABILITY", broken_names)

    def test_missing_entity_folder_returns_empty(self):
        from graph_repair_monitor import find_broken_entity_chains
        vault_no_entity = self.tmp / "no_entity"
        vault_no_entity.mkdir()
        _, inlinks, stf = {}, {}, {}
        result = find_broken_entity_chains(vault_no_entity, inlinks, stf)
        self.assertEqual(result, [])


# ---------------------------------------------------------------------------
# TestIsolatedFrontiers
# ---------------------------------------------------------------------------

class TestIsolatedFrontiers(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        info = _build_graph_vault(self.tmp)
        self.vault = info["vault"]
        self.expected = info

    def _get_graph(self):
        from graph_repair_monitor import build_link_graph, GRAPH_SCAN_FOLDERS
        return build_link_graph(self.vault, GRAPH_SCAN_FOLDERS)

    def test_correct_isolated_count(self):
        from graph_repair_monitor import find_isolated_frontiers
        _, inlinks, stf = self._get_graph()
        isolated = find_isolated_frontiers(self.vault, inlinks, stf)
        self.assertEqual(len(isolated), self.expected["expected_isolated_frontiers"])

    def test_ev_blindness_is_isolated(self):
        from graph_repair_monitor import find_isolated_frontiers
        _, inlinks, stf = self._get_graph()
        isolated = find_isolated_frontiers(self.vault, inlinks, stf)
        names = {i["frontier"] for i in isolated}
        self.assertIn("FRONTIER_EV_BLINDNESS", names)

    def test_continuity_not_isolated(self):
        from graph_repair_monitor import find_isolated_frontiers
        _, inlinks, stf = self._get_graph()
        isolated = find_isolated_frontiers(self.vault, inlinks, stf)
        names = {i["frontier"] for i in isolated}
        self.assertNotIn("FRONTIER_CONTINUITY", names)

    def test_isolated_has_required_fields(self):
        from graph_repair_monitor import find_isolated_frontiers
        _, inlinks, stf = self._get_graph()
        isolated = find_isolated_frontiers(self.vault, inlinks, stf)
        for i in isolated:
            self.assertIn("frontier", i)
            self.assertIn("status", i)


# ---------------------------------------------------------------------------
# TestGovernanceGaps
# ---------------------------------------------------------------------------

class TestGovernanceGaps(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        info = _build_graph_vault(self.tmp)
        self.vault = info["vault"]
        self.expected = info

    def _get_graph(self):
        from graph_repair_monitor import build_link_graph, GRAPH_SCAN_FOLDERS
        return build_link_graph(self.vault, GRAPH_SCAN_FOLDERS)

    def test_correct_gap_count(self):
        from graph_repair_monitor import find_governance_gaps
        outlinks, _, stf = self._get_graph()
        gaps = find_governance_gaps(outlinks, stf)
        self.assertEqual(len(gaps), self.expected["expected_governance_gaps"])

    def test_synthesis_good_no_gap(self):
        from graph_repair_monitor import find_governance_gaps
        outlinks, _, stf = self._get_graph()
        gaps = find_governance_gaps(outlinks, stf)
        gap_names = {g["note_name"] for g in gaps}
        self.assertNotIn("SYNTHESIS_GOOD", gap_names)

    def test_orphan_notes_have_gap(self):
        from graph_repair_monitor import find_governance_gaps
        outlinks, _, stf = self._get_graph()
        gaps = find_governance_gaps(outlinks, stf)
        gap_names = {g["note_name"] for g in gaps}
        self.assertIn("SYNTHESIS_ORPHAN", gap_names)
        self.assertIn("SYNTHESIS_ORPHAN_2", gap_names)

    def test_gap_has_required_fields(self):
        from graph_repair_monitor import find_governance_gaps
        outlinks, _, stf = self._get_graph()
        gaps = find_governance_gaps(outlinks, stf)
        for g in gaps:
            for key in ("note_name", "folder", "outlink_count", "missing"):
                self.assertIn(key, g)


# ---------------------------------------------------------------------------
# TestBidirectionalDensity
# ---------------------------------------------------------------------------

class TestBidirectionalDensity(unittest.TestCase):
    def setUp(self):
        from graph_repair_monitor import compute_bidirectional_density
        self.compute = compute_bidirectional_density

    def test_zero_when_no_links(self):
        self.assertAlmostEqual(self.compute({}, {}), 0.0)

    def test_zero_when_one_directional(self):
        outlinks = {"A": {"B"}, "B": set()}
        inlinks  = {"A": set(), "B": {"A"}}
        # A links to B, B doesn't link back → 0/1 = 0.0
        self.assertAlmostEqual(self.compute(outlinks, inlinks), 0.0)

    def test_one_when_fully_bidirectional(self):
        outlinks = {"A": {"B"}, "B": {"A"}}
        inlinks  = {"A": {"B"}, "B": {"A"}}
        self.assertAlmostEqual(self.compute(outlinks, inlinks), 1.0)

    def test_partial_bidirectional(self):
        # A→B (bidir), A→C (one-way), B→A (bidir)
        outlinks = {"A": {"B", "C"}, "B": {"A"}, "C": set()}
        inlinks  = {"A": {"B"}, "B": {"A"}, "C": {"A"}}
        # Total links: 3 (A→B, A→C, B→A)
        # Bidir: A→B (B links back to A = yes), A→C (C links back? No), B→A (A links back to B? Yes)
        # bidir = 2, total = 3 → 2/3
        result = self.compute(outlinks, inlinks)
        self.assertAlmostEqual(result, 2 / 3, places=3)

    def test_returns_float(self):
        self.assertIsInstance(self.compute({}, {}), float)


# ---------------------------------------------------------------------------
# TestAssignGraphHealth
# ---------------------------------------------------------------------------

class TestAssignGraphHealth(unittest.TestCase):
    def setUp(self):
        from graph_repair_monitor import assign_graph_health
        self.assign = assign_graph_health

    def test_healthy_all_good(self):
        self.assertEqual(self.assign(0.1, 0, 0), "HEALTHY")

    def test_warning_on_orphan_ratio(self):
        self.assertEqual(self.assign(0.35, 0, 0), "WARNING")

    def test_warning_on_broken_chains(self):
        self.assertEqual(self.assign(0.1, 2, 0), "WARNING")

    def test_warning_on_isolated_frontiers(self):
        self.assertEqual(self.assign(0.1, 0, 2), "WARNING")

    def test_fragmented_on_orphan_ratio(self):
        self.assertEqual(self.assign(0.55, 0, 0), "HIGH_FRAGMENTATION")

    def test_fragmented_on_broken_chains(self):
        self.assertEqual(self.assign(0.1, 3, 0), "HIGH_FRAGMENTATION")

    def test_critical_on_orphan_ratio(self):
        self.assertEqual(self.assign(0.70, 0, 0), "CRITICAL")

    def test_critical_on_broken_chains(self):
        self.assertEqual(self.assign(0.1, 5, 0), "CRITICAL")

    def test_health_states_valid(self):
        from graph_repair_monitor import GRAPH_HEALTH_STATES
        for args in [(0.1, 0, 0), (0.35, 0, 0), (0.55, 0, 0), (0.70, 0, 0)]:
            self.assertIn(self.assign(*args), GRAPH_HEALTH_STATES)


# ---------------------------------------------------------------------------
# TestBuildGraphRepairStatus
# ---------------------------------------------------------------------------

class TestBuildGraphRepairStatus(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        info = _build_graph_vault(self.tmp)
        self.vault = info["vault"]
        self.expected = info
        self.out_dir = self.tmp / "outputs"

    def test_returns_dict_with_graph_health(self):
        from graph_repair_monitor import build_graph_repair_status, GRAPH_HEALTH_STATES
        r = build_graph_repair_status(self.out_dir, self.vault)
        self.assertIn(r["graph_health"], GRAPH_HEALTH_STATES)

    def test_writes_four_output_files(self):
        from graph_repair_monitor import build_graph_repair_status
        build_graph_repair_status(self.out_dir, self.vault)
        for fname in ("graph_repair_status.json", "orphan_clusters.json",
                      "entity_chain_report.json", "governance_link_gaps.json"):
            self.assertTrue((self.out_dir / fname).exists(), f"Missing {fname}")

    def test_all_outputs_valid_json(self):
        from graph_repair_monitor import build_graph_repair_status
        build_graph_repair_status(self.out_dir, self.vault)
        for p in self.out_dir.glob("*.json"):
            try:
                json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                self.fail(f"Invalid JSON: {p.name}")

    def test_orphan_count_correct(self):
        from graph_repair_monitor import build_graph_repair_status
        r = build_graph_repair_status(self.out_dir, self.vault)
        self.assertEqual(r["orphan_count"], self.expected["expected_orphan_count"])

    def test_broken_chains_correct(self):
        from graph_repair_monitor import build_graph_repair_status
        r = build_graph_repair_status(self.out_dir, self.vault)
        self.assertEqual(
            r["broken_entity_chain_count"], self.expected["expected_broken_chains"]
        )

    def test_isolated_frontiers_correct(self):
        from graph_repair_monitor import build_graph_repair_status
        r = build_graph_repair_status(self.out_dir, self.vault)
        self.assertEqual(
            r["isolated_frontier_count"], self.expected["expected_isolated_frontiers"]
        )

    def test_governance_gap_count_correct(self):
        from graph_repair_monitor import build_graph_repair_status
        r = build_graph_repair_status(self.out_dir, self.vault)
        self.assertEqual(
            r["governance_gap_count"], self.expected["expected_governance_gaps"]
        )

    def test_safety_flags_all_false(self):
        from graph_repair_monitor import build_graph_repair_status
        r = build_graph_repair_status(self.out_dir, self.vault)
        for k, v in r["safety"].items():
            self.assertFalse(v, f"Safety flag {k} is True")

    def test_no_vault_mutations(self):
        from graph_repair_monitor import build_graph_repair_status
        before = set(p.name for p in self.vault.rglob("*.md"))
        build_graph_repair_status(self.out_dir, self.vault)
        after = set(p.name for p in self.vault.rglob("*.md"))
        self.assertEqual(before, after)

    def test_healthy_vault_is_healthy(self):
        from graph_repair_monitor import build_graph_repair_status
        healthy = _build_healthy_vault(self.tmp)
        r = build_graph_repair_status(self.out_dir / "healthy", healthy)
        self.assertEqual(r["graph_health"], "HEALTHY")

    def test_entity_chain_report_has_broken_count(self):
        from graph_repair_monitor import build_graph_repair_status
        build_graph_repair_status(self.out_dir, self.vault)
        ec = json.loads((self.out_dir / "entity_chain_report.json").read_text())
        self.assertIn("broken_count", ec)
        self.assertIn("advisory", ec)

    def test_orphan_clusters_json_structure(self):
        from graph_repair_monitor import build_graph_repair_status
        build_graph_repair_status(self.out_dir, self.vault)
        oc = json.loads((self.out_dir / "orphan_clusters.json").read_text())
        self.assertIn("clusters", oc)
        self.assertIn("all_orphans", oc)
        self.assertIn("advisory", oc)


# ---------------------------------------------------------------------------
# TestReadOnlyChecks
# ---------------------------------------------------------------------------

class TestReadOnlyChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.out_dir = self.tmp / "outputs"

    def test_repair_check_not_run(self):
        from graph_repair_monitor import graph_repair_status_check
        r = graph_repair_status_check(self.out_dir)
        self.assertEqual(r["status"], "NOT_RUN")

    def test_orphan_check_not_run(self):
        from graph_repair_monitor import orphan_clusters_check
        r = orphan_clusters_check(self.out_dir)
        self.assertEqual(r["status"], "NOT_RUN")

    def test_checks_ready_after_build(self):
        from graph_repair_monitor import (
            build_graph_repair_status, graph_repair_status_check, orphan_clusters_check
        )
        info = _build_graph_vault(self.tmp)
        build_graph_repair_status(self.out_dir, info["vault"])
        self.assertEqual(graph_repair_status_check(self.out_dir)["status"], "READY")
        self.assertEqual(orphan_clusters_check(self.out_dir)["status"], "READY")

    def test_repair_check_returns_health(self):
        from graph_repair_monitor import build_graph_repair_status, graph_repair_status_check, GRAPH_HEALTH_STATES
        info = _build_graph_vault(self.tmp)
        build_graph_repair_status(self.out_dir, info["vault"])
        r = graph_repair_status_check(self.out_dir)
        self.assertIn(r["graph_health"], GRAPH_HEALTH_STATES)

    def test_orphan_check_returns_count(self):
        from graph_repair_monitor import build_graph_repair_status, orphan_clusters_check
        info = _build_graph_vault(self.tmp)
        build_graph_repair_status(self.out_dir, info["vault"])
        r = orphan_clusters_check(self.out_dir)
        self.assertGreaterEqual(r["orphan_count"], 0)

    def test_error_on_corrupt_json(self):
        from graph_repair_monitor import graph_repair_status_check
        self.out_dir.mkdir(parents=True)
        (self.out_dir / "graph_repair_status.json").write_text("NOT JSON", encoding="utf-8")
        r = graph_repair_status_check(self.out_dir)
        self.assertEqual(r["status"], "ERROR")

    def test_check_does_not_modify_output(self):
        from graph_repair_monitor import build_graph_repair_status, graph_repair_status_check
        info = _build_graph_vault(self.tmp)
        build_graph_repair_status(self.out_dir, info["vault"])
        path = self.out_dir / "graph_repair_status.json"
        mtime = path.stat().st_mtime
        graph_repair_status_check(self.out_dir)
        self.assertEqual(path.stat().st_mtime, mtime)


# ---------------------------------------------------------------------------
# TestIdempotency
# ---------------------------------------------------------------------------

class TestIdempotency(unittest.TestCase):
    def test_two_builds_same_health(self):
        from graph_repair_monitor import build_graph_repair_status
        tmp = Path(tempfile.mkdtemp())
        info = _build_graph_vault(tmp)
        out = tmp / "out"
        r1 = build_graph_repair_status(out, info["vault"])
        r2 = build_graph_repair_status(out, info["vault"])
        self.assertEqual(r1["graph_health"], r2["graph_health"])
        self.assertEqual(r1["orphan_count"], r2["orphan_count"])


# ---------------------------------------------------------------------------
# TestConstants
# ---------------------------------------------------------------------------

class TestConstants(unittest.TestCase):
    def test_graph_health_states_complete(self):
        from graph_repair_monitor import GRAPH_HEALTH_STATES
        self.assertEqual(
            set(GRAPH_HEALTH_STATES),
            {"HEALTHY", "WARNING", "HIGH_FRAGMENTATION", "CRITICAL"},
        )

    def test_threshold_keys_present(self):
        from graph_repair_monitor import THRESHOLDS
        for key in ("orphan_ratio_warn", "orphan_ratio_fragmented", "orphan_ratio_critical",
                    "broken_entity_chains_warn", "isolated_frontiers_warn"):
            self.assertIn(key, THRESHOLDS)

    def test_output_dir_under_hermes(self):
        from graph_repair_monitor import GRAPH_REPAIR_DIR, HERMES
        self.assertTrue(str(GRAPH_REPAIR_DIR).startswith(str(HERMES)))

    def test_synthesis_folders_nonempty(self):
        from graph_repair_monitor import SYNTHESIS_FOLDERS
        self.assertGreater(len(SYNTHESIS_FOLDERS), 0)

    def test_four_output_constants_defined(self):
        import graph_repair_monitor as m
        for attr in ("GRAPH_REPAIR_STATUS_JSON", "ORPHAN_CLUSTERS_JSON",
                     "ENTITY_CHAIN_REPORT_JSON", "GOVERNANCE_LINK_GAPS_JSON"):
            self.assertTrue(hasattr(m, attr), f"Missing {attr}")


if __name__ == "__main__":
    unittest.main()
