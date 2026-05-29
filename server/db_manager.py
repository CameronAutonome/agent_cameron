import logging
from pathlib import Path
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session

# Note: Init_db and the models are imported from server.database
# This implementation focuses on the DBManager wrapper logic.

class DBManager:
    """High-level API for managing the Life-Sync database with hardened transactions."""

    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        # db_name logic preserved from original
        import os
        db_name = "cameron_test.db" if os.getenv("SBOX_MODE") == "1" else "cameron.db"
        from server.database import init_db
        self.Session = init_db(repo_root / "server" / db_name)

    def _get_session(self) -> Session:
        return self.Session()

    def execute_transaction(self, func, *args, **kwargs):
        """
        Surgical Transaction Wrapper.
        Handles sessions, rollbacks, and converts SQLAlchemy objects
        to dictionaries to prevent DetachedInstanceError.
        """
        session = self._get_session()
        try:
            result = func(session, *args, **kwargs)
            session.commit()

            # Convert result to dict if it's a SQLAlchemy model to avoid DetachedInstanceError
            if result is not None and hasattr(result, '__dict__'):
                # Extract only the mapped attributes (excluding internal SQLAlchemy state)
                data = {k: v for k, v in result.__dict__.items() if not k.startswith('_')}
                return data
            return result
        except Exception as e:
            session.rollback()
            logging.error(f"DATABASE TRANSACTION ERROR: {str(e)}")
            return None
        finally:
            session.close()

    # --- User Profile ---
    def get_user_profile(self, name: str = "Bella") -> Optional[Dict]:
        def _logic(session):
            from server.database import UserProfile
            return session.query(UserProfile).filter_by(name=name).first()
        return self.execute_transaction(_logic)

    def update_user_profile(self, name: str, nickname: Optional[str] = None, grade: Optional[str] = None):
        def _logic(session):
            from server.database import UserProfile
            user = session.query(UserProfile).filter_by(name=name).first()
            if not user:
                user = UserProfile(name=name)
                session.add(user)
            if nickname: user.nickname = nickname
            if grade: user.current_grade = grade
            return user
        return self.execute_transaction(_logic)

    # --- Uniforms ---
    def get_uniforms(self, user_id: int) -> List[Dict[str, Any]]:
        def _logic(session):
            from server.database import UniformRequirement
            uniforms = session.query(UniformRequirement).filter_by(user_id=user_id).all()
            return [{"day": u.day_of_week, "type": u.uniform_type} for u in uniforms]
        return self.execute_transaction(_logic)

    def set_uniform(self, user_id: int, day: str, uniform_type: str):
        def _logic(session):
            from server.database import UniformRequirement
            uniform = session.query(UniformRequirement).filter_by(user_id=user_id, day_of_week=day).first()
            if uniform:
                uniform.uniform_type = uniform_type
            else:
                uniform = UniformRequirement(user_id=user_id, day_of_week=day, uniform_type=uniform_type)
                session.add(uniform)
            return True
        return self.execute_transaction(_logic)

    # --- Schedule ---
    def get_schedule(self, user_id: int) -> List[Dict[str, Any]]:
        def _logic(session):
            from server.database import ScheduleEntry
            entries = session.query(ScheduleEntry).filter_by(user_id=user_id).all()
            return [{"day": e.day_of_week, "start": e.start_time, "subject": e.subject} for e in entries]
        return self.execute_transaction(_logic)

    def add_schedule_entry(self, user_id: int, day: str, start: str, subject: str):
        def _logic(session):
            from server.database import ScheduleEntry
            entry = ScheduleEntry(user_id=user_id, day_of_week=day, start_time=start, subject=subject)
            session.add(entry)
            return True
        return self.execute_transaction(_logic)

    # --- Events ---
    def get_events(self, user_id: int) -> List[Dict[str, Any]]:
        def _logic(session):
            from server.database import LifeEvent
            events = session.query(LifeEvent).filter_by(user_id=user_id).all()
            return [{
                "id": e.id,
                "date": e.event_date.strftime("%Y-%m-%d"),
                "description": e.description,
                "status": e.status
            } for e in events]
        return self.execute_transaction(_logic)

    def add_event(self, user_id: int, date_str: str, description: str, reminder_date_str: Optional[str] = None):
        def _logic(session):
            from server.database import LifeEvent
            event_date = datetime.strptime(date_str, "%Y-%m-%d")
            reminder_date = datetime.strptime(reminder_date_str, "%Y-%m-%d") if reminder_date_str else None
            event = LifeEvent(
                user_id=user_id,
                event_date=event_date,
                reminder_date=reminder_date,
                description=description
            )
            session.add(event)
            return True
        return self.execute_transaction(_logic)

    # --- Core Memory ---
    def add_core_memory(self, topic: str, content: str, memory_type: str = "factual"):
        def _logic(session):
            from server.database import CoreMemory
            memory = CoreMemory(topic=topic, content=content, memory_type=memory_type)
            session.add(memory)
            return True
        return self.execute_transaction(_logic)

    def search_core_memories(self, query: str) -> List[Dict[str, Any]]:
        def _logic(session):
            from server.database import CoreMemory
            memories = session.query(CoreMemory).filter(CoreMemory.content.contains(query) | CoreMemory.topic.contains(query)).all()
            return [{"topic": m.topic, "content": m.content, "type": m.memory_type} for m in memories]
        return self.execute_transaction(_logic)
