"""Pass/fail tests for state persistence (Phase 12.1)."""
import shutil
from wendy import state_io as sio
from wendy.replay import STATE, save_checkpoint
import pytest


@pytest.fixture(autouse=True)
def preserve_state():
    """Save state before each test, restore after — tests can't leak."""
    backup = None
    if STATE.exists() and any(STATE.iterdir()):
        backup = STATE.parent / ".state_backup"
        if backup.exists():
            shutil.rmtree(backup)
        shutil.copytree(STATE, backup)
    yield
    # Restore original state
    if STATE.exists():
        shutil.rmtree(STATE)
    if backup and backup.exists():
        shutil.copytree(backup, STATE)
        shutil.rmtree(backup)


def test_fresh_state_detected():
    """Empty state/ is reported as fresh."""
    if STATE.exists():
        for p in STATE.rglob("*"):
            if p.is_file():
                p.unlink()
    assert sio.state_is_fresh() is True


def test_state_not_fresh_after_checkpoint():
    """After writing checkpoint, state is not fresh."""
    save_checkpoint({"autonomy": 1.0, "goals": [], "identity_hash": ""},
                    sovereign_verified=True)
    assert sio.state_is_fresh() is False


def test_inspect_reports_files_present_and_missing():
    """inspect_state lists what exists and what's missing."""
    save_checkpoint({"autonomy": 1.0, "goals": [], "identity_hash": ""},
                    sovereign_verified=True)
    prov = sio.inspect_state(run_id="test-1", restored_from="fresh")
    assert "checkpoint.json" in prov.files_present
    assert "trajectory.log" in prov.files_missing
    assert prov.consistent is False


def test_manifest_hash_changes_with_state():
    """The state manifest hash changes when a file changes."""
    h1 = sio.compute_state_manifest_hash()
    save_checkpoint({"autonomy": 1.0, "goals": [], "identity_hash": ""},
                    sovereign_verified=True)
    h2 = sio.compute_state_manifest_hash()
    assert h1 != h2
    assert h2 != ""


def test_provenance_roundtrip():
    """Provenance written then read back equal."""
    prov = sio.inspect_state(run_id="run-42", restored_from="artifact")
    sio.write_state_provenance(prov)
    back = sio.read_state_provenance()
    assert back["run_id"] == "run-42"
    assert back["restored_from"] == "artifact"
    assert "state_manifest_hash" in back
