# Probe Safety Rules

Scope: safety rules for future read-only SESSION_EDGE evidence probes.

## Hard Prohibitions

| Action | Status |
|---|---|
| Runtime repo mutation | FORBIDDEN |
| Runtime log mutation | FORBIDDEN |
| Replay execution | FORBIDDEN |
| Bot execution | FORBIDDEN |
| Runtime output generation | FORBIDDEN |
| Risk/live setting change | FORBIDDEN |
| Contradiction resolution | FORBIDDEN |
| Truth promotion | FORBIDDEN |
| Commit or push | FORBIDDEN unless a later explicit task asks for it |

## Read Rules

1. Read only operator-approved paths.
2. Prefer existing audit docs before runtime source files.
3. If runtime JSONL inspection is later approved, inspect only the named date/window.
4. Do not write derived outputs into the runtime repo.
5. Store all probe outputs under `docs/phase64_runtime_mapping/`.
6. Preserve uncertainty labels: `PARTIAL`, `DERIVED`, `UNKNOWN`, `N/A`.

## Probe-Specific Rules

| Probe | Safety rule |
|---|---|
| `executable_pnl` | Never count dust rows as executable PnL; require operator-approved MOS. |
| `loss_cluster` | Never present derived cluster labels as raw runtime fields. |
| `regime` | Never replace runtime `UNKNOWN` with audit-derived labels; keep source type visible. |

## Acceptance Safety Checklist

Before any future probe result is accepted:

- Source paths were approved.
- Read scope stayed within approved paths/window.
- No replay or bot command was run.
- No runtime file was created, edited, moved, or deleted.
- Output was written only in Hermes docs.
- No contradiction state changed.
- No truth-promotion language was used.

## Current Gate State

The current state is planning-only. Runtime source inspection remains blocked until a future operator approval names the probe, paths, and window.
