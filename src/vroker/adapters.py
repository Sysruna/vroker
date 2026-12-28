# SPDX-License-Identifier: Apache-2.0
"""Non-custodial external settlement adapter interfaces (custody == 'none')."""
from __future__ import annotations
import hashlib, json
from dataclasses import dataclass
from typing import Any

SUPPORTED_PROTOCOLS = ("ucp-v1", "x402-v2", "portone-v2")

@dataclass(frozen=True)
class SettlementIntent:
    protocol: str
    merchant_id: str
    amount: int | float
    currency: str
    custody: str = "none"

class NonCustodialCheckoutAdapter:
    def create_intent(self, intent: SettlementIntent) -> dict[str, Any]:
        if intent.custody != "none":
            raise PermissionError("custodial_settlement_prohibited")
        if intent.protocol not in SUPPORTED_PROTOCOLS:
            raise ValueError(f"unsupported_protocol:{intent.protocol}")
        if not intent.merchant_id or intent.amount <= 0:
            raise ValueError("invalid_merchant_or_amount")
        payload = {
            "protocol": intent.protocol,
            "merchantId": intent.merchant_id,
            "amount": intent.amount,
            "currency": intent.currency.upper(),
            "custody": "none",
        }
        digest = "sha256:" + hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        return {**payload, "payloadDigest": digest}
