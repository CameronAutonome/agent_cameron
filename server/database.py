from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from sqlalchemy import Column, DateTime, Integer, String, Text, create_engine, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

Base = declarative_base()

class RunRecord(Base):
    __tablename__ = "runs"

    id = Column(String(32), primary_key=True)
    name = Column(String(255), nullable=False)
    workflow = Column(String(100), nullable=False)
    status = Column(String(50), nullable=False, default="queued")
    inputs_json = Column(Text, nullable=False) # Store as JSON string
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    error = Column(Text, nullable=True)
    artifacts_json = Column(Text, nullable=False, default="{}") # Store as JSON string
    log = Column(Text, nullable=False, default="")
    blackboard_json = Column(Text, nullable=False, default="{}") # Shared state for agents

    @property
    def inputs(self) -> dict[str, Any]:
        return json.loads(self.inputs_json)

    @inputs.setter
    def inputs(self, value: dict[str, Any]):
        self.inputs_json = json.dumps(value, ensure_ascii=False)

    @property
    def artifacts(self) -> dict[str, str]:
        return json.loads(self.artifacts_json)

    @artifacts.setter
    def artifacts(self, value: dict[str, str]):
        self.artifacts_json = json.dumps(value, ensure_ascii=False)

    @property
    def blackboard(self) -> dict[str, Any]:
        return json.loads(self.blackboard_json)

    @blackboard.setter
    def blackboard(self, value: dict[str, Any]):
        self.blackboard_json = json.dumps(value, ensure_ascii=False)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "workflow": self.workflow,
            "status": self.status,
            "inputs": self.inputs,
            "created_at": self.created_at.isoformat() + "Z",
            "updated_at": self.updated_at.isoformat() + "Z",
            "error": self.error,
            "artifacts": self.artifacts,
            "log": self.log,
            "blackboard": self.blackboard
        }

class UserProfile(Base):
    """Replacement for BELLA.md Profile section"""
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    nickname = Column(String(100))
    current_grade = Column(String(50))
    metadata_json = Column(Text, default="{}") # For flexible profile attributes

class ScheduleEntry(Base):
    """Replacement for BELLA.md School Schedule"""
    __tablename__ = "schedules"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("user_profiles.id"))
    day_of_week = Column(String(10), nullable=False) # Mon, Tue, etc.
    start_time = Column(String(10))
    end_time = Column(String(10))
    subject = Column(String(100))
    session_type = Column(String(50)) # Main, Supplementary, etc.

class UniformRequirement(Base):
    """Replacement for BELLA.md Uniform Requirements"""
    __tablename__ = "uniforms"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("user_profiles.id"))
    day_of_week = Column(String(10), unique=True, nullable=False)
    uniform_type = Column(String(100), nullable=False)

class LifeEvent(Base):
    """Replacement for USER.md and BELLA.md Important Events"""
    __tablename__ = "life_events"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=True)
    event_date = Column(DateTime, nullable=False)
    reminder_date = Column(DateTime, nullable=True)
    description = Column(Text, nullable=False)
    status = Column(String(20), default="pending") # pending, completed, cancelled
    priority = Column(Integer, default=3) # 1: High, 3: Normal

class CoreMemory(Base):
    """Replacement for MEMORY.md and Topic Indices"""
    __tablename__ = "core_memories"

    id = Column(Integer, primary_key=True)
    topic = Column(String(100), index=True)
    content = Column(Text, nullable=False)
    memory_type = Column(String(20)) # decision, lesson, factual, architectural
    created_at = Column(DateTime, default=datetime.utcnow)
    confidence = Column(Integer, default=100)

class PerformanceMetric(Base):
    """Replacement for performance_metrics.json"""
    __tablename__ = "performance_metrics"

    id = Column(Integer, primary_key=True)
    metric_type = Column(String(50), nullable=False) # routing, agent, workflow
    category = Column(String(50)) # e.g., 'accuracy', 'latency'
    key = Column(String(100), nullable=False) # e.g., 'routing_accuracy'
    value = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

from contextlib import contextmanager

def get_engine(db_path: Path):
    # On Windows, absolute paths for SQLite in SQLAlchemy should use 4 slashes
    # or ensure forward slashes to avoid issues with drive letters.
    path_str = str(db_path).replace('\\', '/')
    return create_engine(f"sqlite:///{path_str}", connect_args={"check_same_thread": False})

def init_db(db_path: Path):
    engine = get_engine(db_path)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)

@contextmanager
def atomic_session(Session):
    """
    Context manager for atomic database operations.
    Ensures the session is committed on success and rolled back on failure.
    """
    session = Session()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
