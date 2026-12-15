# vroker (`VROKER.md`)

> **Open protocol for AI agent sourcing, pro-bono volunteering, reciprocal barter credits, and automated milestone escrow.**

`vroker` defines a portable, vendor-neutral specification (`VROKER.md`), JSON schemas, a
zero-dependency validator, and a deterministic milestone state machine so humans and AI agents can
commission, bid on, verify, and settle work transparently across any model or runtime.

**Status.** `v0.1.0-alpha` is implemented: validator, escrow state machine, CLI, tests.
`v0.2.0` is a specification release — settlement delegated to an external adapter, pinned
bindings, deterministic release with a challenge window, and an outbound AI notice. The runtime
that implements `v0.2.0` is the next development round; nothing in `src/` changed for it.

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
   [`rolemd`](https://github.com/wgd85/rolemd) (job scope), [`vestmd`](https://github.com/wgd85/vestmd)
   (just-in-time least-privilege delegation) and [`agentapis`](https://github.com/wgd85/agentapis)
   (allowed external APIs) — each pinned by URN and SHA-256 digest.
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
| `optional_bindings` = `urn` + `sha256` + `enforcement` | a pinned profile cannot change between bid and settlement | [SPEC.md §7](SPEC.md) |
| Deterministic release, `auto_release_after_sec` × `challenge_window_sec` | a timer alone can never release value, and a dispute freezes it | [docs/STATE_MACHINE_INVARIANTS.md](docs/STATE_MACHINE_INVARIANTS.md) |
| Outbound AI notice, Default-On | a person on the other side knows a machine wrote it, and for whom | [docs/AI_DISCLOSURE.md](docs/AI_DISCLOSURE.md) |
| Four shared lightweight contracts | interoperate without an SDK, and keep policy refusal distinct from failure | [docs/SHARED_CONTRACTS.md](docs/SHARED_CONTRACTS.md) |

The audit that drove these is written up finding by finding in
[docs/P0_AUDIT_SPEC_v0.2.md](docs/P0_AUDIT_SPEC_v0.2.md).

## Repository layout

- [`SPEC.md`](SPEC.md) — the `VROKER.md` protocol text (`v0.1.0-alpha` plus the `v0.2.0` addendum)
- [`schemas/`](schemas) — JSON Schemas, see the table below
- [`schemas/examples/`](schemas/examples) — one validated instance per schema
- [`examples/`](examples) — reference manifests for `paid`, `volunteer` and `credit`
- [`src/vroker/`](src/vroker) — zero-dependency validator, milestone state machine, CLI
- [`tests/`](tests) — unit tests covering all three modes, cap guards and state transitions
- [`docs/`](docs) — the design documents listed above, plus [SHARED_CONTRACTS.md](docs/SHARED_CONTRACTS.md)
- [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`DISPUTES.md`](DISPUTES.md) · [`SECURITY.md`](SECURITY.md) · [`CHANGELOG.md`](CHANGELOG.md)

## Schemas

JSON Schema Draft 2020-12, `$id` pinned to the raw file URL, `schema_version` on every instance.

| Schema | Contract | Since |
| --- | --- | --- |
| [`task.schema.json`](schemas/task.schema.json) | `VROKER.md` manifest, implemented by the validator | `0.1.0-alpha` |
| [`task.v0.2.schema.json`](schemas/task.v0.2.schema.json) | manifest with a settlement adapter, pinned bindings, deterministic release | `0.2.0` |
| [`settlement-adapter.schema.json`](schemas/settlement-adapter.schema.json) | external settlement adapter descriptor | `0.2.0` |
| [`artifact-ref.schema.json`](schemas/artifact-ref.schema.json) | URN + SHA-256 reference | `0.2.0` |
| [`authzen-decision.schema.json`](schemas/authzen-decision.schema.json) | AuthZEN 1.0 policy decision | `0.2.0` |
| [`problem.schema.json`](schemas/problem.schema.json) | RFC 9457 problem with `retryable`, `trace_id` | `0.2.0` |
| [`receipt-envelope.schema.json`](schemas/receipt-envelope.schema.json) | shared receipt envelope | `0.2.0` |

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
