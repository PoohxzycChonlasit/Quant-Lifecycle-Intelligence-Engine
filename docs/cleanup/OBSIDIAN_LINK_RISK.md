# Obsidian Link Risk

## Scope

Read-only link risk estimate for future normalization. No links were changed.

## Link Density Signals

Approximate referencing-file counts from text search:

| term | referencing files | risk |
|---|---:|---|
| `50_EXTERNAL_RESEARCH` | 463 | very high |
| `EXECUTABLE` | 68 | high |
| `SESSION_EDGE` | 55 | high |
| `CM-20260525-CA5703` | 34 | very high active-review risk |
| `57_DECISION_MEMORY` | 31 | high |
| `90_MASTER_INDEX` | 28 | high |
| `00_DASHBOARD` | 28 | high |
| `76_CONTRADICTION_MEMORY` | 20 | very high active-state risk |
| `82_SESSION_EDGE_REVIEW` | 17 | very high active-review risk |
| `69_COMPRESSION_EXECUTOR` | 16 | high archive/isolation risk |

About `874` markdown files contain wiki links, absolute source links, vault paths, or docs links. This makes bulk movement risky without automated link validation.

## Dashboard Relink Impact

Dashboard and master surfaces likely need relink review if migration occurs:

- operator dashboard
- master index
- compact state
- contradiction dashboard
- SESSION_EDGE dashboard
- executable dashboard
- executable farming dashboard
- governance summaries
- evidence promotion dashboard

## Index Impact

Folder indexes added during OBS-A reduce navigation risk but increase relink obligations. Any moved folder needs:

- source index update,
- destination index creation,
- old path redirect/index note,
- dashboard relink,
- master index relink where applicable.

## High-Risk Link Areas

| area | reason |
|---|---|
| active SESSION_EDGE notes | `CM-20260525-CA5703` is active and widely referenced. |
| contradiction memory | stateful active/review/resolved paths. |
| executable blocker stack | blocker state and authority semantics must not drift. |
| external research | very high reference count and generated source density. |
| compression/archive | active-metric exclusion depends on path/registry semantics. |
| master/dashboard surfaces | user navigation depends on stable paths. |

## Link Risk Controls

Required before future migration:

1. Build link inventory by source folder.
2. Build exact move manifest.
3. Generate old-path to new-path map.
4. Create redirect/index notes or dashboard references.
5. Validate active contradiction links.
6. Validate active executable blocker links.
7. Validate dashboard and master index links.
8. Validate archived duplicate exclusion semantics.

## Rollback Concept

Rollback must restore:

- original folder paths,
- original index paths,
- dashboard links,
- active review links,
- archive registry semantics,
- git working tree state.

No migration should begin without a clean checkpoint commit and operator-approved rollback plan.

## Safety

Planning only. No link edits, moves, archive actions, runtime access, replay, truth promotion, or push.
