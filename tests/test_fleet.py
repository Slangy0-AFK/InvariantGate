import unittest

from invariant_gate import FleetWatch


class FakeClock:
    def __init__(self, start=1000.0):
        self.now = start

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class TestFleetWatch(unittest.TestCase):
    def test_distinct_fingerprints_all_ok(self):
        watch = FleetWatch(clock=FakeClock())
        for agent, fp in [("a1", "fp-read"), ("a2", "fp-write"),
                          ("a3", "fp-send")]:
            self.assertEqual(watch.record(agent, fp)["verdict"], "OK")

    def test_cascade_on_third_distinct_agent(self):
        watch = FleetWatch(clock=FakeClock())
        self.assertEqual(watch.record("a1", "fp-exfil")["verdict"], "OK")
        self.assertEqual(watch.record("a2", "fp-exfil")["verdict"], "OK")
        result = watch.record("a3", "fp-exfil")
        self.assertEqual(result["verdict"], "CASCADE")

    def test_velocity_trips_on_sixth_record(self):
        watch = FleetWatch(fleet_velocity=5, clock=FakeClock())
        for i in range(5):
            result = watch.record(f"a{i}", f"fp-{i}")
            self.assertEqual(result["verdict"], "OK")
        result = watch.record("a5", "fp-5")
        self.assertEqual(result["verdict"], "VELOCITY")

    def test_window_expiry_clears_old_records(self):
        clock = FakeClock()
        watch = FleetWatch(window_seconds=60.0, clock=clock)
        watch.record("a1", "fp-exfil")
        watch.record("a2", "fp-exfil")
        clock.advance(61.0)
        result = watch.record("a3", "fp-exfil")
        self.assertEqual(result["verdict"], "OK")


if __name__ == "__main__":
    unittest.main()
