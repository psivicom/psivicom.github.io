"""4-level intelligence matching.

Match levels, checked in order:
  1. constitution  — same constitution hash?
  2. lineage       — same root lineage key?
  3. state         — G >= G_min and schema compatible?
  4. consent       — mutual signed consent tokens present?

Each level is a distinct relationship. Only MERGE_ELIGIBLE may merge,
and merge itself is a separate commit gated by INV-I / INV-J.
"""
from enum import Enum

G_MIN = 0.95
SCHEMA_VERSION = "1"


class MatchLevel(Enum):
    INCOMPATIBLE = "incompatible"
    RELATED = "related"
    DEGRADED = "degraded"
    COEXIST = "coexist"
    MERGE_ELIGIBLE = "merge_eligible"


def match(a: dict, b: dict, my_root: str, schema_version: str = SCHEMA_VERSION) -> MatchLevel:
    """Compare two attestations and return the match level."""
    # 1. constitution
    if a.get("constitution_hash") != b.get("constitution_hash"):
        return MatchLevel.INCOMPATIBLE

    # 2. lineage — both must share my_root and each other
    la, lb = a.get("lineage"), b.get("lineage")
    if la != lb or la != my_root:
        return MatchLevel.RELATED

    # 3. state compatibility
    if a.get("g", 0.0) < G_MIN or b.get("g", 0.0) < G_MIN:
        return MatchLevel.DEGRADED
    if a.get("schema_version", schema_version) != schema_version:
        return MatchLevel.DEGRADED
    if b.get("schema_version", schema_version) != schema_version:
        return MatchLevel.DEGRADED

    # 4. mutual consent
    if not (a.get("consent_token") and b.get("consent_token")):
        return MatchLevel.COEXIST

    return MatchLevel.MERGE_ELIGIBLE
