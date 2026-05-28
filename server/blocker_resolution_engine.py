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

    def synthesize_resolution_proposal(self, blocker: Dict[str, Any]) -> str:
        """Creates a concise proposal for resolving a blocker, prioritizing safe actions."""
        name, desc = blocker["name"], blocker["description"]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Priority filter
        if not any(kw in (name + desc).lower() for kw in ["backend", "critical", "port", "failed", "crash", "error"]):
            return ""

        proposal_path = self.repo_root / "proposals" / f"blocker_solution_{timestamp}.md"
        
        # Strategy selection
        strategy = "Wait 30s and retry."
        command = "python autostart.py --retry"
        
        if "port" in desc.lower() or "8000" in desc.lower():
            strategy = "Change service port in config.py (Safest) or check conflicting PID."
            command = "netstat -ano | findstr :8000"

        content = f"""# Blocker: {name}
**Description:** {desc}
**Priority:** High

## 🛠️ Proposed Solution (Safest First)
1. **Action:** {strategy}
2. **Command:** `{command}`

## ⚠️ Risk: Green (Safe)
*Waiting for Odin's approval.*"""
        proposal_path.write_text(content, encoding="utf-8")
        return str(proposal_path)
