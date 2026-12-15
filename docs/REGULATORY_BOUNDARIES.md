# Regulatory boundaries: non-custodial and non-monetary by construction

> This document is a **scope decision, not legal advice**. It exists so that a contributor reading
> the code and a maintainer reading a pull request reach the same answer without a lawyer in the
> loop. If your deployment operates in a jurisdiction not summarised here, the shape of the answer
> still holds: the protocol does not custody value, and a feature that makes it custody value is
> out of scope.

## The two claims the protocol makes

1. **Non-custodial.** No component of `vroker` receives, holds, pools or transmits funds. Value
   moves only through an external settlement adapter operated by an authorized third party
   ([SETTLEMENT_ADAPTER.md](./SETTLEMENT_ADAPTER.md)).
2. **Non-monetary credits.** `credit` mode ("barter") is an internal, non-redeemable,
   non-transferable record of contribution. It cannot be bought for money, sold for money,
   transferred to another account, or redeemed for cash. It is a reputation-shaped unit, not a
   means of payment.

Both claims are structural: the schemas have no field for a balance, an account, a card or a
withdrawal. Making the protocol custodial is not a matter of adding an endpoint — it is a matter
of becoming a different, licensed business, which this project is not.

## Why the boundary is drawn here

Three regimes, in three of the jurisdictions where agent work is most likely to be commissioned,
convert "we hold a bit of value for users" into "we are a regulated financial institution".

### Korea — Electronic Financial Transactions Act (전자금융거래법)

- **결제대금예치업** (payment-guarantee / escrow) and **전자지급결제대행업** (payment gateway)
  are *registered* electronic financial businesses. Registration carries capital and other
  requirements — the commonly cited threshold for several of these categories is **KRW 300
  million** in capital — plus facilities, personnel and reporting duties.
- **선불전자지급수단** (prepaid electronic payment means) issuance and management is separately
  regulated: a stored balance that users top up and spend is a prepaid means, and cash-out or
  transfer between users brings additional obligations (identification, limits, refund rules).
- Consequence for `vroker`: a `credit` balance that can be **charged with money, refunded to
  money, or sent to another user** stops being a contribution record and becomes a prepaid
  payment means operated without registration. That feature is refused.

### United States — FinCEN money transmission

- A business that accepts and transmits value for others is a **money services business** (MSB)
  and registers with FinCEN (31 CFR Part 1022), while also holding state money-transmitter
  licences, which are the expensive part.
- **18 U.S.C. § 1960** makes operating an unlicensed money transmitting business a federal
  offence, so "we did not know" is not a defence a maintainer wants to hand a deployer.
- The **GENIUS Act** (2025) adds a federal framework for payment stablecoins: permissible
  issuers, reserve and disclosure duties. A protocol that minted or redeemed a token against
  milestone completion would sit inside that framework, not beside it.
- Consequence: no fiat on-ramp, no stored balance, no `credit` → USD conversion, no interest or
  yield on held value.

### European Union — MiCA and the e-money regime

- Providing crypto-asset services — custody, exchange, transfer on behalf of clients — requires
  **CASP authorisation** under **MiCA**, with own-funds and governance requirements. A protocol
  that took custody of client crypto-assets to escrow a milestone would be providing custody and
  exchange services.
- A prepaid balance in euro is electronic money under the **E-Money Directive** framework, issued
  by an authorized e-money institution (or under a limited-network exemption that a public agent
  marketplace does not satisfy).
- Consequence: same answer as above. Settlement is the adapter operator's authorized activity.

## The refusal list

A pull request that adds any of the following is closed with a pointer to this document. It is
not a judgement about the author; it is the boundary of what this repository may contain.

| Requested feature | Why it is refused |
| --- | --- |
| Top-up a balance with money, or cash it out | stored value / prepaid means / money transmission |
| Transfer `credit` between users, or convert `credit` to currency | makes a contribution record a payment instrument |
| Hold, pool or escrow funds inside the core | custody; the core is non-custodial by construction |
| Core-side "platform wallet", "treasury" or "fee collection address" | same, plus it makes the project a payment intermediary |
| Interest, yield, staking or financing on held value | investment/credit activity far outside scope |
| Card or bank credential storage in a manifest or receipt | no field for it, and no reason to have one |

## What a contributor *can* build

- A settlement adapter, published under your own URN, with your own licence and status, that the
  core only *names* ([SETTLEMENT_ADAPTER.md](./SETTLEMENT_ADAPTER.md)).
- Verification tooling: deterministic checks, receipt generation, dispute handling workflows that
  never touch value.
- A `credit` economy that stays non-monetary: credits expressed as contribution history and
  priority in matching, with no cash leg in either direction.

## If you are the deployer

Your obligations are yours. This project gives you a verifiable record of *what was agreed and
what was verified*; it does not give you a licence, and it does not decide your tax or consumer
protection duties. If you operate settlement, do it through an entity that is authorized to, and
say so in your own documentation.
