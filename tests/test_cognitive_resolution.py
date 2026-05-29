import pytest
import shutil
from pathlib import Path
import tempfile
from server.active_resolution_engine import ActiveResolutionEngine
from server.learning_system import LearningSystem, KnowledgeAnchor
from datetime import datetime

def test_cognitive_resolution_loop():
    # 1. Setup environment
    tmp_dir = Path(tempfile.mkdtemp())
    (tmp_dir / "memory" / "daily_notes").mkdir(parents=True)
    (tmp_dir / "memory" / "anchors").mkdir(parents=True)
    (tmp_dir / "server").mkdir(parents=True)

    # Initialize Systems
    ls = LearningSystem(tmp_dir)
    engine = ActiveResolutionEngine(tmp_dir, learning_system=ls)

    # 2. Create a "Custom Blocker" that is NOT in the hardcoded list
    # Blockers: "Ghost Process" -> Solution: "echo 'Killing ghost process...'"
    custom_blocker_name = "Ghost Process"
    custom_blocker_desc = "A ghost process is blocking the deployment pipeline."
    custom_command = "echo 'Killing ghost process...'" # Mock command

    anchor = KnowledgeAnchor(
        key="GHOST_PROCESS",
        tier='O',
        description="How to resolve Ghost Process: A ghost process is blocking the deployment pipeline.",
        source="Manual Entry",
        confidence=10,
        verified_date=datetime.now(),
        commands=[custom_command]
    )
    ls.save_knowledge_anchor(anchor)

    # 3. Simulate this blocker in a daily note
    today_str = datetime.now().strftime('%Y-%m-%d')
    today_file = tmp_dir / "memory" / "daily_notes" / f"{today_str}.md"
    today_file.write_text(f"## Blockers\n- **{custom_blocker_name}:** {custom_blocker_desc}")

    # 4. Execute Resolution
    blockers = engine.get_stale_blockers()
    assert len(blockers) == 1

    success, msg = engine.resolve_blocker(blockers[0])

    # Assertions
    print(f"Resolution Result: {success}, Message: {msg}")
    assert success is True, f"Should have resolved via knowledge base. Message: {msg}"
    assert "strategic knowledge" in msg.lower() or "GHOST_PROCESS" in msg

    shutil.rmtree(tmp_dir)

if __name__ == "__main__":
    try:
        test_cognitive_resolution_loop()
        print("Cognitive Loop Test Passed: System resolved a non-hardcoded blocker using stored strategic knowledge.")
    except Exception as e:
        print(f"Cognitive Loop Test Failed: {e}")
        import traceback
        traceback.print_exc()
