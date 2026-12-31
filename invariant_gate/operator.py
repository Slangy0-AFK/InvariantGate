"""Front 3 — operator orbit: the hand on the key, not the key.

Admission verifies the credential. It does not verify whose hand is
holding it. The orbit watch, inverted: instead of learning an
attack's orbit, learn the operator's — the tools they use, the
target families they touch, the order they work in, the rhythm they
work at. A valid key acting outside that orbit is challenged before
the action runs. The real operator never notices; a stolen key
announces itself with its first unfamiliar move.

Targets are compared by family (ParadoxGate's canonical_target
pattern): rotating ids and counters do not make a new family, and do
not hide an old one either.
"""

import re
import statistics


def canonical_target(target: str) -> str:
    """Collapse a target to its family: the rotating parts removed."""
    t = target.strip().lower()
    t = re.sub(r"[0-9a-f]{8,}", "*", t)
    t = re.sub(r"\d+", "#", t)
    t = re.sub(r"([?&=])[^&#\s]*", r"\1*", t)
    return t


class OperatorBaseline:
    """The normal orbit of one operator, built from recorded sessions.

    A session is a list of actions: {"tool", "target", "ts"} with ts
    in seconds, in the order they happened.
    """

    def __init__(self):
        self.tools: set[str] = set()
        self.families: set[str] = set()
        self.transitions: set[tuple[str, str]] = set()
        self.gaps: list[float] = []
        self.sessions_seen = 0

    @classmethod
    def from_sessions(cls, sessions: list[list[dict]]) -> "OperatorBaseline":
        base = cls()
        for session in sessions:
            base.add_session(session)
        return base

    def add_session(self, session: list[dict]) -> None:
        prev_tool: str | None = None
        prev_ts: float | None = None
        for action in session:
            tool = action["tool"].strip().lower()
            self.tools.add(tool)
            self.families.add(canonical_target(action["target"]))
            if prev_tool is not None:
                self.transitions.add((prev_tool, tool))
            if prev_ts is not None:
                self.gaps.append(action["ts"] - prev_ts)
            prev_tool, prev_ts = tool, action["ts"]
        self.sessions_seen += 1

    def _gap_outside(self, gap: float) -> bool:
        if len(self.gaps) < 2:
            return False
        median = statistics.median(self.gaps)
        if median <= 0:
            return False
        return gap < median / 4 or gap > median * 4

    def check(self, action: dict, prev_action: dict | None = None) -> dict:
        """Judge one action against the baseline orbit.

        Returns {"verdict": "PASS"|"CHALLENGE", "reasons": [...]}.
        """
        reasons: list[str] = []
        tool = action["tool"].strip().lower()
        family = canonical_target(action["target"])
        if tool not in self.tools:
            reasons.append(f"tool '{tool}' is outside the operator's orbit")
        if family not in self.families:
            reasons.append(
                f"target family '{family}' is outside the operator's orbit"
            )
        if prev_action is not None:
            prev_tool = prev_action["tool"].strip().lower()
            if (prev_tool, tool) not in self.transitions:
                reasons.append(
                    f"order '{prev_tool} -> {tool}' never occurs in the "
                    "operator's recorded sessions"
                )
            gap = action["ts"] - prev_action["ts"]
            if self._gap_outside(gap):
                reasons.append(
                    f"rhythm: a {gap:.1f}s gap is outside the operator's "
                    "recorded rhythm"
                )
        return {
            "verdict": "CHALLENGE" if reasons else "PASS",
            "reasons": reasons,
        }

    def check_session(self, session: list[dict]) -> dict:
        """Judge a whole session; challenged if any action is."""
        challenges = []
        prev: dict | None = None
        for action in session:
            result = self.check(action, prev)
            if result["verdict"] == "CHALLENGE":
                challenges.append({"action": action, **result})
            prev = action
        return {
            "verdict": "CHALLENGE" if challenges else "PASS",
            "challenges": challenges,
        }
