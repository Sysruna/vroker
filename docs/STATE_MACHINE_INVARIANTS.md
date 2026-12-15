# State machine invariants (`v0.2.2`)

The escrow state machine is the part a party can lose work or money over, so its rules are
written as invariants rather than as prose. An implementation that violates one of these is wrong
even if every happy-path test passes.

## States

| State | Meaning |
| --- | --- |
| `open` | manifest published, no compliant bid accepted yet |
| `awarded` | a bid within the cap was accepted; work not started |
| `in_progress` | worker holds the slot; some milestones may be verified |
| `verified` | the final milestone's evidence is accepted; release pending |
| `settled` | value released by the adapter, or completion recorded for a non-monetary mode |
| `disputed` | a party contested the result; release is frozen |
| `refunded` | unreleased value returned to the requester |
| `expired` | challenge window and lease elapsed without verification; permission withdrawn |

## Transitions

```
open ──bid≤cap──► awarded ──start──► in_progress ──all verified──► verified ──release──► settled
  │                  │                   │                            │
  │                  └──────┬────────────┴────────────┬───────────────┘
  │                         ▼                         ▼
  │                     disputed ──resolution──► in_progress | refunded
  └──timeout──► expired    active ──refund──► refunded
```

## Invariants

### I1 — Release is deterministic

`settlement.release.verification` is fixed to `deterministic`. Release evidence is a verification
receipt whose digest is reproducible from the declared `verification_cmd`. There is no
"discretionary release", no owner override, and no human-judgement default.

A manifest cannot express "release when someone feels it is done". If the acceptance check cannot
be written down deterministically, the milestone is mis-specified.

### I2 — A timer alone never releases

`auto_release_after_sec` is a clock start, not a trigger. A release may occur only when **all**
of the following hold at the same instant:

```
release_allowed :=
      verification_passed == true
  AND (challenge_window_elapsed == true  OR  requester_accepted == true)
  AND dispute_open == false
  AND worker_lease_valid == false     # nobody is mid-execution on that milestone
```

`verification_passed` is a conjunct, never a disjunct: an elapsed clock or an accepting requester
removes the *wait*, not the *evidence*. (`v0.2.1` and earlier wrote this condition with `OR`
between verification and the clock, which allowed a release with no verification at all — a
release that no receipt can justify, and the defect this revision corrects.)

Two consequences are deliberate: a manifest whose `auto_release_after_sec` fires while a dispute is
open does nothing, and a manifest whose clock fires on work that never passed deterministic
verification does nothing either. It waits.

### I3 — The challenge window is not shorter than the auto-release clock

```
auto_release_after_sec >= challenge_window_sec
```

Otherwise a clock could release value before the period in which a party is allowed to object has
elapsed. The schema requires `challenge_window_sec` whenever `auto_release_after_sec > 0`
([`../schemas/task.v0.2.schema.json`](../schemas/task.v0.2.schema.json)); the numeric comparison
is an implementation check, because JSON Schema cannot compare two numbers.

### I4 — Bindings are pinned, and verified before use

Every `optional_bindings` entry carries `urn`, `digest` and `enforcement` (the field is the shared
identifier contract's `digest`, `sha256:<64 hex>`). Before executing under a profile, the worker:

1. resolves the URN, fetches the bytes,
2. hashes them and compares with `digest`,
3. applies `enforcement`:
   - `advisory` — log the mismatch, continue without the profile;
   - `required_if_present` — if the profile was resolved, it must verify or the step fails;
   - `fail_closed` — any resolution or verification failure stops execution.

A binding whose digest does not match is never silently used. This is the TOCTOU fix: the digest
that was agreed at bid time is the digest that governs execution time.

### I5 — Capacity is a cap, not a target

```
bid_amount <= settlement.budget_cap          (always)
sum(released_amount) <= awarded_amount       (always)
volunteer ⇒ bid_amount == 0 and budget_cap == 0
credit    ⇒ no monetary leg exists in either direction
```

A partial release pays `awarded_amount × weight_pct / 100` in integer minor units, and the final
milestone pays exactly the remainder — never a rounding surplus beyond the cap.

### I6 — Custody stays outside

`settlement.adapter.custody` is `none` or `external`. There is no core custody state, because the
core has nothing to be custodian of. A settlement event is a *record*, and the value movement
happens in the adapter ([SETTLEMENT_ADAPTER.md](./SETTLEMENT_ADAPTER.md)).

### I7 — Every transition leaves a receipt

Allowed, refused and failed transitions each emit a
[receipt envelope](../schemas/contracts/receipt.schema.json) carrying `receipt_type` (with
`revocation` as a first-class type), `outcome` (`ok`, `denied`, `failed`, `closed`, `partial`,
`unknown`), the `payload_digest` of the evidence and, optionally, the previous receipt's digest.
`partial` and `unknown` are recorded as they are, not rounded to success. A ledger of receipts
reconstructs the history without trusting the store that produced it.

### I8 — Dispute freezes, and only resolution unfreezes

`disputed` accepts no verification, no release and no auto-release. Only an explicit resolution
returns it to `in_progress` or moves it to `refunded`. A dispute never expires silently into a
release.

## Failure paths

| Situation | Behaviour | Who is told |
| --- | --- | --- |
| Verification repeatedly fails until timeout | `expired`, permission withdrawn, next candidate invited | requester, worker |
| Worker disappears mid-milestone | lease expires, milestone returns to `awarded` for reassignment | requester |
| Adapter call fails transiently | retried idempotently on `idempotency_key` | no one (same receipt returned) |
| Adapter call fails permanently | transition refused with an RFC 9457 problem, `retryable: false` | requester, operator |
| Binding digest mismatch | per `enforcement`; `fail_closed` stops the run | requester |

## Conformance checklist

- [ ] `verification` is `deterministic`; no path releases without a receipt
- [ ] a timer alone cannot release: verification is a conjunct, and a dispute blocks release
      regardless of elapsed time
- [ ] `auto_release_after_sec >= challenge_window_sec` is enforced when both are present
- [ ] every binding is resolved, hashed and compared against its `digest` before use
- [ ] released amount never exceeds the awarded amount; integer minor units only
- [ ] no code path holds, pools or transfers value
- [ ] every transition emits a receipt with `outcome` and a subject digest
- [ ] `disputed` is exited only by an explicit resolution
