# Disputes, takedowns and change objections

`vroker` is a small specification with a fixed scope. Things will still be contested: a manifest
that points at an adapter nobody can authorize, a schema change that breaks a downstream
consumer, a licence or attribution complaint, a security report that needs coordinated timing.
This document says where to raise it, what happens next, and on what timeline.

## Where to raise it

| Kind of dispute | Where | Do not |
| --- | --- | --- |
| A manifest or adapter is operating outside the non-custodial boundary | issue titled `dispute: settlement adapter <urn> — <reason>` | do not open a PR that adds custody "temporarily" |
| A schema or contract change broke your consumer | issue titled `dispute: contract <schema> <version>` | do not fork a published schema under the same name |
| Licence, attribution or copyright complaint | issue titled `legal: <subject>`, or the private channel in [SECURITY.md](./SECURITY.md) | do not paste a third party's personal data into an issue |
| Vulnerability | [SECURITY.md](./SECURITY.md) — private channel only | do not open a public issue |
| Conduct | [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md) | — |

## What happens, and when

1. **Within 72 hours** a maintainer acknowledges the dispute in the thread and states whether it
   is accepted, refused, or needs more information.
2. **If accepted**, the remedy is one of: revert the change; pin the affected artifact to its last
   good revision; mark the referenced adapter as unusable for new manifests; publish a corrected
   schema under a new `MAJOR` file name. The remedy is recorded in the issue and in
   `CHANGELOG.md`.
3. **If refused**, the reason is written in the thread with a pointer to the rule the decision
   rests on — usually [SPEC.md](./SPEC.md), [REGULATORY_BOUNDARIES.md](./docs/REGULATORY_BOUNDARIES.md)
   or [STATE_MACHINE_INVARIANTS.md](./docs/STATE_MACHINE_INVARIANTS.md). A refused dispute can be
   reopened with new evidence.
4. **If it is a custody or security matter**, action may be taken before the thread is public: a
   feature can be refused in one commit and the thread opened afterwards.

## The custody boundary is not negotiable

A dispute asking the core to hold, pool, escrow or transfer value is refused as a scope decision,
not weighed as a feature request. The reasoning, including the regimes that make it a licensed
activity, is in [REGULATORY_BOUNDARIES.md](./docs/REGULATORY_BOUNDARIES.md). A settlement adapter
operated by an authorized party is the accepted shape, and an adapter complaint is about that
operator — the protocol only names it.

## Contract objections

Schema and contract changes follow [docs/SHARED_CONTRACTS.md](./docs/SHARED_CONTRACTS.md):

- an additive change ships in a `MINOR` revision and is announced in `CHANGELOG.md`;
- a breaking change ships under a new file name with a new `MAJOR` and a stated migration note;
- a consumer that pinned a raw URL is never broken in place. If it was, that is a bug and the
  dispute is accepted by default;
- `schemas/task.schema.json` (`0.1.0-alpha`) stays valid for as long as `v0.1.x` tags exist.

## What this document is not

It is not a legal forum and not a court. It is the record of how this project decides, so a
decision can be read, quoted and appealed instead of guessed. Nothing here creates a warranty; the
licence's disclaimer stands.
