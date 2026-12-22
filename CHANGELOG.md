# Changelog

## [0.2.2-ecosystem] - 2026-12-22
- Synchronized `README.md` with the 18-module `Sysruna` Agent-Native Control Plane (`toolskim`, `memseal`, `sigpass`, `clearsip`).


All notable changes to `vroker` are recorded here. The format follows Keep a Changelog, and the
project tags `MAJOR.MINOR.PATCH`-shaped releases on `main`.

## [v0.2.2] — 2026-12-15

Closing pass over the design and schema surface. **No runtime code changed**: `src/vroker/`,
`tests/`, `examples/` and `schemas/task.schema.json` are untouched, and CI gates 1–3 stay green.

### Fixed

- **I2 — `docs/STATE_MACHINE_INVARIANTS.md` wrote the release condition with `OR`.**
  `(verification_passed == true OR challenge_window_elapsed == true)` allowed a release of work
  that never passed deterministic verification. The condition is now
  `verification_passed == true AND (challenge_window_elapsed == true OR requester_accepted ==
  true) AND dispute_open == false AND worker_lease_valid == false`: verification is a conjunct, and
  the elapsed window or an explicit requester acceptance removes only the wait.
- `SPEC.md` §8 and `docs/P0_AUDIT_SPEC_v0.2.md` §4 carry the same corrected condition.
- `schemas/task.v0.2.schema.json`'s `auto_release_after_sec` description carries it too.

### Changed

- **The published `0.2.2` contract bytes.** The five contracts in `schemas/contracts/` and
  `contracts.lock.json` are replaced byte for byte with the `0.2.2` standard; the lock now also
  pins the `syncdok`/`fromfive` `claim` and `pulse` wire schemas (`wire_schemas`), which this
  repository does not ship.
- `schemas/task.v0.2.schema.json`:
  - `optional_bindings` gains `syncdok` and `fromfive` beside `rolemd`, `vestmd` and `agentapis`;
  - the binding hash member is `digest` (the shared identifier contract's name) instead of
    `sha256`, in the manifest schema, the adapter descriptor and every example;
  - every URN uses the one grammar from `schemas/contracts/identifier.schema.json` (`0.2.2`):
    closed 14-kind list, reverse-domain namespace, one-segment name, SemVer, via a shared
    `$defs/urn`. The `rolemd`/`vestmd`/`agentapis`/`settlement` example URNs were retyped to the
    legal kinds (`role`, `policy`, `catalog`, `adapter`);
  - `volunteer` / `credit` are enforced by `allOf`/`if`/`then` instead of prose: `volunteer` ⇒
    `budget_cap: 0`, `currency: "NONE"`, `adapter.custody: "none"`; `credit` ⇒
    `currency: "CREDIT"`, `budget_cap >= 1`, `adapter.custody: "none"`.
- `schemas/task.v0.2.schema.json` and `schemas/settlement-adapter.schema.json` take a tag-pinned
  `$id` (`https://schemas.sysruna.com/vroker/0.2.2/…`) instead of a `main`-branch raw URL;
  `settlement-adapter.schema.json` uses the same URN grammar in `adapter_urn` and `endpoint_ref`.
- `schemas/examples/`: `task.v0.2.json` carries `digest` and the new bindings, `receipt.json` is
  `receipt_version: "0.2.2"`, `schema-pin.json` pins the `0.2.2` tag and the real digest of
  `schemas/task.v0.2.schema.json`, and the adapter / policy example URNs are retyped.
- `docs/SHARED_CONTRACTS.md` rewritten for the `0.2.2` set (seven pinned files, the 14-kind URN
  grammar, `digest`, `receipt_version` `0.2.2`), and it now points at the CI verifier.
- `docs/SETTLEMENT_ADAPTER.md`, `README.md` follow the `digest` rename and the `adapter` URN kind.

### Added

- `.github/workflows/contracts.yml` and `scripts/verify-contracts.py` (standard library only):
  every locked contract must exist, match its `sha256` and `bytes`, and carry the locked `$id`, so
  a drifted copy fails CI before anyone consumes it.

### Compatibility

- `spec_version` stays `0.2.0` (additive changes only within `0.2.x`), and `v0.1.0-alpha`
  behaviour, `schemas/task.schema.json`, `examples/*.json` and the validator are unchanged.
- A `v0.2.1` manifest that pinned a binding with `sha256`, used a `rolemd:`/`vestmd:` URI kind, or
  declared `volunteer` with a non-zero cap no longer validates; the `0.2.1` bytes stay readable in
  the `v0.2.1` tag.

## [v0.2.1] — 2026-12-15

Contract hotfix on top of `v0.2.0`. **No runtime code changed**: `src/vroker/`, `tests/`,
`examples/` and `schemas/task*.schema.json` are untouched, and CI gates 1–3 stay green.

### Changed

- **One path for the shared contracts.** The five lightweight contracts now live in
  `schemas/contracts/` — `identifier.schema.json`, `schema-pin.schema.json`,
  `authzen-decision.schema.json`, `problem.schema.json`, `receipt.schema.json` — byte-identical to
  the published `0.2.1` standard, together with `schemas/contracts/contracts.lock.json`, which
  pins each file by `sha256`, `bytes` and `$id`.
- `docs/SHARED_CONTRACTS.md` rewritten for the `0.2.1` set (five contracts, the lock file, the
  `rfc8785-jcs` payload digest).
- `schemas/examples/` follows the new contracts: `identifier.json` and `receipt.json` replace
  `artifact-ref.json` and `receipt-envelope.json`, a `schema-pin.json` instance was added, and the
  `authzen-decision` / `problem` instances carry the new `context` and extension members. All
  seven instances validate.
- `README.md` ecosystem list now names `syncdok` and `fromfive` beside `rolemd`, `vestmd` and
  `agentapis`, with a "what `v0.2.1` changes" section and the schema table split by path.
- `SPEC.md`, `docs/STATE_MACHINE_INVARIANTS.md` (I7) and `docs/SETTLEMENT_ADAPTER.md` point at
  `schemas/contracts/receipt.schema.json` and describe `receipt_type` / `outcome` as `0.2.1`
  defines them, including `partial` and `unknown`.

### Removed

- `schemas/artifact-ref.schema.json`, `schemas/authzen-decision.schema.json`,
  `schemas/problem.schema.json`, `schemas/receipt-envelope.schema.json` — duplicate copies of
  contracts that now live only in `schemas/contracts/`. `artifact-ref` is `identifier`,
  `receipt-envelope` is `receipt`.

### Compatibility

- `schemas/task.schema.json`, `schemas/task.v0.2.schema.json`,
  `schemas/settlement-adapter.schema.json` and `examples/*.json` are unchanged; `v0.1.0-alpha`
  behaviour and the validator are unchanged.
- `problem.schema.json` loosened to RFC 9457 §3.2 (`additionalProperties: true`); a `0.2.0`
  problem document still validates.
- A `0.2.0` receipt does not validate against `0.2.1` (the envelope gained `receipt_version`,
  `receipt_type`, `issued_at`, `actor_urn`, `payload_digest` and the new `outcome` values); the
  file was renamed rather than silently redefined, and `v0.2.0` remains readable in its tag.

## [v0.2.0] — 2026-12-15

Specification, schema and governance release. **No runtime code changed**: `src/vroker/` and
`tests/` still implement and verify `v0.1.0-alpha`, and CI gates 1–3 stay green.

### Added

- `schemas/task.v0.2.schema.json` — the `0.2.0` manifest: settlement delegated to a
  `settlement.adapter`, `optional_bindings` pinned by `urn` + `sha256` + `enforcement`,
  deterministic release with `auto_release_after_sec` × `challenge_window_sec`, Default-On
  `ai_disclosure`.
- `schemas/settlement-adapter.schema.json` — descriptor of the external component that actually
  moves value; `custody` is `none` or `external`, never core.
- `schemas/artifact-ref.schema.json`, `schemas/authzen-decision.schema.json`,
  `schemas/problem.schema.json`, `schemas/receipt-envelope.schema.json` — the four shared
  lightweight contracts, each with a validated instance in `schemas/examples/`.
  *(Since `v0.2.1` these live in `schemas/contracts/`, as `identifier`, `authzen-decision`,
  `problem` and `receipt`, with the rest of the set.)*
- `docs/P0_AUDIT_SPEC_v0.2.md` — the audit findings and exactly what changed for each.
- `docs/SETTLEMENT_ADAPTER.md` — the adapter interface, what the core sends, what it never sends.
- `docs/REGULATORY_BOUNDARIES.md` — non-custodial and non-monetary by construction, with the
  Korean Electronic Financial Transactions Act, FinCEN/18 U.S.C. § 1960, and MiCA named, plus the
  PR refusal list.
- `docs/STATE_MACHINE_INVARIANTS.md` — states, transitions and eight invariants, including "a
  timer alone never releases".
- `docs/SHARED_CONTRACTS.md`, `docs/AI_DISCLOSURE.md` — the shared contracts and the outbound AI
  notice (EU AI Act Article 50).
- `DISPUTES.md` — dispute, adapter and contract-objection process, 72-hour first response.
- `.github/workflows/dco.yml` — DCO 1.1 verified on every commit of a push or pull request.
- `LICENSES/Apache-2.0.txt`, `.reuse/dep5` — REUSE-style layout around the unmodified licence.

### Changed

- `SPEC.md` — the `0.2.0` addendum section (settlement split, pinned bindings, release invariant,
  AI notice) links the normative documents; `0.1.0-alpha` text is preserved.
- `CONTRIBUTING.md` — DCO 1.1, the regulatory refusal list, schema change rules and the release
  gate made explicit.
- `README.md` — status separated into "ships today (`v0.1.0-alpha`)" and "specified in `v0.2.0`",
  with a document and schema index.

### Compatibility

- `schemas/task.schema.json`, `examples/*.json`, `src/vroker/` and `tests/` are untouched.
- CI gate 1 (manifest validation), gate 2 (protocol tests) and gate 3 (DCO on HEAD) unchanged,
  and the new `.github/workflows/dco.yml` adds a full-range check.

## [v0.1.0-alpha] — 2026-12-15

Initial public protocol release: `VROKER.md` specification, three settlement modes, capped-budget
bidding, milestone escrow state machine, zero-dependency validator and CLI, three reference
manifests, Apache-2.0 with DCO.
