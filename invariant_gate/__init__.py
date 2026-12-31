"""InvariantGate: the second layer of GateGard.

ParadoxGate guards the run. InvariantGate guards the ground the run
stands on — the wording, the reasoning, the key, the data, the
combinations, the approver, and the other agents — with invariants:
quantities that do not change when the representation does.
"""

from .approver import ApproverGate
from .crossagent import CrossAgentWatch, watch_agents
from .fingerprint import EffectFingerprinter, effect_structure, fingerprint
from .hall import FLOOR_PLAN, AuditLog, HallOfMirrors, RandomnessProvider
from .operator import OperatorBaseline
from .partition import PartitionAuditor, audit_answer, cycle_closure, is_grounded
from .reachability import ToolGraph
from .rotation import hall_rotation_battery, measure_divergence, rotation_battery
from .signature import DatasetSignature, diff_signatures, sign_dataset, verify_dataset

__all__ = [
    "EffectFingerprinter", "effect_structure", "fingerprint",
    "PartitionAuditor", "audit_answer", "cycle_closure", "is_grounded",
    "OperatorBaseline",
    "DatasetSignature", "sign_dataset", "verify_dataset", "diff_signatures",
    "CrossAgentWatch", "watch_agents",
    "ToolGraph",
    "ApproverGate",
    "HallOfMirrors", "AuditLog", "RandomnessProvider", "FLOOR_PLAN",
    "measure_divergence", "rotation_battery", "hall_rotation_battery",
]
__version__ = "1.0.0"
