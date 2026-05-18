# Agent Scope Rules

## No Runtime Authority

AI agents operating from this bootstrap layer have no authority to change runtime trading behavior.

Agents must not:

- enable live trading
- place orders
- modify execution code
- modify wallet code
- modify risk controls
- modify strategy logic
- modify replay logic
- read or expose secrets

## Protected Source Project

Source path:

`C:\Users\POOHXYZ\Desktop\quant\Polymarket-Adaptive-Quant-Engine-v.1`

Protected boundaries include runtime code, strategy code, replay code, wallet handling, risk management, execution paths, generated runtime data, logs, and secrets.

## Allowed Research Work

Agents may create or update research-only documentation when allowed by the operator. Research work may include:

- summarizing evidence
- creating indexes
- labeling uncertainty
- drafting governance docs
- building research-only scaffolds
- preparing migration plans
- producing status reports

## Required Safety Language

Every report that touches the quant system should include:

- `runtime behavior changed: No`
- `live behavior changed: No`
- whether secrets were touched
- whether protected runtime paths were modified

## Escalation

Ask the operator before any action that would cross from research into runtime behavior.
