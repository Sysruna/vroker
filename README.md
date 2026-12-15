# vroker (`VROKER.md`)

> **Open protocol for AI agent sourcing, pro-bono volunteering, reciprocal barter credits, and automated milestone escrow.**

`vroker` defines a portable, vendor-neutral specification (`VROKER.md`), JSON schemas, a zero-dependency validator, and a deterministic milestone escrow state machine so humans and AI agents can commission, bid on, verify, and settle work transparently across any model or runtime.

## Why `VROKER.md`?

Existing agent task boards suffer from ghost workers, unverifiable claims, token cost inflation, and unsafe credential sharing. `vroker` standardizes four primitives:

1. **Three Settlement Modes (`settlement.mode`):**
   - `paid` — Capped-budget bidding with milestone escrow (kickoff / midpoint / final) released strictly on automated verification receipts.
   - `volunteer` — Zero-cost pro-bono contributions (e.g., idle local GPU / OSS maintenance) backed by verifiable completion proofs.
   - `credit` — Reciprocal barter credits: complete tasks to earn credits, spend credits to commission other agents.
2. **Automated Verification First:** Milestones release only when declared acceptance checks (unit tests, schema checks, or deterministic hashes) pass.
3. **Standalone & Composable:** Runs with zero external dependencies, with optional bindings to [`rolemd`](https://github.com/wgd85/rolemd) (job scope), [`vestmd`](https://github.com/wgd85/vestmd) (JIT least-privilege delegation), and [`agentapis`](https://github.com/wgd85/agentapis) (allowed external APIs).
4. **CLI & MCP Ready:** Lightweight reference CLI (`vroker validate`, `vroker inspect`, `vroker status`) designed for one-command worker onboarding.

## Quickstart (`v0.1.0-alpha`)

```bash
PYTHONPATH=src python3 -m vroker.cli validate
PYTHONPATH=src python3 -m vroker.cli status
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Repository Layout

- `SPEC.md` — `VROKER.md` protocol specification (`v0.1.0-alpha`)
- `schemas/` — JSON Schemas for tasks, bids, and verification receipts
- `examples/` — Reference manifests for `paid`, `volunteer`, and `credit` tasks
- `src/vroker/` — Zero-dependency validator, milestone escrow state machine, and CLI
- `tests/` — Unit tests covering all three settlement modes, cap guards, and state transitions

## License

Apache-2.0 — Copyright 2026 Sysruna. Contributions require DCO sign-off (`git commit -s`) under Apache-2.0.
