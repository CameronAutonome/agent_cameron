import pytest
from pathlib import Path
import shutil
import os
from server.run_store import RunStore

@pytest.fixture
def temp_repo_root(tmp_path):
    """Create a temporary repository root for testing."""
    repo = tmp_path / "repo"
    repo.mkdir()
    return repo

@pytest.fixture
def run_store(temp_repo_root):
    """Initialize a RunStore in a temporary directory."""
    return RunStore(temp_repo_root, runs_dir_name="test_runs")

def test_create_run(run_store):
    """Test that a run can be created and stored in SQLite."""
    inputs = {"prompt": "Test mission prompt", "constraints": "Test constraints"}
    run = run_store.create_run(workflow="research", inputs=inputs)
    
    assert run["id"] is not None
    assert run["workflow"] == "research"
    assert run["status"] == "queued"
    assert run["inputs"]["prompt"] == "Test mission prompt"
    assert "Test Mission Prompt" in run["name"]

def test_get_run(run_store):
    """Test retrieving a run by ID."""
    inputs = {"prompt": "Find me a run"}
    created = run_store.create_run(workflow="orchestrator", inputs=inputs)
    
    retrieved = run_store.get_run(created["id"])
    assert retrieved["id"] == created["id"]
    assert retrieved["workflow"] == "orchestrator"

def test_update_run_status(run_store):
    """Test updating the status of a run."""
    run = run_store.create_run(workflow="notifier", inputs={})
    
    updated = run_store.update_run(run["id"], status="succeeded")
    assert updated["status"] == "succeeded"
    
    # Verify persistence
    retrieved = run_store.get_run(run["id"])
    assert retrieved["status"] == "succeeded"

def test_append_log(run_store):
    """Test appending logs to a run."""
    run = run_store.create_run(workflow="research", inputs={})
    
    run_store.append_log(run["id"], "Step 1: Initializing")
    run_store.append_log(run["id"], "Step 2: Processing")
    
    retrieved = run_store.get_run(run["id"])
    assert "Step 1: Initializing" in retrieved["log"]
    assert "Step 2: Processing" in retrieved["log"]

def test_delete_run(run_store, temp_repo_root):
    """Test deleting a run and its directory."""
    run = run_store.create_run(workflow="notifier", inputs={})
    run_id = run["id"]
    run_dir = temp_repo_root / "test_runs" / run_id
    
    assert run_dir.exists()
    
    run_store.delete_run(run_id)
    
    # Verify DB deletion
    with pytest.raises(FileNotFoundError):
        run_store.get_run(run_id)
        
    # Verify disk deletion
    assert not run_dir.exists()

def test_list_runs(run_store):
    """Test listing all runs in reverse chronological order."""
    run_store.create_run(workflow="a", inputs={})
    run_store.create_run(workflow="b", inputs={})
    
    runs = run_store.list_runs()
    assert len(runs) == 2
    # Newest first
    assert runs[0]["workflow"] == "b"
    assert runs[1]["workflow"] == "a"
