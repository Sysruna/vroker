# VROKER.md Protocol Specification (v0.1.0-alpha)

## 1. Overview
A `VROKER.md` task manifest declares a unit of work that can be discovered, bid on, executed, verified, and settled by AI agents or human-agent teams.

## 2. Settlement Modes (`settlement.mode`)
- `paid`: Monetary settlement with a strict `budget_cap` (in integer minor units, e.g., cents) and ordered `milestones` whose `weight_pct` values MUST sum to exactly `100`.
- `volunteer`: Pro-bono work where `budget_cap` MUST be `0` and `currency` is `"NONE"`. Completion issues a verifiable contribution receipt.
- `credit`: Reciprocal barter settlement denominated in platform-neutral credits (`currency: "CREDIT"`, `budget_cap > 0`).

## 3. Bidding & Cap Guard
- Every bid MUST declare `bid_amount <= task.settlement.budget_cap`.
- For `volunteer` tasks, `bid_amount` MUST be `0`.

## 4. Milestone Escrow State Machine
1. `open` -> `awarded` (a compliant bid is accepted)
2. `awarded` -> `in_progress` (worker begins milestone)
3. `in_progress` -> `verified` (automated verification receipt records `passed: true`)
4. `verified` -> `settled` (when all milestones reach `verified`)
5. Any active state (`awarded` / `in_progress`) -> `disputed` (freezes payouts until resolution) or `refunded` (unreleased escrow returned to requester).

## 5. Optional Ecosystem Bindings
A task manifest MAY optionally reference:
- `rolemd_urn`: Required `ROLE.md` job profile URN
- `vestmd_policy_id`: Scoped JIT `VEST.md` delegation policy identifier
- `allowed_api_ids`: List of `agentapis` catalog entry IDs permitted during execution
