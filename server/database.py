from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from sqlalchemy import Column, DateTime, Integer, String, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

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

def get_engine(db_path: Path):
    return create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})

def init_db(db_path: Path):
    engine = get_engine(db_path)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)
