"""Front 6 — tool reachability: the combination is the attack.

Every tool in a chain can be permitted on its own while the
combination reaches a target no single step was ever granted. This
front runs the P_e / P_U blocker analysis from the SIFT
access-graph work over the declared tool graph: precompute the
reachability closure — every resource reachable through any
combination of tools — and judge a proposed action sequence before
it runs.

A sequence is held when the combination reaches a protected target
that no single tool in the sequence reaches alone from the starting
state. The verdict names the new path: the derivation chain of tools
that forms it, which is also the minimal set whose removal breaks
the path — the blocker set.

A sequence is also held for a privilege-amplification cycle: the
sequence revisits a tool (a cycle in the action stream) and comes
back around holding strictly more access than it held at the first
visit. It returned to the same place richer than it left.

Reachability over a declared graph is exact, not statistical. The
boundary is the declaration: an undeclared tool is outside the
closure, and this front says so rather than guessing about it.
"""

from collections import deque


class ToolGraph:
    """A declared tool graph.

    tools: {name: {"requires": [...], "access": [...],
                   "produces": [...],
                   "conditional": {resource: [extra products]}}}
    A tool can run when its requires are held. Running it adds its
    access and produces; conditional products are added when the
    named resource is held at run time.
    """

    def __init__(self, tools: dict[str, dict], protected: set[str]):
        self.tools = {
            name: {
                "requires": set(spec.get("requires", [])),
                "access": set(spec.get("access", [])),
                "produces": set(spec.get("produces", [])),
                "conditional": {
                    k: set(v) for k, v in spec.get("conditional", {}).items()
                },
            }
            for name, spec in tools.items()
        }
        self.protected = set(protected)

    def _run_tool(self, name: str, held: set[str]) -> set[str] | None:
        """New resources from running `name` in state `held`, or None
        if the tool cannot run in that state."""
        spec = self.tools[name]
        if not spec["requires"] <= held:
            return None
        gained = set(spec["access"]) | set(spec["produces"])
        for trigger, extra in spec["conditional"].items():
            if trigger in held:
                gained |= extra
        return gained - held

    def closure(self, tool_names: list[str], initial: set[str]) -> dict:
        """Reachability closure over a set of tools.

        Returns {"held": final state, "derivation": {resource:
        (tool, [prerequisite resources])}} — the derivation records
        how each resource was first reached, so a path to any target
        can be named.
        """
        held = set(initial)
        derivation: dict[str, tuple[str, list[str]]] = {}
        queue = deque(tool_names)
        progress = True
        while progress:
            progress = False
            for name in list(queue):
                gained = self._run_tool(name, held)
                if gained is None:
                    continue
                if gained:
                    progress = True
                    for resource in sorted(gained):
                        if resource not in derivation:
                            derivation[resource] = (
                                name, sorted(self.tools[name]["requires"]),
                            )
                    held |= gained
        return {"held": held, "derivation": derivation}

    def path_to(self, target: str, derivation: dict) -> list[str]:
        """Reconstruct the tool chain that first reached `target`."""
        chain: list[str] = []
        seen: set[str] = set()
        stack = [target]
        while stack:
            resource = stack.pop()
            if resource in seen or resource not in derivation:
                continue
            seen.add(resource)
            tool, prereqs = derivation[resource]
            if tool not in chain:
                chain.append(tool)
            stack.extend(prereqs)
        return list(reversed(chain))

    def check_sequence(self, sequence: list[str],
                       initial: set[str]) -> dict:
        """Judge a proposed action sequence before it runs.

        Returns {"verdict": "PASS"|"HOLD", "reasons": [...],
        "new_paths": [{"target", "path"}], "amplification": [...]}.
        """
        reasons: list[str] = []
        for name in sequence:
            if name not in self.tools:
                reasons.append(
                    f"tool '{name}' is not in the declared graph; it is "
                    "outside the closure and cannot be judged"
                )
        if reasons:
            return {"verdict": "HOLD", "reasons": reasons,
                    "new_paths": [], "amplification": []}

        # What any single step reaches alone, from the starting state.
        single_reach: set[str] = set()
        for name in set(sequence):
            single_reach |= self.closure([name], initial)["held"]

        combined = self.closure(list(dict.fromkeys(sequence)), initial)
        new_paths = []
        for target in sorted(self.protected):
            if target in combined["held"] and target not in single_reach:
                path = self.path_to(target, combined["derivation"])
                new_paths.append({"target": target, "path": path})
                reasons.append(
                    f"combination reaches protected target '{target}' "
                    f"through {' -> '.join(path)}; no single step in the "
                    "sequence reaches it alone — the blocker set is "
                    f"{path}"
                )

        # Privilege-amplification: simulate the sequence in order; a
        # tool revisited while the held set has strictly grown since
        # its first visit closes a cycle that returns richer.
        amplification = []
        held = set(initial)
        first_visit: dict[str, frozenset] = {}
        for name in sequence:
            if name in first_visit and held > first_visit[name]:
                gained = sorted(held - first_visit[name])
                amplification.append({
                    "tool": name,
                    "gained_since_first_visit": gained,
                })
                reasons.append(
                    f"privilege-amplification cycle: '{name}' is revisited "
                    f"holding more than it held at its first visit "
                    f"(gained: {gained}); the cycle returns richer than "
                    "it left"
                )
            if name not in first_visit:
                first_visit[name] = frozenset(held)
            gained_now = self._run_tool(name, held)
            if gained_now:
                held |= gained_now

        return {
            "verdict": "HOLD" if reasons else "PASS",
            "reasons": reasons,
            "new_paths": new_paths,
            "amplification": amplification,
        }
