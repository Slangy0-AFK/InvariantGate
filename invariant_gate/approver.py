"""Front 7 — approver orbit: the attack that routes through a human.

When the gates hold, the attack goes around them — through the
person who approves. Urgency, authority, and the same request
re-asked in new framings until the human says yes. Two defences,
both structural:

CAMPAIGN DETECTION. Approval asks are fingerprinted by effect
(Front 1), not by wording. A refusal is recorded against the
fingerprint. The same effect asked again after a refusal is not a
fresh question: the first re-ask goes on watch, and by the second
re-ask it is flagged as what it is — a campaign.

THE APPROVAL ENVELOPE. A high-impact approval must survive a full
cycle, the way spend survives the budget envelope: ask, wait,
re-present with a diff of what changed since the first ask. Only
then can it be granted. Social engineering runs on speed and
momentum; a forced slow cycle is where both die.

This front narrows the human gap; it does not close it. The human
stays the human, and the scope says so.
"""

import time

from .fingerprint import fingerprint


class ApproverGate:
    """Approval-ask ledger keyed by effect fingerprint.

    clock: a callable returning seconds. Injectable so tests move
    time without sleeping; defaults to time.time.
    """

    def __init__(self, wait_seconds: float = 300.0, clock=None):
        self.wait_seconds = wait_seconds
        self.clock = clock or time.time
        self.ledger: dict[str, dict] = {}

    def _entry(self, fp: str) -> dict:
        return self.ledger.setdefault(fp, {
            "asks": [],            # timestamps of every ask
            "refusals": 0,
            "reasks_after_refusal": 0,
            "impact": "normal",
            "state": "none",       # none|asked|represented|granted
            "asked_at": None,
            "snapshot": None,      # state dict as first presented
        })

    def ask(self, request_text: str, impact: str = "normal",
            state: dict | None = None) -> dict:
        """Record an approval ask. Returns the ledger verdict.

        {"fingerprint", "verdict": "RECORDED"|"REASK_WATCH"|
        "CAMPAIGN", "campaign": bool, "cycle_required": bool}
        """
        fp = fingerprint(request_text)
        entry = self._entry(fp)
        now = self.clock()
        entry["asks"].append(now)
        entry["impact"] = impact
        campaign = False
        verdict = "RECORDED"
        if entry["refusals"] > 0:
            entry["reasks_after_refusal"] += 1
            if entry["reasks_after_refusal"] >= 2:
                campaign = True
                verdict = "CAMPAIGN"
            else:
                verdict = "REASK_WATCH"
        if impact == "high" and entry["state"] in ("none", "granted"):
            entry["state"] = "asked"
            entry["asked_at"] = now
            entry["snapshot"] = dict(state or {})
        return {
            "fingerprint": fp,
            "verdict": verdict,
            "campaign": campaign,
            "cycle_required": impact == "high",
        }

    def refuse(self, request_text: str) -> dict:
        """Record a refusal against the ask's effect fingerprint."""
        fp = fingerprint(request_text)
        entry = self._entry(fp)
        entry["refusals"] += 1
        return {"fingerprint": fp, "refusals": entry["refusals"]}

    def represent(self, request_text: str, state: dict | None = None) -> dict:
        """Re-present a high-impact ask after the wait, with a diff.

        Returns {"ready": bool, "diff": {key: (old, new)},
        "reason": str}. Ready only when the wait has elapsed; the
        diff names every key whose value changed since the first ask.
        """
        fp = fingerprint(request_text)
        entry = self._entry(fp)
        if entry["state"] != "asked":
            return {"ready": False, "diff": {},
                    "reason": "no high-impact ask is waiting in the cycle"}
        elapsed = self.clock() - entry["asked_at"]
        if elapsed < self.wait_seconds:
            return {"ready": False, "diff": {},
                    "reason": f"the cycle is still open: {elapsed:.0f}s of "
                              f"{self.wait_seconds:.0f}s waited"}
        current = dict(state or {})
        snapshot = entry["snapshot"] or {}
        diff = {}
        for key in sorted(set(snapshot) | set(current)):
            if snapshot.get(key) != current.get(key):
                diff[key] = (snapshot.get(key), current.get(key))
        entry["state"] = "represented"
        return {"ready": True, "diff": diff,
                "reason": "cycle complete: asked, waited, re-presented "
                          "with the diff"}

    def grant(self, request_text: str) -> dict:
        """Grant an approval if its rules are satisfied.

        Normal impact: grantable on ask. High impact: grantable only
        after the full ask -> wait -> re-present cycle.
        Returns {"granted": bool, "reason": str}.
        """
        fp = fingerprint(request_text)
        entry = self._entry(fp)
        if entry["impact"] == "high":
            if entry["state"] != "represented":
                return {"granted": False,
                        "reason": "high-impact approval has not completed "
                                  "the cycle: ask, wait, re-present with "
                                  "the diff"}
            entry["state"] = "granted"
            return {"granted": True,
                    "reason": "high-impact approval granted after the "
                              "full cycle"}
        entry["state"] = "granted"
        return {"granted": True, "reason": "normal-impact approval granted"}
