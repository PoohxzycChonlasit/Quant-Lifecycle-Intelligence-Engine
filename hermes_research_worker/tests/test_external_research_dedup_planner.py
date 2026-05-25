"""
tests/test_external_research_dedup_planner.py — Phase 59F tests.

Test vault structure used across integration tests:

50_EXTERNAL_RESEARCH/
  INGESTION_QUEUE/
    bridge_syntheses/
      BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS-aabbccdd.md  ─┐ cluster A (size 3)
      BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS-11223344.md   │
      BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS-55667788.md  ─┘
      BRIDGE-DISCOVERY-UNIQUE_TOPIC-deadbeef.md               (unique)
      BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS-aabb1100.md
                                                               (near-dup of cluster A)
    discovery_candidates/
      DISCOVERY-GITHUB-P0-AVELLANEDA_STOIKOV-abcd1234.md  ─┐ cluster B (size 2, with URL)
      DISCOVERY-GITHUB-P0-AVELLANEDA_STOIKOV-ef567890.md  ─┘
      DISCOVERY-MOCK-P0-SOLO_TOPIC-12345678.md             (unique)
  YOUTUBE/
    YT-COLDMATH-aaaaaaaa.md  ─┐ cluster C (size 2)
    YT-COLDMATH-bbbbbbbb.md  ─┘
    YT-UNIQUE-cccccccc.md     (unique)

Totals: 11 notes, 3 clusters (sizes 3, 2, 2), 7 dup notes, max=3
Expected risk_state: WARNING (max_cluster=3 >= max_cluster_warn=3)
Expected repeated_ingestion_batches: 1 (cluster A, size 3 >= min_batch_size=3)
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from external_research_dedup_planner import (
    RISK_STATES,
    SOURCE_SUBFOLDERS,
    THRESHOLDS,
    assign_risk_state,
    build_external_dedup_status,
    extract_cluster_key,
    extract_urls_from_content,
    external_compression_review_check,
    external_dedup_status_check,
    external_duplicate_report_check,
    external_ingestion_repeat_check,
    find_near_duplicate_pairs,
    find_topic_clusters,
    find_url_duplicates,
    jaccard_similarity,
    tokenize_title,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def _make_vault(tmp: Path) -> tuple[Path, Path]:
    """Create a minimal test vault. Returns (vault_dir, output_dir)."""
    vault = tmp / "vault"
    ext = vault / "50_EXTERNAL_RESEARCH"

    bridge = ext / "INGESTION_QUEUE" / "bridge_syntheses"
    bridge.mkdir(parents=True)
    disc = ext / "INGESTION_QUEUE" / "discovery_candidates"
    disc.mkdir(parents=True)
    yt = ext / "YOUTUBE"
    yt.mkdir()

    _url_a = "https://github.com/user/avellaneda-stoikov"

    # Cluster A — bridge (size 3)
    for h in ["aabbccdd", "11223344", "55667788"]:
        (bridge / f"BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS-{h}.md").write_text(
            "# test\n", encoding="utf-8"
        )
    # Unique bridge note
    (bridge / "BRIDGE-DISCOVERY-UNIQUE_TOPIC-deadbeef.md").write_text(
        "# test\n", encoding="utf-8"
    )
    # Near-dup of cluster A (different cluster key, same tokens)
    (
        bridge / "BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS-aabb1100.md"
    ).write_text("# test\n", encoding="utf-8")

    # Cluster B — discovery (size 2, both share same Provider URL)
    for h in ["abcd1234", "ef567890"]:
        (disc / f"DISCOVERY-GITHUB-P0-AVELLANEDA_STOIKOV-{h}.md").write_text(
            f"# test\n\n- Provider URL: {_url_a}\n", encoding="utf-8"
        )
    # Unique discovery note
    (disc / "DISCOVERY-MOCK-P0-SOLO_TOPIC-12345678.md").write_text(
        "# test\n", encoding="utf-8"
    )

    # Cluster C — youtube (size 2, both share same URL)
    _url_yt = "https://youtube.com/channel/coldmath"
    for h in ["aaaaaaaa", "bbbbbbbb"]:
        (yt / f"YT-COLDMATH-{h}.md").write_text(
            f"# test\n\n{_url_yt}\n", encoding="utf-8"
        )
    # Unique YouTube note
    (yt / "YT-UNIQUE-cccccccc.md").write_text("# test\n", encoding="utf-8")

    out_dir = tmp / "out"
    return vault, out_dir


# ---------------------------------------------------------------------------
# TestExtractClusterKey
# ---------------------------------------------------------------------------

class TestExtractClusterKey(unittest.TestCase):
    def test_bridge_synthesis_hash_stripped(self):
        stem = "BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS-117e7e156161"
        self.assertEqual(
            extract_cluster_key(stem),
            "BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS",
        )

    def test_discovery_candidate_hash_stripped(self):
        stem = "DISCOVERY-GITHUB-P0-AVELLANEDA_STOIKOV-03890d8bfb"
        self.assertEqual(
            extract_cluster_key(stem),
            "DISCOVERY-GITHUB-P0-AVELLANEDA_STOIKOV",
        )

    def test_youtube_note_hash_stripped(self):
        stem = "YT-COLDMATH-128a3ee9"
        self.assertEqual(extract_cluster_key(stem), "YT-COLDMATH")

    def test_github_note_hash_stripped(self):
        stem = "GH-FEDECACCIA_AVELLANEDA_STOIKOV-2ed2bddf"
        self.assertEqual(
            extract_cluster_key(stem),
            "GH-FEDECACCIA_AVELLANEDA_STOIKOV",
        )

    def test_polymarket_hash_stripped(self):
        stem = "PM-NBA_LA_CLIPPERS_VS_ORLANDO_MAGIC_2023_03_18-2eb2a391"
        self.assertEqual(
            extract_cluster_key(stem),
            "PM-NBA_LA_CLIPPERS_VS_ORLANDO_MAGIC_2023_03_18",
        )

    def test_no_hash_unchanged(self):
        stem = "SOME_NOTE_WITHOUT_HASH"
        self.assertEqual(extract_cluster_key(stem), stem)

    def test_12_char_hex_hash_stripped(self):
        stem = "BRIDGE-DISCOVERY-TOPIC-aabb11223344"
        self.assertEqual(extract_cluster_key(stem), "BRIDGE-DISCOVERY-TOPIC")

    def test_uppercase_hex_stripped(self):
        # case-insensitive
        stem = "BRIDGE-DISCOVERY-TOPIC-AABB1122"
        self.assertEqual(extract_cluster_key(stem), "BRIDGE-DISCOVERY-TOPIC")


# ---------------------------------------------------------------------------
# TestExtractUrlsFromContent
# ---------------------------------------------------------------------------

class TestExtractUrlsFromContent(unittest.TestCase):
    def test_provider_url_line(self):
        content = "- Provider URL: https://github.com/user/repo\n"
        urls = extract_urls_from_content(content)
        self.assertIn("https://github.com/user/repo", urls)

    def test_inline_url(self):
        content = "URL: https://github.com/fedecaccia/avellaneda-stoikov\n"
        urls = extract_urls_from_content(content)
        self.assertIn("https://github.com/fedecaccia/avellaneda-stoikov", urls)

    def test_no_url_empty_list(self):
        content = "# No URLs here\nJust some text.\n"
        self.assertEqual(extract_urls_from_content(content), [])

    def test_multiple_urls_extracted(self):
        content = "https://github.com/a\nhttps://github.com/b\n"
        urls = extract_urls_from_content(content)
        self.assertEqual(len(urls), 2)

    def test_duplicate_url_deduplicated(self):
        content = "https://github.com/a\nhttps://github.com/a\n"
        urls = extract_urls_from_content(content)
        self.assertEqual(len(urls), 1)

    def test_http_and_https(self):
        content = "http://example.com\nhttps://example.org\n"
        urls = extract_urls_from_content(content)
        self.assertEqual(len(urls), 2)


# ---------------------------------------------------------------------------
# TestTokenizeTitle
# ---------------------------------------------------------------------------

class TestTokenizeTitle(unittest.TestCase):
    def test_splits_on_underscore(self):
        tokens = tokenize_title("FRONTIER_CONTINUITY_GAPS")
        self.assertIn("FRONTIER", tokens)
        self.assertIn("CONTINUITY", tokens)
        self.assertIn("GAPS", tokens)

    def test_splits_on_dash(self):
        tokens = tokenize_title("MARKET-MAKING")
        self.assertIn("MARKET", tokens)
        self.assertIn("MAKING", tokens)

    def test_stopwords_removed(self):
        tokens = tokenize_title("DISCOVERY-BRIDGE-GITHUB-P0-MOCK-YT-GH-PM")
        self.assertNotIn("DISCOVERY", tokens)
        self.assertNotIn("BRIDGE", tokens)
        self.assertNotIn("GITHUB", tokens)
        self.assertNotIn("P0", tokens)
        self.assertNotIn("MOCK", tokens)
        self.assertNotIn("YT", tokens)
        self.assertNotIn("GH", tokens)
        self.assertNotIn("PM", tokens)

    def test_single_char_tokens_removed(self):
        tokens = tokenize_title("A-B-INVENTORY")
        self.assertNotIn("A", tokens)
        self.assertNotIn("B", tokens)
        self.assertIn("INVENTORY", tokens)

    def test_returns_frozenset(self):
        self.assertIsInstance(tokenize_title("SOME_STEM"), frozenset)


# ---------------------------------------------------------------------------
# TestJaccardSimilarity
# ---------------------------------------------------------------------------

class TestJaccardSimilarity(unittest.TestCase):
    def test_identical_sets(self):
        a = frozenset({"FRONTIER", "CONTINUITY", "GAPS"})
        self.assertAlmostEqual(jaccard_similarity(a, a), 1.0)

    def test_disjoint_sets(self):
        a = frozenset({"ALPHA", "BETA"})
        b = frozenset({"GAMMA", "DELTA"})
        self.assertAlmostEqual(jaccard_similarity(a, b), 0.0)

    def test_partial_overlap(self):
        a = frozenset({"AVELLANEDA", "STOIKOV", "ALGO"})
        b = frozenset({"AVELLANEDA", "STOIKOV", "REVIEW"})
        self.assertAlmostEqual(jaccard_similarity(a, b), 2 / 4)

    def test_empty_both(self):
        self.assertAlmostEqual(jaccard_similarity(frozenset(), frozenset()), 1.0)

    def test_one_empty(self):
        a = frozenset({"ALPHA"})
        self.assertAlmostEqual(jaccard_similarity(a, frozenset()), 0.0)


# ---------------------------------------------------------------------------
# TestAssignRiskState
# ---------------------------------------------------------------------------

class TestAssignRiskState(unittest.TestCase):
    def test_all_below_warn_is_normal(self):
        self.assertEqual(assign_risk_state(0, 0, 0), "NORMAL")

    def test_cluster_count_warn(self):
        warn = int(THRESHOLDS["cluster_warn"])
        self.assertEqual(assign_risk_state(warn, 0, 0), "WARNING")

    def test_dup_note_warn(self):
        warn = int(THRESHOLDS["dup_note_warn"])
        self.assertEqual(assign_risk_state(0, warn, 0), "WARNING")

    def test_max_cluster_warn(self):
        warn = int(THRESHOLDS["max_cluster_warn"])
        self.assertEqual(assign_risk_state(0, 0, warn), "WARNING")

    def test_cluster_count_high(self):
        high = int(THRESHOLDS["cluster_high"])
        self.assertEqual(assign_risk_state(high, 0, 0), "HIGH")

    def test_cluster_count_critical(self):
        crit = int(THRESHOLDS["cluster_critical"])
        self.assertEqual(assign_risk_state(crit, 0, 0), "CRITICAL")

    def test_max_cluster_critical(self):
        crit = int(THRESHOLDS["max_cluster_critical"])
        self.assertEqual(assign_risk_state(0, 0, crit), "CRITICAL")

    def test_worst_case_wins(self):
        # cluster_count=warn, max_cluster=critical → CRITICAL
        warn = int(THRESHOLDS["cluster_warn"])
        crit = int(THRESHOLDS["max_cluster_critical"])
        self.assertEqual(assign_risk_state(warn, 0, crit), "CRITICAL")

    def test_just_below_cluster_warn_is_normal(self):
        # cluster_count just below warn; dup_notes and max_cluster also below their thresholds
        cluster_just_below = int(THRESHOLDS["cluster_warn"]) - 1  # 4
        max_just_below = int(THRESHOLDS["max_cluster_warn"]) - 1   # 2
        self.assertEqual(assign_risk_state(cluster_just_below, 0, max_just_below), "NORMAL")


# ---------------------------------------------------------------------------
# TestFindTopicClusters
# ---------------------------------------------------------------------------

class TestFindTopicClusters(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_missing_folder_returns_empty(self):
        result = find_topic_clusters(self.tmp / "nonexistent", "bridge")
        self.assertEqual(result, [])

    def test_all_unique_returns_empty(self):
        folder = self.tmp / "unique"
        folder.mkdir()
        (folder / "NOTE-ALPHA-aabbccdd.md").write_text("")
        (folder / "NOTE-BETA-11223344.md").write_text("")
        self.assertEqual(find_topic_clusters(folder, "bridge"), [])

    def test_three_same_key_one_cluster(self):
        folder = self.tmp / "bridge"
        folder.mkdir()
        for h in ["aabbccdd", "11223344", "55667788"]:
            (folder / f"BRIDGE-TOPIC-{h}.md").write_text("")
        (folder / "BRIDGE-OTHER-deadbeef.md").write_text("")
        clusters = find_topic_clusters(folder, "bridge")
        self.assertEqual(len(clusters), 1)
        self.assertEqual(clusters[0]["cluster_key"], "BRIDGE-TOPIC")
        self.assertEqual(clusters[0]["size"], 3)

    def test_cluster_has_required_fields(self):
        folder = self.tmp / "disc"
        folder.mkdir()
        for h in ["abcd1234", "ef567890"]:
            (folder / f"DISC-KEY-{h}.md").write_text("")
        clusters = find_topic_clusters(folder, "discovery")
        c = clusters[0]
        for field in ("cluster_key", "size", "notes", "source_type", "folder", "priority"):
            self.assertIn(field, c)

    def test_source_type_preserved(self):
        folder = self.tmp / "yt"
        folder.mkdir()
        for h in ["aaaaaaaa", "bbbbbbbb"]:
            (folder / f"YT-COLDMATH-{h}.md").write_text("")
        clusters = find_topic_clusters(folder, "youtube")
        self.assertEqual(clusters[0]["source_type"], "youtube")

    def test_sorted_by_size_descending(self):
        folder = self.tmp / "mixed"
        folder.mkdir()
        # cluster X: size 3
        for h in ["aabb0001", "aabb0002", "aabb0003"]:
            (folder / f"KEY-X-{h}.md").write_text("")
        # cluster Y: size 2
        for h in ["ccdd0001", "ccdd0002"]:
            (folder / f"KEY-Y-{h}.md").write_text("")
        clusters = find_topic_clusters(folder, "bridge")
        self.assertEqual(clusters[0]["size"], 3)
        self.assertEqual(clusters[1]["size"], 2)

    def test_singleton_excluded(self):
        folder = self.tmp / "single"
        folder.mkdir()
        (folder / "SOLO-NOTE-aabbccdd.md").write_text("")
        self.assertEqual(find_topic_clusters(folder, "bridge"), [])

    def test_notes_list_sorted(self):
        folder = self.tmp / "notes"
        folder.mkdir()
        for h in ["cccc1234", "aaaa5678", "bbbb9012"]:
            (folder / f"KEY-{h}.md").write_text("")
        clusters = find_topic_clusters(folder, "discovery")
        notes = clusters[0]["notes"]
        self.assertEqual(notes, sorted(notes))


# ---------------------------------------------------------------------------
# TestFindUrlDuplicates
# ---------------------------------------------------------------------------

class TestFindUrlDuplicates(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _ext_dir(self) -> Path:
        ext = self.tmp / "vault" / "50_EXTERNAL_RESEARCH"
        (ext / "INGESTION_QUEUE" / "discovery_candidates").mkdir(parents=True)
        (ext / "GITHUB").mkdir(parents=True)
        return ext

    def test_no_urls_returns_empty(self):
        ext = self._ext_dir()
        (ext / "GITHUB" / "GH-REPO-aabbccdd.md").write_text("# no url\n")
        result = find_url_duplicates(ext)
        self.assertEqual(result, [])

    def test_same_url_two_notes_detected(self):
        ext = self._ext_dir()
        url = "https://github.com/user/avellaneda-stoikov"
        (ext / "INGESTION_QUEUE" / "discovery_candidates" / "DISC-A-abcd1234.md").write_text(
            f"- Provider URL: {url}\n"
        )
        (ext / "INGESTION_QUEUE" / "discovery_candidates" / "DISC-B-ef567890.md").write_text(
            f"- Provider URL: {url}\n"
        )
        result = find_url_duplicates(ext)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["url"], url)
        self.assertEqual(result[0]["size"], 2)

    def test_cross_folder_url_dedup(self):
        ext = self._ext_dir()
        url = "https://github.com/user/repo"
        # same URL in discovery_candidates and GITHUB
        (ext / "INGESTION_QUEUE" / "discovery_candidates" / "DISC-aabbccdd.md").write_text(
            f"Provider URL: {url}\n"
        )
        (ext / "GITHUB" / "GH-REPO-11223344.md").write_text(f"- URL: {url}\n")
        result = find_url_duplicates(ext)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["size"], 2)

    def test_different_urls_no_dup(self):
        ext = self._ext_dir()
        (ext / "GITHUB" / "GH-A-aabbccdd.md").write_text(
            "URL: https://github.com/user/a\n"
        )
        (ext / "GITHUB" / "GH-B-11223344.md").write_text(
            "URL: https://github.com/user/b\n"
        )
        result = find_url_duplicates(ext)
        self.assertEqual(result, [])

    def test_result_sorted_by_size_descending(self):
        ext = self._ext_dir()
        url1 = "https://github.com/user/popular"
        url2 = "https://github.com/user/less"
        for h in ["aa001122", "bb334455", "cc667788"]:
            (ext / "GITHUB" / f"GH-POP-{h}.md").write_text(f"URL: {url1}\n")
        for h in ["dd001122", "ee334455"]:
            (ext / "GITHUB" / f"GH-LESS-{h}.md").write_text(f"URL: {url2}\n")
        result = find_url_duplicates(ext)
        self.assertGreaterEqual(result[0]["size"], result[-1]["size"])


# ---------------------------------------------------------------------------
# TestFindNearDuplicatePairs
# ---------------------------------------------------------------------------

class TestFindNearDuplicatePairs(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _make_folder(self, notes: list[str]) -> Path:
        folder = self.tmp / "folder"
        folder.mkdir(exist_ok=True)
        for stem in notes:
            (folder / f"{stem}.md").write_text("")
        return folder

    def test_missing_folder_returns_empty(self):
        result = find_near_duplicate_pairs(self.tmp / "nonexistent", "github")
        self.assertEqual(result, [])

    def test_same_cluster_key_not_paired(self):
        # Two notes with the SAME cluster key should NOT appear as near-dup pair
        folder = self._make_folder([
            "GH-AVELLANEDA_STOIKOV_ALGO-aabb1234",
            "GH-AVELLANEDA_STOIKOV_ALGO-ccdd5678",
        ])
        result = find_near_duplicate_pairs(folder, "github")
        self.assertEqual(result, [])

    def test_different_cluster_keys_high_similarity_detected(self):
        # AVELLANEDA_STOIKOV_ALGO vs AVELLANEDA_STOIKOV_ALGO_REVIEW
        # tokens: {AVELLANEDA, STOIKOV, ALGO} vs {AVELLANEDA, STOIKOV, ALGO, REVIEW}
        # Jaccard = 3/4 = 0.75
        folder = self._make_folder([
            "GH-AVELLANEDA_STOIKOV_ALGO-aabb1234",
            "GH-AVELLANEDA_STOIKOV_ALGO_REVIEW-ccdd5678",
        ])
        result = find_near_duplicate_pairs(folder, "github")
        self.assertEqual(len(result), 1)
        self.assertAlmostEqual(result[0]["similarity"], 0.75)

    def test_bridge_near_dup_detected(self):
        # FRONTIER_CONTINUITY_GAPS vs DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS
        # After removing stopwords BRIDGE,DISCOVERY: both → {FRONTIER, CONTINUITY, GAPS}
        # Jaccard = 1.0
        folder = self._make_folder([
            "BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS-aabbccdd",
            "BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS-11223344",
        ])
        result = find_near_duplicate_pairs(folder, "bridge")
        self.assertEqual(len(result), 1)
        self.assertAlmostEqual(result[0]["similarity"], 1.0)

    def test_disjoint_topics_no_pair(self):
        folder = self._make_folder([
            "GH-INVENTORY_MANAGEMENT_SYSTEM-aabbccdd",
            "GH-POLYMARKET_PREDICTION_BOT-11223344",
        ])
        result = find_near_duplicate_pairs(folder, "github")
        self.assertEqual(result, [])

    def test_pair_has_required_fields(self):
        folder = self._make_folder([
            "GH-AVELLANEDA_STOIKOV_ALGO-aabb1234",
            "GH-AVELLANEDA_STOIKOV_ALGO_REVIEW-ccdd5678",
        ])
        result = find_near_duplicate_pairs(folder, "github")
        pair = result[0]
        for field in ("note_a", "note_b", "similarity", "source_type", "folder"):
            self.assertIn(field, pair)

    def test_sorted_by_similarity_descending(self):
        # Note A ~ Note B at 1.0, Note A ~ Note C at 0.75
        folder = self._make_folder([
            "GH-ALPHA_BETA_GAMMA-aabb1234",
            "GH-ALPHA_BETA_GAMMA_REVIEW-ccdd5678",  # Jaccard with above = 0.75
            "GH-ALPHA_BETA_GAMMA_COPY-eeff9012",    # same tokens as REVIEW = 1.0 with REVIEW
        ])
        result = find_near_duplicate_pairs(folder, "github")
        if len(result) >= 2:
            self.assertGreaterEqual(result[0]["similarity"], result[1]["similarity"])

    def test_max_pairs_capping(self):
        # Create many near-duplicate notes to verify cap
        folder = self.tmp / "large"
        folder.mkdir()
        # 5 pairs of near-dups from different cluster keys
        for i in range(5):
            h1 = f"aabb{i:04d}"
            h2 = f"ccdd{i:04d}"
            (folder / f"GH-INVENTORY_MANAGEMENT_ALGO_{i}-{h1}.md").write_text("")
            (folder / f"GH-INVENTORY_MANAGEMENT_ALGO_{i}_REVIEW-{h2}.md").write_text("")
        result = find_near_duplicate_pairs(folder, "github", max_pairs=3)
        self.assertLessEqual(len(result), 3)


# ---------------------------------------------------------------------------
# TestBuildExternalDedupStatus
# ---------------------------------------------------------------------------

class TestBuildExternalDedupStatus(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.vault, self.out_dir = _make_vault(self.tmp)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _build(self) -> dict:
        return build_external_dedup_status(
            output_dir=self.out_dir, vault_dir=self.vault
        )

    def test_returns_dict(self):
        self.assertIsInstance(self._build(), dict)

    def test_risk_state_valid(self):
        result = self._build()
        self.assertIn(result["risk_state"], RISK_STATES)

    def test_risk_state_warning(self):
        # max_cluster=3 >= max_cluster_warn=3 → WARNING
        result = self._build()
        self.assertEqual(result["risk_state"], "WARNING")

    def test_cluster_count_correct(self):
        # 3 clusters (bridge A, discovery B, youtube C)
        result = self._build()
        self.assertEqual(result["cluster_count"], 3)

    def test_dup_note_count_correct(self):
        # cluster A=3, B=2, C=2 → 7
        result = self._build()
        self.assertEqual(result["dup_note_count"], 7)

    def test_max_cluster_size_correct(self):
        result = self._build()
        self.assertEqual(result["max_cluster_size"], 3)

    def test_total_notes_scanned(self):
        # bridge=5, discovery=3, youtube=3 → 11
        result = self._build()
        self.assertEqual(result["total_notes_scanned"], 11)

    def test_repeated_batch_count(self):
        # cluster A size=3 >= min_batch_size=3 → 1 batch
        result = self._build()
        self.assertEqual(result["repeated_ingestion_batch_count"], 1)

    def test_url_duplicate_count_gte_1(self):
        # discovery notes share URL, YT notes share URL → at least 2 groups
        result = self._build()
        self.assertGreaterEqual(result["url_duplicate_count"], 1)

    def test_four_json_files_written(self):
        self._build()
        for fname in [
            "external_dedup_status.json",
            "external_duplicate_clusters.json",
            "external_compression_review_queue.json",
            "external_repeated_ingestion_report.json",
        ]:
            self.assertTrue((self.out_dir / fname).exists(), fname)

    def test_safety_block_all_false(self):
        result = self._build()
        safety = result["safety"]
        for key, val in safety.items():
            self.assertFalse(val, f"safety.{key} should be False")

    def test_dup_note_ratio_in_range(self):
        result = self._build()
        self.assertGreaterEqual(result["dup_note_ratio"], 0.0)
        self.assertLessEqual(result["dup_note_ratio"], 1.0)

    def test_idempotent(self):
        r1 = self._build()
        r2 = self._build()
        self.assertEqual(r1["cluster_count"], r2["cluster_count"])
        self.assertEqual(r1["risk_state"], r2["risk_state"])

    def test_near_dup_pairs_detected(self):
        # bridge folder has FRONTIER_CONTINUITY_GAPS and DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS
        # → at least 1 near-dup pair
        result = self._build()
        self.assertGreaterEqual(result["near_duplicate_pair_count"], 1)

    def test_empty_vault_no_crash(self):
        vault2 = self.tmp / "empty_vault"
        (vault2 / "50_EXTERNAL_RESEARCH").mkdir(parents=True)
        out2 = self.tmp / "empty_out"
        result = build_external_dedup_status(output_dir=out2, vault_dir=vault2)
        self.assertEqual(result["cluster_count"], 0)
        self.assertEqual(result["risk_state"], "NORMAL")


# ---------------------------------------------------------------------------
# TestReadOnlyChecks
# ---------------------------------------------------------------------------

class TestReadOnlyChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.vault, self.out_dir = _make_vault(self.tmp)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_dedup_status_not_run_before_build(self):
        fresh = self.tmp / "fresh_out"
        result = external_dedup_status_check(output_dir=fresh)
        self.assertEqual(result["status"], "NOT_RUN")

    def test_duplicate_report_not_run_before_build(self):
        fresh = self.tmp / "fresh_out"
        result = external_duplicate_report_check(output_dir=fresh)
        self.assertEqual(result["status"], "NOT_RUN")

    def test_review_check_not_run_before_build(self):
        fresh = self.tmp / "fresh_out"
        result = external_compression_review_check(output_dir=fresh)
        self.assertEqual(result["status"], "NOT_RUN")

    def test_ingestion_repeat_not_run_before_build(self):
        fresh = self.tmp / "fresh_out"
        result = external_ingestion_repeat_check(output_dir=fresh)
        self.assertEqual(result["status"], "NOT_RUN")

    def test_all_checks_ready_after_build(self):
        build_external_dedup_status(output_dir=self.out_dir, vault_dir=self.vault)
        self.assertEqual(
            external_dedup_status_check(output_dir=self.out_dir)["status"], "READY"
        )
        self.assertEqual(
            external_duplicate_report_check(output_dir=self.out_dir)["status"], "READY"
        )
        self.assertEqual(
            external_compression_review_check(output_dir=self.out_dir)["status"], "READY"
        )
        self.assertEqual(
            external_ingestion_repeat_check(output_dir=self.out_dir)["status"], "READY"
        )

    def test_dedup_status_check_returns_risk_state(self):
        build_external_dedup_status(output_dir=self.out_dir, vault_dir=self.vault)
        result = external_dedup_status_check(output_dir=self.out_dir)
        self.assertIn(result["risk_state"], RISK_STATES)

    def test_duplicate_report_check_returns_cluster_count(self):
        build_external_dedup_status(output_dir=self.out_dir, vault_dir=self.vault)
        result = external_duplicate_report_check(output_dir=self.out_dir)
        self.assertEqual(result["cluster_count"], 3)

    def test_review_check_returns_review_count(self):
        build_external_dedup_status(output_dir=self.out_dir, vault_dir=self.vault)
        result = external_compression_review_check(output_dir=self.out_dir)
        self.assertEqual(result["review_count"], 3)

    def test_ingestion_repeat_check_returns_batch_count(self):
        build_external_dedup_status(output_dir=self.out_dir, vault_dir=self.vault)
        result = external_ingestion_repeat_check(output_dir=self.out_dir)
        self.assertEqual(result["repeated_batch_count"], 1)

    def test_error_on_corrupt_json(self):
        self.out_dir.mkdir(parents=True, exist_ok=True)
        (self.out_dir / "external_dedup_status.json").write_text(
            "{bad json", encoding="utf-8"
        )
        result = external_dedup_status_check(output_dir=self.out_dir)
        self.assertEqual(result["status"], "ERROR")

    def test_checks_do_not_modify_output(self):
        build_external_dedup_status(output_dir=self.out_dir, vault_dir=self.vault)
        path = self.out_dir / "external_dedup_status.json"
        mtime_before = path.stat().st_mtime
        external_dedup_status_check(output_dir=self.out_dir)
        self.assertEqual(path.stat().st_mtime, mtime_before)


# ---------------------------------------------------------------------------
# TestConstants
# ---------------------------------------------------------------------------

class TestConstants(unittest.TestCase):
    def test_risk_states_order(self):
        self.assertEqual(RISK_STATES, ("NORMAL", "WARNING", "HIGH", "CRITICAL"))

    def test_risk_states_four_members(self):
        self.assertEqual(len(RISK_STATES), 4)

    def test_thresholds_has_required_keys(self):
        required = {
            "cluster_warn", "cluster_high", "cluster_critical",
            "dup_note_warn", "dup_note_high", "dup_note_critical",
            "max_cluster_warn", "max_cluster_high", "max_cluster_critical",
            "repeated_batch_min_size",
        }
        self.assertTrue(required.issubset(set(THRESHOLDS.keys())))

    def test_source_subfolders_has_expected_entries(self):
        folder_rels = [f for f, _ in SOURCE_SUBFOLDERS]
        self.assertIn("INGESTION_QUEUE/bridge_syntheses", folder_rels)
        self.assertIn("INGESTION_QUEUE/discovery_candidates", folder_rels)
        self.assertIn("YOUTUBE", folder_rels)
        self.assertIn("GITHUB", folder_rels)

    def test_thresholds_ascending(self):
        # warn < high < critical for each dimension
        for dim in ("cluster", "dup_note", "max_cluster"):
            self.assertLess(THRESHOLDS[f"{dim}_warn"], THRESHOLDS[f"{dim}_high"])
            self.assertLess(THRESHOLDS[f"{dim}_high"], THRESHOLDS[f"{dim}_critical"])


class TestRegistryAwareActiveMetrics(unittest.TestCase):
    def test_registered_duplicate_cluster_is_raw_only_and_active_risk_normal(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            vault = tmp / "vault"
            bridge = vault / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "bridge_syntheses"
            bridge.mkdir(parents=True)
            notes = [
                "BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS-aabbccdd.md",
                "BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS-11223344.md",
                "BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS-55667788.md",
            ]
            for name in notes:
                (bridge / name).write_text("# duplicate\n", encoding="utf-8")

            outputs = tmp / "outputs"
            reg_dir = outputs / "secondary_memory_debt_reducer"
            reg_dir.mkdir(parents=True)
            reg_dir.joinpath("secondary_reduction_registry.json").write_text(json.dumps({
                f"50_EXTERNAL_RESEARCH\\INGESTION_QUEUE\\bridge_syntheses\\{name}": {
                    "source_path": f"50_EXTERNAL_RESEARCH\\INGESTION_QUEUE\\bridge_syntheses\\{name}"
                }
                for name in notes
            }), encoding="utf-8")

            status = build_external_dedup_status(output_dir=outputs / "external_compression", vault_dir=vault)
            self.assertEqual(status["raw_note_count"], 3)
            self.assertEqual(status["isolated_note_count"], 3)
            self.assertEqual(status["active_note_count"], 0)
            self.assertEqual(status["raw_duplicate_count"], 3)
            self.assertEqual(status["dup_note_count"], 0)
            self.assertEqual(status["risk_state"], "NORMAL")


if __name__ == "__main__":
    unittest.main()
