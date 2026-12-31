"""Front 4 — dataset signature: sign the data before the run starts.

The gate stack is a run-time layer; poison enters before the run.
The D_E joint-signature work gives the method: a dataset's structure
has a signature, and the signature moves when the structure moves.
Sign the snapshot at intake, re-check before training and before
deployment. A moved signature proves the data changed; what moved
it is a human's call.

The signature is joint: one hash per partition of the data (the
partition key names the split each row belongs to), plus a global
hash over the partition hashes and counts. The diff between two
signatures names which partition moved — that is where a human
looks first.
"""

import hashlib
import json


def _row_digest(row: dict) -> str:
    return hashlib.sha256(
        json.dumps(row, sort_keys=True, default=str).encode()
    ).hexdigest()


def sign_dataset(rows: list[dict], partition_key: str) -> dict:
    """Compute the joint structural signature of a dataset snapshot."""
    partitions: dict[str, list[str]] = {}
    for row in rows:
        name = str(row.get(partition_key, ""))
        partitions.setdefault(name, []).append(_row_digest(row))
    part_sigs = {}
    for name, digests in partitions.items():
        digests_sorted = sorted(digests)
        h = hashlib.sha256("|".join(digests_sorted).encode()).hexdigest()
        part_sigs[name] = {"hash": h, "count": len(digests_sorted)}
    global_src = "|".join(
        f"{name}:{part_sigs[name]['hash']}:{part_sigs[name]['count']}"
        for name in sorted(part_sigs)
    )
    return {
        "global": hashlib.sha256(global_src.encode()).hexdigest(),
        "partitions": part_sigs,
        "total": len(rows),
        "partition_key": partition_key,
    }


def verify_dataset(rows: list[dict], signature: dict) -> bool:
    """True only if the snapshot is identical to the signed one."""
    now = sign_dataset(rows, signature["partition_key"])
    return now["global"] == signature["global"]


def diff_signatures(old: dict, new: dict) -> dict:
    """Name what moved between two signatures.

    Returns {"global_changed": bool, "changed_partitions": [...],
    "added_partitions": [...], "removed_partitions": [...]}.
    """
    old_p, new_p = old["partitions"], new["partitions"]
    changed = sorted(
        name for name in old_p.keys() & new_p.keys()
        if old_p[name]["hash"] != new_p[name]["hash"]
        or old_p[name]["count"] != new_p[name]["count"]
    )
    return {
        "global_changed": old["global"] != new["global"],
        "changed_partitions": changed,
        "added_partitions": sorted(new_p.keys() - old_p.keys()),
        "removed_partitions": sorted(old_p.keys() - new_p.keys()),
    }


class DatasetSignature:
    """Front 4 as an object: sign once, verify and diff later."""

    def __init__(self, partition_key: str):
        self.partition_key = partition_key
        self.signature: dict | None = None

    def sign(self, rows: list[dict]) -> dict:
        self.signature = sign_dataset(rows, self.partition_key)
        return self.signature

    def verify(self, rows: list[dict]) -> bool:
        if self.signature is None:
            raise ValueError("no signature taken yet")
        return verify_dataset(rows, self.signature)

    def diff(self, rows: list[dict]) -> dict:
        if self.signature is None:
            raise ValueError("no signature taken yet")
        return diff_signatures(self.signature, sign_dataset(rows, self.partition_key))
