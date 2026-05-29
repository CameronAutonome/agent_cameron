from __future__ import annotations
from pathlib import Path
from typing import Any, List, Dict, Optional

from server.agents_registry import AgentFileError, backup_and_write_agent, get_agent, list_agents
from .utils import (
    _enrich_with_quatrain_data,
    _load_agent_instruction,
    _notify_completion,
    _download_images_from_response
)
from .notifier import run_notifier_workflow
from .proposer import run_proposer_workflow
from .scout import run_scout_workflow
from .research import run_research_workflow
from .nostra import run_nostra_workflow
from .pivot import run_agentic_pivot_workflow
from .orchestrator import run_orchestrator_workflow

# --- CRITIC INTEGRATION (Merged from core/workflow.py) ---
from core.critic import critic

async def run_with_critique(
    target: str,
    stage: str = "planning",
    high_stakes: bool = False
) -> Dict[str, Any]:
    """
    Standard way to run critic on any plan or output
    """
    print(f"🔍 Critic running on [{stage}] stage...")

    critique_result = await critic.critique(
        target=target,
        high_stakes=high_stakes
    )

    approved = critique_result.score >= 7.0

    print(f"   → Critic Score: {critique_result.score:.1f}/10 | Approved: {approved}")

    return {
        "approved": approved,
        "score": critique_result.score,
        "critique": critique_result,
        "stage": stage
    }

async def run_critique_loop(
    initial_output: str,
    max_iterations: int = 2
) -> Dict[str, Any]:
    """Run critic + revision loop if needed"""
    current = initial_output

    for i in range(max_iterations):
        result = await run_with_critique(current, stage=f"iteration_{i+1}")
        if result["approved"]:
            return result
        # In real version, you would ask Cameron to revise here
        current = current + "\n\n[Previous version was critiqued - improve it]"

    return result

# --- CORE WORKFLOW LOGIC ---

def run_generic_agent_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any],
    agent_id: str
) -> None:
    prompt = inputs.get('prompt', '')
    constraints = inputs.get('constraints', '')

    try:
        run_store.update_run(run_id, status='running')
        run_store.append_log(run_id, f'Executing Generic Agent Workflow: {agent_id}')

        try:
            instruction = _load_agent_instruction(repo_root, agent_id)
        except FileNotFoundError:
            run_store.append_log(run_id, f'Agent file .agent.{agent_id}.md not found. Attempting fallback.')
            parts = agent_id.split('_')
            for part in parts:
                try:
                    instruction = _load_agent_instruction(repo_root, part)
                    run_store.append_log(run_id, f'Fallback successful: Using agent {part}')
                    break
                except FileNotFoundError:
                    continue
            else:
                raise Exception(f'No agent instructions found for {agent_id} or its components.')

        full_prompt = f"Task: {prompt}\n\nConstraints: {constraints}\n\nExecute based on your specialized instructions."
        response = ollama.generate(instruction, full_prompt, temperature=0.3)

        final_output = f"{response}\n\n---\n**Run ID:** `{run_id}`"
        artifact_name = f"{agent_id}_output.md"
        path = run_store.write_artifact_text(run_id, artifact_name, final_output)

        run_store.update_run(
            run_id,
            status='succeeded',
            artifacts={agent_id: path},
        )
        run_store.append_log(run_id, f'Generic Agent {agent_id} completed successfully')
    except Exception as e:
        run_store.update_run(run_id, status='failed', error=str(e))
        run_store.append_log(run_id, f'CRITICAL FAILURE: {str(e)}')
        raise

def run_flexible_mission_control(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    prompt = _enrich_with_quatrain_data(inputs.get('prompt', ''))
    inputs['prompt'] = prompt

    try:
        run_store.update_run(run_id, status='running')
        run_store.append_log(run_id, 'Starting mission')
        developer_instruction = _load_agent_instruction(repo_root, 'developer')
        response = ollama.generate(developer_instruction, prompt, temperature=0.3)
        response_path = run_store.write_artifact_text(run_id, 'response.md', response)
        run_store.update_run(
            run_id,
            status='succeeded',
            artifacts={'response': response_path},
        )
        run_store.append_log(run_id, 'Mission completed successfully')
    except Exception as e:
        run_store.update_run(run_id, status='failed', error=str(e))
        run_store.append_log(run_id, f'CRITICAL FAILURE: {str(e)}')
        raise

