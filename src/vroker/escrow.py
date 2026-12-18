# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any

from vroker.validator import validate_task_manifest


@dataclass
class Bid:
    worker_id: str
    bid_amount: int


@dataclass
class VerificationReceipt:
    milestone_id: str
    passed: bool
    evidence_hash: str


@dataclass
class EscrowContract:
    manifest: dict[str, Any]
    status: str = "open"
    awarded_worker: str | None = None
    awarded_amount: int = 0
    released_amount: int = 0
    verified_milestones: set[str] = field(default_factory=set)
    dispute_open: bool = False
    worker_lease_valid: bool = False
    requester_accepted: bool = False
    challenge_window_elapsed: bool = False
    idempotency_log: dict[str, tuple[str, int]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        errs = validate_task_manifest(self.manifest)
        if errs:
            raise ValueError("; ".join(errs))

    @property
    def mode(self) -> str:
        return self.manifest["settlement"]["mode"]

    @property
    def budget_cap(self) -> int:
        return self.manifest["settlement"]["budget_cap"]

    def accept_bid(self, bid: Bid) -> None:
        if self.status != "open":
            raise RuntimeError(f"Cannot accept bid in state {self.status}")
        if bid.bid_amount < 0 or bid.bid_amount > self.budget_cap:
            raise ValueError(f"Bid {bid.bid_amount} exceeds budget cap {self.budget_cap}")
        if self.mode == "volunteer" and bid.bid_amount != 0:
            raise ValueError("Volunteer task bids must be 0")
        self.awarded_worker = bid.worker_id
        self.awarded_amount = bid.bid_amount
        self.status = "awarded"

    def submit_receipt(self, receipt: VerificationReceipt) -> int:
        if self.status not in {"awarded", "in_progress"}:
            raise RuntimeError(f"Cannot verify milestone in state {self.status}")
        if not receipt.passed:
            return 0
        milestones = {m["id"]: m for m in self.manifest["milestones"]}
        if receipt.milestone_id not in milestones:
            raise KeyError(f"Unknown milestone: {receipt.milestone_id}")
        if receipt.milestone_id in self.verified_milestones:
            return 0

        self.verified_milestones.add(receipt.milestone_id)
        weight_pct = milestones[receipt.milestone_id]["weight_pct"]

        if len(self.verified_milestones) == len(milestones):
            payout = self.awarded_amount - self.released_amount
            self.released_amount = self.awarded_amount
            self.status = "settled"
        else:
            payout = (self.awarded_amount * weight_pct) // 100
            self.released_amount += payout
            self.status = "in_progress"
        return payout

    def open_dispute(self) -> None:
        if self.status in {"settled", "refunded"}:
            raise RuntimeError(f"Cannot dispute finalized contract ({self.status})")
        self.status = "disputed"

    def refund_unreleased(self) -> int:
        if self.status == "settled":
            return 0
        refund = self.awarded_amount - self.released_amount
        self.status = "refunded"
        return refund


def verify_release_invariant(
    *,
    verification_passed: bool,
    challenge_window_elapsed: bool,
    requester_accepted: bool,
    dispute_open: bool,
    worker_lease_valid: bool,
) -> bool:
    """Enforce Sysruna v0.2.2 deterministic escrow release invariant."""
    return (
        bool(verification_passed)
        and (bool(challenge_window_elapsed) or bool(requester_accepted))
        and not bool(dispute_open)
        and not bool(worker_lease_valid)
    )
