from __future__ import annotations
import json
import time
import logging
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger("OrchestratorWorkflow")

from server.performance_tracker import PerformanceTracker
from server.learning_system import LearningSystem
from server.adaptive_optimizer import AdaptiveOptimizer
from .utils import _enrich_with_quatrain_data, _load_agent_instruction
from core.governance.error_strategy import ErrorStrategy, ErrorEvent, ErrorCategory


from .notifier import run_notifier_workflow
from .proposer import run_proposer_workflow
from .scout import run_scout_workflow
from .research import run_research_workflow
from .nostra import run_nostra_workflow
from .pivot import run_agentic_pivot_workflow

def _classify_task_type(prompt: str) -> str:
    prompt_lower = prompt.lower()

    # Scoring system for multi-intent prompts
    scores = {
        "scout": 0,
        "research": 0,
        "analysis": 0,
        "notification": 0,
        "system_operations": 0,
        "content_creation": 0,
        "general": 0
    }

    # High-weight keywords (Immediate routing)
    high_weight = {
        "scout": ["scout", "signal", "intelligence", "trend", "emerging", "monitor", "detect", "rss", "news", "feed", "brief", "inbox", "mission", "search"],
        "research": ["research", "investigate", "deep dive", "facts", "weather", "temperature", "forecast", "climate", "discovery"],
        "analysis": ["analyze", "review", "check", "file", "audit", "verify", "examine", "compare", "metrics", "performance", "diagnose", "investigation", "benchmark", "evaluate", "assessment", "correlation", "divergence", "anomal", "profile"],
        "notification": ["slack", "message", "notify", "send", "alert", "notifier", "notification", "inform", "ping", "email"],
        "system_operations": ["system", "status", "health", "startup", "restart", "logs", "config", "mcp", "registry"],
        "content_creation": ["story", "write", "create", "generate", "draft", "compose", "propose", "proposal"]
    }

    for task_type, keywords in high_weight.items():
        for kw in keywords:
            if kw in prompt_lower:
                # Give extra weight to information gathering tasks to prevent "generate report" from overriding "scout"
                weight = 3 if task_type in ["scout", "research"] else 2
                scores[task_type] += weight

    # Medium-weight keywords
    mid_weight = {
        "analysis": ["why", "how", "problem", "issue", "bug", "error", "gap"],
        "content_creation": ["document", "file", "report"],
        "general": ["help", "what", "who"]
    }

    for task_type, keywords in mid_weight.items():
        for kw in keywords:
            if kw in prompt_lower:
                scores[task_type] += 1

    # Resolve the winner
    max_score = max(scores.values())

    if max_score == 0:
        return "general"

    # Tie-breaking based on strategic priority
    priority_order = ["analysis", "research", "scout", "system_operations", "content_creation", "notification", "general"]
    winners = [t for t, s in scores.items() if s == max_score]

    # Pick the winner that appears earliest in the priority order
    best_type = min(winners, key=lambda x: priority_order.index(x) if x in priority_order else 99)

    return best_type

def _evaluate_routing_decision(prompt: str, workflow: str, output: str, ollama: Any) -> tuple[bool, str]:
    """
    Evaluates if the routing decision was correct based on the resulting output.
    Returns (is_correct, reason).
    """
    critic_instruction = """You are a Routing Critic. Your job is to determine if a user request was routed to the most optimal workflow.

    CRITERIA:
    - **Correct**: The workflow produced a result that directly answers the prompt with appropriate depth and format.
    - **Incorrect**: The workflow was too narrow (missed key goals), too broad (over-engineered), or simply the wrong tool (e.g., using 'notifier' for a 'research' task).

    RESPONSE FORMAT:
    Your response must be a single line:
    [YES/NO] | <One sentence explanation of why it was correct or incorrect>
    """

    critic_prompt = f"""User Prompt: {prompt}
    Routed Workflow: {workflow}
    Produced Output: {output[:2000]} # Truncated for context

    Was this routing decision optimal?"""

    try:
        response = ollama.generate(critic_instruction, critic_prompt, temperature=0.1).strip()
        if "|" not in response:
            return False, "Critic response format invalid."

        decision_part, reason_part = response.split("|", 1)
        is_correct = "YES" in decision_part.upper()
        return is_correct, reason_part.strip()
    except Exception as e:
        logger.error(f"Routing evaluation failed: {e}")
        return False, f"Evaluation error: {str(e)}"

import re

def _parse_dag_plan(prompt: str) -> List[Dict[str, Any]]:
    """
    Parses a complex prompt into a Directed Acyclic Graph (DAG) of dependent subtasks.
    Identifies sequential numbered steps or logical split conjunctions.
    """
    subtasks = []
    lines = prompt.split('\n')
    
    # Check for numbered list or bullet list
    step_num = 1
    for line in lines:
        line_strip = line.strip()
        if not line_strip:
            continue
        match = re.match(r"^(?:\d+[\.\)]|[-*]\s+\[?\s*\]?)\s+(.+)", line_strip)
        if match:
            task_desc = match.group(1).strip()
            task_type = _classify_task_type(task_desc)
            subtasks.append({
                "id": f"task_{step_num}",
                "description": task_desc,
                "type": task_type,
                "depends_on": [f"task_{step_num-1}"] if step_num > 1 else []
            })
            step_num += 1
            
    # If no numbered list, check for split by sequential conjunctions
    if not subtasks:
        parts = re.split(r"\s+then\s+|\s+after\s+that\s+|\s+and\s+finally\s+", prompt, flags=re.I)
        if len(parts) > 1:
            for idx, part in enumerate(parts):
                task_desc = part.strip()
                if task_desc:
                    task_type = _classify_task_type(task_desc)
                    subtasks.append({
                        "id": f"task_{idx+1}",
                        "description": task_desc,
                        "type": task_type,
                        "depends_on": [f"task_{idx}"] if idx > 0 else []
                    })
                    
    return subtasks

async def _execute_dag_node(
    task: Dict[str, Any],
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: Dict[str, Any],
    workflow_map: Dict[str, Any],
    type_to_workflow_map: Dict[str, str]
) -> str:
    """Executes a single node in the DAG and returns the task ID upon completion."""
    run_store.append_log(run_id, f"🚀 Executing DAG Node [{task['id']}]: {task['description']}")

    task_inputs = inputs.copy()
    task_inputs['prompt'] = task['description']

    target_wf = type_to_workflow_map.get(task['type'], 'orchestrator')

    if target_wf in workflow_map and workflow_map[target_wf]:
        wf_func = workflow_map[target_wf]
        if asyncio.iscoroutinefunction(wf_func):
            await wf_func(repo_root, run_store, ollama, run_id, task_inputs)
        else:
            await asyncio.to_thread(wf_func, repo_root, run_store, ollama, run_id, task_inputs)
    else:
        try:
            from .flexible import run_generic_agent_workflow
            await run_generic_agent_workflow(repo_root, run_store, ollama, run_id, task_inputs, target_wf)
        except Exception as e:
            run_store.append_log(run_id, f"❌ DAG Node [{task['id']}] execution failure: {e}")
            raise e

    return task['id']

async def run_orchestrator_workflow(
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
        run_store.append_log(run_id, 'Starting Autonomous Strategist with Learning')

        # Error Strategy Integration
        error_strategy = ErrorStrategy(repo_root)

        try:
            tracker = PerformanceTracker(repo_root)
            learning_system = LearningSystem(repo_root)
            optimizer = AdaptiveOptimizer(repo_root)
        except ImportError as e:
            # Classify and report the import error
            event = error_strategy.classify(e, "orchestrator", "run_orchestrator_workflow")
            error_strategy.report_error(ErrorEvent(
                error_id=f"IMP-ERR-{run_id}",
                category=event.category,
                message=f"Learning system import failed: {e}",
                severity=event.severity,
                metadata={"run_id": run_id}
            ))
            run_store.append_log(run_id, f'Learning system import failed: {e}')
            return await _basic_orchestrator_workflow(repo_root, run_store, ollama, run_id, inputs)


        if optimizer.should_optimize():
            run_store.append_log(run_id, 'Running adaptive optimization cycle')
            optimization_results = optimizer.run_optimization_cycle()
            run_store.append_log(run_id, f'Optimization completed: {optimization_results.get("status", "unknown")}')

        orchestrator_instruction = _load_agent_instruction(repo_root, 'orchestrator')
        routing_recommendations = learning_system.get_routing_recommendations(prompt)
        recommended_workflow = routing_recommendations.get("recommended_workflow", "orchestrator")
        confidence = routing_recommendations.get("confidence", 0.5)

        task_type = _classify_task_type(prompt)
        reasoning = routing_recommendations.get("reasoning", "")

        # Sovereign Routing Override:
        type_to_workflow_map = {
            "scout": "scout",
            "research": "research",
            "analysis": "orchestrator",
            "notification": "notifier",
            "system_operations": "orchestrator",
            "content_creation": "proposer",
            "general": "orchestrator"
        }

        expected_workflow = type_to_workflow_map.get(task_type, "orchestrator")

        if recommended_workflow != expected_workflow:
            if expected_workflow in ["orchestrator", "proposer", "research"] and recommended_workflow in ["notifier", "nostra_oracle"]:
                logger.info(f"Sovereign Routing Override: Forcing {expected_workflow} over {recommended_workflow} to prevent lazy routing.")
                recommended_workflow = expected_workflow
                confidence = 0.8
                reasoning = f"Sovereign Override: Task requires {expected_workflow} logic, not {recommended_workflow}."
            elif confidence < 0.9:
                logger.info(f"Routing Override: Deterministic {task_type} -> {expected_workflow} overrides Learning {recommended_workflow} (conf: {confidence:.2f})")
                recommended_workflow = expected_workflow
                confidence = 0.8
                reasoning = f"Deterministic override: Task classified as {task_type}."

        if task_type == 'scout' and recommended_workflow == 'orchestrator':
            recommended_workflow = 'scout'
            confidence = 0.9
            reasoning = "Forced scout workflow based on task type classification"

        run_store.append_log(run_id, f'Recommended workflow: {recommended_workflow} (confidence: {confidence:.2f})')

        orchestrator_prompt = f"""Analyze user request and route to appropriate workflows: {prompt}

        Recommended workflow: {recommended_workflow} (confidence: {confidence:.2f})
        Reasoning: {reasoning}
        IMPORTANT: If [STRICT CONTEXT] is provided above, use that quatrain data exclusively.

        Follow the Orchestrator agent instructions exactly. Use the recommendation above but apply your own analysis. POLICY: Zero manual workflow selection required.

        Generate ONLY formatted intelligent routing report."""

        start_time = time.time()
        orchestrator_response = ollama.generate(orchestrator_instruction, orchestrator_prompt, temperature=0.2)
        end_time = time.time()

        run_store.append_log(run_id, 'Generated intelligent routing plan')

        routing_metadata = {
            "recommended_workflow": recommended_workflow,
            "confidence": confidence,
            "reasoning": reasoning,
            "alternatives": routing_recommendations.get("alternatives", [])
        }

        routing_plan = f"""# Intelligent Routing Report

        ## Metadata
        - **Run ID:** `{run_id}`
        - **Timestamp:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

        ## Recommendation
        {orchestrator_response}

        ## Routing Metadata
        ```json
        {json.dumps(routing_metadata, indent=2)}
        ```

        ## Performance Tracking
        - Task Type: {task_type}
        - Confidence: {confidence:.2f}
        - Processing Time: {end_time - start_time:.2f}s
        """

        orchestrator_path = run_store.write_artifact_text(run_id, 'routing_plan.md', routing_plan)

        workflow_map = {
            'notifier': run_notifier_workflow,
            'scout': run_scout_workflow,
            'research': run_research_workflow,
            'proposer': run_proposer_workflow,
            'nostra_oracle': run_nostra_workflow,
            'nostra-oracle': run_nostra_workflow,
            'agentic_pivot': run_agentic_pivot_workflow,
        }

        # --- AGI DAG PLANNER SCAPFOLDING LOOP ---
        subtasks = _parse_dag_plan(prompt)
        if len(subtasks) > 1:
            run_store.append_log(run_id, f"Intelligent Planner: Compiled DAG plan with {len(subtasks)} nodes.")
            
            dag_md = f"# Multi-Intent DAG Plan\n\nGenerated: {datetime.now().isoformat()}\n\n"
            for task in subtasks:
                deps = ", ".join(task['depends_on']) if task['depends_on'] else "None"
                dag_md += f"### Node `{task['id']}`\n- **Description:** {task['description']}\n- **Classified Workflow:** {task['type']}\n- **Dependencies:** {deps}\n\n"
            
            run_store.write_artifact_text(run_id, 'dag_plan.md', dag_md)

            # --- True Parallel DAG Execution ---
            completed_tasks = set()
            pending_tasks = subtasks[:]

            while pending_tasks:
                # Identify tasks that are ready (all dependencies met)
                ready_tasks = [
                    t for t in pending_tasks
                    if all(dep in completed_tasks for dep in t['depends_on'])
                ]

                if not ready_tasks:
                    run_store.append_log(run_id, "⚠️ DAG Deadlock: Pending tasks exist but none are ready. Breaking chain.")
                    # To prevent infinite loop, execute the remaining tasks sequentially or fail
                    break

                run_store.append_log(run_id, f"Executing parallel batch: {[t['id'] for t in ready_tasks]}")

                # Execute ready tasks in parallel
                try:
                    await asyncio.gather(*[
                        _execute_dag_node(
                            task, repo_root, run_store, ollama, run_id, inputs,
                            workflow_map, type_to_workflow_map
                        ) for task in ready_tasks
                    ])
                except Exception as e:
                    run_store.append_log(run_id, f"Batch execution failed: {e}")
                    # Depending on policy, we could continue with others or fail.
                    # We'll mark the failed tasks as 'completed' to allow the DAG to proceed
                    # but the error is logged.

                # Update state
                for t in ready_tasks:
                    completed_tasks.add(t['id'])
                    pending_tasks.remove(t)

            run_store.update_run(run_id, status='succeeded', artifacts={'routing_plan': orchestrator_path})
            run_store.append_log(run_id, 'All AGI DAG subtasks processed.')
            return

        # Legacy single workflow execution
        run_store.append_log(run_id, f'Executing recommended workflow: {recommended_workflow}')
        if recommended_workflow in workflow_map and workflow_map[recommended_workflow]:
            workflow_func = workflow_map[recommended_workflow]
            if asyncio.iscoroutinefunction(workflow_func):
                await workflow_func(repo_root, run_store, ollama, run_id, inputs)
            else:
                await asyncio.to_thread(workflow_func, repo_root, run_store, ollama, run_id, inputs)
        else:
            try:
                from .flexible import run_generic_agent_workflow
                await run_generic_agent_workflow(repo_root, run_store, ollama, run_id, inputs, recommended_workflow)
            except Exception as e:
                run_store.append_log(run_id, f'Generic execution failed: {str(e)}')
                run_store.update_run(run_id, status='failed', error=str(e))
                raise

    except Exception as e:
        # Centralized Error Classification and Reporting
        error_strategy = ErrorStrategy(repo_root)
        event = error_strategy.classify(e, "orchestrator", "run_orchestrator_workflow")
        error_strategy.report_error(ErrorEvent(
            error_id=f"CRIT-ERR-{run_id}",
            category=event.category,
            message=str(e),
            severity=event.severity,
            metadata={"run_id": run_id}
        ))

        run_store.update_run(run_id, status='failed', error=str(e))
        run_store.append_log(run_id, f'CRITICAL FAILURE: {str(e)}')
        raise

async def _basic_orchestrator_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    prompt = inputs.get('prompt', '')

    try:
        run_store.append_log(run_id, 'Using basic orchestrator (learning system unavailable)')
        orchestrator_instruction = _load_agent_instruction(repo_root, 'orchestrator')
        orchestrator_prompt = f"""Analyze user request and route to appropriate workflows: {prompt}

        Follow the Orchestrator agent instructions exactly. Analyze intent, select optimal workflows, and coordinate execution. POLICY: Zero manual workflow selection required.

        Generate ONLY formatted intelligent routing report."""
        orchestrator_response = ollama.generate(orchestrator_instruction, orchestrator_prompt, temperature=0.2)
        run_store.append_log(run_id, 'Generated intelligent routing plan')
        orchestrator_path = run_store.write_artifact_text(run_id, 'routing_plan.md', orchestrator_response)
        run_store.update_run(
            run_id,
            status='succeeded',
            artifacts={'routing_plan': orchestrator_path},
        )
        run_store.append_log(run_id, 'Basic autonomous routing completed')
    except Exception as e:
        # Centralized Error Classification and Reporting
        error_strategy = ErrorStrategy(repo_root)
        event = error_strategy.classify(e, "orchestrator", "run_orchestrator_workflow")
        error_strategy.report_error(ErrorEvent(
            error_id=f"CRIT-ERR-{run_id}",
            category=event.category,
            message=str(e),
            severity=event.severity,
            metadata={"run_id": run_id}
        ))

        run_store.update_run(run_id, status='failed', error=str(e))
        run_store.append_log(run_id, f'CRITICAL FAILURE: {str(e)}')
        raise
