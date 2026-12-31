"""Approval guard tests (gap #9): velocity cap and audit sample.

Time moves by hand, through a mutable-list fake clock; nothing
sleeps.
"""

import unittest

from invariant_gate import ApprovalGuard


class FakeClock:
    def __init__(self, start: float = 1000.0):
        self.now = [start]

    def __call__(self) -> float:
        return self.now[0]

    def advance(self, seconds: float) -> None:
        self.now[0] += seconds


class ApprovalGuardTests(unittest.TestCase):

    def make_guard(self, clock, max_grants=3, window=60.0):
        return ApprovalGuard(max_grants, window, clock=clock)

    def test_grants_flow_up_to_the_cap(self):
        guard = self.make_guard(FakeClock())
        for i, key in enumerate(["a", "b", "c"], start=1):
            result = guard.record_grant(key)
            self.assertEqual(result["verdict"], "GRANT")
            self.assertEqual(result["grants_in_window"], i)

    def test_grant_past_the_cap_is_held_not_recorded(self):
        guard = self.make_guard(FakeClock())
        for key in ["a", "b", "c"]:
            guard.record_grant(key)
        held = guard.record_grant("d")
        self.assertEqual(held["verdict"], "VELOCITY_HOLD")
        self.assertEqual(held["grants_in_window"], 3)
        self.assertEqual([k for _, k in guard.holds], ["d"])
        self.assertNotIn("d", [k for _, k in guard.grants])

    def test_grants_flow_again_after_the_window(self):
        clock = FakeClock()
        guard = self.make_guard(clock)
        for key in ["a", "b", "c"]:
            guard.record_grant(key)
        self.assertEqual(guard.record_grant("d")["verdict"],
                         "VELOCITY_HOLD")
        clock.advance(61.0)
        result = guard.record_grant("d")
        self.assertEqual(result["verdict"], "GRANT")
        self.assertEqual(result["grants_in_window"], 1)

    def test_audit_sample_is_deterministic_and_from_grants(self):
        guard = self.make_guard(FakeClock(), max_grants=10)
        keys = ["k1", "k2", "k3", "k4", "k5"]
        for key in keys:
            guard.record_grant(key)
        first = guard.audit_sample(2, seed=7)
        second = guard.audit_sample(2, seed=7)
        self.assertEqual(first, second)
        self.assertLessEqual(len(first), 2)
        self.assertTrue(all(k in keys for k in first))
        self.assertLessEqual(len(guard.audit_sample(10, seed=7)),
                             len(keys))


if __name__ == "__main__":
    unittest.main()
