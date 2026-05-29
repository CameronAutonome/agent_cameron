import asyncio
import sys
from pathlib import Path

# Setup paths
REPO_ROOT = Path(__file__).resolve().parent
sys.path.append(str(REPO_ROOT))

from core.orchestration.background import AutonomousOrchestrator

async def main():
    print("Initializing Orchestrator for Pulse Test...")
    orchestrator = AutonomousOrchestrator()
    
    print("Executing a single Cognitive Pulse cycle...")
    count = await orchestrator.perform_pulse()
    print(f"Pulse cycle completed. Missions triggered: {count}")

if __name__ == "__main__":
    asyncio.run(main())
