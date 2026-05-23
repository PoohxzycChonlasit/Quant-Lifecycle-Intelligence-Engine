# Duplicate Knowledge Policy

## Status: ACTIVE — Phase 59E

## What Counts as a Near-Duplicate

Two notes are considered near-duplicates if their title token sets have Jaccard similarity ≥ 0.60.

**Tokenization rules:**
- Split on `_`, `-`, and whitespace
- Uppercase all tokens
- Remove tokens with length ≤ 1
- Remove stopwords: MD, NOTE, NOTES, DOC, THE, A, AN, OF, FOR, AND, OR, IN, ON, TO, IS, IT, BY, AT, WITH

**Example:** `INVENTORY_RISK_MODEL` and `INVENTORY_RISK_MODEL_V2` share tokens {INVENTORY, RISK, MODEL}, giving Jaccard = 3/4 = 0.75 → near-duplicate.

## Resolution Hierarchy

1. **Keep the most-linked note** (check `inlinks` count in graph intelligence)
2. **Merge content** into the kept note (manual, operator-only)
3. **Archive the stale note** to `99_ARCHIVE/` with a note in the kept note's frontmatter
4. **Do not delete** — archive only

## Folders Most Likely to Accumulate Duplicates

- `50_EXTERNAL_RESEARCH` — repeated ingestion of similar topics
- `52_NOVEL_SYNTHESIS` — iterative synthesis rounds
- `53_EMERGENT_FRONTIERS` — frontier variants
- `23_COGNITION_MEMORY` — memory trace accumulation

## Escalation

If `compression_state = CRITICAL`, halt all new synthesis ingestion until operator completes a compression pass.
