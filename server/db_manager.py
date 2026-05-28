from pathlib import Path
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from server.database import init_db, UserProfile, ScheduleEntry, UniformRequirement, LifeEvent, CoreMemory

class DBManager:
    """High-level API for managing the Life-Sync database."""

    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        db_name = "cameron_test.db" if os.getenv("SBOX_MODE") == "1" else "cameron.db"
        self.Session = init_db(repo_root / "server" / db_name)

    def _get_session(self) -> Session:
        return self.Session()

    # --- User Profile ---
    def get_user_profile(self, name: str = "Bella") -> Optional[UserProfile]:
        session = self._get_session()
        try:
            return session.query(UserProfile).filter_by(name=name).first()
        finally:
            session.close()

    def update_user_profile(self, name: str, nickname: Optional[str] = None, grade: Optional[str] = None):
        session = self._get_session()
        try:
            user = session.query(UserProfile).filter_by(name=name).first()
            if not user:
                user = UserProfile(name=name)
                session.add(user)

            if nickname: user.nickname = nickname
            if grade: user.current_grade = grade

            session.commit()
            return user
        finally:
            session.close()

    # --- Uniforms ---
    def get_uniforms(self, user_id: int) -> List[Dict[str, Any]]:
        session = self._get_session()
        try:
            uniforms = session.query(UniformRequirement).filter_by(user_id=user_id).all()
            return [{"day": u.day_of_week, "type": u.uniform_type} for u in uniforms]
        finally:
            session.close()

    def set_uniform(self, user_id: int, day: str, uniform_type: str):
        session = self._get_session()
        try:
            uniform = session.query(UniformRequirement).filter_by(user_id=user_id, day_of_week=day).first()
            if uniform:
                uniform.uniform_type = uniform_type
            else:
                uniform = UniformRequirement(user_id=user_id, day_of_week=day, uniform_type=uniform_type)
                session.add(uniform)
            session.commit()
        finally:
            session.close()

    # --- Schedule ---
    def get_schedule(self, user_id: int) -> List[Dict[str, Any]]:
        session = self._get_session()
        try:
            entries = session.query(ScheduleEntry).filter_by(user_id=user_id).all()
            return [{"day": e.day_of_week, "start": e.start_time, "subject": e.subject} for e in entries]
        finally:
            session.close()

    def add_schedule_entry(self, user_id: int, day: str, start: str, subject: str):
        session = self._get_session()
        try:
            entry = ScheduleEntry(user_id=user_id, day_of_week=day, start_time=start, subject=subject)
            session.add(entry)
            session.commit()
        finally:
            session.close()

    # --- Events ---
    def get_events(self, user_id: int) -> List[Dict[str, Any]]:
        session = self._get_session()
        try:
            events = session.query(LifeEvent).filter_by(user_id=user_id).all()
            return [{
                "id": e.id,
                "date": e.event_date.strftime("%Y-%m-%d"),
                "description": e.description,
                "status": e.status
            } for e in events]
        finally:
            session.close()

    def add_event(self, user_id: int, date_str: str, description: str, reminder_date_str: Optional[str] = None):
        session = self._get_session()
        try:
            event_date = datetime.strptime(date_str, "%Y-%m-%d")
            reminder_date = datetime.strptime(reminder_date_str, "%Y-%m-%d") if reminder_date_str else None

            event = LifeEvent(
                user_id=user_id,
                event_date=event_date,
                reminder_date=reminder_date,
                description=description
            )
            session.add(event)
            session.commit()
        finally:
            session.close()

    # --- Core Memory ---
    def add_core_memory(self, topic: str, content: str, memory_type: str = "factual"):
        session = self._get_session()
        try:
            memory = CoreMemory(topic=topic, content=content, memory_type=memory_type)
            session.add(memory)
            session.commit()
        finally:
            session.close()

    def search_core_memories(self, query: str) -> List[Dict[str, Any]]:
        session = self._get_session()
        try:
            memories = session.query(CoreMemory).filter(CoreMemory.content.contains(query) | CoreMemory.topic.contains(query)).all()
            return [{"topic": m.topic, "content": m.content, "type": m.memory_type} for m in memories]
        finally:
            session.close()
