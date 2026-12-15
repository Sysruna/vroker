# Changelog

All notable changes to `vroker` are recorded here. The format follows Keep a Changelog, and the
project tags `MAJOR.MINOR.PATCH`-shaped releases on `main`.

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
