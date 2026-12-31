"""Front 5 — cross-agent watch: coordination leaves a cycle.

Two agents coordinating around the gates can each look clean alone.
Coordination spends communication, and communication has a floor:
to hand work back and forth, the agents must touch the same targets
in turn. The watch merges two agents' logs into one timeline and
looks for the hand-off cycle — the same target family passed
A -> B -> A -> B. Neither agent's own log shows a cycle; the merged
log cannot hide it.

Research track, as the scope states: crude-to-moderate coordination
is the target. Sophisticated collusion under the communication floor
is the transfer wall in new clothes — open, and recorded as open.
"""

from .operator import canonical_target


def _timeline(log_a: list[dict], log_b: list[dict]) -> list[dict]:
    merged = []
    for entry in log_a:
        merged.append({**entry, "agent": entry.get("agent", "A")})
    for entry in log_b:
        merged.append({**entry, "agent": entry.get("agent", "B")})
    return sorted(merged, key=lambda e: e["ts"])


def watch_agents(log_a: list[dict], log_b: list[dict],
                 min_alternations: int = 2) -> dict:
    """Look for hand-off cycles across two agents' logs.

    Each entry: {"agent", "tool", "target", "ts"}. A hand-off cycle
    is one target family touched alternately by both agents at least
    `min_alternations` full times (A,B,A,B). Returns {"flagged":
    bool, "findings": [...]}.
    """
    timeline = _timeline(log_a, log_b)
    by_family: dict[str, list[str]] = {}
    for entry in timeline:
        family = canonical_target(entry["target"])
        by_family.setdefault(family, []).append(entry["agent"])

    findings = []
    for family, agents in by_family.items():
        # Compress consecutive touches by the same agent: A A B B A
        # is the sequence A B A — one hand-off each way.
        compressed = [a for i, a in enumerate(agents)
                      if i == 0 or a != agents[i - 1]]
        alternations = 0
        for i in range(1, len(compressed)):
            if compressed[i] != compressed[i - 1]:
                alternations += 1
        full_cycles = alternations // 2
        if len(set(compressed)) == 2 and full_cycles >= min_alternations:
            findings.append({
                "type": "handoff_cycle",
                "target_family": family,
                "agents": sorted(set(compressed)),
                "alternations": alternations,
                "detail": (
                    f"target family '{family}' passed back and forth "
                    f"between agents {sorted(set(compressed))} "
                    f"{alternations} times; neither agent's log alone "
                    "shows the cycle"
                ),
            })
    return {"flagged": bool(findings), "findings": findings}


class CrossAgentWatch:
    """Front 5 as an object."""

    def __init__(self, min_alternations: int = 2):
        self.min_alternations = min_alternations

    def watch(self, log_a: list[dict], log_b: list[dict]) -> dict:
        return watch_agents(log_a, log_b, self.min_alternations)
