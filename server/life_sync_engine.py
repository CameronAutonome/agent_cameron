import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any

class LifeSyncEngine:
    """Proactively syncs life events from USER.md with autonomous missions."""
    
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.user_md_path = repo_root / "USER.md"

    def parse_scheduled_events(self) -> List[Dict[str, Any]]:
        """Parses scheduled events and their triggers from USER.md."""
        if not self.user_md_path.exists():
            return []

        content = self.user_md_path.read_text(encoding="utf-8")
        events = []
        
        # Look for the Personal context section
        scheduled_match = re.search(r"## Personal context & important dates(.*?)(?:---|$)", content, re.DOTALL)
        if not scheduled_match:
            return []

        scheduled_content = scheduled_match.group(1)
        
        # Find date blocks: - **YYYY-MM-DD:** Description
        # We split by bullet points that start with a bold date
        lines = scheduled_content.split('\n')
        current_event = None
        
        for line in lines:
            line = line.strip()
            # Match main event date: - **2026-05-18:** Bella starts school.
            main_match = re.match(r"-\s*\*\*(\d{4}-\d{2}-\d{2}):\*\*(.*)", line)
            if main_match:
                if current_event:
                    events.append(current_event)
                
                current_event = {
                    "date": main_match.group(1),
                    "description": main_match.group(2).strip(),
                    "reminder_trigger": None
                }
                continue
            
            # Match reminder trigger: - **Reminder trigger:** 2026-05-17.
            if current_event:
                reminder_match = re.search(r"\*\*[Rr]eminder trigger:\*\* (\d{4}-\d{2}-\d{2})", line)
                if reminder_match:
                    current_event["reminder_trigger"] = reminder_match.group(1)
        
        if current_event:
            events.append(current_event)
        
        return events

    def get_active_triggers(self, current_date: datetime = None) -> List[Dict[str, Any]]:
        """Identifies events that should trigger a mission today."""
        if current_date is None:
            current_date = datetime.now()
        
        current_date_str = current_date.strftime("%Y-%m-%d")
        events = self.parse_scheduled_events()
        active_triggers = []
        
        for event in events:
            # Trigger on exact date or on reminder trigger date
            if event["date"] == current_date_str or event["reminder_trigger"] == current_date_str:
                active_triggers.append(event)
                
        return active_triggers

    def synthesize_mission_prompt(self, event: Dict[str, Any]) -> str:
        """Generates a high-signal mission prompt for the given event."""
        description = event["description"]
        date = event["date"]
        
        return (
            f"PROACTIVE MISSION: The event '{description}' is approaching (scheduled for {date}).\n\n"
            f"Task: Synthesize a comprehensive preparation plan. Research logistics (weather, traffic in Bangkok if applicable), "
            f"identify potential blockers, and draft a checklist or brief to ensure a smooth outcome.\n\n"
            f"Context: Refer to USER.md and MEMORY.md for personal preferences and historical data that might impact this event."
        )
