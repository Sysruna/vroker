# SPDX-License-Identifier: Apache-2.0
import json
import unittest
from pathlib import Path

from vroker.escrow import Bid, EscrowContract, VerificationReceipt
from vroker.validator import validate_examples_dir, validate_task_manifest

ROOT = Path(__file__).resolve().parent.parent


class TestVrokerProtocol(unittest.TestCase):
    def test_all_example_manifests_valid(self):
        count, errors = validate_examples_dir(ROOT / "examples")
        self.assertEqual(count, 3)
        self.assertEqual(errors, [])

    def test_paid_milestone_escrow_full_lifecycle(self):
        manifest = json.loads((ROOT / "examples/paid-milestone-task.json").read_text(encoding="utf-8"))
        c = EscrowContract(manifest)
        # Reject bid over cap
        with self.assertRaises(ValueError):
            c.accept_bid(Bid(worker_id="agent-a", bid_amount=30000))

        c.accept_bid(Bid(worker_id="agent-a", bid_amount=20000))
        self.assertEqual(c.status, "awarded")
        # Failed verification releases 0
        self.assertEqual(c.submit_receipt(VerificationReceipt("m1-kickoff", False, "sha256:bad")), 0)
        # Passing milestones release 30% -> 40% -> remaining 30%
        self.assertEqual(c.submit_receipt(VerificationReceipt("m1-kickoff", True, "sha256:1")), 6000)
        self.assertEqual(c.submit_receipt(VerificationReceipt("m2-midpoint", True, "sha256:2")), 8000)
        self.assertEqual(c.submit_receipt(VerificationReceipt("m3-final", True, "sha256:3")), 6000)
        self.assertEqual(c.status, "settled")
        self.assertEqual(c.released_amount, 20000)

    def test_volunteer_and_credit_modes(self):
        vol = json.loads((ROOT / "examples/volunteer-oss-task.json").read_text(encoding="utf-8"))
        vc = EscrowContract(vol)
        vc.accept_bid(Bid(worker_id="gpu-donor-1", bid_amount=0))
        self.assertEqual(vc.submit_receipt(VerificationReceipt("m1-review", True, "sha256:v1")), 0)
        self.assertEqual(vc.status, "settled")

        cred = json.loads((ROOT / "examples/credit-barter-task.json").read_text(encoding="utf-8"))
        cc = EscrowContract(cred)
        cc.accept_bid(Bid(worker_id="barter-node-2", bid_amount=400))
        self.assertEqual(cc.submit_receipt(VerificationReceipt("m1-eval", True, "sha256:c1")), 400)
        self.assertEqual(cc.status, "settled")

    def test_dispute_freezes_payout_and_allows_refund(self):
        manifest = json.loads((ROOT / "examples/paid-milestone-task.json").read_text(encoding="utf-8"))
        c = EscrowContract(manifest)
        c.accept_bid(Bid(worker_id="agent-b", bid_amount=10000))
        c.submit_receipt(VerificationReceipt("m1-kickoff", True, "sha256:1"))
        c.open_dispute()
        with self.assertRaises(RuntimeError):
            c.submit_receipt(VerificationReceipt("m2-midpoint", True, "sha256:2"))
        self.assertEqual(c.refund_unreleased(), 7000)
        self.assertEqual(c.status, "refunded")

    def test_invalid_milestone_sum_rejected(self):
        bad = {
            "spec_version": "0.1.0-alpha",
            "task_id": "bad-sum",
            "title": "Bad milestone weights",
            "settlement": {"mode": "paid", "currency": "USD_CENTS", "budget_cap": 1000},
            "milestones": [{"id": "m1", "title": "Only 50%", "weight_pct": 50, "verification_cmd": "true"}],
        }
        errs = validate_task_manifest(bad)
        self.assertTrue(any("100" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
