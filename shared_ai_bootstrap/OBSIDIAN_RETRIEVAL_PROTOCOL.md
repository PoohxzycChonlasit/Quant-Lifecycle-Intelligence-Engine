# Obsidian Retrieval Protocol

## Purpose

The Obsidian Research OS is long-term research memory, not runtime authority. Retrieval must be bounded, evidence-aware, and duplicate-resistant.

## Future Vault Path

`C:\Users\POOHXYZ\Desktop\quant\obsidian_quant_research_os`

## Retrieval Order

1. Read the master index when it exists.
2. Read the compact state when it exists.
3. Read only the smallest set of directly relevant notes.
4. Stop when the task can be answered safely.

## Forbidden Retrieval

- Full vault scan without operator approval.
- Reading archived notes before current notes unless the task requires history.
- Treating hypotheses as facts.
- Ignoring contradiction notes.
- Creating a new note before checking for an existing one.

## Evidence Labels

When retrieving notes, preserve their status:

- `FACT`: supported by evidence.
- `HYPOTHESIS`: plausible but unvalidated.
- `NON_EDGE`: observed not to provide an edge.
- `CONTRADICTION`: evidence conflicts with another claim.
- `NEEDS_EVIDENCE`: not yet supported.

## Output Requirements

When summarizing vault context, include:

- Which notes were read.
- Which claims are supported.
- Which claims remain uncertain.
- Which next read would be useful if more context is approved.
