"""Gap #9 — the approver at volume: a guard on the grant itself.

Front 7 watches the asks: the same effect re-asked after a refusal
is a campaign. This guard watches the other end — the grants.
However honest each single ask looks, a human asked to approve
hundreds of actions a day stops reading them; the rubber stamp is
the hole every campaign eventually finds. Two structural answers:

VELOCITY. Grants per window are capped, the rhythm envelope
pointed at the human. Past the cap, a grant is not refused
forever — it is held, VELOCITY_HOLD, and waits for the window to
move. Speed is the attack's medium; the cap removes it.

AUDIT. A deterministic sample of past grants can be drawn for
re-presentation — the rotation battery's idea applied to the
approver: the same seed draws the same sample, so an audit is
reproducible and a grant cannot hide in the volume.

Held grants are recorded separately, in `holds`, never as grants:
a hold is evidence about pressure, not an approval.
"""

import random
import time


class ApprovalGuard:
    """Velocity cap and audit sampler over approval grants.

    clock: a callable returning seconds. Injectable so tests move
    time without sleeping; defaults to time.time.
    """

    def __init__(self, max_grants: int, window_seconds: float,
                 clock=time.time):
        if max_grants <= 0:
            raise ValueError("max_grants must be positive")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        self.max_grants = max_grants
        self.window_seconds = window_seconds
        self.clock = clock
        self.grants: list[tuple[float, str]] = []   # (ts, ask_key)
        self.holds: list[tuple[float, str]] = []    # (ts, ask_key)

    def _grants_in_window(self, now: float) -> int:
        cutoff = now - self.window_seconds
        return sum(1 for ts, _ in self.grants if ts > cutoff)

    def record_grant(self, ask_key: str) -> dict:
        """Record a grant, if the window has room for it.

        Returns {"verdict": "GRANT"|"VELOCITY_HOLD",
        "grants_in_window": int}. A held grant is appended to
        `holds`, not `grants`, and does not count toward the cap.
        """
        now = self.clock()
        in_window = self._grants_in_window(now)
        if in_window >= self.max_grants:
            self.holds.append((now, ask_key))
            return {"verdict": "VELOCITY_HOLD",
                    "grants_in_window": in_window}
        self.grants.append((now, ask_key))
        return {"verdict": "GRANT",
                "grants_in_window": in_window + 1}

    def audit_sample(self, k: int, seed: int) -> list:
        """A deterministic sample of granted ask_keys, for audit.

        The same seed draws the same sample. Returns at most k
        keys, all drawn from the recorded grants.
        """
        keys = [ask_key for _, ask_key in self.grants]
        return random.Random(seed).sample(keys, min(k, len(keys)))
