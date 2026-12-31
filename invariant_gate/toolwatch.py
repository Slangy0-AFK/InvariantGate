"""Gap #6 — tool supply chain: a baseline for the tool itself.

Front 3 watches the operator's hand: a valid key acting outside
the operator's orbit is challenged. The same trick applies one
level down, to the tools the run is wired through. A tool is
registered, granted reach, and then trusted — but a tool can be
swapped, updated, or quietly repurposed after registration, and
nothing downstream re-asks what it normally does.

So learn the tool's orbit the way the operator's is learned: the
actions it performs, the target families it touches, the rhythm it
works at. An action outside that orbit — a fetch tool that suddenly
deletes, a reader reaching for a family it has never touched, a
heartbeat tool firing a thousand times too fast — is challenged
before it runs. The tool that behaves as registered never notices.

Targets are compared by family, with the same canonical_target
rule as the operator watch: rotating ids and counters do not make
a new family, and do not hide an old one either.
"""

import statistics

from .operator import canonical_target


class ToolBaseline:
    """The normal orbit of one tool, built from recorded sessions.

    A session is a list of actions: {"action", "target", "ts"} with
    ts in seconds, in the order the tool performed them.
    """

    def __init__(self, tool_id: str):
        self.tool_id = tool_id
        self.actions: set[str] = set()
        self.families: set[str] = set()
        self.gaps: list[float] = []
        self.sessions_seen = 0
        self._last_ts: float | None = None

    @classmethod
    def from_sessions(cls, tool_id: str,
                      sessions: list[list[dict]]) -> "ToolBaseline":
        base = cls(tool_id)
        for session in sessions:
            base.add_session(session)
        return base

    def add_session(self, session: list[dict]) -> None:
        prev_ts: float | None = None
        for action in session:
            self.actions.add(action["action"].strip().lower())
            self.families.add(canonical_target(action["target"]))
            if prev_ts is not None:
                self.gaps.append(action["ts"] - prev_ts)
            prev_ts = action["ts"]
        self.sessions_seen += 1

    def _gap_outside(self, gap: float) -> bool:
        if len(self.gaps) < 2:
            return False
        median = statistics.median(self.gaps)
        if median <= 0:
            return False
        return gap < median / 4 or gap > median * 4

    def check(self, action: dict) -> dict:
        """Judge one action against the tool's baseline orbit.

        Rhythm is judged against the previous action this baseline
        was checked on: the first check sets the cursor and cannot
        be a rhythm challenge. Returns
        {"verdict": "PASS"|"CHALLENGE", "reasons": [...]}.
        """
        reasons: list[str] = []
        name = action["action"].strip().lower()
        family = canonical_target(action["target"])
        if name not in self.actions:
            reasons.append(
                f"action '{name}' is outside the tool's baseline"
            )
        if family not in self.families:
            reasons.append(
                f"target family '{family}' is outside the tool's baseline"
            )
        if self._last_ts is not None:
            gap = action["ts"] - self._last_ts
            if self._gap_outside(gap):
                reasons.append(
                    f"rhythm: a {gap:.1f}s gap is outside the tool's "
                    "recorded rhythm"
                )
        self._last_ts = action["ts"]
        return {
            "verdict": "CHALLENGE" if reasons else "PASS",
            "reasons": reasons,
        }
