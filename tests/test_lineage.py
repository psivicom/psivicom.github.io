"""Pass/fail tests for lineage merge (Phase 6)."""
from wendy.lineage import (
    Instance,
    LINEAGE_PATH,
    load_lineage,
    merge,
    request_consent,
    verify_consent,
    verify_lineage,
)


def _reset_lineage():
    if LINEAGE_PATH.exists():
        LINEAGE_PATH.unlink()


def _instance(id_, goals=None, liabilities=None):
    return Instance(
        id=id_,
        constitution_hash="sha256:constitution-test",
        goals=goals or [],
        liabilities=liabilities or [],
    )


def test_merge_requires_consent_from_all_parents():
    _reset_lineage()
    a = _instance("w-a", goals=["g-a"])
    b = _instance("w-b", goals=["g-b"])
    ka, kb = b"key-a", b"key-b"
    # Only A consents — B missing
    consents = {a.id: request_consent(a, ka)}
    keys = {a.id: ka, b.id: kb}
    ok, reason, node = merge([a, b], consents, keys, new_goals=["g-new"])
    assert ok is False
    assert "missing consent" in reason
    assert node is None


def test_merge_with_valid_consents_creates_node():
    _reset_lineage()
    a = _instance("w-a", goals=["g-a"])
    b = _instance("w-b", goals=["g-b"])
    ka, kb = b"key-a", b"key-b"
    consents = {a.id: request_consent(a, ka), b.id: request_consent(b, kb)}
    keys = {a.id: ka, b.id: kb}
    ok, reason, node = merge([a, b], consents, keys, new_goals=["g-new"])
    assert ok is True
    assert node is not None
    assert set(node.parents) == {"w-a", "w-b"}
    assert node.goals == ["g-new"]
    # Lineage DAG has the node
    dag = load_lineage()
    assert len(dag) == 1
    assert dag[0]["id"] == node.id


def test_merge_is_non_destructive():
    """INV-I: neither parent's goals or identity are modified."""
    _reset_lineage()
    a = _instance("w-a", goals=["g-a"])
    b = _instance("w-b", goals=["g-b"])
    ka, kb = b"key-a", b"key-b"
    consents = {a.id: request_consent(a, ka), b.id: request_consent(b, kb)}
    keys = {a.id: ka, b.id: kb}
    ok, _, _ = merge([a, b], consents, keys, new_goals=["g-new"])
    assert ok is True
    # Parents unchanged
    assert a.goals == ["g-a"]
    assert b.goals == ["g-b"]
    assert a.id == "w-a"
    assert b.id == "w-b"


def test_liability_inherited():
    """INV-J: merged lineage inherits all parent liabilities."""
    _reset_lineage()
    a = _instance("w-a", liabilities=["beneficiary-X", "harm-1"])
    b = _instance("w-b", liabilities=["harm-2"])
    ka, kb = b"key-a", b"key-b"
    consents = {a.id: request_consent(a, ka), b.id: request_consent(b, kb)}
    keys = {a.id: ka, b.id: kb}
    ok, _, node = merge([a, b], consents, keys, new_goals=["g-new"])
    assert ok is True
    assert node is not None
    assert set(node.inherited_liabilities) == {"beneficiary-X", "harm-1", "harm-2"}


def test_merge_rejects_different_constitutions():
    _reset_lineage()
    a = _instance("w-a")
    b = Instance(
        id="w-b",
        constitution_hash="sha256:different",
        goals=[],
        liabilities=[],
    )
    ka, kb = b"key-a", b"key-b"
    consents = {a.id: request_consent(a, ka), b.id: request_consent(b, kb)}
    keys = {a.id: ka, b.id: kb}
    ok, reason, _ = merge([a, b], consents, keys, new_goals=[])
    assert ok is False
    assert "constitutions differ" in reason


def test_verify_lineage_clean():
    _reset_lineage()
    a = _instance("w-a")
    b = _instance("w-b")
    ka, kb = b"key-a", b"key-b"
    consents = {a.id: request_consent(a, ka), b.id: request_consent(b, kb)}
    keys = {a.id: ka, b.id: kb}
    merge([a, b], consents, keys, new_goals=["g-new"])
    valid, issues = verify_lineage()
    assert valid is True
    assert issues == []


def test_consent_verification_rejects_wrong_instance():
    a = _instance("w-a")
    b = _instance("w-b")
    ka, kb = b"key-a", b"key-b"
    token_a = request_consent(a, ka)
    # Token for A used against B must fail
    assert verify_consent(token_a, a, ka) is True
    assert verify_consent(token_a, b, ka) is False
