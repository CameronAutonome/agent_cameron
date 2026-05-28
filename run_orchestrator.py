# run_orchestrator.py
"""
Main entry point for running Cameron with full integration
"""

import asyncio
from agents.cameron import initialize   # ← Changed import
from agents.cameron.workflow import process_with_quality_control


async def main():
    # Initialize Cameron (synchronous)
    print("=== Cameron System Starting ===\n")
    initialize()                        # ← No 'await' here
    
    print("System Ready — Autonomous mode active\n")
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() in ["exit", "quit", "bye"]:
                print("Goodbye!")
                break
                
            if not user_input:
                continue

            # Full Integrated Pipeline
            result = await process_with_quality_control(user_input)
            
            # Display final result
            print("\n" + "="*60)
            print("📌 CAMERON FINAL OUTPUT")
            print("="*60)
            print(result.get("final_output", "[No output]"))
            
            # Quality info
            print(f"\nCritic Score: {result['critique'].get('score', 0):.1f}/10")
            print(f"Used Shadow Swarm: {result.get('used_swarm', False)}")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")


if __name__ == "__main__":
    asyncio.run(main())
