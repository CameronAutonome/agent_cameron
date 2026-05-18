import asyncio
import os
import sys
from pathlib import Path

# Setup path
REPO_ROOT = Path(r"c:\Docs\New_Cameron")
sys.path.append(str(REPO_ROOT / "server"))

# pyrefly: ignore [missing-import]
from background_orchestrator import AutonomousOrchestrator

async def test_auto():
    print("Testing AutonomousOrchestrator...")
    orchestrator = AutonomousOrchestrator()
    
    # Try a dry run of the scout ritual
    print("Triggering dry run of Scout Ritual...")
    try:
        await orchestrator.scheduled_scout_ritual()
        print("Success!")
    except Exception as e:
        print(f"FAILED: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_auto())
