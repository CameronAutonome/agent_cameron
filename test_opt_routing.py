from core.orchestration.background import AutonomousOrchestrator
import asyncio

async def main():
    orchestrator = AutonomousOrchestrator()
    print("Testing optimization mission routing...")
    await orchestrator.run_autonomous_mission("optimization", "Test optimization run")
    print("Routing test completed.")

if __name__ == "__main__":
    asyncio.run(main())
