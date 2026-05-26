# PH67B Source Confidence

## Goal

Create a confidence taxonomy for executable evidence sources using PH67A inventory as read-only design input.

## Current Inventory Baseline

- `source_count`: `8`
- `direct_sources`: `6`
- `partial_sources`: `2`
- `blocked_sources`: `1`
- `top_gap`: `EXECUTABLE_PNL_BLOCKED`

## PH67B Confidence Output

- `direct_count`: `2`
- `strong_count`: `1`
- `partial_count`: `3`
- `proxy_count`: `1`
- `unknown_count`: `1`
- `blocked_count`: `1`
- `top_confidence_gap`: `EXECUTABLE_PNL_BLOCKED`

## Special Focus

- `EXECUTABLE_PNL_BLOCKED`: `BLOCKED`; no executable truth authority.
- `PATH_JOIN_0_77`: `PARTIAL`; source joins and acceptance rules needed.
- `RUNTIME_TRUTH_UNKNOWN`: `PARTIAL`; requirements exist, runtime truth authority does not.
- `MOS_UNKNOWN`: `UNKNOWN`; MOS source definition needed.

## Operator Action

Proceed to PH67C source criteria design. Define minimum fields, allowed future read-only source paths, join keys, canonical status rules, and upgrade criteria for blocked, unknown, and partial sources.

## Safety

- Code changes: `NO`
- Runtime reads: `NO`
- Runtime mutation: `NO`
- Replay execution: `NO`
- Bot run: `NO`
- Executable approval: `NO`
- Truth promotion: `NO`
- Auto unlock: `NO`
- Push: `NO`
