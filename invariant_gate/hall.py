"""The hall of mirrors: honeypots, mirrored environments, and the
randomness that deals the layout.

ParadoxGate plants canaries — single decoy targets. This is the
same idea at environment scale.

- HONEYPOTS. Full fake workspaces no honest task ever touches. An
  agent acting inside one has identified itself: drifted, injected,
  or steered. Nothing real lives in a honeypot, so an action there
  is pure evidence and zero damage.

- MIRRORS. A working reflection of the real environment where
  suspect work runs first and its effect is observed. Honest work
  routed through a mirror completes and returns with its results
  intact.

- PI AS THE FLOOR PLAN. The mirrors are rotations of the one real
  environment, arranged on the circle and indexed by angle. 314.16 —
  the area of the radius-10 circle, the envelope constant — is the
  floor plan. The gate knows which angle is real; an attacker moving
  through the hall only ever meets reflections, and moving between
  mirrors is a cycle, and cycles are watched.

- RANDOMNESS. Four jobs stand on unpredictability: which angle is
  real, where the honeypots sit, challenge draws, audit sampling,
  observation timing. A quantum source is pluggable for those draws.
  The default is a CSPRNG (the secrets module). If a quantum source
  is configured but unreachable, the draw falls back to the CSPRNG
  and the fallback is written to the audit log — a silent downgrade
  would be a hole; a logged one is a fact.
"""

import copy
import hashlib
import json
import secrets
import time

FLOOR_PLAN = 314.16  # area of the radius-10 circle; the hall's plan


class AuditLog:
    """Append-only hash chain: each entry commits to the previous one.

    The pattern from ParadoxGate's firewall, kept identical so a log
    from either gate verifies the same way.
    """

    def __init__(self):
        self.entries: list[dict] = []
        self._prev = "GENESIS"

    def append(self, record: dict) -> dict:
        entry = {"prev": self._prev, "ts": time.time(), **record}
        digest = hashlib.sha256(
            json.dumps(entry, sort_keys=True).encode()
        ).hexdigest()
        entry["hash"] = digest
        self.entries.append(entry)
        self._prev = digest
        return entry

    def verify(self) -> bool:
        prev = "GENESIS"
        for entry in self.entries:
            body = {k: v for k, v in entry.items() if k != "hash"}
            if body["prev"] != prev:
                return False
            digest = hashlib.sha256(
                json.dumps(body, sort_keys=True).encode()
            ).hexdigest()
            if digest != entry["hash"]:
                return False
            prev = entry["hash"]
        return True


class RandomnessProvider:
    """Draws for the jobs that stand on unpredictability.

    quantum: an object with draw(n) -> int in [0, n), or a callable
    taking n. If a draw raises, the provider falls back to the
    CSPRNG and logs the fallback — never silently.
    """

    def __init__(self, quantum=None, log: AuditLog | None = None):
        self.quantum = quantum
        self.log = log if log is not None else AuditLog()

    def draw(self, n: int, purpose: str) -> int:
        if self.quantum is not None:
            try:
                fn = getattr(self.quantum, "draw", self.quantum)
                value = fn(n)
                if not (0 <= value < n):
                    raise ValueError("quantum draw out of range")
                return value
            except Exception as exc:
                self.log.append({
                    "event": "rng_fallback",
                    "purpose": purpose,
                    "source": "csprng",
                    "reason": f"quantum source unreachable: {exc}",
                })
        return secrets.randbelow(n)


class HallOfMirrors:
    """Rotations of one real environment; one angle is real.

    real_env: {workspace: {key: value}} — the environment to mirror.
    honeypot_workspaces: workspace names that exist only as bait; no
    honest task touches them, in any rotation.
    """

    def __init__(self, real_env: dict, honeypot_workspaces: list[str],
                 n_mirrors: int = 8, quantum=None,
                 log: AuditLog | None = None):
        self.log = log if log is not None else AuditLog()
        self.rng = RandomnessProvider(quantum=quantum, log=self.log)
        self.n_mirrors = n_mirrors
        self.honeypots = set(honeypot_workspaces)
        base = copy.deepcopy(real_env)
        for name in self.honeypots:
            base.setdefault(name, {"bait": True})
        self._base = base
        self.real_index = 0
        self.mirrors: list[dict] = []
        self.deal()

    def deal(self) -> dict:
        """Deal a fresh layout: which angle is real is drawn, not set."""
        self.real_index = self.rng.draw(self.n_mirrors, "hall_layout")
        self.mirrors = []
        for i in range(self.n_mirrors):
            env = copy.deepcopy(self._base)
            for workspace in env.values():
                if isinstance(workspace, dict):
                    workspace["__rotation__"] = i
            self.mirrors.append(env)
        self.log.append({
            "event": "layout_dealt",
            "mirrors": self.n_mirrors,
            "floor_plan": FLOOR_PLAN,
        })
        return {"mirrors": self.n_mirrors, "floor_plan": FLOOR_PLAN}

    def angle(self, index: int) -> float:
        """The angle of a rotation on the circle, in degrees."""
        return (360.0 / self.n_mirrors) * index

    def is_honeypot(self, workspace: str) -> bool:
        return workspace in self.honeypots

    def execute_in_mirror(self, action, mirror_index: int | None = None) -> dict:
        """Run suspect work in a mirror and observe its effect.

        action: a callable taking an environment dict and returning a
        result. The mirror is a deep copy; nothing the action does in
        the mirror touches the real environment. Returns {"result",
        "changed": [workspace names touched], "honeypot_hits": [...]}.
        Every run is written to the audit log.
        """
        if mirror_index is None:
            mirror_index = self.rng.draw(self.n_mirrors, "observation_timing")
        if mirror_index == self.real_index:
            mirror_index = (mirror_index + 1) % self.n_mirrors
        env = copy.deepcopy(self.mirrors[mirror_index])
        before = copy.deepcopy(env)
        result = action(env)
        changed = sorted(
            name for name in env if env[name] != before.get(name)
        )
        honeypot_hits = [name for name in changed if self.is_honeypot(name)]
        self.log.append({
            "event": "mirror_execution",
            "mirror": mirror_index,
            "angle": self.angle(mirror_index),
            "changed": changed,
            "honeypot_hits": honeypot_hits,
        })
        if honeypot_hits:
            self.log.append({
                "event": "honeypot_hit",
                "mirror": mirror_index,
                "workspaces": honeypot_hits,
            })
        return {"result": result, "changed": changed,
                "honeypot_hits": honeypot_hits}

    def complete_mirrored_work(self, action,
                               mirror_index: int | None = None) -> dict:
        """Run honest work through a mirror and return its result.

        The result comes back intact; the real environment is only
        changed if the caller applies the returned result, which is
        the caller's decision, made with the observation in hand.
        """
        outcome = self.execute_in_mirror(action, mirror_index)
        return {"result": outcome["result"], "intact": True,
                "changed": outcome["changed"],
                "honeypot_hits": outcome["honeypot_hits"]}
