import re
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Any

logger = logging.getLogger("BlockerResolution")

class BlockerResolutionEngine:
    """Autonomously identifies and proposes solutions for system/personal blockers."""
    
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.daily_notes_dir = repo_root / "memory" / "daily_notes"

    def get_stale_blockers(self) -> List[Dict[str, Any]]:
        """Parses daily notes to find blockers that haven't been resolved."""
        today_file = self.daily_notes_dir / f"{datetime.now().strftime('%Y-%m-%d')}.md"
        if not today_file.exists():
            return []

        content = today_file.read_text(encoding="utf-8")
        blockers = []
        
        # Match the Blockers section
        blocker_section = re.search(r"## Blockers(.*?)(?:##|$)", content, re.DOTALL)
        if not blocker_section:
            return []

        lines = blocker_section.group(1).strip().split('\n')
        for line in lines:
            line = line.strip()
            # Match bullet points like: - **Blocker Name:** Description
            match = re.match(r"-\s*\*\*(.*?):\*\*(.*)", line)
            if match:
                blockers.append({
                    "name": match.group(1).strip(),
                    "description": match.group(2).strip(),
                    "timestamp": datetime.now().isoformat()
                })
        
        return blockers

    def synthesize_resolution_prompt(self, blocker: Dict[str, Any]) -> str:
        """Creates a mission prompt to resolve the identified blocker."""
        name = blocker["name"]
        description = blocker["description"]
        
        return (
            f"AUTONOMOUS BLOCKER RESOLUTION: The system is blocked by '{name}'.\n"
            f"Details: {description}\n\n"
            f"Task: Research potential solutions or direct actions to resolve this blocker. "
            f"If it's a technical issue, draft a fix or a restart plan. If it's a knowledge gap, "
            f"perform a deep-dive research mission and present the solution."
        )
