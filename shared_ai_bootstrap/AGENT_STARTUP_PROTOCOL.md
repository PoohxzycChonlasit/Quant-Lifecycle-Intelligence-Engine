# Agent Startup Protocol

## Purpose

This protocol keeps AI agents from fragmenting context, over-reading the workspace, or accidentally treating research memory as runtime authority.

## Startup Sequence

1. Confirm the working directory is under `C:\Users\POOHXYZ\Desktop\quant`.
2. Read `shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md`.
3. Read `PROJECT_DISCOVERY_REPORT.md`.
4. Identify the exact task scope and allowed write targets.
5. Check whether the task touches protected runtime boundaries.
6. If the task is ambiguous, ask before acting.

## Required Boundary Check

Before any write, state the intended write target and confirm it is outside protected runtime surfaces unless the operator explicitly authorizes otherwise.

Protected surfaces include:

- `Polymarket-Adaptive-Quant-Engine-v.1\polymarket`
- `Polymarket-Adaptive-Quant-Engine-v.1\hft`
- `Polymarket-Adaptive-Quant-Engine-v.1\crypto_scalper`
- `Polymarket-Adaptive-Quant-Engine-v.1\config`
- `Polymarket-Adaptive-Quant-Engine-v.1\runtime`
- `Polymarket-Adaptive-Quant-Engine-v.1\logs`
- wallet, risk, execution, strategy, replay, and live-runner files
- `.env`, key files, token files, and secret-like files

## Startup Output

An agent should be able to answer:

- What files were read?
- What files may be written?
- What files must not be touched?
- What uncertainty remains?
- What evidence supports the next action?

## Stop Conditions

Stop and ask the operator when:

- A task requires more context than the budget allows.
- A task implies live trading or execution behavior.
- A task requires secrets, wallets, private keys, tokens, or `.env` contents.
- A task asks to promote a hypothesis into a fact without evidence.
- A task would create a duplicate note instead of updating or linking an existing note.
