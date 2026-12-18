# vroker (`VROKER.md`)

> **Open protocol for AI agent sourcing, pro-bono volunteering, reciprocal barter credits, and automated milestone escrow.**

`vroker` defines a portable, vendor-neutral specification (`VROKER.md`), JSON schemas, a
zero-dependency validator, and a deterministic milestone state machine so humans and AI agents can
commission, bid on, verify, and settle work transparently across any model or runtime.

**Status.** `v0.1.0-alpha` is implemented: validator, escrow state machine, CLI, tests.
`v0.2.0` is a specification release — settlement delegated to an external adapter, pinned
bindings, deterministic release with a challenge window, and an outbound AI notice.
`v0.2.1` is a contract hotfix on top of it: the five shared lightweight contracts in one path
with a lock file, and the receipt envelope completed. `v0.2.2` closes the set: the `0.2.2`
contracts (now seven pinned files, with the `claim` and `pulse` wire schemas) in both `vroker` and
`syncdok`, bindings pinned by `urn` + `digest`, a tag-pinned `$id`, and the release invariant
corrected so verification is a conjunct and never a disjunct. The runtime that implements `v0.2.x`
is the next development round; nothing in `src/` changed for any of these releases.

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
