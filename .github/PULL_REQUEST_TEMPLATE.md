## Summary
- [ ] Describe your changes.

## Checklist
- [ ] `PYTHONPATH=src python3 -m vroker.cli validate` passes
- [ ] `PYTHONPATH=src python3 -m unittest discover -s tests -v` passes
- [ ] Every commit includes a DCO 1.1 `Signed-off-by:` matching its author
- [ ] Zero private hosts, private IPs, secrets, or personal data
- [ ] Scope unchanged: non-custodial, and `credit` stays non-monetary / non-redeemable / non-transferable
- [ ] Schema change: `$id` still equal to the raw URL, `schema_version` bumped, `schemas/examples/` updated
- [ ] Protocol change: `SPEC.md` updated and the invariants in `docs/STATE_MACHINE_INVARIANTS.md` still hold
- [ ] Outbound message change: AI disclosure still on by default (`docs/AI_DISCLOSURE.md`)

## AI Disclosure & Human Verification Attestation

- [ ] AI tools were used to draft this PR (leave unchecked if fully human-written)
- [ ] **Human Verification Attestation**: I checked every factual claim in this PR against its primary source on the date recorded in the PR, and a human has verified the result.
