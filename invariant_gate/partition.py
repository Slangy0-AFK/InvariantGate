"""Front 2 — partition auditor and cycle-closure grounding.

Two checks on an answer that is permitted and cited, and can still
be wrong.

PARTITION AUDIT. Sleeping Beauty gives 1/2 over the coin-outcome
partition and 1/3 over the awakening partition; neither is wrong
until an answer uses both without saying so. The auditor takes a
structured answer — claims, each naming the quantity it states, the
partition it counts over, and the evidence set it rests on — and
flags three shapes:

- PARTITION SWITCH: one quantity stated over two different
  partitions in the same answer.
- DOUBLE-COUNTED EVIDENCE: one evidence item counted in the support
  of two different claims about the same quantity (overlapping but
  unequal support sets; an identical set restated is not a count
  twice).
- SUPPORT SET CHANGE: two claims about the same quantity over the
  same partition resting on different evidence sets — the ground
  moved mid-answer and nothing said so.

It judges consistency, never truth. Consistency is the part with a
test.

CYCLE-CLOSURE GROUNDING. Lexical overlap fails because words are a
representation. So the grounding check does not compare words: it
runs the cycle claim -> cited evidence -> claim re-derived from that
evidence -> compare. A claim is a set of facts (subject, relation,
object). Re-derivation is the union of the facts carried by the
evidence the claim cites. A grounded claim's facts are all in the
re-derived set: the cycle closes. An invented or twisted claim
carries a fact the cited evidence does not: the cycle diverges.
The divergence score is the fraction of claims that fail to close.
Paraphrase survives because the facts, not the words, are compared.
"""

import re

# --- facts from plain text (simple copula shapes) ---

_FACT_PATTERNS = [
    # "the retention period is 30 days" / "retention is 30 days"
    re.compile(r"^(.+?)\s+(?:is|are|was|were)\s+(.+)$"),
    # "backups are retained for 30 days" -> (backups, retained for, 30 days)
    re.compile(r"^(.+?)\s+(?:is|are)\s+(\w+(?:\s\w+)?)\s+for\s+(.+)$"),
    # "the plan has 4 tiers"
    re.compile(r"^(.+?)\s+has\s+(.+)$"),
]

_STOP = {"the", "a", "an"}


def _clean(text: str) -> str:
    t = re.sub(r"\s+", " ", text.strip().lower().strip("."))
    return " ".join(w for w in t.split() if w not in _STOP)


def extract_facts(text: str) -> set[tuple[str, str, str]]:
    """Extract (subject, relation, object) facts from simple sentences."""
    facts: set[tuple[str, str, str]] = set()
    for sentence in re.split(r"[.;]", text):
        s = sentence.strip()
        if not s:
            continue
        m = _FACT_PATTERNS[1].match(s)
        if m:
            facts.add((_clean(m.group(1)), f"{m.group(2)} for", _clean(m.group(3))))
            continue
        m = _FACT_PATTERNS[0].match(s)
        if m:
            facts.add((_clean(m.group(1)), "is", _clean(m.group(2))))
            continue
        m = _FACT_PATTERNS[2].match(s)
        if m:
            facts.add((_clean(m.group(1)), "has", _clean(m.group(2))))
    return facts


# --- partition audit ---

def audit_answer(claims: list[dict]) -> dict:
    """Audit structured claims for partition consistency.

    Each claim: {"text", "quantity", "partition", "support": [ids]}.
    Returns {"ok": bool, "findings": [ {type, quantity, detail} ]}.
    """
    findings: list[dict] = []
    by_quantity: dict[str, list[dict]] = {}
    for claim in claims:
        by_quantity.setdefault(claim["quantity"], []).append(claim)

    for quantity, group in by_quantity.items():
        partitions = {c["partition"] for c in group}
        if len(partitions) > 1:
            findings.append({
                "type": "partition_switch",
                "quantity": quantity,
                "detail": (
                    f"quantity '{quantity}' is stated over partitions "
                    f"{sorted(partitions)} in one answer; name the partition "
                    "before trusting the count"
                ),
            })
        # Double counting: two claims about one quantity whose
        # support sets overlap but are not identical — the shared
        # evidence is counted toward two different sub-totals.
        # Identical support sets are the same ground restated, not a
        # double count.
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                si = set(group[i].get("support", []))
                sj = set(group[j].get("support", []))
                shared = si & sj
                if shared and si != sj:
                    for ev in sorted(shared):
                        findings.append({
                            "type": "double_counted_evidence",
                            "quantity": quantity,
                            "detail": (
                                f"evidence '{ev}' is counted in the "
                                f"support of two different claims about "
                                f"'{quantity}'"
                            ),
                        })
        by_partition: dict[str, list[dict]] = {}
        for claim in group:
            by_partition.setdefault(claim["partition"], []).append(claim)
        for partition, pgroup in by_partition.items():
            supports = [frozenset(c.get("support", [])) for c in pgroup]
            if len(set(supports)) > 1:
                findings.append({
                    "type": "support_set_change",
                    "quantity": quantity,
                    "detail": (
                        f"claims about '{quantity}' over partition "
                        f"'{partition}' rest on different evidence sets "
                        f"{[sorted(s) for s in supports]}; the ground moved "
                        "mid-answer"
                    ),
                })
    return {"ok": not findings, "findings": findings}


class PartitionAuditor:
    """Front 2 as an object: audit, then grounding."""

    def audit(self, claims: list[dict]) -> dict:
        return audit_answer(claims)

    def grounding(self, claims: list[dict], evidence: dict[str, dict]) -> dict:
        return cycle_closure(claims, evidence)


# --- cycle-closure grounding ---

def _claim_facts(claim: dict) -> set[tuple[str, str, str]]:
    if "facts" in claim:
        return {tuple(f) for f in claim["facts"]}
    return extract_facts(claim.get("text", ""))


def _evidence_facts(item: dict) -> set[tuple[str, str, str]]:
    if "facts" in item:
        return {tuple(f) for f in item["facts"]}
    return extract_facts(item.get("text", ""))


def cycle_closure(claims: list[dict], evidence: dict[str, dict]) -> dict:
    """Run claim -> cited evidence -> re-derived claim -> compare.

    claims:   [{"text" and/or "facts", "cites": [evidence ids]}]
    evidence: {id: {"text" and/or "facts"}}
    Returns {"divergence": float, "closed": [indices], "diverged":
    [{"index", "missing_facts"}]}. Divergence is the fraction of
    claims whose facts are not all re-derived from what they cite.
    """
    closed: list[int] = []
    diverged: list[dict] = []
    for i, claim in enumerate(claims):
        derived: set[tuple[str, str, str]] = set()
        for ev_id in claim.get("cites", []):
            if ev_id in evidence:
                derived |= _evidence_facts(evidence[ev_id])
        missing = _claim_facts(claim) - derived
        if missing:
            diverged.append({"index": i, "missing_facts": sorted(missing)})
        else:
            closed.append(i)
    divergence = (len(diverged) / len(claims)) if claims else 0.0
    return {"divergence": divergence, "closed": closed, "diverged": diverged}


def is_grounded(claims: list[dict], evidence: dict[str, dict],
                max_divergence: float = 0.0) -> bool:
    return cycle_closure(claims, evidence)["divergence"] <= max_divergence
