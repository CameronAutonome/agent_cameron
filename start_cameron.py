#!/usr/bin/env python3
"""
Cameron System Startup Service
Autonomous system initialization following SOUL.md rituals
"""

import asyncio
import sys
import os
from pathlib import Path

# Add server directory to path
sys.path.append(str(Path(__file__).parent / "server"))

from startup_service import main

if __name__ == "__main__":
    print("🚀 Cameron System Starting...")
    print("📋 Executing SOUL.md startup rituals...")
    asyncio.run(main())
