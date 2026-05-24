# Escalation Guide

## Status: ACTIVE — Phase 59H

## When to Escalate

Escalation means treating a governance issue as a session blocker — stop all research operations and focus on resolution.

| Condition                              | Escalate? | Action                                  |
|----------------------------------------|-----------|-----------------------------------------|
| 1 channel CRITICAL                     | Yes       | Follow that channel's CRITICAL runbook  |
| 2+ channels CRITICAL simultaneously    | Yes       | SIGNAL_MODE + resolve in priority order |
| Executable Reality CRITICAL            | Yes       | SIGNAL_MODE — no new ingestion          |
| CRITICAL persists > 2 checks           | Yes       | Pause all research; deep investigation  |
| CRITICAL after runbook applied         | Yes       | Re-audit; check for new root cause      |
| All channels WARNING or below          | No        | Normal operations with reduced rate     |

## Escalation Thresholds

| Channel           | CRITICAL Threshold                                   |
|-------------------|------------------------------------------------------|
| Decision Memory   | > 5 records needing operator attention               |
| Ontology Pressure | overall_health = CRITICAL                            |
| Compression       | compression_state = CRITICAL                         |
| External Queue    | risk_state = CRITICAL                                |
| Graph Health      | graph_health = CRITICAL or HIGH_FRAGMENTATION        |
| Memory Decay      | overall_health = CRITICAL                            |
| Executable Reality| Any of the above channels CRITICAL                  |

## Escalation Procedure

1. **Identify**: Run `python hermes_worker.py --governance-status` to confirm CRITICAL channels
2. **Stop**: Halt all running research ingestion and bridge synthesis pipelines
3. **Triage**: Order CRITICAL channels by impact (see priority order below)
4. **Execute**: Follow each CRITICAL channel's runbook in RUNBOOKS.md
5. **Verify**: Re-run `--governance-status` after each resolution step
6. **Resume**: Only resume research when Executable Reality = NORMAL or WARNING

## Priority Order for Multi-Channel CRITICAL

When multiple channels are simultaneously CRITICAL, resolve in this order:

1. **External Queue** — halting ingestion prevents the queue from growing further
2. **Compression** — reduces note volume pressure on graph and ontology
3. **Ontology Pressure** — pause bridge generation to stop root cause
4. **Graph Health** — repair structural damage after ingestion is halted
5. **Decision Memory** — clear decision backlog to unblock governance
6. **Memory Decay** — consolidate after the above are resolved

## SIGNAL_MODE Protocol

When Executable Reality is CRITICAL:

- No new discovery runs
- No bridge synthesis
- No external ingestion
- No watchlist polling
- Read-only monitoring only: `--governance-status`, `--compression-status`, `--graph-repair-status`
- Operator resolves CRITICAL channels one at a time
- Exits SIGNAL_MODE only when Executable Reality reaches WARNING or NORMAL

## Recovery Confirmation

Before exiting SIGNAL_MODE, confirm all of the following:

- [ ] All CRITICAL channels resolved to WARNING or NORMAL
- [ ] `--governance-notify` shows 0 CRITICAL channels
- [ ] Executable Reality = WARNING or NORMAL
- [ ] `--operator-action-status` shows 0 critical_actions

## Safety

No automatic escalation. No automatic recovery. All decisions are operator-made.
