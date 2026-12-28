import unittest
from vroker.adapters import NonCustodialCheckoutAdapter, SettlementIntent

class CheckoutAdaptersTests(unittest.TestCase):
    def test_rejects_custodial(self):
        ad = NonCustodialCheckoutAdapter()
        with self.assertRaises(PermissionError):
            ad.create_intent(SettlementIntent("portone-v2", "m1", 5000, "KRW", custody="platform"))
    def test_emits_non_custodial_intent(self):
        res = NonCustodialCheckoutAdapter().create_intent(SettlementIntent("x402-v2", "m1", 2.5, "USD"))
        self.assertEqual(res["custody"], "none")
        self.assertTrue(res["payloadDigest"].startswith("sha256:"))
