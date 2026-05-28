from pathlib import Path
from typing import Any, Dict, Optional, List
from server.db_manager import DBManager

class StateManager:
    """
    The central authority for system state.
    Acts as a bridge between the high-level ActionHandler and the low-level DBManager.

    Responsibilities:
    1. Manage the lifecycle of the database connection.
    2. Provide a unified API for state retrieval and modification.
    3. Coordinate the synchronization between the SQL database and human-readable mirrors.
    """

    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.db = DBManager(repo_root)

    def get_state(self, category: str, identifier: Optional[str] = None) -> Any:
        """
        Generic state retrieval.
        Category can be: 'profile', 'uniforms', 'schedule', 'events', 'memory'
        """
        user = self.db.get_user_profile()
        if not user:
            raise RuntimeError("User profile not found. System cannot determine state.")

        uid = user.id

        if category == "profile":
            return self.db.get_user_profile()
        elif category == "uniforms":
            return self.db.get_uniforms(uid)
        elif category == "schedule":
            return self.db.get_schedule(uid)
        elif category == "events":
            return self.db.get_events(uid)
        elif category == "memory":
            # Returns all core memories if no identifier, else searches for identifier
            return self.db.search_core_memories(identifier) if identifier else self.db.search_core_memories("")
        else:
            raise ValueError(f"Invalid state category: {category}")

    def update_state(self, category: str, data: Dict[str, Any]) -> bool:
        """
        Generic state update.
        Returns True if successful.
        """
        user = self.db.get_user_profile()
        if not user:
            return False

        uid = user.id

        try:
            if category == "profile":
                self.db.update_user_profile(
                    user.name,
                    nickname=data.get("nickname"),
                    grade=data.get("grade")
                )
            elif category == "uniforms":
                # Data expected: {"day": "Mon", "type": "PE uniform"}
                self.db.set_uniform(uid, data["day"], data["type"])
            elif category == "events":
                # Data expected: {"date": "YYYY-MM-DD", "description": "...", "reminder": "..."}
                self.db.add_event(uid, data["date"], data["description"], data.get("reminder"))
            elif category == "memory":
                # Data expected: {"topic": "...", "content": "...", "type": "..."}
                self.db.add_core_memory(data["topic"], data["content"], data.get("type", "factual"))
            else:
                raise ValueError(f"Invalid state category: {category}")

            return True
        except Exception as e:
            print(f"StateManager update failed: {e}")
            return False

# Global instance for the session
# This is initialized in the main app boot sequence
state_manager = None

def get_state_manager(repo_root: Path) -> StateManager:
    global state_manager
    if state_manager is None:
        state_manager = StateManager(repo_root)
    return state_manager
