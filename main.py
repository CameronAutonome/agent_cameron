#!/usr/bin/env python3
"""
Cameron CLI - Main Entry Point
Focused on terminal usage with full agentic capabilities
"""

import asyncio
from agents.cameron import initialize
from agents.cameron.workflow import process_with_quality_control


async def main():
    print("=== Cameron System Starting ===")
    
    # Initialize Cameron
    initialize()

    print("Hello Odin — Welcome back!")
    print("System Ready — Autonomous mode active")
    print("Type 'exit', 'bye' or 'quit' to stop.")

    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() in ["exit", "quit", "bye", "goodbye"]:
                print("Goodbye! Shutting down Cameron...")
                break
                
            if not user_input:
                continue

            # Full Integrated Pipeline
            result = await process_with_quality_control(user_input)
            
            print("\n" + "="*70)
            print("📌 CAMERON FINAL OUTPUT")
            print("="*70)
            print(result.get("final_output", "[No output generated]"))
            
            # Quality metrics
            critique = result.get("critique", {})
            print(f"\nCritic Score: {critique.get('score', 0):.1f}/10")
            print(f"Used Shadow Swarm: {result.get('used_swarm', False)}")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")


if __name__ == "__main__":
    asyncio.run(main())
