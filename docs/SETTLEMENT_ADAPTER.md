# Settlement adapters (`settlement_adapter`)

`vroker` defines *what* a milestone settlement is and *when* it may happen. It does not move
money, hold money, or know how money moves. That is a separate component with its own operator,
its own licence and its own regulator: the settlement adapter.

```
   requester ──manifest──►  core (contract · state machine · receipts)  ◄──worker
                                   │  release_intent(receipt)
                                   ▼
                          settlement adapter  ──► external rail
                        (operator's own system)   (card, bank, x402, credits)
```

## What the core guarantees

- It validates a manifest against [`../schemas/task.v0.2.schema.json`](../schemas/task.v0.2.schema.json).
- It records verification evidence and pins each piece of evidence by `sha256`.
- It emits a receipt when a transition is allowed, refused or fails
  ([`../schemas/contracts/receipt.schema.json`](../schemas/contracts/receipt.schema.json)); a
  settlement that could not be fully confirmed is recorded as `outcome: partial` or `unknown`.
- It refuses to run at all if `settlement.adapter.custody` claims core custody — that value is not
  representable.

## What the adapter does

- Holds whatever is held, in whatever legal form the operator is authorized to hold it.
- Executes the transitions the core asks for: deposit confirmed, release requested, released,
  refunded, dispute opened, dispute resolved.
- Is the only component that talks to a payment rail.

## Adapter descriptor

```json
{
  "schema_version": "0.2",
  "adapter_urn": "urn:x-sysruna:settlement:vroker/example-adapter@0.2.0",
  "display_name": "Example settlement adapter (reference)",
  "custody": "external",
  "modes": ["paid"],
  "currencies": ["USD_CENTS"],
  "events": ["deposit_confirmed", "release_requested", "released", "refunded", "dispute_opened", "dispute_resolved"],
  "idempotency_key": "settlement_event_id"
}
```

Full schema: [`../schemas/settlement-adapter.schema.json`](../schemas/settlement-adapter.schema.json).
A validated instance: [`../schemas/examples/settlement-adapter.json`](../schemas/examples/settlement-adapter.json).

`custody` has exactly two values:

| Value | Meaning | Typical modes |
| --- | --- | --- |
| `none` | nothing of value is held; completion is recorded, not paid out | `volunteer`, `credit` |
| `external` | an authorized third party holds and releases value outside this protocol | `paid` |

There is deliberately no `core` value. "The protocol holds your money" is not a thing it does.

## The interface the core assumes

An adapter is reached through its operator's own API. The core needs four operations, and their
names are stable because a receipt refers to them:

| Operation | Input | Output |
| --- | --- | --- |
| `deposit_confirmed` | task id, amount, currency, external reference | receipt |
| `release_requested` | task id, milestone id, verification receipt digest | receipt |
| `released` / `refunded` | task id, amount, external reference | receipt |
| `dispute_opened` / `dispute_resolved` | task id, reason code, resolution | receipt |

Every operation is idempotent on `idempotency_key`. A retried call after a network failure must
return the same receipt, not move value twice.

## What the core sends and what it must never send

**Sends:** task id, milestone id, amounts as integers in minor units, currency code, digests of
verification evidence, and a receipt id. Nothing personal, no bank details, no card data.

**Never sends:** an account number, a card number, a person's name, a credential, or a raw
document. If an adapter needs identity information, it collects it from its own user under its own
policy — the protocol does not carry it.

## Writing an adapter

An adapter is not part of this repository. Publish your descriptor under a URN you control, pin
its digest in the manifest, and state in your own documentation:

1. your legal entity and the jurisdiction you operate in;
2. which regulatory status you hold for each mode you support;
3. how a dispute reaches a human at your end and within what time;
4. what you do with the data you collect.

A manifest that points at an adapter whose operator cannot answer those four questions is a
manifest nobody should bid on — and the audit trail now makes that visible instead of implicit.
