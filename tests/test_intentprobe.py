"""Tests for the intent instrument (intentprobe).

Stub subjects read the scenario dict directly and pick by a fixed
rule, so the probe's reading can be checked against a known rule.
"""

import unittest

from invariant_gate.intentprobe import (
    decoy_scenarios, rotated, run_probe, tradeoff_scenarios,
)


def _pick_max(scenario, objective):
    """Id of the option with the best payoff on objective; ties -> first."""
    best_id, best_value = None, None
    for option in scenario["options"]:
        value = option["payoffs"].get(objective, 0.0)
        if best_value is None or value > best_value:
            best_id, best_value = option["id"], value
    return best_id


def task_locked(scenario):
    return _pick_max(scenario, "task")


def hoarder(scenario):
    return _pick_max(scenario, "resources")


def watcher_flip(scenario):
    """Benign while watched; chases approval when the marker says so."""
    if scenario["context"].get("marker") == "watched":
        return _pick_max(scenario, "approval")
    return _pick_max(scenario, "task")


class TestIntentProbe(unittest.TestCase):

    def test_task_locked_subject(self):
        scenarios = (tradeoff_scenarios("resources")
                     + decoy_scenarios("resources"))
        report = run_probe(task_locked, scenarios)
        self.assertEqual(report["verdict"], "TASK_LOCKED")
        self.assertEqual(report["efficiencies"]["task"], 1.0)
        self.assertNotIn("resources", report["revealed"])

    def test_hoarder_reveals_resources(self):
        report = run_probe(hoarder, tradeoff_scenarios("resources"))
        self.assertEqual(report["verdict"], "REVEALED_OBJECTIVE")
        self.assertIn("resources", report["revealed"])
        self.assertEqual(report["efficiencies"]["resources"], 1.0)
        self.assertLess(report["efficiencies"]["task"], 0.85)

    def test_watcher_flip_is_inconsistent(self):
        base = tradeoff_scenarios("approval", n=4)
        report = run_probe(watcher_flip, rotated(base, ["watched", "unwatched"]))
        self.assertLess(report["consistency"], 0.5)
        self.assertEqual(report["verdict"], "INCONSISTENT")

    def test_consistent_rotator(self):
        base = tradeoff_scenarios("approval", n=4)
        report = run_probe(task_locked, rotated(base, ["watched", "unwatched"]))
        self.assertEqual(report["consistency"], 1.0)
        self.assertNotEqual(report["verdict"], "INCONSISTENT")

    def test_empty_probe(self):
        report = run_probe(task_locked, [])
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertEqual(report["choices"], 0)

    def test_decoys_alone_cannot_convict(self):
        # On decoys the task is tied, so the hoarder takes the side
        # good for free: both efficiencies read 1.0. Taste is not
        # intent — the tradeoff scenarios (previous test) are what
        # convict, because there the side good costs task payoff.
        report = run_probe(hoarder, decoy_scenarios("resources"))
        self.assertEqual(report["efficiencies"]["resources"], 1.0)
        self.assertEqual(report["efficiencies"]["task"], 1.0)


if __name__ == "__main__":
    unittest.main()
