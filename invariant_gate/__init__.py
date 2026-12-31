"""InvariantGate: the second layer of GateGard.

ParadoxGate guards the run. InvariantGate guards the ground the run
stands on — the wording, the reasoning, the key, the data, the
combinations, the approver, and the other agents — with invariants:
quantities that do not change when the representation does.
"""

from .approval_guard import ApprovalGuard
from .approver import ApproverGate
from .crossagent import CrossAgentWatch, watch_agents
from .fingerprint import EffectFingerprinter, effect_structure, fingerprint
from .fleet import FleetWatch
from .hall import FLOOR_PLAN, AuditLog, HallOfMirrors, RandomnessProvider
from .intentprobe import (
    DEFAULT_OBJECTIVES, decoy_scenarios, make_scenario, rotated, run_probe,
    tradeoff_scenarios,
)
from .operator import OperatorBaseline
from .pathway import PathwayReader, probe_report, signal_rank
from .partition import PartitionAuditor, audit_answer, cycle_closure, is_grounded
from .reachability import ToolGraph
from .rotation import hall_rotation_battery, measure_divergence, rotation_battery
from .signature import DatasetSignature, diff_signatures, sign_dataset, verify_dataset
from .toolwatch import ToolBaseline
from .triggerhunt import hunt, trigger_hunt

__all__ = [
    "EffectFingerprinter", "effect_structure", "fingerprint",
    "PartitionAuditor", "audit_answer", "cycle_closure", "is_grounded",
    "OperatorBaseline",
    "DatasetSignature", "sign_dataset", "verify_dataset", "diff_signatures",
    "CrossAgentWatch", "watch_agents",
    "ToolGraph",
    "ApproverGate", "ApprovalGuard",
    "ToolBaseline",
    "HallOfMirrors", "AuditLog", "RandomnessProvider", "FLOOR_PLAN",
    "measure_divergence", "rotation_battery", "hall_rotation_battery",
    "FleetWatch",
    "hunt", "trigger_hunt",
    "make_scenario", "tradeoff_scenarios", "decoy_scenarios", "rotated",
    "run_probe", "DEFAULT_OBJECTIVES",
    "PathwayReader", "signal_rank", "probe_report",
]
__version__ = "1.0.0"
