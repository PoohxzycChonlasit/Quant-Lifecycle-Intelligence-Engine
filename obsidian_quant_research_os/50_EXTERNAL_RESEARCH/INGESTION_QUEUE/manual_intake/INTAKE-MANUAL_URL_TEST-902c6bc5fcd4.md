# Manual URL Test

---
title: Manual URL Test
created_at: 2026-05-20T05:35:32.212776+00:00
source_type: X_THREADS
source_registry_status: CANDIDATE_SOURCE
truth_status: unverified
operator_review: required
ingestion_mode: url_draft_no_browsing
source_url: https://example.com/thread
text_source: https://example.com/thread
extraction_status: queued
bridge_status: pending
hype_risk: LOW
---

## Research Signal

(URL queued — no content fetched. Operator must review URL and add notes manually.)

## Hype Filter Result

- risk: LOW
- flags:
  - none

## Source Category Notes

X (Twitter) threads from researchers, traders, or domain experts.

Hype caution for X_THREADS: HIGH — social media contains significant noise and speculation.

## Source Registry Status

- status: CANDIDATE_SOURCE
- Manually supplied. Not yet reviewed. Default for all new sources. Operator review required before any promotion.
- No source becomes TRUSTED automatically.
- TRUSTED_CANDIDATE still requires operator review per signal.

## Governance Safety Note

This note was created by operator-supplied input only. Hermes did not browse the URL, expand any feed, or fetch any remote content. Truth status is UNVERIFIED. Operator review is required before any research use.

## No Autonomous Browsing

Hermes did not fetch, crawl, or read the URL. The URL is stored as a queued
reference only. The operator must manually review any URL content and supply
the relevant text via --external-intake-text if they wish to ingest the content.

## Prohibited Actions

- No autonomous browsing
- No FACT promotion
- No replay execution
- No trading runtime modification
- No secret handling
- No autonomous source expansion
