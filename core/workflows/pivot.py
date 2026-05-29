from __future__ import annotations
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Any
from core.orchestration.state import StateOrchestrator
from .utils import _notify_completion

def run_agentic_pivot_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    prompt = inputs.get('prompt', '')
    run_store.update_run(run_id, status='running')
    run_store.append_log(run_id, 'Starting Agentic Pivot (State-Aware) Workflow')
    run_store.update_blackboard(run_id, {
        "initial_prompt": prompt,
        "mission_start": datetime.now().isoformat(),
        "status": "initializing"
    })
    orchestrator = StateOrchestrator(repo_root, run_store, ollama, run_id)
    try:
        asyncio.run(orchestrator.execute_turn(
            "strategist",
            "Analyze the prompt and generate a multi-agent execution plan. Include HOTL checkpoints where necessary.",
            ["initial_prompt"]
        ))
        blackboard = orchestrator.get_blackboard()
        dynamic_sequence = blackboard.get("execution_plan")
        if not dynamic_sequence:
            run_store.append_log(run_id, "⚠️ Strategist failed to generate an execution plan. Falling back to default sequence.")
            dynamic_sequence = [
                {"agent": "developer", "task": "Implement the requested change.", "context": ["initial_prompt"]},
                {"type": "checkpoint", "reason": "Review changes."},
                {"agent": "reviewer", "task": "Verify the implementation.", "context": ["technical_output"]}
            ]
        final_content = asyncio.run(orchestrator.run_sequence(dynamic_sequence))
        if final_content == "PAUSED_FOR_APPROVAL":
            _notify_completion("🛑 Mission paused at HOTL checkpoint. Approval required in Dashboard.")
            return
        artifact_path = run_store.write_artifact_text(run_id, "agentic_pivot_report.md", final_content)
        run_store.update_run(
            run_id,
            status="succeeded",
            artifacts={"agentic_pivot_report": artifact_path}
        )
        run_store.append_log(run_id, 'Agentic Pivot workflow completed successfully')
    except Exception as e:
        run_store.append_log(run_id, f"Agentic Pivot failed: {str(e)}")
        run_store.update_run(run_id, status='failed', error=str(e))
        run_store.append_log(run_id, f"CRITICAL FAILURE: {str(e)}")
        raise
