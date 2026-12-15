# P0 architecture audit — what `v0.2.0` changes (`P0_AUDIT_SPEC_v0.2.md`)

> Status: specification release. `v0.2.0` contains **documents, JSON Schemas and governance**; no
> runtime code changed. The validator and escrow state machine in `src/vroker/` still implement
> `v0.1.0-alpha` and keep passing their tests. The manifest contract for `0.2.0` is
> [`schemas/task.v0.2.schema.json`](../schemas/task.v0.2.schema.json).

An audit of the protocol against the way agent work is actually commissioned, verified and paid
found five things that would have hurt later. Each one is now written down in a place a
contributor cannot miss: the core protocol text ([SPEC.md](../SPEC.md)), a document that explains
the reasoning, and a schema that encodes it.

## 1. Settlement leaves the core (`settlement_adapter`)

**Finding.** A protocol that verifies milestones and also holds money becomes a payment
institution by accident — legally, and in its own threat model. One repository cannot both define
an open contract and operate an escrow account.

**Change.**

- The core owns the contract, the state machine and the verification record. Nothing else.
- Money movement belongs to an external **settlement adapter** named by
  `settlement.adapter.adapter_urn`, described by
  [`schemas/settlement-adapter.schema.json`](../schemas/settlement-adapter.schema.json).
- The core repository contains no custody code, no escrow account, no transfer instruction, and
  it never will: a PR that adds one is refused on the licence-and-scope grounds in
  [CONTRIBUTING.md](../CONTRIBUTING.md).
- Detail: [SETTLEMENT_ADAPTER.md](./SETTLEMENT_ADAPTER.md).

## 2. Non-custodial, non-monetary — with the regulation named

**Finding.** "We don't touch money" is a claim, not a defence. Contributors needed to know which
feature requests put the project into a regulated activity, in which jurisdictions, so that the
answer is a documented refusal rather than an argument.

**Change.**

- `paid` mode is a **specification** for milestone settlement, executed by an authorized external
  adapter; the protocol itself is non-custodial.
- `credit` mode (barter) is strictly **non-monetary, non-redeemable, non-transferable** internal
  contribution credit. It is not a stored-value instrument.
- The contributor-facing document names the regimes that turn a "top-up" or "cash-out" feature
  into a licensed business: the Korean Electronic Financial Transactions Act (payment-guarantee /
  prepaid means, the KRW 300 million capital registration threshold), US FinCEN money
  transmission (18 U.S.C. § 1960, GENIUS Act), and EU MiCA CASP authorisation.
- Detail: [REGULATORY_BOUNDARIES.md](./REGULATORY_BOUNDARIES.md).

## 3. Optional bindings are pinned (`urn` + `digest` + `enforcement`)

**Finding.** `optional_bindings` named a profile by a mutable string. Between bid and settlement
the referenced policy could change — the classic time-of-check/time-of-use hole — and a worker
could execute under a profile nobody agreed to.

**Change.** Every binding is an object with three required members:

| Member | Meaning |
| --- | --- |
| `urn` | `urn:x-sysruna:<kind>:<namespace>/<name>@<semver>` — identity of the profile |
| `digest` | digest of the exact bytes (`sha256:<hex>`, renamed from `sha256` in `v0.2.2` to match the shared identifier contract); the consumer re-hashes before use and refuses on mismatch |
| `enforcement` | `advisory` \| `required_if_present` \| `fail_closed` — what to do when the profile cannot be fetched or fails to verify |

An unpinned reference is not representable in `0.2.0`. The schema is closed: adding a field means
a `MINOR` bump, not a silent extension.

## 4. Release is deterministic, and never on a timer alone

**Finding.** `auto_release_after_sec` as it was implied — "release after N seconds" — releases
money because a clock passed, whether or not anyone checked the work, and whether or not someone
was about to dispute it.

**Change.** Release requires all of:

1. **deterministic verification** passed (`verification_passed == true`) — the only accepted
   basis (`settlement.release.verification` is fixed to `deterministic`; there is no discretionary
   default); **and**
2. the `challenge_window_sec` has elapsed **or** the requester has explicitly accepted
   (`challenge_window_elapsed == true OR requester_accepted == true`) — the wait is waived, the
   verification never is; **and**
3. no dispute is open (`dispute_open == false`) and no worker lease is active
   (`worker_lease_valid == false`) at the moment of release;
4. `auto_release_after_sec`, when set, is at least `challenge_window_sec`.

`auto_release_after_sec` alone never triggers a release. The state machine, the allowed
transitions and the failure paths are in [STATE_MACHINE_INVARIANTS.md](./STATE_MACHINE_INVARIANTS.md).

## 5. Outbound messages say they are AI (EU AI Act, Article 50)

**Finding.** `vroker` sends proposals, negotiation turns and settlement notices to people. A
recipient is entitled to know a machine wrote it, and to know whose machine.

**Change.** Every outbound message carries a machine-readable notice (headers plus an
`ai_disclosure` object) and a human-readable sentence, **on by default**. A manifest may restate
it; omitting the field means "on". Detail: [AI_DISCLOSURE.md](./AI_DISCLOSURE.md).

## The four shared contracts (`v0.2.0`)

P0 work on several sibling projects converges on the same four contracts. They are documents and
JSON Schemas only — **zero runtime dependency**, no SDK to install, no version to pin in code:

1. **Identity and integrity** — `urn:x-sysruna:<kind>:<namespace>/<name>@<semver>` + `sha256:<hex>`.
2. **Schema discipline** — JSON Schema Draft 2020-12, `schema_version: "MAJOR.MINOR"`, `$id`
   pinned to the raw file URL.
3. **Two kinds of "no"** — policy refusal is AuthZEN 1.0 (`HTTP 200` + `{"decision": false}`);
   transport, authentication and system failures are RFC 9457 `application/problem+json` with
   `retryable` and `trace_id`, and `401` also carries RFC 6750 `WWW-Authenticate`.
4. **A common receipt envelope** — a minimal, metadata-only record of a verification, decision or
   settlement event that an audit ledger or an OpenTelemetry backend can ingest unchanged.

Detail: [SHARED_CONTRACTS.md](./SHARED_CONTRACTS.md), schemas in
[`../schemas/`](../schemas).

## Governance locked in this release

- `LICENSES/Apache-2.0.txt` + `NOTICE` + `.reuse/dep5` — one licence, unmodified text, machine
  readable attribution.
- `.github/workflows/dco.yml` — DCO 1.1 verified on every commit of a push or a pull request.
- [CONTRIBUTING.md](../CONTRIBUTING.md) — the regulatory refusal list, schema rules and release
  gate made explicit for contributors.
- Supply chain: releases are published from CI with an OIDC trusted publisher (no long-lived API
  token) and a manual approval gate; a tag alone does not publish.
- [DISPUTES.md](../DISPUTES.md) — how a contested adapter, schema or attribution is handled, with
  a 72-hour first response.

## Compatibility statement

| Item | `v0.1.0-alpha` | `v0.2.0` |
| --- | --- | --- |
| `schemas/task.schema.json` | used by the validator | **unchanged**, still valid |
| `examples/*.json` | validated by CI gate 1 | **unchanged** |
| `src/vroker/` | implements 0.1 semantics | **unchanged** |
| `schemas/task.v0.2.schema.json` | — | new, additive |
| Protocol text | [SPEC.md](../SPEC.md) | SPEC.md + the `0.2.0` addendum section |

Nothing was renamed in place. A consumer that pinned `schemas/task.schema.json` keeps working; a
consumer that wants the stricter contract opts into `task.v0.2.schema.json` by URL.
