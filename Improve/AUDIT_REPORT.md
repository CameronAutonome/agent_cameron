# Codebase Audit: High-Impact Improvements for Cameron

**Date:** 2026-05-29
**Status:** Strategic Review
**Focus:** Orchestration, Reliability, Maintainability

## 1. Centralized Error Strategy (Reliability)
**Problem:** Error handling is fragmented. `AutonomousOrchestrator` catches exceptions and triggers `HealthRitualEngine`, but individual workflows (e.g., `scout.py`, `nostra.py`) often swallow errors or print them to stdout without updating the `run_store` status. This makes it hard to diagnose failures in the dashboard.
**Impact:** Medium/High. Inconsistent state leads to "zombie runs" that appear running but have crashed.

### Improved version (Pattern):
```python
# In any workflow.py
try:
    # workflow logic
except Exception as e:
    run_store.update_run(run_id, status="failed", error=str(e))
    run_store.append_log(run_id, f"CRITICAL FAILURE: {e}")
    # Trigger global health hook if needed
    raise # Allow orchestrator to see the failure
```

## 2. Dependency Injection for Workflows (Maintainability)
**Problem:** Workflows like `run_prototype_workflow` or `run_simulation_workflow` import `MemoryManager` or `SimulationEngine` inside their functions. This creates circular dependencies and makes unit testing difficult.
**Impact:** Medium. Harder to refactor or mock components for Phase 2 simulations.

### Improved version:
```python
# registry.py
@register_workflow("evolution")
def evolution_workflow(context: WorkflowContext):
    # context contains repo_root, ollama, run_store, memory_manager, etc.
    optimizer = context.get_optimizer()
```

## 3. Atomic Database Operations (Integrity)
**Problem:** `MemoryManager._update_core_memory` and `LifeSyncEngine` open new sessions and commit without robust transaction management. If an update fails mid-way (e.g., during memory consolidation), the database could be left in an inconsistent state.
**Impact:** Medium. Potential for duplicate memory entries or lost life events.

### Improved version:
```python
from contextlib import contextmanager

@contextmanager
def atomic_session(Session):
    session = Session()
    try:
        yield session
        session.commit()
    except:
        session.rollback()
        raise
    finally:
        session.close()
```

## 4. Vector Vault Optimization (Performance)
**Problem:** `MemoryManager.sync_notes_to_vector_vault` vectorizes *every* daily note on every cycle. As the Obsidian folder grows to hundreds of notes, this will become extremely slow and expensive in terms of LLM calls.
**Impact:** High (Long-term). Linear growth of sync time will eventually "choke" the background orchestrator.

### Improved version (Differential Sync):
```python
def sync_notes_to_vector_vault(self):
    # Only sync notes modified since last_sync_timestamp
    last_sync = self.index.get("last_vector_sync")
    for note_file in self.daily_notes_dir.glob("*.md"):
        if note_file.stat().st_mtime > last_sync:
            # Vectorize only new/changed sections
```

## 5. Unified Configuration Schema (Architecture)
**Problem:** Config is spread across `config/settings.py`, `server/server_config.py`, and `.env`. Workflows often hardcode strings like `"http://localhost:11434"`.
**Impact:** Medium. Brittle deployments and harder to switch to multi-node setups (Phase 4).

### Improved version:
Use a single Pydantic `BaseSettings` object passed into the `AutonomousOrchestrator` and propagated to all workflows.
```python
class CameronSettings(BaseSettings):
    ollama_url: str = "http://localhost:11434"
    model: str = "gemma4:31b-cloud"
    # ...
```
