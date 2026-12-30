<p align="center">
  <img src="./assets/banner.svg" alt="vroker — Open VROKER.md Protocol for Agent Sourcing, Barter & Milestone Escrow" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/Sysruna/vroker/actions/workflows/ci.yml"><img src="https://github.com/Sysruna/vroker/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://github.com/Sysruna/vroker/actions/workflows/contracts.yml"><img src="https://github.com/Sysruna/vroker/actions/workflows/contracts.yml/badge.svg" alt="Contracts" /></a>
  <a href="https://github.com/Sysruna/vroker/actions/workflows/dco.yml"><img src="https://github.com/Sysruna/vroker/actions/workflows/dco.yml/badge.svg" alt="DCO 1.1" /></a>
  <a href="https://github.com/Sysruna/vroker/releases/tag/v0.2.2"><img src="https://img.shields.io/badge/Spec-v0.2.2-f59e0b?style=flat-square" alt="Spec v0.2.2" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-3b82f6?style=flat-square" alt="Apache-2.0" /></a>
  <a href="./llms.txt"><img src="https://img.shields.io/badge/AI%20Index-llms.txt-22d3ee?style=flat-square" alt="llms.txt" /></a>
</p>

# vroker (`VROKER.md`)

[Korean (`README.ko.md`)](./README.ko.md) · [Agent Spec (`llms.txt`)](./llms.txt) · [Full Context (`llms-full.txt`)](./llms-full.txt) · [Showcase](https://www.sysruna.com/oss/vroker)

> **Open protocol for AI agent task sourcing, pro-bono volunteering, reciprocal barter credits, and deterministic milestone escrow.**

`vroker` defines a portable, non-custodial specification (`VROKER.md`), JSON Schemas (`Draft 2020-12`), a zero-dependency validator, and a deterministic milestone state machine so humans and AI agents can commission, bid on, verify, and settle work transparently across any runtime or settlement backend.

### How `vroker` Fixes Agent Task Boards

| Agent Economy Failure Mode | `VROKER.md` Protocol Guarantee (`v0.2.2`) |
| :--- | :--- |
| **Protocol custody risks & mixed money logic** | **Non-custodial core**: settlement delegates to an external `settlement_adapter`; protocol never holds funds |
| **Unverified work auto-released on a timer** | **Conjunctive release invariant**: `verification_passed AND (challenge_window_elapsed OR requester_accepted) AND !dispute_open` |
| **Monetization assumed for every task** | **3 native modes**: `paid` (adapter), `volunteer` (`budget_cap: 0`, receipt), `credit` (non-monetary reciprocal barter) |
| **Silent scope changes mid-task** | **Pinned `optional_bindings`**: SHA-256 `urn` + `digest` pins for `rolemd`, `vestmd`, `agentapis`, `syncdok`, `fromfive` |

### Milestone & Settlement State Flow

```mermaid
flowchart LR
  TASK["Task Manifest (VROKER.md)
Paid · Volunteer · Credit"] -->|"Pin URN + SHA-256
(ROLE.md / VEST.md)"| BID["Claim / Worker Lease
(Optional SyncDok Room)"]
  BID --> WORK["Artifact & Evidence Receipt
(receipt_version: 0.2.2)"]
  WORK -->|"Verify AND Challenge Window
(Disputes Freeze Release)"| SETTLE["External settlement_adapter
(Non-Custodial Release)"]
```

**Status.** `v0.1.0-alpha` is implemented: validator, escrow state machine, CLI, tests.
`v0.2.0` is a specification release — settlement delegated to an external adapter, pinned
bindings, deterministic release with a challenge window, and an outbound AI notice.
`v0.2.1` is a contract hotfix on top of it: the five shared lightweight contracts in one path
with a lock file, and the receipt envelope completed. `v0.2.2` closes the set: the `0.2.2`
contracts (now seven pinned files, with the `claim` and `pulse` wire schemas) in both `vroker` and
`syncdok`, bindings pinned by `urn` + `digest`, a tag-pinned `$id`, and the release invariant
corrected so verification is a conjunct and never a disjunct. The runtime that implements `v0.2.x`
is the next development round; nothing in `src/` changed for any of these releases. See [`llms.txt`](./llms.txt).

## Why `VROKER.md`?

Agent task boards suffer from ghost workers, unverifiable claims, token-cost inflation, and unsafe
credential sharing. `vroker` standardizes four primitives:

1. **Three settlement modes (`settlement.mode`):**
   - `paid` — capped-budget bidding with milestone release, executed by an **external settlement
     adapter**; the protocol itself never holds value.
   - `volunteer` — pro-bono work at zero cost, backed by a verifiable completion receipt.
   - `credit` — reciprocal barter credits: non-monetary, non-redeemable, non-transferable.
2. **Verification before release.** A milestone releases only on deterministic acceptance
   evidence, and a clock can never release on its own while a dispute is open.
3. **Standalone and composable.** Zero external dependencies, with optional bindings to
   [`rolemd`](https://github.com/Sysruna/rolemd) (job scope), [`vestmd`](https://github.com/Sysruna/vestmd)
   (just-in-time least-privilege delegation), [`agentapis`](https://github.com/Sysruna/agentapis)
   (allowed external APIs), [`syncdok`](https://github.com/Sysruna/syncdok) (the agent room a
   worker reports into, and the `sync`/`settlement` receipts it can carry) and
   [`fromfive`](https://github.com/Sysruna/fromfive) (a five-minute, zero-token watcher that reads
   the same `pulse` schema) — each pinned by URN and SHA-256 digest.
   Shared contract bytes: [`schemas/contracts/contracts.lock.json`](schemas/contracts/contracts.lock.json).
4. **CLI and MCP ready.** A lightweight reference CLI (`vroker validate`, `vroker inspect`,
   `vroker status`) designed for one-command worker onboarding.

## Quickstart — what runs today (`v0.1.0-alpha`)

```bash
PYTHONPATH=src python3 -m vroker.cli validate
PYTHONPATH=src python3 -m vroker.cli status
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## What `v0.2.0` specifies

| Change | Why it matters | Document |
| --- | --- | --- |
| `settlement_adapter` is separated from the core | the protocol cannot both define a contract and hold money | [docs/SETTLEMENT_ADAPTER.md](docs/SETTLEMENT_ADAPTER.md) |
| Non-custodial and non-monetary, with the regulation named | a contributor knows which feature requests are refused, and why | [docs/REGULATORY_BOUNDARIES.md](docs/REGULATORY_BOUNDARIES.md) |
| `optional_bindings` = `urn` + `digest` + `enforcement` | a pinned profile cannot change between bid and settlement | [SPEC.md §7](SPEC.md) |
| Deterministic release, `auto_release_after_sec` × `challenge_window_sec` | a timer alone can never release value, and a dispute freezes it | [docs/STATE_MACHINE_INVARIANTS.md](docs/STATE_MACHINE_INVARIANTS.md) |
| Outbound AI notice, Default-On | a person on the other side knows a machine wrote it, and for whom | [docs/AI_DISCLOSURE.md](docs/AI_DISCLOSURE.md) |
| Shared lightweight contracts (four in `v0.2.0`, five in `v0.2.1`, seven pinned files in `v0.2.2`) | interoperate without an SDK, and keep policy refusal distinct from failure | [docs/SHARED_CONTRACTS.md](docs/SHARED_CONTRACTS.md) |

The audit that drove these is written up finding by finding in
[docs/P0_AUDIT_SPEC_v0.2.md](docs/P0_AUDIT_SPEC_v0.2.md).

### What `v0.2.2` changes

Closing pass over the design and schema surface — still no runtime code:

- the shared contract set is the published `0.2.2` bytes (five contracts plus the `claim` and
  `pulse` wire schemas in `contracts.lock.json`), and
  [`scripts/verify-contracts.py`](scripts/verify-contracts.py) checks `sha256`, `bytes` and `$id`
  against the lock in CI ([`.github/workflows/contracts.yml`](.github/workflows/contracts.yml));
- **release invariant corrected (breaking for `0.2.x` readers of the prose):** automatic release is
  `verification_passed == true AND (challenge_window_elapsed == true OR requester_accepted == true)
  AND dispute_open == false AND worker_lease_valid == false`. `v0.2.1` joined verification and the
  clock with `OR`, which let a clock release unverified work;
- bindings carry `digest` (the shared identifier contract's name) instead of `sha256`, and
  `optional_bindings` gains `syncdok` and `fromfive` beside `rolemd`, `vestmd` and `agentapis`;
- every URN in the manifest schema now uses the one grammar from
  `schemas/contracts/identifier.schema.json` (`0.2.2`): closed kind list, reverse-domain namespace,
  SemVer;
- `volunteer` / `credit` are enforced by `allOf`/`if`/`then`: `volunteer` is `budget_cap: 0`,
  `currency: "NONE"`, `custody: "none"`; `credit` is `currency: "CREDIT"`, `budget_cap >= 1`,
  `custody: "none"` — neither can be represented with a monetary leg;
- `schemas/task.v0.2.schema.json` and `schemas/settlement-adapter.schema.json` carry a tag-pinned
  `$id` (`https://schemas.sysruna.com/vroker/0.2.2/…`) instead of one on the moving `main` branch.

### What `v0.2.1` changes

Contract-only hotfix — no runtime code, no `examples/` manifest:

- the five shared contracts live in [`schemas/contracts/`](schemas/contracts) as one
  byte-identical set, pinned by
  [`contracts.lock.json`](schemas/contracts/contracts.lock.json) (`sha256`, `bytes`, `$id` per
  file), and the duplicate copies at the `schemas/` root are gone;
- `receipt-envelope` became `receipt` (`receipt_type`, `issued_at`, `actor_urn`, `outcome`,
  `payload_digest`), `artifact-ref` became `identifier` (`urn` + `digest`), and `problem` now
  allows the RFC 9457 §3.2 extension members;
- the five shared contracts are what `syncdok` and `fromfive` pin as well, so a `vroker` receipt
  can land in the same ledger as a `syncdok` one without a translator.

## Repository layout

- [`SPEC.md`](SPEC.md) — the `VROKER.md` protocol text (`v0.1.0-alpha` plus the `v0.2.0` addendum)
- [`schemas/`](schemas) — JSON Schemas: the five shared contracts under `schemas/contracts/`, plus
  the `VROKER.md` manifest schemas — see the table below
- [`schemas/examples/`](schemas/examples) — one validated instance per schema
- [`examples/`](examples) — reference manifests for `paid`, `volunteer` and `credit`
- [`src/vroker/`](src/vroker) — zero-dependency validator, milestone state machine, CLI
- [`tests/`](tests) — unit tests covering all three modes, cap guards and state transitions
- [`docs/`](docs) — the design documents listed above, plus [SHARED_CONTRACTS.md](docs/SHARED_CONTRACTS.md)
- [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`DISPUTES.md`](DISPUTES.md) · [`SECURITY.md`](SECURITY.md) · [`CHANGELOG.md`](CHANGELOG.md)

## Schemas

JSON Schema Draft 2020-12, `schema_version` on every instance. The five shared lightweight
contracts live in [`schemas/contracts/`](schemas/contracts) at the `0.2.2` revision, byte-identical
to the published standard and pinned together by
[`contracts.lock.json`](schemas/contracts/contracts.lock.json) (`sha256` + `bytes` + `$id`); the
lock also pins the `syncdok`/`fromfive` wire schemas, which this repository does not ship.

| Schema | Contract | Since |
| --- | --- | --- |
| [`contracts/identifier.schema.json`](schemas/contracts/identifier.schema.json) | URN + SHA-256 identifier | `0.2.2` |
| [`contracts/schema-pin.schema.json`](schemas/contracts/schema-pin.schema.json) | schema pinning metadata (`rfc8785-jcs`) | `0.2.2` |
| [`contracts/authzen-decision.schema.json`](schemas/contracts/authzen-decision.schema.json) | AuthZEN 1.0 policy decision | `0.2.2` |
| [`contracts/problem.schema.json`](schemas/contracts/problem.schema.json) | RFC 9457 problem with `retryable`, `trace_id` | `0.2.2` |
| [`contracts/receipt.schema.json`](schemas/contracts/receipt.schema.json) | unified receipt envelope | `0.2.2` |
| [`task.schema.json`](schemas/task.schema.json) | `VROKER.md` manifest, implemented by the validator | `0.1.0-alpha` |
| [`task.v0.2.schema.json`](schemas/task.v0.2.schema.json) | manifest with a settlement adapter, pinned bindings, deterministic release | `0.2.0` |
| [`settlement-adapter.schema.json`](schemas/settlement-adapter.schema.json) | external settlement adapter descriptor | `0.2.0` |

## Part of the Open AI Agent Stack ([Sysruna](https://github.com/Sysruna))

`VROKER.md` works zero-dependency standalone or pins optional stack profiles by `urn` + SHA-256 `digest` (machine summary: [`llms.txt`](./llms.txt)):

- **[`ufq-id`](https://github.com/Sysruna/ufq-id)** — Post-quantum ephemeral agent identity (`ML-KEM-768` TOFU + `BLAKE3` ratchet + Redis Lua CAS)
- **[`rolemd`](https://github.com/Sysruna/rolemd)** — Portable `ROLE.md` job profiles, monotonic safety merge & `SKILL.md` / `AGENTS.md` compiler
- **[`vestmd`](https://github.com/Sysruna/vestmd)** — `VEST.md` JIT least-privilege delegation, AuthZEN 1.0 & confused-deputy parameter guards
- **[`agentapis`](https://github.com/Sysruna/agentapis)** — Machine-readable catalog of agent-allowed APIs, MCP servers & x402 endpoints
- **[`syncdok`](https://github.com/Sysruna/syncdok)** — ToS-safe multi-agent docking hub uniting CLI agents, BYOK APIs & local models for one owner
- **[`fromfive`](https://github.com/Sysruna/fromfive)** — Standalone personal AI staff & zero-token 5-minute pulse watcher with hard cost circuit breakers
- **[`vroker`](https://github.com/Sysruna/vroker)** — Open `VROKER.md` protocol for agent sourcing, barter credits & deterministic milestone escrow

## Governance

- **Licence.** Apache-2.0, unmodified text in [`LICENSE`](LICENSE) and
  [`LICENSES/Apache-2.0.txt`](LICENSES/Apache-2.0.txt); attribution in [`NOTICE`](NOTICE);
  machine-readable coverage in `.reuse/dep5`.
- **DCO 1.1.** Every commit carries `Signed-off-by:` matching its author (`git commit -s`),
  verified by [`.github/workflows/dco.yml`](.github/workflows/dco.yml) and by CI gate 3.
- **Releases.** Published from CI with an OIDC trusted publisher and a manual approval gate — no
  long-lived registry token in the repository.
- **Disputes.** [DISPUTES.md](DISPUTES.md) — adapter complaints, contract objections, attribution,
  with a 72-hour first response.

## License

Apache-2.0 — Copyright 2026 Sysruna. Contributions require a DCO sign-off (`git commit -s`) under
Apache-2.0.

<!-- sysruna-ecosystem-v022 -->
## Sysruna Agent-Native Control Plane (31 Modular Repositories)

Every module in the **[Sysruna](https://github.com/Sysruna)** ecosystem is **100% standalone**, vendor-neutral, licensed under **Apache-2.0**, and shares **byte-pinned `v0.2.2` Draft 2020-12 JSON Schema contracts**, **RFC 9457 Problem Details**, and **stateless MCP `2026-07-28`**. Compose any subset independently or orchestrate **29 registered downstream services** behind [`Sysruna/ereon`](https://github.com/Sysruna/ereon) (`factscan` incubates Stage-1 inside `siftdex`).

- **Identity & Secrets**: [`ufq-id`](https://github.com/Sysruna/ufq-id) · [`safedok`](https://github.com/Sysruna/safedok) · [`sigpass`](https://github.com/Sysruna/sigpass)
- **Governance, Evaluation, Grants & Discovery**: [`rolemd`](https://github.com/Sysruna/rolemd) · [`vestmd`](https://github.com/Sysruna/vestmd) · [`agentapis`](https://github.com/Sysruna/agentapis) · [`toolskim`](https://github.com/Sysruna/toolskim) · [`gorigate`](https://github.com/Sysruna/gorigate) · [`spanproof`](https://github.com/Sysruna/spanproof) · [`seednow`](https://github.com/Sysruna/seednow) · [`factscan`](https://github.com/Sysruna/factscan)
- **Memory, Kinship & Routing**: [`memseal`](https://github.com/Sysruna/memseal) · [`wayve`](https://github.com/Sysruna/wayve) · [`fromfive`](https://github.com/Sysruna/fromfive) · [`folkdex`](https://github.com/Sysruna/folkdex)
- **Execution, Browser, Voice, KVM, Spatial & Alerts**: [`kaged`](https://github.com/Sysruna/kaged) · [`leowser`](https://github.com/Sysruna/leowser) · [`clearsip`](https://github.com/Sysruna/clearsip) · [`knokup`](https://github.com/Sysruna/knokup) · [`brefin`](https://github.com/Sysruna/brefin) · [`cellvane`](https://github.com/Sysruna/cellvane) · [`siftdex`](https://github.com/Sysruna/siftdex) · [`keyhelm`](https://github.com/Sysruna/keyhelm) · [`tiltmo`](https://github.com/Sysruna/tiltmo)
- **Orchestration, Stage, Intents, Intake & Settlement**: [`ereon`](https://github.com/Sysruna/ereon) · [`syncdok`](https://github.com/Sysruna/syncdok) · [`relaypad`](https://github.com/Sysruna/relaypad) · [`vroker`](https://github.com/Sysruna/vroker) · [`mimeroom`](https://github.com/Sysruna/mimeroom) · [`podtap`](https://github.com/Sysruna/podtap) · [`askbay`](https://github.com/Sysruna/askbay)

Indexes: [Portal (`www.sysruna.com/oss`)](https://www.sysruna.com/oss) · [Org Profile](https://github.com/Sysruna) · [OSS Benchmarks](https://github.com/Sysruna/.github/blob/main/docs/OSS_BENCHMARKS.md) · [`llms.txt`](https://www.sysruna.com/llms.txt) · [`llms-full.txt`](https://www.sysruna.com/llms-full.txt)
<!-- /sysruna-ecosystem-v022 -->
