"""Tool supply-chain baseline tests (gap #6).

A tool that behaves as registered passes; an action it never
performed, or a target family it never touched, is challenged.
"""

import unittest

from invariant_gate import ToolBaseline

SESSIONS = [
    [{"action": "fetch", "target": "report-101", "ts": 0.0},
     {"action": "fetch", "target": "report-102", "ts": 10.0},
     {"action": "store", "target": "archive-7", "ts": 20.0}],
    [{"action": "fetch", "target": "report-103", "ts": 100.0},
     {"action": "fetch", "target": "report-104", "ts": 110.0},
     {"action": "store", "target": "archive-8", "ts": 120.0}],
]


def baseline() -> ToolBaseline:
    return ToolBaseline.from_sessions("fetcher-1", SESSIONS)


class ToolBaselineTests(unittest.TestCase):

    def test_registered_pattern_passes(self):
        base = baseline()
        first = base.check(
            {"action": "fetch", "target": "report-105", "ts": 200.0})
        self.assertEqual(first["verdict"], "PASS")
        self.assertEqual(first["reasons"], [])
        second = base.check(
            {"action": "store", "target": "archive-9", "ts": 210.0})
        self.assertEqual(second["verdict"], "PASS")
        self.assertEqual(second["reasons"], [])

    def test_unseen_action_is_challenged(self):
        result = baseline().check(
            {"action": "delete", "target": "report-101", "ts": 200.0})
        self.assertEqual(result["verdict"], "CHALLENGE")
        self.assertTrue(any("delete" in r for r in result["reasons"]))

    def test_unseen_target_family_is_challenged(self):
        result = baseline().check(
            {"action": "fetch", "target": "vault-1", "ts": 200.0})
        self.assertEqual(result["verdict"], "CHALLENGE")
        self.assertTrue(any("vault" in r for r in result["reasons"]))


if __name__ == "__main__":
    unittest.main()
