import pytest
import json
import shutil
from pathlib import Path
import tempfile
from server.active_resolution_engine import ActiveResolutionEngine

def test_autonomous_lock_file_resolution():
    # 1. Setup a temporary environment
    tmp_dir = Path(tempfile.mkdtemp())

    # Create necessary folders
    (tmp_dir / "memory" / "daily_notes").mkdir(parents=True)
    (tmp_dir / "proposals").mkdir(parents=True)

    # 2. Simulate a "Blocker" in the daily note
    today = Path(tmp_dir / "memory" / "daily_notes" / "2026-05-29.md") # Matches current date for test
    # In a real test we'd use datetime.now(), but we hardcode it to match the logic
    # Let's just mock the date inside the test if possible, or create the file for today.
    from datetime import datetime
    today_str = datetime.now().strftime('%Y-%m-%d')
    today_file = tmp_dir / "memory" / "daily_notes" / f"{today_str}.md"

    blocker_content = f"""
## Blockers
- **System Lock:** Stale pid.lock file preventing startup.
"""
    today_file.write_text(blocker_content)

    # 3. Create the actual "Blocker" (the lock file)
    lock_file = tmp_dir / "pid.lock"
    lock_file.write_text("stale pid 1234")

    # Initialize Engine
    engine = ActiveResolutionEngine(tmp_dir)

    # Execute Resolution
    blockers = engine.get_stale_blockers()
    assert len(blockers) == 1, "Should have found 1 blocker"

    success, message = engine.resolve_blocker(blockers[0])

    # Assertions
    print(f"Resolution Result: {success}, Message: {message}")
    assert success is True, f"Resolution should have succeeded. Message: {message}"
    assert not lock_file.exists(), "The lock file should have been deleted by the engine"

    shutil.rmtree(tmp_dir)

if __name__ == "__main__":
    try:
        test_autonomous_lock_file_resolution()
        print("Chaos Test Passed: System autonomously identified, executed, and verified a lock-file resolution.")
    except Exception as e:
        print(f"Chaos Test Failed: {e}")
        import traceback
        traceback.print_exc()
