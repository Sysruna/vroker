# Shared lightweight contracts (`v0.2.2`)

`vroker` has to interoperate with an ecosystem of independent tools — job-scope profiles,
just-in-time delegation policies, API catalogues, settlement adapters, agent hubs and watchers —
written by different people in different languages. The way to do that without shipping a runtime
SDK is to share **documents and JSON Schemas** and nothing else: zero runtime dependency, zero
generated client, zero version lock-in.

Three rules make the set usable:

1. **A contract is a file you can fetch.** Every schema has a stable `$id`, and this repository
   keeps the bytes of each contract identical to the published standard. A consumer pins the
   schema by `$id` plus `sha256` and validates what it received.
2. **A version is `MAJOR.MINOR.PATCH`.** `MAJOR` may remove or retype a member; `MINOR` only adds
   members or loosens a constraint; `PATCH` is a byte-level correction with no shape change. The
   contract set below is `0.2.2`.
3. **One set, one folder, one lock file.** All five contracts live in
   [`../schemas/contracts/`](../schemas/contracts) and are pinned together by
   [`contracts.lock.json`](../schemas/contracts/contracts.lock.json). The `VROKER.md` manifest
   schemas stay in `../schemas/`; a contract is never copied to a second path.

| File | Contract | `$id` |
| --- | --- | --- |
| [`identifier.schema.json`](../schemas/contracts/identifier.schema.json) | artifact identifier: RFC 8141 URN + SHA-256 digest | `https://schemas.sysruna.com/contracts/0.2.2/identifier.schema.json` |
| [`schema-pin.schema.json`](../schemas/contracts/schema-pin.schema.json) | schema pinning metadata for offline or mirrored verification | `…/0.2.2/schema-pin.schema.json` |
| [`authzen-decision.schema.json`](../schemas/contracts/authzen-decision.schema.json) | AuthZEN 1.0 policy decision (`HTTP 200` + `decision`) | `…/0.2.2/authzen-decision.schema.json` |
| [`problem.schema.json`](../schemas/contracts/problem.schema.json) | RFC 9457 problem details (`application/problem+json`) | `…/0.2.2/problem.schema.json` |
| [`receipt.schema.json`](../schemas/contracts/receipt.schema.json) | unified receipt envelope with JCS payload digest | `…/0.2.2/receipt.schema.json` |

`contracts.lock.json` is the pin: for every contract it records `sha256`, `bytes` and `$id`, and
under `wire_schemas` it records the wire schemas a repository ships besides the five contracts —
here the `syncdok`/`fromfive` `pulse` and `claim` schemas, which `vroker` pins but does not ship.
[`../scripts/verify-contracts.py`](../scripts/verify-contracts.py) re-hashes the checkout against
the lock, and [`../.github/workflows/contracts.yml`](../.github/workflows/contracts.yml) runs it
on every push, so a drifted copy fails before it can be consumed. The same bytes are what `syncdok`
and `fromfive` pin, so a `vroker` receipt and a `syncdok` receipt can land in one ledger.

## Contract 1 — Identifier (`urn` + digest)

**Schema:** [`../schemas/contracts/identifier.schema.json`](../schemas/contracts/identifier.schema.json) ·
**example:** [`../schemas/examples/identifier.json`](../schemas/examples/identifier.json)

```json
{
  "urn": "urn:x-sysruna:policy:vroker/release-invariants@0.2.2",
  "digest": "sha256:a2d58059afaadacca498294f1ad465b52f11875851c61ebed80fffcbc4d9c240"
}
```

- `urn` follows RFC 8141 shape `urn:x-sysruna:<kind>:<namespace>/<name>@<semver>`. The `kind` is a
  closed list — `contract`, `schema`, `policy`, `tool`, `receipt`, `event`, `role`, `overlay`,
  `api`, `catalog`, `task`, `agent`, `owner`, `adapter` — so a typo cannot invent a namespace. The
  namespace is a reverse-domain label (`vroker`, `rolemd`, `syncdok`, …) and the name is one
  segment, so `urn:x-sysruna:role:rolemd/software-developer@0.1.0` is valid and
  `urn:x-sysruna:rolemd:global/software-developer@0.1.0` is not. Pre-release and build suffixes
  (`@0.2.2-rc.1`, `@0.2.2+build.7`) are valid SemVer and are accepted.
- `digest` is `sha256:` over the exact bytes referenced. A consumer re-hashes and refuses on
  mismatch.
- `pinned_url` / `pinned_raw_url` and `enforcement` (`advisory`, `required_if_present`,
  `fail_closed`) say where the artifact can be fetched and how strict a missing pin is.
- This is the object used by `optional_bindings` (`SPEC.md` §7) and by `optional_bindings` in a
  manifest, where the member is named `digest`. Pinning a profile to a digest is what closes the
  TOCTOU window between bid and settlement
  ([STATE_MACHINE_INVARIANTS.md](./STATE_MACHINE_INVARIANTS.md), invariant I4).

## Contract 2 — Schema pinning

**Schema:** [`../schemas/contracts/schema-pin.schema.json`](../schemas/contracts/schema-pin.schema.json) ·
**example:** [`../schemas/examples/schema-pin.json`](../schemas/examples/schema-pin.json)

```json
{
  "schema_version": "0.2",
  "schema_urn": "urn:x-sysruna:schema:vroker/task@0.2.2",
  "digest": "sha256:144187f72c0d36ce0fb7de3b348aa1a26f00007835740562340033b8ce8eb6eb",
  "pinned_url": "https://github.com/Sysruna/vroker/blob/v0.2.2/schemas/task.v0.2.schema.json",
  "canonicalization": "rfc8785-jcs"
}
```

- `schema_version` is `MAJOR.MINOR` of the pinned schema; `schema_urn` names it, `digest` seals
  the exact bytes, `pinned_url` says where to fetch them.
- `canonicalization` is `rfc8785-jcs` when a digest is taken over a JSON document, so two
  implementations hash the same bytes.
- The pin travels with the consumer, not with the file: a mirrored or offline copy can be verified
  without trusting the mirror.

## Contract 3 — Two kinds of "no" (AuthZEN 1.0 + RFC 9457 + RFC 6750)

A policy refusal and a system failure must never look alike, because a client treats them
differently: one it accepts, the other it may retry.

**Policy decision — AuthZEN 1.0**

**Schema:** [`../schemas/contracts/authzen-decision.schema.json`](../schemas/contracts/authzen-decision.schema.json) ·
**example:** [`../schemas/examples/authzen-decision.json`](../schemas/examples/authzen-decision.json)

```json
{
  "decision": false,
  "context": {
    "reason": "core custody is not representable",
    "policy_urn": "urn:x-sysruna:policy:vroker/release-invariants@0.2.2",
    "policy_digest": "sha256:a2d58059afaadacca498294f1ad465b52f11875851c61ebed80fffcbc4d9c240"
  }
}
```

- Always `HTTP 200`; the answer is in the body.
- `decision: false` is normal. It is not retried, not logged as an outage, never turned into a `5xx`.
- `context` carries `reason`, `policy_urn`, `policy_digest`, `step_up_required` and `trace_id`,
  and is open for additional members — never for a secret or a document body.

**System, authentication and transport failure — RFC 9457**

**Schema:** [`../schemas/contracts/problem.schema.json`](../schemas/contracts/problem.schema.json) ·
**example:** [`../schemas/examples/problem.json`](../schemas/examples/problem.json)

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
- Required: `type`, `title`, `status`, `retryable`. A client decides whether to retry from the
  body, not from the status code alone.
- RFC 9457 §3.2 extension members are allowed (`additionalProperties: true`); this project uses
  `detail`, `instance`, `trace_id`, `retry_after_sec`, `tos_tier`, `alternative_api_urn` and
  `invalid_params[]`.
- `401` also sends `WWW-Authenticate: Bearer error="invalid_token"` (RFC 6750).

## Contract 4 — Receipt envelope

**Schema:** [`../schemas/contracts/receipt.schema.json`](../schemas/contracts/receipt.schema.json) ·
**example:** [`../schemas/examples/receipt.json`](../schemas/examples/receipt.json)

One envelope for a verification, a policy decision, a settlement step, a sync or a revocation
closure, so a ledger, an OpenTelemetry backend or a sibling project can ingest it without a
translator.

```json
{
  "receipt_version": "0.2.2",
  "receipt_id": "rcp_01JF9Z8D",
  "receipt_type": "settlement",
  "issued_at": "2026-12-15T08:10:00Z",
  "actor_urn": "urn:x-sysruna:tool:vroker/stripe-adapter@0.2.0",
  "target_urn": "urn:x-sysruna:task:vroker/oss-webhook-retry-queue@0.2.0",
  "outcome": "ok",
  "payload_digest": "sha256:c9af1c22cf7fe65790c99bb08855716151b59e91c362790975445846b656f59a",
  "counters": { "milestones_released": 2, "dispute_open": false }
}
```

- `receipt_type` is one of `execution`, `decision`, `settlement`, `sync`, `revocation`. A
  revocation closure is a first-class type rather than a `kind` with a special outcome.
- `outcome` is one of `ok`, `denied`, `failed`, `closed`, `partial`, `unknown`. `partial` and
  `unknown` exist so a settlement that could not be fully confirmed is recorded as what it is
  instead of being rounded to success — which matters when a release is disputed.
- `issued_at` is an RFC 3339 UTC timestamp with a `Z` suffix.
- `payload_digest` seals the payload that stayed behind (JCS canonicalised); `prev_receipt_digest`
  chains receipts when a deployment keeps a ledger; `policy_urn` / `policy_digest` pin the policy
  that produced a decision; `span_id` links the receipt to a trace; `signature` carries a detached
  JWS when a deployment signs its ledger.
- Receipts are metadata. They never carry a credential, a document body or personal data — the
  envelope has no field for it, deliberately. A worker's identity is a URN, not a person.
