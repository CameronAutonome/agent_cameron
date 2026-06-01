#!/usr/bin/env python3
"""
Cameron Sovereign Command Center
High-level interface for agentic orchestration and system governance.
"""

import asyncio
import os
import sys
from pathlib import Path
from typing import Dict, Any

# Ensure REPO_ROOT is correctly handled for imports
REPO_ROOT = Path(__file__).resolve().parent
sys.path.append(str(REPO_ROOT))

from agents.cameron import initialize
from agents.cameron.workflow import process_with_quality_control
from core.orchestration.command_center import CommandCenter

async def main():
    # Standardize terminal output to UTF-8 to prevent encoding crashes on Windows
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')

    print("\n" + "="*60)
    print("             S O V E R E I G N   C O M M A N D   C E N T E R")
    print("="*60)

    # Initialize Core Cameron
    initialize()

    # Initialize Command Center
    cc = CommandCenter()

    print("\nHello Odin — The system is active and governed.")
    print("Type `/help` to see commands, or just chat with me.")
    print("Type 'exit' or 'quit' to shut down.\n")

    while True:
        try:
            user_input = input("Sovereign > ").strip()

            if not user_input:
                continue

            if user_input.lower() in ["exit", "quit", "bye"]:
                print("\nShutting down Sovereign systems... Goodbye!")
                break

            if user_input.startswith("/"):
                # Command Mode
                response = await cc.execute_command(user_input)
                print(f"\n{response}\n")
            else:
                # Chat Mode
                result = await process_with_quality_control(user_input)

                print("\n" + "="*70)
                print("📌 CAMERON FINAL OUTPUT")
                print("="*70)
                print(result.get("final_output", "[No output generated]"))

                critique = result.get("critique", {})
                score = 0.0
                if hasattr(critique, 'score'):
                    score = critique.score
                elif isinstance(critique, dict):
                    score = critique.get('score', 0.0)

                print(f"\nCritic Score: {score:.1f}/10")
                print(f"Used Shadow Swarm: {result.get('used_swarm', False)}")
                print("="*70 + "\n")

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\n🚨 System Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
