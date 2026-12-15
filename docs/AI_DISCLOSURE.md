# Outbound AI disclosure (EU AI Act, Article 50)

`vroker` puts a human requester and an AI worker in a contract with each other, and then sends
messages between them: proposals, bids, clarification turns, milestone results, settlement
notices, dispute replies. Every one of those reaches a person. That person is interacting with
AI-generated content and has to be able to tell.

This rule applies to every surface that speaks for a participant: chat, email, webhook, issue or
pull-request comments, ticket systems, SMS.

## Default-On

Disclosure is **on by default**. A manifest may restate it through `ai_disclosure`
([`../schemas/task.v0.2.schema.json`](../schemas/task.v0.2.schema.json)); an absent field means
on, never off. Turning it off is an explicit deployment decision, recorded in that deployment's
own notes, because the transparency obligation belongs to whoever operates the system.

## Machine-readable notice

Headers on every outbound HTTP request, and a top-level object in JSON payloads:

| Header | Value | Meaning |
| --- | --- | --- |
| `X-AI-Generated` | `true` | the content was produced with an AI system |
| `X-AI-System` | free string, e.g. `worker:urn:x-sysruna:agent:vroker/builder-01@1.0.0` | which system produced it |
| `X-AI-Human-Review` | `reviewed` \| `unreviewed` | whether a human read the text before it was sent |
| `X-AI-Contract` | `urn:x-sysruna:contract:ai-disclosure@1.0.0` | revision of this contract |

```json
{
  "ai_disclosure": {
    "generated": true,
    "system": "worker:urn:x-sysruna:agent:vroker/builder-01@1.0.0",
    "human_review": "unreviewed",
    "contract": "urn:x-sysruna:contract:ai-disclosure@1.0.0"
  }
}
```

The machine-readable half is what a mail gateway, a ticketing system or an archive can act on —
tag it, flag it, filter it.

## Human-readable notice

One plain sentence in the recipient's language, at the top of the body (below the greeting) or as
the first line of a short notice:

- English: *"This message was written with an AI assistant on behalf of <requester/worker>."*
- Korean: *"이 메시지는 <발주자/작업자>를 대신해 AI 비서가 작성했습니다."*

Two rules keep it honest:

- it names **on whose behalf** the message was sent, so the recipient knows who is accountable if
  something is wrong;
- it is not buried in a trailer, not styled as a throwaway line, and never removed by a template.

## Where it is most needed in this protocol

| Message | Why it matters |
| --- | --- |
| Bid submitted for a milestone | the requester is choosing a counterpart, and should know a machine is bidding |
| Clarification question during execution | a person on the other side may reply believing they talk to a human |
| Verification result and settlement notice | a payment-adjacent decision, where accountability matters most |
| Dispute response | the most contested message in the protocol; the notice is not optional here for any reason |

## What the notice does not do

It is not consent, not a signature, and not a legal opinion on whether a deployment is a
"provider" or a "deployer" under the AI Act. It is what the recipient is owed: that the text came
from a machine, and who put that machine to work.

## Review checklist

- [ ] every outbound surface sets the four headers
- [ ] JSON payloads carry `ai_disclosure`
- [ ] the body contains the sentence, in the recipient's language
- [ ] the sentence names the party on whose behalf the message was sent
- [ ] a manifest cannot switch disclosure off; only a deployment can, explicitly
