# Contributing to vroker

Thank you for contributing to `vroker` (`VROKER.md`). This project is a specification first: a
change to the protocol, a schema or a document is reviewed with the same care as a change to code,
and sometimes more.

## Requirements

1. **Apache-2.0 licence.** All contributions are submitted under the Apache-2.0 License
   (Section 5 of `LICENSE`). The unmodified licence text lives in `LICENSE` and
   `LICENSES/Apache-2.0.txt`; attribution is in `NOTICE`; files that cannot carry a header are
   covered by `.reuse/dep5`.
2. **DCO sign-off.** Every commit MUST carry
   `Signed-off-by: Your Name <you@example.com>` matching its author — use `git commit -s`.
   `.github/workflows/dco.yml` fails a push or pull request whose commits are missing the
   sign-off or carry an email that differs from the author's. Sign-off states that you have the
   right to submit the work; it is not a copyright assignment.
3. **Zero private leaks.** Never include private domains, internal hostnames, private IPs, ports,
   API keys, tokens or personal data — in code, documents, schemas or examples.
4. **Zero-dependency core.** Keep `src/vroker/` runnable on Python 3.11+ standard library.

## The boundary of this repository

Two properties are structural and cannot be traded away in a pull request:

- **Non-custodial.** No code here holds, pools, escrows or transmits value. Value moves only
  through an external settlement adapter named by a manifest
  ([docs/SETTLEMENT_ADAPTER.md](docs/SETTLEMENT_ADAPTER.md)).
- **Non-monetary credits.** `credit` mode is an internal, non-redeemable, non-transferable record
  of contribution. It is not a stored-value instrument.

The following requests are closed on sight, with a pointer to
[docs/REGULATORY_BOUNDARIES.md](docs/REGULATORY_BOUNDARIES.md), because each one would make the
project a licensed financial business without the licence:

| Requested change | Why it is refused |
| --- | --- |
| Top up a balance with money, or cash it out | stored value / prepaid means / money transmission |
| Transfer `credit` between users, or convert it to currency | turns a contribution record into a payment instrument |
| Hold, pool or escrow funds inside the core | custody; core custody is not representable |
| Core-side wallet, treasury or fee address | makes the project a payment intermediary |
| Interest, yield or financing on held value | far outside scope |
| Card, bank or identity credentials in a manifest or receipt | no field for it, and no reason to have one |

A settlement adapter operated by an authorized party is the accepted shape for every one of those
needs. Build the adapter, publish its descriptor under your own URN, and let the manifest name it.

## Protocol and schema changes

- The protocol text is [SPEC.md](SPEC.md). A behaviour change edits the text first; code follows.
- Schemas follow [docs/SHARED_CONTRACTS.md](docs/SHARED_CONTRACTS.md):
  JSON Schema Draft 2020-12, `$id` equal to the file's raw URL, `schema_version` on every
  instance, additive changes only within a `MINOR` revision.
- A breaking change goes into a **new file name** with a new `MAJOR` (for example
  `schemas/task.v0.2.schema.json` beside `schemas/task.schema.json`). A published schema is never
  redefined in place.
- Every schema change needs a `schemas/examples/` instance that validates against it, and a
  `CHANGELOG.md` entry. Without both, the change is not merged.
- A state-machine change must keep the invariants in
  [docs/STATE_MACHINE_INVARIANTS.md](docs/STATE_MACHINE_INVARIANTS.md) true, especially "a timer
  alone never releases".

## Outbound AI disclosure

Anything that sends a message to a person — a bid, a clarification, a verification result, a
settlement notice, a dispute reply — carries the notice in
[docs/AI_DISCLOSURE.md](docs/AI_DISCLOSURE.md), on by default. A contribution that removes it is
refused.

## Local checks

```bash
PYTHONPATH=src python3 -m vroker.cli validate
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

For a schema you touched, validate the matching instance in `schemas/examples/` with any
Draft 2020-12 validator and say in the pull request which one you used.

## Releases

Releases are published from CI with an OIDC trusted publisher and a manual approval gate; no
long-lived registry token exists in this repository. A tag alone does not publish anything.

## Disagreements

A contested adapter, schema, attribution or scope decision goes through
[DISPUTES.md](DISPUTES.md) as an issue, with a 72-hour first response — not around the rule in a
patch.
