from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any
from server.database import init_db, LifeEvent

class LifeSyncEngine:
    """Proactively syncs life events from the database with autonomous missions."""

    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        # Initialize DB session
        self.Session = init_db(repo_root / "server" / "cameron.db")

    def parse_scheduled_events(self) -> List[Dict[str, Any]]:
        """Fetches scheduled events from the database."""
        session = self.Session()
        try:
            events = session.query(LifeEvent).all()
            return [
                {
                    "date": event.event_date.strftime("%Y-%m-%d"),
                    "description": event.description,
                    "reminder_trigger": event.reminder_date.strftime("%Y-%m-%d") if event.reminder_date else None
                }
                for event in events
            ]
        finally:
            session.close()

    def get_active_triggers(self, current_date: datetime = None) -> List[Dict[str, Any]]:
        """Identifies events that should trigger a mission today or proactively."""
        if current_date is None:
            current_date = datetime.now()

        events = self.parse_scheduled_events()
        active_triggers = []

        for event in events:
            event_date = datetime.strptime(event["date"], "%Y-%m-%d")
            reminder_date = datetime.strptime(event["reminder_trigger"], "%Y-%m-%d") if event["reminder_trigger"] else None
            
            # Proactive Rule: If event is in < 3 days and no mission has run, trigger simulation
            days_until = (event_date - current_date).days
            
            if event["date"] == current_date.strftime("%Y-%m-%d") or event["reminder_trigger"] == current_date.strftime("%Y-%m-%d"):
                event["is_immediate"] = True
                active_triggers.append(event)
            elif 0 < days_until <= 3:
                event["is_proactive"] = True
                active_triggers.append(event)

        return active_triggers

    def synthesize_mission_prompt(self, event: Dict[str, Any]) -> str:
        """Generates a high-signal mission prompt for the given event."""
        description = event["description"]
        date = event["date"]
        
        if event.get("is_proactive"):
            return (
                f"PROACTIVE SIMULATION: The event '{description}' is occurring in {date} (approx. 3 days).\n"
                f"Task: Run a 'What-If' simulation to identify potential risks. "
                f"Simulate travel delays, weather impacts, or schedule conflicts and propose mitigation strategies."
            )

        return (
            f"PROACTIVE MISSION: The event '{description}' is approaching (scheduled for {date}).\n\n"
            f"Task: Synthesize a comprehensive preparation plan. Research logistics (weather, traffic in Bangkok if applicable), "
            f"identify potential blockers, and draft a checklist or brief to ensure a smooth outcome.\n\n"
            f"Context: Refer to the project's core memory and user profile for personal preferences and historical data that might impact this event."
        )
