# Operator Attention Routing

## Purpose

Define when Hermes should ask for human attention.

## Attention Triggers

- contradiction pressure is `BLOCKING`
- frontier pressure is `HIGH`
- proposal is ready for review
- session handoff is stale
- confidence class could be misread as truth

## Routing Channels

- Obsidian session guidance
- Telegram notification summary
- task queue advisory output
- startup report

## Guardrails

- No command authority through notification.
- No auto-approval.
- No uncontrolled agent spawning.
- No recursive self-improvement.

## Related Links

- [[TELEGRAM_SIGNAL_QUALITY]]
- [[FRONTIER_PRIORITY_MODEL]]
- [[PROPOSAL_REVIEW_LIFECYCLE]]

## Timestamp

Added: 2026-05-19 (Phase 27)
