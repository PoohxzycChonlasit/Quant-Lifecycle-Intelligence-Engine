# Source Cluster Policy

## Status: ACTIVE — Phase 59F

## What Is a Source Cluster

A **source cluster** is a group of notes that all represent the same external source (same URL, same channel, same repository, or same prediction market). They exist because the ingestion system can create multiple notes per source across discovery cycles.

## Per-Source-Type Cluster Rules

### Bridge Syntheses (`INGESTION_QUEUE/bridge_syntheses/`)
- Cluster key: `BRIDGE-DISCOVERY-{TOPIC_KEY}` (hash stripped)
- High cluster counts here are the main compression signal
- Escalating nesting (`BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_...`) is an ingestion loop artifact — all variants of the same base topic form a super-cluster

### Discovery Candidates (`INGESTION_QUEUE/discovery_candidates/`)
- Cluster key: `DISCOVERY-{PROVIDER}-{PRIORITY}-{TOPIC}` (hash stripped)
- Same topic from different providers (GITHUB vs MOCK) is a cross-provider duplicate — review the real provider note and archive the MOCK
- Clusters of size ≥ 3 in discovery candidates represent repeated ingestion runs

### YouTube (`YOUTUBE/`)
- Cluster key: `YT-{CHANNEL_HANDLE}` (hash stripped)
- Multiple notes per channel = same channel discovered multiple times
- Keep the most recent; archive the rest

### GitHub (`GITHUB/`)
- Cluster key: `GH-{REPO_NAME}` (hash stripped)
- Same repo ingested multiple times → URL duplicate check confirms

### X / Twitter (`X_THREADS/`)
- Cluster key: `X-{HANDLE}` (hash stripped)

### Polymarket (`POLYMARKET/`)
- Cluster key: `PM-{MARKET_TITLE}` (hash stripped)
- Usually unique — clusters here indicate a market was ingested across multiple discovery runs

## URL-Based Cross-Source Dedup

The URL deduplication check finds notes across ALL source types sharing the same URL. A GitHub URL appearing in both `GITHUB/` and `INGESTION_QUEUE/discovery_candidates/` signals that the same repository was ingested through two paths — keep the `GITHUB/` note (curated), archive the discovery candidate.
