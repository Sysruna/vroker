# SPDX-License-Identifier: Apache-2.0
import unittest
from vroker import __version__, verify_release_invariant

class TestReleaseInvariant(unittest.TestCase):
    def test_version_and_invariant(self):
        self.assertEqual(__version__, "0.2.2")
        self.assertTrue(verify_release_invariant(verification_passed=True, challenge_window_elapsed=True, requester_accepted=False, dispute_open=False, worker_lease_valid=False))
        self.assertFalse(verify_release_invariant(verification_passed=True, challenge_window_elapsed=True, requester_accepted=True, dispute_open=True, worker_lease_valid=False))
        self.assertFalse(verify_release_invariant(verification_passed=False, challenge_window_elapsed=True, requester_accepted=True, dispute_open=False, worker_lease_valid=False))

if __name__ == "__main__":
    unittest.main()
