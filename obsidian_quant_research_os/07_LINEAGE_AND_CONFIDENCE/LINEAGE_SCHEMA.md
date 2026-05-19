# Lineage Schema

## Purpose

Define the minimum source lineage required for governed cognition notes, proposals, contradiction reviews, and replay distillations.

## Lineage Fields

- `lineage_id`: stable identifier for the note or claim lineage.
- `created_at`: timestamp when the lineage record was created.
- `reviewed_at`: timestamp when an operator reviewed it.
- `source_type`: compact_state, dashboard, replay_result, contradiction, proposal, session_handoff.
- `source_path`: vault path or governed Hermes output path.
- `source_anchor`: Obsidian backlink when available.
- `claim_text`: concise claim being tracked.
- `confidence_class`: weak_signal, candidate, provisional, contradictory, fact_candidate.
- `contradiction_links`: links to contradiction records.
- `replay_links`: links to replay intelligence.
- `operator_status`: unreviewed, reviewed, blocked, approved_for_research, rejected.

## Source Lineage Concepts

Every claim must point back to at least one source. Compact-state summaries may route attention but should not be treated as raw evidence.

## Replay Lineage

Replay lineage must include the replay summary, classification status, and whether operator review has occurred.

## Contradiction Lineage

Contradiction lineage must list unresolved contradictions before a claim can advance.

## Operator Review Model

Operator review updates status but does not automatically promote facts. Promotion requires the evidence pipeline described in [[CONFIDENCE_CLASSIFICATION_SYSTEM]].

## Timestamp

Added: 2026-05-19 (Phase 26)
