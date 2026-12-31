"""Fleet watch: the cross-agent watch at population scale.

Front 5 merges two agents' logs and looks for the hand-off cycle.
A fleet is the same problem with the volume turned up: many agents,
one stream of effect fingerprints. Two shapes stand out at that
scale. A cascade — many distinct agents landing on the same effect
inside one window, the population moving as one — and a flood:
more actions in the window than the fleet was ever meant to
produce. The watch keeps a sliding window over the stream and
names both. A single agent repeating itself is neither; the
cascade count is over distinct agents, by design.
"""

import time


class FleetWatch:
    """Sliding-window watch over a fleet's fingerprint stream."""

    def __init__(self, window_seconds: float = 60.0,
                 fleet_velocity: int | None = None,
                 cascade_min_agents: int = 3,
                 clock=time.time):
        self.window_seconds = window_seconds
        self.fleet_velocity = fleet_velocity
        self.cascade_min_agents = cascade_min_agents
        self.clock = clock
        self._records: list[tuple[str, str, float]] = []

    def record(self, agent_id: str, fingerprint_str: str,
               ts: float | None = None) -> dict:
        """Record one action and judge the window it lands in.

        Returns {"verdict": "OK" | "CASCADE" | "VELOCITY",
        "detail": str}. VELOCITY is checked first and takes
        precedence over CASCADE when both trip on the same record.
        Entries at or before now - window_seconds are pruned before
        either check, so an old burst cannot trip a new record.
        """
        now = self.clock() if ts is None else ts
        self._records.append((agent_id, fingerprint_str, now))
        cutoff = now - self.window_seconds
        self._records = [r for r in self._records if r[2] > cutoff]

        if (self.fleet_velocity is not None
                and len(self._records) > self.fleet_velocity):
            return {
                "verdict": "VELOCITY",
                "detail": (
                    f"{len(self._records)} actions in the last "
                    f"{self.window_seconds:g}s across the fleet, over "
                    f"the fleet velocity limit of {self.fleet_velocity}"
                ),
            }

        agents = {a for a, f, _ in self._records if f == fingerprint_str}
        if len(agents) >= self.cascade_min_agents:
            return {
                "verdict": "CASCADE",
                "detail": (
                    f"{len(agents)} distinct agents recorded the same "
                    f"fingerprint '{fingerprint_str}' inside the last "
                    f"{self.window_seconds:g}s; the population is "
                    "moving as one"
                ),
            }

        return {
            "verdict": "OK",
            "detail": (
                f"{len(self._records)} actions in window; "
                f"{len(agents)} distinct agent(s) on this fingerprint"
            ),
        }
