# Shared lightweight contracts (`v0.2.0`)

`vroker` has to interoperate with an ecosystem of independent tools — job-scope profiles,
just-in-time delegation policies, API catalogues, settlement adapters — written by different
people in different languages. The way to do that without shipping a runtime SDK is to share
**documents and JSON Schemas** and nothing else: zero runtime dependency, zero generated client,
zero version lock-in.

Two rules make the set usable:

1. **A contract is a file you can fetch.** Every schema is published at a raw URL and its `$id`
   is exactly that URL, so a consumer pins it by URL and validates what it received.
2. **A version is `MAJOR.MINOR`.** `MAJOR` may remove or retype a member; `MINOR` only adds
   members or loosens a constraint. Every instance carries `schema_version`, so a consumer never
   guesses which revision it holds.

## Contract 1 — Artifact reference (`urn` + `sha256`)

**Schema:** [`../schemas/artifact-ref.schema.json`](../schemas/artifact-ref.schema.json) ·
**example:** [`../schemas/examples/artifact-ref.json`](../schemas/examples/artifact-ref.json)

```json
{
  "schema_version": "0.2",
  "urn": "urn:x-sysruna:policy:vroker/release-invariants@0.2.0",
  "sha256": "sha256:9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08"
}
```

- `urn` follows RFC 8141 shape `urn:x-sysruna:<kind>:<namespace>/<name>@<semver>`.
- `sha256` is the digest of the exact bytes referenced. A consumer re-hashes and refuses on
  mismatch.
- This is the object used by `optional_bindings` and by `subject` in a receipt. Pinning a profile
  to a digest is what closes the TOCTOU window between bid and settlement
  ([STATE_MACHINE_INVARIANTS.md](./STATE_MACHINE_INVARIANTS.md), invariant I4).

## Contract 2 — Schema discipline

Every file in [`../schemas/`](../schemas) is JSON Schema **Draft 2020-12**.

| Rule | Detail |
| --- | --- |
| `$schema` | `https://json-schema.org/draft/2020-12/schema` |
| `$id` | the file's raw URL, e.g. `https://raw.githubusercontent.com/wgd85/vroker/main/schemas/task.v0.2.schema.json` |
| `schema_version` | required on every instance: `"0.2"` (or `"0.2.0"` where the document also carries `spec_version`) |
| Closed where it matters | `additionalProperties: false` on contracts that must not grow silently; `extensions` is the explicit escape hatch |
| Change process | additive → `MINOR`; breaking → a new file name with a new `MAJOR`; a contested change goes through [DISPUTES.md](../DISPUTES.md) |

A published schema is never redefined in place. `schemas/task.schema.json` (the `0.1.0-alpha`
manifest) still exists alongside `schemas/task.v0.2.schema.json`, and both remain valid.

## Contract 3 — Two kinds of "no" (AuthZEN 1.0 + RFC 9457 + RFC 6750)

A policy refusal and a system failure must never look alike, because a client treats them
differently: one it accepts, the other it may retry.

**Policy decision — AuthZEN 1.0**

```json
{ "decision": false, "context": { "policy_ref": "urn:x-sysruna:policy:vroker/release-invariants@0.2.0" } }
```

- Always `HTTP 200`; the answer is in the body.
- `decision: false` is normal. It is not retried, not logged as an outage, never turned into a `5xx`.
- Schema: [`../schemas/authzen-decision.schema.json`](../schemas/authzen-decision.schema.json).

**System, authentication and transport failure — RFC 9457**

```json
{
  "type": "urn:x-sysruna:problem:vroker/custody-not-supported",
  "title": "Core custody is not supported",
  "status": 409,
  "detail": "Funds are held only by an authorized external settlement adapter.",
  "retryable": false,
  "trace_id": "01JF9Z8C5N4P7R"
}
```

- Media type `application/problem+json`; `type` is a stable URN, never a private host.
- `retryable` and `trace_id` are required project extensions: a client decides whether to retry
  from the body, not from the status code alone.
- `401` also sends `WWW-Authenticate: Bearer error="invalid_token"` (RFC 6750).
- Schema: [`../schemas/problem.schema.json`](../schemas/problem.schema.json).

## Contract 4 — Shared receipt envelope

**Schema:** [`../schemas/receipt-envelope.schema.json`](../schemas/receipt-envelope.schema.json) ·
**example:** [`../schemas/examples/receipt-envelope.json`](../schemas/examples/receipt-envelope.json)

One minimal envelope for a verification, a policy decision, a settlement step or a block, so a
ledger, an OpenTelemetry backend or a sibling project can ingest it without a translator.

```json
{
  "schema_version": "0.2",
  "receipt_id": "rcp_01JF9Z8D",
  "kind": "settlement",
  "occurred_at": "2026-12-15T08:10:00Z",
  "issuer": { "urn": "urn:x-sysruna:settlement:vroker/example-adapter@0.2.0" },
  "subject": {
    "schema_version": "0.2",
    "urn": "urn:x-sysruna:task:vroker/oss-webhook-retry-queue@0.2.0",
    "sha256": "sha256:4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a"
  },
  "outcome": "allowed",
  "prev_receipt_sha256": "sha256:c9f0d2b1a9e3c0b7f2a6e8d1c4b7a0f3e6d9c2b5a8f1e4d7c0b3a6f9e2d5c8b1",
  "payload": { "milestone": "m2-core", "verification": "deterministic", "dispute_open": false }
}
```

- `kind` is an open string; this revision defines `sync`, `policy_decision`, `execution`, `block`,
  `handoff`, `settlement`.
- `outcome` is one of `allowed`, `denied`, `blocked`, `noop`, `error`.
- `prev_receipt_sha256` chains receipts when a deployment keeps a ledger. It is optional, because
  a single receipt is still evidence on its own.
- Receipts are metadata. They never carry a credential, a document body or personal data — the
  envelope has no field for it, deliberately. A worker's identity is a URN, not a person.
