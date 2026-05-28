from __future__ import annotations
print("DEBUG: server/app.py is being loaded")
import asyncio
import sys
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.responses import PlainTextResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(REPO_ROOT / "server"))

from background_orchestrator import AutonomousOrchestrator
from shadow_swarm_engine import ShadowSwarmEngine
from agents_registry import AgentFileError, backup_and_write_agent, get_agent, list_agents
from ollama_client import OllamaClient
from server.run_store import RunStore
from workflows import run_nostra_oracle
from server.flexible_workflows import (run_flexible_mission_control, run_notifier_workflow, run_orchestrator_workflow, run_research_workflow, run_proposer_workflow)
from server_config import settings
from schemas import (AgentBrief, AgentDetail, AgentUpdateRequest, AgentUpdateResponse, MissionRequest, RunBrief, RunDetail, HealthResponse, MessageResponse, ChatRequest, ChatResponse)



# Initialize shared services
run_store = RunStore(settings.repo_root, runs_dir_name=settings.runs_dir)
shadow_swarm = ShadowSwarmEngine(settings.repo_root, run_store)
ollama_client = OllamaClient(
    base_url=settings.ollama_base_url, 
    model=settings.ollama_model,
    timeout_seconds=settings.ollama_timeout_seconds
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    orchestrator = AutonomousOrchestrator()
    asyncio.create_task(orchestrator.start())
    print("Autonomous Heartbeat initialized via BackgroundOrchestrator.")
    yield
    # Shutdown logic (if any)
    print("Shutting down Mission Control...")


app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Define static directory
static_dir = (Path(__file__).parent / "static").resolve()
print(f"[*] Static directory: {static_dir}")
print(f"[*] Index exists: {(static_dir / 'index.html').exists()}")


@app.get("/health")
def health_root():
    return {"status": "ok", "message": "Use /api/health for full health check"}


@app.get("/api/health", response_model=HealthResponse)
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/agents", response_model=list[AgentBrief])
def api_list_agents() -> list[dict[str, Any]]:
    return list_agents(settings.repo_root, agents_dir_name=settings.agents_dir)


@app.get("/api/agents/{agent_id}", response_model=AgentDetail)
def api_get_agent(agent_id: str) -> dict[str, Any]:
    try:
        return get_agent(settings.repo_root, agent_id, agents_dir_name=settings.agents_dir)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.put("/api/agents/{agent_id}", response_model=AgentUpdateResponse)
def api_update_agent(agent_id: str, payload: AgentUpdateRequest) -> dict[str, Any]:
    try:
        return backup_and_write_agent(
            settings.repo_root,
            agent_id,
            payload.content,
            agents_dir_name=settings.agents_dir,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AgentFileError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/missions", response_model=RunBrief)
def api_create_mission(payload: MissionRequest, background_tasks: BackgroundTasks) -> dict[str, Any]:
    run = run_store.create_run(payload.workflow, payload.inputs)

    def _execute_workflow(workflow: str, run_id: str, inputs: dict[str, Any]) -> None:
        try:
            if workflow == "nostra_oracle":
                run_nostra_oracle(settings.repo_root, run_store, ollama_client, run_id, inputs)
            elif workflow == "flexible_mission_control":
                run_flexible_mission_control(settings.repo_root, run_store, ollama_client, run_id, inputs)
            elif workflow == "notifier":
                run_notifier_workflow(settings.repo_root, run_store, ollama_client, run_id, inputs)
            elif workflow == "research":
                run_research_workflow(settings.repo_root, run_store, ollama_client, run_id, inputs)
            elif workflow == "proposer":
                run_proposer_workflow(settings.repo_root, run_store, ollama_client, run_id, inputs)
            elif workflow == "orchestrator":
                run_orchestrator_workflow(settings.repo_root, run_store, ollama_client, run_id, inputs)
            elif workflow == "scout":
                from server.flexible_workflows import run_scout_workflow
                run_scout_workflow(settings.repo_root, run_store, ollama_client, run_id, inputs)
            elif workflow == "agentic_pivot":
                from server.flexible_workflows import run_agentic_pivot_workflow
                run_agentic_pivot_workflow(settings.repo_root, run_store, ollama_client, run_id, inputs)
            else:
                run_store.update_run(run_id, status="failed", error=f"Unsupported workflow: {workflow}")
                run_store.append_log(run_id, f"Failed: unsupported workflow {workflow}")
                return
        except Exception as exc:  # noqa: BLE001
            run_store.update_run(run_id, status="failed", error=str(exc))
            run_store.append_log(run_id, f"Unhandled workflow error: {exc}")

    # 1. Dispatch standard mission
    background_tasks.add_task(_execute_workflow, payload.workflow, run["id"], payload.inputs)
    
    # 2. Dispatch Shadow Mission (Parallel alternative strategy)
    if "parent_run_id" not in payload.inputs: # Prevent infinite shadow loops
        shadow_run_id = shadow_swarm.trigger_shadow_mission(payload.workflow, payload.inputs, run["id"])
        if shadow_run_id:
            background_tasks.add_task(_execute_workflow, payload.workflow, shadow_run_id, payload.inputs)

    return run


@app.get("/api/runs", response_model=list[RunBrief])
def api_list_runs() -> list[dict[str, Any]]:
    return run_store.list_runs()


@app.get("/api/runs/{run_id}", response_model=RunDetail)
def api_get_run(run_id: str) -> dict[str, Any]:
    try:
        return run_store.get_run(run_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Run not found")


@app.get("/api/runs/{run_id}/artifacts/{artifact_name}")
def api_get_artifact(run_id: str, artifact_name: str) -> str:
    """Serve artifact content as plain text for viewing in browser."""
    try:
        run = run_store.get_run(run_id)
        artifacts = run.get("artifacts", {})
        
        if artifact_name not in artifacts:
            # Try with .md extension if not found
            if not artifact_name.endswith('.md'):
                artifact_name_with_ext = artifact_name + '.md'
                if artifact_name_with_ext in artifacts:
                    artifact_name = artifact_name_with_ext
                else:
                    raise HTTPException(status_code=404, detail=f"Artifact '{artifact_name}' not found")
            else:
                raise HTTPException(status_code=404, detail=f"Artifact '{artifact_name}' not found")
        
        artifact_path = artifacts[artifact_name]
        
        # Convert Windows path to absolute path if needed
        if not os.path.isabs(artifact_path):
            artifact_path = settings.repo_root / artifact_path
        
        try:
            with open(artifact_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Return as plain text with appropriate headers
            return PlainTextResponse(
                content=content,
                headers={
                    "Content-Type": "text/plain; charset=utf-8",
                    "Content-Disposition": f"inline; filename=\"{artifact_name}\""
                }
            )
        except FileNotFoundError:
            raise HTTPException(status_code=404, detail=f"Artifact file not found: {artifact_path}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error reading artifact: {str(e)}")
            
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Run not found")


@app.delete("/api/runs/{run_id}", response_model=MessageResponse)
async def delete_run(run_id: str):
    """Delete a run and all its artifacts."""
    try:
        run_store.delete_run(run_id)
        return {"message": f"Run {run_id} deleted successfully"}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Run not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/runs/{run_id}/approve", response_model=RunBrief)
def api_approve_run(run_id: str, background_tasks: BackgroundTasks) -> dict[str, Any]:
    """Approve a paused run and resume its execution."""
    try:
        run = run_store.get_run(run_id)
        if run["status"] != "pending_approval":
            raise HTTPException(status_code=400, detail="Run is not pending approval")
        
        run_store.update_run(run_id, status="running")
        run_store.append_log(run_id, "✅ Human approval received. Resuming mission.")
        
        # Currently, only agentic_pivot uses checkpoints
        from server.flexible_workflows import run_agentic_pivot_workflow
        background_tasks.add_task(run_agentic_pivot_workflow, settings.repo_root, run_store, ollama_client, run_id, run["inputs"])
        
        return run
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Run not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/images/{image_name}")
async def serve_image(image_name: str):
    """Serve images from the images folder."""
    images_dir = Path(settings.images_dir)
    image_path = images_dir / image_name
    
    if not image_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    
    return FileResponse(image_path)


@app.post("/api/chat", response_model=ChatResponse)
async def api_chat(payload: ChatRequest) -> dict[str, str]:
    """Interactively prompt or chat with an agent (cameron or registered agent)."""
    try:
        if payload.agent_id == "cameron":
            # For Cameron, we use its custom initialization/system prompt
            sys.path.append(str(settings.repo_root))
            from agents.cameron.prompt import initialize as cameron_init
            system_prompt = cameron_init()
        else:
            # For other agents, parse their instructions from their markdown file
            try:
                agent_info = get_agent(settings.repo_root, payload.agent_id, agents_dir_name=settings.agents_dir)
                system_prompt = agent_info["parsed"]["instructions_markdown"]
            except Exception:
                # Fallback system prompt if not found
                system_prompt = f"You are the {payload.agent_id} agent."

        # Build message history
        messages = [{"role": "system", "content": system_prompt}]
        
        if payload.history:
            for msg in payload.history:
                messages.append({"role": msg["role"], "content": msg["content"]})
        
        messages.append({"role": "user", "content": payload.message})

        # Call Ollama asynchronously in executor thread
        loop = asyncio.get_running_loop()
        response_text = await loop.run_in_executor(
            None, 
            lambda: ollama_client.chat(messages, temperature=0.3)
        )

        return {"response": response_text}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


# Serve static files (Dashboard)
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="dashboard")

