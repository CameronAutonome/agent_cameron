import pytest
import shutil
from pathlib import Path
import tempfile
from server.active_resolution_engine import ActiveResolutionEngine
from server.learning_system import LearningSystem

def test_resolution_to_knowledge_bridge():
    # 1. Setup environment
    tmp_dir = Path(tempfile.mkdtemp())
    (tmp_dir / "memory" / "daily_notes").mkdir(parents=True)
    (tmp_dir / "memory" / "anchors").mkdir(parents=True)
    (tmp_dir / "server").mkdir(parents=True)

    # Setup daily note with a blocker
    from datetime import datetime
    today_str = datetime.now().strftime('%Y-%m-%d')
    today_file = tmp_dir / "memory" / "daily_notes" / f"{today_str}.md"
    today_file.write_text("## Blockers\n- **Stale Lock:** pid.lock exists.")

    # Create the lock file
    lock_file = tmp_dir / "pid.lock"
    lock_file.write_text("stale")

    # Initialize Systems
    ls = LearningSystem(tmp_dir)
    engine = ActiveResolutionEngine(tmp_dir, learning_system=ls)

    # Execute
    blockers = engine.get_stale_blockers()
    success, msg = engine.resolve_blocker(blockers[0])

    # Assertions
    assert success is True

    # Verify the Knowledge Bridge: Check if a LEARN-*.txt file was created
    anchors = list((tmp_dir / "memory" / "anchors").glob("LEARN-*.txt"))
    assert len(anchors) > 0, "A Knowledge Anchor should have been created automatically."

    anchor_content = anchors[0].read_text()
    assert "RESOLVED_STALE_LOCK" in anchor_content
    assert "C:\Docs\cameron1" not in anchor_content # Ensure it didn't leak absolute paths if not needed, though it might

    shutil.rmtree(tmp_dir)

if __name__ == "__main__":
    try:
        test_resolution_to_knowledge_bridge()
        print("Bridge Test Passed: Successful resolution now automatically triggers strategic knowledge capture.")
    except Exception as e:
        print(f"Bridge Test Failed: {e}")
        import traceback
        traceback.print_exc()
