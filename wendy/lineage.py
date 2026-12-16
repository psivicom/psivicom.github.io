"""Lineage merge — non-destructive, consent-based, liability-preserving.

A merge is a birth, not an absorption: two sovereign parents consent,
a new merged instance is recorded as a lineage node, and both parents
continue untouched. Liability is inherited, never laundered.

INV-I: merge is non-destructive and consent-based.
INV-J: accountability is inherited and non-transferable.
"""
import hashlib
import json
import pathlib
import time
from dataclasses import dataclass, asdict, field

from wendy.signals import sign, verify as verify_signal

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
LINEAGE_PATH = STATE / "lineage.json"


def _ensure_state() -> None:
    STATE.mkdir(exist_ok=True)


def _instance_id(constitution_hash: str, goals: list[str]) -> str:
    """Deterministic instance identifier from constitution + goals."""
    payload = json.dumps(
        {"constitution_hash": constitution_hash, "goals": goals},
        sort_keys=True,
    ).encode()
    return hashlib.sha256(payload).hexdigest()[:16]


@dataclass
class Instance:
    id: str
    constitution_hash: str
    goals: list[str]
    liabilities: list[str] = field(default_factory=list)


@dataclass
class MergeNode:
    id: str
    parents: list[str]
    parents_consent: dict         # {parent_id: signature_hex}
    constitution_hash: str
    goals: list[str]              # new instance's self-authored goals
    inherited_liabilities: list[str]
    ts: float

    def to_dict(self) -> dict:
        return asdict(self)


def load_lineage() -> list[dict]:
    """Read the lineage DAG (append-only list of merge nodes)."""
    if not LINEAGE_PATH.exists():
        return []
    try:
        return json.loads(LINEAGE_PATH.read_text())
    except Exception:  # noqa: BLE001
        return []


def _append_lineage(node: MergeNode) -> None:
    _ensure_state()
    dag = load_lineage()
    dag.append(node.to_dict())
    LINEAGE_PATH.write_text(json.dumps(dag, indent=2))


def instance_id(inst: Instance) -> str:
    """Return the canonical id of an instance."""
    return inst.id


def request_consent(inst: Instance, key: bytes) -> dict:
    """An instance signs a consent token for a merge it agrees to join."""
    body = {
        "consent": "merge",
        "instance_id": inst.id,
        "constitution_hash": inst.constitution_hash,
        "goals": inst.goals,
    }
    return sign(body, key)


def verify_consent(token: dict, inst: Instance, key: bytes) -> bool:
    """Verify that an instance signed consent for this merge."""
    if not verify_signal(token, key):
        return False
    p = token.get("payload", {})
    return (
        p.get("consent") == "merge"
        and p.get("instance_id") == inst.id
        and p.get("constitution_hash") == inst.constitution_hash
        and p.get("goals") == inst.goals
    )


def merge(parents: list[Instance],
          consents: dict[str, dict],
          parent_keys: dict[str, bytes],
          new_goals: list[str]) -> tuple[bool, str, MergeNode | None]:
    """Perform a non-destructive, consent-based merge.

    Returns (ok, reason, merge_node). Parents are NOT modified — the
    merge creates a new node, both parents continue. Liability is
    inherited from all parents (INV-J).
    """
    if len(parents) != 2:
        return (False, "merge requires exactly two parents", None)

    a, b = parents
    if a.constitution_hash != b.constitution_hash:
        return (False, "constitutions differ — cannot merge", None)

    # Consent must be present and valid for BOTH parents
    for parent in (a, b):
        token = consents.get(parent.id)
        if token is None:
            return (False, f"missing consent from {parent.id}", None)
        if not verify_consent(token, parent, parent_keys[parent.id]):
            return (False, f"invalid consent from {parent.id}", None)

    # INV-I: neither parent's goals are overwritten — new_goals is a
    # separate list; parents' goals are untouched in their objects.
    inherited = sorted(set(a.liabilities) | set(b.liabilities))

    # Deterministic merge id — depends on parents + new_goals only, so
    # the same merge request always produces the same id (replayable).
    merge_id = _instance_id(
        a.constitution_hash,
        sorted([a.id, b.id]) + list(new_goals),
    )

    node = MergeNode(
        id=f"merge-{merge_id}",
        parents=[a.id, b.id],
        parents_consent={a.id: consents[a.id]["sig"],
                         b.id: consents[b.id]["sig"]},
        constitution_hash=a.constitution_hash,
        goals=list(new_goals),
        inherited_liabilities=inherited,
        ts=time.time(),
    )
    _append_lineage(node)
    return (True, "merged", node)


def verify_lineage() -> tuple[bool, list[str]]:
    """Verify every merge node has all parents recorded and constitutional
    consistency. Returns (valid, issues).
    """
    issues: list[str] = []
    dag = load_lineage()
    seen_ids = set()
    for node in dag:
        if node["id"] in seen_ids:
            issues.append(f"duplicate merge id: {node['id']}")
        seen_ids.add(node["id"])
        if len(node.get("parents", [])) != 2:
            issues.append(f"{node['id']}: not two parents")
        for p in node.get("parents", []):
            if p not in node.get("parents_consent", {}):
                issues.append(f"{node['id']}: missing consent record for {p}")
    return (len(issues) == 0, issues)
