import logging
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

from server.ollama_client import OllamaClient
from server.run_store import RunStore
from server.memory_manager import MemoryManager

logger = logging.getLogger("AspirationEngine")

class AspirationEngine:
    """
    Transition from 'Gap-Filler' to 'Visionary Partner'.
    Synthesizes long-term projects based on Odin's legacy goals.
    """
    def __init__(self, repo_root: Path, ollama: OllamaClient):
        self.repo_root = repo_root
        self.ollama = ollama
        self.memory_manager = MemoryManager(repo_root)
        self.mission_control = repo_root / "memory" / "Mission_Control.md"
        self.roadmap_file = self.memory_manager.roadmap_dir / "ROADMAP.md"

    async def synthesize_new_mission(self) -> Optional[Dict[str, Any]]:
        """
        Analyzes USER.md and current roadmap to invent a new strategic project.
        """
        user_context = (self.repo_root / "config" / "USER.md").read_text(encoding='utf-8')
        roadmap_context = self.roadmap_file.read_text(encoding='utf-8') if self.roadmap_file.exists() else "No roadmap defined yet."
        
        system_prompt = "You are Cameron's Strategic Architect. Your goal is to identify a NEW, multi-step project that expands Cameron's value to Odin."
        user_prompt = f"""
        USER CONTEXT:
        {user_context}

        CURRENT ROADMAP:
        {roadmap_context}

        TASK: Propose ONE high-impact mission (Mission ID: M-XXX) that Cameron can initiate autonomously.
        The mission should be:
        1. Strategic: Moves toward a long-term goal mentioned in USER.md.
        2. Actionable: Can be broken into 3-5 tasks.
        3. Independent: Doesn't require new hardware or Odin's immediate input.

        OUTPUT: A JSON object with 'mission_id', 'title', 'objective', 'success_criteria', and 'tasks' (list of strings).
        Return ONLY JSON.
        """
        
        logger.info("Synthesizing new sovereign mission...")
        response = self.ollama.generate(system_prompt, user_prompt)
        
        try:
            import re
            json_match = re.search(r"\{.*\}", response, re.DOTALL)
            if json_match:
                mission = json.loads(json_match.group(0))
                self._record_mission(mission)
                return mission
        except Exception as e:
            logger.error(f"Failed to parse synthesized mission: {e}")
        return None

    def _record_mission(self, mission: Dict[str, Any]):
        """Saves the mission to Mission_Control.md and updates the Roadmap."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        # 1. Update Mission_Control.md
        mission_entry = f"""
---

### [{mission['mission_id']}] - {mission['title']}
- **Objective:** {mission['objective']}
- **Success Criteria:** {mission['success_criteria']}
- **Status:** Initialized (Sovereign)
- **Initiated:** {timestamp}

#### Task Decomposition (The Plan)
"""
        for i, task in enumerate(mission['tasks']):
            mission_entry += f"- [ ] **Task {i+1}:** {task}\n"

        with open(self.mission_control, "a", encoding="utf-8") as f:
            f.write(mission_entry)

        # 2. Update Roadmap
        self.memory_manager.update_roadmap(f"Initiated {mission['title']}", "In-Progress")
        
        logger.info(f"✅ Sovereign Mission Recorded: {mission['title']}")
