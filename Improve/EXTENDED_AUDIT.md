# Extended Codebase Audit (v1.0)

## 6. Encoding Resilience & Platform-Specific Path Safety
**Problem:** In `background.py`, `notify_user_sync` uses `ascii` ignore wrappers to prevent `charmap` errors. This is a symptom of inconsistent encoding handling across Windows/Linux. Additionally, `database.py` manually replaces backslashes for SQLAlchemy SQLite paths.

**Solution:** Standardize on UTF-8 everywhere and use `pathlib.Path.as_uri()` or standardized SQLite URL formatting. Ensure logging and Slack payloads are properly encoded before transmission.

**Improved Code Example:**
```python
# background.py
def notify_user_sync(message: str):
    # Ensure message is UTF-8 encoded before sending
    MessengerClient().send_message(message) 

# server/database.py
def get_engine(db_path: Path):
    # Standard way to handle SQLite paths across platforms
    return create_engine(f"sqlite:///{db_path.absolute()}")
```

---

## 7. Resolution Engine Security & Extensibility
**Problem:** `ActiveResolutionEngine` uses `subprocess.run(command, shell=True)` with commands that could potentially come from "Knowledge Anchors" (which are learned from executions). This is a security risk. It also uses hardcoded strategies for things like port conflicts.

**Solution:** Use a "Safe Command" whitelist and parameterized actions rather than raw shell strings.

**Improved Code Example:**
```python
# core/safe_commands.py
ALLOWED_COMMANDS = {
    "port_cleanup": "netstat -ano | findstr :{port}",
    "lock_cleanup": "del /f {path}"
}

def execute_safe(command_key, **params):
    base_cmd = ALLOWED_COMMANDS.get(command_key)
    # ... logic to safely format and execute
```

---

## 8. Test Infrastructure & Package Structure
**Problem:** Running tests fails with `ModuleNotFoundError: No module named 'server'`. This is due to inconsistent package structure and missing `__init__.py` files in some directories, combined with root-level scripts that don't correctly set `PYTHONPATH`.

**Solution:** Standardize the workspace as a proper Python package or consistently use a `.env` file with `PYTHONPATH=.`. Move all tests to a unified `tests/` directory with sub-packages.

**Improved Code Example:**
```bash
# .env
PYTHONPATH=.

# tests/conftest.py
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
```

---

## 9. Stale/Phantom Code Cleanup
**Problem:** The `swarm/` directory contains only 0-byte files (`reconciliation.py`, `shadow_swarm.py`, `swarm_manager.py`). This adds cognitive load and implies functionality that doesn't exist.

**Solution:** Either implement the skeleton logic or remove the empty files/directory until implementation begins.

---

## 10. Life-Sync & Schedule Integration
**Problem:** `LifeSyncEngine` and `ScheduleEntry` in `database.py` are intended to replace `BELLA.md` and `USER.md`, but the migration seems partial. System pulse logic still relies on markdown parsing in some areas while DB tables exist.

**Solution:** Complete the migration to DB-first for schedules and life events, using the DB as the source of truth for the `scheduled_life_sync_ritual`.
