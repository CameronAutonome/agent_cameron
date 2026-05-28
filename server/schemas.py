from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class AgentBrief(BaseModel):
    id: str
    filename: str
    path: str
    name: str
    description: str
    tools: list[str]
    model: str


class AgentParsed(BaseModel):
    name: str
    description: str
    tools: list[str]
    model: str
    temperature: str
    instructions_markdown: str


class AgentDetail(BaseModel):
    id: str
    filename: str
    path: str
    content: str
    parsed: AgentParsed


class AgentUpdateRequest(BaseModel):
    content: str = Field(..., min_length=1)


class AgentUpdateResponse(BaseModel):
    backup_path: str
    agent: AgentDetail


class MissionRequest(BaseModel):
    workflow: str = Field(default="orchestrator")
    inputs: dict[str, Any] = Field(default_factory=dict)


class RunBrief(BaseModel):
    id: str
    name: str
    workflow: str
    status: str
    inputs: dict[str, Any]
    created_at: str
    updated_at: str
    error: Optional[str] = None
    artifacts: dict[str, str]


class RunDetail(RunBrief):
    log: str = ""


class HealthResponse(BaseModel):
    status: str = "ok"


class MessageResponse(BaseModel):
    message: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    agent_id: Optional[str] = "cameron"
    history: Optional[list[dict[str, str]]] = None


class ChatResponse(BaseModel):
    response: str

